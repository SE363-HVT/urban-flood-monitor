#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/dataset/compute_iaa_round.py
--------------------------------------------------------------------------------
Computes publication-grade Inter-Annotator Agreement (IAA) metrics for any
Pilot Round (R1..R4) between two independent annotators (e.g., Thuan vs. Hung),
validates 100% alignment with the blind input file, evaluates the International
Certification Stopping Gate, and exports a side-by-side disagreement CSV for
structured adjudication.

Metrics computed:
  - Empty-sentence (`[]`) Rejection Cohen's Kappa & Pairwise F1
  - Polarity Cohen's Kappa on Strict-matched, IoU>=0.50-matched, and Relaxed-matched pairs
  - Pairwise Aspect Span F1 (Strict, IoU>=0.50, Relaxed)
  - Pairwise Opinion Span F1 (Strict, IoU>=0.50, Relaxed)
  - Triplet Pairwise F1 (Strict, IoU>=0.50, Relaxed)
  - Sentence-level Exact Agreement (%) (comparable to Polish-ASTE)
  - Token-level Cohen's Kappa (Aspect & Opinion in-span)
  - Opinion length & comma diagnostics for Annotator A vs. Annotator B

Usage:
  # Auto-discovers round_1/thuan/r1_thuan.txt & round_1/hung/r1_hung.txt:
  .\\.venv\\Scripts\\python.exe scripts/dataset/compute_iaa_round.py --round 1
  # Or pass explicit paths:
  .\\.venv\\Scripts\\python.exe scripts/dataset/compute_iaa_round.py --round 1 --file-a ... --file-b ...
"""

import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import statistics
import sys
from collections import Counter
from typing import Any, Dict, List, Optional, Set, Tuple

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from AI.adapters.semeval_v2_loader import parse_semeval_v2_string

Triplet = Tuple[Tuple[int, ...], Tuple[int, ...], str]
VALID_POLARITIES = {"NEG", "NEU", "POS"}

# International Certification Stopping Gate (Round 4 Final Lock)
CERTIFICATION_GATES = {
    "empty_kappa": 0.80,
    "polarity_kappa": 0.85,
    "aspect_strict_f1": 85.0,
    "opinion_strict_f1": 70.0,
    "opinion_iou50_f1": 80.0,
    "triplet_strict_f1": 65.0,
    "triplet_iou50_f1": 75.0,
}


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_blind_input(path: str) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    with open(path, "r", encoding="utf-8") as f:
        for line_no, raw in enumerate(f, start=1):
            line = raw.strip()
            if not line:
                continue
            obj = json.loads(line)
            if "text" not in obj:
                raise ValueError(f"{path}:{line_no} missing 'text' field")
            rows.append(
                {
                    "pilot_id": str(obj.get("pilot_id", f"L{line_no:03d}")),
                    "record_id": str(obj.get("record_id", "")),
                    "text": obj["text"],
                }
            )
    return rows


def load_and_validate_annotations(
    path: str, label_name: str
) -> List[Tuple[str, List[str], List[Triplet]]]:
    rows: List[Tuple[str, List[str], List[Triplet]]] = []
    errors: List[str] = []

    with open(path, "r", encoding="utf-8") as f:
        for line_no, raw in enumerate(f, start=1):
            line = raw.rstrip("\r\n")
            if not line.strip():
                errors.append(f"[{label_name}] Line {line_no}: blank line not allowed")
                continue
            if "####" not in line:
                errors.append(f"[{label_name}] Line {line_no}: missing '####' separator")
                continue
            sent, tgt = line.split("####", 1)
            tokens = sent.split()
            n_toks = len(tokens)
            try:
                triplets = parse_semeval_v2_string(tgt)
            except Exception as exc:
                errors.append(f"[{label_name}] Line {line_no}: parse error ({exc})")
                continue

            seen_triplets: Set[Triplet] = set()
            for t_idx, (a_span, o_span, pol) in enumerate(triplets):
                if not a_span or not o_span:
                    errors.append(f"[{label_name}] Line {line_no} triplet #{t_idx}: empty span")
                    continue
                if any(i < 0 or i >= n_toks for i in a_span):
                    errors.append(
                        f"[{label_name}] Line {line_no} triplet #{t_idx}: aspect index out of bounds {a_span} (n={n_toks})"
                    )
                if any(i < 0 or i >= n_toks for i in o_span):
                    errors.append(
                        f"[{label_name}] Line {line_no} triplet #{t_idx}: opinion index out of bounds {o_span} (n={n_toks})"
                    )
                if list(a_span) != list(range(a_span[0], a_span[-1] + 1)):
                    errors.append(
                        f"[{label_name}] Line {line_no} triplet #{t_idx}: non-contiguous aspect span {a_span}"
                    )
                if list(o_span) != list(range(o_span[0], o_span[-1] + 1)):
                    errors.append(
                        f"[{label_name}] Line {line_no} triplet #{t_idx}: non-contiguous opinion span {o_span}"
                    )
                if set(a_span) & set(o_span):
                    errors.append(
                        f"[{label_name}] Line {line_no} triplet #{t_idx}: aspect and opinion overlap ({a_span} vs {o_span})"
                    )
                if pol not in VALID_POLARITIES:
                    errors.append(
                        f"[{label_name}] Line {line_no} triplet #{t_idx}: invalid polarity {pol!r}"
                    )
                trip_key = (tuple(a_span), tuple(o_span), pol)
                if trip_key in seen_triplets:
                    errors.append(
                        f"[{label_name}] Line {line_no} triplet #{t_idx}: duplicate exact triplet {trip_key}"
                    )
                seen_triplets.add(trip_key)

            rows.append((sent, tokens, triplets))

    if errors:
        preview = "\n".join(errors[:25])
        more = f"\n... and {len(errors) - 25} more errors." if len(errors) > 25 else ""
        raise ValueError(
            f"Integrity validation failed for {path} ({len(errors)} errors):\n{preview}{more}"
        )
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


def prf1(tp: int, count_b: int, count_a: int) -> Dict[str, Any]:
    p = tp / count_b if count_b else 0.0
    r = tp / count_a if count_a else 0.0
    f1 = (2 * p * r / (p + r)) if (p + r) else 0.0
    return {
        "tp": tp,
        "count_a": count_a,
        "count_b": count_b,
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


def format_readable_triplets(tokens: List[str], triplets: List[Triplet]) -> str:
    if not triplets:
        return "[]"
    parts = []
    for a_idx, o_idx, pol in triplets:
        a_str = " ".join(tokens[i] for i in a_idx)
        o_str = " ".join(tokens[i] for i in o_idx)
        parts.append(f"({a_str} | {o_str} | {pol})")
    return " ; ".join(parts)


def format_semeval_triplets(triplets: List[Triplet]) -> str:
    formatted = [(list(a), list(o), p) for a, o, p in triplets]
    return repr(formatted)


def classify_disagreement(tr_a: List[Triplet], tr_b: List[Triplet]) -> str:
    if (len(tr_a) == 0) != (len(tr_b) == 0):
        return "EMPTY_VS_NONEMPTY"
    if len(tr_a) != len(tr_b):
        return "TRIPLET_COUNT_DIFF"

    # Same number of triplets; check if exact spans match but polarity differs
    spans_a = {(t[0], t[1]) for t in tr_a}
    spans_b = {(t[0], t[1]) for t in tr_b}
    if spans_a == spans_b:
        return "POLARITY_DIFF"

    asps_a = {t[0] for t in tr_a}
    asps_b = {t[0] for t in tr_b}
    if asps_a == asps_b:
        # Aspects identical, check if opinions are near-miss (IoU >= 0.50)
        ops_a = [t[1] for t in tr_a]
        ops_b = [t[1] for t in tr_b]
        matches = greedy_max_bipartite_matches(
            ops_a, ops_b, lambda x, y: span_iou(x, y) if span_iou(x, y) >= 0.50 else 0.0
        )
        if len(matches) == len(ops_a):
            return "OPINION_BOUNDARY_NEAR_MISS"
        return "OPINION_DIFF"

    ops_a_set = {t[1] for t in tr_a}
    ops_b_set = {t[1] for t in tr_b}
    if ops_a_set == ops_b_set:
        return "ASPECT_DIFF"

    return "MIXED_DIFF"


def compute_annotator_diagnostics(
    ann: List[Tuple[str, List[str], List[Triplet]]]
) -> Dict[str, Any]:
    op_lens: List[int] = []
    comma_ops = 0
    ge10_ops = 0
    pol_counts = Counter()
    empty_sents = 0
    total_triplets = 0

    for _, toks, triplets in ann:
        if not triplets:
            empty_sents += 1
        for _, o_idx, pol in triplets:
            total_triplets += 1
            pol_counts[pol] += 1
            op_lens.append(len(o_idx))
            o_str = " ".join(toks[i] for i in o_idx)
            if "," in o_str or ";" in o_str:
                comma_ops += 1
            if len(o_idx) >= 10:
                ge10_ops += 1

    return {
        "total_triplets": total_triplets,
        "empty_sentences": empty_sents,
        "polarity_counts": dict(pol_counts),
        "mean_opinion_len": round(statistics.mean(op_lens), 2) if op_lens else 0.0,
        "median_opinion_len": round(statistics.median(op_lens), 2) if op_lens else 0.0,
        "opinion_with_comma_count": comma_ops,
        "opinion_with_comma_pct": round(comma_ops / total_triplets * 100.0, 2) if total_triplets else 0.0,
        "opinion_ge_10_count": ge10_ops,
        "opinion_ge_10_pct": round(ge10_ops / total_triplets * 100.0, 2) if total_triplets else 0.0,
    }


def compute_round_iaa(
    ann_a: List[Tuple[str, List[str], List[Triplet]]],
    ann_b: List[Tuple[str, List[str], List[Triplet]]],
    blind_rows: Optional[List[Dict[str, str]]] = None,
) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    if len(ann_a) != len(ann_b):
        raise ValueError(f"Line count mismatch between annotators: {len(ann_a)} vs {len(ann_b)}")
    if blind_rows is not None and len(blind_rows) != len(ann_a):
        raise ValueError(
            f"Line count mismatch with blind input: blind={len(blind_rows)} vs annotators={len(ann_a)}"
        )

    strict_tp = relaxed_tp = iou50_tp = 0
    total_a = total_b = 0

    asp_strict_tp = asp_iou50_tp = asp_relaxed_tp = asp_total_a = asp_total_b = 0
    op_strict_tp = op_iou50_tp = op_relaxed_tp = op_total_a = op_total_b = 0

    asp_tok_a: List[str] = []
    asp_tok_b: List[str] = []
    op_tok_a: List[str] = []
    op_tok_b: List[str] = []

    pol_strict_a: List[str] = []
    pol_strict_b: List[str] = []
    pol_iou50_a: List[str] = []
    pol_iou50_b: List[str] = []
    pol_relaxed_a: List[str] = []
    pol_relaxed_b: List[str] = []

    empty_a_labels: List[str] = []
    empty_b_labels: List[str] = []
    empty_tp = empty_cnt_a = empty_cnt_b = 0
    sentence_exact_matches = 0

    disagreements: List[Dict[str, Any]] = []
    diff_counter = Counter()

    for idx, ((sa, toks_a, tr_a), (sb, toks_b, tr_b)) in enumerate(zip(ann_a, ann_b)):
        if toks_a != toks_b:
            raise ValueError(
                f"Text/token mismatch at line {idx + 1} between A and B:\n  A: {sa[:80]!r}\n  B: {sb[:80]!r}"
            )
        if blind_rows is not None:
            b_toks = blind_rows[idx]["text"].split()
            if toks_a != b_toks:
                raise ValueError(
                    f"Text modified vs blind input at line {idx + 1} ({blind_rows[idx]['pilot_id']}):\n"
                    f"  Blind: {blind_rows[idx]['text'][:80]!r}\n  Annot: {sa[:80]!r}"
                )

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

        # Exact sentence agreement
        set_a = set(tr_a)
        set_b = set(tr_b)
        if set_a == set_b:
            sentence_exact_matches += 1
        else:
            diff_cat = classify_disagreement(tr_a, tr_b)
            diff_counter[diff_cat] += 1
            pilot_id = blind_rows[idx]["pilot_id"] if blind_rows else f"L{idx + 1:03d}"
            record_id = blind_rows[idx]["record_id"] if blind_rows else ""
            disagreements.append(
                {
                    "pilot_id": pilot_id,
                    "record_id": record_id,
                    "line_no": idx + 1,
                    "diff_category": diff_cat,
                    "text": sa,
                    "annotator_a_readable": format_readable_triplets(toks_a, tr_a),
                    "annotator_b_readable": format_readable_triplets(toks_b, tr_b),
                    "annotator_a_semeval_v2": format_semeval_triplets(tr_a),
                    "annotator_b_semeval_v2": format_semeval_triplets(tr_b),
                    "gold_decision": "",
                    "gold_triplets_semeval_v2": "",
                    "adjudication_note": "",
                }
            )

        # Strict Triplet Match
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

        # Polarity agreement on span-matched pairs (ignoring polarity during matching)
        def _strict_span_score(t1: Triplet, t2: Triplet) -> float:
            return 1.0 if (t1[0] == t2[0] and t1[1] == t2[1]) else 0.0

        for i, j, _ in greedy_max_bipartite_matches(tr_a, tr_b, _strict_span_score):
            pol_strict_a.append(tr_a[i][2])
            pol_strict_b.append(tr_b[j][2])

        def _iou50_span_score(t1: Triplet, t2: Triplet) -> float:
            ia = span_iou(t1[0], t2[0])
            io = span_iou(t1[1], t2[1])
            return (ia + io) / 2.0 if (ia >= 0.50 and io >= 0.50) else 0.0

        for i, j, _ in greedy_max_bipartite_matches(tr_a, tr_b, _iou50_span_score):
            pol_iou50_a.append(tr_a[i][2])
            pol_iou50_b.append(tr_b[j][2])

        def _rel_span_score(t1: Triplet, t2: Triplet) -> float:
            ia = span_iou(t1[0], t2[0])
            io = span_iou(t1[1], t2[1])
            return (ia + io) / 2.0 if (ia > 0.0 and io > 0.0) else 0.0

        for i, j, _ in greedy_max_bipartite_matches(tr_a, tr_b, _rel_span_score):
            pol_relaxed_a.append(tr_a[i][2])
            pol_relaxed_b.append(tr_b[j][2])

        # Unique Aspect & Opinion spans per sentence
        asps_a = sorted({t[0] for t in tr_a})
        asps_b = sorted({t[0] for t in tr_b})
        ops_a = sorted({t[1] for t in tr_a})
        ops_b = sorted({t[1] for t in tr_b})

        asp_total_a += len(asps_a)
        asp_total_b += len(asps_b)
        asp_strict_tp += len(set(asps_a) & set(asps_b))
        asp_iou50_tp += len(
            greedy_max_bipartite_matches(
                asps_a, asps_b, lambda x, y: span_iou(x, y) if span_iou(x, y) >= 0.50 else 0.0
            )
        )
        asp_relaxed_tp += len(greedy_max_bipartite_matches(asps_a, asps_b, span_iou))

        op_total_a += len(ops_a)
        op_total_b += len(ops_b)
        op_strict_tp += len(set(ops_a) & set(ops_b))
        op_iou50_tp += len(
            greedy_max_bipartite_matches(
                ops_a, ops_b, lambda x, y: span_iou(x, y) if span_iou(x, y) >= 0.50 else 0.0
            )
        )
        op_relaxed_tp += len(greedy_max_bipartite_matches(ops_a, ops_b, span_iou))

        # Token-level in-span labels
        a_set_a = {i for sp in asps_a for i in sp}
        a_set_b = {i for sp in asps_b for i in sp}
        o_set_a = {i for sp in ops_a for i in sp}
        o_set_b = {i for sp in ops_b for i in sp}
        for tok_i in range(len(toks_a)):
            asp_tok_a.append("ASP" if tok_i in a_set_a else "O")
            asp_tok_b.append("ASP" if tok_i in a_set_b else "O")
            op_tok_a.append("OPN" if tok_i in o_set_a else "O")
            op_tok_b.append("OPN" if tok_i in o_set_b else "O")

    n_sents = len(ann_a)
    metrics: Dict[str, Any] = {
        "n_sentences": n_sents,
        "sentence_exact_agreement": {
            "exact_matches": sentence_exact_matches,
            "disagreements": len(disagreements),
            "pct": round(sentence_exact_matches / n_sents * 100.0, 2) if n_sents else 0.0,
            "disagreement_breakdown": dict(diff_counter),
        },
        "empty_rejection_kappa": cohens_kappa(empty_a_labels, empty_b_labels),
        "empty_rejection_f1": prf1(empty_tp, empty_cnt_b, empty_cnt_a),
        "polarity_kappa_strict_matched": cohens_kappa(pol_strict_a, pol_strict_b),
        "polarity_kappa_iou50_matched": cohens_kappa(pol_iou50_a, pol_iou50_b),
        "polarity_kappa_relaxed_matched": cohens_kappa(pol_relaxed_a, pol_relaxed_b),
        "aspect_span_strict": prf1(asp_strict_tp, asp_total_b, asp_total_a),
        "aspect_span_iou_50": prf1(asp_iou50_tp, asp_total_b, asp_total_a),
        "aspect_span_relaxed": prf1(asp_relaxed_tp, asp_total_b, asp_total_a),
        "opinion_span_strict": prf1(op_strict_tp, op_total_b, op_total_a),
        "opinion_span_iou_50": prf1(op_iou50_tp, op_total_b, op_total_a),
        "opinion_span_relaxed": prf1(op_relaxed_tp, op_total_b, op_total_a),
        "triplet_strict": prf1(strict_tp, total_b, total_a),
        "triplet_iou_50": prf1(iou50_tp, total_b, total_a),
        "triplet_relaxed_overlap": prf1(relaxed_tp, total_b, total_a),
        "token_kappa_aspect": cohens_kappa(asp_tok_a, asp_tok_b),
        "token_kappa_opinion": cohens_kappa(op_tok_a, op_tok_b),
        "diagnostics_annotator_a": compute_annotator_diagnostics(ann_a),
        "diagnostics_annotator_b": compute_annotator_diagnostics(ann_b),
    }

    # Evaluate International Stopping Gate
    emp_k = metrics["empty_rejection_kappa"]["kappa"]
    pol_k = metrics["polarity_kappa_iou50_matched"]["kappa"]
    gate_checks = {
        "empty_kappa": (emp_k is not None) and (emp_k >= CERTIFICATION_GATES["empty_kappa"]),
        "polarity_kappa": (pol_k is not None) and (pol_k >= CERTIFICATION_GATES["polarity_kappa"]),
        "aspect_strict_f1": metrics["aspect_span_strict"]["f1"] >= CERTIFICATION_GATES["aspect_strict_f1"],
        "opinion_strict_f1": metrics["opinion_span_strict"]["f1"] >= CERTIFICATION_GATES["opinion_strict_f1"],
        "opinion_iou50_f1": metrics["opinion_span_iou_50"]["f1"] >= CERTIFICATION_GATES["opinion_iou50_f1"],
        "triplet_strict_f1": metrics["triplet_strict"]["f1"] >= CERTIFICATION_GATES["triplet_strict_f1"],
        "triplet_iou50_f1": metrics["triplet_iou_50"]["f1"] >= CERTIFICATION_GATES["triplet_iou50_f1"],
    }
    metrics["certification_gate"] = {
        "thresholds": CERTIFICATION_GATES,
        "checks": gate_checks,
        "all_passed": all(gate_checks.values()),
    }
    return metrics, disagreements


def classify_teacher_kappa(kappa: Optional[float]) -> str:
    if kappa is None:
        return "NA"
    if kappa >= 0.80:
        return "HIGH_GE_0.8"
    if kappa >= 0.60:
        return "ACCEPTABLE_0.6_TO_0.8"
    return "BELOW_0.6_REVISE_GUIDELINE"


def write_annotator_csv(
    csv_path: str,
    ann: List[Tuple[str, List[str], List[Triplet]]],
    blind_rows: Optional[List[Dict[str, str]]],
    annotator_name: str,
    annotated_date: str,
    guideline_version: str,
) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(csv_path)), exist_ok=True)
    fieldnames = [
        "ma_mau",
        "record_id",
        "nguoi_gan",
        "text",
        "nhan_doc_duoc",
        "nhan_semeval_v2",
        "ngay_gan",
        "phien_ban_guideline",
    ]
    # Use utf-8-sig so Microsoft Excel displays Vietnamese diacritics cleanly
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for idx, (sent, toks, triplets) in enumerate(ann):
            pilot_id = blind_rows[idx]["pilot_id"] if blind_rows else f"L{idx + 1:03d}"
            record_id = blind_rows[idx]["record_id"] if blind_rows else ""
            writer.writerow(
                {
                    "ma_mau": pilot_id,
                    "record_id": record_id,
                    "nguoi_gan": annotator_name,
                    "text": sent,
                    "nhan_doc_duoc": format_readable_triplets(toks, triplets),
                    "nhan_semeval_v2": format_semeval_triplets(triplets),
                    "ngay_gan": annotated_date,
                    "phien_ban_guideline": guideline_version,
                }
            )


def write_disagreements_csv(
    csv_path: str,
    disagreements: List[Dict[str, Any]],
    name_a: str,
    name_b: str,
) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(csv_path)), exist_ok=True)
    fieldnames = [
        "pilot_id",
        "record_id",
        "line_no",
        "diff_category",
        "text",
        f"{name_a}_readable",
        f"{name_b}_readable",
        f"{name_a}_semeval_v2",
        f"{name_b}_semeval_v2",
        "gold_decision",
        "gold_triplets_semeval_v2",
        "adjudication_note",
    ]
    # Use utf-8-sig so Microsoft Excel displays Vietnamese diacritics cleanly
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in disagreements:
            writer.writerow(
                {
                    "pilot_id": row["pilot_id"],
                    "record_id": row["record_id"],
                    "line_no": row["line_no"],
                    "diff_category": row["diff_category"],
                    "text": row["text"],
                    f"{name_a}_readable": row["annotator_a_readable"],
                    f"{name_b}_readable": row["annotator_b_readable"],
                    f"{name_a}_semeval_v2": row["annotator_a_semeval_v2"],
                    f"{name_b}_semeval_v2": row["annotator_b_semeval_v2"],
                    "gold_decision": row["gold_decision"],
                    "gold_triplets_semeval_v2": row["gold_triplets_semeval_v2"],
                    "adjudication_note": row["adjudication_note"],
                }
            )


def resolve_annotator_file(
    explicit_path: Optional[str], round_dir: str, prefix: str, annotator_name: str
) -> str:
    if explicit_path:
        return explicit_path
    nested = os.path.join(round_dir, annotator_name, f"{prefix}_{annotator_name}.txt")
    flat = os.path.join(round_dir, f"{prefix}_{annotator_name}.txt")
    if os.path.exists(nested):
        return nested
    if os.path.exists(flat):
        return flat
    raise FileNotFoundError(
        f"Missing annotator '{annotator_name}' file. Expected:\n  {nested}\n  (or legacy: {flat})"
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compute Round IAA (Cohen's Kappa + Pairwise Span-F1) and export disagreement CSV."
    )
    parser.add_argument("--round", type=int, default=None, help="Pilot round number (1, 2, 3, 4...)")
    parser.add_argument(
        "--file-a",
        default=None,
        help="Annotator A SemEval-V2 file (auto-resolves to round_{k}/{name_a}/r{k}_{name_a}.txt if --round is set)",
    )
    parser.add_argument(
        "--file-b",
        default=None,
        help="Annotator B SemEval-V2 file (auto-resolves to round_{k}/{name_b}/r{k}_{name_b}.txt if --round is set)",
    )
    parser.add_argument("--name-a", default="thuan", help="Label for Annotator A (default: thuan)")
    parser.add_argument("--name-b", default="hung", help="Label for Annotator B (default: hung)")
    parser.add_argument("--blind-input", default=None, help="Path to r{k}_blind_input.jsonl")
    parser.add_argument("--output-json", default=None, help="Output path for r{k}_metrics.json")
    parser.add_argument("--output-csv", default=None, help="Output path for r{k}_disagreements.csv")
    parser.add_argument(
        "--guideline-version",
        default="v2.1",
        help="Guideline version recorded in metrics JSON and annotator CSVs (default: v2.1)",
    )
    parser.add_argument(
        "--date-a",
        default=None,
        help="Annotation date YYYY-MM-DD for Annotator A (default: file mtime date)",
    )
    parser.add_argument(
        "--date-b",
        default=None,
        help="Annotation date YYYY-MM-DD for Annotator B (default: file mtime date)",
    )
    parser.add_argument(
        "--no-export-csv",
        action="store_true",
        help="Skip auto-exporting per-annotator evidence CSVs next to each .txt file",
    )
    args = parser.parse_args()

    if args.round is None and (not args.file_a or not args.file_b):
        parser.error("Either pass --round K (auto-discovering thuan/ & hung/) or pass both --file-a and --file-b.")

    round_dir = (
        os.path.join(ROOT_DIR, "data", "audit", "iaa_4rounds", f"round_{args.round}")
        if args.round is not None
        else os.path.dirname(os.path.abspath(args.file_a))
    )
    prefix = f"r{args.round}" if args.round is not None else "round"

    file_a = resolve_annotator_file(args.file_a, round_dir, prefix, args.name_a)
    file_b = resolve_annotator_file(args.file_b, round_dir, prefix, args.name_b)

    blind_path = args.blind_input
    if blind_path is None and args.round is not None:
        candidate = os.path.join(round_dir, f"{prefix}_blind_input.jsonl")
        if os.path.exists(candidate):
            blind_path = candidate

    out_json = args.output_json or os.path.join(round_dir, f"{prefix}_metrics.json")
    out_csv = args.output_csv or os.path.join(round_dir, f"{prefix}_disagreements.csv")

    blind_rows = load_blind_input(blind_path) if blind_path else None
    ann_a = load_and_validate_annotations(file_a, args.name_a)
    ann_b = load_and_validate_annotations(file_b, args.name_b)

    date_a = args.date_a or dt.datetime.fromtimestamp(os.path.getmtime(file_a)).strftime("%Y-%m-%d")
    date_b = args.date_b or dt.datetime.fromtimestamp(os.path.getmtime(file_b)).strftime("%Y-%m-%d")

    metrics, disagreements = compute_round_iaa(ann_a, ann_b, blind_rows=blind_rows)

    csv_a_path: Optional[str] = None
    csv_b_path: Optional[str] = None
    if not args.no_export_csv:
        csv_a_path = os.path.splitext(file_a)[0] + ".csv"
        csv_b_path = os.path.splitext(file_b)[0] + ".csv"
        write_annotator_csv(csv_a_path, ann_a, blind_rows, args.name_a, date_a, args.guideline_version)
        write_annotator_csv(csv_b_path, ann_b, blind_rows, args.name_b, date_b, args.guideline_version)

    emp_k = metrics["empty_rejection_kappa"]["kappa"]
    pol_k = metrics["polarity_kappa_iou50_matched"]["kappa"]
    teacher_kappa_thresholds = {
        "empty_kappa": {
            "value": emp_k,
            "status": classify_teacher_kappa(emp_k),
        },
        "polarity_kappa_iou50": {
            "value": pol_k,
            "status": classify_teacher_kappa(pol_k),
        },
    }

    report = {
        "round": args.round,
        "guideline_version": args.guideline_version,
        "computed_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "annotator_a": {
            "name": args.name_a,
            "file": os.path.relpath(file_a, ROOT_DIR).replace("\\", "/"),
            "annotated_date": date_a,
            "sha256": sha256_file(file_a),
        },
        "annotator_b": {
            "name": args.name_b,
            "file": os.path.relpath(file_b, ROOT_DIR).replace("\\", "/"),
            "annotated_date": date_b,
            "sha256": sha256_file(file_b),
        },
        "annotator_a_csv": (
            os.path.relpath(csv_a_path, ROOT_DIR).replace("\\", "/") if csv_a_path else None
        ),
        "annotator_b_csv": (
            os.path.relpath(csv_b_path, ROOT_DIR).replace("\\", "/") if csv_b_path else None
        ),
        "blind_input": (
            {
                "file": os.path.relpath(blind_path, ROOT_DIR).replace("\\", "/"),
                "sha256": sha256_file(blind_path),
            }
            if blind_path
            else None
        ),
        "teacher_kappa_thresholds": teacher_kappa_thresholds,
        **metrics,
    }

    os.makedirs(os.path.dirname(os.path.abspath(out_json)), exist_ok=True)
    with open(out_json, "w", encoding="utf-8") as f_j:
        json.dump(report, f_j, indent=2, ensure_ascii=False)

    write_disagreements_csv(out_csv, disagreements, args.name_a, args.name_b)

    # Pretty console summary (Triplet Strict F1 listed FIRST per advisor feedback §3.1)
    r_tag = f"R{args.round}" if args.round is not None else "ROUND"
    asp_f1 = metrics["aspect_span_strict"]["f1"]
    op_s = metrics["opinion_span_strict"]["f1"]
    op_i = metrics["opinion_span_iou_50"]["f1"]
    tr_s = metrics["triplet_strict"]["f1"]
    tr_i = metrics["triplet_iou_50"]["f1"]
    len_a = metrics["diagnostics_annotator_a"]["mean_opinion_len"]
    len_b = metrics["diagnostics_annotator_b"]["mean_opinion_len"]

    print(
        f"\n=== IAA REPORT ({r_tag} | guideline={args.guideline_version} | "
        f"N={metrics['n_sentences']} | {args.name_a} vs. {args.name_b}) ==="
    )
    print(f"  Triplet Pairwise F1      : Strict={tr_s}% | IoU-50={tr_i}% | Relaxed={metrics['triplet_relaxed_overlap']['f1']}%")
    print(f"  Opinion Pairwise F1      : Strict={op_s}% | IoU-50={op_i}%")
    print(f"  Aspect Pairwise F1       : Strict={asp_f1}% | IoU-50={metrics['aspect_span_iou_50']['f1']}%")
    print(
        f"  Empty Rejection Kappa    : {emp_k} ({teacher_kappa_thresholds['empty_kappa']['status']}) "
        f"(F1={metrics['empty_rejection_f1']['f1']}%)"
    )
    print(
        f"  Polarity Kappa (IoU>=50) : {pol_k} ({teacher_kappa_thresholds['polarity_kappa_iou50']['status']}) "
        f"(Strict={metrics['polarity_kappa_strict_matched']['kappa']}, "
        f"Relaxed={metrics['polarity_kappa_relaxed_matched']['kappa']})"
    )
    print(
        f"  Sentence Exact Agreement : {metrics['sentence_exact_agreement']['exact_matches']}/{metrics['n_sentences']} "
        f"({metrics['sentence_exact_agreement']['pct']}%) | Disagreements: {len(disagreements)}"
    )
    print(
        f"  Mean Opinion Length      : {args.name_a}={len_a} tok (comma={metrics['diagnostics_annotator_a']['opinion_with_comma_pct']}%) | "
        f"{args.name_b}={len_b} tok (comma={metrics['diagnostics_annotator_b']['opinion_with_comma_pct']}%)"
    )
    print(f"  Disagreement Breakdown   : {metrics['sentence_exact_agreement']['disagreement_breakdown']}")
    print(f"  Certification Gate PASS  : {metrics['certification_gate']['all_passed']} -> {metrics['certification_gate']['checks']}")
    print("\nMarkdown row ready for summary table (Triplet Strict F1 first):")
    print(
        f"| **`{r_tag}`** | `{args.guideline_version}` | `{metrics['n_sentences']}` | **`{tr_s}%`** | "
        f"`{tr_i}%` | `{op_s}%` | `{op_i}%` | `{asp_f1}%` | `{emp_k}` | `{pol_k}` | ... |"
    )
    print(f"\nSaved metrics JSON : {out_json}")
    print(f"Saved diff CSV     : {out_csv}")
    if csv_a_path and csv_b_path:
        print(f"Saved CSV A        : {csv_a_path}")
        print(f"Saved CSV B        : {csv_b_path}")


if __name__ == "__main__":
    main()
