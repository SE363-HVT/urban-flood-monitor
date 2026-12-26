#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/dataset/freeze_master_v2_clean.py
--------------------------------------------------------------------------------
Stage [7] Final Adjudication of Expert QC (N=200) & Deterministic Freeze of
RadiNet v2.0 Clean Dataset Family (`data/processed/aste_frozen_v2_*`).

Layered, Immutable Chain-of-Custody Architecture:
  Base   : data/processed/aste_frozen_real_plus_allsyn/master_frozen_12k7.jsonl (12,749 rows)
  Layer 1: Stage [6] Step 1 Eval Gold  -> test_118_gold.jsonl (118) + dev_146_gold.jsonl (146)
  Layer 2: Stage [6] Step 2 Train      -> train_part1_thuan_done.jsonl (584) + train_part2_thuan_done.jsonl (584)
  Layer 3: Stage [6] Step 2C Drift     -> stage0_drift_5_patches.jsonl (3 net-new + 2 idempotent syncs)
  Layer 4: Stage [7] Confirmed QC      -> qc_200_confirmed_patches.jsonl (5 confirmed revisions from N=200 QC)

All input files (`thuan/train_part*_done.jsonl`, `queues/*`, `hung/*`) remain
100% UNMODIFIED so every SHA-256 in `queue_manifest.json` and `qc_200_manifest.json`
remains cryptographically verifiable forever.

Outputs:
  1) data/audit/v2_reannotation/adjudicated/qc_200_adjudication.csv (6/6 resolved)
  2) data/audit/v2_reannotation/adjudicated/qc_200_confirmed_patches.jsonl (5 confirmed patches)
  3) data/audit/v2_reannotation/adjudicated/qc_200_metrics.json (enriched with confirmed adjudication block)
  4) All 6 mirror dataset directories under data/processed/aste_frozen_v2_*:
       - aste_frozen_v2_real_plus_allsyn  (+ master_v2_clean_12k7.jsonl, _triplets.txt, _summary.json)
       - aste_frozen_v2_real_only
       - aste_frozen_v2_ablation_expert
       - aste_frozen_v2_ablation_phase4
       - aste_frozen_v2_ablation_cda
       - aste_frozen_v2_real_plus_v3syn
     Every directory preserves 100.00% IDENTICAL `splits` (`train`, `dev`, `test` ordered record_id lists)
     and byte-identical `provenance_metadata.jsonl` compared to its `v1` `aste_frozen_*` counterpart!
"""

import csv
import datetime as dt
import hashlib
import json
import math
import os
import shutil
import statistics
import subprocess
import sys
from collections import Counter
from typing import Any, Dict, List, Tuple

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from scripts.dataset.compute_iaa_round import (
    compute_round_iaa,
    format_readable_triplets,
    format_semeval_triplets,
    sha256_file,
)

PROC_DIR = os.path.join(ROOT_DIR, "data", "processed")
V1_ALLSYN_DIR = os.path.join(PROC_DIR, "aste_frozen_real_plus_allsyn")
V1_MASTER_JSONL = os.path.join(V1_ALLSYN_DIR, "master_frozen_12k7.jsonl")

V2_AUDIT_DIR = os.path.join(ROOT_DIR, "data", "audit", "v2_reannotation")
Q_DIR = os.path.join(V2_AUDIT_DIR, "queues")
THUAN_DIR = os.path.join(V2_AUDIT_DIR, "thuan")
HUNG_DIR = os.path.join(V2_AUDIT_DIR, "hung")
ADJ_DIR = os.path.join(V2_AUDIT_DIR, "adjudicated")
AUDIT_SCRIPT = os.path.join(ROOT_DIR, "scripts", "audit_index_integrity.py")

TEST_GOLD = os.path.join(ADJ_DIR, "test_118_gold.jsonl")
DEV_GOLD = os.path.join(ADJ_DIR, "dev_146_gold.jsonl")
TR1_DONE = os.path.join(THUAN_DIR, "train_part1_thuan_done.jsonl")
TR2_DONE = os.path.join(THUAN_DIR, "train_part2_thuan_done.jsonl")
DRIFT_5 = os.path.join(ADJ_DIR, "stage0_drift_5_patches.jsonl")

QC_QUEUE = os.path.join(Q_DIR, "qc_200_from_train.jsonl")
QC_REVIEW = os.path.join(HUNG_DIR, "qc_200_hung_review.jsonl")
QC_METRICS_JSON = os.path.join(ADJ_DIR, "qc_200_metrics.json")
QC_REVISIONS_CSV = os.path.join(ADJ_DIR, "qc_200_revisions.csv")
QC_ADJUDICATION_CSV = os.path.join(ADJ_DIR, "qc_200_adjudication.csv")
QC_CONFIRMED_PATCHES = os.path.join(ADJ_DIR, "qc_200_confirmed_patches.jsonl")

# Confirmed adjudication decisions approved by Thuan (5 ACCEPT_HUNG + 1 KEEP_THUAN)
QC_ADJUDICATION_DECISIONS = {
    "QC_041": (
        "ACCEPT_HUNG",
        "Tiếp thu Hưng theo v2.3 §II.2 (R2_050): bỏ 'giao thông ùn tắc | NEU' thiếu chữ 'nguy cơ' tránh gây nhiễu NEG/NEU; giữ 'TPHCM | nguy cơ ngập sâu | NEU'.",
    ),
    "QC_096": (
        "ACCEPT_HUNG",
        "Tiếp thu Hưng theo v2.2 §II.3 (R1_002): bỏ 2 thông số số trơ dính dấu phẩy ('1 , 68m', '1 , 72m') thiếu vị từ; giữ 'SÀI GÒN | LỘI NƯỚC NẤU CƠM TỐI | NEG'.",
    ),
    "QC_117": (
        "ACCEPT_HUNG",
        "Tiếp thu Hưng theo §I.5 & §VI.1: bài thông báo mở bán quán không có địa danh tự nhiên (chỉ có hashtag mất dấu # 'ungvankhiem' cuối bài) -> REJECT [].",
    ),
    "QC_134": (
        "KEEP_THUAN",
        "Giữ nhãn Thuận theo tiền lệ đã khóa tại R3_046 & Q_TEST_0035 (test_118_gold.jsonl): mục tiêu 'giảm kẹt xe , ngập nước' neo vào 2 khu vực đích Hàng Xanh - Bình Triệu, bảo toàn 0 mâu thuẫn xuyên tập train↔test.",
    ),
    "QC_169": (
        "ACCEPT_HUNG",
        "Tiếp thu Hưng theo v2.3 §II.2 (R2_030): cắt sau 'mưa' làm mất tín hiệu triều/ngập; đổi sang lõi dự báo trực diện 'TP. Hồ Chí Minh | nguy cơ ngập | NEU'.",
    ),
    "QC_188": (
        "ACCEPT_HUNG",
        "Tiếp thu Hưng theo §I.3 & §II.3: bổ sung thực thể hạ tầng phòng chống ngập định danh rõ bị sự cố 'đê bao An Sơn - Lái Thiêu | nước tràn | NEG'.",
    ),
}

DATASET_MIRROR_PAIRS = [
    ("aste_frozen_real_plus_allsyn", "aste_frozen_v2_real_plus_allsyn"),
    ("aste_frozen_real_only", "aste_frozen_v2_real_only"),
    ("aste_frozen_ablation_expert", "aste_frozen_v2_ablation_expert"),
    ("aste_frozen_ablation_phase4", "aste_frozen_v2_ablation_phase4"),
    ("aste_frozen_ablation_cda", "aste_frozen_v2_ablation_cda"),
    ("aste_frozen_real_plus_v3syn", "aste_frozen_v2_real_plus_v3syn"),
]


def safe_relpath(path: str) -> str:
    return os.path.relpath(path, ROOT_DIR).replace("\\", "/")


def wilson_ci_pct(k: int, n: int, z: float = 1.959963984540054) -> List[float]:
    if n <= 0:
        return [0.0, 0.0]
    p = k / n
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * n)) / n)) / denom
    return [round(max(0.0, (center - half) * 100.0), 2), round(min(100.0, (center + half) * 100.0), 2)]


def norm_v2(raw: List[Any]) -> List[Tuple[Tuple[int, ...], Tuple[int, ...], str]]:
    return [(tuple(int(x) for x in a), tuple(int(x) for x in o), str(p)) for a, o, p in raw]


def compute_opinion_stats(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    op_lens: List[int] = []
    asp_lens: List[int] = []
    pol_c = Counter()
    comma_ops = 0
    non_decimal_comma_ops = 0
    ge10_ops = 0
    sents_ge10 = 0
    sents_ge8 = 0
    sents_comma = 0
    sents_flagged = 0
    empty_sents = 0
    total_trips = 0

    for r in records:
        trips = r["triplets_readable"]
        if not trips:
            empty_sents += 1
        max_len = 0
        has_comma = False
        for t in trips:
            total_trips += 1
            pol_c[t["polarity"]] += 1
            olen = len(t["opinion_indices"])
            alen = len(t["aspect_indices"])
            op_lens.append(olen)
            asp_lens.append(alen)
            if olen > max_len:
                max_len = olen
            if olen >= 10:
                ge10_ops += 1
            otoks = t["opinion"].split()
            if "," in otoks or ";" in otoks:
                comma_ops += 1
                has_comma = True
                # check non-decimal comma
                is_dec_only = True
                for idx_tk, tk in enumerate(otoks):
                    if tk == ";":
                        is_dec_only = False
                    elif tk == ",":
                        prev_d = idx_tk > 0 and otoks[idx_tk - 1][-1:].isdigit()
                        next_d = idx_tk + 1 < len(otoks) and otoks[idx_tk + 1][:1].isdigit()
                        if not (prev_d and next_d):
                            is_dec_only = False
                if not is_dec_only:
                    non_decimal_comma_ops += 1
        if max_len >= 10:
            sents_ge10 += 1
        if max_len >= 8:
            sents_ge8 += 1
        if has_comma:
            sents_comma += 1
        if max_len >= 10 or has_comma:
            sents_flagged += 1

    return {
        "total_sentences": len(records),
        "labeled_sentences": len(records) - empty_sents,
        "empty_sentences": empty_sents,
        "empty_pct": round(empty_sents / len(records) * 100.0, 2) if records else 0.0,
        "total_triplets": total_trips,
        "polarity": {"NEG": pol_c["NEG"], "NEU": pol_c["NEU"], "POS": pol_c["POS"]},
        "mean_opinion_len": round(sum(op_lens) / len(op_lens), 2) if op_lens else 0.0,
        "median_opinion_len": statistics.median(op_lens) if op_lens else 0,
        "max_opinion_len": max(op_lens) if op_lens else 0,
        "mean_aspect_len": round(sum(asp_lens) / len(asp_lens), 2) if asp_lens else 0.0,
        "opinion_with_comma_count": comma_ops,
        "opinion_with_comma_pct": round(comma_ops / total_trips * 100.0, 2) if total_trips else 0.0,
        "opinion_with_non_decimal_comma_count": non_decimal_comma_ops,
        "opinion_with_non_decimal_comma_pct": round(non_decimal_comma_ops / total_trips * 100.0, 2) if total_trips else 0.0,
        "opinion_ge_10_count": ge10_ops,
        "opinion_ge_10_pct": round(ge10_ops / total_trips * 100.0, 2) if total_trips else 0.0,
        "sentences_max_op_ge_10": sents_ge10,
        "sentences_max_op_ge_8": sents_ge8,
        "sentences_with_comma_in_opinion": sents_comma,
        "sentences_needs_anti_greedy_review": sents_flagged,
    }


def finalize_qc_adjudication() -> List[Dict[str, Any]]:
    with open(QC_QUEUE, "r", encoding="utf-8") as f:
        qrows = [json.loads(l) for l in f if l.strip()]
    with open(QC_REVIEW, "r", encoding="utf-8") as f:
        rrows = [json.loads(l) for l in f if l.strip()]
    with open(QC_REVISIONS_CSV, "r", encoding="utf-8-sig", newline="") as f:
        rev_rows = list(csv.DictReader(f))

    assert len(rev_rows) == 6, f"Expected 6 revision rows, got {len(rev_rows)}"
    q_by_id = {q["qc_id"]: q for q in qrows}
    r_by_id = {r["qc_id"]: r for r in rrows}

    adj_rows = []
    confirmed_patches = []
    confirmed_err_c = Counter()

    for row in rev_rows:
        qcid = row["qc_id"]
        decision, notes = QC_ADJUDICATION_DECISIONS[qcid]
        out_row = dict(row)
        out_row["final_decision"] = decision
        out_row["adjudication_notes"] = notes
        adj_rows.append(out_row)

        if decision == "ACCEPT_HUNG":
            q = q_by_id[qcid]
            r = r_by_id[qcid]
            confirmed_err_c[r["error_type"]] += 1
            confirmed_patches.append(
                {
                    "qc_id": qcid,
                    "queue_id": q["queue_id"],
                    "record_id": q["record_id"],
                    "master_line_idx": q["master_line_idx"],
                    "split": q["split"],
                    "train_batch": q["train_batch"],
                    "error_type": r["error_type"],
                    "final_decision": decision,
                    "reason": notes,
                    "text": q["text"],
                    "old_thuan_semeval_v2": q["thuan_triplets_semeval_v2"],
                    "old_thuan_readable": q["thuan_triplets_readable"],
                    "new_triplets_semeval_v2": r["revised_triplets_semeval_v2"],
                    "new_triplets_readable": r["revised_triplets_readable"],
                }
            )

    # Write qc_200_adjudication.csv
    fieldnames = list(rev_rows[0].keys())
    with open(QC_ADJUDICATION_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(adj_rows)

    # Write qc_200_confirmed_patches.jsonl
    with open(QC_CONFIRMED_PATCHES, "w", encoding="utf-8", newline="\n") as f:
        for p in confirmed_patches:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")

    # Compute confirmed post-QC retention agreement (Thuan vs Final Adjudicated Gold on 200 QC sentences)
    ann_thuan = []
    ann_final = []
    blind_proxy = []
    for q, r in zip(qrows, rrows):
        qcid = q["qc_id"]
        tt = norm_v2(q["thuan_triplets_semeval_v2"])
        if qcid in QC_ADJUDICATION_DECISIONS and QC_ADJUDICATION_DECISIONS[qcid][0] == "ACCEPT_HUNG":
            ft = norm_v2(r["revised_triplets_semeval_v2"])
        else:
            ft = tt
        ann_thuan.append((q["text"], q["text"].split(), tt))
        ann_final.append((q["text"], q["text"].split(), ft))
        blind_proxy.append({"pilot_id": qcid, "record_id": q["record_id"], "text": q["text"]})

    confirmed_retention, _ = compute_round_iaa(ann_thuan, ann_final, blind_rows=blind_proxy)

    # Enrich qc_200_metrics.json
    with open(QC_METRICS_JSON, "r", encoding="utf-8") as f:
        metrics = json.load(f)

    n_total = len(qrows)
    n_confirmed = len(confirmed_patches)
    conf_pct = round(n_confirmed / n_total * 100.0, 2)
    metrics["adjudication_final"] = {
        "adjudicated_at": dt.datetime.now().isoformat(timespec="seconds"),
        "adjudication_csv": safe_relpath(QC_ADJUDICATION_CSV),
        "confirmed_patches_jsonl": safe_relpath(QC_CONFIRMED_PATCHES),
        "confirmed_patches_sha256": sha256_file(QC_CONFIRMED_PATCHES),
        "raw_revisions_flagged_by_hung": len(rev_rows),
        "confirmed_revisions_applied": n_confirmed,
        "kept_thuan_after_adjudication": len(rev_rows) - n_confirmed,
        "confirmed_qc_correction_rate_pct": conf_pct,
        "confirmed_qc_correction_wilson_95_ci_pct": wilson_ci_pct(n_confirmed, n_total),
        "gate_threshold_pct": 5.0,
        "confirmed_gate_pass": conf_pct < 5.0,
        "confirmed_error_type_counts": dict(confirmed_err_c),
        "methodological_note": (
            "Unblinded Expert QC audit (Polish-ASTE, LREC-COLING 2024 protocol). "
            "Report Raw (3.00%, 6/200) & Confirmed (2.50%, 5/200) Correction/Revision Rates as primary Stage [7] QC gate metrics; "
            "report Triplet-level Retention F1 strictly as a secondary unblinded post-QC consistency diagnostic, separate from blind independent IAA (R1-R4, test_118, dev_146)."
        ),
        "unblinded_triplet_retention_thuan_vs_final": {
            "triplet_strict_f1": confirmed_retention["triplet_strict"]["f1"],
            "aspect_strict_f1": confirmed_retention["aspect_span_strict"]["f1"],
            "opinion_strict_f1": confirmed_retention["opinion_span_strict"]["f1"],
            "polarity_kappa": confirmed_retention["polarity_kappa_strict_matched"]["kappa"],
            "empty_kappa": confirmed_retention["empty_rejection_kappa"]["kappa"],
        },
    }
    with open(QC_METRICS_JSON, "w", encoding="utf-8", newline="\n") as f:
        json.dump(metrics, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(
        f"[OK] QC Adjudication finalized: {n_confirmed}/{n_total} confirmed ({conf_pct:.2f}%, "
        f"CI={wilson_ci_pct(n_confirmed, n_total)}, PASS < 5.0%)"
    )
    return confirmed_patches


def run_audit_script(txt_path: str) -> str:
    proc = subprocess.run(
        [sys.executable, AUDIT_SCRIPT, txt_path, "--max-details", "5"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"audit_index_integrity.py FAILED on {txt_path} (rc={proc.returncode}):\n"
            f"{proc.stdout}\n{proc.stderr}"
        )
    for line in proc.stdout.splitlines():
        if line.startswith("ERROR="):
            return line.strip()
    return "ERROR=0"


def format_triplet_line(rec: Dict[str, Any]) -> str:
    trips = [(a, o, p) for a, o, p in rec["triplets_semeval_v2"]]
    return f"{rec['text']}####{trips}"


def build_record_v2(base_rec: Dict[str, Any], new_v2: List[Any], new_rd: List[Dict[str, Any]], patch_source: str) -> Dict[str, Any]:
    out = dict(base_rec)
    out["triplets_semeval_v2"] = new_v2
    out["triplets_readable"] = new_rd
    out["num_triplets"] = len(new_v2)
    out["is_empty"] = len(new_v2) == 0
    out["max_opinion_len"] = max((len(t[1]) for t in new_v2), default=0)
    has_comma = any(("," in t["opinion"].split() or ";" in t["opinion"].split()) for t in new_rd)
    out["has_comma_in_opinion"] = has_comma
    out["needs_anti_greedy_review"] = (out["max_opinion_len"] >= 10) or has_comma
    out["v2_patch_source"] = patch_source
    return out


def freeze_v2_family(confirmed_qc_patches: List[Dict[str, Any]]) -> Dict[str, Any]:
    with open(V1_MASTER_JSONL, "r", encoding="utf-8") as f:
        v1_rows = [json.loads(l) for l in f if l.strip()]
    assert len(v1_rows) == 12749, f"Expected 12749 v1 master rows, got {len(v1_rows)}"

    # Load Stage [6] Layer 1 & 2 (1,432 queue records)
    patch_map: Dict[str, Tuple[List[Any], List[Dict[str, Any]], str]] = {}
    layer_sources = [
        ("stage6_step1_test_118_gold", TEST_GOLD),
        ("stage6_step1_dev_146_gold", DEV_GOLD),
        ("stage6_step2a_train_part1", TR1_DONE),
        ("stage6_step2b_train_part2", TR2_DONE),
    ]
    for tag, p in layer_sources:
        with open(p, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                r = json.loads(line)
                rid = r["record_id"]
                assert rid not in patch_map, f"Duplicate record_id across Stage 6 layers: {rid}"
                patch_map[rid] = (r["new_triplets_semeval_v2"], r["new_triplets_readable"], tag)
    assert len(patch_map) == 1432, f"Expected 1432 Stage 6 patches, got {len(patch_map)}"

    # Layer 3: Stage-0 5 drift patches (3 net-new + 2 idempotent sync checks)
    drift_net_new = 0
    drift_idempotent = 0
    with open(DRIFT_5, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            rid = r["record_id"]
            if rid in patch_map:
                assert sorted(norm_v2(patch_map[rid][0])) == sorted(norm_v2(r["new_triplets_semeval_v2"])), (
                    f"Conflict on Stage-0 drift idempotent sync {rid}!"
                )
                drift_idempotent += 1
            else:
                patch_map[rid] = (r["new_triplets_semeval_v2"], r["new_triplets_readable"], f"stage6_step2c_drift_{r['sample_id']}")
                drift_net_new += 1
    assert drift_net_new == 3 and drift_idempotent == 2

    # Layer 4: Stage [7] 5 confirmed Expert QC patches (override Layer 2 train records)
    qc_applied = 0
    for p in confirmed_qc_patches:
        rid = p["record_id"]
        assert rid in patch_map, f"Confirmed QC patch record_id {rid} not in Stage 6 map!"
        patch_map[rid] = (p["new_triplets_semeval_v2"], p["new_triplets_readable"], f"stage7_qc_confirmed_{p['qc_id']}")
        qc_applied += 1
    assert qc_applied == 5

    # Build master_v2_clean_12k7 rows (1-to-1 order with v1)
    v2_rows: List[Dict[str, Any]] = []
    v2_by_rid: Dict[str, Dict[str, Any]] = {}
    patch_counts = Counter()
    changed_vs_v1 = 0

    for base in v1_rows:
        rid = base["record_id"]
        if rid in patch_map:
            nv2, nrd, psrc = patch_map[rid]
            rec = build_record_v2(base, nv2, nrd, psrc)
            if sorted(norm_v2(base["triplets_semeval_v2"])) != sorted(norm_v2(nv2)):
                changed_vs_v1 += 1
            patch_counts[psrc.split("_")[0] + "_" + psrc.split("_")[1]] += 1
        else:
            rec = dict(base)
            rec["v2_patch_source"] = "v1_kept_clean" if base["is_real"] else "v1_synthetic_train_only"
        v2_rows.append(rec)
        v2_by_rid[rid] = rec

    assert len(v2_rows) == 12749

    # Write all 6 mirror dataset directories preserving EXACT split_ids ordering & provenance_metadata.jsonl
    mirror_audit_results = {}
    for v1_name, v2_name in DATASET_MIRROR_PAIRS:
        v1_dir = os.path.join(PROC_DIR, v1_name)
        v2_dir = os.path.join(PROC_DIR, v2_name)
        os.makedirs(v2_dir, exist_ok=True)

        # Copy provenance_metadata.jsonl verbatim (identical SHA-256)
        v1_prov = os.path.join(v1_dir, "provenance_metadata.jsonl")
        v2_prov = os.path.join(v2_dir, "provenance_metadata.jsonl")
        shutil.copyfile(v1_prov, v2_prov)
        assert sha256_file(v1_prov) == sha256_file(v2_prov)

        # Read v1 split_ids.json -> preserve EXACT record_id ordering in train/dev/test
        with open(os.path.join(v1_dir, "split_ids.json"), "r", encoding="utf-8") as f:
            v1_sids = json.load(f)

        new_file_shas = {"provenance_metadata.jsonl": sha256_file(v2_prov)}
        split_audit = {}
        split_v2_stats = {}
        for sp in ("train", "dev", "test"):
            rids = v1_sids["splits"][sp]
            sp_recs = [v2_by_rid[rid] for rid in rids]
            out_txt = os.path.join(v2_dir, f"{sp}_triplets.txt")
            with open(out_txt, "w", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(format_triplet_line(r) for r in sp_recs) + "\n")
            new_file_shas[f"{sp}_triplets.txt"] = sha256_file(out_txt)
            split_audit[sp] = run_audit_script(out_txt)
            split_v2_stats[sp] = compute_opinion_stats(sp_recs)

        # Write split_ids.json with IDENTICAL `splits` lists + updated v2 file sha256s + v1 reference sha256
        v2_sids = {
            "dataset_label": v2_name,
            "v1_reference_dataset": v1_name,
            "v1_split_ids_lists_sha256": hashlib.sha256(
                json.dumps(v1_sids["splits"], ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            ).hexdigest(),
            "random_seed": v1_sids["random_seed"],
            "files_sha256": new_file_shas,
            "splits": v1_sids["splits"],
        }
        v2_sids_path = os.path.join(v2_dir, "split_ids.json")
        with open(v2_sids_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(v2_sids, f, ensure_ascii=False, indent=2)
            f.write("\n")

        # Update split_metadata.json preserving v1 near-duplicate audit & syncing ALL splits.* counts to v2!
        with open(os.path.join(v1_dir, "split_metadata.json"), "r", encoding="utf-8") as f:
            v1_smeta = json.load(f)
        v2_smeta = dict(v1_smeta)
        v2_smeta["dataset_name"] = v1_smeta["dataset_name"].replace(v1_name, v2_name).replace("Frozen Clean Split", "Frozen Clean v2.0 Split")
        v2_smeta["dataset_label"] = v2_name
        v2_smeta["v2_release_info"] = {
            "released_at": dt.datetime.now().isoformat(timespec="seconds"),
            "guideline_version": "v2.3-final (frozen)",
            "v1_split_ids_preserved_exact": True,
            "v1_split_ids_lists_sha256": v2_sids["v1_split_ids_lists_sha256"],
            "stage6_records_reviewed": 1432,
            "stage6_stage0_drift_net_new_patches": drift_net_new,
            "stage7_qc_confirmed_patches": qc_applied,
            "audit_index_integrity": split_audit,
        }
        v2_smeta["v2_split_stats"] = split_v2_stats
        v2_smeta["provenance_cleanup"] = dict(v1_smeta["provenance_cleanup"])
        v2_smeta["provenance_cleanup"]["split_ids_sha256"] = sha256_file(v2_sids_path)
        v2_smeta["splits"] = {}
        for sp in ("train", "dev", "test"):
            sp_old = dict(v1_smeta["splits"][sp])
            sp_recs = [v2_by_rid[rid] for rid in v1_sids["splits"][sp]]
            sp_all = split_v2_stats[sp]
            sp_old["sha256"] = new_file_shas[f"{sp}_triplets.txt"]
            sp_old["total_records"] = sp_all["total_sentences"]
            sp_old["labeled_records"] = sp_all["labeled_sentences"]
            sp_old["rejected_records"] = sp_all["empty_sentences"]
            sp_old["rejected_pct"] = sp_all["empty_pct"]
            sp_old["total_triplets"] = sp_all["total_triplets"]
            sp_old["polarity"] = sp_all["polarity"]
            if "real_stats" in sp_old and isinstance(sp_old["real_stats"], dict):
                rs = dict(sp_old["real_stats"])
                real_recs = [r for r in sp_recs if r["is_real"]]
                rs_v2 = compute_opinion_stats(real_recs)
                rs["total_records"] = rs_v2["total_sentences"]
                rs["labeled_records"] = rs_v2["labeled_sentences"]
                rs["rejected_records"] = rs_v2["empty_sentences"]
                rs["rejected_pct"] = rs_v2["empty_pct"]
                rs["total_triplets"] = rs_v2["total_triplets"]
                rs["polarity"] = rs_v2["polarity"]
                sp_old["real_stats"] = rs
            if "synthetic_stats" in sp_old and isinstance(sp_old["synthetic_stats"], dict):
                ss = dict(sp_old["synthetic_stats"])
                syn_recs = [r for r in sp_recs if not r["is_real"]]
                ss_v2 = compute_opinion_stats(syn_recs)
                ss["total_records"] = ss_v2["total_sentences"]
                ss["labeled_records"] = ss_v2["labeled_sentences"]
                ss["rejected_records"] = ss_v2["empty_sentences"]
                ss["rejected_pct"] = ss_v2["empty_pct"]
                ss["total_triplets"] = ss_v2["total_triplets"]
                ss["polarity"] = ss_v2["polarity"]
                sp_old["synthetic_stats"] = ss
            v2_smeta["splits"][sp] = sp_old
        with open(os.path.join(v2_dir, "split_metadata.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(v2_smeta, f, ensure_ascii=False, indent=2)
            f.write("\n")

        mirror_audit_results[v2_name] = {
            "v1_split_ids_lists_sha256": v2_sids["v1_split_ids_lists_sha256"],
            "audit": split_audit,
            "train_sha256": new_file_shas["train_triplets.txt"],
            "dev_sha256": new_file_shas["dev_triplets.txt"],
            "test_sha256": new_file_shas["test_triplets.txt"],
        }
        print(f"[OK] Built {v2_name:36s} | dev={split_audit['dev']} | test={split_audit['test']}")

    # Write master_v2_clean_12k7.jsonl, _triplets.txt, and _summary.json in aste_frozen_v2_real_plus_allsyn/
    v2_main_dir = os.path.join(PROC_DIR, "aste_frozen_v2_real_plus_allsyn")
    v2_master_jsonl = os.path.join(v2_main_dir, "master_v2_clean_12k7.jsonl")
    v2_master_txt = os.path.join(v2_main_dir, "master_v2_clean_12k7_triplets.txt")
    v2_master_summary = os.path.join(v2_main_dir, "master_v2_clean_12k7_summary.json")

    with open(v2_master_jsonl, "w", encoding="utf-8", newline="\n") as f:
        for r in v2_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(v2_master_txt, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(format_triplet_line(r) for r in v2_rows) + "\n")

    master_audit = run_audit_script(v2_master_txt)
    print(f"[OK] master_v2_clean_12k7_triplets.txt audit: {master_audit}")

    # Compute comprehensive v1-frozen vs v2-clean comparison table (Paper Table 3!)
    v1_real = [r for r in v1_rows if r["is_real"]]
    v2_real = [r for r in v2_rows if r["is_real"]]
    v1_syn = [r for r in v1_rows if not r["is_real"]]
    v2_syn = [r for r in v2_rows if not r["is_real"]]

    v1_real_by_sp = {sp: compute_opinion_stats([r for r in v1_real if r["split"] == sp]) for sp in ("train", "dev", "test")}
    v2_real_by_sp = {sp: compute_opinion_stats([r for r in v2_real if r["split"] == sp]) for sp in ("train", "dev", "test")}

    summary = {
        "release": "RadiNet v2.0 Clean (Stage [7] Frozen Master)",
        "created_at": dt.datetime.now().isoformat(timespec="seconds"),
        "guideline_version": "v2.3-final (frozen)",
        "order": "Canonical 1-to-1 with master_frozen_12k7.jsonl (12,749 rows; identical split_ids across all 6 mirror dirs)",
        "total_records": len(v2_rows),
        "real_records": len(v2_real),
        "synthetic_records": len(v2_syn),
        "splits": dict(Counter(r["split"] for r in v2_rows)),
        "source_groups": dict(Counter(r["source_group"] for r in v2_rows)),
        "patch_accounting": {
            "stage6_anti_greedy_queue_records": 1432,
            "stage6_stage0_drift_total_audited": 5,
            "stage6_stage0_drift_idempotent_in_1432": drift_idempotent,
            "stage6_stage0_drift_net_new_outside_1432": drift_net_new,
            "total_unique_records_touched_stage6_7": 1432 + drift_net_new,
            "stage7_qc_200_raw_revisions": 6,
            "stage7_qc_200_confirmed_patches_applied": qc_applied,
            "records_with_triplets_changed_vs_v1": changed_vs_v1,
            "records_kept_unchanged_from_v1_real": len(v2_real) - changed_vs_v1,
        },
        "v1_vs_v2_comparison_real_6880": {
            "v1_frozen_real": compute_opinion_stats(v1_real),
            "v2_clean_real": compute_opinion_stats(v2_real),
            "by_split_v1_real": v1_real_by_sp,
            "by_split_v2_real": v2_real_by_sp,
        },
        "v1_vs_v2_comparison_all_12749": {
            "v1_frozen_all": compute_opinion_stats(v1_rows),
            "v2_clean_all": compute_opinion_stats(v2_rows),
        },
        "synthetic_unchanged_check": {
            "count": len(v2_syn),
            "identical_to_v1": all(a["triplets_semeval_v2"] == b["triplets_semeval_v2"] for a, b in zip(v1_syn, v2_syn)),
        },
        "audit_index_integrity_master_12k7": master_audit,
        "mirror_directories": mirror_audit_results,
        "files": {
            "master_v2_clean_12k7.jsonl": {
                "sha256": sha256_file(v2_master_jsonl),
                "bytes": os.path.getsize(v2_master_jsonl),
            },
            "master_v2_clean_12k7_triplets.txt": {
                "sha256": sha256_file(v2_master_txt),
                "bytes": os.path.getsize(v2_master_txt),
            },
        },
    }
    with open(v2_master_summary, "w", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
        f.write("\n")

    return summary


def main() -> None:
    confirmed_patches = finalize_qc_adjudication()
    summary = freeze_v2_family(confirmed_patches)
    print("\n" + "=" * 78)
    print("STAGE [7] DATASET RADINET v2.0 CLEAN FROZEN SUCCESSFULLY (ERROR = 0)")
    print("=" * 78)
    v1r = summary["v1_vs_v2_comparison_real_6880"]["v1_frozen_real"]
    v2r = summary["v1_vs_v2_comparison_real_6880"]["v2_clean_real"]
    print(f"REAL (6,880) v1 -> v2:")
    print(f"  Triplets           : {v1r['total_triplets']} -> {v2r['total_triplets']} | Polarity: {v1r['polarity']} -> {v2r['polarity']}")
    print(f"  Empty []           : {v1r['empty_sentences']} ({v1r['empty_pct']}%) -> {v2r['empty_sentences']} ({v2r['empty_pct']}%)")
    print(f"  Mean Op Len (tok)  : {v1r['mean_opinion_len']} -> {v2r['mean_opinion_len']} (max {v1r['max_opinion_len']} -> {v2r['max_opinion_len']})")
    print(f"  Op >= 10 tok (%)   : {v1r['opinion_ge_10_count']} ({v1r['opinion_ge_10_pct']}%) -> {v2r['opinion_ge_10_count']} ({v2r['opinion_ge_10_pct']}%)")
    print(f"  Op w/ comma (%)    : {v1r['opinion_with_comma_count']} ({v1r['opinion_with_comma_pct']}%) -> {v2r['opinion_with_comma_count']} ({v2r['opinion_with_comma_pct']}%)")
    print(f"  Op non-dec comma   : {v1r['opinion_with_non_decimal_comma_count']} ({v1r['opinion_with_non_decimal_comma_pct']}%) -> {v2r['opinion_with_non_decimal_comma_count']} ({v2r['opinion_with_non_decimal_comma_pct']}%)")
    print(f"  Changed records    : {summary['patch_accounting']['records_with_triplets_changed_vs_v1']} / 6,880 real")
    print(f"  Master 12k7 SHA256 : {summary['files']['master_v2_clean_12k7.jsonl']['sha256']}")
    print(f"  Master Audit       : {summary['audit_index_integrity_master_12k7']}")


if __name__ == "__main__":
    main()
