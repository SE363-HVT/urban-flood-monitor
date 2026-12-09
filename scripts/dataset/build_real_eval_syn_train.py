#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/dataset/build_real_eval_syn_train.py
--------------------------------------------------------------------------------
Build an experiment dataset directory (`data/processed/aste_real_eval_syn_train/`)
where:
  - ALL synthetic records (v3 expert_curation + v3 cda_synthetic_inversion + phase4)
    are placed strictly in `train_triplets.txt`.
  - Real-world records (6,880 rows) are split 80 / 10 / 10 into `train`, `dev`, `test`
    using connected-component grouping over `parent_id` and normalized text so
    `dev` and `test` are 100% real-world with zero text or parent_id leakage.
"""

import argparse
import hashlib
import json
import os
import random
import re
import sys
from collections import Counter, defaultdict
from typing import Dict, List, Set, Tuple

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from AI.adapters.semeval_v2_loader import parse_semeval_v2_string

DEFAULT_MASTER_V2 = os.path.join(ROOT_DIR, "data", "processed", "aste_v3_format", "master_v2_10k_triplets.txt")
DEFAULT_V3_META_JSON = os.path.join(ROOT_DIR, "data", "processed", "hcmc_flood_annotated_v3_multimodal.json")
DEFAULT_PHASE4 = os.path.join(ROOT_DIR, "data", "validate_label", "thuan", "phase4.txt")
DEFAULT_OUTPUT_DIR = os.path.join(ROOT_DIR, "data", "processed", "aste_real_eval_syn_train")

SYNTHETIC_PLATFORMS = {"expert_curation", "cda_synthetic_inversion"}
RANDOM_SEED = 42


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def normalize_for_dedup(sentence: str) -> str:
    s = re.sub(
        r"^Tại\s+(?:TP\.?\s*Hồ\s+Chí\s+Minh|TPHCM|TP\.?\s*HCM)\s*,\s*",
        "",
        sentence.strip(),
        flags=re.IGNORECASE,
    )
    s = re.sub(r"\bở\s+(?:TPHCM|TP\.?\s*HCM|TP\.?\s*Hồ\s+Chí\s+Minh)\b", "", s, flags=re.IGNORECASE)
    return re.sub(r"[\W_]+", "", s.lower())


class DisjointSet:
    def __init__(self, n: int):
        self.parent = list(range(n))

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[rb] = ra


def summarize_lines(lines: List[str]) -> Dict[str, object]:
    pol_counts = Counter({"NEG": 0, "NEU": 0, "POS": 0})
    labeled = 0
    empty = 0
    total_triplets = 0
    for line in lines:
        _, tgt = line.split("####", 1)
        trips = parse_semeval_v2_string(tgt)
        if trips:
            labeled += 1
            total_triplets += len(trips)
            for _, _, p in trips:
                pol_counts[p.upper()] += 1
        else:
            empty += 1
    return {
        "total_records": len(lines),
        "labeled_records": labeled,
        "rejected_records": empty,
        "rejected_pct": round(empty / max(1, len(lines)) * 100.0, 2),
        "total_triplets": total_triplets,
        "polarity": dict(pol_counts),
    }


def main():
    parser = argparse.ArgumentParser(description="Build train-synthetic + real-only dev/test ASTE dataset.")
    parser.add_argument("--master_v2", default=DEFAULT_MASTER_V2)
    parser.add_argument("--v3_meta", default=DEFAULT_V3_META_JSON)
    parser.add_argument("--phase4", default=DEFAULT_PHASE4)
    parser.add_argument("--output_dir", default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--seed", type=int, default=RANDOM_SEED)
    args = parser.parse_args()

    with open(args.v3_meta, "r", encoding="utf-8") as f:
        v3_meta = json.load(f)
    with open(args.master_v2, "r", encoding="utf-8") as f:
        master_lines = [l.rstrip("\n") for l in f if l.strip()]
    with open(args.phase4, "r", encoding="utf-8") as f:
        phase4_lines = [l.rstrip("\n") for l in f if l.strip()]

    if len(master_lines) != len(v3_meta):
        raise ValueError(f"Line count mismatch: master={len(master_lines)} vs meta={len(v3_meta)}")

    real_records: List[Dict[str, object]] = []
    syn_v3_lines: List[str] = []
    syn_v3_platforms = Counter()

    for idx, (line, meta) in enumerate(zip(master_lines, v3_meta)):
        plat = str(meta.get("source", {}).get("platform") or "unknown")
        is_syn = (plat in SYNTHETIC_PLATFORMS) or bool(meta.get("is_counterfactual_augmented"))
        sent, tgt = line.split("####", 1)
        trips = parse_semeval_v2_string(tgt)
        pols = {p.upper() for _, _, p in trips}
        if is_syn:
            syn_v3_lines.append(line)
            syn_v3_platforms[plat] += 1
        else:
            real_records.append({
                "orig_idx": idx,
                "line": line,
                "sent": sent,
                "norm": normalize_for_dedup(sent),
                "parent_id": str(meta.get("parent_id") or f"row_{idx}"),
                "platform": plat,
                "pols": pols,
                "is_empty": len(trips) == 0,
            })

    # Also compute normalized keys of all synthetic lines so no synthetic text collides with real dev/test
    syn_all_lines = syn_v3_lines + phase4_lines
    syn_norms: Set[str] = {normalize_for_dedup(l.split("####", 1)[0]) for l in syn_all_lines}

    # Build connected components over real records by parent_id AND normalized text
    n_real = len(real_records)
    dsu = DisjointSet(n_real)
    by_parent: Dict[str, int] = {}
    by_norm: Dict[str, int] = {}

    for idx, rec in enumerate(real_records):
        pid = rec["parent_id"]
        if pid in by_parent:
            dsu.union(idx, by_parent[pid])
        else:
            by_parent[pid] = idx

        nk = rec["norm"]
        if nk:
            if nk in by_norm:
                dsu.union(idx, by_norm[nk])
            else:
                by_norm[nk] = idx

    groups_map: Dict[int, List[int]] = defaultdict(list)
    for idx in range(n_real):
        groups_map[dsu.find(idx)].append(idx)

    # Separate groups whose normalized text collides with any synthetic line -> lock into train
    locked_train_groups: List[List[int]] = []
    free_groups: List[List[int]] = []
    for members in groups_map.values():
        if any(real_records[m]["norm"] in syn_norms for m in members):
            locked_train_groups.append(members)
        else:
            free_groups.append(members)

    # Bucket free groups by rarest polarity present so POS/NEU/EMPTY distribute evenly
    rng = random.Random(args.seed)
    buckets: Dict[str, List[List[int]]] = defaultdict(list)
    for members in free_groups:
        pols = set().union(*(real_records[m]["pols"] for m in members))
        all_empty = all(real_records[m]["is_empty"] for m in members)
        if "POS" in pols:
            key = "POS"
        elif "NEU" in pols:
            key = "NEU"
        elif all_empty:
            key = "EMPTY"
        else:
            key = "NEG"
        buckets[key].append(members)

    target_train = round(n_real * 0.80) - sum(len(g) for g in locked_train_groups)
    target_dev = round(n_real * 0.10)
    target_test = n_real - round(n_real * 0.80) - target_dev

    split_real: Dict[str, List[int]] = {"train": [], "dev": [], "test": []}
    for members in locked_train_groups:
        split_real["train"].extend(members)

    targets = {"train": max(0, target_train), "dev": target_dev, "test": target_test}
    assigned = {"train": 0, "dev": 0, "test": 0}

    # Greedy proportional allocation per stratum
    for bucket_name in ("POS", "NEU", "EMPTY", "NEG"):
        b_groups = buckets.get(bucket_name, [])
        rng.shuffle(b_groups)
        # Sort larger groups first within shuffled tie-break for balanced group placement
        b_groups.sort(key=len, reverse=True)
        for members in b_groups:
            # Score by deficit ratio remaining in each split
            def _deficit_ratio(sp: str) -> float:
                tgt_val = max(1, targets[sp])
                return (targets[sp] - assigned[sp]) / tgt_val

            chosen = max(("dev", "test", "train"), key=lambda sp: (_deficit_ratio(sp), sp == "train"))
            split_real[chosen].extend(members)
            assigned[chosen] += len(members)

    train_real_lines = [real_records[i]["line"] for i in sorted(split_real["train"])]
    dev_lines = [real_records[i]["line"] for i in sorted(split_real["dev"])]
    test_lines = [real_records[i]["line"] for i in sorted(split_real["test"])]

    train_all_lines = train_real_lines + syn_all_lines
    rng.shuffle(train_all_lines)

    # Strict leakage assertions
    norms_by_split = {
        "train": {normalize_for_dedup(l.split("####", 1)[0]) for l in train_all_lines},
        "dev": {real_records[i]["norm"] for i in split_real["dev"]},
        "test": {real_records[i]["norm"] for i in split_real["test"]},
    }
    pids_by_split = {
        "train_real": {real_records[i]["parent_id"] for i in split_real["train"]},
        "dev": {real_records[i]["parent_id"] for i in split_real["dev"]},
        "test": {real_records[i]["parent_id"] for i in split_real["test"]},
    }

    overlap_td = len(norms_by_split["train"] & norms_by_split["dev"])
    overlap_tt = len(norms_by_split["train"] & norms_by_split["test"])
    overlap_dt = len(norms_by_split["dev"] & norms_by_split["test"])
    pid_td = len(pids_by_split["train_real"] & pids_by_split["dev"])
    pid_tt = len(pids_by_split["train_real"] & pids_by_split["test"])
    pid_dt = len(pids_by_split["dev"] & pids_by_split["test"])

    assert overlap_td == 0 and overlap_tt == 0 and overlap_dt == 0, (overlap_td, overlap_tt, overlap_dt)
    assert pid_td == 0 and pid_tt == 0 and pid_dt == 0, (pid_td, pid_tt, pid_dt)

    os.makedirs(args.output_dir, exist_ok=True)
    out_paths = {
        "train": os.path.join(args.output_dir, "train_triplets.txt"),
        "dev": os.path.join(args.output_dir, "dev_triplets.txt"),
        "test": os.path.join(args.output_dir, "test_triplets.txt"),
    }
    for sp, lines in (("train", train_all_lines), ("dev", dev_lines), ("test", test_lines)):
        with open(out_paths[sp], "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")

    train_stats = summarize_lines(train_all_lines)
    train_real_stats = summarize_lines(train_real_lines)
    syn_stats = summarize_lines(syn_all_lines)
    dev_stats = summarize_lines(dev_lines)
    test_stats = summarize_lines(test_lines)

    metadata = {
        "dataset_name": "HCMC Urban Flood ASTE (All Synthetic in Train Only + 100% Real-World Dev/Test)",
        "random_seed": args.seed,
        "composition": {
            "total_records": len(train_all_lines) + len(dev_lines) + len(test_lines),
            "real_world_total": n_real,
            "synthetic_total_train_only": len(syn_all_lines),
            "synthetic_breakdown": {
                "v3_expert_curation": syn_v3_platforms.get("expert_curation", 0),
                "v3_cda_synthetic_inversion": syn_v3_platforms.get("cda_synthetic_inversion", 0),
                "phase4_thuan": len(phase4_lines),
            },
            "real_platform_breakdown": dict(Counter(r["platform"] for r in real_records)),
        },
        "leakage_checks": {
            "unique_real_connected_groups": len(groups_map),
            "locked_train_groups_matching_syn_text": len(locked_train_groups),
            "synthetic_in_dev": 0,
            "synthetic_in_test": 0,
            "cross_split_norm_text_overlap": {
                "train_dev": overlap_td,
                "train_test": overlap_tt,
                "dev_test": overlap_dt,
            },
            "cross_split_parent_id_overlap": {
                "train_dev": pid_td,
                "train_test": pid_tt,
                "dev_test": pid_dt,
            },
        },
        "splits": {
            "train": {
                "file": "train_triplets.txt",
                "sha256": sha256_file(out_paths["train"]),
                "real_records": len(train_real_lines),
                "synthetic_records": len(syn_all_lines),
                "real_stats": train_real_stats,
                "synthetic_stats": syn_stats,
                **train_stats,
            },
            "dev": {
                "file": "dev_triplets.txt",
                "sha256": sha256_file(out_paths["dev"]),
                "real_records": len(dev_lines),
                "synthetic_records": 0,
                **dev_stats,
            },
            "test": {
                "file": "test_triplets.txt",
                "sha256": sha256_file(out_paths["test"]),
                "real_records": len(test_lines),
                "synthetic_records": 0,
                **test_stats,
            },
        },
    }

    meta_path = os.path.join(args.output_dir, "split_metadata.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    print(json.dumps(metadata, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
