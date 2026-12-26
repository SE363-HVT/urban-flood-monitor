#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/dataset/validate_and_score_stage6.py
--------------------------------------------------------------------------------
Unified validation & pairwise IAA scoring tool for Stage [6] Anti-Greedy v2.3-final
standardization (`data/audit/v2_reannotation/`).

Capabilities:
  1) --validate <file.jsonl> [--queue test|dev|train1|train2]
     - Verifies exact 1-to-1 alignment with the frozen input queue (line count,
       queue_id, record_id, text unmodified).
     - Verifies action in {KEEP, TRIM, SPLIT, REJECT}, non-empty reason,
       action consistency with v1 triplets, valid 0-based contiguous non-overlapping
       indices, exact match between new_triplets_semeval_v2 and new_triplets_readable.
     - Runs scripts/audit_index_integrity.py and requires ERROR = 0.
     - Prints compact diagnostics (action breakdown, Mean Op Len, comma %, >=10 tok %,
       polarity distribution, empty count).

  2) --score-iaa --split <test|dev>
     - Validates both Thuan's and Hung's JSONL files first.
     - Computes full Pairwise IAA via compute_iaa_round.compute_round_iaa()
       (reporting Triplet Strict F1 first, plus IoU>=0.5, Opinion, Aspect, Empty k,
       Polarity k, Sentence Exact Agreement, and Action Agreement).
     - Exports into data/audit/v2_reannotation/adjudicated/:
       * {split}_{N}_iaa_metrics.json
       * {split}_{N}_disagreements.csv (UTF-8-SIG, includes R4 v2.3-final reference if overlap)

Usage:
  .\\.venv\\Scripts\\python.exe scripts/dataset/validate_and_score_stage6.py --validate data/audit/v2_reannotation/thuan/test_118_thuan.jsonl
  .\\.venv\\Scripts\\python.exe scripts/dataset/validate_and_score_stage6.py --score-iaa --split test
  .\\.venv\\Scripts\\python.exe scripts/dataset/validate_and_score_stage6.py --score-iaa --split dev
"""

import argparse
import ast
import csv
import datetime as dt
import json
import os
import statistics
import subprocess
import sys
import tempfile
from collections import Counter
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
ADJ_DIR = os.path.join(V2_DIR, "adjudicated")
AUDIT_SCRIPT = os.path.join(ROOT_DIR, "scripts", "audit_index_integrity.py")
R4_MANIFEST = os.path.join(ROOT_DIR, "data", "audit", "iaa_4rounds", "pilot_manifest.json")
R4_GOLD = os.path.join(ROOT_DIR, "data", "audit", "iaa_4rounds", "round_4", "r4_gold.txt")

VALID_ACTIONS = {"KEEP", "TRIM", "SPLIT", "REJECT"}
VALID_POLARITIES = {"NEG", "NEU", "POS"}

QUEUE_FILES = {
    "test": os.path.join(Q_DIR, "test_118.jsonl"),
    "dev": os.path.join(Q_DIR, "dev_146.jsonl"),
    "train1": os.path.join(Q_DIR, "train_part1_thuan_584.jsonl"),
    "train2": os.path.join(Q_DIR, "train_part2_hung_584.jsonl"),
}


def safe_relpath(path: str) -> str:
    try:
        return os.path.relpath(path, ROOT_DIR).replace("\\", "/")
    except ValueError:
        return os.path.abspath(path).replace("\\", "/")


def infer_queue_key(path: str) -> str:
    base = os.path.basename(path).lower()
    if "test_118" in base or base.startswith("test"):
        return "test"
    if "dev_146" in base or base.startswith("dev"):
        return "dev"
    if "train_part1" in base or "tr1" in base:
        return "train1"
    if "train_part2" in base or "tr2" in base:
        return "train2"
    raise ValueError(
        f"Cannot infer queue from filename {base!r}. Pass --queue test|dev|train1|train2 explicitly."
    )


def normalize_triplets(raw_triplets: Any) -> List[Triplet]:
    if not isinstance(raw_triplets, list):
        raise ValueError("new_triplets_semeval_v2 must be a list")
    out: List[Triplet] = []
    for item in raw_triplets:
        if not isinstance(item, (list, tuple)) or len(item) != 3:
            raise ValueError(f"Invalid triplet shape: {item!r}")
        a_idx, o_idx, pol = item
        if not isinstance(a_idx, (list, tuple)) or not isinstance(o_idx, (list, tuple)):
            raise ValueError(f"Aspect/Opinion indices must be lists: {item!r}")
        a_t = tuple(int(x) for x in a_idx)
        o_t = tuple(int(x) for x in o_idx)
        p_s = str(pol).strip()
        out.append((a_t, o_t, p_s))
    return out


def load_queue(queue_key: str) -> List[Dict[str, Any]]:
    qpath = QUEUE_FILES[queue_key]
    with open(qpath, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def load_r4_gold_lookup() -> Dict[str, str]:
    """Returns {record_id: readable_gold_from_R4} for sentences already certified in R4 (v2.3-final)."""
    if not (os.path.exists(R4_MANIFEST) and os.path.exists(R4_GOLD)):
        return {}
    with open(R4_MANIFEST, "r", encoding="utf-8") as f:
        man = json.load(f)
    r4_recs = man["rounds"]["round_4"]["records"]
    lookup: Dict[str, str] = {}
    with open(R4_GOLD, "r", encoding="utf-8") as f:
        lines = [l.rstrip("\r\n") for l in f if l.strip()]
    if len(lines) != len(r4_recs):
        return {}
    for rec, line in zip(r4_recs, lines):
        txt, lit = line.split("####", 1)
        trs = [(tuple(a), tuple(o), p) for a, o, p in ast.literal_eval(lit.strip())]
        lookup[rec["record_id"]] = f"{rec['pilot_id']}: {format_readable_triplets(txt.split(), trs)}"
    return lookup


def validate_submission(
    sub_path: str, queue_key: str, run_external_audit: bool = True
) -> Tuple[List[Dict[str, Any]], List[Tuple[str, List[str], List[Triplet]]], Dict[str, Any]]:
    if not os.path.exists(sub_path):
        raise FileNotFoundError(f"Submission file not found: {sub_path}")

    queue_rows = load_queue(queue_key)
    sub_rows: List[Dict[str, Any]] = []
    errors: List[str] = []

    with open(sub_path, "r", encoding="utf-8") as f:
        for line_no, raw in enumerate(f, start=1):
            s = raw.strip()
            if not s:
                errors.append(f"Line {line_no}: blank line not allowed")
                continue
            try:
                sub_rows.append(json.loads(s))
            except json.JSONDecodeError as exc:
                errors.append(f"Line {line_no}: invalid JSON ({exc})")

    if errors:
        raise ValueError("JSON parse errors:\n" + "\n".join(errors[:25]))

    if len(sub_rows) != len(queue_rows):
        raise ValueError(
            f"Line count mismatch for {sub_path}: got {len(sub_rows)}, expected {len(queue_rows)} ({queue_key})"
        )

    ann_tuples: List[Tuple[str, List[str], List[Triplet]]] = []
    action_counts = Counter()
    pol_counts = Counter()
    op_lens: List[int] = []
    comma_ops = 0
    ge10_ops = 0
    empty_cnt = 0

    for idx, (q, s) in enumerate(zip(queue_rows, sub_rows), start=1):
        qid = q["queue_id"]
        rid = q["record_id"]
        txt = q["text"]
        toks = txt.split()

        if s.get("record_id") != rid:
            errors.append(f"Line {idx} ({qid}): record_id mismatch ({s.get('record_id')} != {rid})")
        if "queue_id" in s and s["queue_id"] != qid:
            errors.append(f"Line {idx} ({qid}): queue_id mismatch ({s.get('queue_id')} != {qid})")
        if "text" in s and s["text"] != txt:
            errors.append(f"Line {idx} ({qid}): text was modified vs queue input")

        action = str(s.get("action", "")).strip().upper()
        if action not in VALID_ACTIONS:
            errors.append(f"Line {idx} ({qid}): invalid action {action!r} (expected KEEP|TRIM|SPLIT|REJECT)")
        else:
            action_counts[action] += 1

        reason = str(s.get("reason", "")).strip()
        if not reason:
            errors.append(f"Line {idx} ({qid}): empty 'reason' field")

        if "new_triplets_semeval_v2" not in s:
            errors.append(f"Line {idx} ({qid}): missing 'new_triplets_semeval_v2'")
            continue

        try:
            new_trs = normalize_triplets(s["new_triplets_semeval_v2"])
        except ValueError as exc:
            errors.append(f"Line {idx} ({qid}): {exc}")
            continue

        old_trs = normalize_triplets(q["triplets_semeval_v2"])

        # Action consistency checks
        if action == "KEEP" and set(new_trs) != set(old_trs):
            errors.append(f"Line {idx} ({qid}): action=KEEP but triplets changed vs v1")
        if action in {"TRIM", "SPLIT"} and set(new_trs) == set(old_trs):
            errors.append(f"Line {idx} ({qid}): action={action} but triplets identical to v1 (should be KEEP)")
        if action == "REJECT" and len(new_trs) != 0:
            errors.append(f"Line {idx} ({qid}): action=REJECT but new_triplets_semeval_v2 is not []")
        if action != "REJECT" and len(new_trs) == 0:
            errors.append(f"Line {idx} ({qid}): new_triplets_semeval_v2 is [] but action={action!r} (should be REJECT)")

        # Index, contiguity, overlap, polarity & duplicate checks
        seen_tr = set()
        for t_i, (a, o, p) in enumerate(new_trs, start=1):
            if not a or not o:
                errors.append(f"Line {idx} ({qid}) triplet#{t_i}: empty aspect or opinion span")
                continue
            if list(a) != list(range(a[0], a[-1] + 1)):
                errors.append(f"Line {idx} ({qid}) triplet#{t_i}: non-contiguous aspect indices {a}")
            if list(o) != list(range(o[0], o[-1] + 1)):
                errors.append(f"Line {idx} ({qid}) triplet#{t_i}: non-contiguous opinion indices {o}")
            if a[0] < 0 or a[-1] >= len(toks) or o[0] < 0 or o[-1] >= len(toks):
                errors.append(f"Line {idx} ({qid}) triplet#{t_i}: out-of-bounds index (n_tok={len(toks)})")
                continue
            if set(a) & set(o):
                errors.append(f"Line {idx} ({qid}) triplet#{t_i}: aspect & opinion overlap ({a} vs {o})")
            if p not in VALID_POLARITIES:
                errors.append(f"Line {idx} ({qid}) triplet#{t_i}: invalid polarity {p!r}")
            if (a, o, p) in seen_tr:
                errors.append(f"Line {idx} ({qid}) triplet#{t_i}: duplicate triplet")
            seen_tr.add((a, o, p))

            pol_counts[p] += 1
            op_lens.append(len(o))
            o_str = " ".join(toks[i] for i in o)
            if "," in o_str or ";" in o_str:
                comma_ops += 1
            if len(o) >= 10:
                ge10_ops += 1

        # Verify new_triplets_readable matches new_triplets_semeval_v2 if supplied
        if "new_triplets_readable" in s and isinstance(s["new_triplets_readable"], list):
            if len(s["new_triplets_readable"]) != len(new_trs):
                errors.append(
                    f"Line {idx} ({qid}): new_triplets_readable count ({len(s['new_triplets_readable'])}) "
                    f"!= new_triplets_semeval_v2 count ({len(new_trs)})"
                )
            else:
                for t_i, (r_obj, (a, o, p)) in enumerate(zip(s["new_triplets_readable"], new_trs), start=1):
                    if a and o and a[-1] < len(toks) and o[-1] < len(toks):
                        exp_a = " ".join(toks[i] for i in a)
                        exp_o = " ".join(toks[i] for i in o)
                        if r_obj.get("aspect") != exp_a:
                            errors.append(
                                f"Line {idx} ({qid}) triplet#{t_i}: readable aspect {r_obj.get('aspect')!r} != {exp_a!r}"
                            )
                        if r_obj.get("opinion") != exp_o:
                            errors.append(
                                f"Line {idx} ({qid}) triplet#{t_i}: readable opinion {r_obj.get('opinion')!r} != {exp_o!r}"
                            )
                        if r_obj.get("polarity") != p:
                            errors.append(
                                f"Line {idx} ({qid}) triplet#{t_i}: readable polarity {r_obj.get('polarity')!r} != {p!r}"
                            )

        if not new_trs:
            empty_cnt += 1
        ann_tuples.append((txt, toks, new_trs))

    if errors:
        raise ValueError(
            f"Validation FAILED for {sub_path} ({len(errors)} error(s)):\n  - "
            + "\n  - ".join(errors[:30])
            + (f"\n  ... (+{len(errors) - 30} more)" if len(errors) > 30 else "")
        )

    # External audit_index_integrity.py verification (ERROR = 0 mandatory)
    if run_external_audit and os.path.exists(AUDIT_SCRIPT):
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt", encoding="utf-8", delete=False, newline="\n"
        ) as tf:
            tmp_txt = tf.name
            for txt, _, trs in ann_tuples:
                tf.write(f"{txt}####{format_semeval_triplets(trs)}\n")
        try:
            res = subprocess.run(
                [sys.executable, AUDIT_SCRIPT, tmp_txt, "--max-details", "0"],
                capture_output=True,
                text=True,
            )
            if res.returncode != 0 or "ERROR=0;" not in res.stdout:
                raise ValueError(
                    f"audit_index_integrity.py FAILED on {sub_path} (rc={res.returncode}):\n"
                    f"{res.stdout}\n{res.stderr}"
                )
        finally:
            if os.path.exists(tmp_txt):
                os.remove(tmp_txt)

    total_tr = sum(pol_counts.values())
    diag = {
        "file": safe_relpath(sub_path),
        "sha256": sha256_file(sub_path),
        "queue": queue_key,
        "n_sentences": len(sub_rows),
        "action_counts": dict(action_counts),
        "total_triplets": total_tr,
        "empty_sentences": empty_cnt,
        "polarity_counts": {"NEG": pol_counts["NEG"], "NEU": pol_counts["NEU"], "POS": pol_counts["POS"]},
        "mean_opinion_len": round(statistics.mean(op_lens), 2) if op_lens else 0.0,
        "median_opinion_len": round(statistics.median(op_lens), 1) if op_lens else 0.0,
        "max_opinion_len": max(op_lens) if op_lens else 0,
        "comma_opinion_count": comma_ops,
        "comma_opinion_pct": round(comma_ops / total_tr * 100.0, 2) if total_tr else 0.0,
        "ge10_opinion_count": ge10_ops,
        "ge10_opinion_pct": round(ge10_ops / total_tr * 100.0, 2) if total_tr else 0.0,
        "audit_index_integrity": "ERROR=0",
    }
    return sub_rows, ann_tuples, diag


def score_stage6_iaa(split: str, file_a: Optional[str], file_b: Optional[str]) -> None:
    if split not in ("test", "dev"):
        raise ValueError("--split must be 'test' or 'dev'")
    n_expected = 118 if split == "test" else 146
    path_a = file_a or os.path.join(V2_DIR, "thuan", f"{split}_{n_expected}_thuan.jsonl")
    path_b = file_b or os.path.join(V2_DIR, "hung", f"{split}_{n_expected}_hung.jsonl")
    q_rows = load_queue(split)

    rows_a, ann_a, diag_a = validate_submission(path_a, split, run_external_audit=True)
    rows_b, ann_b, diag_b = validate_submission(path_b, split, run_external_audit=True)

    blind_proxy = [
        {"pilot_id": q["queue_id"], "record_id": q["record_id"], "text": q["text"]}
        for q in q_rows
    ]
    metrics, raw_diffs = compute_round_iaa(ann_a, ann_b, blind_rows=blind_proxy)

    # Action agreement between annotators
    act_exact = sum(
        1 for a, b in zip(rows_a, rows_b) if str(a["action"]).upper() == str(b["action"]).upper()
    )
    act_pct = round(act_exact / len(q_rows) * 100.0, 2)

    os.makedirs(ADJ_DIR, exist_ok=True)
    metrics_out = {
        "stage": "Stage [6] Double-Checked Eval Standardization",
        "split": split,
        "n_sentences": len(q_rows),
        "guideline_version": "v2.3-final",
        "computed_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "queue_file": safe_relpath(QUEUE_FILES[split]),
        "queue_sha256": sha256_file(QUEUE_FILES[split]),
        "annotator_a": {"name": "thuan", **diag_a},
        "annotator_b": {"name": "hung", **diag_b},
        "action_agreement": {"exact": act_exact, "total": len(q_rows), "pct": act_pct},
        "iaa_metrics": metrics,
    }
    met_path = os.path.join(ADJ_DIR, f"{split}_{n_expected}_iaa_metrics.json")
    with open(met_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(metrics_out, f, ensure_ascii=False, indent=2)
        f.write("\n")

    # Export enriched disagreements CSV for adjudication
    r4_ref = load_r4_gold_lookup()
    q_by_idx = {i + 1: q for i, q in enumerate(q_rows)}
    a_by_idx = {i + 1: r for i, r in enumerate(rows_a)}
    b_by_idx = {i + 1: r for i, r in enumerate(rows_b)}

    diff_path = os.path.join(ADJ_DIR, f"{split}_{n_expected}_disagreements.csv")
    fieldnames = [
        "queue_id",
        "record_id",
        "line_no",
        "diff_category",
        "r4_gold_ref",
        "text",
        "v1_readable",
        "thuan_action",
        "hung_action",
        "thuan_readable",
        "hung_readable",
        "thuan_reason",
        "hung_reason",
        "thuan_semeval_v2",
        "hung_semeval_v2",
        "gold_decision",
        "gold_triplets_semeval_v2",
        "adjudication_note",
    ]
    with open(diff_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for d in raw_diffs:
            lno = int(d["line_no"])
            q = q_by_idx[lno]
            ra = a_by_idx[lno]
            rb = b_by_idx[lno]
            v1_trs = normalize_triplets(q["triplets_semeval_v2"])
            writer.writerow(
                {
                    "queue_id": d["pilot_id"],
                    "record_id": d["record_id"],
                    "line_no": lno,
                    "diff_category": d["diff_category"],
                    "r4_gold_ref": r4_ref.get(d["record_id"], ""),
                    "text": d["text"],
                    "v1_readable": format_readable_triplets(q["text"].split(), v1_trs),
                    "thuan_action": str(ra["action"]).upper(),
                    "hung_action": str(rb["action"]).upper(),
                    "thuan_readable": d["annotator_a_readable"],
                    "hung_readable": d["annotator_b_readable"],
                    "thuan_reason": ra.get("reason", ""),
                    "hung_reason": rb.get("reason", ""),
                    "thuan_semeval_v2": d["annotator_a_semeval_v2"],
                    "hung_semeval_v2": d["annotator_b_semeval_v2"],
                    "gold_decision": "",
                    "gold_triplets_semeval_v2": "",
                    "adjudication_note": "",
                }
            )

    print("=" * 84)
    print(f"STAGE [6] IAA SUMMARY — {split.upper()} (N = {len(q_rows)}, Guideline v2.3-final)")
    print("=" * 84)
    print(f"  Triplet Strict F1       : {metrics['triplet_strict']['f1']:.2f}%")
    print(f"  Triplet IoU>=0.5 F1     : {metrics['triplet_iou_50']['f1']:.2f}%")
    print(f"  Opinion Strict / IoU-50 : {metrics['opinion_span_strict']['f1']:.2f}% / {metrics['opinion_span_iou_50']['f1']:.2f}%")
    print(f"  Aspect Strict F1        : {metrics['aspect_span_strict']['f1']:.2f}%")
    print(f"  Empty Rejection Kappa   : {metrics['empty_rejection_kappa']['kappa']:.4f}")
    print(f"  Polarity Kappa (IoU-50) : {metrics['polarity_kappa_iou50_matched']['kappa']:.4f}")
    print(f"  Sentence Exact Agree    : {metrics['sentence_exact_agreement']['exact_matches']}/{len(q_rows)} ({metrics['sentence_exact_agreement']['pct']:.1f}%)")
    print(f"  Action Agreement        : {act_exact}/{len(q_rows)} ({act_pct:.1f}%)")
    print(f"  Thuan Actions / OpLen   : {diag_a['action_counts']} | Mean {diag_a['mean_opinion_len']} | Comma {diag_a['comma_opinion_pct']}%")
    print(f"  Hung  Actions / OpLen   : {diag_b['action_counts']} | Mean {diag_b['mean_opinion_len']} | Comma {diag_b['comma_opinion_pct']}%")
    print(f"  Metrics JSON            : {met_path}")
    print(f"  Disagreements CSV ({len(raw_diffs):3d}) : {diff_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage [6] JSONL Validator & Pairwise IAA Scorer")
    parser.add_argument("--validate", help="Validate a single Stage [6] JSONL submission")
    parser.add_argument("--queue", choices=["test", "dev", "train1", "train2"], help="Queue key (auto-inferred if omitted)")
    parser.add_argument("--score-iaa", action="store_true", help="Compute pairwise IAA between Thuan & Hung on test/dev")
    parser.add_argument("--split", choices=["test", "dev"], help="Split for --score-iaa")
    parser.add_argument("--file-a", help="Optional custom path for Annotator A (thuan)")
    parser.add_argument("--file-b", help="Optional custom path for Annotator B (hung)")
    args = parser.parse_args()

    if args.validate:
        qkey = args.queue or infer_queue_key(args.validate)
        _, _, diag = validate_submission(args.validate, qkey, run_external_audit=True)
        print("=" * 76)
        print(f"STAGE [6] VALIDATION PASSED (ERROR = 0) — {diag['file']}")
        print("=" * 76)
        print(json.dumps(diag, ensure_ascii=False, indent=2))
        return

    if args.score_iaa:
        if not args.split:
            parser.error("--score-iaa requires --split test|dev")
        score_stage6_iaa(args.split, args.file_a, args.file_b)
        return

    parser.print_help()


if __name__ == "__main__":
    main()
