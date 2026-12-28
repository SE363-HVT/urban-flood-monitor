#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/benchmarks/paper_diagnostics.py
--------------------------------------------------------------------------------
Comprehensive paper-readiness diagnostic suite for RadiNet ASTE:
  1. Held-out IAA comparison (A1-vs-A2, Model-vs-A1, Model-vs-A2, sentence exact
     identity %) excluding any IAA sentences that appear in frozen train.
  2. Degenerate baseline calibration on frozen test (N=688) demonstrating why
     Relaxed (any-overlap) F1 inflates trivial baselines while IoU >= 0.50 rejects them.
  3. Opinion span length bucketed performance (1-2, 3-4, 5-7, 8+ tokens) across
     Strict, IoU >= 0.50, and Relaxed matching.
  4. Data-source span length distributions (Real news/social vs CDA vs Expert vs
     Phase-4 LLM) with two-sample Kolmogorov-Smirnov & Mann-Whitney U tests.
  5. Stage-0 test split decomposition (Retained unchanged vs Hashtag-stripped vs
     Newly swapped cluster replacements) on frozen test (N=688).

Outputs JSON, Markdown report, and LaTeX tables.
"""

import argparse
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np
from scipy import stats

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from AI.adapters.semeval_v2_loader import (
    compute_semeval_v2_metrics,
    load_predictions_jsonl,
    load_semeval_v2_items,
    optimal_triplet_matched_pairs,
)

Triplet = Tuple[Tuple[int, ...], Tuple[int, ...], str]

OPINION_BUCKETS: List[Tuple[str, int, Optional[int]]] = [
    ("1-2", 1, 2),
    ("3-4", 3, 4),
    ("5-7", 5, 7),
    ("8+", 8, None),
]

DEFAULT_FROZEN_REAL_DIR = os.path.join(PROJECT_ROOT, "data", "processed", "aste_frozen_real_only")
DEFAULT_FROZEN_ALLSYN_DIR = os.path.join(PROJECT_ROOT, "data", "processed", "aste_frozen_real_plus_allsyn")
DEFAULT_PRE_STAGE0_TEST = os.path.join(PROJECT_ROOT, "data", "processed", "aste_real_eval_syn_train", "test_triplets.txt")
DEFAULT_AUDIT_DIR = os.path.join(PROJECT_ROOT, "data", "audit")
DEFAULT_OUTPUT_DIR = os.path.join(PROJECT_ROOT, "AI", "results", "diagnostics")


def _norm_no_trailing_hashtags(sentence: str) -> str:
    """Strip trailing `#...` tokens/tags to align Stage-0 cleaned text with pre-Stage-0 audit sentences."""
    return re.sub(r"\s*#.*$", "", sentence).strip()


def _format_triplet_txt_line(tokens: Sequence[str], triplets: Sequence[Triplet]) -> str:
    serialized = [([int(i) for i in a], [int(i) for i in o], str(p).upper()) for a, o, p in triplets]
    return f"{' '.join(tokens)}####{repr(serialized)}"


def _prf(correct_p: int, pred: int, correct_r: int, gold: int) -> Dict[str, Any]:
    p = (correct_p / pred * 100.0) if pred > 0 else 0.0
    r = (correct_r / gold * 100.0) if gold > 0 else 0.0
    f1 = (2.0 * p * r / (p + r)) if (p + r) > 0 else 0.0
    return {
        "F1": round(f1, 2),
        "Precision": round(p, 2),
        "Recall": round(r, 2),
        "Correct_P": int(correct_p),
        "Correct_R": int(correct_r),
        "Predicted": int(pred),
        "Gold": int(gold),
    }


def _length_bucket(span_len: int) -> str:
    for label, lo, hi in OPINION_BUCKETS:
        if span_len >= lo and (hi is None or span_len <= hi):
            return label
    return OPINION_BUCKETS[-1][0]


def compute_sentence_identity(
    ref_list: Sequence[Sequence[Triplet]],
    hyp_list: Sequence[Sequence[Triplet]],
) -> Dict[str, Any]:
    """Exact sentence-level triplet-set agreement (mirrors Polish-ASTE sentence identity metric)."""
    n_total = min(len(ref_list), len(hyp_list))
    exact_all = 0
    non_empty_total = 0
    exact_non_empty = 0
    for r_trips, h_trips in zip(ref_list, hyp_list):
        r_set = {(tuple(sorted(a)), tuple(sorted(o)), str(p).upper()) for a, o, p in r_trips}
        h_set = {(tuple(sorted(a)), tuple(sorted(o)), str(p).upper()) for a, o, p in h_trips}
        is_eq = r_set == h_set
        if is_eq:
            exact_all += 1
        if r_set or h_set:
            non_empty_total += 1
            if is_eq:
                exact_non_empty += 1
    return {
        "exact_sentences": exact_all,
        "total_sentences": n_total,
        "identity_pct": round(100.0 * exact_all / max(1, n_total), 2),
        "non_empty_exact": exact_non_empty,
        "non_empty_total": non_empty_total,
        "non_empty_identity_pct": round(100.0 * exact_non_empty / max(1, non_empty_total), 2),
    }


def _dedup_triplets(triplets: Sequence[Triplet]) -> List[Triplet]:
    return sorted({(tuple(sorted(a)), tuple(sorted(o)), str(p).upper()) for a, o, p in triplets})


def _metrics_pair_summary(
    gold: Sequence[Sequence[Triplet]],
    pred: Sequence[Sequence[Triplet]],
) -> Dict[str, Any]:
    m = compute_semeval_v2_metrics(gold, pred)
    ident = compute_sentence_identity(gold, pred)
    return {
        "Strict_F1": m["Triplet_Strict_Match"]["F1"],
        "Strict_P": m["Triplet_Strict_Match"]["Precision"],
        "Strict_R": m["Triplet_Strict_Match"]["Recall"],
        "IoU_50_F1": m["Triplet_IoU_50"]["F1"],
        "IoU_50_P": m["Triplet_IoU_50"]["Precision"],
        "IoU_50_R": m["Triplet_IoU_50"]["Recall"],
        "Relaxed_F1": m["Triplet_Relaxed_Overlap"]["F1"],
        "Relaxed_P": m["Triplet_Relaxed_Overlap"]["Precision"],
        "Relaxed_R": m["Triplet_Relaxed_Overlap"]["Recall"],
        "Aspect_F1": m["Aspect_Span"]["F1"],
        "Opinion_F1": m["Opinion_Span"]["F1"],
        "Macro_Pol_F1": m["Macro_Polarity_F1"],
        "Empty_F1": m["Empty_Samples"]["Empty_Rejection_F1"],
        "Sentence_Identity_Pct": ident["identity_pct"],
        "Sentence_Identity_Exact": ident["exact_sentences"],
        "N": ident["total_sentences"],
    }


def prepare_heldout_iaa_artifacts(
    frozen_real_dir: str = DEFAULT_FROZEN_REAL_DIR,
    audit_dir: str = DEFAULT_AUDIT_DIR,
    out_dir: str = DEFAULT_OUTPUT_DIR,
) -> Dict[str, Any]:
    """Identify the strictly held-out IAA subset (not present in frozen train) and write clean evaluation files."""
    a1_items = load_semeval_v2_items(os.path.join(audit_dir, "audit_200_gold.txt"))
    a2_items = load_semeval_v2_items(os.path.join(audit_dir, "iaa_200_pass2.txt"))
    with open(os.path.join(audit_dir, "audit_200_manifest.json"), "r", encoding="utf-8") as f:
        man_records = json.load(f)["records"]

    split_items = {
        sp: load_semeval_v2_items(os.path.join(frozen_real_dir, f"{sp}_triplets.txt"))
        for sp in ("train", "dev", "test")
    }
    lookup: Dict[Any, List[Tuple[str, int, Dict[str, Any]]]] = defaultdict(list)
    for sp, items in split_items.items():
        for line_idx, it in enumerate(items):
            lookup[it["sentence"]].append((sp, line_idx, it))
            lookup[("norm", _norm_no_trailing_hashtags(it["sentence"]))].append((sp, line_idx, it))

    heldout_records: List[Dict[str, Any]] = []
    a1_lines: List[str] = []
    a2_lines: List[str] = []
    split_counts: Dict[str, int] = defaultdict(int)
    oob_errors = 0

    for iaa_idx, (it1, it2, meta) in enumerate(zip(a1_items, a2_items, man_records)):
        hits = lookup.get(it1["sentence"]) or lookup.get(("norm", _norm_no_trailing_hashtags(it1["sentence"]))) or []
        if not hits:
            raise RuntimeError(f"IAA sample {iaa_idx} not found in frozen splits")
        if any(sp == "train" for sp, _, _ in hits):
            split_counts["train_excluded"] += 1
            continue

        # Prefer test if present in both dev/test (though disjoint by Stage 0)
        sp, line_idx, frozen_it = next((h for h in hits if h[0] == "test"), hits[0])
        L_fz = len(frozen_it["tokens"])
        if it1["tokens"][:L_fz] != frozen_it["tokens"]:
            raise RuntimeError(f"Token prefix mismatch on held-out IAA idx={iaa_idx} ({sp}:{line_idx})")
        for t_list in (it1["semeval_triplets"], it2["semeval_triplets"]):
            for a, o, _ in t_list:
                if any(tok_i >= L_fz for tok_i in tuple(a) + tuple(o)):
                    oob_errors += 1

        split_counts[sp] += 1
        heldout_pos = len(heldout_records)
        heldout_records.append({
            "heldout_pos": heldout_pos,
            "iaa_idx": iaa_idx,
            "sample_id": meta.get("sample_id"),
            "source_group": meta.get("source_group"),
            "frozen_split": sp,
            "frozen_line_idx": line_idx,
            "frozen_sentence": frozen_it["sentence"],
            "tokens": frozen_it["tokens"],
            "a1_triplets": [([int(x) for x in a], [int(x) for x in o], p) for a, o, p in it1["semeval_triplets"]],
            "a2_triplets": [([int(x) for x in a], [int(x) for x in o], p) for a, o, p in it2["semeval_triplets"]],
        })
        a1_lines.append(_format_triplet_txt_line(frozen_it["tokens"], it1["semeval_triplets"]))
        a2_lines.append(_format_triplet_txt_line(frozen_it["tokens"], it2["semeval_triplets"]))

    if oob_errors > 0:
        raise RuntimeError(f"Detected {oob_errors} out-of-bounds indices after trailing-hashtag alignment")

    os.makedirs(out_dir, exist_ok=True)
    heldout_a1_path = os.path.join(out_dir, "iaa_heldout_frozen_a1.txt")
    heldout_a2_path = os.path.join(out_dir, "iaa_heldout_frozen_a2.txt")
    heldout_manifest_path = os.path.join(out_dir, "iaa_heldout_manifest.json")

    with open(heldout_a1_path, "w", encoding="utf-8") as f:
        f.write("\n".join(a1_lines) + "\n")
    with open(heldout_a2_path, "w", encoding="utf-8") as f:
        f.write("\n".join(a2_lines) + "\n")
    with open(heldout_manifest_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "split_counts": dict(split_counts),
                "total_heldout": len(heldout_records),
                "records": heldout_records,
            },
            f,
            indent=2,
            ensure_ascii=False,
        )

    return {
        "a1_all_200": a1_items,
        "a2_all_200": a2_items,
        "manifest_all_200": man_records,
        "heldout_a1_path": heldout_a1_path,
        "heldout_a2_path": heldout_a2_path,
        "heldout_manifest_path": heldout_manifest_path,
        "split_counts": dict(split_counts),
        "heldout_records": heldout_records,
    }


def _to_triplets(raw_triplets: Sequence[Any]) -> List[Triplet]:
    return [(tuple(sorted(t[0])), tuple(sorted(t[1])), str(t[2]).upper()) for t in raw_triplets]


def compute_iaa_diagnostics(
    heldout_info: Dict[str, Any],
    test_systems: Dict[str, str],
    iaa88_systems: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """Compute A1-vs-A2 on N=200 / N=88 / N=50 and Model-vs-A1 / Model-vs-A2 on held-out subsets."""
    a1_200 = [it["semeval_triplets"] for it in heldout_info["a1_all_200"]]
    a2_200 = [it["semeval_triplets"] for it in heldout_info["a2_all_200"]]

    records = heldout_info["heldout_records"]
    a1_88 = [_to_triplets(r["a1_triplets"]) for r in records]
    a2_88 = [_to_triplets(r["a2_triplets"]) for r in records]

    test_recs = [r for r in records if r["frozen_split"] == "test"]
    a1_50 = [_to_triplets(r["a1_triplets"]) for r in test_recs]
    a2_50 = [_to_triplets(r["a2_triplets"]) for r in test_recs]

    out: Dict[str, Any] = {
        "human_iaa": {
            "all_200": _metrics_pair_summary(a1_200, a2_200),
            "heldout_88": _metrics_pair_summary(a1_88, a2_88),
            "heldout_test_50": _metrics_pair_summary(a1_50, a2_50),
        },
        "heldout_test_50_models": {},
        "heldout_88_models": {},
        "counts": heldout_info["split_counts"],
    }

    # N=50 frozen-test IAA extracted directly by frozen_line_idx from full N=688 test predictions
    for name, pred_path in test_systems.items():
        if not os.path.isfile(pred_path):
            continue
        rows = load_predictions_jsonl(pred_path)
        by_idx = {r.get("line_idx", i): r for i, r in enumerate(rows)}
        preds_50 = [_to_triplets(by_idx[r["frozen_line_idx"]]["pred_triplets"]) for r in test_recs]
        out["heldout_test_50_models"][name] = {
            "vs_A1": _metrics_pair_summary(a1_50, preds_50),
            "vs_A2": _metrics_pair_summary(a2_50, preds_50),
        }

    # N=88 held-out dev+test IAA from CPU inference JSONLs on iaa_heldout_frozen_a1.txt
    if iaa88_systems:
        for name, pred_path in iaa88_systems.items():
            if not os.path.isfile(pred_path):
                continue
            rows = load_predictions_jsonl(pred_path)
            if len(rows) != len(records):
                raise ValueError(f"Expected {len(records)} rows in {pred_path}, got {len(rows)}")
            preds_88 = [_to_triplets(row["pred_triplets"]) for row in rows]
            out["heldout_88_models"][name] = {
                "vs_A1": _metrics_pair_summary(a1_88, preds_88),
                "vs_A2": _metrics_pair_summary(a2_88, preds_88),
            }

    return out


def generate_degenerate_predictions(
    test_items: Sequence[Dict[str, Any]],
) -> Dict[str, List[List[Triplet]]]:
    """Deterministic trivial span/polarity heuristics used to calibrate Relaxed vs IoU >= 0.50."""
    punct_set = {",", ";", ":", "-", "–", "(", "/"}
    baselines: Dict[str, List[List[Triplet]]] = defaultdict(list)

    for it in test_items:
        tokens = it["tokens"]
        L = len(tokens)
        if L == 0:
            for k in (
                "Degenerate_WholeSent_NEG",
                "Degenerate_Head2_Rest_NEG",
                "Degenerate_Head3_Rest_NEG",
                "Degenerate_PrePunct_PostPunct_NEG",
                "Degenerate_OracleAsp_Rest_NEG",
            ):
                baselines[k].append([])
            continue

        whole = tuple(range(L))
        baselines["Degenerate_WholeSent_NEG"].append([(whole, whole, "NEG")])

        for head_k, label in ((2, "Degenerate_Head2_Rest_NEG"), (3, "Degenerate_Head3_Rest_NEG")):
            split_i = min(head_k, L)
            a_span = tuple(range(split_i))
            o_span = tuple(range(split_i, L)) if split_i < L else whole
            baselines[label].append([(a_span, o_span, "NEG")])

        punct_idx = next((idx for idx, tok in enumerate(tokens) if tok in punct_set and 1 <= idx <= 6), None)
        if punct_idx is not None and punct_idx + 1 < L:
            a_pp = tuple(range(punct_idx))
            o_pp = tuple(range(punct_idx + 1, L))
        else:
            split_i = min(3, L)
            a_pp = tuple(range(split_i))
            o_pp = tuple(range(split_i, L)) if split_i < L else whole
        baselines["Degenerate_PrePunct_PostPunct_NEG"].append([(a_pp, o_pp, "NEG")])

        # Oracle Aspect boundaries + trivial rest-of-sentence Opinion
        seen_a = []
        for a_sp, _, _ in it["semeval_triplets"]:
            a_t = tuple(sorted(a_sp))
            if a_t and a_t not in seen_a:
                seen_a.append(a_t)
        oracle_trips: List[Triplet] = []
        for a_t in seen_a:
            max_a = max(a_t)
            min_a = min(a_t)
            if max_a + 1 < L:
                o_t = tuple(range(max_a + 1, L))
            elif min_a > 0:
                o_t = tuple(range(0, min_a))
            else:
                o_t = whole
            oracle_trips.append((a_t, o_t, "NEG"))
        baselines["Degenerate_OracleAsp_Rest_NEG"].append(oracle_trips)

    return dict(baselines)


def compute_degenerate_baselines_calibration(
    test_file: str,
    model_reports_or_preds: Dict[str, str],
) -> Dict[str, Any]:
    """Evaluate trivial degenerate baselines alongside real models on frozen test (N=688)."""
    test_items = load_semeval_v2_items(test_file)
    gold_all = [it["semeval_triplets"] for it in test_items]
    results: Dict[str, Any] = {}

    for name, preds in generate_degenerate_predictions(test_items).items():
        m = compute_semeval_v2_metrics(gold_all, preds)
        results[name] = {
            "kind": "degenerate",
            "Strict_F1": m["Triplet_Strict_Match"]["F1"],
            "IoU_50_F1": m["Triplet_IoU_50"]["F1"],
            "Relaxed_F1": m["Triplet_Relaxed_Overlap"]["F1"],
            "Aspect_F1": m["Aspect_Span"]["F1"],
            "Opinion_F1": m["Opinion_Span"]["F1"],
            "Macro_Pol_F1": m["Macro_Polarity_F1"],
        }

    for name, pred_path in model_reports_or_preds.items():
        if not os.path.isfile(pred_path):
            continue
        rows = load_predictions_jsonl(pred_path)
        g_list = [_to_triplets(r["gold_triplets"]) for r in rows]
        p_list = [_to_triplets(r["pred_triplets"]) for r in rows]
        m = compute_semeval_v2_metrics(g_list, p_list)
        results[name] = {
            "kind": "model",
            "Strict_F1": m["Triplet_Strict_Match"]["F1"],
            "IoU_50_F1": m["Triplet_IoU_50"]["F1"],
            "Relaxed_F1": m["Triplet_Relaxed_Overlap"]["F1"],
            "Aspect_F1": m["Aspect_Span"]["F1"],
            "Opinion_F1": m["Opinion_Span"]["F1"],
            "Macro_Pol_F1": m["Macro_Polarity_F1"],
        }

    return results


def compute_opinion_length_buckets(
    systems: Dict[str, str],
) -> Dict[str, Any]:
    """Break down Strict, IoU >= 0.50, and Relaxed F1 by Opinion token-length buckets."""
    gold_bucket_totals: Dict[str, int] = defaultdict(int)
    gold_reference_captured = False
    system_metrics: Dict[str, Dict[str, Any]] = {}

    criteria = [
        ("Strict", 1.0),
        ("IoU_50", 0.50),
        ("Relaxed", 0.0),
    ]

    for sys_name, pred_path in systems.items():
        if not os.path.isfile(pred_path):
            continue
        rows = load_predictions_jsonl(pred_path)
        bucket_gold: Dict[str, int] = defaultdict(int)
        bucket_pred: Dict[str, int] = defaultdict(int)
        tp_gold: Dict[str, Dict[str, int]] = {c: defaultdict(int) for c, _ in criteria}
        tp_pred: Dict[str, Dict[str, int]] = {c: defaultdict(int) for c, _ in criteria}

        for r in rows:
            g_list = _dedup_triplets(_to_triplets(r["gold_triplets"]))
            p_list = _dedup_triplets(_to_triplets(r["pred_triplets"]))
            for _, og, _ in g_list:
                b = _length_bucket(len(og))
                bucket_gold[b] += 1
                if not gold_reference_captured:
                    gold_bucket_totals[b] += 1
            for _, op, _ in p_list:
                bucket_pred[_length_bucket(len(op))] += 1

            for crit_name, min_iou in criteria:
                pairs = optimal_triplet_matched_pairs(g_list, p_list, min_iou=min_iou)
                for gi, pi in pairs:
                    b_g = _length_bucket(len(g_list[gi][1]))
                    b_p = _length_bucket(len(p_list[pi][1]))
                    tp_gold[crit_name][b_g] += 1
                    tp_pred[crit_name][b_p] += 1

        gold_reference_captured = True
        sys_entry: Dict[str, Any] = {}
        for label, _, _ in OPINION_BUCKETS:
            b_stats: Dict[str, Any] = {
                "gold_count": int(bucket_gold[label]),
                "pred_count": int(bucket_pred[label]),
            }
            for crit_name, _ in criteria:
                b_stats[crit_name] = _prf(
                    tp_pred[crit_name][label],
                    bucket_pred[label],
                    tp_gold[crit_name][label],
                    bucket_gold[label],
                )
            sys_entry[label] = b_stats
        system_metrics[sys_name] = sys_entry

    total_gold = sum(gold_bucket_totals.values())
    bucket_summary = {
        label: {
            "count": int(gold_bucket_totals[label]),
            "pct": round(100.0 * gold_bucket_totals[label] / max(1, total_gold), 2),
        }
        for label, _, _ in OPINION_BUCKETS
    }
    return {
        "buckets": [label for label, _, _ in OPINION_BUCKETS],
        "gold_distribution": bucket_summary,
        "total_gold_triplets": int(total_gold),
        "systems": system_metrics,
    }


def _summarize_lengths(vals: Sequence[int]) -> Dict[str, Any]:
    if not vals:
        return {
            "count": 0,
            "mean": 0.0,
            "std": 0.0,
            "median": 0.0,
            "q25": 0.0,
            "q75": 0.0,
            "pct_gt1": 0.0,
            "pct_ge5": 0.0,
            "pct_ge8": 0.0,
        }
    arr = np.asarray(vals, dtype=float)
    return {
        "count": int(len(arr)),
        "mean": round(float(np.mean(arr)), 2),
        "std": round(float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0, 2),
        "median": round(float(np.median(arr)), 1),
        "q25": round(float(np.percentile(arr, 25)), 1),
        "q75": round(float(np.percentile(arr, 75)), 1),
        "pct_gt1": round(float(100.0 * np.mean(arr > 1)), 2),
        "pct_ge5": round(float(100.0 * np.mean(arr >= 5)), 2),
        "pct_ge8": round(float(100.0 * np.mean(arr >= 8)), 2),
    }


def compute_source_length_distributions(
    allsyn_dir: str = DEFAULT_FROZEN_ALLSYN_DIR,
) -> Dict[str, Any]:
    """Compare Aspect/Opinion span lengths and polarity balance by provenance source with KS/MWU tests."""
    split_items = {
        sp: load_semeval_v2_items(os.path.join(allsyn_dir, f"{sp}_triplets.txt"))
        for sp in ("train", "dev", "test")
    }
    groups: Dict[str, List[Dict[str, Any]]] = defaultdict(list)

    with open(os.path.join(allsyn_dir, "provenance_metadata.jsonl"), "r", encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            sp = rec["split"]
            lidx = rec["line_idx"]
            sg = rec["source_group"]
            it = split_items[sp][lidx]
            groups[f"{sp}:{sg}"].append(it)
            if sp == "train":
                if sg in ("news", "social"):
                    groups["Real_Train"].append(it)
                elif sg.startswith("synthetic_"):
                    groups["Syn_All"].append(it)
                    if sg in ("synthetic_cda", "synthetic_expert"):
                        groups["Syn_v3_CDA_Expert"].append(it)
            elif sp == "dev":
                groups["Real_Dev"].append(it)
            elif sp == "test":
                groups["Real_Test"].append(it)

    ordered_keys = [
        ("Real_Train", "Real Train (news+social)"),
        ("train:news", "Real Train — News"),
        ("train:social", "Real Train — Social"),
        ("Real_Dev", "Real Dev (frozen)"),
        ("Real_Test", "Real Test (frozen)"),
        ("train:synthetic_cda", "Synthetic — CDA"),
        ("train:synthetic_expert", "Synthetic — Expert"),
        ("train:synthetic_phase4", "Synthetic — Phase 4 LLM"),
        ("Syn_v3_CDA_Expert", "Synthetic v3 (CDA+Expert)"),
        ("Syn_All", "Synthetic All (v3+Phase4)"),
    ]

    summary: Dict[str, Any] = {}
    op_vectors: Dict[str, List[int]] = {}
    asp_vectors: Dict[str, List[int]] = {}

    for key, label in ordered_keys:
        items = groups.get(key, [])
        n_sent = len(items)
        n_empty = sum(1 for it in items if not it["semeval_triplets"])
        pol_counts = {"NEG": 0, "NEU": 0, "POS": 0}
        op_lens: List[int] = []
        asp_lens: List[int] = []
        sent_lens: List[int] = [len(it["tokens"]) for it in items]

        for it in items:
            for a, o, p in it["semeval_triplets"]:
                asp_lens.append(len(a))
                op_lens.append(len(o))
                pol_counts[str(p).upper()] = pol_counts.get(str(p).upper(), 0) + 1

        n_trip = len(op_lens)
        op_vectors[key] = op_lens
        asp_vectors[key] = asp_lens
        summary[key] = {
            "label": label,
            "n_sentences": n_sent,
            "n_triplets": n_trip,
            "empty_pct": round(100.0 * n_empty / max(1, n_sent), 2),
            "pol_pct": {k: round(100.0 * v / max(1, n_trip), 2) for k, v in pol_counts.items()},
            "pol_counts": pol_counts,
            "sentence_len_mean": round(float(np.mean(sent_lens)), 2) if sent_lens else 0.0,
            "aspect": _summarize_lengths(asp_lens),
            "opinion": _summarize_lengths(op_lens),
        }

    # Two-sample KS and Mann-Whitney U tests against Real_Train opinion lengths (and News vs Social)
    ref_op = np.asarray(op_vectors.get("Real_Train", []), dtype=float)
    ks_tests: Dict[str, Any] = {}
    for key, _ in ordered_keys:
        if key == "Real_Train" or len(op_vectors[key]) == 0 or len(ref_op) == 0:
            continue
        cur_op = np.asarray(op_vectors[key], dtype=float)
        ks_res = stats.ks_2samp(ref_op, cur_op)
        mw_res = stats.mannwhitneyu(ref_op, cur_op, alternative="two-sided")
        ks_tests[f"{key}_vs_Real_Train"] = {
            "ks_stat": round(float(ks_res.statistic), 4),
            "ks_pvalue": float(f"{ks_res.pvalue:.3e}"),
            "mwu_pvalue": float(f"{mw_res.pvalue:.3e}"),
            "delta_mean_op_len": round(float(np.mean(cur_op) - np.mean(ref_op)), 2),
        }

    if op_vectors.get("train:news") and op_vectors.get("train:social"):
        n_arr = np.asarray(op_vectors["train:news"], dtype=float)
        s_arr = np.asarray(op_vectors["train:social"], dtype=float)
        ks_ns = stats.ks_2samp(n_arr, s_arr)
        mw_ns = stats.mannwhitneyu(n_arr, s_arr, alternative="two-sided")
        ks_tests["News_vs_Social"] = {
            "ks_stat": round(float(ks_ns.statistic), 4),
            "ks_pvalue": float(f"{ks_ns.pvalue:.3e}"),
            "mwu_pvalue": float(f"{mw_ns.pvalue:.3e}"),
            "delta_mean_op_len": round(float(np.mean(s_arr) - np.mean(n_arr)), 2),
        }

    return {"sources": summary, "statistical_tests": ks_tests}


def compute_stage0_test_decomposition(
    pre_stage0_test_file: str,
    frozen_real_dir: str,
    systems: Dict[str, str],
) -> Dict[str, Any]:
    """Partition frozen test (N=688) by Stage-0 retention, hashtag stripping, and cluster replacement."""
    old_items = load_semeval_v2_items(pre_stage0_test_file)
    old_exact = {it["sentence"] for it in old_items}
    old_norm = {_norm_no_trailing_hashtags(it["sentence"]) for it in old_items}

    frozen_test_items = load_semeval_v2_items(os.path.join(frozen_real_dir, "test_triplets.txt"))
    prov_test: Dict[int, Dict[str, Any]] = {}
    with open(os.path.join(frozen_real_dir, "provenance_metadata.jsonl"), "r", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r["split"] == "test":
                prov_test[r["line_idx"]] = r

    subsets: Dict[str, List[int]] = {
        "All_Test": list(range(len(frozen_test_items))),
        "Retained_Exact": [],
        "Retained_HashtagStripped": [],
        "Swapped_Or_Modified": [],
        "Any_HashtagStripped_Prov": [],
        "Clean_NoHashtag_Prov": [],
    }
    for i, it in enumerate(frozen_test_items):
        s = it["sentence"]
        ns = _norm_no_trailing_hashtags(s)
        if s in old_exact:
            subsets["Retained_Exact"].append(i)
        elif ns in old_norm:
            subsets["Retained_HashtagStripped"].append(i)
        else:
            subsets["Swapped_Or_Modified"].append(i)

        pr = prov_test.get(i, {})
        if pr.get("stripped_hashtags") or pr.get("bare_hash_before_span"):
            subsets["Any_HashtagStripped_Prov"].append(i)
        else:
            subsets["Clean_NoHashtag_Prov"].append(i)

    sys_results: Dict[str, Dict[str, Any]] = {}
    for sys_name, pred_path in systems.items():
        if not os.path.isfile(pred_path):
            continue
        rows = load_predictions_jsonl(pred_path)
        by_idx = {r.get("line_idx", i): r for i, r in enumerate(rows)}
        sys_entry: Dict[str, Any] = {}
        for sub_name, indices in subsets.items():
            sub_g = [_to_triplets(by_idx[idx]["gold_triplets"]) for idx in indices]
            sub_p = [_to_triplets(by_idx[idx]["pred_triplets"]) for idx in indices]
            sys_entry[sub_name] = _metrics_pair_summary(sub_g, sub_p)
        sys_results[sys_name] = sys_entry

    return {
        "subset_counts": {k: len(v) for k, v in subsets.items()},
        "systems": sys_results,
    }


def run_cpu_iaa88_inference(
    heldout_a1_path: str,
    iaa88_dir: str,
    phobert_ckpts: Dict[str, str],
    xlmr_ckpts: Dict[str, str],
) -> Dict[str, str]:
    """Run PhoBERT, XLM-R, and Heuristic baseline on N=88 held-out IAA sentences using CPU only."""
    os.makedirs(iaa88_dir, exist_ok=True)
    env = os.environ.copy()
    env["CUDA_VISIBLE_DEVICES"] = ""
    env["HF_HUB_OFFLINE"] = "1"
    env["TRANSFORMERS_OFFLINE"] = "1"

    outputs: Dict[str, str] = {}
    py = sys.executable

    heur_script = os.path.join(PROJECT_ROOT, "scripts", "benchmarks", "benchmark_heuristic_baseline.py")
    heur_pred = os.path.join(iaa88_dir, "P0.7_Heuristic_iaa88.jsonl")
    heur_rep = os.path.join(iaa88_dir, "P0.7_Heuristic_iaa88_report.json")
    subprocess.run(
        [
            py,
            heur_script,
            "--data_dir",
            DEFAULT_FROZEN_REAL_DIR,
            "--test_file",
            heldout_a1_path,
            "--output_report",
            heur_rep,
            "--save_predictions",
            heur_pred,
        ],
        cwd=PROJECT_ROOT,
        env=env,
        check=True,
    )
    outputs["P0.7_Heuristic"] = heur_pred

    pho_script = os.path.join(PROJECT_ROOT, "AI", "phobert", "base_v2", "semeval_v2", "test", "evaluate_phobert_semeval_v2.py")
    for name, ckpt_dir in phobert_ckpts.items():
        if not os.path.isdir(ckpt_dir):
            continue
        pred_out = os.path.join(iaa88_dir, f"{name}_iaa88.jsonl")
        rep_out = os.path.join(iaa88_dir, f"{name}_iaa88_report.json")
        subprocess.run(
            [
                py, pho_script,
                "--checkpoint_dir", ckpt_dir,
                "--test_file", heldout_a1_path,
                "--device", "cpu",
                "--batch_size", "16",
                "--output_report", rep_out,
                "--save_predictions", pred_out,
            ],
            cwd=PROJECT_ROOT,
            env=env,
            check=True,
        )
        outputs[name] = pred_out

    xlm_script = os.path.join(PROJECT_ROOT, "AI", "xlm_roberta", "base", "semeval_v2", "test", "evaluate_xlm_roberta_semeval_v2.py")
    for name, ckpt_dir in xlmr_ckpts.items():
        if not os.path.isdir(ckpt_dir):
            continue
        pred_out = os.path.join(iaa88_dir, f"{name}_iaa88.jsonl")
        rep_out = os.path.join(iaa88_dir, f"{name}_iaa88_report.json")
        subprocess.run(
            [
                py, xlm_script,
                "--checkpoint_dir", ckpt_dir,
                "--test_file", heldout_a1_path,
                "--device", "cpu",
                "--output_report", rep_out,
                "--save_predictions", pred_out,
            ],
            cwd=PROJECT_ROOT,
            env=env,
            check=True,
        )
        outputs[name] = pred_out

    return outputs


def render_markdown_report(report: Dict[str, Any]) -> str:
    lines: List[str] = ["# Paper-Readiness Diagnostics Report\n"]

    # 1. Human IAA
    iaa = report["iaa"]
    lines.append("## 1. Human IAA Summary & Held-Out Ceiling Check (Model vs A1 vs A2)\n")
    lines.append("| Comparison | N | Strict F1 | IoU>=0.50 F1 | Relaxed F1 | Opinion Strict | Aspect Strict | Exact Sent Identity |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for key, label in (
        ("all_200", "Human A1 vs A2 (All IAA)"),
        ("heldout_88", "Human A1 vs A2 (Held-out dev+test)"),
        ("heldout_test_50", "Human A1 vs A2 (Held-out frozen test)"),
    ):
        r = iaa["human_iaa"][key]
        lines.append(
            f"| {label} | {r['N']} | {r['Strict_F1']:.2f} | {r['IoU_50_F1']:.2f} | {r['Relaxed_F1']:.2f} | "
            f"{r['Opinion_F1']:.2f} | {r['Aspect_F1']:.2f} | {r['Sentence_Identity_Pct']:.2f}% ({r['Sentence_Identity_Exact']}/{r['N']}) |"
        )

    if iaa["heldout_test_50_models"]:
        lines.append("\n### Held-Out Frozen-Test IAA Subset (N = 50, excluding all train-overlapping IAA items)\n")
        lines.append("| System | Strict vs A1 | Strict vs A2 | IoU>=0.5 vs A1 | IoU>=0.5 vs A2 | Relaxed vs A1 | Relaxed vs A2 |")
        lines.append("|---|---:|---:|---:|---:|---:|---:|")
        h50 = iaa["human_iaa"]["heldout_test_50"]
        lines.append(
            f"| *Human A1 vs A2* | *{h50['Strict_F1']:.2f}* | *—* | *{h50['IoU_50_F1']:.2f}* | *—* | *{h50['Relaxed_F1']:.2f}* | *—* |"
        )
        for name, d in iaa["heldout_test_50_models"].items():
            v1, v2 = d["vs_A1"], d["vs_A2"]
            lines.append(
                f"| {name} | {v1['Strict_F1']:.2f} | {v2['Strict_F1']:.2f} | {v1['IoU_50_F1']:.2f} | "
                f"{v2['IoU_50_F1']:.2f} | {v1['Relaxed_F1']:.2f} | {v2['Relaxed_F1']:.2f} |"
            )

    if iaa["heldout_88_models"]:
        lines.append("\n### Held-Out Dev+Test IAA Subset (N = 88, zero train overlap)\n")
        lines.append("| System | Strict vs A1 | Strict vs A2 | IoU>=0.5 vs A1 | IoU>=0.5 vs A2 | Relaxed vs A1 | Relaxed vs A2 |")
        lines.append("|---|---:|---:|---:|---:|---:|---:|")
        h88 = iaa["human_iaa"]["heldout_88"]
        lines.append(
            f"| *Human A1 vs A2* | *{h88['Strict_F1']:.2f}* | *—* | *{h88['IoU_50_F1']:.2f}* | *—* | *{h88['Relaxed_F1']:.2f}* | *—* |"
        )
        for name, d in iaa["heldout_88_models"].items():
            v1, v2 = d["vs_A1"], d["vs_A2"]
            lines.append(
                f"| {name} | {v1['Strict_F1']:.2f} | {v2['Strict_F1']:.2f} | {v1['IoU_50_F1']:.2f} | "
                f"{v2['IoU_50_F1']:.2f} | {v1['Relaxed_F1']:.2f} | {v2['Relaxed_F1']:.2f} |"
            )

    # 2. Degenerate baselines
    lines.append("\n## 2. Degenerate Baseline Calibration (Frozen Test, N = 688)\n")
    lines.append("| Baseline / Model | Type | Strict F1 | IoU>=0.50 F1 | Relaxed F1 | Aspect F1 | Opinion F1 |")
    lines.append("|---|---|---:|---:|---:|---:|---:|")
    for name, d in report["degenerate_calibration"].items():
        lines.append(
            f"| {name} | {d['kind']} | {d['Strict_F1']:.2f} | {d['IoU_50_F1']:.2f} | "
            f"{d['Relaxed_F1']:.2f} | {d['Aspect_F1']:.2f} | {d['Opinion_F1']:.2f} |"
        )

    # 3. Opinion length buckets
    olb = report["opinion_length_buckets"]
    lines.append(f"\n## 3. F1 by Opinion Span Length Bucket (Total Gold Triplets = {olb['total_gold_triplets']})\n")
    dist_parts = [f"`{b}`: {olb['gold_distribution'][b]['count']} ({olb['gold_distribution'][b]['pct']:.1f}%)" for b in olb["buckets"]]
    lines.append("Gold Opinion distribution: " + " | ".join(dist_parts) + "\n")
    lines.append("| System | Crit | 1–2 tok | 3–4 tok | 5–7 tok | 8+ tok |")
    lines.append("|---|---|---:|---:|---:|---:|")
    for name, bdict in olb["systems"].items():
        for crit in ("Strict", "IoU_50", "Relaxed"):
            vals = " | ".join(f"{bdict[b][crit]['F1']:.2f}" for b in olb["buckets"])
            lines.append(f"| {name} | {crit} | {vals} |")

    # 4. Source span distributions & KS
    sld = report["source_length_distributions"]
    lines.append("\n## 4. Span Length Distributions by Data Source + KS Tests vs Real Train\n")
    lines.append("| Source | Sents | Triplets | Empty% | NEG/NEU/POS% | Asp Mean±SD | Op Mean±SD | Op Med (IQR) | Op ≥5 tok% | Op ≥8 tok% |")
    lines.append("|---|---:|---:|---:|---|---:|---:|---|---:|---:|")
    for key, sd in sld["sources"].items():
        pp = sd["pol_pct"]
        ap = sd["aspect"]
        op = sd["opinion"]
        lines.append(
            f"| {sd['label']} | {sd['n_sentences']} | {sd['n_triplets']} | {sd['empty_pct']:.1f}% | "
            f"{pp['NEG']:.1f}/{pp['NEU']:.1f}/{pp['POS']:.1f} | {ap['mean']:.2f}±{ap['std']:.2f} | "
            f"{op['mean']:.2f}±{op['std']:.2f} | {op['median']:.1f} ({op['q25']:.0f}–{op['q75']:.0f}) | "
            f"{op['pct_ge5']:.1f}% | {op['pct_ge8']:.1f}% |"
        )
    lines.append("\n| Comparison (Opinion Span Length) | Δ Mean | KS Stat | KS p-value | MWU p-value |")
    lines.append("|---|---:|---:|---:|---:|")
    for k, t in sld["statistical_tests"].items():
        lines.append(
            f"| {k} | {t['delta_mean_op_len']:+.2f} | {t['ks_stat']:.4f} | {t['ks_pvalue']:.3e} | {t['mwu_pvalue']:.3e} |"
        )

    # 5. Stage 0 test decomposition
    s0 = report["stage0_test_decomposition"]
    sc = s0["subset_counts"]
    lines.append("\n## 5. Stage-0 Test Split Decomposition (Frozen Test vs Pre-Stage-0 Test)\n")
    lines.append(
        f"Counts: All={sc['All_Test']} | Retained Exact={sc['Retained_Exact']} | "
        f"Retained Hashtag-Stripped={sc['Retained_HashtagStripped']} | Swapped/Modified={sc['Swapped_Or_Modified']} | "
        f"Prov Hashtag-Stripped={sc['Any_HashtagStripped_Prov']} / Clean={sc['Clean_NoHashtag_Prov']}\n"
    )
    lines.append("| System | All (688) | Retained Exact (501) | Retained HT-Strip (53) | Swapped/New (134) | Prov HT-Strip (84) | Prov Clean (604) |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|")
    cols = [
        "All_Test",
        "Retained_Exact",
        "Retained_HashtagStripped",
        "Swapped_Or_Modified",
        "Any_HashtagStripped_Prov",
        "Clean_NoHashtag_Prov",
    ]
    for name, sd in s0["systems"].items():
        vals = " | ".join(f"{sd[c]['Strict_F1']:.2f} ({sd[c]['IoU_50_F1']:.2f})" for c in cols)
        lines.append(f"| {name} | {vals} |")

    lines.append("\n*(Note: Stage-0 table cells show `Strict F1 (IoU>=0.50 F1)`.)*\n")
    return "\n".join(lines)


def render_latex_tables(report: Dict[str, Any]) -> str:
    lines: List[str] = []
    # Table A: Held-out IAA 50
    lines.append("% Table: Held-Out Frozen-Test IAA Evaluation (N=50)")
    lines.append("\\begin{tabular}{lccc}")
    lines.append("\\toprule")
    lines.append("System & Strict vs A1 / A2 & IoU$\\geq$0.5 vs A1 / A2 & Relaxed vs A1 / A2 \\\\")
    lines.append("\\midrule")
    h50 = report["iaa"]["human_iaa"]["heldout_test_50"]
    lines.append(f"Human A1 vs A2 ($N=50$) & {h50['Strict_F1']:.2f} & {h50['IoU_50_F1']:.2f} & {h50['Relaxed_F1']:.2f} \\\\")
    lines.append("\\midrule")
    for name, d in report["iaa"]["heldout_test_50_models"].items():
        v1, v2 = d["vs_A1"], d["vs_A2"]
        safe = name.replace("_", "\\_")
        lines.append(
            f"{safe} & {v1['Strict_F1']:.2f} / {v2['Strict_F1']:.2f} & "
            f"{v1['IoU_50_F1']:.2f} / {v2['IoU_50_F1']:.2f} & "
            f"{v1['Relaxed_F1']:.2f} / {v2['Relaxed_F1']:.2f} \\\\"
        )
    lines.append("\\bottomrule")
    lines.append("\\end{tabular}\n")

    # Table B: Degenerate Calibration
    lines.append("% Table: Degenerate Baseline Calibration (N=688)")
    lines.append("\\begin{tabular}{lccc}")
    lines.append("\\toprule")
    lines.append("Baseline / Model & Strict F1 & IoU$\\geq$0.50 F1 & Relaxed F1 \\\\")
    lines.append("\\midrule")
    for name, d in report["degenerate_calibration"].items():
        safe = name.replace("_", "\\_")
        lines.append(f"{safe} & {d['Strict_F1']:.2f} & {d['IoU_50_F1']:.2f} & {d['Relaxed_F1']:.2f} \\\\")
    lines.append("\\bottomrule")
    lines.append("\\end{tabular}\n")

    return "\n".join(lines)


def build_default_system_maps() -> Tuple[Dict[str, str], Dict[str, str], Dict[str, str]]:
    p0_dir = os.path.join(PROJECT_ROOT, "AI", "results", "p0")
    test_systems = {
        "P0.4_PhoBERT_AllSyn": os.path.join(p0_dir, "p0_4_phobert_real_plus_allsyn_predictions.jsonl"),
        "P0.5_PhoBERT_v3Syn": os.path.join(p0_dir, "p0_5_phobert_real_plus_v3syn_predictions.jsonl"),
        "P0.1_PhoBERT_RealOnly": os.path.join(p0_dir, "p0_1_phobert_real_only_predictions.jsonl"),
        "P0.6_XLMR_v3Syn": os.path.join(p0_dir, "p0_6_xlmr_real_plus_v3syn_predictions.jsonl"),
        "P0.3_XLMR_AllSyn": os.path.join(p0_dir, "p0_3_xlmr_real_plus_allsyn_predictions.jsonl"),
        "P0.2_XLMR_RealOnly": os.path.join(p0_dir, "p0_2_xlmr_real_only_predictions.jsonl"),
        "Gemma-4-26B_5shot": os.path.join(PROJECT_ROOT, "AI", "llm", "gemma_26b", "test", "predictions_frozen_test_fs5.jsonl"),
        "Gemma-4-26B_0shot": os.path.join(PROJECT_ROOT, "AI", "llm", "gemma_26b", "test", "predictions_frozen_test.jsonl"),
        "P0.7_Heuristic": os.path.join(p0_dir, "heuristic_frozen_real_only_predictions.jsonl"),
    }
    phobert_ckpts = {
        "P0.4_PhoBERT_AllSyn": os.path.join(PROJECT_ROOT, "AI", "phobert", "base_v2", "semeval_v2", "finetune", "checkpoints_p0_real_plus_allsyn", "best_model"),
        "P0.5_PhoBERT_v3Syn": os.path.join(PROJECT_ROOT, "AI", "phobert", "base_v2", "semeval_v2", "finetune", "checkpoints_p0_real_plus_v3syn", "best_model"),
        "P0.1_PhoBERT_RealOnly": os.path.join(PROJECT_ROOT, "AI", "phobert", "base_v2", "semeval_v2", "finetune", "checkpoints_p0_real_only", "best_model"),
    }
    xlmr_ckpts = {
        "P0.6_XLMR_v3Syn": os.path.join(PROJECT_ROOT, "AI", "xlm_roberta", "base", "semeval_v2", "finetune", "checkpoints_p0_real_plus_v3syn", "best_model"),
        "P0.3_XLMR_AllSyn": os.path.join(PROJECT_ROOT, "AI", "xlm_roberta", "base", "semeval_v2", "finetune", "checkpoints_p0_real_plus_allsyn", "best_model"),
        "P0.2_XLMR_RealOnly": os.path.join(PROJECT_ROOT, "AI", "xlm_roberta", "base", "semeval_v2", "finetune", "checkpoints_p0_real_only", "best_model"),
    }
    return test_systems, phobert_ckpts, xlmr_ckpts


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate paper-readiness diagnostics for RadiNet ASTE")
    parser.add_argument("--frozen_real_dir", type=str, default=DEFAULT_FROZEN_REAL_DIR)
    parser.add_argument("--frozen_allsyn_dir", type=str, default=DEFAULT_FROZEN_ALLSYN_DIR)
    parser.add_argument("--pre_stage0_test", type=str, default=DEFAULT_PRE_STAGE0_TEST)
    parser.add_argument("--audit_dir", type=str, default=DEFAULT_AUDIT_DIR)
    parser.add_argument("--output_dir", type=str, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--run_p0_iaa88", action="store_true", help="Run CPU evaluation of P0 checkpoints + Heuristic on N=88 held-out IAA sentences.")
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)
    test_systems, phobert_ckpts, xlmr_ckpts = build_default_system_maps()

    heldout_info = prepare_heldout_iaa_artifacts(
        frozen_real_dir=args.frozen_real_dir,
        audit_dir=args.audit_dir,
        out_dir=args.output_dir,
    )

    iaa88_dir = os.path.join(args.output_dir, "iaa88_preds")
    iaa88_systems: Dict[str, str] = {}
    if args.run_p0_iaa88:
        iaa88_systems = run_cpu_iaa88_inference(
            heldout_info["heldout_a1_path"], iaa88_dir, phobert_ckpts, xlmr_ckpts
        )
    elif os.path.isdir(iaa88_dir):
        for fn in sorted(os.listdir(iaa88_dir)):
            if fn.endswith("_iaa88.jsonl"):
                iaa88_systems[fn[: -len("_iaa88.jsonl")]] = os.path.join(iaa88_dir, fn)

    frozen_test_file = os.path.join(args.frozen_real_dir, "test_triplets.txt")
    report = {
        "iaa": compute_iaa_diagnostics(heldout_info, test_systems, iaa88_systems),
        "degenerate_calibration": compute_degenerate_baselines_calibration(frozen_test_file, test_systems),
        "opinion_length_buckets": compute_opinion_length_buckets(test_systems),
        "source_length_distributions": compute_source_length_distributions(args.frozen_allsyn_dir),
        "stage0_test_decomposition": compute_stage0_test_decomposition(
            args.pre_stage0_test, args.frozen_real_dir, test_systems
        ),
    }

    json_path = os.path.join(args.output_dir, "paper_diagnostics.json")
    md_path = os.path.join(args.output_dir, "paper_diagnostics.md")
    tex_path = os.path.join(args.output_dir, "paper_diagnostics_tables.tex")

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    md_text = render_markdown_report(report)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_text)
    with open(tex_path, "w", encoding="utf-8") as f:
        f.write(render_latex_tables(report))

    print(md_text)
    print(f"\n✓ Saved diagnostics JSON  -> {json_path}")
    print(f"✓ Saved diagnostics MD    -> {md_path}")
    print(f"✓ Saved diagnostics LaTeX -> {tex_path}")


if __name__ == "__main__":
    main()
