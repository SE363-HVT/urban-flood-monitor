#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Shared utilities for loading, parsing, and evaluating SemEval ASTE-Data-V2
(`aste_v3_format`) datasets across both Extractive and Seq2Seq models.
"""

import ast
import hashlib
import json
import os
import re
import shutil
import subprocess
import time
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

try:
    from scipy.optimize import linear_sum_assignment as _scipy_linear_sum_assignment
except Exception:
    _scipy_linear_sum_assignment = None


VALID_POLARITIES = {"POS", "NEG", "NEU"}


def get_project_root(start_file: str = __file__) -> str:
    """Walk upward from start_file to locate the RadiNet repository root."""
    curr = os.path.abspath(start_file)
    while curr != os.path.dirname(curr):
        if os.path.exists(os.path.join(curr, ".git")) or (
            os.path.exists(os.path.join(curr, "data")) and os.path.exists(os.path.join(curr, "AI"))
        ):
            return curr
        curr = os.path.dirname(curr)
    return "/home/counting/Workspaces/ryan/RadiNet"


PROJECT_ROOT = get_project_root(__file__)
DEFAULT_ASTE_V3_DIR = os.path.join(PROJECT_ROOT, "data", "processed", "aste_v3_format")
DEFAULT_ASTE_V3_TEST_FILE = os.path.join(DEFAULT_ASTE_V3_DIR, "test_triplets.txt")


def _first_existing_file(directory: str, candidates: Tuple[str, ...], split_label: str) -> str:
    for name in candidates:
        path = os.path.join(directory, name)
        if os.path.isfile(path):
            return path
    raise FileNotFoundError(
        f"Missing {split_label} file in '{directory}'. Tried: {', '.join(candidates)}"
    )


def resolve_split_files(data_dir: str) -> Tuple[str, str, str]:
    """Resolve (train, dev, test) paths supporting aste_v3_format (.txt) and legacy semeval_v2 (.json)."""
    train_path = _first_existing_file(
        data_dir, ("train_triplets.txt", "train.txt", "train.json"), "train"
    )
    dev_path = _first_existing_file(
        data_dir, ("dev_triplets.txt", "dev.txt", "val.txt", "dev.json", "val.json"), "dev/val"
    )
    test_path = _first_existing_file(
        data_dir, ("test_triplets.txt", "test.txt", "test.json"), "test"
    )
    return train_path, dev_path, test_path


def resolve_test_file(path_or_dir: str) -> str:
    """Resolve a test file path directly or from a dataset directory."""
    if os.path.isdir(path_or_dir):
        return _first_existing_file(
            path_or_dir, ("test_triplets.txt", "test.txt", "test.json"), "test"
        )
    if os.path.isfile(path_or_dir):
        return path_or_dir
    raise FileNotFoundError(f"Missing test file: {path_or_dir}")


def _normalize_triplets(
    raw_triplets: Iterable[Any], num_tokens: int = -1
) -> List[Tuple[Tuple[int, ...], Tuple[int, ...], str]]:
    """Normalize triplets into sorted index tuples and validate token bounds if num_tokens > 0."""
    seen: Set[Tuple[Tuple[int, ...], Tuple[int, ...], str]] = set()
    normalized: List[Tuple[Tuple[int, ...], Tuple[int, ...], str]] = []
    for item in raw_triplets:
        if not isinstance(item, (tuple, list)) or len(item) != 3:
            continue
        a_raw, o_raw, pol_raw = item
        if not isinstance(a_raw, (list, tuple)) or not isinstance(o_raw, (list, tuple)):
            continue
        try:
            a_idx = tuple(sorted(int(x) for x in a_raw))
            o_idx = tuple(sorted(int(x) for x in o_raw))
        except (TypeError, ValueError):
            continue
        if not a_idx or not o_idx:
            continue
        if num_tokens > 0 and (max(a_idx) >= num_tokens or max(o_idx) >= num_tokens or min(a_idx) < 0 or min(o_idx) < 0):
            continue
        pol = str(pol_raw).strip().upper()
        if pol not in VALID_POLARITIES:
            pol = "NEG"
        key = (a_idx, o_idx, pol)
        if key not in seen:
            seen.add(key)
            normalized.append(key)
    return normalized


def format_semeval_v2_seq2seq_target(
    triplets: Iterable[Tuple[Tuple[int, ...], Tuple[int, ...], str]]
) -> str:
    """Linearize SemEval V2 index triplets into `( 0 1 | 4 | POS ) ; ...` or `None`.

    Space-separating all delimiters prevents `<unk>` corruption of adjacent brackets
    like `9]` in PhoBERT/BARTpho-word vocabularies while preserving exact token indices.
    """
    formatted = []
    for a_idx, o_idx, pol in triplets:
        if not a_idx or not o_idx:
            continue
        a_str = " ".join(str(i) for i in sorted(a_idx))
        o_str = " ".join(str(i) for i in sorted(o_idx))
        formatted.append(f"( {a_str} | {o_str} | {str(pol).strip().upper()} )")
    return " ; ".join(formatted) if formatted else "None"


def format_semeval_v2_surface_target(
    tokens: Sequence[str],
    triplets: Iterable[Tuple[Tuple[int, ...], Tuple[int, ...], str]],
    delimiter: str = "|",
) -> str:
    """Linearize SemEval V2 triplets as surface text `( aspect_text <delim> opinion_text <delim> POL ) ; ...` or `None`."""
    formatted = []
    n_tok = len(tokens)
    for a_idx, o_idx, pol in triplets:
        a_valid = [i for i in sorted(a_idx) if 0 <= i < n_tok]
        o_valid = [i for i in sorted(o_idx) if 0 <= i < n_tok]
        if not a_valid or not o_valid:
            continue
        a_str = " ".join(tokens[i] for i in a_valid)
        o_str = " ".join(tokens[i] for i in o_valid)
        formatted.append(f"( {a_str} {delimiter} {o_str} {delimiter} {str(pol).strip().upper()} )")
    return " ; ".join(formatted) if formatted else "None"


def parse_semeval_v2_surface_string(
    text: str,
    delimiter: Optional[str] = None,
) -> List[Tuple[str, str, str]]:
    """Parse linearized surface-text output `( aspect_text <delim> opinion_text <delim> POL ) ; ...`.

    When `delimiter` is None, tries `|` first and falls back to ViT5-safe delimiters (`::`, `->`).
    """
    if not text or text.strip().lower() in {"[]", "none", ""}:
        return []
    text_clean = text.strip()
    delimiters = [delimiter] if delimiter else ["|", "::", "->"]

    for delim in delimiters:
        if delim not in text_clean:
            continue
        delim_re = re.escape(delim)
        triplets: List[Tuple[str, str, str]] = []

        # Anchored match tolerates internal parentheses like `( 27_9 )` inside spans.
        anchored_pat = re.compile(
            rf"\(\s*(.+?)\s*{delim_re}\s*(.+?)\s*{delim_re}\s*(POS|NEG|NEU)\s*\)(?=\s*(?:;|$))",
            re.IGNORECASE,
        )
        for m in anchored_pat.finditer(text_clean):
            asp = m.group(1).strip()
            opn = m.group(2).strip()
            pol = m.group(3).strip().upper()
            if asp and opn:
                triplets.append((asp, opn, pol))

        if not triplets:
            fallback_pat = re.compile(
                rf"\(\s*((?:(?!{delim_re}).)+?)\s*{delim_re}\s*((?:(?!{delim_re}).)+?)\s*{delim_re}\s*(POS|NEG|NEU)\s*\)",
                re.IGNORECASE,
            )
            for m in fallback_pat.finditer(text_clean):
                asp = m.group(1).strip()
                opn = m.group(2).strip()
                pol = m.group(3).strip().upper()
                if asp and opn:
                    triplets.append((asp, opn, pol))

        if triplets:
            return triplets

    return []


def _norm_char_seq(text: str) -> str:
    return re.sub(r"\s+", "", text).lower()


def find_all_span_occurrences(tokens: Sequence[str], phrase: str) -> List[Tuple[int, ...]]:
    """Find all contiguous 0-based word-index spans in `tokens` matching `phrase`.

    Precedence:
      1) Exact token sequence match (case-sensitive, then case-insensitive)
      2) Whitespace-normalized character match across contiguous token slices
         (tolerates minor punctuation spacing diffs like 'TP.HCM' vs 'TP. HCM').
    """
    p_toks = phrase.strip().split()
    if not p_toks or not tokens:
        return []

    n = len(tokens)
    m = len(p_toks)
    exact_cs: List[Tuple[int, ...]] = []
    for i in range(n - m + 1):
        if list(tokens[i : i + m]) == p_toks:
            exact_cs.append(tuple(range(i, i + m)))
    if exact_cs:
        return exact_cs

    toks_lower = [t.lower() for t in tokens]
    p_lower = [t.lower() for t in p_toks]
    exact_ci: List[Tuple[int, ...]] = []
    for i in range(n - m + 1):
        if toks_lower[i : i + m] == p_lower:
            exact_ci.append(tuple(range(i, i + m)))
    if exact_ci:
        return exact_ci

    target = _norm_char_seq(phrase)
    if not target:
        return []
    tok_norms = [_norm_char_seq(t) for t in tokens]
    fuzzy: List[Tuple[int, ...]] = []
    for i in range(n):
        acc = ""
        for j in range(i, n):
            acc += tok_norms[j]
            if acc == target:
                fuzzy.append(tuple(range(i, j + 1)))
                break
            if len(acc) >= len(target):
                break
    return fuzzy


def align_text_triplets_to_indices(
    tokens: Sequence[str], text_triplets: Iterable[Tuple[str, str, str]]
) -> Tuple[List[Tuple[Tuple[int, ...], Tuple[int, ...], str]], int]:
    """Align `(aspect_str, opinion_str, pol)` to SemEval-V2 index triplets.

    When a phrase appears multiple times, chooses the nearest non-overlapping
    `(aspect, opinion)` occurrence pair (falling back to closest overall).
    Returns `(aligned_triplets, unaligned_count)`.
    """
    aligned: List[Tuple[Tuple[int, ...], Tuple[int, ...], str]] = []
    seen: Set[Tuple[Tuple[int, ...], Tuple[int, ...], str]] = set()
    unaligned = 0

    for asp_s, opi_s, pol in text_triplets:
        a_cands = find_all_span_occurrences(tokens, asp_s)
        o_cands = find_all_span_occurrences(tokens, opi_s)
        if not a_cands or not o_cands:
            unaligned += 1
            continue

        best_non_overlap: Optional[Tuple[Tuple[int, ...], Tuple[int, ...]]] = None
        best_non_overlap_dist = float("inf")
        best_any: Optional[Tuple[Tuple[int, ...], Tuple[int, ...]]] = None
        best_any_dist = float("inf")

        for a in a_cands:
            a_mid = 0.5 * (a[0] + a[-1])
            a_set = set(a)
            for o in o_cands:
                dist = abs(a_mid - 0.5 * (o[0] + o[-1]))
                if dist < best_any_dist:
                    best_any_dist = dist
                    best_any = (a, o)
                if not (a_set & set(o)) and dist < best_non_overlap_dist:
                    best_non_overlap_dist = dist
                    best_non_overlap = (a, o)

        chosen = best_non_overlap if best_non_overlap is not None else best_any
        assert chosen is not None

        pol_u = str(pol).strip().upper()
        if pol_u not in VALID_POLARITIES:
            pol_u = "NEG"
        key = (chosen[0], chosen[1], pol_u)
        if key not in seen:
            seen.add(key)
            aligned.append(key)

    return aligned, unaligned


def parse_semeval_v2_string(text: str) -> List[Tuple[Tuple[int, ...], Tuple[int, ...], str]]:
    """Parse linearized SemEval V2 output (`[([a], [o], 'POL')]` or `( a | o | POL )`)."""
    if not text or text.strip().lower() in {"[]", "none", ""}:
        return []
    text_clean = text.strip()
    if text_clean.startswith("["):
        try:
            val = ast.literal_eval(text_clean)
            if isinstance(val, list):
                return _normalize_triplets(val)
        except Exception:
            pass

    triplets = []
    # Format 1: [([0, 1], [4], 'POS')] (or truncated)
    bracket_pat = re.compile(
        r"\(\s*\[([0-9,\s]*)\]\s*,\s*\[([0-9,\s]*)\]\s*,\s*['\"](POS|NEG|NEU)['\"]\s*\)"
    )
    for m in bracket_pat.finditer(text_clean):
        a_idx = [int(x.strip()) for x in m.group(1).split(",") if x.strip().isdigit()]
        o_idx = [int(x.strip()) for x in m.group(2).split(",") if x.strip().isdigit()]
        if a_idx and o_idx:
            triplets.append((a_idx, o_idx, m.group(3).upper()))

    # Format 2: ( 0 1 | 4 | POS ) ; ...
    if not triplets:
        pipe_pat = re.compile(
            r"\(\s*([0-9\s]+)\s*\|\s*([0-9\s]+)\s*\|\s*(POS|NEG|NEU)\s*\)"
        )
        for m in pipe_pat.finditer(text_clean):
            a_idx = [int(x) for x in m.group(1).split() if x.isdigit()]
            o_idx = [int(x) for x in m.group(2).split() if x.isdigit()]
            if a_idx and o_idx:
                triplets.append((a_idx, o_idx, m.group(3).upper()))

    return _normalize_triplets(triplets)


def load_semeval_v2_items(data_path: str) -> List[Dict[str, Any]]:
    """Load SemEval V2 `.txt` (`sentence####triplets`) or `.json` records uniformly."""
    if not os.path.exists(data_path):
        raise FileNotFoundError(f"Missing dataset at: {data_path}")

    items: List[Dict[str, Any]] = []
    if data_path.endswith(".json"):
        with open(data_path, "r", encoding="utf-8") as f:
            raw_items = json.load(f)
        for idx, item in enumerate(raw_items):
            tokens = item.get("tokens") or item.get("sentence", "").split()
            if not tokens:
                continue
            sent = item.get("sentence") or " ".join(tokens)
            triplets = _normalize_triplets(item.get("semeval_triplets", []), len(tokens))
            target_text = item.get("target_text") or str([(list(a), list(o), p) for a, o, p in triplets])
            items.append({
                "id": item.get("id", f"sample_{idx}"),
                "tokens": tokens,
                "sentence": sent,
                "semeval_triplets": triplets,
                "target_text": target_text,
            })
        return items

    with open(data_path, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f):
            line = line.strip()
            if not line:
                continue
            parts = line.split("####", 1)
            sent = parts[0].strip()
            tokens = sent.split()
            if not tokens:
                continue
            tgt = parts[1].strip() if len(parts) > 1 else "[]"
            triplets = parse_semeval_v2_string(tgt)
            triplets = _normalize_triplets(triplets, len(tokens))
            items.append({
                "id": f"sample_{idx}",
                "tokens": tokens,
                "sentence": sent,
                "semeval_triplets": triplets,
                "target_text": tgt,
            })
    return items


def _prf(correct: int, pred: int, gold: int) -> Tuple[float, float, float]:
    prec = (correct / pred * 100.0) if pred > 0 else 0.0
    rec = (correct / gold * 100.0) if gold > 0 else 0.0
    f1 = (2.0 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
    return round(prec, 2), round(rec, 2), round(f1, 2)


def compute_empty_sample_metrics(
    all_gold: List[Iterable[Any]],
    all_pred: List[Iterable[Any]],
) -> Dict[str, Any]:
    """Measure how accurately the model preserves empty `[]` (rejected / non-flood) samples."""
    empty_gold = 0
    empty_correct = 0
    empty_hallucinated = 0
    non_empty_gold = 0
    non_empty_predicted_empty = 0

    for golds, preds in zip(all_gold, all_pred):
        g_empty = len(list(golds)) == 0
        p_empty = len(list(preds)) == 0
        if g_empty:
            empty_gold += 1
            if p_empty:
                empty_correct += 1
            else:
                empty_hallucinated += 1
        else:
            non_empty_gold += 1
            if p_empty:
                non_empty_predicted_empty += 1

    pred_empty_total = empty_correct + non_empty_predicted_empty
    prec = (empty_correct / pred_empty_total * 100.0) if pred_empty_total > 0 else 0.0
    rec = (empty_correct / empty_gold * 100.0) if empty_gold > 0 else 0.0
    f1 = (2.0 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
    return {
        "Empty_Gold": empty_gold,
        "Empty_Correct": empty_correct,
        "Empty_Hallucinated": empty_hallucinated,
        "Empty_Rejection_Accuracy": round(rec, 2),
        "Empty_Rejection_Precision": round(prec, 2),
        "Empty_Rejection_F1": round(f1, 2),
        "NonEmpty_Gold": non_empty_gold,
        "NonEmpty_Predicted_Empty": non_empty_predicted_empty,
    }


def _span_iou(s1: Tuple[int, ...], s2: Tuple[int, ...]) -> float:
    a = set(s1)
    b = set(s2)
    if not a or not b:
        return 0.0
    inter = len(a & b)
    if inter == 0:
        return 0.0
    return inter / len(a | b)


def _hungarian_max_weight(weights: List[List[float]]) -> List[Tuple[int, int]]:
    """Exact maximum-weight bipartite matching fallback without external dependencies."""
    n_rows = len(weights)
    n_cols = len(weights[0]) if n_rows > 0 else 0
    if n_rows == 0 or n_cols == 0:
        return []
    transposed = False
    if n_rows > n_cols:
        weights = [[weights[r][c] for r in range(n_rows)] for c in range(n_cols)]
        n_rows, n_cols = n_cols, n_rows
        transposed = True

    max_w = max(max(row) for row in weights)
    # Convert to minimization with non-negative costs for Jonker-Volgenant / Kuhn-Munkres
    u = [0.0] * (n_rows + 1)
    v = [0.0] * (n_cols + 1)
    p = [0] * (n_cols + 1)
    way = [0] * (n_cols + 1)

    for i in range(1, n_rows + 1):
        p[0] = i
        j0 = 0
        minv = [float("inf")] * (n_cols + 1)
        used = [False] * (n_cols + 1)
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = float("inf")
            j1 = 0
            for j in range(1, n_cols + 1):
                if not used[j]:
                    cost = max_w - weights[i0 - 1][j - 1]
                    cur = cost - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j
            for j in range(n_cols + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break

    pairs: List[Tuple[int, int]] = []
    for j in range(1, n_cols + 1):
        if p[j] > 0:
            r, c = p[j] - 1, j - 1
            pairs.append((c, r) if transposed else (r, c))
    return pairs


def optimal_triplet_matched_pairs(
    gold_triplets: Sequence[Tuple[Tuple[int, ...], Tuple[int, ...], str]],
    pred_triplets: Sequence[Tuple[Tuple[int, ...], Tuple[int, ...], str]],
    min_iou: float = 0.0,
) -> List[Tuple[int, int]]:
    """Optimal 1-to-1 maximum-cardinality bipartite matched `(gold_idx, pred_idx)` pairs.

    - `min_iou <= 0.0`: matches when |A_g ∩ A_p| > 0, |O_g ∩ O_p| > 0, and same polarity.
    - `min_iou >= 1.0`: requires exact boundary match (IoU == 1.0) on both A and O and same polarity.
    - Otherwise: matches when IoU(A) >= min_iou, IoU(O) >= min_iou, and same polarity.
    """
    if not gold_triplets or not pred_triplets:
        return []

    n_g = len(gold_triplets)
    n_p = len(pred_triplets)
    weights: List[List[float]] = [[0.0] * n_p for _ in range(n_g)]
    has_edge = False

    for i, (ag, og, pg) in enumerate(gold_triplets):
        for j, (ap, op, pp) in enumerate(pred_triplets):
            if pg != pp:
                continue
            iou_a = _span_iou(ag, ap)
            iou_o = _span_iou(og, op)
            if iou_a <= 0.0 or iou_o <= 0.0:
                continue
            if min_iou > 0.0 and (iou_a < min_iou or iou_o < min_iou):
                continue
            # Cardinality-first weight (1000.0 per valid edge + IoU tie-break)
            weights[i][j] = 1000.0 + 0.5 * (iou_a + iou_o)
            has_edge = True

    if not has_edge:
        return []

    if _scipy_linear_sum_assignment is not None:
        row_ind, col_ind = _scipy_linear_sum_assignment(
            [[-w for w in row] for row in weights]
        )
        return [(int(r), int(c)) for r, c in zip(row_ind, col_ind) if weights[r][c] > 0.0]

    return [(int(r), int(c)) for r, c in _hungarian_max_weight(weights) if weights[r][c] > 0.0]


def optimal_triplet_match_count(
    gold_triplets: Sequence[Tuple[Tuple[int, ...], Tuple[int, ...], str]],
    pred_triplets: Sequence[Tuple[Tuple[int, ...], Tuple[int, ...], str]],
    min_iou: float = 0.0,
) -> int:
    """Optimal 1-to-1 maximum-cardinality bipartite match count for Relaxed/IoU triplet evaluation."""
    return len(optimal_triplet_matched_pairs(gold_triplets, pred_triplets, min_iou=min_iou))


def optimal_span_match_count(
    gold_spans: Sequence[Tuple[int, ...]],
    pred_spans: Sequence[Tuple[int, ...]],
    min_iou: float = 0.5,
) -> int:
    """Optimal 1-to-1 maximum-cardinality bipartite match count for Span IoU evaluation."""
    if not gold_spans or not pred_spans:
        return 0
    n_g = len(gold_spans)
    n_p = len(pred_spans)
    weights: List[List[float]] = [[0.0] * n_p for _ in range(n_g)]
    has_edge = False
    for i, sg in enumerate(gold_spans):
        for j, sp in enumerate(pred_spans):
            iou = _span_iou(sg, sp)
            if iou <= 0.0:
                continue
            if min_iou > 0.0 and iou < min_iou:
                continue
            weights[i][j] = 1000.0 + iou
            has_edge = True
    if not has_edge:
        return 0
    if _scipy_linear_sum_assignment is not None:
        row_ind, col_ind = _scipy_linear_sum_assignment(
            [[-w for w in row] for row in weights]
        )
        return sum(1 for r, c in zip(row_ind, col_ind) if weights[r][c] > 0.0)
    return sum(1 for r, c in _hungarian_max_weight(weights) if weights[r][c] > 0.0)


def compute_sentence_triplet_counts(
    golds: Iterable[Tuple[Tuple[int, ...], Tuple[int, ...], str]],
    preds: Iterable[Tuple[Tuple[int, ...], Tuple[int, ...], str]],
) -> Dict[str, Any]:
    """Compute per-sentence additive TP/Pred/Gold counts for Strict, Relaxed, IoU>=0.5, spans, polarity, and empty."""
    g_t = sorted({(tuple(sorted(a)), tuple(sorted(o)), str(p).upper()) for a, o, p in golds})
    p_t = sorted({(tuple(sorted(a)), tuple(sorted(o)), str(p).upper()) for a, o, p in preds})
    g_set = set(g_t)
    p_set = set(p_t)

    g_a = {a for a, _, _ in g_set}
    p_a = {a for a, _, _ in p_set}
    g_o = {o for _, o, _ in g_set}
    p_o = {o for _, o, _ in p_set}

    pol_counts = {}
    for pol in ("NEG", "POS", "NEU"):
        gp = {(a, o) for a, o, p in g_set if p == pol}
        pp = {(a, o) for a, o, p in p_set if p == pol}
        pol_counts[pol] = {"gold": len(gp), "pred": len(pp), "correct": len(gp & pp)}

    g_empty = 1 if len(g_t) == 0 else 0
    p_empty = 1 if len(p_t) == 0 else 0

    return {
        "n_gold_t": len(g_t),
        "n_pred_t": len(p_t),
        "n_corr_strict": len(g_set & p_set),
        "n_corr_relaxed": optimal_triplet_match_count(g_t, p_t, min_iou=0.0),
        "n_corr_iou50": optimal_triplet_match_count(g_t, p_t, min_iou=0.5),
        "n_gold_a": len(g_a),
        "n_pred_a": len(p_a),
        "n_corr_a": len(g_a & p_a),
        "n_corr_a_iou50": optimal_span_match_count(sorted(g_a), sorted(p_a), min_iou=0.5),
        "n_gold_o": len(g_o),
        "n_pred_o": len(p_o),
        "n_corr_o": len(g_o & p_o),
        "n_corr_o_iou50": optimal_span_match_count(sorted(g_o), sorted(p_o), min_iou=0.5),
        "pol": pol_counts,
        "empty_gold": g_empty,
        "empty_pred": p_empty,
        "empty_correct": 1 if (g_empty and p_empty) else 0,
    }


def compute_semeval_v2_metrics(
    all_gold: List[List[Tuple[Tuple[int, ...], Tuple[int, ...], str]]],
    all_pred: List[List[Tuple[Tuple[int, ...], Tuple[int, ...], str]]],
) -> Dict[str, Any]:
    """Compute Strict, Relaxed Overlap, IoU>=0.50, Aspect/Opinion Span (Strict & IoU-50), Polarity, and Empty metrics."""
    n_gold_t = n_pred_t = n_corr_t = 0
    n_corr_relaxed = n_corr_iou50 = 0
    n_gold_a = n_pred_a = n_corr_a = n_corr_a_iou50 = 0
    n_gold_o = n_pred_o = n_corr_o = n_corr_o_iou50 = 0

    pol_counts = {
        pol: {"gold": 0, "pred": 0, "correct": 0} for pol in ("NEG", "POS", "NEU")
    }

    for golds, preds in zip(all_gold, all_pred):
        c = compute_sentence_triplet_counts(golds, preds)
        n_gold_t += c["n_gold_t"]
        n_pred_t += c["n_pred_t"]
        n_corr_t += c["n_corr_strict"]
        n_corr_relaxed += c["n_corr_relaxed"]
        n_corr_iou50 += c["n_corr_iou50"]

        n_gold_a += c["n_gold_a"]
        n_pred_a += c["n_pred_a"]
        n_corr_a += c["n_corr_a"]
        n_corr_a_iou50 += c["n_corr_a_iou50"]

        n_gold_o += c["n_gold_o"]
        n_pred_o += c["n_pred_o"]
        n_corr_o += c["n_corr_o"]
        n_corr_o_iou50 += c["n_corr_o_iou50"]

        for pol in ("NEG", "POS", "NEU"):
            pol_counts[pol]["gold"] += c["pol"][pol]["gold"]
            pol_counts[pol]["pred"] += c["pol"][pol]["pred"]
            pol_counts[pol]["correct"] += c["pol"][pol]["correct"]

    t_p, t_r, t_f1 = _prf(n_corr_t, n_pred_t, n_gold_t)
    rel_p, rel_r, rel_f1 = _prf(n_corr_relaxed, n_pred_t, n_gold_t)
    iou_p, iou_r, iou_f1 = _prf(n_corr_iou50, n_pred_t, n_gold_t)
    a_p, a_r, a_f1 = _prf(n_corr_a, n_pred_a, n_gold_a)
    a50_p, a50_r, a50_f1 = _prf(n_corr_a_iou50, n_pred_a, n_gold_a)
    o_p, o_r, o_f1 = _prf(n_corr_o, n_pred_o, n_gold_o)
    o50_p, o50_r, o50_f1 = _prf(n_corr_o_iou50, n_pred_o, n_gold_o)

    polarity_results: Dict[str, Any] = {}
    macro_sum = 0.0
    for pol in ("NEG", "POS", "NEU"):
        c = pol_counts[pol]
        pp, pr, pf = _prf(c["correct"], c["pred"], c["gold"])
        polarity_results[pol] = {
            "Precision": pp,
            "Recall": pr,
            "F1": pf,
            "Gold": c["gold"],
            "Predicted": c["pred"],
            "Correct": c["correct"],
        }
        macro_sum += pf

    return {
        "Triplet_Strict_Match": {
            "Precision": t_p,
            "Recall": t_r,
            "F1": t_f1,
            "Gold": n_gold_t,
            "Predicted": n_pred_t,
            "Correct": n_corr_t,
        },
        "Triplet_Relaxed_Overlap": {
            "Precision": rel_p,
            "Recall": rel_r,
            "F1": rel_f1,
            "Gold": n_gold_t,
            "Predicted": n_pred_t,
            "Correct": n_corr_relaxed,
        },
        "Triplet_IoU_50": {
            "Precision": iou_p,
            "Recall": iou_r,
            "F1": iou_f1,
            "Gold": n_gold_t,
            "Predicted": n_pred_t,
            "Correct": n_corr_iou50,
        },
        "Aspect_Span": {
            "Precision": a_p,
            "Recall": a_r,
            "F1": a_f1,
            "Gold": n_gold_a,
            "Predicted": n_pred_a,
            "Correct": n_corr_a,
        },
        "Aspect_Span_IoU_50": {
            "Precision": a50_p,
            "Recall": a50_r,
            "F1": a50_f1,
            "Gold": n_gold_a,
            "Predicted": n_pred_a,
            "Correct": n_corr_a_iou50,
        },
        "Opinion_Span": {
            "Precision": o_p,
            "Recall": o_r,
            "F1": o_f1,
            "Gold": n_gold_o,
            "Predicted": n_pred_o,
            "Correct": n_corr_o,
        },
        "Opinion_Span_IoU_50": {
            "Precision": o50_p,
            "Recall": o50_r,
            "F1": o50_f1,
            "Gold": n_gold_o,
            "Predicted": n_pred_o,
            "Correct": n_corr_o_iou50,
        },
        "Macro_Polarity_F1": round(macro_sum / 3.0, 2),
        "Polarity_Per_Class": polarity_results,
        "Empty_Samples": compute_empty_sample_metrics(all_gold, all_pred),
    }


def resolve_predictions_jsonl_path(
    save_predictions: Optional[str],
    output_report: str,
    default_dir: Optional[str] = None,
) -> Optional[str]:
    """Resolve optional `--save_predictions` (`None`, `'AUTO'`, or explicit file path)."""
    if not save_predictions:
        return None
    if save_predictions != "AUTO":
        return save_predictions
    base_dir = default_dir or os.path.dirname(os.path.abspath(output_report))
    stem = os.path.splitext(os.path.basename(output_report))[0]
    for suf in ("_report", "_metrics"):
        if stem.endswith(suf):
            stem = stem[: -len(suf)]
            break
    return os.path.join(base_dir, f"{stem}_predictions.jsonl")


def resolve_semeval_txt_path(
    save_semeval_txt: Optional[str],
    output_report: str,
    default_dir: Optional[str] = None,
    split_suffix: str = "test_pred",
) -> Optional[str]:
    """Resolve optional `--save_semeval_txt` (`None`, `'AUTO'`, or explicit `.txt` path)."""
    if not save_semeval_txt:
        return None
    if save_semeval_txt != "AUTO":
        return save_semeval_txt
    base_dir = default_dir or os.path.dirname(os.path.abspath(output_report))
    stem = os.path.splitext(os.path.basename(output_report))[0]
    for suf in ("_metrics", "_report"):
        if stem.endswith(suf):
            stem = stem[: -len(suf)]
            break
    return os.path.join(base_dir, f"{stem}_{split_suffix}.txt")


def format_semeval_v2_line(
    sentence: str,
    triplets: Iterable[Tuple[Tuple[int, ...], Tuple[int, ...], str]],
    num_tokens: int = -1,
) -> str:
    """Format one SemEval-V2 line: `sentence####[([a...], [o...], 'POL'), ...]` (or `[]`)."""
    norm = _normalize_triplets(triplets, num_tokens=num_tokens)
    formatted_list = [(list(a), list(o), p) for a, o, p in norm]
    return f"{sentence}####{repr(formatted_list)}"


def save_semeval_v2_predictions_txt(
    output_path: str,
    items: Sequence[Dict[str, Any]],
    all_pred: Sequence[Sequence[Tuple[Tuple[int, ...], Tuple[int, ...], str]]],
) -> str:
    """Write per-sentence predictions in exact SemEval-V2 `.txt` format (`ERROR=0` bounds-checked)."""
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        for item, preds in zip(items, all_pred):
            tokens = item.get("tokens") or item.get("sentence", "").split()
            sent = item.get("sentence") or " ".join(tokens)
            line = format_semeval_v2_line(sent, preds, num_tokens=len(tokens))
            f.write(line + "\n")
    return output_path


def read_training_meta(checkpoint_dir: str) -> Dict[str, Any]:
    """Safely read `training_meta.json` from a checkpoint directory if present."""
    if not checkpoint_dir:
        return {}
    meta_path = os.path.join(checkpoint_dir, "training_meta.json")
    if not os.path.isfile(meta_path):
        return {}
    try:
        with open(meta_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _triplets_to_text_dicts(
    tokens: Sequence[str],
    triplets: Iterable[Tuple[Tuple[int, ...], Tuple[int, ...], str]],
) -> List[Dict[str, str]]:
    n_tok = len(tokens)
    out: List[Dict[str, str]] = []
    for a_idx, o_idx, pol in triplets:
        a_str = " ".join(tokens[i] for i in a_idx if 0 <= i < n_tok)
        o_str = " ".join(tokens[i] for i in o_idx if 0 <= i < n_tok)
        out.append({"aspect": a_str, "opinion": o_str, "polarity": str(pol).upper()})
    return out


def save_predictions_jsonl(
    output_path: str,
    items: Sequence[Dict[str, Any]],
    all_gold: Sequence[Sequence[Tuple[Tuple[int, ...], Tuple[int, ...], str]]],
    all_pred: Sequence[Sequence[Tuple[Tuple[int, ...], Tuple[int, ...], str]]],
    extra_per_item: Optional[Sequence[Dict[str, Any]]] = None,
) -> str:
    """Save per-sentence predictions in standardized JSONL for bootstrap & error analysis."""
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        for idx, (item, golds, preds) in enumerate(zip(items, all_gold, all_pred)):
            tokens = item.get("tokens") or item.get("sentence", "").split()
            sent = item.get("sentence") or " ".join(tokens)
            norm_g = [(list(sorted(a)), list(sorted(o)), str(p).upper()) for a, o, p in golds]
            norm_p = [(list(sorted(a)), list(sorted(o)), str(p).upper()) for a, o, p in preds]
            rec: Dict[str, Any] = {
                "id": item.get("id", f"sample_{idx}"),
                "line_idx": idx,
                "sentence": sent,
                "tokens": tokens,
                "gold_triplets": norm_g,
                "pred_triplets": norm_p,
                "gold_text_triplets": _triplets_to_text_dicts(
                    tokens, [(tuple(a), tuple(o), p) for a, o, p in norm_g]
                ),
                "pred_text_triplets": _triplets_to_text_dicts(
                    tokens, [(tuple(a), tuple(o), p) for a, o, p in norm_p]
                ),
            }
            if extra_per_item is not None and idx < len(extra_per_item):
                rec.update(extra_per_item[idx])
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return output_path


def load_predictions_jsonl(path: str) -> List[Dict[str, Any]]:
    """Load standardized per-sentence predictions JSONL."""
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Missing predictions file: {path}")
    rows: List[Dict[str, Any]] = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


def file_md5(filepath: str) -> str:
    """Return hex MD5 of a file, or 'missing' if absent."""
    if not filepath or not os.path.isfile(filepath):
        return "missing"
    md5 = hashlib.md5()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            md5.update(chunk)
    return md5.hexdigest()


def get_git_commit_sha() -> str:
    """Return the current git HEAD commit SHA if available."""
    try:
        return (
            subprocess.check_output(
                ["git", "rev-parse", "HEAD"],
                cwd=PROJECT_ROOT,
                stderr=subprocess.DEVNULL,
            )
            .decode()
            .strip()
        )
    except Exception:
        return "unknown"


def archive_versioned_checkpoint(
    checkpoints_dir: str,
    version: str,
    model_name: str,
    weight_filename: str,
    dataset_files: Dict[str, str],
    best_params: Optional[Dict[str, Any]] = None,
    training_summary: Optional[Dict[str, Any]] = None,
    test_report_path: Optional[str] = None,
    extra: Optional[Dict[str, Any]] = None,
) -> str:
    """Snapshot `best_model/`, Optuna study, test report, and metadata under `versions/<version>/`."""
    version_dir = os.path.join(checkpoints_dir, "versions", version)
    version_best_dir = os.path.join(version_dir, "best_model")
    active_best_dir = os.path.join(checkpoints_dir, "best_model")
    os.makedirs(version_best_dir, exist_ok=True)

    # Copy all files inside best_model/ (weights, tokenizer, training_history.json)
    if os.path.isdir(active_best_dir):
        for fname in os.listdir(active_best_dir):
            src = os.path.join(active_best_dir, fname)
            if os.path.isfile(src) and fname != "version_meta.json":
                shutil.copy2(src, os.path.join(version_best_dir, fname))

    # Copy Optuna study and test benchmark report if present
    optuna_src = os.path.join(checkpoints_dir, "optuna_study.json")
    if os.path.isfile(optuna_src):
        shutil.copy2(optuna_src, os.path.join(version_dir, "optuna_study.json"))

    test_summary = None
    if test_report_path and os.path.isfile(test_report_path):
        shutil.copy2(test_report_path, os.path.join(version_dir, "test_report.json"))
        with open(test_report_path, "r", encoding="utf-8") as f:
            test_summary = json.load(f)

    meta = {
        "version": version,
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "model_name": model_name,
        "weight_filename": weight_filename,
        "weight_md5": file_md5(os.path.join(version_best_dir, weight_filename)),
        "git_commit_sha": get_git_commit_sha(),
        "datasets": {
            split: {"path": p, "md5": file_md5(p)} for split, p in dataset_files.items()
        },
        "best_params": best_params or {},
        "training_summary": training_summary or {},
        "test_summary": test_summary,
    }
    if extra:
        meta.update(extra)

    with open(os.path.join(version_dir, "version_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)
    if os.path.isdir(active_best_dir):
        with open(os.path.join(active_best_dir, "version_meta.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=2, ensure_ascii=False)

    return version_dir
