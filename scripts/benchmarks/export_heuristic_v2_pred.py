#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/benchmarks/export_heuristic_v2_pred.py
--------------------------------------------------------------------------------
Lexicon + Nearest-Distance Heuristic Baseline on RadiNet v2.0 Clean
(data/processed/aste_frozen_v2_real_only/), exporting a SemEval-V2 test_pred.txt
(688 lines) directly consumable by scripts/eval/error_analysis_aste.py.

Train lexicon is built strictly from train_triplets.txt (zero dev/test leakage).
"""

import argparse
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.eval.error_analysis_aste import load_semeval_file


def norm_tok(t: str) -> str:
    return unicodedata.normalize("NFC", t).strip().lower()


def build_lexicon(train_path: Path, min_freq: int = 2):
    texts, trips_list = load_semeval_file(train_path)
    asp_freq: Counter = Counter()
    opi_freq: Counter = Counter()
    opi_pol: Dict[Tuple[str, ...], Counter] = {}

    for toks, trips in zip(texts, trips_list):
        ntoks = [norm_tok(t) for t in toks]
        for a_idx, o_idx, pol in trips:
            a_seq = tuple(ntoks[i] for i in a_idx if 0 <= i < len(ntoks))
            o_seq = tuple(ntoks[i] for i in o_idx if 0 <= i < len(ntoks))
            if a_seq:
                asp_freq[a_seq] += 1
            if o_seq:
                opi_freq[o_seq] += 1
                opi_pol.setdefault(o_seq, Counter())[pol] += 1

    aspects = sorted([s for s, c in asp_freq.items() if c >= min_freq], key=lambda s: (-len(s), -asp_freq[s]))
    opinions = sorted([s for s, c in opi_freq.items() if c >= min_freq], key=lambda s: (-len(s), -opi_freq[s]))
    default_pol = {s: cnt.most_common(1)[0][0] for s, cnt in opi_pol.items()}
    return aspects, opinions, default_pol


def find_non_overlapping(ntoks: List[str], patterns: List[Tuple[str, ...]]) -> List[Tuple[Tuple[str, ...], Tuple[int, ...]]]:
    n = len(ntoks)
    # Index patterns by first token for O(n) fast lookup
    by_first: Dict[str, List[Tuple[str, ...]]] = {}
    for p in patterns:
        by_first.setdefault(p[0], []).append(p)

    matches = []
    i = 0
    while i < n:
        cands = by_first.get(ntoks[i])
        matched = None
        if cands:
            for p in cands:
                L = len(p)
                if i + L <= n and tuple(ntoks[i : i + L]) == p:
                    matched = (p, tuple(range(i, i + L)))
                    break
        if matched:
            matches.append(matched)
            i += len(matched[0])
        else:
            i += 1
    return matches


def predict_dataset(train_path: Path, test_path: Path, out_path: Path, min_freq: int = 2):
    aspects, opinions, default_pol = build_lexicon(train_path, min_freq=min_freq)
    test_texts, _ = load_semeval_file(test_path)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="\n") as f:
        for toks in test_texts:
            ntoks = [norm_tok(t) for t in toks]
            a_hits = find_non_overlapping(ntoks, aspects)
            o_hits = find_non_overlapping(ntoks, opinions)

            preds = []
            seen = set()
            for _a_seq, a_idx in a_hits:
                a_set = set(a_idx)
                valid_o = [(o_seq, o_idx) for o_seq, o_idx in o_hits if not (a_set & set(o_idx))]
                if not valid_o:
                    continue
                best_o_seq, best_o_idx = min(
                    valid_o,
                    key=lambda item: (min(abs(item[1][0] - a_idx[-1]), abs(a_idx[0] - item[1][-1])), item[1][0]),
                )
                pol = default_pol.get(best_o_seq, "NEG")
                trip = (list(a_idx), list(best_o_idx), pol)
                key = (a_idx, best_o_idx, pol)
                if key not in seen:
                    seen.add(key)
                    preds.append(trip)

            f.write(f"{' '.join(toks)}####{preds!r}\n")

    print(f"Exported {len(test_texts)} heuristic v2 predictions (min_freq={min_freq}, aspects={len(aspects)}, opinions={len(opinions)}) -> {out_path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train", type=Path, default=PROJECT_ROOT / "data" / "processed" / "aste_frozen_v2_real_only" / "train_triplets.txt")
    parser.add_argument("--test", type=Path, default=PROJECT_ROOT / "data" / "processed" / "aste_frozen_v2_real_only" / "test_triplets.txt")
    parser.add_argument("--out", type=Path, default=PROJECT_ROOT / "results" / "v2_experiments" / "heuristic_v2_real_only_test_pred.txt")
    parser.add_argument("--min-freq", type=int, default=2)
    args = parser.parse_args()
    predict_dataset(args.train, args.test, args.out, min_freq=args.min_freq)


if __name__ == "__main__":
    main()
