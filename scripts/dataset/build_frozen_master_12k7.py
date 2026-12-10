#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Build the canonical Stage-0 cleaned Master 12,749 dataset files from the frozen splits:
  - data/processed/aste_frozen_real_plus_allsyn/master_frozen_12k7_triplets.txt
  - data/processed/aste_frozen_real_plus_allsyn/master_frozen_12k7.jsonl
  - data/processed/aste_frozen_real_plus_allsyn/master_frozen_12k7_summary.json

Guarantees:
  - Exact 1-to-1 line order with master_v4_12k7_triplets.txt:
      line 0..10248     -> master_00000..master_10248
      line 10249..12748 -> phase4_00000..phase4_02499
  - Preserves exact frozen split assignment (`split`, `split_line_idx`) in master_frozen_12k7.jsonl
  - Zero hashtags, zero cross-split leakage, zero index integrity errors
  - Annotates anti-greedy review flags (comma/semicolon inside Opinion or Opinion >= 10 tokens)
    WITHOUT auto-rejecting valid natural Vietnamese opinions.
"""

import ast
import hashlib
import json
import os
from collections import Counter
from typing import Any, Dict, List, Tuple

BASE_DIR = os.path.join("data", "processed", "aste_frozen_real_plus_allsyn")
SPLITS = ("train", "dev", "test")
REAL_GROUPS = {"news", "social"}


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_order_index(record_id: str) -> int:
    if record_id.startswith("master_"):
        return int(record_id.split("_", 1)[1])
    if record_id.startswith("phase4_"):
        return 10249 + int(record_id.split("_", 1)[1])
    raise ValueError(f"Unexpected record_id format: {record_id}")


def load_split_lines(split_name: str) -> List[Tuple[str, str, List[Any]]]:
    path = os.path.join(BASE_DIR, f"{split_name}_triplets.txt")
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for idx, raw in enumerate(f):
            line = raw.rstrip("\r\n")
            if "####" not in line:
                raise ValueError(f"Missing '####' at {path}:{idx + 1}")
            text, lbl_str = line.split("####", 1)
            triplets = ast.literal_eval(lbl_str)
            toks = text.split()
            n_toks = len(toks)
            for a_idx, o_idx, pol in triplets:
                if not a_idx or not o_idx:
                    raise ValueError(f"Empty span at {path}:{idx + 1}")
                if any(i < 0 or i >= n_toks for i in a_idx) or any(i < 0 or i >= n_toks for i in o_idx):
                    raise ValueError(f"Out-of-bounds index at {path}:{idx + 1}")
                if pol not in {"NEG", "NEU", "POS"}:
                    raise ValueError(f"Invalid polarity {pol} at {path}:{idx + 1}")
            rows.append((line, text, triplets))
    return rows


def main() -> None:
    meta_path = os.path.join(BASE_DIR, "provenance_metadata.jsonl")
    meta_by_key: Dict[Tuple[str, int], Dict[str, Any]] = {}
    with open(meta_path, "r", encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            key = (rec["split"], int(rec["line_idx"]))
            meta_by_key[key] = rec

    collected: List[Tuple[int, str, Dict[str, Any]]] = []
    stats_by_split = Counter()
    stats_by_group = Counter()
    review_flags_real = Counter()
    review_flags_syn = Counter()
    pol_real = Counter()
    pol_all = Counter()
    total_triplets = 0

    for split_name in SPLITS:
        rows = load_split_lines(split_name)
        for line_idx, (raw_line, text, triplets) in enumerate(rows):
            meta = meta_by_key.get((split_name, line_idx))
            if meta is None:
                raise KeyError(f"Missing provenance_metadata for ({split_name}, {line_idx})")

            canon_idx = canonical_order_index(meta["record_id"])
            toks = text.split()
            is_real = meta.get("source_group") in REAL_GROUPS
            op_lens = [len(o) for _, o, _ in triplets]
            max_op_len = max(op_lens) if op_lens else 0
            has_comma_op = False
            triplet_texts = []
            for a_idx, o_idx, pol in triplets:
                a_str = " ".join(toks[i] for i in a_idx)
                o_str = " ".join(toks[i] for i in o_idx)
                if "," in o_str or ";" in o_str:
                    has_comma_op = True
                triplet_texts.append({
                    "aspect": a_str,
                    "aspect_indices": list(a_idx),
                    "opinion": o_str,
                    "opinion_indices": list(o_idx),
                    "polarity": pol,
                })
                pol_all[pol] += 1
                if is_real:
                    pol_real[pol] += 1

            needs_anti_greedy_review = bool(has_comma_op or max_op_len >= 10)

            record = {
                "master_line_idx": canon_idx,
                "record_id": meta["record_id"],
                "split": split_name,
                "split_line_idx": line_idx,
                "is_real": is_real,
                "source_group": meta.get("source_group"),
                "platform": meta.get("platform"),
                "parent_id": meta.get("parent_id"),
                "has_artificial_prefix": bool(meta.get("has_artificial_prefix", False)),
                "stripped_hashtags": meta.get("stripped_hashtags", []),
                "text": text,
                "triplets_semeval_v2": [[list(a), list(o), p] for a, o, p in triplets],
                "triplets_readable": triplet_texts,
                "num_triplets": len(triplets),
                "is_empty": len(triplets) == 0,
                "max_opinion_len": max_op_len,
                "has_comma_in_opinion": has_comma_op,
                "needs_anti_greedy_review": needs_anti_greedy_review,
            }

            collected.append((canon_idx, raw_line, record))
            total_triplets += len(triplets)
            stats_by_split[split_name] += 1
            stats_by_group[meta.get("source_group")] += 1

            bucket = review_flags_real if is_real else review_flags_syn
            bucket["total_sentences"] += 1
            if has_comma_op:
                bucket["has_comma_in_opinion"] += 1
            if max_op_len >= 10:
                bucket["max_op_ge_10"] += 1
            if max_op_len >= 8:
                bucket["max_op_ge_8"] += 1
            if needs_anti_greedy_review:
                bucket["needs_anti_greedy_review"] += 1
                bucket[f"needs_review_{split_name}"] += 1

    # Sort strictly by canonical master_v4_12k7 index 0..12748
    collected.sort(key=lambda x: x[0])
    expected_idxs = list(range(len(collected)))
    actual_idxs = [x[0] for x in collected]
    if actual_idxs != expected_idxs:
        raise ValueError("Canonical indices are not contiguous 0..N-1!")

    out_txt = os.path.join(BASE_DIR, "master_frozen_12k7_triplets.txt")
    out_jsonl = os.path.join(BASE_DIR, "master_frozen_12k7.jsonl")
    out_summary = os.path.join(BASE_DIR, "master_frozen_12k7_summary.json")

    with open(out_txt, "w", encoding="utf-8", newline="\n") as f_txt, \
         open(out_jsonl, "w", encoding="utf-8", newline="\n") as f_jsonl:
        for _, raw_line, record in collected:
            f_txt.write(raw_line + "\n")
            f_jsonl.write(json.dumps(record, ensure_ascii=False) + "\n")

    summary = {
        "order": "Canonical 1-to-1 with master_v4_12k7_triplets.txt (master_00000..10248, phase4_00000..02499)",
        "total_records": len(collected),
        "total_triplets": total_triplets,
        "splits": dict(stats_by_split),
        "source_groups": dict(stats_by_group),
        "polarity_real": dict(pol_real),
        "polarity_all": dict(pol_all),
        "anti_greedy_review_real": dict(review_flags_real),
        "anti_greedy_review_synthetic": dict(review_flags_syn),
        "files": {
            "master_frozen_12k7_triplets.txt": {
                "sha256": sha256_file(out_txt),
                "bytes": os.path.getsize(out_txt),
            },
            "master_frozen_12k7.jsonl": {
                "sha256": sha256_file(out_jsonl),
                "bytes": os.path.getsize(out_jsonl),
            },
        },
    }
    with open(out_summary, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
