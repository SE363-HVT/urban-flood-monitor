#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/dataset/audit_200_schema_drift.py
--------------------------------------------------------------------------------
Stage 0.1 of KE_HOACH_XU_LY_REVIEW_VA_HOAN_THIEN_BAI_BAO_ASTE.md:
  - Draws a deterministic stratified sample (seed=42) of 200 real-world sentences
    from `data/processed/aste_real_eval_syn_train/`:
      * 100 sentences from clean_dev / clean_test (50 dev + 50 test)
      * 100 sentences from real_train (strictly excluding synthetic rows)
  - Exports:
      1. `data/audit/audit_200_schema_review.csv`
         (sentence, 0:tok 1:tok indexed tokens, current Aspect/Opinion/Polarity,
          auto flags: has_city_aspect, has_infra_keyword, has_artificial_prefix,
          op_has_comma, plus empty review columns for 3-group classification)
      2. `data/audit/iaa_200_blind_raw.txt`
         (200 blank unlabeled sentences — zero pre-labels — for independent blind IAA)
      3. `data/audit/audit_200_gold.txt` & `data/audit/audit_200_manifest.json`
         (gold reference lines + deterministic sampling metadata)
"""

import argparse
import csv
import hashlib
import json
import os
import random
import re
import sys
from collections import Counter, defaultdict
from typing import Any, Dict, List, Tuple

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from AI.adapters.semeval_v2_loader import parse_semeval_v2_string

DEFAULT_DATASET_DIR = os.path.join(ROOT_DIR, "data", "processed", "aste_real_eval_syn_train")
DEFAULT_MASTER_V2 = os.path.join(ROOT_DIR, "data", "processed", "aste_v3_format", "master_v2_10k_triplets.txt")
DEFAULT_V3_META = os.path.join(ROOT_DIR, "data", "processed", "hcmc_flood_annotated_v3_multimodal.json")
DEFAULT_PHASE4 = os.path.join(ROOT_DIR, "data", "validate_label", "thuan", "phase4.txt")
DEFAULT_OUTPUT_DIR = os.path.join(ROOT_DIR, "data", "audit")

SYNTHETIC_PLATFORMS = {"expert_curation", "cda_synthetic_inversion"}

CITY_ASPECT_RE = re.compile(
    r"^(?:tp\.?\s*hồ\s*chí\s*minh|tp\.?\s*hcm|tphcm|hcm|sài\s*gòn|saigon|thành\s*phố(?:\s*hồ\s*chí\s*minh)?)$",
    re.IGNORECASE,
)

ARTIFICIAL_PREFIX_RE = re.compile(
    r"^Tại\s+(?:TP\.?\s*Hồ\s+Chí\s+Minh|TPHCM|TP\.?\s*HCM)\s*,\s*",
    re.IGNORECASE,
)

INFRA_KEYWORD_RE = re.compile(
    r"\b(?:hầm\s+chui|cầu\s+(?!nối|mong|chúc)|cống\b|nút\s+giao|ngã\s+(?:tư|ba|năm|sáu|bảy)|"
    r"vòng\s+xoay|quốc\s+lộ|ql\s*\d+|đại\s+lộ|xa\s+lộ|tỉnh\s+lộ|hẻm\s+\d+|"
    r"trạm\s+bơm|hệ\s+thống\s+thoát\s+nước|kênh\s+[A-ZĐÀ-Ỹ]|rạch\s+[A-ZĐÀ-Ỹ]|"
    r"chợ\s+[A-ZĐÀ-Ỹ]|bến\s+xe|tuyến\s+đường\s+[A-ZĐÀ-Ỹ]|đường\s+[A-ZĐÀ-Ỹ0-9])\b",
    re.UNICODE,
)


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def build_line_source_queues(
    master_v2_path: str, v3_meta_path: str, phase4_path: str
) -> Tuple[Dict[str, List[Dict[str, Any]]], Counter]:
    """Map each raw line in master_v2 + phase4 to its exact source metadata."""
    with open(v3_meta_path, "r", encoding="utf-8") as f:
        v3_meta = json.load(f)
    with open(master_v2_path, "r", encoding="utf-8") as f:
        master_lines = [l.rstrip("\n") for l in f if l.strip()]
    with open(phase4_path, "r", encoding="utf-8") as f:
        phase4_lines = [l.rstrip("\n") for l in f if l.strip()]

    if len(master_lines) != len(v3_meta):
        raise ValueError(f"Line count mismatch: master={len(master_lines)} vs meta={len(v3_meta)}")

    real_queues: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    syn_counter: Counter = Counter()

    for idx, (line, meta) in enumerate(zip(master_lines, v3_meta)):
        plat = str(meta.get("source", {}).get("platform") or "unknown").strip().lower()
        is_syn = (plat in SYNTHETIC_PLATFORMS) or bool(meta.get("is_counterfactual_augmented"))
        if is_syn:
            syn_counter[line] += 1
        else:
            source_group = "news" if plat == "news" else "social"
            real_queues[line].append({
                "master_idx": idx,
                "parent_id": str(meta.get("parent_id") or f"row_{idx}"),
                "platform": plat,
                "source_group": source_group,
            })

    for line in phase4_lines:
        syn_counter[line] += 1

    return real_queues, syn_counter


def extract_record_features(line: str) -> Dict[str, Any]:
    sent, tgt = line.split("####", 1)
    tokens = sent.split()
    triplets = parse_semeval_v2_string(tgt)

    aspects = [" ".join(tokens[i] for i in a) for a, _, _ in triplets]
    opinions = [" ".join(tokens[i] for i in o) for _, o, _ in triplets]
    polarities = [p for _, _, p in triplets]

    has_city_aspect = any(bool(CITY_ASPECT_RE.match(a.strip())) for a in aspects)
    has_artificial_prefix = bool(ARTIFICIAL_PREFIX_RE.match(sent.strip()))
    body_text = ARTIFICIAL_PREFIX_RE.sub("", sent.strip())
    has_infra_keyword = bool(INFRA_KEYWORD_RE.search(body_text))
    op_has_comma = any(("," in o or ";" in o) for o in opinions)

    pol_set = set(polarities)
    if not triplets:
        stratum_pol = "EMPTY"
    elif "POS" in pol_set:
        stratum_pol = "POS"
    elif "NEU" in pol_set:
        stratum_pol = "NEU"
    else:
        stratum_pol = "NEG"

    indexed_tokens = " ".join(f"{i}:{t}" for i, t in enumerate(tokens))

    return {
        "sentence": sent,
        "target_raw": tgt.strip(),
        "tokens": tokens,
        "indexed_tokens": indexed_tokens,
        "triplets": triplets,
        "aspects": aspects,
        "opinions": opinions,
        "polarities": polarities,
        "has_city_aspect": has_city_aspect,
        "has_infra_keyword": has_infra_keyword,
        "has_artificial_prefix": has_artificial_prefix,
        "op_has_comma": op_has_comma,
        "stratum_pol": stratum_pol,
    }


def stratified_sample(records: List[Dict[str, Any]], k: int, rng: random.Random) -> List[Dict[str, Any]]:
    """Proportional stratified sampling by (source_group, stratum_pol, has_city_aspect)."""
    if k >= len(records):
        return list(records)

    buckets: Dict[Tuple[str, str, bool], List[Dict[str, Any]]] = defaultdict(list)
    for rec in records:
        key = (rec["source_group"], rec["stratum_pol"], rec["has_city_aspect"])
        buckets[key].append(rec)

    total = len(records)
    quotas: Dict[Tuple[str, str, bool], int] = {}
    remainders: List[Tuple[float, Tuple[str, str, bool]]] = []

    for key in sorted(buckets.keys()):
        exact = k * len(buckets[key]) / total
        floor_q = int(exact)
        quotas[key] = floor_q
        remainders.append((exact - floor_q, key))

    deficit = k - sum(quotas.values())
    remainders.sort(key=lambda x: (-x[0], x[1]))
    for _, key in remainders[:deficit]:
        quotas[key] += 1

    sampled: List[Dict[str, Any]] = []
    for key in sorted(buckets.keys()):
        pool = list(buckets[key])
        rng.shuffle(pool)
        sampled.extend(pool[: quotas[key]])

    sampled.sort(key=lambda r: (r["split"], r["line_idx"]))
    return sampled


def main():
    parser = argparse.ArgumentParser(description="Export 200-sample schema drift audit & blind IAA package.")
    parser.add_argument("--dataset_dir", default=DEFAULT_DATASET_DIR)
    parser.add_argument("--master_v2", default=DEFAULT_MASTER_V2)
    parser.add_argument("--v3_meta", default=DEFAULT_V3_META)
    parser.add_argument("--phase4", default=DEFAULT_PHASE4)
    parser.add_argument("--output_dir", default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--n_train", type=int, default=100)
    parser.add_argument("--n_dev", type=int, default=50)
    parser.add_argument("--n_test", type=int, default=50)
    args = parser.parse_args()

    real_queues, syn_counter = build_line_source_queues(args.master_v2, args.v3_meta, args.phase4)

    def load_real_split(split_name: str, filename: str, filter_syn: bool) -> List[Dict[str, Any]]:
        path = os.path.join(args.dataset_dir, filename)
        with open(path, "r", encoding="utf-8") as f:
            lines = [l.rstrip("\n") for l in f if l.strip()]

        rem_syn = Counter(syn_counter) if filter_syn else Counter()
        out: List[Dict[str, Any]] = []
        for line_idx, line in enumerate(lines):
            if filter_syn and rem_syn[line] > 0:
                rem_syn[line] -= 1
                continue
            q = real_queues.get(line)
            if not q:
                raise RuntimeError(f"Unmatched real line in {split_name} at index {line_idx}: {line[:80]}")
            meta = q.pop(0)
            feats = extract_record_features(line)
            out.append({
                "split": split_name,
                "line_idx": line_idx,
                "line": line,
                **meta,
                **feats,
            })
        return out

    # Match dev and test first (100% real), then real_train (filtering out all 5,869 syn)
    dev_real = load_real_split("clean_dev", "dev_triplets.txt", filter_syn=False)
    test_real = load_real_split("clean_test", "test_triplets.txt", filter_syn=False)
    train_real = load_real_split("real_train", "train_triplets.txt", filter_syn=True)

    assert len(dev_real) == 688, f"Expected 688 dev real, got {len(dev_real)}"
    assert len(test_real) == 688, f"Expected 688 test real, got {len(test_real)}"
    assert len(train_real) == 5504, f"Expected 5504 train real, got {len(train_real)}"

    rng = random.Random(args.seed)
    sample_dev = stratified_sample(dev_real, args.n_dev, rng)
    sample_test = stratified_sample(test_real, args.n_test, rng)
    sample_train = stratified_sample(train_real, args.n_train, rng)

    samples = sample_dev + sample_test + sample_train
    assert len(samples) == args.n_dev + args.n_test + args.n_train == 200

    os.makedirs(args.output_dir, exist_ok=True)
    csv_path = os.path.join(args.output_dir, "audit_200_schema_review.csv")
    blind_path = os.path.join(args.output_dir, "iaa_200_blind_raw.txt")
    gold_path = os.path.join(args.output_dir, "audit_200_gold.txt")
    manifest_path = os.path.join(args.output_dir, "audit_200_manifest.json")

    fieldnames = [
        "sample_id",
        "split",
        "line_idx",
        "master_idx",
        "parent_id",
        "platform",
        "source_group",
        "sentence",
        "indexed_tokens",
        "gold_triplets_raw",
        "gold_aspects",
        "gold_opinions",
        "gold_polarities",
        "has_city_aspect",
        "has_infra_keyword",
        "has_artificial_prefix",
        "op_has_comma",
        "audit_group",
        "drift_notes",
        "suggested_aspect",
    ]

    manifest_records = []
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f_csv, \
         open(blind_path, "w", encoding="utf-8") as f_blind, \
         open(gold_path, "w", encoding="utf-8") as f_gold:
        writer = csv.DictWriter(f_csv, fieldnames=fieldnames)
        writer.writeheader()
        for idx, rec in enumerate(samples, start=1):
            sample_id = f"A{idx:03d}"
            writer.writerow({
                "sample_id": sample_id,
                "split": rec["split"],
                "line_idx": rec["line_idx"],
                "master_idx": rec["master_idx"],
                "parent_id": rec["parent_id"],
                "platform": rec["platform"],
                "source_group": rec["source_group"],
                "sentence": rec["sentence"],
                "indexed_tokens": rec["indexed_tokens"],
                "gold_triplets_raw": rec["target_raw"],
                "gold_aspects": " || ".join(rec["aspects"]),
                "gold_opinions": " || ".join(rec["opinions"]),
                "gold_polarities": " || ".join(rec["polarities"]),
                "has_city_aspect": rec["has_city_aspect"],
                "has_infra_keyword": rec["has_infra_keyword"],
                "has_artificial_prefix": rec["has_artificial_prefix"],
                "op_has_comma": rec["op_has_comma"],
                "audit_group": "",
                "drift_notes": "",
                "suggested_aspect": "",
            })
            f_blind.write(rec["sentence"] + "\n")
            f_gold.write(rec["line"] + "\n")
            manifest_records.append({
                "sample_id": sample_id,
                "split": rec["split"],
                "line_idx": rec["line_idx"],
                "master_idx": rec["master_idx"],
                "parent_id": rec["parent_id"],
                "platform": rec["platform"],
                "source_group": rec["source_group"],
                "stratum_pol": rec["stratum_pol"],
                "has_city_aspect": rec["has_city_aspect"],
                "has_infra_keyword": rec["has_infra_keyword"],
                "has_artificial_prefix": rec["has_artificial_prefix"],
                "op_has_comma": rec["op_has_comma"],
            })

    summary = {
        "seed": args.seed,
        "source_dataset_dir": os.path.relpath(args.dataset_dir, ROOT_DIR).replace("\\", "/"),
        "total_samples": len(samples),
        "split_breakdown": dict(Counter(r["split"] for r in samples)),
        "source_group_breakdown": dict(Counter(r["source_group"] for r in samples)),
        "platform_breakdown": dict(Counter(r["platform"] for r in samples)),
        "polarity_stratum_breakdown": dict(Counter(r["stratum_pol"] for r in samples)),
        "auto_flag_counts": {
            "has_city_aspect": sum(1 for r in samples if r["has_city_aspect"]),
            "has_infra_keyword": sum(1 for r in samples if r["has_infra_keyword"]),
            "has_city_and_infra": sum(1 for r in samples if r["has_city_aspect"] and r["has_infra_keyword"]),
            "has_artificial_prefix": sum(1 for r in samples if r["has_artificial_prefix"]),
            "op_has_comma": sum(1 for r in samples if r["op_has_comma"]),
        },
        "files": {
            "review_csv": {"path": "data/audit/audit_200_schema_review.csv", "sha256": sha256_file(csv_path)},
            "blind_raw_txt": {"path": "data/audit/iaa_200_blind_raw.txt", "sha256": sha256_file(blind_path)},
            "gold_txt": {"path": "data/audit/audit_200_gold.txt", "sha256": sha256_file(gold_path)},
        },
        "records": manifest_records,
    }
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print(json.dumps({k: v for k, v in summary.items() if k != "records"}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
