#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/dataset/extract_v2_reannotation_queue.py
--------------------------------------------------------------------------------
Extracts the exact 1,432 real sentences flagged `needs_anti_greedy_review == True`
from `master_frozen_12k7.jsonl` and partitions them deterministically for Step 2
(Anti-Greedy v2.1 standardization) between Thuan & Hung:

  - data/audit/v2_reannotation/queues/test_118.jsonl              (100% double-checked)
  - data/audit/v2_reannotation/queues/dev_146.jsonl               (100% double-checked)
  - data/audit/v2_reannotation/queues/train_part1_thuan_584.jsonl (Thuan + Agent A)
  - data/audit/v2_reannotation/queues/train_part2_hung_584.jsonl  (Hung + Agent B)
  - data/audit/v2_reannotation/queues/queue_manifest.json

The train split (1,168 sentences) is stratified 50-50 across
`(source_group, has_comma_in_opinion, max_opinion_len >= 10)` so both annotators
receive identical difficulty distributions.
"""

import argparse
import hashlib
import json
import os
import random
from collections import Counter, defaultdict
from typing import Any, Dict, List, Tuple

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_MASTER = os.path.join(
    ROOT_DIR, "data", "processed", "aste_frozen_real_plus_allsyn", "master_frozen_12k7.jsonl"
)
DEFAULT_OUT_DIR = os.path.join(ROOT_DIR, "data", "audit", "v2_reannotation", "queues")


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def format_queue_record(rec: Dict[str, Any], queue_id: str) -> Dict[str, Any]:
    return {
        "queue_id": queue_id,
        "record_id": rec["record_id"],
        "master_line_idx": rec["master_line_idx"],
        "split": rec["split"],
        "source_group": rec["source_group"],
        "has_comma_in_opinion": rec["has_comma_in_opinion"],
        "max_opinion_len": rec["max_opinion_len"],
        "text": rec["text"],
        "triplets_readable": rec["triplets_readable"],
        "triplets_semeval_v2": rec["triplets_semeval_v2"],
    }


def write_jsonl(path: str, records: List[Dict[str, Any]], id_prefix: str) -> Dict[str, Any]:
    src_counts = Counter()
    comma_count = 0
    ge10_count = 0

    with open(path, "w", encoding="utf-8") as f:
        for idx, rec in enumerate(records, start=1):
            qid = f"{id_prefix}_{idx:04d}"
            item = format_queue_record(rec, qid)
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
            src_counts[rec["source_group"]] += 1
            if rec.get("has_comma_in_opinion"):
                comma_count += 1
            if rec.get("max_opinion_len", 0) >= 10:
                ge10_count += 1

    return {
        "path": os.path.relpath(path, ROOT_DIR).replace("\\", "/"),
        "count": len(records),
        "source_group_breakdown": dict(src_counts),
        "has_comma_in_opinion": comma_count,
        "max_opinion_ge_10": ge10_count,
        "sha256": sha256_file(path),
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extract Step-2 Anti-Greedy review queues (1,432 real sentences)."
    )
    parser.add_argument("--master", default=DEFAULT_MASTER, help="Path to master_frozen_12k7.jsonl")
    parser.add_argument("--out-dir", default=DEFAULT_OUT_DIR, help="Output queues directory")
    parser.add_argument("--seed", type=int, default=42, help="Deterministic RNG seed")
    args = parser.parse_args()

    rng = random.Random(args.seed)
    by_split: Dict[str, List[Dict[str, Any]]] = defaultdict(list)

    with open(args.master, "r", encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            if rec.get("is_real", False) and rec.get("needs_anti_greedy_review", False):
                by_split[rec["split"]].append(rec)

    test_recs = sorted(by_split["test"], key=lambda r: r["master_line_idx"])
    dev_recs = sorted(by_split["dev"], key=lambda r: r["master_line_idx"])
    train_recs = list(by_split["train"])

    # Stratified 50-50 split of train across (source_group, has_comma, ge_10)
    buckets: Dict[Tuple[str, bool, bool], List[Dict[str, Any]]] = defaultdict(list)
    for rec in train_recs:
        key = (
            rec["source_group"],
            bool(rec["has_comma_in_opinion"]),
            bool(rec["max_opinion_len"] >= 10),
        )
        buckets[key].append(rec)

    part1_thuan: List[Dict[str, Any]] = []
    part2_hung: List[Dict[str, Any]] = []
    toggle = 0
    for key in sorted(buckets.keys()):
        items = buckets[key]
        rng.shuffle(items)
        for rec in items:
            if toggle % 2 == 0:
                part1_thuan.append(rec)
            else:
                part2_hung.append(rec)
            toggle += 1

    part1_thuan.sort(key=lambda r: r["master_line_idx"])
    part2_hung.sort(key=lambda r: r["master_line_idx"])

    os.makedirs(args.out_dir, exist_ok=True)
    test_path = os.path.join(args.out_dir, f"test_{len(test_recs)}.jsonl")
    dev_path = os.path.join(args.out_dir, f"dev_{len(dev_recs)}.jsonl")
    tr1_path = os.path.join(args.out_dir, f"train_part1_thuan_{len(part1_thuan)}.jsonl")
    tr2_path = os.path.join(args.out_dir, f"train_part2_hung_{len(part2_hung)}.jsonl")

    manifest = {
        "seed": args.seed,
        "master_source": os.path.relpath(args.master, ROOT_DIR).replace("\\", "/"),
        "master_sha256": sha256_file(args.master),
        "total_flagged_real": len(test_recs) + len(dev_recs) + len(train_recs),
        "queues": {
            "test_double_check": write_jsonl(test_path, test_recs, "Q_TEST"),
            "dev_double_check": write_jsonl(dev_path, dev_recs, "Q_DEV"),
            "train_part1_thuan": write_jsonl(tr1_path, part1_thuan, "Q_TR1"),
            "train_part2_hung": write_jsonl(tr2_path, part2_hung, "Q_TR2"),
        },
    }

    manifest_path = os.path.join(args.out_dir, "queue_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f_m:
        json.dump(manifest, f_m, indent=2, ensure_ascii=False)

    print("=== STEP-2 ANTI-GREEDY QUEUE EXTRACTION COMPLETE ===")
    print(f"Total flagged real sentences: {manifest['total_flagged_real']}")
    for name, info in manifest["queues"].items():
        print(
            f"  {name:20s}: N={info['count']:4d} | sources={info['source_group_breakdown']} | "
            f"comma={info['has_comma_in_opinion']} | ge10={info['max_opinion_ge_10']}"
        )
    print(f"Manifest saved: {manifest_path}")


if __name__ == "__main__":
    main()
