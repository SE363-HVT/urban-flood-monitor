#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/dataset/compute_iaa_200.py
--------------------------------------------------------------------------------
Computes Inter-Annotator Agreement (IAA) between any two SemEval-V2 formatted
annotation files over the same sentence set (e.g., 200 blind sentences):
  - Strict Triplet F1 (exact Aspect + exact Opinion + Polarity)
  - Boundary-Relaxed Overlap Triplet F1 (|A1∩A2|>0, |O1∩O2|>0, same Polarity; 1-to-1)
  - IoU >= 0.50 Triplet F1 (IoU(A)>=0.5, IoU(O)>=0.5, same Polarity; 1-to-1)
  - Pairwise Aspect Span F1 (Strict & Relaxed)
  - Pairwise Opinion Span F1 (Strict & Relaxed)
  - Token-level Cohen's Kappa for Aspect (BIO / binary in-span) and Opinion
  - Polarity Cohen's Kappa (over matched Aspect+Opinion pairs: both strict and relaxed)
  - Empty-sentence (`[]`) Rejection F1 and Cohen's Kappa
"""

import argparse
import json
import os
import sys
from collections import Counter
from typing import Any, Dict, List, Set, Tuple

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from AI.adapters.semeval_v2_loader import parse_semeval_v2_string

Triplet = Tuple[Tuple[int, ...], Tuple[int, ...], str]


def load_annotations(path: str) -> List[Tuple[str, List[str], List[Triplet]]]:
    rows: List[Tuple[str, List[str], List[Triplet]]] = []
    with open(path, "r", encoding="utf-8") as f:
        for line_no, raw in enumerate(f, start=1):
            line = raw.rstrip("\n")
            if not line.strip():
                continue
            if "####" not in line:
                raise ValueError(f"{path}:{line_no} missing '####' separator")
            sent, tgt = line.split("####", 1)
            tokens = sent.split()
            triplets = parse_semeval_v2_string(tgt)
            rows.append((sent, tokens, triplets))
    return rows


def span_iou(s1: Tuple[int, ...], s2: Tuple[int, ...]) -> float:
    a, b = set(s1), set(s2)
    if not a or not b:
        return 0.0
    inter = len(a & b)
    if inter == 0:
        return 0.0
    return inter / len(a | b)


def greedy_max_bipartite_matches(
    left: List[Any],
    right: List[Any],
    score_fn,
    min_score: float = 1e-9,
) -> List[Tuple[int, int, float]]:
    """Deterministic greedy maximum-weight 1-to-1 matching between two span/triplet lists."""
    candidates: List[Tuple[float, int, int]] = []
    for i, x in enumerate(left):
        for j, y in enumerate(right):
            sc = score_fn(x, y)
            if sc >= min_score:
                candidates.append((sc, i, j))
    candidates.sort(key=lambda t: (-t[0], t[1], t[2]))
    used_l: Set[int] = set()
    used_r: Set[int] = set()
    matched: List[Tuple[int, int, float]] = []
    for sc, i, j in candidates:
        if i not in used_l and j not in used_r:
            used_l.add(i)
            used_r.add(j)
            matched.append((i, j, sc))
    return matched


def prf1(tp: int, pred_total: int, gold_total: int) -> Dict[str, float]:
    p = tp / pred_total if pred_total else 0.0
    r = tp / gold_total if gold_total else 0.0
    f1 = (2 * p * r / (p + r)) if (p + r) else 0.0
    return {
        "tp": tp,
        "count_a": gold_total,
        "count_b": pred_total,
        "precision": round(p * 100.0, 2),
        "recall": round(r * 100.0, 2),
        "f1": round(f1 * 100.0, 2),
    }


def cohens_kappa(y1: List[str], y2: List[str]) -> Dict[str, Any]:
    assert len(y1) == len(y2)
    n = len(y1)
    if n == 0:
        return {"n": 0, "observed_agreement": None, "expected_agreement": None, "kappa": None}
    labels = sorted(set(y1) | set(y2))
    agree = sum(1 for a, b in zip(y1, y2) if a == b)
    po = agree / n
    c1 = Counter(y1)
    c2 = Counter(y2)
    pe = sum((c1[lb] / n) * (c2[lb] / n) for lb in labels)
    kappa = 1.0 if abs(1.0 - pe) < 1e-12 else (po - pe) / (1.0 - pe)
    return {
        "n": n,
        "observed_agreement": round(po * 100.0, 2),
        "expected_agreement": round(pe * 100.0, 2),
        "kappa": round(kappa, 4),
    }


def compute_iaa(
    ann_a: List[Tuple[str, List[str], List[Triplet]]],
    ann_b: List[Tuple[str, List[str], List[Triplet]]],
) -> Dict[str, Any]:
    if len(ann_a) != len(ann_b):
        raise ValueError(f"Line count mismatch: {len(ann_a)} vs {len(ann_b)}")

    strict_tp = relaxed_tp = iou50_tp = 0
    total_a = total_b = 0

    asp_strict_tp = asp_relaxed_tp = asp_total_a = asp_total_b = 0
    op_strict_tp = op_relaxed_tp = op_total_a = op_total_b = 0

    asp_tok_a: List[str] = []
    asp_tok_b: List[str] = []
    op_tok_a: List[str] = []
    op_tok_b: List[str] = []

    pol_strict_a: List[str] = []
    pol_strict_b: List[str] = []
    pol_relaxed_a: List[str] = []
    pol_relaxed_b: List[str] = []

    empty_a_labels: List[str] = []
    empty_b_labels: List[str] = []
    empty_tp = empty_cnt_a = empty_cnt_b = 0

    for idx, ((sa, toks_a, tr_a), (sb, toks_b, tr_b)) in enumerate(zip(ann_a, ann_b)):
        if toks_a != toks_b:
            raise ValueError(f"Token mismatch at line {idx + 1}: {sa[:60]!r} vs {sb[:60]!r}")

        total_a += len(tr_a)
        total_b += len(tr_b)

        # Empty rejection agreement
        is_emp_a = len(tr_a) == 0
        is_emp_b = len(tr_b) == 0
        empty_a_labels.append("EMPTY" if is_emp_a else "NON_EMPTY")
        empty_b_labels.append("EMPTY" if is_emp_b else "NON_EMPTY")
        if is_emp_a:
            empty_cnt_a += 1
        if is_emp_b:
            empty_cnt_b += 1
        if is_emp_a and is_emp_b:
            empty_tp += 1

        # Strict Triplet Match
        set_a = set(tr_a)
        set_b = set(tr_b)
        strict_tp += len(set_a & set_b)

        # Relaxed Overlap Triplet Match (same polarity)
        def _rel_trip_score(t1: Triplet, t2: Triplet) -> float:
            if t1[2] != t2[2]:
                return 0.0
            ia = span_iou(t1[0], t2[0])
            io = span_iou(t1[1], t2[1])
            return (ia + io) / 2.0 if (ia > 0.0 and io > 0.0) else 0.0

        relaxed_tp += len(greedy_max_bipartite_matches(tr_a, tr_b, _rel_trip_score))

        # IoU >= 0.50 Triplet Match (same polarity)
        def _iou50_trip_score(t1: Triplet, t2: Triplet) -> float:
            if t1[2] != t2[2]:
                return 0.0
            ia = span_iou(t1[0], t2[0])
            io = span_iou(t1[1], t2[1])
            return (ia + io) / 2.0 if (ia >= 0.50 and io >= 0.50) else 0.0

        iou50_tp += len(greedy_max_bipartite_matches(tr_a, tr_b, _iou50_trip_score))

        # Polarity agreement on span-matched triplets (ignoring polarity for matching)
        def _strict_span_score(t1: Triplet, t2: Triplet) -> float:
            return 1.0 if (t1[0] == t2[0] and t1[1] == t2[1]) else 0.0

        for i, j, _ in greedy_max_bipartite_matches(tr_a, tr_b, _strict_span_score):
            pol_strict_a.append(tr_a[i][2])
            pol_strict_b.append(tr_b[j][2])

        def _rel_span_score(t1: Triplet, t2: Triplet) -> float:
            ia = span_iou(t1[0], t2[0])
            io = span_iou(t1[1], t2[1])
            return (ia + io) / 2.0 if (ia > 0.0 and io > 0.0) else 0.0

        for i, j, _ in greedy_max_bipartite_matches(tr_a, tr_b, _rel_span_score):
            pol_relaxed_a.append(tr_a[i][2])
            pol_relaxed_b.append(tr_b[j][2])

        # Unique Aspect & Opinion span sets per sentence
        asps_a = sorted({t[0] for t in tr_a})
        asps_b = sorted({t[0] for t in tr_b})
        ops_a = sorted({t[1] for t in tr_a})
        ops_b = sorted({t[1] for t in tr_b})

        asp_total_a += len(asps_a)
        asp_total_b += len(asps_b)
        asp_strict_tp += len(set(asps_a) & set(asps_b))
        asp_relaxed_tp += len(greedy_max_bipartite_matches(asps_a, asps_b, span_iou))

        op_total_a += len(ops_a)
        op_total_b += len(ops_b)
        op_strict_tp += len(set(ops_a) & set(ops_b))
        op_relaxed_tp += len(greedy_max_bipartite_matches(ops_a, ops_b, span_iou))

        # Token-level BIO/in-span labels for Cohen's Kappa
        a_set_a = {i for sp in asps_a for i in sp}
        a_set_b = {i for sp in asps_b for i in sp}
        o_set_a = {i for sp in ops_a for i in sp}
        o_set_b = {i for sp in ops_b for i in sp}
        for tok_i in range(len(toks_a)):
            asp_tok_a.append("ASP" if tok_i in a_set_a else "O")
            asp_tok_b.append("ASP" if tok_i in a_set_b else "O")
            op_tok_a.append("OPN" if tok_i in o_set_a else "O")
            op_tok_b.append("OPN" if tok_i in o_set_b else "O")

    return {
        "n_sentences": len(ann_a),
        "triplet_strict": prf1(strict_tp, total_b, total_a),
        "triplet_relaxed_overlap": prf1(relaxed_tp, total_b, total_a),
        "triplet_iou_50": prf1(iou50_tp, total_b, total_a),
        "aspect_span_strict": prf1(asp_strict_tp, asp_total_b, asp_total_a),
        "aspect_span_relaxed": prf1(asp_relaxed_tp, asp_total_b, asp_total_a),
        "opinion_span_strict": prf1(op_strict_tp, op_total_b, op_total_a),
        "opinion_span_relaxed": prf1(op_relaxed_tp, op_total_b, op_total_a),
        "token_kappa_aspect": cohens_kappa(asp_tok_a, asp_tok_b),
        "token_kappa_opinion": cohens_kappa(op_tok_a, op_tok_b),
        "polarity_kappa_strict_matched": cohens_kappa(pol_strict_a, pol_strict_b),
        "polarity_kappa_relaxed_matched": cohens_kappa(pol_relaxed_a, pol_relaxed_b),
        "empty_rejection_f1": prf1(empty_tp, empty_cnt_b, empty_cnt_a),
        "empty_rejection_kappa": cohens_kappa(empty_a_labels, empty_b_labels),
    }


def main():
    parser = argparse.ArgumentParser(description="Compute Pairwise Span-F1 and Cohen's Kappa IAA for 200-sample audit.")
    parser.add_argument("file_a", help="First SemEval-V2 annotation file (e.g., gold or annotator A)")
    parser.add_argument("file_b", help="Second SemEval-V2 annotation file (e.g., annotator B)")
    parser.add_argument("--output_json", default=None, help="Optional JSON report path")
    args = parser.parse_args()

    ann_a = load_annotations(args.file_a)
    ann_b = load_annotations(args.file_b)
    report = {
        "file_a": os.path.relpath(args.file_a, ROOT_DIR).replace("\\", "/"),
        "file_b": os.path.relpath(args.file_b, ROOT_DIR).replace("\\", "/"),
        **compute_iaa(ann_a, ann_b),
    }

    if args.output_json:
        os.makedirs(os.path.dirname(os.path.abspath(args.output_json)), exist_ok=True)
        with open(args.output_json, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
