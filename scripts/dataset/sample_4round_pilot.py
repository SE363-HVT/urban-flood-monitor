#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/dataset/sample_4round_pilot.py
--------------------------------------------------------------------------------
Deterministically samples 4 disjoint stratified pilot rounds (50, 75, 100, 125 =
350 unique real sentences) from the Stage-0 frozen Master 12.7k JSONL for
strictly blind 2-annotator IAA calibration & certification.

Guarantees:
  - Uses ONLY real sentences (`is_real == True`).
  - Excludes all 200 sentences previously audited in Stage-0 (`audit_200_manifest.json`).
  - Split hygiene:
      * Rounds R1, R2, R3 (225 sentences — Guideline iteration) are drawn 100%
        from `train` + `dev` (ZERO `test` exposure during guideline refinement).
      * Round R4 (125 sentences — Certification on FROZEN guideline) includes
        held-out `test` (~24%), `dev` (~16%), and `train` (~60%) to verify
        certification IAA generalizes to eval splits.
  - Stratification in EVERY round:
      * ~10% empty (`[]`) sentences
      * 40% (`>= 35%`) Anti-Greedy hard sentences (`needs_anti_greedy_review == True`),
        balanced across `news` (16%) and `social` (24%)
      * Guaranteed `POS` (8%) and `NEU` (12%) representation in every round
      * ~40% News / ~60% Social overall
  - Document diversity: prioritizes unique `parent_id` across all 350 samples.
  - Strict blind output (`r{k}_blind_input.jsonl`): contains ONLY
    `pilot_id`, `record_id`, and `text` (ZERO labels or flags leaked).
"""

import argparse
import hashlib
import json
import os
import random
from collections import Counter, defaultdict
from typing import Any, Dict, List, Set, Tuple

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_MASTER = os.path.join(
    ROOT_DIR, "data", "processed", "aste_frozen_real_plus_allsyn", "master_frozen_12k7.jsonl"
)
DEFAULT_STAGE0_AUDIT = os.path.join(ROOT_DIR, "data", "audit", "audit_200_manifest.json")
DEFAULT_OUT_DIR = os.path.join(ROOT_DIR, "data", "audit", "iaa_4rounds")

# Exact per-round quotas summing to (50, 75, 100, 125) = 350
ROUND_SPECS: List[Tuple[int, int, Dict[str, int]]] = [
    (
        1,
        50,
        {
            "EMPTY": 5,
            "HARD_NEWS": 8,
            "HARD_SOCIAL": 12,
            "NORMAL_POS": 4,
            "NORMAL_NEU": 6,
            "NORMAL_NEG_NEWS": 7,
            "NORMAL_NEG_SOCIAL": 8,
        },
    ),
    (
        2,
        75,
        {
            "EMPTY": 8,
            "HARD_NEWS": 12,
            "HARD_SOCIAL": 18,
            "NORMAL_POS": 6,
            "NORMAL_NEU": 9,
            "NORMAL_NEG_NEWS": 10,
            "NORMAL_NEG_SOCIAL": 12,
        },
    ),
    (
        3,
        100,
        {
            "EMPTY": 10,
            "HARD_NEWS": 16,
            "HARD_SOCIAL": 24,
            "NORMAL_POS": 8,
            "NORMAL_NEU": 12,
            "NORMAL_NEG_NEWS": 14,
            "NORMAL_NEG_SOCIAL": 16,
        },
    ),
    (
        4,
        125,
        {
            "EMPTY": 13,
            "HARD_NEWS": 20,
            "HARD_SOCIAL": 30,
            "NORMAL_POS": 10,
            "NORMAL_NEU": 15,
            "NORMAL_NEG_NEWS": 17,
            "NORMAL_NEG_SOCIAL": 20,
        },
    ),
]


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def assign_stratum(rec: Dict[str, Any]) -> str:
    if rec.get("is_empty", False) or len(rec.get("triplets_semeval_v2", [])) == 0:
        return "EMPTY"
    src = rec.get("source_group", "social")
    if rec.get("needs_anti_greedy_review", False):
        return "HARD_NEWS" if src == "news" else "HARD_SOCIAL"
    pols = {t[2] for t in rec.get("triplets_semeval_v2", [])}
    if "POS" in pols:
        return "NORMAL_POS"
    if "NEU" in pols:
        return "NORMAL_NEU"
    return "NORMAL_NEG_NEWS" if src == "news" else "NORMAL_NEG_SOCIAL"


def load_stage0_excluded_master_indices(audit_manifest_path: str) -> Set[int]:
    if not os.path.exists(audit_manifest_path):
        return set()
    with open(audit_manifest_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return {int(r["master_idx"]) for r in data.get("records", []) if "master_idx" in r}


def pick_from_pool(
    pool: List[Dict[str, Any]],
    k: int,
    used_record_ids: Set[str],
    used_parent_ids: Set[str],
    rng: random.Random,
    preferred_splits: Set[str] | None = None,
) -> List[Dict[str, Any]]:
    """
    Pick `k` records from `pool`, prioritizing:
      1) Preferred split (if requested)
      2) Unseen `parent_id` (to maximize document independence across rounds)
    """
    candidates = [r for r in pool if r["record_id"] not in used_record_ids]
    if preferred_splits is not None:
        candidates = [r for r in candidates if r["split"] in preferred_splits]

    fresh_parent = [r for r in candidates if r.get("parent_id") not in used_parent_ids]
    reused_parent = [r for r in candidates if r.get("parent_id") in used_parent_ids]
    rng.shuffle(fresh_parent)
    rng.shuffle(reused_parent)

    chosen: List[Dict[str, Any]] = []
    seen_local_parents: Set[str] = set()

    # First pass: strictly unique parent_ids globally and locally
    for rec in fresh_parent:
        if len(chosen) == k:
            break
        pid = rec.get("parent_id") or rec["record_id"]
        if pid not in seen_local_parents:
            chosen.append(rec)
            seen_local_parents.add(pid)

    # Second pass: remaining fresh_parent (if same parent had multiple sentences)
    if len(chosen) < k:
        chosen_ids = {r["record_id"] for r in chosen}
        for rec in fresh_parent:
            if len(chosen) == k:
                break
            if rec["record_id"] not in chosen_ids:
                chosen.append(rec)
                chosen_ids.add(rec["record_id"])

    # Third pass: fallback to reused_parent only if needed
    if len(chosen) < k:
        chosen_ids = {r["record_id"] for r in chosen}
        for rec in reused_parent:
            if len(chosen) == k:
                break
            if rec["record_id"] not in chosen_ids:
                chosen.append(rec)
                chosen_ids.add(rec["record_id"])

    if len(chosen) < k:
        raise RuntimeError(
            f"Not enough candidates in pool: requested {k}, found {len(chosen)} "
            f"(preferred_splits={preferred_splits})"
        )

    for rec in chosen:
        used_record_ids.add(rec["record_id"])
        if rec.get("parent_id"):
            used_parent_ids.add(rec["parent_id"])
    return chosen


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Sample 4 disjoint stratified blind IAA pilot rounds (50/75/100/125 = 350)."
    )
    parser.add_argument("--master", default=DEFAULT_MASTER, help="Path to master_frozen_12k7.jsonl")
    parser.add_argument(
        "--stage0-audit",
        default=DEFAULT_STAGE0_AUDIT,
        help="Path to Stage-0 audit_200_manifest.json to exclude",
    )
    parser.add_argument("--out-dir", default=DEFAULT_OUT_DIR, help="Output directory")
    parser.add_argument("--seed", type=int, default=42, help="Deterministic RNG seed")
    args = parser.parse_args()

    rng = random.Random(args.seed)
    excluded_idx = load_stage0_excluded_master_indices(args.stage0_audit)

    by_stratum: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    total_real = 0
    excluded_count = 0

    with open(args.master, "r", encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            if not rec.get("is_real", False):
                continue
            total_real += 1
            if int(rec["master_line_idx"]) in excluded_idx:
                excluded_count += 1
                continue
            stratum = assign_stratum(rec)
            rec["_stratum"] = stratum
            by_stratum[stratum].append(rec)

    os.makedirs(args.out_dir, exist_ok=True)
    used_record_ids: Set[str] = set()
    used_parent_ids: Set[str] = set()

    manifest: Dict[str, Any] = {
        "seed": args.seed,
        "master_source": os.path.relpath(args.master, ROOT_DIR).replace("\\", "/"),
        "master_sha256": sha256_file(args.master),
        "total_real_in_master": total_real,
        "excluded_stage0_audit_200": excluded_count,
        "split_hygiene_policy": {
            "rounds_1_to_3": "train + dev ONLY (zero test-set exposure during guideline calibration)",
            "round_4_certification": "frozen guideline certification including held-out test (~24%), dev (~16%), train (~60%)",
        },
        "total_pilot_sentences": sum(n for _, n, _ in ROUND_SPECS),
        "rounds": {},
    }

    all_selected_ids: Set[str] = set()

    for round_num, expected_n, quotas in ROUND_SPECS:
        assert sum(quotas.values()) == expected_n, f"Quota sum mismatch for R{round_num}"
        round_records: List[Dict[str, Any]] = []

        if round_num <= 3:
            # R1-R3: strictly train + dev (never touch test during guideline refinement)
            for stratum, q in quotas.items():
                picked = pick_from_pool(
                    by_stratum[stratum],
                    q,
                    used_record_ids,
                    used_parent_ids,
                    rng,
                    preferred_splits={"train", "dev"},
                )
                round_records.extend(picked)
        else:
            # R4 (Frozen Guideline Certification): include ~24% test (30), ~16% dev (20), ~60% train (75)
            # Allocate ~24% of each stratum from `test`, ~16% from `dev`, rest from `train`
            for stratum, q in quotas.items():
                q_test = max(1, round(q * 0.24))
                q_dev = max(1, round(q * 0.16))
                q_train = q - q_test - q_dev
                if q_train < 0:
                    q_dev = max(0, q - q_test)
                    q_train = 0

                picked: List[Dict[str, Any]] = []
                for split_name, sub_q in (("test", q_test), ("dev", q_dev), ("train", q_train)):
                    if sub_q <= 0:
                        continue
                    try:
                        picked.extend(
                            pick_from_pool(
                                by_stratum[stratum],
                                sub_q,
                                used_record_ids,
                                used_parent_ids,
                                rng,
                                preferred_splits={split_name},
                            )
                        )
                    except RuntimeError:
                        # Fallback to any split if a rare stratum has fewer items in test/dev
                        picked.extend(
                            pick_from_pool(
                                by_stratum[stratum],
                                sub_q,
                                used_record_ids,
                                used_parent_ids,
                                rng,
                                preferred_splits=None,
                            )
                        )
                round_records.extend(picked)

        assert len(round_records) == expected_n
        rng.shuffle(round_records)

        round_dir = os.path.join(args.out_dir, f"round_{round_num}")
        os.makedirs(round_dir, exist_ok=True)
        blind_jsonl_path = os.path.join(round_dir, f"r{round_num}_blind_input.jsonl")

        split_counts = Counter()
        source_counts = Counter()
        stratum_counts = Counter()
        hard_count = 0
        empty_count = 0
        parent_set = set()
        id_map: List[Dict[str, Any]] = []

        with open(blind_jsonl_path, "w", encoding="utf-8") as f_out:
            for idx, rec in enumerate(round_records, start=1):
                pilot_id = f"R{round_num}_{idx:03d}"
                rid = rec["record_id"]
                assert rid not in all_selected_ids, f"Duplicate record_id across rounds: {rid}"
                all_selected_ids.add(rid)

                # STRICTLY BLIND: NO triplets, NO flags, NO polarity, NO source_group
                blind_obj = {
                    "pilot_id": pilot_id,
                    "record_id": rid,
                    "text": rec["text"],
                }
                f_out.write(json.dumps(blind_obj, ensure_ascii=False) + "\n")

                split_counts[rec["split"]] += 1
                source_counts[rec["source_group"]] += 1
                stratum_counts[rec["_stratum"]] += 1
                if rec.get("needs_anti_greedy_review", False):
                    hard_count += 1
                if rec.get("is_empty", False):
                    empty_count += 1
                if rec.get("parent_id"):
                    parent_set.add(rec["parent_id"])

                # Manifest stores provenance ONLY (NO gold triplets so no accidental leakage)
                id_map.append(
                    {
                        "pilot_id": pilot_id,
                        "record_id": rid,
                        "master_line_idx": rec["master_line_idx"],
                        "split": rec["split"],
                        "source_group": rec["source_group"],
                        "parent_id": rec.get("parent_id"),
                    }
                )

        manifest["rounds"][f"round_{round_num}"] = {
            "n_sentences": expected_n,
            "blind_input_path": os.path.relpath(blind_jsonl_path, ROOT_DIR).replace("\\", "/"),
            "blind_input_sha256": sha256_file(blind_jsonl_path),
            "unique_parent_ids": len(parent_set),
            "split_breakdown": dict(split_counts),
            "source_group_breakdown": dict(source_counts),
            "stratum_breakdown": dict(stratum_counts),
            "anti_greedy_hard_count": hard_count,
            "anti_greedy_hard_pct": round(hard_count / expected_n * 100.0, 2),
            "empty_v1_count": empty_count,
            "empty_v1_pct": round(empty_count / expected_n * 100.0, 2),
            "records": id_map,
        }

    manifest_path = os.path.join(args.out_dir, "pilot_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f_m:
        json.dump(manifest, f_m, indent=2, ensure_ascii=False)

    print("=== 4-ROUND PILOT SAMPLING COMPLETE ===")
    print(f"Total unique sentences: {len(all_selected_ids)} (excluded Stage-0 200: {excluded_count})")
    for r_key, r_info in manifest["rounds"].items():
        print(
            f"  {r_key}: N={r_info['n_sentences']} | "
            f"splits={r_info['split_breakdown']} | "
            f"sources={r_info['source_group_breakdown']} | "
            f"hard={r_info['anti_greedy_hard_count']} ({r_info['anti_greedy_hard_pct']}%) | "
            f"empty_v1={r_info['empty_v1_count']} ({r_info['empty_v1_pct']}%) | "
            f"unique_parents={r_info['unique_parent_ids']}"
        )
    print(f"Manifest saved: {manifest_path}")


if __name__ == "__main__":
    main()
