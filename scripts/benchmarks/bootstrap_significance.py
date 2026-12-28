#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/benchmarks/bootstrap_significance.py
--------------------------------------------------------------------------------
Statistical significance testing and multi-seed aggregation for SemEval-V2 ASTE:
  1. 95% Bootstrap Confidence Intervals (B = 10,000 resamples by default) at:
     - Sentence level (N = 688 test sentences)
     - Cluster level grouped by `parent_id` from `provenance_metadata.jsonl`
  2. Paired Bootstrap Significance Test with Koehn (2004) correction:
       p = (1 + #{Delta_b <= 0}) / (B + 1)
     for head-to-head system comparisons (`Real+AllSyn` vs `Real-only`,
     `XLM-R` vs `PhoBERT`, `ViT5/mT5` vs `Encoder`, `Fine-tuned` vs `LLM`, etc.).
  3. Multi-seed `mean +/- std` aggregation across 3-5 seeds exported to
     JSON, Markdown, and LaTeX tables.

Usage examples:
  # Paired comparison & 95% CIs (sentence + cluster level)
  python scripts/benchmarks/bootstrap_significance.py \\
      --system PhoBERT_RealOnly=preds/phobert_real_s42.jsonl \\
      --system PhoBERT_AllSyn=preds/phobert_allsyn_s42.jsonl \\
      --pair PhoBERT_AllSyn PhoBERT_RealOnly \\
      --output_json AI/results/p0_bootstrap.json \\
      --output_md AI/results/p0_bootstrap.md

  # Multi-seed mean ± std table aggregation
  python scripts/benchmarks/bootstrap_significance.py \\
      --group "PhoBERT (Real-only)=p_s42.jsonl,p_s100.jsonl,p_s2026.jsonl" \\
      --group "XLM-R (Real+AllSyn)=x_s42.jsonl,x_s100.jsonl,x_s2026.jsonl" \\
      --output_md AI/results/main_multiseed_table.md \\
      --output_tex AI/results/main_multiseed_table.tex
"""

import argparse
import json
import os
import sys
from collections import defaultdict
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from AI.adapters.semeval_v2_loader import (
    compute_sentence_triplet_counts,
    load_predictions_jsonl,
)

DEFAULT_PROVENANCE_FILE = os.path.join(
    PROJECT_ROOT, "data", "processed", "aste_frozen_real_only", "provenance_metadata.jsonl"
)

METRICS_ORDER = [
    ("Triplet_Strict_Match", "Strict F1"),
    ("Triplet_Relaxed_Overlap", "Relaxed F1"),
    ("Triplet_IoU_50", "IoU>=0.5 F1"),
    ("Aspect_Span", "Aspect F1"),
    ("Opinion_Span", "Opinion F1"),
    ("Macro_Polarity_F1", "Macro-Pol F1"),
    ("NEG_F1", "NEG F1"),
    ("NEU_F1", "NEU F1"),
    ("POS_F1", "POS F1"),
    ("Empty_Rejection_F1", "Empty F1"),
]


def _f1_from_arrays(corr: np.ndarray, pred: np.ndarray, gold: np.ndarray) -> np.ndarray:
    """Compute F1 (%) element-wise from vectorized count arrays."""
    denom = pred + gold
    out = np.zeros_like(denom, dtype=np.float64)
    mask = denom > 0
    out[mask] = (200.0 * corr[mask]) / denom[mask]
    return out


def _scalar_f1(corr: float, pred: float, gold: float) -> float:
    denom = pred + gold
    return (200.0 * corr / denom) if denom > 0 else 0.0


def _parse_key_value_arg(spec: str) -> Tuple[str, str]:
    if "=" in spec:
        name, val = spec.split("=", 1)
        return name.strip(), val.strip()
    base = os.path.splitext(os.path.basename(spec))[0]
    return base, spec.strip()


def load_test_cluster_ids(provenance_path: Optional[str], n_samples: int) -> Optional[List[str]]:
    """Load `parent_id` cluster assignments matching `test` split order in `provenance_metadata.jsonl`."""
    if not provenance_path or not os.path.isfile(provenance_path):
        return None
    test_rows: List[Tuple[int, str]] = []
    with open(provenance_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            if rec.get("split") == "test":
                test_rows.append((int(rec.get("line_idx", len(test_rows))), str(rec.get("parent_id", f"row_{len(test_rows)}"))))
    test_rows.sort(key=lambda x: x[0])
    if len(test_rows) != n_samples:
        return None
    return [pid for _, pid in test_rows]


def extract_sentence_count_matrix(rows: Sequence[Dict[str, Any]]) -> Dict[str, np.ndarray]:
    """Convert per-sentence prediction rows into additive numpy arrays for fast exact bootstrap."""
    n = len(rows)
    keys = [
        "strict_corr", "strict_pred", "strict_gold",
        "relaxed_corr", "iou50_corr",
        "asp_corr", "asp_pred", "asp_gold",
        "opn_corr", "opn_pred", "opn_gold",
        "neg_corr", "neg_pred", "neg_gold",
        "pos_corr", "pos_pred", "pos_gold",
        "neu_corr", "neu_pred", "neu_gold",
        "empty_corr", "empty_pred", "empty_gold",
    ]
    arrays = {k: np.zeros(n, dtype=np.float64) for k in keys}

    for i, row in enumerate(rows):
        golds = [(tuple(t[0]), tuple(t[1]), str(t[2]).upper()) for t in row.get("gold_triplets", [])]
        preds = [(tuple(t[0]), tuple(t[1]), str(t[2]).upper()) for t in row.get("pred_triplets", [])]
        c = compute_sentence_triplet_counts(golds, preds)

        arrays["strict_corr"][i] = c["n_corr_strict"]
        arrays["strict_pred"][i] = c["n_pred_t"]
        arrays["strict_gold"][i] = c["n_gold_t"]
        arrays["relaxed_corr"][i] = c["n_corr_relaxed"]
        arrays["iou50_corr"][i] = c["n_corr_iou50"]

        arrays["asp_corr"][i] = c["n_corr_a"]
        arrays["asp_pred"][i] = c["n_pred_a"]
        arrays["asp_gold"][i] = c["n_gold_a"]

        arrays["opn_corr"][i] = c["n_corr_o"]
        arrays["opn_pred"][i] = c["n_pred_o"]
        arrays["opn_gold"][i] = c["n_gold_o"]

        for pol, prefix in (("NEG", "neg"), ("POS", "pos"), ("NEU", "neu")):
            arrays[f"{prefix}_corr"][i] = c["pol"][pol]["correct"]
            arrays[f"{prefix}_pred"][i] = c["pol"][pol]["pred"]
            arrays[f"{prefix}_gold"][i] = c["pol"][pol]["gold"]

        arrays["empty_corr"][i] = c["empty_correct"]
        arrays["empty_pred"][i] = c["empty_pred"]
        arrays["empty_gold"][i] = c["empty_gold"]

    return arrays


def verify_alignment(rows_by_name: Dict[str, List[Dict[str, Any]]]) -> int:
    """Ensure all prediction files align 1:1 on sample count and ID/sentence order."""
    names = list(rows_by_name.keys())
    if not names:
        return 0
    ref_name = names[0]
    ref_rows = rows_by_name[ref_name]
    n = len(ref_rows)
    for name in names[1:]:
        cur = rows_by_name[name]
        if len(cur) != n:
            raise ValueError(f"Sample count mismatch: '{ref_name}' has {n} rows, '{name}' has {len(cur)}")
        for idx, (r0, r1) in enumerate(zip(ref_rows, cur)):
            id0, id1 = r0.get("id"), r1.get("id")
            if id0 != id1:
                raise ValueError(f"ID mismatch at row {idx}: '{ref_name}'={id0!r} vs '{name}'={id1!r}")
            s0, s1 = r0.get("sentence", ""), r1.get("sentence", "")
            if s0 and s1 and s0 != s1:
                raise ValueError(f"Sentence mismatch at row {idx} ({id0}): '{ref_name}' != '{name}'")
    return n


def aggregate_by_clusters(
    arrays: Dict[str, np.ndarray], cluster_ids: Sequence[str]
) -> Dict[str, np.ndarray]:
    """Sum sentence-level counts into cluster-level arrays keyed by `parent_id`."""
    groups: Dict[str, List[int]] = defaultdict(list)
    for idx, cid in enumerate(cluster_ids):
        groups[cid].append(idx)
    ordered_keys = sorted(groups.keys())
    c_count = len(ordered_keys)
    out = {k: np.zeros(c_count, dtype=np.float64) for k in arrays}
    for c_idx, cid in enumerate(ordered_keys):
        member_idx = groups[cid]
        for k, arr in arrays.items():
            out[k][c_idx] = float(arr[member_idx].sum())
    return out


def compute_metrics_from_totals(totals: Dict[str, np.ndarray]) -> Dict[str, np.ndarray]:
    """Given summed count arrays across bootstrap replicates `(B,)`, return F1 arrays `(B,)`."""
    neg_f1 = _f1_from_arrays(totals["neg_corr"], totals["neg_pred"], totals["neg_gold"])
    pos_f1 = _f1_from_arrays(totals["pos_corr"], totals["pos_pred"], totals["pos_gold"])
    neu_f1 = _f1_from_arrays(totals["neu_corr"], totals["neu_pred"], totals["neu_gold"])
    return {
        "Triplet_Strict_Match": _f1_from_arrays(totals["strict_corr"], totals["strict_pred"], totals["strict_gold"]),
        "Triplet_Relaxed_Overlap": _f1_from_arrays(totals["relaxed_corr"], totals["strict_pred"], totals["strict_gold"]),
        "Triplet_IoU_50": _f1_from_arrays(totals["iou50_corr"], totals["strict_pred"], totals["strict_gold"]),
        "Aspect_Span": _f1_from_arrays(totals["asp_corr"], totals["asp_pred"], totals["asp_gold"]),
        "Opinion_Span": _f1_from_arrays(totals["opn_corr"], totals["opn_pred"], totals["opn_gold"]),
        "NEG_F1": neg_f1,
        "NEU_F1": neu_f1,
        "POS_F1": pos_f1,
        "Macro_Polarity_F1": (neg_f1 + pos_f1 + neu_f1) / 3.0,
        "Empty_Rejection_F1": _f1_from_arrays(totals["empty_corr"], totals["empty_pred"], totals["empty_gold"]),
    }


def compute_point_metrics(arrays: Dict[str, np.ndarray]) -> Dict[str, float]:
    totals = {k: np.array([arr.sum()], dtype=np.float64) for k, arr in arrays.items()}
    res = compute_metrics_from_totals(totals)
    return {m: round(float(v[0]), 2) for m, v in res.items()}


def bootstrap_metrics_distribution(
    arrays: Dict[str, np.ndarray],
    draw_indices: np.ndarray,
    chunk_size: int = 2000,
) -> Dict[str, np.ndarray]:
    """Evaluate all metrics across pre-drawn bootstrap index matrix `(B, M)` in chunks."""
    n_boot = draw_indices.shape[0]
    metric_names = [m for m, _ in METRICS_ORDER]
    out = {m: np.zeros(n_boot, dtype=np.float64) for m in metric_names}

    for start in range(0, n_boot, chunk_size):
        end = min(n_boot, start + chunk_size)
        idx_chunk = draw_indices[start:end]
        totals = {k: arr[idx_chunk].sum(axis=1) for k, arr in arrays.items()}
        chunk_metrics = compute_metrics_from_totals(totals)
        for m in metric_names:
            out[m][start:end] = chunk_metrics[m]
    return out


def summarize_ci(
    point: Dict[str, float],
    dist: Dict[str, np.ndarray],
    ci_level: float = 0.95,
) -> Dict[str, Dict[str, float]]:
    alpha = (1.0 - ci_level) * 100.0 / 2.0
    summary: Dict[str, Dict[str, float]] = {}
    for m, _ in METRICS_ORDER:
        vals = dist[m]
        lo = float(np.percentile(vals, alpha))
        hi = float(np.percentile(vals, 100.0 - alpha))
        summary[m] = {
            "point": point[m],
            "mean": round(float(vals.mean()), 2),
            "std": round(float(vals.std(ddof=1)), 2),
            "ci_low": round(lo, 2),
            "ci_high": round(hi, 2),
        }
    return summary


def paired_koehn_test(
    point_a: Dict[str, float],
    point_b: Dict[str, float],
    dist_a: Dict[str, np.ndarray],
    dist_b: Dict[str, np.ndarray],
    ci_level: float = 0.95,
) -> Dict[str, Dict[str, Any]]:
    """Compute paired bootstrap test with Koehn (2004) correction: p = (1 + #{Delta_b <= 0}) / (B + 1)."""
    alpha = (1.0 - ci_level) * 100.0 / 2.0
    out: Dict[str, Dict[str, Any]] = {}
    for m, _ in METRICS_ORDER:
        deltas = dist_a[m] - dist_b[m]
        b_cnt = len(deltas)
        n_le_zero = int(np.sum(deltas <= 0.0))
        n_ge_zero = int(np.sum(deltas >= 0.0))
        p_a_gt_b = (1.0 + n_le_zero) / (b_cnt + 1.0)
        p_b_gt_a = (1.0 + n_ge_zero) / (b_cnt + 1.0)
        p_two_sided = min(1.0, 2.0 * min(p_a_gt_b, p_b_gt_a))
        obs_delta = point_a[m] - point_b[m]
        out[m] = {
            "a_score": point_a[m],
            "b_score": point_b[m],
            "delta": round(obs_delta, 2),
            "delta_ci_low": round(float(np.percentile(deltas, alpha)), 2),
            "delta_ci_high": round(float(np.percentile(deltas, 100.0 - alpha)), 2),
            "p_koehn_a_gt_b": round(p_a_gt_b, 6),
            "p_koehn_b_gt_a": round(p_b_gt_a, 6),
            "p_two_sided": round(p_two_sided, 6),
            "significant_0_05": bool(p_two_sided < 0.05),
            "significant_0_01": bool(p_two_sided < 0.01),
        }
    return out


def aggregate_multi_seed_groups(groups: Dict[str, List[str]]) -> Dict[str, Dict[str, Any]]:
    """Aggregate multiple seed prediction files per model into mean +/- std statistics."""
    results: Dict[str, Dict[str, Any]] = {}
    for group_name, paths in groups.items():
        seed_metrics: List[Dict[str, float]] = []
        for p in paths:
            rows = load_predictions_jsonl(p)
            arrays = extract_sentence_count_matrix(rows)
            seed_metrics.append(compute_point_metrics(arrays))

        stats: Dict[str, Dict[str, Any]] = {}
        for m, _ in METRICS_ORDER:
            vals = np.array([sm[m] for sm in seed_metrics], dtype=np.float64)
            std = float(vals.std(ddof=1)) if len(vals) > 1 else 0.0
            stats[m] = {
                "mean": round(float(vals.mean()), 2),
                "std": round(std, 2),
                "values": [round(float(v), 2) for v in vals],
            }
        results[group_name] = {
            "n_seeds": len(paths),
            "files": paths,
            "metrics": stats,
        }
    return results


def render_markdown_report(report: Dict[str, Any]) -> str:
    lines: List[str] = ["# Bootstrap Confidence Intervals & Significance Report", ""]
    meta = report["meta"]
    lines.append(
        f"- **Bootstrap resamples ($B$):** `{meta['n_bootstrap']}` | "
        f"**CI level:** `{int(meta['ci_level'] * 100)}%` | "
        f"**Seed:** `{meta['seed']}`"
    )
    lines.append("")

    for level_key, level_title in (
        ("sentence_level", "Sentence-Level 95% Bootstrap CI"),
        ("cluster_level", "Cluster-Level (`parent_id`) 95% Bootstrap CI"),
    ):
        lvl = report.get(level_key)
        if not lvl:
            continue
        lines.append(f"## {level_title} (`N = {lvl['n_units']}`)")
        lines.append("")
        lines.append("| System | Strict F1 (95% CI) | Relaxed F1 (95% CI) | IoU>=0.5 F1 (95% CI) | Aspect F1 | Opinion F1 | POS F1 | Empty F1 |")
        lines.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
        for sys_name, sm in lvl["systems"].items():
            def _fmt(k: str) -> str:
                d = sm[k]
                return f"**{d['point']:.2f}** [{d['ci_low']:.2f}, {d['ci_high']:.2f}]"
            lines.append(
                f"| {sys_name} | {_fmt('Triplet_Strict_Match')} | {_fmt('Triplet_Relaxed_Overlap')} | "
                f"{_fmt('Triplet_IoU_50')} | {sm['Aspect_Span']['point']:.2f} | {sm['Opinion_Span']['point']:.2f} | "
                f"{sm['POS_F1']['point']:.2f} | {sm['Empty_Rejection_F1']['point']:.2f} |"
            )
        lines.append("")

        if lvl.get("paired_tests"):
            lines.append(f"### Paired Bootstrap Significance ({level_title})")
            lines.append("")
            lines.append("| Comparison (A vs B) | Metric | $\\Delta$ (A - B) | 95% CI of $\\Delta$ | $p_{\\text{Koehn}}(A > B)$ | $p_{\\text{two-sided}}$ |")
            lines.append("| :--- | :--- | :---: | :---: | :---: | :---: |")
            for comp_name, comp_res in lvl["paired_tests"].items():
                for m_key in ("Triplet_Strict_Match", "Triplet_Relaxed_Overlap", "Triplet_IoU_50", "POS_F1"):
                    d = comp_res[m_key]
                    lines.append(
                        f"| {comp_name} | {m_key} | {d['delta']:+.2f} | "
                        f"[{d['delta_ci_low']:+.2f}, {d['delta_ci_high']:+.2f}] | "
                        f"{d['p_koehn_a_gt_b']:.4f} | {d['p_two_sided']:.4f} |"
                    )
            lines.append("")

    if report.get("multi_seed_groups"):
        lines.append("## Multi-Seed Summary (`mean ± std`)")
        lines.append("")
        lines.append("| Model / Config | Seeds | Strict F1 | Relaxed F1 | IoU>=0.5 F1 | Aspect F1 | Opinion F1 | NEG F1 | NEU F1 | POS F1 | Empty F1 |")
        lines.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
        for gname, gd in report["multi_seed_groups"].items():
            ms = gd["metrics"]
            def _ms(k: str) -> str:
                return f"{ms[k]['mean']:.2f} ± {ms[k]['std']:.2f}"
            lines.append(
                f"| {gname} | {gd['n_seeds']} | {_ms('Triplet_Strict_Match')} | {_ms('Triplet_Relaxed_Overlap')} | "
                f"{_ms('Triplet_IoU_50')} | {_ms('Aspect_Span')} | {_ms('Opinion_Span')} | "
                f"{_ms('NEG_F1')} | {_ms('NEU_F1')} | {_ms('POS_F1')} | {_ms('Empty_Rejection_F1')} |"
            )
        lines.append("")

    return "\n".join(lines)


def render_latex_table(report: Dict[str, Any]) -> str:
    """Render LaTeX `tabular` rows for multi-seed summary or single-seed CI systems."""
    lines: List[str] = [
        "% Auto-generated by scripts/benchmarks/bootstrap_significance.py",
        r"\begin{tabular}{lccccccc}",
        r"\toprule",
    ]
    if report.get("multi_seed_groups"):
        lines.append(r"Model / Setup & Strict F1 & Relaxed F1 & IoU$\ge$0.5 & Aspect F1 & Opinion F1 & POS F1 & Empty F1 \\")
        lines.append(r"\midrule")
        for gname, gd in report["multi_seed_groups"].items():
            ms = gd["metrics"]
            def _lx(k: str) -> str:
                return f"${ms[k]['mean']:.2f} \\pm {ms[k]['std']:.2f}$"
            safe_name = gname.replace("_", r"\_")
            lines.append(
                f"{safe_name} & {_lx('Triplet_Strict_Match')} & {_lx('Triplet_Relaxed_Overlap')} & "
                f"{_lx('Triplet_IoU_50')} & {_lx('Aspect_Span')} & {_lx('Opinion_Span')} & "
                f"{_lx('POS_F1')} & {_lx('Empty_Rejection_F1')} \\\\"
            )
    elif report.get("sentence_level", {}).get("systems"):
        lines.append(r"System & Strict F1 (95\% CI) & Relaxed F1 & IoU$\ge$0.5 & Aspect F1 & Opinion F1 & POS F1 & Empty F1 \\")
        lines.append(r"\midrule")
        for sname, sm in report["sentence_level"]["systems"].items():
            safe_name = sname.replace("_", r"\_")
            st = sm["Triplet_Strict_Match"]
            lines.append(
                f"{safe_name} & {st['point']:.2f} [{st['ci_low']:.2f}, {st['ci_high']:.2f}] & "
                f"{sm['Triplet_Relaxed_Overlap']['point']:.2f} & {sm['Triplet_IoU_50']['point']:.2f} & "
                f"{sm['Aspect_Span']['point']:.2f} & {sm['Opinion_Span']['point']:.2f} & "
                f"{sm['POS_F1']['point']:.2f} & {sm['Empty_Rejection_F1']['point']:.2f} \\\\"
            )
    lines.extend([r"\bottomrule", r"\end{tabular}"])
    return "\n".join(lines) + "\n"


def run_bootstrap_analysis(
    systems: Dict[str, str],
    pairs: Sequence[Tuple[str, str]],
    groups: Dict[str, List[str]],
    provenance_path: Optional[str] = DEFAULT_PROVENANCE_FILE,
    n_bootstrap: int = 10000,
    ci_level: float = 0.95,
    seed: int = 42,
    cluster_mode: str = "both",
) -> Dict[str, Any]:
    rng = np.random.default_rng(seed)

    rows_by_name = {name: load_predictions_jsonl(path) for name, path in systems.items()}
    n_samples = verify_alignment(rows_by_name) if rows_by_name else 0

    for a, b in pairs:
        if a not in rows_by_name:
            raise KeyError(f"Pair system '{a}' not found in --system entries")
        if b not in rows_by_name:
            raise KeyError(f"Pair system '{b}' not found in --system entries")

    arrays_by_name = {name: extract_sentence_count_matrix(rows) for name, rows in rows_by_name.items()}
    points_by_name = {name: compute_point_metrics(arrs) for name, arrs in arrays_by_name.items()}

    report: Dict[str, Any] = {
        "meta": {
            "n_bootstrap": n_bootstrap,
            "ci_level": ci_level,
            "seed": seed,
            "cluster_mode": cluster_mode,
            "provenance_path": provenance_path if provenance_path and os.path.isfile(provenance_path) else None,
        },
        "sentence_level": None,
        "cluster_level": None,
        "multi_seed_groups": aggregate_multi_seed_groups(groups) if groups else {},
    }

    if rows_by_name and cluster_mode in ("both", "sentence"):
        draw_sent = rng.integers(0, n_samples, size=(n_bootstrap, n_samples))
        sent_dists = {name: bootstrap_metrics_distribution(arrs, draw_sent) for name, arrs in arrays_by_name.items()}
        sent_cis = {name: summarize_ci(points_by_name[name], sent_dists[name], ci_level) for name in rows_by_name}
        sent_pairs = {
            f"{a} vs {b}": paired_koehn_test(
                points_by_name[a], points_by_name[b], sent_dists[a], sent_dists[b], ci_level
            )
            for a, b in pairs
        }
        report["sentence_level"] = {
            "n_units": n_samples,
            "systems": sent_cis,
            "paired_tests": sent_pairs,
        }

    cluster_ids = load_test_cluster_ids(provenance_path, n_samples) if rows_by_name else None
    if rows_by_name and cluster_ids and cluster_mode in ("both", "cluster"):
        c_arrays_by_name = {name: aggregate_by_clusters(arrs, cluster_ids) for name, arrs in arrays_by_name.items()}
        n_clusters = len(next(iter(c_arrays_by_name.values()))["strict_corr"])
        draw_clust = rng.integers(0, n_clusters, size=(n_bootstrap, n_clusters))
        clust_dists = {
            name: bootstrap_metrics_distribution(arrs, draw_clust) for name, arrs in c_arrays_by_name.items()
        }
        clust_cis = {name: summarize_ci(points_by_name[name], clust_dists[name], ci_level) for name in rows_by_name}
        clust_pairs = {
            f"{a} vs {b}": paired_koehn_test(
                points_by_name[a], points_by_name[b], clust_dists[a], clust_dists[b], ci_level
            )
            for a, b in pairs
        }
        report["cluster_level"] = {
            "n_units": n_clusters,
            "systems": clust_cis,
            "paired_tests": clust_pairs,
        }

    return report


def main() -> None:
    parser = argparse.ArgumentParser(
        description="95% Bootstrap CI, Koehn (2004) Paired Bootstrap Significance Test, and Multi-Seed Aggregation."
    )
    parser.add_argument(
        "--system",
        action="append",
        default=[],
        help="Named predictions JSONL in `Name=path/to/predictions.jsonl` format (repeatable).",
    )
    parser.add_argument(
        "--pair",
        nargs=2,
        action="append",
        default=[],
        metavar=("SYSTEM_A", "SYSTEM_B"),
        help="Paired significance comparison testing A vs B (repeatable).",
    )
    parser.add_argument(
        "--group",
        action="append",
        default=[],
        help="Multi-seed group in `ModelName=seed1.jsonl,seed2.jsonl,...` format (repeatable).",
    )
    parser.add_argument(
        "--provenance",
        type=str,
        default=DEFAULT_PROVENANCE_FILE,
        help="Path to provenance_metadata.jsonl for parent_id cluster bootstrap.",
    )
    parser.add_argument("--n_bootstrap", type=int, default=10000)
    parser.add_argument("--ci_level", type=float, default=0.95)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--cluster_mode",
        type=str,
        choices=["both", "sentence", "cluster"],
        default="both",
    )
    parser.add_argument("--output_json", type=str, default=None)
    parser.add_argument("--output_md", type=str, default=None)
    parser.add_argument("--output_tex", type=str, default=None)
    args = parser.parse_args()

    systems: Dict[str, str] = {}
    for spec in args.system:
        name, path = _parse_key_value_arg(spec)
        systems[name] = path

    groups: Dict[str, List[str]] = {}
    for spec in args.group:
        name, raw_paths = _parse_key_value_arg(spec)
        groups[name] = [p.strip() for p in raw_paths.split(",") if p.strip()]

    if not systems and not groups:
        parser.error("Provide at least one --system or --group argument.")

    pairs = [(a, b) for a, b in args.pair]
    report = run_bootstrap_analysis(
        systems=systems,
        pairs=pairs,
        groups=groups,
        provenance_path=args.provenance,
        n_bootstrap=args.n_bootstrap,
        ci_level=args.ci_level,
        seed=args.seed,
        cluster_mode=args.cluster_mode,
    )

    md_text = render_markdown_report(report)
    print(md_text)

    if args.output_json:
        os.makedirs(os.path.dirname(os.path.abspath(args.output_json)), exist_ok=True)
        with open(args.output_json, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        print(f"Saved JSON -> {args.output_json}")

    if args.output_md:
        os.makedirs(os.path.dirname(os.path.abspath(args.output_md)), exist_ok=True)
        with open(args.output_md, "w", encoding="utf-8") as f:
            f.write(md_text + "\n")
        print(f"Saved Markdown -> {args.output_md}")

    if args.output_tex:
        tex_text = render_latex_table(report)
        os.makedirs(os.path.dirname(os.path.abspath(args.output_tex)), exist_ok=True)
        with open(args.output_tex, "w", encoding="utf-8") as f:
            f.write(tex_text)
        print(f"Saved LaTeX -> {args.output_tex}")


if __name__ == "__main__":
    main()
