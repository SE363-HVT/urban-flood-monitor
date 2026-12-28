#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/eval/error_analysis_aste.py
--------------------------------------------------------------------------------
Task T-A3: Production ASTE Error Analysis (E1-E6 Taxonomy), Slice Diagnostics,
3x3 Polarity Confusion Matrix, Qualitative Case Studies, and Paired Bootstrap
Significance Testing (10,000 resamples, Koehn 2004).

Designed for RadiNet v2.0 Clean (data/processed/aste_frozen_v2_*/test_triplets.txt, 688 rows)
Input rows require contiguous zero-based indices and NEG/NEU/POS labels.
--markdown-out also writes a 300 dpi .fig2.png (Pillow + Arial or DejaVu Sans).

Usage:
  1. Single-model deep error analysis:
     python scripts/eval/error_analysis_aste.py \
       --gold data/processed/aste_frozen_v2_real_only/test_triplets.txt \
       --pred results/v2_experiments/phobert_real_only_test_pred.txt \
       --provenance data/processed/aste_frozen_v2_real_only/provenance_metadata.jsonl \
       --out results/v2_experiments/error_analysis_before_aug.json \
       --markdown-out results/v2_experiments/error_analysis_before_aug.md

  2. Before vs. After comparison + Paired Bootstrap (10,000 resamples):
     python scripts/eval/error_analysis_aste.py \
       --gold data/processed/aste_frozen_v2_real_only/test_triplets.txt \
       --pred results/v2_experiments/phobert_aug_test_pred.txt \
       --compare results/v2_experiments/phobert_real_only_test_pred.txt \
       --out results/v2_experiments/error_analysis_compare.json \
       --markdown-out results/v2_experiments/error_analysis_compare.md
"""

import argparse
import ast
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]
POLARITIES = ("NEG", "NEU", "POS")
ERROR_BUCKETS = ("E1", "E2", "E3", "E4", "E5", "E6")
ERROR_NAMES = {
    "E1": "Aspect Boundary / Missing / Spurious",
    "E2": "Opinion Boundary Drift (Near-Miss IoU>=0.5)",
    "E3": "Multi-Clause / Comma Truncation (IoU<0.5)",
    "E4": "Multi-Triplet Pairing Mismatch",
    "E5": "Polarity Confusion (NEG/NEU/POS)",
    "E6": "Empty-Sentence Hallucination / Missed",
}

Triplet = Tuple[Tuple[int, ...], Tuple[int, ...], str]


# =============================================================================
# PARSING & SPAN PRIMITIVES
# =============================================================================
def parse_semeval_line(line: str, line_no: int = 0) -> Tuple[List[str], List[Triplet]]:
    raw = line.strip()
    if not raw:
        raise ValueError(f"Line {line_no}: empty row")
    if "####" not in raw:
        raise ValueError(f"Line {line_no}: missing '####' delimiter")
    text_part, trip_part = raw.split("####", 1)
    tokens = text_part.strip().split()
    if not tokens:
        raise ValueError(f"Line {line_no}: missing sentence")
    try:
        parsed = ast.literal_eval(trip_part.strip())
    except (SyntaxError, ValueError) as exc:
        raise ValueError(f"Line {line_no}: malformed triplet list") from exc

    def span(indices):
        if (not isinstance(indices, (tuple, list)) or not indices
                or any(type(i) is not int or not 0 <= i < len(tokens) for i in indices)
                or any(b != a + 1 for a, b in zip(indices, indices[1:]))):
            raise ValueError(f"Line {line_no}: invalid contiguous token span {indices!r}")
        return tuple(indices)

    if not isinstance(parsed, list):
        raise ValueError(f"Line {line_no}: triplets must be a list")
    triplets: List[Triplet] = []
    seen: Set[Triplet] = set()
    for item in parsed:
        if not (isinstance(item, (list, tuple)) and len(item) == 3):
            raise ValueError(f"Line {line_no}: invalid triplet {item!r}")
        a_idx, o_idx = span(item[0]), span(item[1])
        pol = str(item[2]).strip().upper()
        if pol not in POLARITIES:
            raise ValueError(f"Line {line_no}: invalid polarity {pol!r}")
        t = (a_idx, o_idx, pol)
        if t in seen:
            raise ValueError(f"Line {line_no}: duplicate triplet {item!r}")
        seen.add(t)
        triplets.append(t)
    return tokens, triplets


def load_semeval_file(path: Path) -> Tuple[List[List[str]], List[List[Triplet]]]:
    texts: List[List[str]] = []
    triplets_list: List[List[Triplet]] = []
    with path.open("r", encoding="utf-8-sig") as f:
        for i, line in enumerate(f, 1):
            try:
                toks, trips = parse_semeval_line(line, i)
            except ValueError as exc:
                raise ValueError(f"{path}: {exc}") from exc
            texts.append(toks)
            triplets_list.append(trips)
    if not texts:
        raise ValueError(f"{path}: empty file")
    return texts, triplets_list


def aligned_predictions(path, gold_texts):
    texts, trips = load_semeval_file(path)
    if len(texts) != len(gold_texts):
        raise ValueError(f"{path}: expected {len(gold_texts)} sentences, got {len(texts)}")
    for i, (gold, actual) in enumerate(zip(gold_texts, texts), 1):
        if gold != actual:
            raise ValueError(f"{path}: text mismatch at line {i}")
    return trips


def span_iou(a: Sequence[int], b: Sequence[int]) -> float:
    sa, sb = set(a), set(b)
    if not sa or not sb:
        return 0.0
    inter = len(sa & sb)
    if inter == 0:
        return 0.0
    return inter / len(sa | sb)


def span_text(tokens: Sequence[str], idxs: Sequence[int]) -> str:
    return " ".join(tokens[i] for i in idxs if 0 <= i < len(tokens))


def fmt_triplet(tokens: Sequence[str], t: Triplet) -> str:
    return f"({span_text(tokens, t[0])} | {span_text(tokens, t[1])} | {t[2]})"


def prf_dict(gold: int, pred: int, tp: int) -> Dict[str, Any]:
    p = (tp / pred * 100.0) if pred > 0 else 0.0
    r = (tp / gold * 100.0) if gold > 0 else 0.0
    f1 = (2.0 * p * r / (p + r)) if (p + r) > 0 else 0.0
    return {
        "gold": int(gold),
        "pred": int(pred),
        "tp": int(tp),
        "precision": round(p, 2),
        "recall": round(r, 2),
        "f1": round(f1, 2),
    }


def match_triplets_iou(
    gold: Sequence[Triplet], pred: Sequence[Triplet], iou_threshold: float = 0.50
) -> int:
    """Maximum 1-to-1 greedy matching where Aspect exact (or IoU>=thresh), Opinion IoU>=thresh, Polarity exact."""
    # Standard RadiNet ASTE IoU>=0.5 metric: Aspect IoU >= 0.5, Opinion IoU >= 0.5, Polarity exact
    candidates: List[Tuple[float, float, int, int]] = []
    for gi, g in enumerate(gold):
        for pi, p in enumerate(pred):
            if g[2] != p[2]:
                continue
            a_iou = span_iou(g[0], p[0])
            o_iou = span_iou(g[1], p[1])
            if a_iou >= iou_threshold and o_iou >= iou_threshold:
                candidates.append((a_iou + o_iou, min(a_iou, o_iou), gi, pi))
    candidates.sort(key=lambda x: (-x[0], -x[1], x[2], x[3]))
    used_g: Set[int] = set()
    used_p: Set[int] = set()
    matched = 0
    for _, _, gi, pi in candidates:
        if gi not in used_g and pi not in used_p:
            used_g.add(gi)
            used_p.add(pi)
            matched += 1
    return matched


def match_spans_iou(
    gold_spans: Sequence[Tuple[int, ...]], pred_spans: Sequence[Tuple[int, ...]], iou_threshold: float = 0.50
) -> int:
    candidates = []
    for gi, gs in enumerate(gold_spans):
        for pi, ps in enumerate(pred_spans):
            v = span_iou(gs, ps)
            if v >= iou_threshold:
                candidates.append((v, gi, pi))
    candidates.sort(key=lambda x: (-x[0], x[1], x[2]))
    used_g, used_p = set(), set()
    matched = 0
    for _, gi, pi in candidates:
        if gi not in used_g and pi not in used_p:
            used_g.add(gi)
            used_p.add(pi)
            matched += 1
    return matched


# =============================================================================
# PER-SENTENCE COUNTS (ENABLES O(1) VECTORIZED PAIRED BOOTSTRAP)
# =============================================================================
def compute_sentence_stats(
    gold_list: Sequence[Sequence[Triplet]], pred_list: Sequence[Sequence[Triplet]]
) -> Dict[str, np.ndarray]:
    n = len(gold_list)
    keys = [
        "t_g", "t_p", "t_tp_strict", "t_tp_iou50",
        "a_g", "a_p", "a_tp_strict", "a_tp_iou50",
        "o_g", "o_p", "o_tp_strict", "o_tp_iou50",
        "e_g", "e_p", "e_tp",
        "NEG_g", "NEG_p", "NEG_tp", "NEG_tp_iou50",
        "NEU_g", "NEU_p", "NEU_tp", "NEU_tp_iou50",
        "POS_g", "POS_p", "POS_tp", "POS_tp_iou50",
    ]
    arrs = {k: np.zeros(n, dtype=np.int64) for k in keys}

    for i, (gs, ps) in enumerate(zip(gold_list, pred_list)):
        g_set, p_set = set(gs), set(ps)
        arrs["t_g"][i] = len(g_set)
        arrs["t_p"][i] = len(p_set)
        arrs["t_tp_strict"][i] = len(g_set & p_set)
        arrs["t_tp_iou50"][i] = match_triplets_iou(gs, ps, 0.50)

        ga = sorted(set(t[0] for t in g_set))
        pa = sorted(set(t[0] for t in p_set))
        arrs["a_g"][i] = len(ga)
        arrs["a_p"][i] = len(pa)
        arrs["a_tp_strict"][i] = len(set(ga) & set(pa))
        arrs["a_tp_iou50"][i] = match_spans_iou(ga, pa, 0.50)

        go = sorted(set(t[1] for t in g_set))
        po = sorted(set(t[1] for t in p_set))
        arrs["o_g"][i] = len(go)
        arrs["o_p"][i] = len(po)
        arrs["o_tp_strict"][i] = len(set(go) & set(po))
        arrs["o_tp_iou50"][i] = match_spans_iou(go, po, 0.50)

        ge = 1 if len(g_set) == 0 else 0
        pe = 1 if len(p_set) == 0 else 0
        arrs["e_g"][i] = ge
        arrs["e_p"][i] = pe
        arrs["e_tp"][i] = 1 if (ge == 1 and pe == 1) else 0

        for pol in POLARITIES:
            gp = [t for t in gs if t[2] == pol]
            pp = [t for t in ps if t[2] == pol]
            arrs[f"{pol}_g"][i] = len(gp)
            arrs[f"{pol}_p"][i] = len(pp)
            arrs[f"{pol}_tp"][i] = len(set(gp) & set(pp))
            arrs[f"{pol}_tp_iou50"][i] = match_triplets_iou(gp, pp, 0.50)

    return arrs


def summarize_stats(arrs: Dict[str, np.ndarray], mask: Optional[np.ndarray] = None) -> Dict[str, Any]:
    def s(k: str) -> int:
        return int(arrs[k][mask].sum()) if mask is not None else int(arrs[k].sum())

    n_sent = int(mask.sum()) if mask is not None else int(len(arrs["t_g"]))
    per_pol = {}
    pol_f1s = []
    for pol in POLARITIES:
        d_strict = prf_dict(s(f"{pol}_g"), s(f"{pol}_p"), s(f"{pol}_tp"))
        d_iou = prf_dict(s(f"{pol}_g"), s(f"{pol}_p"), s(f"{pol}_tp_iou50"))
        per_pol[pol] = {"strict": d_strict, "iou50": d_iou}
        pol_f1s.append(d_strict["f1"])

    return {
        "n_sentences": n_sent,
        "triplet_strict": prf_dict(s("t_g"), s("t_p"), s("t_tp_strict")),
        "triplet_iou50": prf_dict(s("t_g"), s("t_p"), s("t_tp_iou50")),
        "aspect_strict": prf_dict(s("a_g"), s("a_p"), s("a_tp_strict")),
        "aspect_iou50": prf_dict(s("a_g"), s("a_p"), s("a_tp_iou50")),
        "opinion_strict": prf_dict(s("o_g"), s("o_p"), s("o_tp_strict")),
        "opinion_iou50": prf_dict(s("o_g"), s("o_p"), s("o_tp_iou50")),
        "empty_sentence": prf_dict(s("e_g"), s("e_p"), s("e_tp")),
        "per_polarity": per_pol,
        "macro_polarity_f1": round(sum(pol_f1s) / len(POLARITIES), 2),
    }


def _f1_from_arrays(g: np.ndarray, p: np.ndarray, tp: np.ndarray) -> np.ndarray:
    g_arr = np.asarray(g, dtype=np.float64)
    p_arr = np.asarray(p, dtype=np.float64)
    tp_arr = np.asarray(tp, dtype=np.float64)
    denom = g_arr + p_arr
    out = np.zeros_like(denom, dtype=np.float64)
    np.divide(2.0 * tp_arr, denom, out=out, where=denom > 0)
    return out * 100.0


def bootstrap_ci_single(arrs: Dict[str, np.ndarray], n_resamples: int = 10000, seed: int = 42) -> Dict[str, Any]:
    n = len(arrs["t_g"])
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(n_resamples, n))

    def ci_for(g_key: str, p_key: str, tp_key: str) -> Dict[str, float]:
        g_b = arrs[g_key][idx].sum(axis=1)
        p_b = arrs[p_key][idx].sum(axis=1)
        tp_b = arrs[tp_key][idx].sum(axis=1)
        vals = _f1_from_arrays(g_b, p_b, tp_b)
        obs = float(_f1_from_arrays(arrs[g_key].sum(), arrs[p_key].sum(), arrs[tp_key].sum()))
        return {
            "f1": round(obs, 2),
            "ci95_low": round(float(np.percentile(vals, 2.5)), 2),
            "ci95_high": round(float(np.percentile(vals, 97.5)), 2),
        }

    return {
        "n_resamples": n_resamples,
        "seed": seed,
        "triplet_strict_f1": ci_for("t_g", "t_p", "t_tp_strict"),
        "triplet_iou50_f1": ci_for("t_g", "t_p", "t_tp_iou50"),
        "aspect_strict_f1": ci_for("a_g", "a_p", "a_tp_strict"),
        "opinion_strict_f1": ci_for("o_g", "o_p", "o_tp_strict"),
        "NEG_f1": ci_for("NEG_g", "NEG_p", "NEG_tp"),
        "NEU_f1": ci_for("NEU_g", "NEU_p", "NEU_tp"),
        "POS_f1": ci_for("POS_g", "POS_p", "POS_tp"),
    }


def paired_bootstrap_compare(
    arrs_a: Dict[str, np.ndarray],
    arrs_b: Dict[str, np.ndarray],
    n_resamples: int = 10000,
    seed: int = 42,
) -> Dict[str, Any]:
    """
    Two-sided Paired Bootstrap test (Koehn 2004): Model A (--pred) minus Model B (--compare).
    Uses exact same sentence resample indices across A and B for paired variance reduction.
    """
    if not np.array_equal(arrs_a["t_g"], arrs_b["t_g"]):
        raise ValueError("Paired samples require matching gold counts per sentence")
    n = len(arrs_a["t_g"])
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(n_resamples, n))

    specs = [
        ("triplet_strict_f1", "t_g", "t_p", "t_tp_strict"),
        ("triplet_iou50_f1", "t_g", "t_p", "t_tp_iou50"),
        ("aspect_strict_f1", "a_g", "a_p", "a_tp_strict"),
        ("opinion_strict_f1", "o_g", "o_p", "o_tp_strict"),
        ("NEG_f1", "NEG_g", "NEG_p", "NEG_tp"),
        ("NEU_f1", "NEU_g", "NEU_p", "NEU_tp"),
        ("POS_f1", "POS_g", "POS_p", "POS_tp"),
    ]
    out: Dict[str, Any] = {"n_resamples": n_resamples, "seed": seed, "metrics": {}}
    for name, gk, pk, tpk in specs:
        fa_obs = float(_f1_from_arrays(arrs_a[gk].sum(), arrs_a[pk].sum(), arrs_a[tpk].sum()))
        fb_obs = float(_f1_from_arrays(arrs_b[gk].sum(), arrs_b[pk].sum(), arrs_b[tpk].sum()))
        fa_b = _f1_from_arrays(arrs_a[gk][idx].sum(axis=1), arrs_a[pk][idx].sum(axis=1), arrs_a[tpk][idx].sum(axis=1))
        fb_b = _f1_from_arrays(arrs_b[gk][idx].sum(axis=1), arrs_b[pk][idx].sum(axis=1), arrs_b[tpk][idx].sum(axis=1))
        diff = fa_b - fb_b
        p_two = 2.0 * min(float(np.mean(diff <= 0.0)), float(np.mean(diff >= 0.0)))
        out["metrics"][name] = {
            "model_a_f1": round(fa_obs, 2),
            "model_b_f1": round(fb_obs, 2),
            "delta_f1": round(fa_obs - fb_obs, 2),
            "delta_ci95": [round(float(np.percentile(diff, 2.5)), 2), round(float(np.percentile(diff, 97.5)), 2)],
            "p_value_two_sided": round(min(1.0, p_two), 4),
            "significant_0_05": bool(p_two < 0.05),
            "significant_0_01": bool(p_two < 0.01),
        }
    return out


# =============================================================================
# MUTUALLY EXCLUSIVE E1-E6 ERROR TAXONOMY & POLARITY CONFUSION MATRIX
# =============================================================================
def classify_sentence_errors(
    sent_idx: int,
    tokens: Sequence[str],
    gold: Sequence[Triplet],
    pred: Sequence[Triplet],
) -> Tuple[List[Dict[str, Any]], List[Tuple[str, str]]]:
    """
    Decompose all Strict-Triplet errors on a single sentence into mutually exclusive
    atomic error events across E1..E6, plus polarity confusion pairs (gold_pol, pred_pol).

    Invariants guaranteed on EVERY sentence:
      - Every exact match (g == p) adds (g_pol, g_pol) to polarity confusion diagonal.
      - Every residual FN and residual FP is assigned to EXACTLY ONE error event in E1..E6.
      - sum(event.fn_count) == len(gold - pred) AND sum(event.fp_count) == len(pred - gold).
    """
    events: List[Dict[str, Any]] = []
    pol_pairs: List[Tuple[str, str]] = []

    g_set = set(gold)
    p_set = set(pred)
    exact = g_set & p_set
    for t in exact:
        pol_pairs.append((t[2], t[2]))

    rem_fn = [g for g in gold if g not in exact]
    rem_fp = [p for p in pred if p not in exact]
    if not rem_fn and not rem_fp:
        return events, pol_pairs

    def make_event(bucket: str, sub: str, g: Optional[Triplet], p: Optional[Triplet]) -> Dict[str, Any]:
        return {
            "line_idx": sent_idx,
            "bucket": bucket,
            "subtype": sub,
            "fn_count": 1 if g is not None else 0,
            "fp_count": 1 if p is not None else 0,
            "gold": fmt_triplet(tokens, g) if g is not None else None,
            "pred": fmt_triplet(tokens, p) if p is not None else None,
            "text": " ".join(tokens),
        }

    # --- E6: Empty-Sentence Hallucination (gold=[]) or Missed (pred=[]) ---
    if len(gold) == 0 and len(pred) > 0:
        for p in rem_fp:
            events.append(make_event("E6", "empty_hallucination_fp", None, p))
        return events, pol_pairs
    if len(gold) > 0 and len(pred) == 0:
        for g in rem_fn:
            events.append(make_event("E6", "empty_missed_fn", g, None))
        return events, pol_pairs

    # Non-empty sentence with both |gold|>0 and |pred|>0
    used_fn: Set[int] = set()
    used_fp: Set[int] = set()

    # --- Step 1 -> E5: Polarity Confusion (A exact, O exact or IoU>=0.5, P wrong) ---
    e5_cands = []
    for gi, g in enumerate(rem_fn):
        for pi, p in enumerate(rem_fp):
            if g[0] == p[0] and g[2] != p[2]:
                o_iou = span_iou(g[1], p[1])
                if o_iou >= 0.50:
                    e5_cands.append((1 if g[1] == p[1] else 0, o_iou, gi, pi))
    e5_cands.sort(key=lambda x: (-x[0], -x[1], x[2], x[3]))
    for is_exact_o, _, gi, pi in e5_cands:
        if gi not in used_fn and pi not in used_fp:
            used_fn.add(gi)
            used_fp.add(pi)
            sub = "exact_ao_wrong_pol" if is_exact_o else "near_o_wrong_pol"
            events.append(make_event("E5", sub, rem_fn[gi], rem_fp[pi]))
            pol_pairs.append((rem_fn[gi][2], rem_fp[pi][2]))

    # --- Step 2 -> E2: Opinion Boundary Drift (A exact, P exact, IoU(O)>=0.5, O!=O) ---
    e2_cands = []
    for gi, g in enumerate(rem_fn):
        if gi in used_fn:
            continue
        for pi, p in enumerate(rem_fp):
            if pi in used_fp:
                continue
            if g[0] == p[0] and g[2] == p[2]:
                o_iou = span_iou(g[1], p[1])
                if o_iou >= 0.50:
                    e2_cands.append((o_iou, gi, pi))
    e2_cands.sort(key=lambda x: (-x[0], x[1], x[2]))
    for _, gi, pi in e2_cands:
        if gi not in used_fn and pi not in used_fp:
            used_fn.add(gi)
            used_fp.add(pi)
            pol_pairs.append((rem_fn[gi][2], rem_fp[pi][2]))
            events.append(make_event("E2", "opinion_boundary_near_miss", rem_fn[gi], rem_fp[pi]))

    # --- Step 3 -> E4: Multi-Triplet Pairing Mismatch ---
    # Both A_pred and O_pred appear in gold of this sentence, but paired wrongly!
    gold_aspects = {t[0] for t in gold}
    gold_opinions = {t[1] for t in gold}
    for pi, p in enumerate(rem_fp):
        if pi in used_fp:
            continue
        if p[0] in gold_aspects and p[1] in gold_opinions:
            # Link to an unused FN sharing A or O if possible
            linked_gi = None
            for gi, g in enumerate(rem_fn):
                if gi not in used_fn and (g[0] == p[0] or g[1] == p[1]):
                    linked_gi = gi
                    break
            used_fp.add(pi)
            if linked_gi is not None:
                used_fn.add(linked_gi)
                events.append(make_event("E4", "wrong_ao_pairing", rem_fn[linked_gi], p))
            else:
                events.append(make_event("E4", "wrong_ao_pairing_fp", None, p))

    # --- Step 4 -> E3: Multi-Clause / Comma Truncation (A exact, Opinion IoU < 0.50) ---
    has_comma = any("," in token for token in tokens)
    e3_cands = []
    for gi, g in enumerate(rem_fn):
        if gi in used_fn:
            continue
        for pi, p in enumerate(rem_fp):
            if pi in used_fp:
                continue
            if g[0] == p[0]:
                o_iou = span_iou(g[1], p[1])
                if o_iou < 0.50:
                    e3_cands.append((o_iou, 1 if g[2] == p[2] else 0, gi, pi))
    e3_cands.sort(key=lambda x: (-x[0], -x[1], x[2], x[3]))
    for o_iou, _, gi, pi in e3_cands:
        if gi not in used_fn and pi not in used_fp:
            used_fn.add(gi)
            used_fp.add(pi)
            if o_iou > 0:
                sub = "comma_clause_severe_drift" if has_comma else "opinion_severe_drift_lt05"
            else:
                sub = "comma_clause_wrong_opinion" if has_comma else "wrong_opinion_span"
            events.append(make_event("E3", sub, rem_fn[gi], rem_fp[pi]))

    # --- Step 5 -> E1: Aspect Boundary / Missing / Spurious ---
    # 5a. Aspect boundary drift (overlapping aspect spans)
    e1_cands = []
    for gi, g in enumerate(rem_fn):
        if gi in used_fn:
            continue
        for pi, p in enumerate(rem_fp):
            if pi in used_fp:
                continue
            a_iou = span_iou(g[0], p[0])
            if a_iou > 0.0:
                e1_cands.append((a_iou, span_iou(g[1], p[1]), gi, pi))
    e1_cands.sort(key=lambda x: (-x[0], -x[1], x[2], x[3]))
    for _, _, gi, pi in e1_cands:
        if gi not in used_fn and pi not in used_fp:
            used_fn.add(gi)
            used_fp.add(pi)
            events.append(make_event("E1", "aspect_boundary_drift", rem_fn[gi], rem_fp[pi]))

    # 5b. Unpaired residual FNs (missed aspect/triplet on non-empty sentence)
    for gi, g in enumerate(rem_fn):
        if gi not in used_fn:
            used_fn.add(gi)
            events.append(make_event("E1", "missed_aspect_or_triplet_fn", g, None))

    # 5c. Unpaired residual FPs (spurious aspect/triplet on non-empty sentence)
    for pi, p in enumerate(rem_fp):
        if pi not in used_fp:
            used_fp.add(pi)
            events.append(make_event("E1", "spurious_aspect_or_triplet_fp", None, p))

    return events, pol_pairs


# =============================================================================
# OPINION LENGTH CURVE & COMMA / PROVENANCE SLICES
# =============================================================================
def opinion_len_bin(length: int) -> str:
    if length <= 2:
        return "1-2"
    if length <= 4:
        return "3-4"
    if length <= 7:
        return "5-7"
    return "8+"


def compute_opinion_length_curve(
    gold_list: Sequence[Sequence[Triplet]], pred_list: Sequence[Sequence[Triplet]]
) -> Dict[str, Any]:
    bins = ("1-2", "3-4", "5-7", "8+")
    g_cnt = Counter()
    p_cnt = Counter()
    tp_strict = Counter()
    tp_iou_gold = Counter()
    tp_iou_pred = Counter()

    for gs, ps in zip(gold_list, pred_list):
        g_set, p_set = set(gs), set(ps)
        for g in g_set:
            g_cnt[opinion_len_bin(len(g[1]))] += 1
        for p in p_set:
            p_cnt[opinion_len_bin(len(p[1]))] += 1
        for m in (g_set & p_set):
            tp_strict[opinion_len_bin(len(m[1]))] += 1

        # Match IoU>=0.5 triplets: credit recall to gold length bin and precision to pred length bin
        # so both Precision and Recall remain strictly bounded in [0, 100%] even when span lengths cross bin boundaries.
        cands = []
        for gi, g in enumerate(gs):
            for pi, p in enumerate(ps):
                if g[2] == p[2]:
                    ai, oi = span_iou(g[0], p[0]), span_iou(g[1], p[1])
                    if ai >= 0.50 and oi >= 0.50:
                        cands.append((ai + oi, gi, pi))
        cands.sort(key=lambda x: (-x[0], x[1], x[2]))
        ug, up = set(), set()
        for _, gi, pi in cands:
            if gi not in ug and pi not in up:
                ug.add(gi)
                up.add(pi)
                tp_iou_gold[opinion_len_bin(len(gs[gi][1]))] += 1
                tp_iou_pred[opinion_len_bin(len(ps[pi][1]))] += 1

    out = {}
    for b in bins:
        p_iou = (tp_iou_pred[b] / p_cnt[b] * 100.0) if p_cnt[b] > 0 else 0.0
        r_iou = (tp_iou_gold[b] / g_cnt[b] * 100.0) if g_cnt[b] > 0 else 0.0
        f_iou = (2.0 * p_iou * r_iou / (p_iou + r_iou)) if (p_iou + r_iou) > 0 else 0.0
        out[b] = {
            "strict": prf_dict(g_cnt[b], p_cnt[b], tp_strict[b]),
            "iou50": {
                "gold": int(g_cnt[b]),
                "pred": int(p_cnt[b]),
                "tp_recall": int(tp_iou_gold[b]),
                "tp_precision": int(tp_iou_pred[b]),
                "precision": round(p_iou, 2),
                "recall": round(r_iou, 2),
                "f1": round(f_iou, 2),
            },
        }
    return out


def compute_comma_opinion_slice(
    texts: Sequence[Sequence[str]],
    gold_list: Sequence[Sequence[Triplet]],
    pred_list: Sequence[Sequence[Triplet]],
) -> Dict[str, Any]:
    def has_comma_in_span(toks: Sequence[str], idxs: Sequence[int]) -> bool:
        return any(toks[i] == "," or "," in toks[i] for i in idxs if 0 <= i < len(toks))

    g_cnt, p_cnt, tp_s = Counter(), Counter(), Counter()
    for toks, gs, ps in zip(texts, gold_list, pred_list):
        g_set, p_set = set(gs), set(ps)
        for g in g_set:
            g_cnt["opinion_has_comma" if has_comma_in_span(toks, g[1]) else "opinion_no_comma"] += 1
        for p in p_set:
            p_cnt["opinion_has_comma" if has_comma_in_span(toks, p[1]) else "opinion_no_comma"] += 1
        for m in (g_set & p_set):
            tp_s["opinion_has_comma" if has_comma_in_span(toks, m[1]) else "opinion_no_comma"] += 1
    return {
        k: prf_dict(g_cnt[k], p_cnt[k], tp_s[k])
        for k in ("opinion_no_comma", "opinion_has_comma")
    }


def load_test_provenance(prov_path: Optional[Path], n_expected: int, split_name: str = "test") -> Optional[List[Dict[str, Any]]]:
    if not prov_path or not prov_path.is_file():
        return None
    rows = []
    with prov_path.open("r", encoding="utf-8-sig") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("split") == split_name:
                rows.append(r)
    if len(rows) != n_expected:
        return None
    rows.sort(key=lambda x: int(x["line_idx"]))
    if [r["line_idx"] for r in rows] != list(range(n_expected)):
        raise ValueError("Invalid provenance line indices")
    return rows


# =============================================================================
# FULL ANALYSIS PIPELINE
# =============================================================================
def analyze_predictions(
    texts: Sequence[Sequence[str]],
    gold_list: Sequence[Sequence[Triplet]],
    pred_list: Sequence[Sequence[Triplet]],
    provenance: Optional[Sequence[Dict[str, Any]]] = None,
    n_bootstrap: int = 10000,
    seed: int = 42,
    cases_per_bucket: int = 2,
) -> Tuple[Dict[str, Any], Dict[str, np.ndarray]]:
    if not texts or not len(texts) == len(gold_list) == len(pred_list):
        raise ValueError("Expected matching nonempty sentence lists")
    if provenance is not None and len(provenance) != len(texts):
        raise ValueError("Provenance length mismatch")
    arrs = compute_sentence_stats(gold_list, pred_list)
    overall = summarize_stats(arrs)
    ci_95 = bootstrap_ci_single(arrs, n_resamples=n_bootstrap, seed=seed)

    # Error Taxonomy E1-E6 & 3x3 Polarity Confusion Matrix
    all_events: List[Dict[str, Any]] = []
    pol_cm = {g: {p: 0 for p in POLARITIES} for g in POLARITIES}
    for i, (toks, gs, ps) in enumerate(zip(texts, gold_list, pred_list)):
        evs, ppairs = classify_sentence_errors(i, toks, gs, ps)
        all_events.extend(evs)
        for gp, pp in ppairs:
            if gp in pol_cm and pp in pol_cm[gp]:
                pol_cm[gp][pp] += 1

    total_events = len(all_events)
    bucket_counts = Counter(e["bucket"] for e in all_events)
    bucket_fn = Counter()
    bucket_fp = Counter()
    bucket_subtypes = defaultdict(Counter)
    case_studies: Dict[str, List[Dict[str, Any]]] = {b: [] for b in ERROR_BUCKETS}
    case_seen_lines: Dict[str, Set[int]] = {b: set() for b in ERROR_BUCKETS}

    for e in all_events:
        b = e["bucket"]
        bucket_fn[b] += e["fn_count"]
        bucket_fp[b] += e["fp_count"]
        bucket_subtypes[b][e["subtype"]] += 1
        if len(case_studies[b]) < cases_per_bucket and e["line_idx"] not in case_seen_lines[b]:
            case_seen_lines[b].add(e["line_idx"])
            case_studies[b].append({
                "line_idx": e["line_idx"],
                "subtype": e["subtype"],
                "gold": e["gold"],
                "pred": e["pred"],
                "text": e["text"][:220],
            })

    e1_e6_taxonomy = {}
    pct_sum = 0.0
    for b in ERROR_BUCKETS:
        cnt = int(bucket_counts[b])
        pct = round((cnt / total_events * 100.0), 2) if total_events > 0 else 0.0
        pct_sum += pct
        e1_e6_taxonomy[b] = {
            "name": ERROR_NAMES[b],
            "error_events": cnt,
            "share_pct": pct,
            "fn_count": int(bucket_fn[b]),
            "fp_count": int(bucket_fp[b]),
            "subtypes": dict(bucket_subtypes[b]),
        }

    expected_pairs = overall["triplet_strict"]["tp"] + bucket_counts["E2"] + bucket_counts["E5"]
    if sum(sum(row.values()) for row in pol_cm.values()) != expected_pairs:
        raise ValueError("Incomplete polarity matrix")

    # Sentence-level comma slices
    sent_has_comma = np.array([any("," in tok for tok in toks) for toks in texts], dtype=bool)
    comma_sentence_slices = {
        "sentence_no_comma": summarize_stats(arrs, ~sent_has_comma),
        "sentence_has_comma": summarize_stats(arrs, sent_has_comma),
    }

    # Provenance slices (News vs Social, Platform, Prefix DOC_FALLBACK vs Non-Prefix)
    provenance_slices: Dict[str, Any] = {}
    if provenance is not None:
        sg_arr = np.array([str(r.get("source_group", "unknown")) for r in provenance])
        pl_arr = np.array([str(r.get("platform", "unknown")) for r in provenance])
        pr_arr = np.array([bool(r.get("has_artificial_prefix", False)) for r in provenance], dtype=bool)

        provenance_slices["by_source_group"] = {
            sg: summarize_stats(arrs, sg_arr == sg) for sg in sorted(set(sg_arr.tolist()))
        }
        provenance_slices["by_platform"] = {
            pl: summarize_stats(arrs, pl_arr == pl) for pl in sorted(set(pl_arr.tolist()))
        }
        provenance_slices["by_prefix_doc_fallback"] = {
            "prefix_doc_fallback": summarize_stats(arrs, pr_arr),
            "non_prefix_organic": summarize_stats(arrs, ~pr_arr),
        }

    report = {
        "overall": overall,
        "bootstrap_95ci": ci_95,
        "error_taxonomy_e1_e6": {
            "total_error_events": total_events,
            "total_fn": int(sum(bucket_fn.values())),
            "total_fp": int(sum(bucket_fp.values())),
            "share_pct_sum": round(pct_sum, 2),
            "buckets": e1_e6_taxonomy,
        },
        "opinion_length_curve": compute_opinion_length_curve(gold_list, pred_list),
        "comma_analysis": {
            "by_sentence": comma_sentence_slices,
            "by_opinion_span": compute_comma_opinion_slice(texts, gold_list, pred_list),
        },
        "provenance_slices": provenance_slices,
        "polarity_confusion_matrix_3x3": pol_cm,
        "qualitative_case_studies_top12": case_studies,
    }
    return report, arrs


def render_markdown(report: Dict[str, Any], pred_label: str, compare_label: Optional[str] = None,
                    figure_name: Optional[str] = None) -> str:
    ov = report["overall"]
    ci = report["bootstrap_95ci"]
    lines = [
        f"# Phân tích lỗi trích xuất bộ ba ASTE — `{pred_label}`",
        "",
        f"Trong **{ov['n_sentences']} câu**, có **{ov['triplet_strict']['gold']} bộ ba chuẩn** "
        f"và **{ov['triplet_strict']['pred']} bộ ba dự đoán**. Mỗi bộ ba gồm đối tượng, cụm từ mô tả và nhãn cảm xúc.",
        "",
        f"Khớp chính xác yêu cầu cả ba thành phần đều đúng ({ov['triplet_strict']['tp']} bộ). "
        f"Khi chấp nhận mức giao trên hợp (IoU) từ 0,5 cho từng cụm và vẫn yêu cầu đúng nhãn, "
        f"có {ov['triplet_iou50']['tp']} bộ khớp.",
        "",
        f"## Kết quả chung (khoảng tin cậy 95%, {ci['n_resamples']:,} lần lấy mẫu Bootstrap, seed {ci['seed']})",
        "| Metric | Precision (%) | Recall (%) | **F1 (%)** | 95% Bootstrap CI |",
        "| :--- | :---: | :---: | :---: | :---: |",
        f"| **Triplet Strict** | {ov['triplet_strict']['precision']:.2f} | {ov['triplet_strict']['recall']:.2f} | **{ov['triplet_strict']['f1']:.2f}** | [{ci['triplet_strict_f1']['ci95_low']:.2f}, {ci['triplet_strict_f1']['ci95_high']:.2f}] |",
        f"| **Triplet IoU ≥ 0.50** | {ov['triplet_iou50']['precision']:.2f} | {ov['triplet_iou50']['recall']:.2f} | **{ov['triplet_iou50']['f1']:.2f}** | [{ci['triplet_iou50_f1']['ci95_low']:.2f}, {ci['triplet_iou50_f1']['ci95_high']:.2f}] |",
        f"| Aspect Strict | {ov['aspect_strict']['precision']:.2f} | {ov['aspect_strict']['recall']:.2f} | {ov['aspect_strict']['f1']:.2f} | [{ci['aspect_strict_f1']['ci95_low']:.2f}, {ci['aspect_strict_f1']['ci95_high']:.2f}] |",
        f"| Opinion Strict | {ov['opinion_strict']['precision']:.2f} | {ov['opinion_strict']['recall']:.2f} | {ov['opinion_strict']['f1']:.2f} | [{ci['opinion_strict_f1']['ci95_low']:.2f}, {ci['opinion_strict_f1']['ci95_high']:.2f}] |",
        f"| Empty-Sentence (`[]`) | {ov['empty_sentence']['precision']:.2f} | {ov['empty_sentence']['recall']:.2f} | {ov['empty_sentence']['f1']:.2f} | — |",
    ]
    for pol in POLARITIES:
        pm = ov["per_polarity"][pol]["strict"]
        pc = ci[f"{pol}_f1"]
        lines.append(
            f"| Polarity `{pol}` (Strict) | {pm['precision']:.2f} | {pm['recall']:.2f} | {pm['f1']:.2f} | [{pc['ci95_low']:.2f}, {pc['ci95_high']:.2f}] |"
        )
    lines.append(f"| **Macro Polarity F1** | — | — | **{ov['macro_polarity_f1']:.2f}** | — |")
    lines.append("")

    # Table 7: E1-E6
    tax = report["error_taxonomy_e1_e6"]
    lines.extend([
        f"## Bảng 7 · Phân nhóm lỗi `E1–E6` (Tổng số sự kiện = `{tax['total_error_events']}`, `FN={tax['total_fn']}`, `FP={tax['total_fp']}`)",
        "| Code | Error Category | Events | Share (%) | FN | FP |",
        "| :-: | :--- | :---: | :---: | :---: | :---: |",
    ])
    for b in ERROR_BUCKETS:
        d = tax["buckets"][b]
        lines.append(f"| **`{b}`** | {d['name']} | {d['error_events']} | **{d['share_pct']:.2f}%** | {d['fn_count']} | {d['fp_count']} |")
    lines.extend(["", "Một sự kiện có thể gồm cả bộ ba bị bỏ sót (FN) và bộ ba dự đoán sai (FP). "
                  "Tỷ lệ tính theo tổng số sự kiện, không cộng FN với FP.", ""])

    # Opinion length curve (Hình 2)
    lines.extend([
        "## Hình 2 · F1 theo độ dài cụm từ mô tả và dấu phẩy",
        *([f"![Hình 2](<{figure_name}>)", ""] if figure_name else []),
        "| Độ dài (token) | Gold | Pred | Strict F1 (%) | IoU ≥ 0.50 F1 (%) |",
        "| :-: | :---: | :---: | :---: | :---: |",
    ])
    for b, d in report["opinion_length_curve"].items():
        lines.append(f"| `{b}` | {d['strict']['gold']} | {d['strict']['pred']} | {d['strict']['f1']:.2f} | {d['iou50']['f1']:.2f} |")
    lines.append("")

    # Comma & Provenance Slices
    lines.extend([
        "## Bảng 8a · Kết quả theo dấu phẩy, nguồn đăng và tiền tố",
        "| Slice | Sentences | Strict F1 (%) | IoU ≥ 0.50 F1 (%) | NEG F1 | NEU F1 | POS F1 |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for k, d in report["comma_analysis"]["by_sentence"].items():
        lines.append(
            f"| `{k}` | {d['n_sentences']} | {d['triplet_strict']['f1']:.2f} | {d['triplet_iou50']['f1']:.2f} | "
            f"{d['per_polarity']['NEG']['strict']['f1']:.2f} | {d['per_polarity']['NEU']['strict']['f1']:.2f} | {d['per_polarity']['POS']['strict']['f1']:.2f} |"
        )
    prov = report.get("provenance_slices") or {}
    if not prov:
        lines.append("")
        lines.append("Không có dữ liệu nguồn và tiền tố cho tập này.")
    for group_name in ("by_source_group", "by_prefix_doc_fallback"):
        for k, d in prov.get(group_name, {}).items():
            lines.append(
                f"| `{k}` | {d['n_sentences']} | {d['triplet_strict']['f1']:.2f} | {d['triplet_iou50']['f1']:.2f} | "
                f"{d['per_polarity']['NEG']['strict']['f1']:.2f} | {d['per_polarity']['NEU']['strict']['f1']:.2f} | {d['per_polarity']['POS']['strict']['f1']:.2f} |"
            )
    lines.extend(["", "Mỗi cách chia (dấu phẩy, nguồn đăng, tiền tố) xét lại cùng tập câu. "
                  "Không cộng số câu giữa các cách chia. Tiền tố là phần văn bản được thêm vào đầu câu.", ""])

    # 3x3 Polarity Confusion Matrix
    cm = report["polarity_confusion_matrix_3x3"]
    lines.extend([
        "## Bảng 8b · Ma trận cảm xúc (đúng đối tượng, IoU cụm mô tả ≥ 0,5)",
        "| Gold \\ Pred | NEG | NEU | POS |",
        "| :--- | :---: | :---: | :---: |",
    ])
    for g in POLARITIES:
        lines.append(f"| **`{g}`** | {cm[g]['NEG']} | {cm[g]['NEU']} | {cm[g]['POS']} |")
    lines.append("")

    lines.extend([f"Tổng cộng {sum(sum(row.values()) for row in cm.values())} cặp. "
                  "Hàng là nhãn chuẩn, cột là nhãn dự đoán. Mỗi cặp chỉ được tính một lần.", ""])
    # Paired Bootstrap (if present)
    if "paired_bootstrap_vs_compare" in report:
        pb = report["paired_bootstrap_vs_compare"]
        lines.extend([
            f"## So sánh ghép cặp bằng Bootstrap (`{pred_label}` vs. `{compare_label}`, `B = {pb['n_resamples']}`)",
            "| Metric | Model A (%) | Model B (%) | ΔF1 (điểm %) | 95% CI (Δ) | p-value (two-sided) |",
            "| :--- | :---: | :---: | :---: | :---: | :---: |",
        ])
        for m, v in pb["metrics"].items():
            sig = "**" if v["significant_0_05"] else ""
            lines.append(
                f"| `{m}` | {v['model_a_f1']:.2f} | {v['model_b_f1']:.2f} | {sig}{v['delta_f1']:+.2f}{sig} | "
                f"[{v['delta_ci95'][0]:+.2f}, {v['delta_ci95'][1]:+.2f}] | {v['p_value_two_sided']:.4f} |"
            )
        lines.append("")
        lines.extend(["### Bảng 7 · Chênh lệch số sự kiện lỗi (A − B)", "",
                      "Số âm cho biết A có ít lỗi hơn B.", "",
                      "| Nhóm | A | B | A − B |", "|:---:|---:|---:|---:|"])
        for code, counts in report["error_reduction_e1_e6_vs_compare"].items():
            lines.append(f"| {code} | {counts['model_a_events']} | {counts['model_b_events']} | {counts['delta_events']:+d} |")
        lines.append("")

    # Top 12 Qualitative Case Studies
    lines.extend([f"## Bảng 8c · Ví dụ theo từng nhóm lỗi", ""])
    for b in ERROR_BUCKETS:
        cases = report["qualitative_case_studies_top12"][b]
        lines.append(f"### `{b}` — {ERROR_NAMES[b]}")
        if not cases:
            lines.append("- *(0 errors in this bucket)*")
        for c in cases:
            lines.append(f"- **Dòng `{c['line_idx']+1}`** (`{c['subtype']}`): `{c['text']}`")
            lines.append(f"  - Gold: `{c['gold']}` | Pred: `{c['pred']}`")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def draw_figure(report, path):
    """Generate a 300 dpi chart using only the counts from this run."""
    from PIL import Image, ImageDraw, ImageFont

    img = Image.new("RGB", (2400, 1360), "white")
    draw = ImageDraw.Draw(img)
    ink, teal, blue = "#172F48", "#00786A", "#3552AC"

    def font(size, bold):
        for name in (("arialbd.ttf", "DejaVuSans-Bold.ttf") if bold else ("arial.ttf", "DejaVuSans.ttf")):
            try:
                return ImageFont.truetype(name, size)
            except OSError:
                pass
        raise OSError("Install Arial or DejaVu Sans for Vietnamese chart labels")

    fonts = {(n, b): font(n, b) for n, b in [(34, False), (40, True), (56, True)]}

    def label(x, y, text, color=ink, anchor="mm", size=34):
        draw.text((x, y), text, fill=color, font=fonts[size, size != 34], anchor=anchor)

    label(100, 90, "Hình 2. F1 theo độ dài cụm từ mô tả và dấu phẩy", ink, "lm", 56)
    label(100, 180, f"{report['overall']['n_sentences']} câu   /   F1 (%)", ink, "lm")
    for x, color, name in [(1240, blue, "Khớp chính xác"), (1760, teal, "IoU ≥ 0,5")]:
        draw.line((x, 180, x+90, 180), color, 10)
        label(x+115, 180, name, color, "lm")
    for start, width, title, data in [
        (160, 1200, "Độ dài cụm mô tả (token)", report["opinion_length_curve"]),
        (1570, 700, "Dấu phẩy trong câu", report["comma_analysis"]["by_sentence"]),
    ]:
        label(start+width//2, 305, title, size=40)
        for v in range(0, 101, 20):
            y = 1050-6*v
            draw.line((start, y, start+width, y), "#D4DEE8", 3)
            label(start-20, y, str(v), anchor="rm")
        for offset, color, metric in [(-54, blue, "strict"), (54, teal, "iou50")]:
            points = []
            for i, (key, row) in enumerate(data.items()):
                x = start + (i+.5)*width/len(data)
                group = {"sentence_no_comma": "Không có", "sentence_has_comma": "Có"}.get(key, key)
                if offset < 0:
                    label(x, 1140, group, size=40)
                    count = (f"{row['n_sentences']} câu" if "n_sentences" in row
                             else f"{row['strict']['gold']} / {row['strict']['pred']}")
                    label(x, 1210, count)
                stats = row[metric] if metric in row else row["triplet_"+metric]
                if not stats["gold"] and not stats["pred"]:
                    continue
                value = stats["f1"]
                y = 1050-6*value
                if "n_sentences" in row:
                    x += offset
                    draw.rectangle((x-42, y, x+42, 1050), fill=color)
                else:
                    points.append((x, y))
                label(x, y + (42 if metric == "strict" and points else -42),
                      f"{value:.2f}".replace(".", ","), color)
            if len(points) >= 2:
                draw.line(points, color, 7)
            for x, y in points:
                draw.ellipse((x-12, y-12, x+12, y+12), fill=color)
    label(100, 1290, "Dưới mỗi nhóm độ dài là số bộ ba chuẩn / số bộ ba dự đoán. Mỗi câu có thể chứa nhiều bộ ba.", ink, "lm")
    img.save(path, dpi=(300, 300))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gold", type=Path, default=PROJECT_ROOT / "data" / "processed" / "aste_frozen_v2_real_only" / "test_triplets.txt")
    parser.add_argument("--pred", type=Path, required=True, help="Model test predictions in SemEval-V2 format (688 lines)")
    parser.add_argument("--compare", type=Path, help="Optional baseline/reference prediction file for Paired Bootstrap comparison")
    parser.add_argument("--provenance", type=Path, help="Defaults to provenance_metadata.jsonl beside gold")
    parser.add_argument("--split", type=str, default="test", help="Split name inside provenance_metadata.jsonl")
    parser.add_argument("--n-bootstrap", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=Path, help="Optional JSON report output path")
    parser.add_argument("--markdown-out", type=Path, help="Optional Markdown tables/case-studies output path")
    args = parser.parse_args()

    if args.n_bootstrap < 1 or args.seed < 0:
        parser.error("Expected positive bootstrap count and non-negative seed")
    outputs = [p.resolve() for p in (args.out, args.markdown_out) if p]
    if args.markdown_out:
        outputs.append(args.markdown_out.with_suffix(".fig2.png").resolve())
        if args.compare:
            outputs.append(args.markdown_out.with_suffix(".reference.fig2.png").resolve())
    inputs = {p.resolve() for p in (args.gold, args.pred, args.compare,
              args.provenance or args.gold.with_name("provenance_metadata.jsonl")) if p}
    if len(set(outputs)) != len(outputs) or inputs.intersection(outputs):
        parser.error("Use distinct paths for inputs and outputs")
    try:
        gold_texts, gold_trips = load_semeval_file(args.gold)
        pred_trips = aligned_predictions(args.pred, gold_texts)
        if args.compare:
            cmp_trips = aligned_predictions(args.compare, gold_texts)
        metadata = args.provenance or args.gold.with_name("provenance_metadata.jsonl")
        prov = load_test_provenance(metadata, len(gold_trips), split_name=args.split)
        if prov is None and (args.provenance or metadata.exists()):
            parser.error(f"Missing or mismatched provenance for {args.split}")
    except (ValueError, OSError, KeyError) as exc:
        parser.error(str(exc))

    report, arrs_a = analyze_predictions(
        gold_texts, gold_trips, pred_trips, provenance=prov, n_bootstrap=args.n_bootstrap, seed=args.seed
    )
    report["gold_file"] = str(args.gold)
    report["pred_file"] = str(args.pred)

    if args.compare:
        cmp_report, arrs_b = analyze_predictions(
            gold_texts, gold_trips, cmp_trips, provenance=prov, n_bootstrap=args.n_bootstrap, seed=args.seed
        )
        report["compare_file"] = str(args.compare)
        report["reference_analysis"] = cmp_report
        report["paired_bootstrap_vs_compare"] = paired_bootstrap_compare(
            arrs_a, arrs_b, n_resamples=args.n_bootstrap, seed=args.seed
        )
        # Delta E1-E6 error reduction
        e_delta = {}
        for b in ERROR_BUCKETS:
            ea = report["error_taxonomy_e1_e6"]["buckets"][b]["error_events"]
            eb = cmp_report["error_taxonomy_e1_e6"]["buckets"][b]["error_events"]
            e_delta[b] = {"model_a_events": ea, "model_b_events": eb, "delta_events": ea - eb}
        report["error_reduction_e1_e6_vs_compare"] = e_delta

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.markdown_out:
        args.markdown_out.parent.mkdir(parents=True, exist_ok=True)
        figure = args.markdown_out.with_suffix(".fig2.png")
        draw_figure(report, figure)
        md = render_markdown(report, args.pred.name, args.compare.name if args.compare else None, figure.name)
        if args.compare:
            ref = args.markdown_out.with_suffix(".reference.fig2.png")
            draw_figure(cmp_report, ref)
            md += "\n---\n\n# Đối chứng B\n\n" + render_markdown(
                cmp_report, args.compare.name, figure_name=ref.name)
        args.markdown_out.write_text(md, encoding="utf-8")

    # Compact console summary
    summary = {
        "overall": report["overall"],
        "bootstrap_95ci": report["bootstrap_95ci"],
        "error_taxonomy_e1_e6": report["error_taxonomy_e1_e6"],
        "opinion_length_curve": report["opinion_length_curve"],
        "polarity_confusion_matrix_3x3": report["polarity_confusion_matrix_3x3"],
    }
    if "paired_bootstrap_vs_compare" in report:
        summary["paired_bootstrap_vs_compare"] = report["paired_bootstrap_vs_compare"]
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
