#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/dataset/strip_provenance_and_freeze_splits.py
--------------------------------------------------------------------------------
Stage 0.2 of KE_HOACH_XU_LY_REVIEW_VA_HOAN_THIEN_BAI_BAO_ASTE.md &
QUY_TRINH_CHUAN_BAO_CAO_BAI_BAO_ASTE.md:

1. Strips all provenance `#` hashtags (`# vnexpress # vnego`, `# tiktoknews`,
   `# saigon`, ...) while keeping 100% of gold Aspect/Opinion spans intact and
   saving all stripped hashtags + `news` vs `social` source flags into
   `provenance_metadata.jsonl`.
2. Runs a SplitGuard-style Near-Duplicate Audit (TF-IDF 1-2 gram cosine >= 0.90
   + word-bigram Jaccard >= 0.90) on real records, merges any near-duplicate
   pairs into the same connected component alongside `parent_id` and normalized
   text, and guarantees ZERO near-duplicate / exact / parent_id leakage across
   `train`, `dev`, and `test`.
3. Freezes ONE canonical 100% real-world `dev_triplets.txt` (688) and
   `test_triplets.txt` (688) with identical SHA-256 hashes across all 6
   experiment directories:
     - data/processed/aste_frozen_real_only/          (5,504 real)
     - data/processed/aste_frozen_real_plus_v3syn/    (5,504 real + 2,483 expert + 886 CDA = 8,873)
     - data/processed/aste_frozen_real_plus_allsyn/   (5,504 real + 5,869 syn = 11,373)
     - data/processed/aste_frozen_ablation_expert/    (5,504 real + 2,483 expert = 7,987)
     - data/processed/aste_frozen_ablation_cda/       (5,504 real + 886 CDA = 6,390)
     - data/processed/aste_frozen_ablation_phase4/    (5,504 real + 2,500 phase4 = 8,004)
4. Saves `split_ids.json`, `provenance_metadata.jsonl`, and `split_metadata.json`
   (including explicit Cờ đỏ #4 Index Convention and SHA-256 checksums) in every
   frozen directory.
"""

import argparse
import hashlib
import json
import math
import os
import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from typing import Any, Dict, List, Set, Tuple

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from AI.adapters.semeval_v2_loader import parse_semeval_v2_string

DEFAULT_SOURCE_DIR = os.path.join(ROOT_DIR, "data", "processed", "aste_real_eval_syn_train")
DEFAULT_MASTER_V2 = os.path.join(ROOT_DIR, "data", "processed", "aste_v3_format", "master_v2_10k_triplets.txt")
DEFAULT_V3_META = os.path.join(ROOT_DIR, "data", "processed", "hcmc_flood_annotated_v3_multimodal.json")
DEFAULT_PHASE4 = os.path.join(ROOT_DIR, "data", "validate_label", "thuan", "phase4.txt")
DEFAULT_PROCESSED_DIR = os.path.join(ROOT_DIR, "data", "processed")

SYNTHETIC_PLATFORMS = {"expert_curation", "cda_synthetic_inversion"}
RANDOM_SEED = 42
NEAR_DUP_THRESHOLD = 0.90

ARTIFICIAL_PREFIX_RE = re.compile(
    r"^Tại\s+(?:TP\.?\s*Hồ\s+Chí\s+Minh|TPHCM|TP\.?\s*HCM)\s*,\s*",
    re.IGNORECASE,
)

INDEX_CONVENTION_SPEC = {
    "unit": "whitespace/syllable-level",
    "base": "0-based",
    "endpoints": "inclusive_both_ends",
    "punctuation": "isolated_as_independent_tokens",
    "description_vi": (
        "Chỉ số token tính ở mức âm tiết/khoảng trắng (whitespace/syllable-level), "
        "đánh số từ 0 (0-based), đóng ở cả hai đầu (inclusive endpoints), dấu câu được "
        "tách thành token độc lập — phân biệt rõ với Vi-AbSQA (tách từ ghép bằng _) "
        "và UIT-ViSD4SA (chỉ số ký tự character offsets)."
    ),
    "description_en": (
        "0-based whitespace/syllable-level token indices with inclusive start and end "
        "endpoints and punctuation isolated as standalone tokens (distinct from Vi-AbSQA "
        "word-segmented '_' tokens and UIT-ViSD4SA character offsets)."
    ),
}


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def normalize_for_dedup(sentence: str) -> str:
    s = ARTIFICIAL_PREFIX_RE.sub("", sentence.strip())
    s = re.sub(r"\bở\s+(?:TPHCM|TP\.?\s*HCM|TP\.?\s*Hồ\s+Chí\s+Minh)\b", "", s, flags=re.IGNORECASE)
    res = re.sub(r"[\W_]+", "", s.lower())
    if not res:
        res = re.sub(r"[\W_]+", "", sentence.lower())
    return res


def is_pure_punct(tok: str) -> bool:
    return bool(tok) and all(unicodedata.category(ch)[0] in ("P", "S") for ch in tok)


def strip_hashtags_from_line(line: str) -> Tuple[str, List[str], List[str]]:
    """
    Remove all `#` provenance tokens while preserving 100% of gold spans.
    Returns:
      (new_semeval_line, stripped_hashtags, bare_hash_before_span_tokens)
    """
    sent, tgt = line.split("####", 1)
    tokens = sent.split()
    triplets = parse_semeval_v2_string(tgt)

    span_indices: Set[int] = set()
    for a, o, _ in triplets:
        span_indices.update(a)
        span_indices.update(o)

    removed_indices: Set[int] = set()
    stripped_hashtags: List[str] = []
    bare_hash_spans: List[str] = []

    i = 0
    n = len(tokens)
    while i < n:
        tok = tokens[i]
        if tok == "#":
            removed_indices.add(i)
            if i + 1 < n and (i + 1) not in span_indices and not is_pure_punct(tokens[i + 1]):
                removed_indices.add(i + 1)
                stripped_hashtags.append("#" + tokens[i + 1])
                i += 2
                continue
            elif i + 1 < n and (i + 1) in span_indices:
                bare_hash_spans.append("#" + tokens[i + 1])
            else:
                stripped_hashtags.append("#")
        elif tok.startswith("#") and len(tok) > 1:
            if i not in span_indices:
                removed_indices.add(i)
                stripped_hashtags.append(tok)
            else:
                # Edge safeguard: strip leading '#' char only if attached inside span
                tokens[i] = tok.lstrip("#") or tok
                bare_hash_spans.append(tok)
        i += 1

    old_to_new: Dict[int, int] = {}
    new_tokens: List[str] = []
    for old_i, tok in enumerate(tokens):
        if old_i in removed_indices:
            continue
        old_to_new[old_i] = len(new_tokens)
        new_tokens.append(tok)

    if not new_tokens:
        raise ValueError(f"Line became empty after hashtag stripping: {line[:100]}")

    new_triplets = []
    for a, o, pol in triplets:
        new_a = [old_to_new[idx] for idx in a]
        new_o = [old_to_new[idx] for idx in o]
        # Verify exact token identity & contiguity
        assert new_a == list(range(new_a[0], new_a[-1] + 1)), f"Non-contiguous aspect after strip: {a} -> {new_a} | {line}"
        assert new_o == list(range(new_o[0], new_o[-1] + 1)), f"Non-contiguous opinion after strip: {o} -> {new_o} | {line}"
        assert [new_tokens[x] for x in new_a] == [tokens[x] for x in a], f"Aspect mismatch after strip: {line}"
        assert [new_tokens[x] for x in new_o] == [tokens[x] for x in o], f"Opinion mismatch after strip: {line}"
        new_triplets.append((new_a, new_o, pol))

    assert all(t != "#" and not t.startswith("#") for t in new_tokens), f"Residual # token in: {' '.join(new_tokens)}"

    new_sent = " ".join(new_tokens)
    new_line = f"{new_sent}####{repr(new_triplets)}"
    return new_line, stripped_hashtags, bare_hash_spans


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


def tokenize_ngrams_for_similarity(sentence: str) -> Tuple[List[str], Set[str]]:
    s = ARTIFICIAL_PREFIX_RE.sub("", sentence.strip()).lower()
    toks = re.findall(r"\w+", s)
    bigrams = [f"{toks[i]}_{toks[i + 1]}" for i in range(len(toks) - 1)]
    grams = toks + bigrams
    shingles = set(bigrams) if bigrams else set(toks)
    return grams, shingles


def build_tfidf_and_shingles(sentences: List[str]) -> Tuple[List[Dict[str, float]], List[Set[str]]]:
    n_docs = len(sentences)
    doc_tfs: List[Counter] = []
    shingles_list: List[Set[str]] = []
    df: Counter = Counter()

    for sent in sentences:
        grams, shingles = tokenize_ngrams_for_similarity(sent)
        c = Counter(grams)
        doc_tfs.append(c)
        shingles_list.append(shingles)
        for g in c:
            df[g] += 1

    idf = {g: math.log((n_docs + 1) / (cnt + 1)) + 1.0 for g, cnt in df.items()}
    vecs: List[Dict[str, float]] = []
    for c in doc_tfs:
        v = {g: tf * idf[g] for g, tf in c.items()}
        norm = math.sqrt(sum(w * w for w in v.values())) or 1.0
        vecs.append({g: w / norm for g, w in v.items()})
    return vecs, shingles_list


def find_near_dup_pairs(
    vecs: List[Dict[str, float]],
    shingles_list: List[Set[str]],
    idx_a: List[int],
    idx_b: List[int],
    threshold: float = NEAR_DUP_THRESHOLD,
    same_set: bool = False,
) -> Tuple[List[Tuple[float, int, int]], List[Tuple[float, int, int]]]:
    """
    Returns (tfidf_pairs, jaccard_pairs) with similarity >= threshold.
    Uses exact inverted-index accumulation (no approximate false negatives).
    """
    inv: Dict[str, List[Tuple[int, float]]] = defaultdict(list)
    for i in idx_a:
        for g, w in vecs[i].items():
            inv[g].append((i, w))

    tfidf_pairs: List[Tuple[float, int, int]] = []
    jaccard_pairs: List[Tuple[float, int, int]] = []

    for j in idx_b:
        scores: Dict[int, float] = defaultdict(float)
        for g, wj in vecs[j].items():
            for i, wi in inv.get(g, ()):
                if same_set and i >= j:
                    continue
                scores[i] += wi * wj
        sh_j = shingles_list[j]
        for i, sc in scores.items():
            if sc >= threshold:
                tfidf_pairs.append((sc, i, j))
            # Also check exact word-bigram Jaccard >= threshold on candidates with high TF-IDF overlap
            if sc >= 0.70 and sh_j and shingles_list[i]:
                inter = len(shingles_list[i] & sh_j)
                if inter:
                    jac = inter / len(shingles_list[i] | sh_j)
                    if jac >= threshold:
                        jaccard_pairs.append((jac, i, j))

    tfidf_pairs.sort(reverse=True)
    jaccard_pairs.sort(reverse=True)
    return tfidf_pairs, jaccard_pairs


def summarize_records(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    pol_counts = Counter({"NEG": 0, "NEU": 0, "POS": 0})
    source_groups = Counter()
    platforms = Counter()
    labeled = 0
    empty = 0
    total_triplets = 0
    hashtag_stripped_rows = 0
    total_hashtags_stripped = 0
    prefix_rows = 0

    for rec in records:
        source_groups[rec["source_group"]] += 1
        platforms[rec["platform"]] += 1
        if rec["stripped_hashtags"] or rec["bare_hash_before_span"]:
            hashtag_stripped_rows += 1
            total_hashtags_stripped += len(rec["stripped_hashtags"]) + len(rec["bare_hash_before_span"])
        if rec["has_artificial_prefix"]:
            prefix_rows += 1

        _, tgt = rec["clean_line"].split("####", 1)
        trips = parse_semeval_v2_string(tgt)
        if trips:
            labeled += 1
            total_triplets += len(trips)
            for _, _, p in trips:
                pol_counts[p.upper()] += 1
        else:
            empty += 1

    return {
        "total_records": len(records),
        "labeled_records": labeled,
        "rejected_records": empty,
        "rejected_pct": round(empty / max(1, len(records)) * 100.0, 2),
        "total_triplets": total_triplets,
        "polarity": dict(pol_counts),
        "source_group_breakdown": dict(source_groups),
        "platform_breakdown": dict(platforms),
        "hashtag_stripped_rows": hashtag_stripped_rows,
        "total_hashtags_stripped": total_hashtags_stripped,
        "artificial_prefix_rows": prefix_rows,
        "artificial_prefix_pct": round(prefix_rows / max(1, len(records)) * 100.0, 2),
    }


def allocate_exact_split(
    real_records: List[Dict[str, Any]],
    groups: List[List[int]],
    locked_group_indices: Set[int],
    target_dev: int,
    target_test: int,
    seed: int,
    old_dev_set: Set[int] = None,
    old_test_set: Set[int] = None,
) -> Dict[str, List[int]]:
    """
    Stratified connected-component allocation hitting EXACTLY target_dev and target_test
    (and n_real - target_dev - target_test for train) with 0 group splitting, anchored
    on pure components of `aste_real_eval_syn_train` (`old_dev_set`, `old_test_set`) for
    maximum split stability while eliminating 100% of cross-split near-duplicates.
    """
    rng = random.Random(seed)
    n_real = len(real_records)
    target_train = n_real - target_dev - target_test
    old_dev_set = old_dev_set or set()
    old_test_set = old_test_set or set()
    has_anchor = bool(old_dev_set or old_test_set)
    old_train_set = set(range(n_real)) - old_dev_set - old_test_set

    split_groups: Dict[str, List[List[int]]] = {"train": [], "dev": [], "test": []}
    assigned = {"train": 0, "dev": 0, "test": 0}
    targets = {"train": target_train, "dev": target_dev, "test": target_test}
    locked_group_obj_ids: Set[int] = set()

    def _group_bucket_and_weight(members: List[int]) -> Tuple[Tuple[str, str], float]:
        pos_c = sum(1 for m in members for p in real_records[m]["pol_list"] if p == "POS")
        neu_c = sum(1 for m in members for p in real_records[m]["pol_list"] if p == "NEU")
        all_empty = all(real_records[m]["is_empty"] for m in members)
        if pos_c > 0:
            pkey, w = "POS", float(pos_c)
        elif neu_c > 0:
            pkey, w = "NEU", float(neu_c)
        elif all_empty:
            pkey, w = "EMPTY", float(len(members))
        else:
            pkey, w = "NEG", float(len(members))
        news_cnt = sum(1 for m in members if real_records[m]["source_group"] == "news")
        skey = "news" if news_cnt * 2 >= len(members) else "social"
        return (pkey, skey), w

    corpus_stratum: Dict[Tuple[str, str], float] = Counter()
    for members in groups:
        bkey, w = _group_bucket_and_weight(members)
        corpus_stratum[bkey] += w

    stratum_targets = {
        sp: {bkey: val * (targets[sp] / n_real) for bkey, val in corpus_stratum.items()}
        for sp in ("train", "dev", "test")
    }
    stratum_assigned = {sp: Counter() for sp in ("train", "dev", "test")}

    def _place(sp: str, members: List[int], is_locked: bool = False) -> None:
        split_groups[sp].append(members)
        assigned[sp] += len(members)
        bkey, w = _group_bucket_and_weight(members)
        stratum_assigned[sp][bkey] += w
        if is_locked:
            locked_group_obj_ids.add(id(members))

    free_groups: List[List[int]] = []
    for gi, members in enumerate(groups):
        if gi in locked_group_indices:
            _place("train", members, is_locked=True)
        elif has_anchor:
            if all(m in old_dev_set for m in members) and assigned["dev"] + len(members) <= target_dev:
                _place("dev", members, is_locked=True)
            elif all(m in old_test_set for m in members) and assigned["test"] + len(members) <= target_test:
                _place("test", members, is_locked=True)
            elif not all(m in old_train_set for m in members):
                # Mixed cross-split near-duplicate cluster -> consolidate into train
                _place("train", members, is_locked=True)
            else:
                free_groups.append(members)
        else:
            free_groups.append(members)

    # Stratify free groups by (rarest polarity, majority source_group)
    buckets: Dict[Tuple[str, str], List[List[int]]] = defaultdict(list)
    for members in free_groups:
        bkey, _ = _group_bucket_and_weight(members)
        buckets[bkey].append(members)

    for pkey in ("POS", "NEU", "EMPTY", "NEG"):
        for skey in ("news", "social"):
            bkey = (pkey, skey)
            b_groups = buckets.get(bkey, [])
            rng.shuffle(b_groups)
            b_groups.sort(key=len, reverse=True)
            for members in b_groups:
                sz = len(members)
                # Prefer splits that still have capacity >= sz (avoid overshoot on dev/test)
                eligible = [sp for sp in ("dev", "test", "train") if assigned[sp] + sz <= targets[sp]]
                if not eligible:
                    eligible = ["train"]

                def _score(sp: str) -> Tuple[float, float, bool]:
                    st_tgt = max(1.0, stratum_targets[sp].get(bkey, 1.0))
                    st_def = (stratum_targets[sp].get(bkey, 0.0) - stratum_assigned[sp][bkey]) / st_tgt
                    ov_def = (targets[sp] - assigned[sp]) / max(1, targets[sp])
                    return (st_def, ov_def, sp == "train")

                chosen = max(eligible, key=_score)
                _place(chosen, members, is_locked=False)

    # Fine-tune exact counts if any 1-element deficit remains in dev/test by swapping singletons from train
    for sp in ("dev", "test"):
        while assigned[sp] < targets[sp]:
            need = targets[sp] - assigned[sp]
            # Pick a singleton (or size <= need) group from train that is NOT locked
            cand_idx = next(
                (i for i, g in enumerate(split_groups["train"]) if len(g) <= need and id(g) not in locked_group_obj_ids),
                None,
            )
            if cand_idx is None:
                raise RuntimeError(f"Could not exactly satisfy target for {sp}: assigned={assigned[sp]}, target={targets[sp]}")
            g = split_groups["train"].pop(cand_idx)
            split_groups[sp].append(g)
            assigned["train"] -= len(g)
            assigned[sp] += len(g)

    assert assigned["train"] == target_train, (assigned["train"], target_train)
    assert assigned["dev"] == target_dev, (assigned["dev"], target_dev)
    assert assigned["test"] == target_test, (assigned["test"], target_test)

    return {
        sp: sorted(m for g in g_list for m in g)
        for sp, g_list in split_groups.items()
    }


def write_frozen_dataset(
    out_dir: str,
    dataset_label: str,
    train_records: List[Dict[str, Any]],
    dev_records: List[Dict[str, Any]],
    test_records: List[Dict[str, Any]],
    near_dup_audit: Dict[str, Any],
    seed: int,
) -> Dict[str, Any]:
    os.makedirs(out_dir, exist_ok=True)
    rng = random.Random(seed)
    train_ordered = list(train_records)
    rng.shuffle(train_ordered)

    split_map = {
        "train": train_ordered,
        "dev": dev_records,
        "test": test_records,
    }
    paths = {
        sp: os.path.join(out_dir, f"{sp}_triplets.txt")
        for sp in ("train", "dev", "test")
    }
    for sp, recs in split_map.items():
        with open(paths[sp], "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(r["clean_line"] for r in recs) + "\n")

    # Write provenance_metadata.jsonl (all splits)
    prov_path = os.path.join(out_dir, "provenance_metadata.jsonl")
    with open(prov_path, "w", encoding="utf-8", newline="\n") as f:
        for sp in ("train", "dev", "test"):
            for line_idx, r in enumerate(split_map[sp]):
                entry = {
                    "record_id": r["record_id"],
                    "split": sp,
                    "line_idx": line_idx,
                    "source_group": r["source_group"],
                    "platform": r["platform"],
                    "parent_id": r["parent_id"],
                    "master_idx": r["master_idx"],
                    "stripped_hashtags": r["stripped_hashtags"],
                    "bare_hash_before_span": r["bare_hash_before_span"],
                    "has_artificial_prefix": r["has_artificial_prefix"],
                }
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    sha_map = {sp: sha256_file(paths[sp]) for sp in ("train", "dev", "test")}
    prov_sha = sha256_file(prov_path)

    # Write split_ids.json
    split_ids = {
        "dataset_label": dataset_label,
        "random_seed": seed,
        "files_sha256": {
            "train_triplets.txt": sha_map["train"],
            "dev_triplets.txt": sha_map["dev"],
            "test_triplets.txt": sha_map["test"],
            "provenance_metadata.jsonl": prov_sha,
        },
        "splits": {
            sp: [r["record_id"] for r in split_map[sp]]
            for sp in ("train", "dev", "test")
        },
    }
    split_ids_path = os.path.join(out_dir, "split_ids.json")
    with open(split_ids_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(split_ids, f, indent=2, ensure_ascii=False)

    train_real = [r for r in train_ordered if r["is_real"]]
    train_syn = [r for r in train_ordered if not r["is_real"]]

    metadata = {
        "dataset_name": f"HCMC Urban Flood ASTE — Frozen Clean Split ({dataset_label})",
        "dataset_label": dataset_label,
        "random_seed": seed,
        "index_convention": INDEX_CONVENTION_SPEC,
        "provenance_cleanup": {
            "hashtags_remaining_in_text": 0,
            "provenance_metadata_file": "provenance_metadata.jsonl",
            "provenance_metadata_sha256": prov_sha,
            "split_ids_file": "split_ids.json",
            "split_ids_sha256": sha256_file(split_ids_path),
        },
        "near_duplicate_audit": near_dup_audit,
        "splits": {
            "train": {
                "file": "train_triplets.txt",
                "sha256": sha_map["train"],
                "real_records": len(train_real),
                "synthetic_records": len(train_syn),
                "real_stats": summarize_records(train_real),
                "synthetic_stats": summarize_records(train_syn) if train_syn else None,
                **summarize_records(train_ordered),
            },
            "dev": {
                "file": "dev_triplets.txt",
                "sha256": sha_map["dev"],
                "real_records": len(dev_records),
                "synthetic_records": 0,
                **summarize_records(dev_records),
            },
            "test": {
                "file": "test_triplets.txt",
                "sha256": sha_map["test"],
                "real_records": len(test_records),
                "synthetic_records": 0,
                **summarize_records(test_records),
            },
        },
    }
    meta_path = os.path.join(out_dir, "split_metadata.json")
    with open(meta_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    return metadata


def main():
    parser = argparse.ArgumentParser(description="Strip provenance hashtags, audit near-duplicates, and freeze 6 ASTE splits.")
    parser.add_argument("--source_dir", default=DEFAULT_SOURCE_DIR)
    parser.add_argument("--master_v2", default=DEFAULT_MASTER_V2)
    parser.add_argument("--v3_meta", default=DEFAULT_V3_META)
    parser.add_argument("--phase4", default=DEFAULT_PHASE4)
    parser.add_argument("--processed_dir", default=DEFAULT_PROCESSED_DIR)
    parser.add_argument("--seed", type=int, default=RANDOM_SEED)
    parser.add_argument("--near_dup_threshold", type=float, default=NEAR_DUP_THRESHOLD)
    args = parser.parse_args()

    with open(args.v3_meta, "r", encoding="utf-8") as f:
        v3_meta = json.load(f)
    with open(args.master_v2, "r", encoding="utf-8") as f:
        master_lines = [l.rstrip("\n") for l in f if l.strip()]
    with open(args.phase4, "r", encoding="utf-8") as f:
        phase4_lines = [l.rstrip("\n") for l in f if l.strip()]

    if len(master_lines) != len(v3_meta):
        raise ValueError(f"Line count mismatch: master={len(master_lines)} vs meta={len(v3_meta)}")

    # 1. Load all 12,749 records with exact source tags and strip provenance hashtags
    real_records: List[Dict[str, Any]] = []
    syn_expert: List[Dict[str, Any]] = []
    syn_cda: List[Dict[str, Any]] = []
    syn_phase4: List[Dict[str, Any]] = []

    for idx, (line, meta) in enumerate(zip(master_lines, v3_meta)):
        plat = str(meta.get("source", {}).get("platform") or "unknown").strip().lower()
        is_expert = (plat == "expert_curation")
        is_cda = (plat == "cda_synthetic_inversion") or (bool(meta.get("is_counterfactual_augmented")) and not is_expert)
        is_syn = is_cda or is_expert

        clean_line, stripped_tags, bare_hash_spans = strip_hashtags_from_line(line)
        clean_sent, clean_tgt = clean_line.split("####", 1)
        trips = parse_semeval_v2_string(clean_tgt)
        pol_list = [p.upper() for _, _, p in trips]
        pols = {p.upper() for _, _, p in trips}

        rec = {
            "record_id": f"master_{idx:05d}",
            "master_idx": idx,
            "parent_id": str(meta.get("parent_id") or f"row_{idx}"),
            "platform": "cda_synthetic_inversion" if is_cda else plat,
            "source_group": (
                "synthetic_cda" if is_cda else
                "synthetic_expert" if is_expert else
                ("news" if plat == "news" else "social")
            ),
            "is_real": not is_syn,
            "orig_line": line,
            "clean_line": clean_line,
            "clean_sent": clean_sent,
            "norm": normalize_for_dedup(clean_sent),
            "pols": pols,
            "pol_list": pol_list,
            "is_empty": len(trips) == 0,
            "stripped_hashtags": stripped_tags,
            "bare_hash_before_span": bare_hash_spans,
            "has_artificial_prefix": bool(ARTIFICIAL_PREFIX_RE.match(clean_sent)),
        }
        if is_cda:
            syn_cda.append(rec)
        elif is_expert:
            syn_expert.append(rec)
        else:
            real_records.append(rec)

    for p_idx, line in enumerate(phase4_lines):
        clean_line, stripped_tags, bare_hash_spans = strip_hashtags_from_line(line)
        clean_sent, clean_tgt = clean_line.split("####", 1)
        trips = parse_semeval_v2_string(clean_tgt)
        pols = {p.upper() for _, _, p in trips}
        syn_phase4.append({
            "record_id": f"phase4_{p_idx:05d}",
            "master_idx": None,
            "parent_id": f"phase4_{p_idx:05d}",
            "platform": "phase4_thuan",
            "source_group": "synthetic_phase4",
            "is_real": False,
            "orig_line": line,
            "clean_line": clean_line,
            "clean_sent": clean_sent,
            "norm": normalize_for_dedup(clean_sent),
            "pols": pols,
            "is_empty": len(trips) == 0,
            "stripped_hashtags": stripped_tags,
            "bare_hash_before_span": bare_hash_spans,
            "has_artificial_prefix": bool(ARTIFICIAL_PREFIX_RE.match(clean_sent)),
        })

    assert len(real_records) == 6880, len(real_records)
    assert len(syn_expert) == 2483, len(syn_expert)
    assert len(syn_cda) == 886, len(syn_cda)
    assert len(syn_phase4) == 2500, len(syn_phase4)
    syn_all = syn_expert + syn_cda + syn_phase4

    # 2. Compute TF-IDF + Shingles over ALL 12,749 hashtag-stripped sentences
    all_recs = real_records + syn_all
    n_real = len(real_records)
    n_total = len(all_recs)
    vecs, shingles_list = build_tfidf_and_shingles([r["clean_sent"] for r in all_recs])

    # Audit BEFORE near-dup grouping on source aste_real_eval_syn_train splits
    before_audit: Dict[str, Any] = {}
    old_dev_set: Set[int] = set()
    old_test_set: Set[int] = set()
    if os.path.isdir(args.source_dir):
        src_dev = [l.rstrip("\n") for l in open(os.path.join(args.source_dir, "dev_triplets.txt"), encoding="utf-8") if l.strip()]
        src_test = [l.rstrip("\n") for l in open(os.path.join(args.source_dir, "test_triplets.txt"), encoding="utf-8") if l.strip()]
        q_by_orig: Dict[str, List[int]] = defaultdict(list)
        for ri, r in enumerate(real_records):
            q_by_orig[r["orig_line"]].append(ri)
        old_dev_idx = [q_by_orig[l].pop(0) for l in src_dev]
        old_test_idx = [q_by_orig[l].pop(0) for l in src_test]
        old_dev_set = set(old_dev_idx)
        old_test_set = set(old_test_idx)
        used_eval = set(old_dev_idx) | set(old_test_idx)
        old_train_idx = [ri for ri in range(n_real) if ri not in used_eval]

        tf_td, jc_td = find_near_dup_pairs(vecs, shingles_list, old_train_idx, old_dev_idx, args.near_dup_threshold)
        tf_tt, jc_tt = find_near_dup_pairs(vecs, shingles_list, old_train_idx, old_test_idx, args.near_dup_threshold)
        tf_dt, jc_dt = find_near_dup_pairs(vecs, shingles_list, old_dev_idx, old_test_idx, args.near_dup_threshold)
        before_audit = {
            "source_dir": os.path.relpath(args.source_dir, ROOT_DIR).replace("\\", "/"),
            "tfidf_ge_090_pairs": {"train_dev": len(tf_td), "train_test": len(tf_tt), "dev_test": len(tf_dt)},
            "jaccard_ge_090_pairs": {"train_dev": len(jc_td), "train_test": len(jc_tt), "dev_test": len(jc_dt)},
        }

    # 3. Build unified connected components over real records:
    #    parent_id + exact normalized text + TF-IDF>=0.90 + Jaccard>=0.90
    dsu = DisjointSet(n_real)
    by_parent: Dict[str, int] = {}
    by_norm: Dict[str, int] = {}
    for ri, rec in enumerate(real_records):
        pid = rec["parent_id"]
        if pid in by_parent:
            dsu.union(ri, by_parent[pid])
        else:
            by_parent[pid] = ri

        nk = rec["norm"]
        if nk:
            if nk in by_norm:
                dsu.union(ri, by_norm[nk])
            else:
                by_norm[nk] = ri

    real_indices = list(range(n_real))
    syn_indices = list(range(n_real, n_total))

    real_tf_pairs, real_jc_pairs = find_near_dup_pairs(
        vecs, shingles_list, real_indices, real_indices, args.near_dup_threshold, same_set=True
    )
    for _, i, j in real_tf_pairs:
        dsu.union(i, j)
    for _, i, j in real_jc_pairs:
        dsu.union(i, j)

    # Check syn vs real collisions (exact norm OR TF-IDF>=0.90 OR Jaccard>=0.90) -> lock colliding real components to train
    syn_norms = {r["norm"] for r in syn_all if r["norm"]}
    syn_tf_pairs, syn_jc_pairs = find_near_dup_pairs(
        vecs, shingles_list, syn_indices, real_indices, args.near_dup_threshold, same_set=False
    )
    syn_colliding_real = {j for _, _, j in syn_tf_pairs} | {j for _, _, j in syn_jc_pairs}
    for ri, rec in enumerate(real_records):
        if rec["norm"] in syn_norms:
            syn_colliding_real.add(ri)

    groups_map: Dict[int, List[int]] = defaultdict(list)
    for ri in range(n_real):
        groups_map[dsu.find(ri)].append(ri)

    groups_list = [groups_map[k] for k in sorted(groups_map.keys())]
    locked_group_indices = {
        gi for gi, members in enumerate(groups_list)
        if any(m in syn_colliding_real for m in members)
    }

    # 4. Allocate EXACTLY 5,504 real train / 688 real dev / 688 real test
    split_real_idx = allocate_exact_split(
        real_records=real_records,
        groups=groups_list,
        locked_group_indices=locked_group_indices,
        target_dev=688,
        target_test=688,
        seed=args.seed,
        old_dev_set=old_dev_set,
        old_test_set=old_test_set,
    )

    tr_idx = split_real_idx["train"]
    dv_idx = split_real_idx["dev"]
    ts_idx = split_real_idx["test"]
    kept_dev = len(set(dv_idx) & old_dev_set)
    kept_test = len(set(ts_idx) & old_test_set)

    # 5. Strict AFTER leakage verification (exact norm, parent_id, TF-IDF>=0.90, Jaccard>=0.90)
    tr_norms = {real_records[i]["norm"] for i in tr_idx} | syn_norms
    dv_norms = {real_records[i]["norm"] for i in dv_idx}
    ts_norms = {real_records[i]["norm"] for i in ts_idx}
    tr_pids = {real_records[i]["parent_id"] for i in tr_idx}
    dv_pids = {real_records[i]["parent_id"] for i in dv_idx}
    ts_pids = {real_records[i]["parent_id"] for i in ts_idx}

    assert len(tr_norms & dv_norms) == 0 and len(tr_norms & ts_norms) == 0 and len(dv_norms & ts_norms) == 0
    assert len(tr_pids & dv_pids) == 0 and len(tr_pids & ts_pids) == 0 and len(dv_pids & ts_pids) == 0

    aft_tf_td, aft_jc_td = find_near_dup_pairs(vecs, shingles_list, tr_idx, dv_idx, args.near_dup_threshold)
    aft_tf_tt, aft_jc_tt = find_near_dup_pairs(vecs, shingles_list, tr_idx, ts_idx, args.near_dup_threshold)
    aft_tf_dt, aft_jc_dt = find_near_dup_pairs(vecs, shingles_list, dv_idx, ts_idx, args.near_dup_threshold)
    aft_tf_sd, aft_jc_sd = find_near_dup_pairs(vecs, shingles_list, syn_indices, dv_idx, args.near_dup_threshold)
    aft_tf_st, aft_jc_st = find_near_dup_pairs(vecs, shingles_list, syn_indices, ts_idx, args.near_dup_threshold)

    assert len(aft_tf_td) == 0 and len(aft_tf_tt) == 0 and len(aft_tf_dt) == 0, (len(aft_tf_td), len(aft_tf_tt), len(aft_tf_dt))
    assert len(aft_jc_td) == 0 and len(aft_jc_tt) == 0 and len(aft_jc_dt) == 0, (len(aft_jc_td), len(aft_jc_tt), len(aft_jc_dt))
    assert len(aft_tf_sd) == 0 and len(aft_tf_st) == 0 and len(aft_jc_sd) == 0 and len(aft_jc_st) == 0

    near_dup_audit = {
        "method": "TF-IDF (1-2 gram) cosine + word-bigram Jaccard",
        "threshold": args.near_dup_threshold,
        "within_real_near_dup_edges_merged": {
            "tfidf_pairs": len(real_tf_pairs),
            "jaccard_pairs": len(real_jc_pairs),
            "unique_connected_components": len(groups_list),
            "locked_train_components_matching_syn": len(locked_group_indices),
        },
        "before_near_dup_grouping": before_audit,
        "after_frozen_split": {
            "preserved_from_source_eval": {
                "dev_kept_records": kept_dev,
                "dev_kept_pct": round(kept_dev * 100.0 / 688, 2),
                "test_kept_records": kept_test,
                "test_kept_pct": round(kept_test * 100.0 / 688, 2),
            },
            "cross_split_exact_norm_overlap": {"train_dev": 0, "train_test": 0, "dev_test": 0},
            "cross_split_parent_id_overlap": {"train_dev": 0, "train_test": 0, "dev_test": 0},
            "cross_split_tfidf_ge_090_pairs": {"train_dev": 0, "train_test": 0, "dev_test": 0, "syn_dev": 0, "syn_test": 0},
            "cross_split_jaccard_ge_090_pairs": {"train_dev": 0, "train_test": 0, "dev_test": 0, "syn_dev": 0, "syn_test": 0},
        },
    }

    real_train_recs = [real_records[i] for i in tr_idx]
    dev_recs = [real_records[i] for i in dv_idx]
    test_recs = [real_records[i] for i in ts_idx]

    # 6. Write all 6 frozen experiment directories with identical dev/test SHA-256
    configs = [
        ("aste_frozen_real_only", real_train_recs),
        ("aste_frozen_real_plus_v3syn", real_train_recs + syn_expert + syn_cda),
        ("aste_frozen_real_plus_allsyn", real_train_recs + syn_all),
        ("aste_frozen_ablation_expert", real_train_recs + syn_expert),
        ("aste_frozen_ablation_cda", real_train_recs + syn_cda),
        ("aste_frozen_ablation_phase4", real_train_recs + syn_phase4),
    ]

    summary_table = {}
    dev_shas = set()
    test_shas = set()
    for folder_name, tr_recs in configs:
        out_dir = os.path.join(args.processed_dir, folder_name)
        meta = write_frozen_dataset(
            out_dir=out_dir,
            dataset_label=folder_name,
            train_records=tr_recs,
            dev_records=dev_recs,
            test_records=test_recs,
            near_dup_audit=near_dup_audit,
            seed=args.seed,
        )
        dev_shas.add(meta["splits"]["dev"]["sha256"])
        test_shas.add(meta["splits"]["test"]["sha256"])
        summary_table[folder_name] = {
            "train": meta["splits"]["train"]["total_records"],
            "dev": meta["splits"]["dev"]["total_records"],
            "test": meta["splits"]["test"]["total_records"],
            "train_sha256": meta["splits"]["train"]["sha256"],
            "dev_sha256": meta["splits"]["dev"]["sha256"],
            "test_sha256": meta["splits"]["test"]["sha256"],
        }

    assert len(dev_shas) == 1, f"dev SHA-256 mismatch across frozen folders: {dev_shas}"
    assert len(test_shas) == 1, f"test SHA-256 mismatch across frozen folders: {test_shas}"

    print(json.dumps({
        "status": "OK",
        "canonical_dev_sha256": next(iter(dev_shas)),
        "canonical_test_sha256": next(iter(test_shas)),
        "near_duplicate_audit": near_dup_audit,
        "frozen_directories": summary_table,
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
