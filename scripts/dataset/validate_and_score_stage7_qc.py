#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/dataset/validate_and_score_stage7_qc.py
--------------------------------------------------------------------------------
Stage [7] Independent Expert QC Sampling, Validation & Scoring Tool (N = 200)
following Polish-ASTE (LREC-COLING 2024) Expert QC Correction/Revision Rate (< 5.0%).

Scientific Verdict Convention (unambiguous for human & AI reviewers):
  - "ACCEPT" : Accepted as-is (label conforms to frozen Guideline v2.3-final).
  - "REVISE" : Substantive guideline violation detected; reviewer proposes revised
               triplets + error_type + qc_comment.

Modes:
  1) --sample [--seed 42] [--n 200]
     - Reads train_part1_thuan_done.jsonl (584) + train_part2_thuan_done.jsonl (584)
       alongside source_group metadata from their frozen queues.
     - Performs deterministic stratified sampling (100 from train_part1 + 100 from
       train_part2 = 200 total, balanced across source_group x thuan_action).
     - Writes:
       * data/audit/v2_reannotation/queues/qc_200_from_train.jsonl
       * data/audit/v2_reannotation/queues/qc_200_manifest.json (SHA-256 locked)
     - Verifies scripts/audit_index_integrity.py ERROR = 0 on the sampled queue.

  2) --validate <hung_review.jsonl>
     - Verifies exact 200-row 1-to-1 alignment with queues/qc_200_from_train.jsonl
       (qc_id, queue_id, record_id, unmodified text).
     - Enforces qc_verdict in {"ACCEPT", "REVISE"} (explicitly rejecting "CORRECT").
     - For ACCEPT: revised_triplets_semeval_v2 must match thuan_triplets_semeval_v2.
     - For REVISE: error_type in VALID_ERROR_TYPES, non-empty qc_comment, and
       revised_triplets_semeval_v2 must differ from thuan_triplets_semeval_v2.
     - Verifies 0-based contiguous non-overlapping indices, reverse-assertion exact
       match between semeval_v2 and readable, and audit_index_integrity.py ERROR = 0.

  3) --score [--review data/audit/v2_reannotation/hung/qc_200_hung_review.jsonl]
     - Runs --validate first.
     - Computes Expert QC Correction/Revision Rate (raw % + 95% Wilson CI),
       PASS/FAIL against < 5.0% gate, breakdown by error_type / batch / source_group
       / thuan_action, plus triplet-level Pairwise IAA between Thuan & Hung QC.
     - Exports into data/audit/v2_reannotation/adjudicated/:
       * qc_200_metrics.json
       * qc_200_revisions.csv (UTF-8-SIG, every REVISE row + R4 gold ref if overlap,
         ready for Thuan's final confirmation before freezing master_v2_clean_12k7.jsonl).

Usage:
  .\\.venv\\Scripts\\python.exe scripts/dataset/validate_and_score_stage7_qc.py --sample
  .\\.venv\\Scripts\\python.exe scripts/dataset/validate_and_score_stage7_qc.py --validate data/audit/v2_reannotation/hung/qc_200_hung_review.jsonl
  .\\.venv\\Scripts\\python.exe scripts/dataset/validate_and_score_stage7_qc.py --score
"""

import argparse
import ast
import csv
import datetime as dt
import json
import math
import os
import random
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional, Tuple

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from scripts.dataset.compute_iaa_round import (
    Triplet,
    compute_round_iaa,
    format_readable_triplets,
    format_semeval_triplets,
    sha256_file,
)

V2_DIR = os.path.join(ROOT_DIR, "data", "audit", "v2_reannotation")
Q_DIR = os.path.join(V2_DIR, "queues")
THUAN_DIR = os.path.join(V2_DIR, "thuan")
HUNG_DIR = os.path.join(V2_DIR, "hung")
ADJ_DIR = os.path.join(V2_DIR, "adjudicated")
AUDIT_SCRIPT = os.path.join(ROOT_DIR, "scripts", "audit_index_integrity.py")
R4_GOLD = os.path.join(ROOT_DIR, "data", "audit", "iaa_4rounds", "round_4", "r4_gold.txt")

TR1_QUEUE = os.path.join(Q_DIR, "train_part1_thuan_584.jsonl")
TR2_QUEUE = os.path.join(Q_DIR, "train_part2_hung_584.jsonl")
TR1_DONE = os.path.join(THUAN_DIR, "train_part1_thuan_done.jsonl")
TR2_DONE = os.path.join(THUAN_DIR, "train_part2_thuan_done.jsonl")

QC_QUEUE = os.path.join(Q_DIR, "qc_200_from_train.jsonl")
QC_MANIFEST = os.path.join(Q_DIR, "qc_200_manifest.json")
DEFAULT_REVIEW = os.path.join(HUNG_DIR, "qc_200_hung_review.jsonl")

VALID_VERDICTS = {"ACCEPT", "REVISE"}
VALID_ERROR_TYPES = {
    "ASPECT",
    "OPINION_BOUNDARY",
    "SPLIT",
    "POLARITY",
    "EMPTY_GATE",
    "INDEX",
    "MULTIPLE",
}
VALID_POLARITIES = {"NEG", "NEU", "POS"}
GATE_MAX_REVISION_PCT = 5.0


def safe_relpath(path: str) -> str:
    try:
        return os.path.relpath(path, ROOT_DIR).replace("\\", "/")
    except ValueError:
        return os.path.abspath(path).replace("\\", "/")


def wilson_ci_pct(k: int, n: int, z: float = 1.959963984540054) -> Tuple[float, float]:
    if n <= 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * n)) / n)) / denom
    lo = max(0.0, (center - half) * 100.0)
    hi = min(100.0, (center + half) * 100.0)
    return (round(lo, 2), round(hi, 2))


def normalize_triplets(raw_triplets: Any, field_name: str = "revised_triplets_semeval_v2") -> List[Triplet]:
    if not isinstance(raw_triplets, list):
        raise ValueError(f"{field_name} must be a list")
    out: List[Triplet] = []
    for item in raw_triplets:
        if not isinstance(item, (list, tuple)) or len(item) != 3:
            raise ValueError(f"Invalid triplet shape in {field_name}: {item!r}")
        a_idx, o_idx, pol = item
        if not isinstance(a_idx, (list, tuple)) or not isinstance(o_idx, (list, tuple)):
            raise ValueError(f"Aspect/Opinion indices must be lists in {field_name}: {item!r}")
        out.append((tuple(int(x) for x in a_idx), tuple(int(x) for x in o_idx), str(pol).strip()))
    return out


def run_index_audit(rows_text_trips: List[Tuple[str, List[Triplet]]], label: str) -> None:
    lines = [f"{txt}####{[(list(a), list(o), p) for a, o, p in trips]}" for txt, trips in rows_text_trips]
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".txt", delete=False) as tf:
        tf.write("\n".join(lines) + "\n")
        tmp_path = tf.name
    try:
        proc = subprocess.run(
            [sys.executable, AUDIT_SCRIPT, tmp_path],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        if proc.returncode != 0:
            raise ValueError(
                f"audit_index_integrity.py FAILED on {label} (rc={proc.returncode}):\n"
                f"{proc.stdout}\n{proc.stderr}"
            )
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


def allocate_largest_remainder(counts: Dict[Any, int], target_n: int) -> Dict[Any, int]:
    total = sum(counts.values())
    assert total >= target_n, f"Population {total} < target {target_n}"
    exact = {k: (v * target_n) / total for k, v in counts.items()}
    alloc = {k: int(math.floor(x)) for k, x in exact.items()}
    # Guarantee at least 1 sample for rare non-empty strata (e.g., REJECT / KEEP) when possible
    for k, v in counts.items():
        if v > 0 and alloc[k] == 0 and sum(alloc.values()) < target_n:
            alloc[k] = 1
    rem = target_n - sum(alloc.values())
    if rem > 0:
        order = sorted(
            counts.keys(),
            key=lambda k: (-(exact[k] - alloc[k]), -counts[k], str(k)),
        )
        for k in order:
            if rem == 0:
                break
            if alloc[k] < counts[k]:
                alloc[k] += 1
                rem -= 1
    elif rem < 0:
        order = sorted(
            counts.keys(),
            key=lambda k: ((exact[k] - alloc[k]), str(k)),
        )
        for k in order:
            if rem == 0:
                break
            if alloc[k] > 1:
                alloc[k] -= 1
                rem += 1
    assert sum(alloc.values()) == target_n, f"Allocation sum {sum(alloc.values())} != {target_n}"
    return alloc


def sample_qc_200(seed: int = 42, n_total: int = 200) -> Dict[str, Any]:
    assert n_total % 2 == 0, "n_total must be even (split equally across train_part1 and train_part2)"
    per_batch = n_total // 2

    # Load source_group metadata from original frozen queues
    meta_by_qid: Dict[str, Dict[str, Any]] = {}
    for qp in (TR1_QUEUE, TR2_QUEUE):
        with open(qp, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    q = json.loads(line)
                    meta_by_qid[q["queue_id"]] = q

    rng = random.Random(seed)
    selected: List[Dict[str, Any]] = []
    stratum_summary: Dict[str, Dict[str, int]] = {}

    for batch_name, done_path in (("train_part1", TR1_DONE), ("train_part2", TR2_DONE)):
        with open(done_path, "r", encoding="utf-8") as f:
            rows = [json.loads(line) for line in f if line.strip()]
        assert len(rows) == 584, f"Expected 584 rows in {done_path}, got {len(rows)}"

        buckets: Dict[Tuple[str, str], List[Dict[str, Any]]] = defaultdict(list)
        for r in rows:
            qmeta = meta_by_qid[r["queue_id"]]
            sg = qmeta.get("source_group", "unknown")
            act = r["action"]
            enriched = dict(r)
            enriched["_train_batch"] = batch_name
            enriched["_source_group"] = sg
            buckets[(sg, act)].append(enriched)

        counts = {k: len(v) for k, v in buckets.items()}
        alloc = allocate_largest_remainder(counts, per_batch)
        stratum_summary[batch_name] = {f"{k[0]}|{k[1]}": alloc[k] for k in sorted(alloc)}

        for k in sorted(buckets.keys()):
            pool = sorted(buckets[k], key=lambda x: x["queue_id"])
            chosen = rng.sample(pool, alloc[k])
            selected.extend(chosen)

    assert len(selected) == n_total
    assert len({r["record_id"] for r in selected}) == n_total, "Duplicate record_id sampled!"

    # Deterministic shuffle so train_part1 & train_part2 are interleaved evenly
    selected.sort(key=lambda x: x["queue_id"])
    rng.shuffle(selected)

    out_records: List[Dict[str, Any]] = []
    audit_payload: List[Tuple[str, List[Triplet]]] = []
    for idx, r in enumerate(selected, 1):
        rec = {
            "qc_id": f"QC_{idx:03d}",
            "queue_id": r["queue_id"],
            "record_id": r["record_id"],
            "master_line_idx": r["master_line_idx"],
            "split": r["split"],
            "train_batch": r["_train_batch"],
            "source_group": r["_source_group"],
            "text": r["text"],
            "thuan_action": r["action"],
            "thuan_reason": r["reason"],
            "thuan_triplets_semeval_v2": r["new_triplets_semeval_v2"],
            "thuan_triplets_readable": r["new_triplets_readable"],
        }
        out_records.append(rec)
        audit_payload.append((rec["text"], normalize_triplets(rec["thuan_triplets_semeval_v2"], "thuan_triplets_semeval_v2")))

    # Verify ERROR=0 on sampled 200 records before writing
    run_index_audit(audit_payload, "qc_200_from_train")

    os.makedirs(Q_DIR, exist_ok=True)
    with open(QC_QUEUE, "w", encoding="utf-8", newline="\n") as f:
        for rec in out_records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    batch_c = Counter(r["train_batch"] for r in out_records)
    sg_c = Counter(r["source_group"] for r in out_records)
    act_c = Counter(r["thuan_action"] for r in out_records)
    pol_c = Counter(t["polarity"] for r in out_records for t in r["thuan_triplets_readable"])

    manifest = {
        "created_at": dt.datetime.now().isoformat(timespec="seconds"),
        "stage": "Stage [7] Independent Expert QC (Polish-ASTE < 5.0% Revision Rate Gate)",
        "guideline_version": "v2.3-final (frozen)",
        "seed": seed,
        "n_total": n_total,
        "verdict_convention": {
            "ACCEPT": "Accepted as-is (conforms to frozen Guideline v2.3-final)",
            "REVISE": "Substantive guideline violation detected; reviewer proposes revised triplets",
        },
        "inputs": {
            "train_part1_thuan_done": {
                "path": safe_relpath(TR1_DONE),
                "sha256": sha256_file(TR1_DONE),
            },
            "train_part2_thuan_done": {
                "path": safe_relpath(TR2_DONE),
                "sha256": sha256_file(TR2_DONE),
            },
        },
        "output": {
            "path": safe_relpath(QC_QUEUE),
            "sha256": sha256_file(QC_QUEUE),
            "n_records": len(out_records),
            "audit_index_integrity": "ERROR=0",
        },
        "distribution": {
            "by_train_batch": dict(batch_c),
            "by_source_group": dict(sg_c),
            "by_thuan_action": dict(act_c),
            "by_polarity": dict(pol_c),
            "total_triplets": sum(len(r["thuan_triplets_readable"]) for r in out_records),
            "empty_sentences": sum(1 for r in out_records if not r["thuan_triplets_readable"]),
            "strata": stratum_summary,
        },
    }
    with open(QC_MANIFEST, "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
        f.write("\n")

    return manifest


def validate_qc_review(review_path: str, run_external_audit: bool = True) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], Dict[str, Any]]:
    if not os.path.exists(QC_QUEUE):
        raise FileNotFoundError(f"QC queue not found: {QC_QUEUE}. Run --sample first.")
    if not os.path.exists(review_path):
        raise FileNotFoundError(f"QC review file not found: {review_path}")

    with open(QC_QUEUE, "r", encoding="utf-8") as f:
        qrows = [json.loads(line) for line in f if line.strip()]
    with open(review_path, "r", encoding="utf-8") as f:
        rrows = [json.loads(line) for line in f if line.strip()]

    if len(rrows) != len(qrows):
        raise ValueError(f"Line count mismatch: expected {len(qrows)}, got {len(rrows)} in {review_path}")

    errors: List[str] = []
    audit_payload: List[Tuple[str, List[Triplet]]] = []
    verdict_c = Counter()
    err_type_c = Counter()
    pol_c = Counter()
    total_trips = 0

    for line_no, (q, r) in enumerate(zip(qrows, rrows), 1):
        prefix = f"Line {line_no} ({q['qc_id']} / {q['queue_id']})"
        for fld in ("qc_id", "queue_id", "record_id", "text"):
            if r.get(fld) != q.get(fld):
                errors.append(f"{prefix}: field {fld!r} mismatch (expected {q.get(fld)!r}, got {r.get(fld)!r})")

        verdict = str(r.get("qc_verdict", "")).strip().upper()
        if verdict == "CORRECT":
            errors.append(
                f"{prefix}: invalid qc_verdict='CORRECT' (ambiguous word!). "
                f"Use 'ACCEPT' (keep as-is) or 'REVISE' (propose fix)."
            )
            continue
        if verdict not in VALID_VERDICTS:
            errors.append(f"{prefix}: qc_verdict must be 'ACCEPT' or 'REVISE', got {verdict!r}")
            continue
        verdict_c[verdict] += 1

        comment = str(r.get("qc_comment", "")).strip()
        err_type_raw = r.get("error_type")
        err_type = "" if err_type_raw is None else str(err_type_raw).strip().upper()

        try:
            thuan_t = normalize_triplets(q["thuan_triplets_semeval_v2"], "thuan_triplets_semeval_v2")
            rev_t = normalize_triplets(r.get("revised_triplets_semeval_v2"), "revised_triplets_semeval_v2")
        except ValueError as exc:
            errors.append(f"{prefix}: {exc}")
            continue

        toks = q["text"].split()
        n_toks = len(toks)
        rev_rd = r.get("revised_triplets_readable")
        if not isinstance(rev_rd, list) or len(rev_rd) != len(rev_t):
            errors.append(f"{prefix}: revised_triplets_readable must be a list matching revised_triplets_semeval_v2 length")
            continue

        # Validate index bounds, contiguity, non-overlap, polarity, reverse assertion
        for ti, ((a_idx, o_idx, pol), rd_obj) in enumerate(zip(rev_t, rev_rd), 1):
            if pol not in VALID_POLARITIES:
                errors.append(f"{prefix} triplet #{ti}: invalid polarity {pol!r}")
            for kind, idxs in (("aspect", a_idx), ("opinion", o_idx)):
                if not idxs:
                    errors.append(f"{prefix} triplet #{ti}: empty {kind} indices")
                elif any(i < 0 or i >= n_toks for i in idxs):
                    errors.append(f"{prefix} triplet #{ti}: {kind} index out of range [0, {n_toks - 1}]: {idxs}")
                elif list(idxs) != list(range(idxs[0], idxs[-1] + 1)):
                    errors.append(f"{prefix} triplet #{ti}: non-contiguous {kind} indices: {idxs}")
            if set(a_idx) & set(o_idx):
                errors.append(f"{prefix} triplet #{ti}: aspect & opinion overlap ({a_idx} vs {o_idx})")
            if not errors:
                exp_a = " ".join(toks[i] for i in a_idx)
                exp_o = " ".join(toks[i] for i in o_idx)
                if rd_obj.get("aspect") != exp_a or rd_obj.get("opinion") != exp_o or rd_obj.get("polarity") != pol:
                    errors.append(
                        f"{prefix} triplet #{ti}: readable mismatch vs indices "
                        f"(expected ({exp_a!r}, {exp_o!r}, {pol!r}), got ({rd_obj.get('aspect')!r}, {rd_obj.get('opinion')!r}, {rd_obj.get('polarity')!r}))"
                    )
                if rd_obj.get("aspect_indices") != list(a_idx) or rd_obj.get("opinion_indices") != list(o_idx):
                    errors.append(f"{prefix} triplet #{ti}: readable *_indices mismatch vs semeval_v2")
            pol_c[pol] += 1
            total_trips += 1

        # Verdict consistency checks
        same_as_thuan = sorted(rev_t) == sorted(thuan_t)
        if verdict == "ACCEPT":
            if not same_as_thuan:
                errors.append(f"{prefix}: qc_verdict='ACCEPT' but revised_triplets_semeval_v2 differs from thuan_triplets_semeval_v2")
            if err_type not in ("", "NONE", "NULL"):
                errors.append(f"{prefix}: qc_verdict='ACCEPT' should have error_type=null/'NONE', got {err_type!r}")
        elif verdict == "REVISE":
            if same_as_thuan:
                errors.append(f"{prefix}: qc_verdict='REVISE' but revised_triplets_semeval_v2 is identical to thuan_triplets_semeval_v2")
            if err_type not in VALID_ERROR_TYPES:
                errors.append(f"{prefix}: qc_verdict='REVISE' requires error_type in {sorted(VALID_ERROR_TYPES)}, got {err_type!r}")
            else:
                err_type_c[err_type] += 1
            if len(comment) < 8:
                errors.append(f"{prefix}: qc_verdict='REVISE' requires a clear qc_comment (>= 8 chars), got {comment!r}")

        audit_payload.append((q["text"], rev_t))

    if errors:
        preview = "\n  - ".join(errors[:25])
        more = f"\n  ... (+{len(errors) - 25} more)" if len(errors) > 25 else ""
        raise ValueError(f"Validation FAILED with {len(errors)} error(s):\n  - {preview}{more}")

    if run_external_audit:
        run_index_audit(audit_payload, safe_relpath(review_path))

    n_total = len(rrows)
    n_revise = verdict_c["REVISE"]
    rev_pct = round(n_revise / n_total * 100.0, 2)
    diag = {
        "file": safe_relpath(review_path),
        "sha256": sha256_file(review_path),
        "n_sentences": n_total,
        "verdict_counts": {"ACCEPT": verdict_c["ACCEPT"], "REVISE": n_revise},
        "raw_qc_revision_rate_pct": rev_pct,
        "raw_qc_revision_wilson_95_ci_pct": list(wilson_ci_pct(n_revise, n_total)),
        "gate_threshold_pct": GATE_MAX_REVISION_PCT,
        "raw_gate_pass": rev_pct < GATE_MAX_REVISION_PCT,
        "error_type_counts": dict(err_type_c),
        "total_triplets": total_trips,
        "polarity_counts": dict(pol_c),
        "audit_index_integrity": "ERROR=0",
    }
    return qrows, rrows, diag


def load_r4_gold_map() -> Dict[str, Tuple[str, str]]:
    out: Dict[str, Tuple[str, str]] = {}
    if not os.path.exists(R4_GOLD):
        return out
    with open(R4_GOLD, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f, 1):
            if "####" not in line:
                continue
            txt, rhs = line.rstrip("\n").split("####", 1)
            trips = [(tuple(a), tuple(o), p) for a, o, p in ast.literal_eval(rhs.strip())]
            out[txt.strip()] = (f"R4_{idx:03d}", format_readable_triplets(txt.split(), trips))
    return out


def score_qc_review(review_path: str) -> Dict[str, Any]:
    qrows, rrows, diag = validate_qc_review(review_path, run_external_audit=True)
    r4_map = load_r4_gold_map()

    texts = [q["text"] for q in qrows]
    thuan_sets = [normalize_triplets(q["thuan_triplets_semeval_v2"], "thuan_triplets_semeval_v2") for q in qrows]
    hung_sets = [normalize_triplets(r["revised_triplets_semeval_v2"], "revised_triplets_semeval_v2") for r in rrows]

    ann_a = [(txt, txt.split(), tt) for txt, tt in zip(texts, thuan_sets)]
    ann_b = [(txt, txt.split(), ht) for txt, ht in zip(texts, hung_sets)]
    blind_proxy = [
        {"pilot_id": q["qc_id"], "record_id": q["record_id"], "text": q["text"]}
        for q in qrows
    ]
    iaa_metrics, _ = compute_round_iaa(ann_a, ann_b, blind_rows=blind_proxy)

    by_batch = Counter()
    by_sg = Counter()
    by_act = Counter()
    revisions_csv_rows = []
    for q, r, tt, ht in zip(qrows, rrows, thuan_sets, hung_sets):
        if r["qc_verdict"].strip().upper() == "REVISE":
            by_batch[q["train_batch"]] += 1
            by_sg[q["source_group"]] += 1
            by_act[q["thuan_action"]] += 1
            r4_ref = ""
            if q["text"].strip() in r4_map:
                r4_id, r4_rd = r4_map[q["text"].strip()]
                r4_ref = f"[{r4_id}] {r4_rd}"
            revisions_csv_rows.append(
                {
                    "qc_id": q["qc_id"],
                    "queue_id": q["queue_id"],
                    "record_id": q["record_id"],
                    "train_batch": q["train_batch"],
                    "source_group": q["source_group"],
                    "thuan_action": q["thuan_action"],
                    "error_type": r.get("error_type", ""),
                    "text": q["text"],
                    "thuan_readable": format_readable_triplets(q["text"].split(), tt),
                    "thuan_semeval_v2": format_semeval_triplets(tt),
                    "thuan_reason": q["thuan_reason"],
                    "hung_revised_readable": format_readable_triplets(q["text"].split(), ht),
                    "hung_revised_semeval_v2": format_semeval_triplets(ht),
                    "hung_qc_comment": r.get("qc_comment", ""),
                    "r4_gold_ref": r4_ref,
                    "final_decision": "",
                    "adjudication_notes": "",
                }
            )

    os.makedirs(ADJ_DIR, exist_ok=True)
    metrics_path = os.path.join(ADJ_DIR, "qc_200_metrics.json")
    revisions_csv_path = os.path.join(ADJ_DIR, "qc_200_revisions.csv")

    report = {
        "scored_at": dt.datetime.now().isoformat(timespec="seconds"),
        "stage": "Stage [7] Independent Expert QC (N=200 from train_1168)",
        "guideline_version": "v2.3-final (frozen)",
        "queue_file": safe_relpath(QC_QUEUE),
        "queue_sha256": sha256_file(QC_QUEUE),
        "review_diagnostics": diag,
        "revisions_breakdown": {
            "by_train_batch": dict(by_batch),
            "by_source_group": dict(by_sg),
            "by_thuan_action": dict(by_act),
        },
        "pairwise_agreement_thuan_vs_hung_qc": iaa_metrics,
        "revisions_csv": safe_relpath(revisions_csv_path),
    }

    with open(metrics_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
        f.write("\n")

    fieldnames = [
        "qc_id",
        "queue_id",
        "record_id",
        "train_batch",
        "source_group",
        "thuan_action",
        "error_type",
        "text",
        "thuan_readable",
        "thuan_semeval_v2",
        "thuan_reason",
        "hung_revised_readable",
        "hung_revised_semeval_v2",
        "hung_qc_comment",
        "r4_gold_ref",
        "final_decision",
        "adjudication_notes",
    ]
    with open(revisions_csv_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(revisions_csv_rows)

    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage [7] Expert QC 200 Sampler, Validator & Scorer")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--sample", action="store_true", help="Sample 200 stratified train sentences into queues/qc_200_from_train.jsonl")
    group.add_argument("--validate", metavar="REVIEW_JSONL", help="Validate Hung's QC review JSONL (requires ERROR=0)")
    group.add_argument("--score", action="store_true", help="Validate and score Hung's QC review, exporting metrics + revisions CSV")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for --sample (default: 42)")
    parser.add_argument("--n", type=int, default=200, help="Number of QC sentences for --sample (default: 200)")
    parser.add_argument("--review", default=DEFAULT_REVIEW, help="Review JSONL path for --score")
    args = parser.parse_args()

    if args.sample:
        manifest = sample_qc_200(seed=args.seed, n_total=args.n)
        print("=" * 76)
        print(f"STAGE [7] QC QUEUE GENERATED (ERROR = 0) — {manifest['output']['path']}")
        print("=" * 76)
        print(json.dumps(manifest, ensure_ascii=False, indent=2))
    elif args.validate:
        _, _, diag = validate_qc_review(args.validate, run_external_audit=True)
        print("=" * 76)
        print(f"STAGE [7] QC VALIDATION PASSED (ERROR = 0) — {diag['file']}")
        print("=" * 76)
        print(json.dumps(diag, ensure_ascii=False, indent=2))
    elif args.score:
        report = score_qc_review(args.review)
        diag = report["review_diagnostics"]
        print("=" * 76)
        print(
            f"STAGE [7] EXPERT QC SCORED — Revision Rate = {diag['raw_qc_revision_rate_pct']:.2f}% "
            f"({diag['verdict_counts']['REVISE']}/{diag['n_sentences']}) | "
            f"Gate < 5.0%: {'PASS' if diag['raw_gate_pass'] else 'NEEDS REVIEW'}"
        )
        print("=" * 76)
        print(json.dumps(diag, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
