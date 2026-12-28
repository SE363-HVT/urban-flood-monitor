#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/benchmarks/evaluate_ensemble_phobert_bartpho.py
--------------------------------------------------------------------------------
CPU-only Ensemble Evaluator combining PhoBERT-base-v2 + BARTpho-syllable
predictions directly from SemEval-V2 `.txt` files (Task H-A2, Advisor Priority #3).

Implements 2 ensemble strategies, strictly tuned on `dev=688` (ZERO test leakage)
and evaluated once on `test=688`:
  1. `iou_voting_intersection`:
       Optimal 1-to-1 IoU matching between PhoBERT and BARTpho predictions;
       retains consensus triplets with tuned IoU threshold, polarity tie-breaker,
       and span boundary selector.
  2. `union_confidence_rerank`:
       Merges agreeing pairs into boosted consensus candidates + keeps high-confidence
       solo candidates scored using dev-calibrated per-polarity precision priors
       (plus optional per-triplet confidence scores if present) with within-sentence
       IoU-NMS deduplication and dev-tuned acceptance threshold.

Outputs standardized RadiNet v2.0 Clean artifacts:
  - <output_prefix>_metrics.json  (winning ensemble full v2 metrics + strategy comparison + dev tuning)
  - <output_prefix>_test_pred.txt (exact 688 SemEval-V2 lines)
  - <output_prefix>_predictions.jsonl (standardized JSONL for bootstrap & E1-E6 analysis)
"""

import argparse
import json
import os
import sys
import time
from typing import Any, Dict, List, Optional, Sequence, Tuple

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from AI.adapters.semeval_v2_loader import (
    _hungarian_max_weight,
    _scipy_linear_sum_assignment,
    _span_iou,
    compute_semeval_v2_metrics,
    load_semeval_v2_items,
    resolve_predictions_jsonl_path,
    resolve_semeval_txt_path,
    save_predictions_jsonl,
    save_semeval_v2_predictions_txt,
)

Triplet = Tuple[Tuple[int, ...], Tuple[int, ...], str]


def _match_two_systems_sentence(
    preds_a: Sequence[Triplet],
    preds_b: Sequence[Triplet],
    min_iou: float = 0.5,
) -> List[Tuple[int, int, float]]:
    """Optimal 1-to-1 bipartite matching between two systems' triplets ignoring polarity."""
    if not preds_a or not preds_b:
        return []
    n_a, n_b = len(preds_a), len(preds_b)
    weights = [[0.0] * n_b for _ in range(n_a)]
    has_edge = False
    for i, (aa, oa, pa) in enumerate(preds_a):
        for j, (ab, ob, pb) in enumerate(preds_b):
            iou_a = _span_iou(aa, ab)
            iou_o = _span_iou(oa, ob)
            if iou_a < min_iou or iou_o < min_iou:
                continue
            pol_bonus = 0.05 if pa == pb else 0.0
            weights[i][j] = 1000.0 + 0.5 * (iou_a + iou_o) + pol_bonus
            has_edge = True
    if not has_edge:
        return []

    if _scipy_linear_sum_assignment is not None:
        r_ind, c_ind = _scipy_linear_sum_assignment([[-w for w in row] for row in weights])
        raw_pairs = [(int(r), int(c)) for r, c in zip(r_ind, c_ind) if weights[r][c] > 0.0]
    else:
        raw_pairs = [(int(r), int(c)) for r, c in _hungarian_max_weight(weights) if weights[r][c] > 0.0]

    matched: List[Tuple[int, int, float]] = []
    for i, j in raw_pairs:
        aa, oa, _ = preds_a[i]
        ab, ob, _ = preds_b[j]
        avg_iou = 0.5 * (_span_iou(aa, ab) + _span_iou(oa, ob))
        matched.append((i, j, avg_iou))
    return matched


def _select_spans(
    ta: Triplet,
    tb: Triplet,
    span_selector: str,
) -> Tuple[Tuple[int, ...], Tuple[int, ...]]:
    aa, oa, _ = ta
    ab, ob, _ = tb
    if span_selector == "phobert":
        return aa, oa
    if span_selector == "bartpho":
        return ab, ob
    if span_selector == "shorter_opinion":
        # Prefer shorter opinion span (aligned with v2.3-final Anti-Greedy guideline)
        chosen_a = aa if len(aa) <= len(ab) else ab
        chosen_o = oa if len(oa) <= len(ob) else ob
        return chosen_a, chosen_o
    if span_selector == "phobert_asp_bartpho_op":
        return aa, ob
    return aa, oa


def apply_iou_voting_intersection(
    phobert_preds: Sequence[Sequence[Triplet]],
    bartpho_preds: Sequence[Sequence[Triplet]],
    min_iou: float = 0.5,
    pol_tiebreak: str = "drop",
    span_selector: str = "phobert",
) -> List[List[Triplet]]:
    """Strategy 1: Keep triplets agreed upon by both models under IoU >= min_iou."""
    out: List[List[Triplet]] = []
    for p_list, b_list in zip(phobert_preds, bartpho_preds):
        matches = _match_two_systems_sentence(p_list, b_list, min_iou=min_iou)
        sent_out: List[Triplet] = []
        seen = set()
        for i, j, _ in matches:
            ta, tb = p_list[i], b_list[j]
            if ta[2] == tb[2]:
                pol = ta[2]
            elif pol_tiebreak == "phobert":
                pol = ta[2]
            elif pol_tiebreak == "bartpho":
                pol = tb[2]
            else:
                continue
            asp, opn = _select_spans(ta, tb, span_selector)
            key = (asp, opn, pol)
            if key not in seen:
                seen.add(key)
                sent_out.append(key)
        out.append(sent_out)
    return out


def estimate_dev_polarity_priors(
    gold: Sequence[Sequence[Triplet]],
    preds: Sequence[Sequence[Triplet]],
) -> Dict[str, float]:
    """Calibrate per-polarity precision reliability priors strictly on `dev=688`."""
    m = compute_semeval_v2_metrics([list(g) for g in gold], [list(p) for p in preds])
    overall = max(0.05, m["Triplet_IoU_50"]["Precision"] / 100.0)
    priors: Dict[str, float] = {}
    for pol in ("NEG", "POS", "NEU"):
        ps = m["Polarity_Per_Class"][pol]
        if ps["Predicted"] >= 5:
            priors[pol] = max(0.05, ps["Precision"] / 100.0)
        else:
            priors[pol] = overall
    return priors


def apply_union_confidence_rerank(
    phobert_preds: Sequence[Sequence[Triplet]],
    bartpho_preds: Sequence[Sequence[Triplet]],
    priors_p: Dict[str, float],
    priors_b: Dict[str, float],
    w_p: float = 1.0,
    w_b: float = 1.0,
    w_agree: float = 0.6,
    tau_merge: float = 0.5,
    threshold: float = 0.5,
    span_selector: str = "phobert",
    nms_iou: float = 0.5,
    long_op_penalty: float = 0.0,
    long_op_cutoff: int = 8,
) -> List[List[Triplet]]:
    """Strategy 2: Union + dev-calibrated confidence re-ranking with IoU-NMS deduplication."""
    out: List[List[Triplet]] = []
    for p_list, b_list in zip(phobert_preds, bartpho_preds):
        matches = _match_two_systems_sentence(p_list, b_list, min_iou=tau_merge)
        matched_p = {i for i, _, _ in matches}
        matched_b = {j for _, j, _ in matches}

        candidates: List[Tuple[float, Triplet]] = []

        # 1) Consensus candidates (both models predicted overlapping spans)
        for i, j, avg_iou in matches:
            ta, tb = p_list[i], b_list[j]
            cp = priors_p.get(ta[2], 0.5)
            cb = priors_b.get(tb[2], 0.5)
            if ta[2] == tb[2]:
                pol = ta[2]
                score = w_p * cp + w_b * cb + w_agree * avg_iou
            else:
                pol = ta[2] if (w_p * cp >= w_b * cb) else tb[2]
                score = max(w_p * cp, w_b * cb) + 0.5 * w_agree * avg_iou
            asp, opn = _select_spans(ta, tb, span_selector)
            if long_op_penalty > 0.0 and len(opn) > long_op_cutoff:
                score -= long_op_penalty * (len(opn) - long_op_cutoff)
            candidates.append((score, (asp, opn, pol)))

        # 2) Solo PhoBERT candidates
        for i, ta in enumerate(p_list):
            if i in matched_p:
                continue
            score = w_p * priors_p.get(ta[2], 0.5)
            if long_op_penalty > 0.0 and len(ta[1]) > long_op_cutoff:
                score -= long_op_penalty * (len(ta[1]) - long_op_cutoff)
            candidates.append((score, ta))

        # 3) Solo BARTpho candidates
        for j, tb in enumerate(b_list):
            if j in matched_b:
                continue
            score = w_b * priors_b.get(tb[2], 0.5)
            if long_op_penalty > 0.0 and len(tb[1]) > long_op_cutoff:
                score -= long_op_penalty * (len(tb[1]) - long_op_cutoff)
            candidates.append((score, tb))

        # Filter by threshold & apply greedy IoU-NMS
        candidates.sort(key=lambda x: x[0], reverse=True)
        kept: List[Triplet] = []
        for score, trip in candidates:
            if score < threshold:
                continue
            dup = False
            for k_trip in kept:
                if _span_iou(trip[0], k_trip[0]) >= nms_iou and _span_iou(trip[1], k_trip[1]) >= nms_iou:
                    dup = True
                    break
            if not dup:
                kept.append(trip)
        out.append(kept)
    return out


def _score_key(m: Dict[str, Any]) -> Tuple[float, float, float]:
    return (
        m["Triplet_Strict_Match"]["F1"],
        m["Triplet_IoU_50"]["F1"],
        m["Macro_Polarity_F1"],
    )


def tune_and_evaluate_ensemble(
    dev_gold_path: str,
    test_gold_path: str,
    phobert_dev_pred_path: str,
    bartpho_dev_pred_path: str,
    phobert_test_pred_path: str,
    bartpho_test_pred_path: str,
    output_report: str,
    save_semeval_txt: Optional[str] = "AUTO",
    save_predictions: Optional[str] = "AUTO",
    save_all_strategies: bool = True,
) -> Dict[str, Any]:
    t0 = time.time()

    dev_gold_items = load_semeval_v2_items(dev_gold_path)
    test_gold_items = load_semeval_v2_items(test_gold_path)
    p_dev_items = load_semeval_v2_items(phobert_dev_pred_path)
    b_dev_items = load_semeval_v2_items(bartpho_dev_pred_path)
    p_test_items = load_semeval_v2_items(phobert_test_pred_path)
    b_test_items = load_semeval_v2_items(bartpho_test_pred_path)

    for label, got, expected in [
        ("phobert_dev", len(p_dev_items), len(dev_gold_items)),
        ("bartpho_dev", len(b_dev_items), len(dev_gold_items)),
        ("phobert_test", len(p_test_items), len(test_gold_items)),
        ("bartpho_test", len(b_test_items), len(test_gold_items)),
    ]:
        if got != expected:
            raise ValueError(f"Line count mismatch for {label}: got {got}, expected {expected}")

    dev_gold = [it["semeval_triplets"] for it in dev_gold_items]
    test_gold = [it["semeval_triplets"] for it in test_gold_items]
    p_dev = [it["semeval_triplets"] for it in p_dev_items]
    b_dev = [it["semeval_triplets"] for it in b_dev_items]
    p_test = [it["semeval_triplets"] for it in p_test_items]
    b_test = [it["semeval_triplets"] for it in b_test_items]

    # Single-model baselines on dev & test
    single_dev = {
        "phobert": compute_semeval_v2_metrics(dev_gold, p_dev),
        "bartpho": compute_semeval_v2_metrics(dev_gold, b_dev),
    }
    single_test = {
        "phobert": compute_semeval_v2_metrics(test_gold, p_test),
        "bartpho": compute_semeval_v2_metrics(test_gold, b_test),
    }

    # --- Strategy 1: IoU >= 0.5 Voting / Intersection (tuned strictly on dev=688) ---
    best_s1_cfg: Dict[str, Any] = {}
    best_s1_dev_m: Optional[Dict[str, Any]] = None
    for min_iou in (0.50, 0.65, 0.80, 1.00):
        for pol_tb in ("drop", "phobert", "bartpho"):
            for span_sel in ("phobert", "bartpho", "shorter_opinion", "phobert_asp_bartpho_op"):
                cand = apply_iou_voting_intersection(
                    p_dev, b_dev, min_iou=min_iou, pol_tiebreak=pol_tb, span_selector=span_sel
                )
                m = compute_semeval_v2_metrics(dev_gold, cand)
                if best_s1_dev_m is None or _score_key(m) > _score_key(best_s1_dev_m):
                    best_s1_dev_m = m
                    best_s1_cfg = {
                        "min_iou": min_iou,
                        "pol_tiebreak": pol_tb,
                        "span_selector": span_sel,
                    }

    s1_test_preds = apply_iou_voting_intersection(p_test, b_test, **best_s1_cfg)
    s1_test_m = compute_semeval_v2_metrics(test_gold, s1_test_preds)

    # --- Strategy 2: Union-Confidence Re-ranking (tuned strictly on dev=688) ---
    priors_p = estimate_dev_polarity_priors(dev_gold, p_dev)
    priors_b = estimate_dev_polarity_priors(dev_gold, b_dev)
    unit_priors = {"NEG": 0.5, "POS": 0.5, "NEU": 0.5}

    best_s2_cfg: Dict[str, Any] = {}
    best_s2_dev_m: Optional[Dict[str, Any]] = None

    for prior_mode, (pr_p, pr_b) in [("dev_pol_precision", (priors_p, priors_b)), ("uniform", (unit_priors, unit_priors))]:
        for w_p, w_b in [(1.0, 1.0), (1.2, 0.8), (0.8, 1.2), (1.4, 0.6), (0.6, 1.4)]:
            for w_agree in (0.4, 0.8):
                for span_sel in ("phobert", "bartpho", "shorter_opinion", "phobert_asp_bartpho_op"):
                    for long_pen in (0.0, 0.03):
                        for thr in (0.20, 0.35, 0.50, 0.65, 0.80, 0.95):
                            cand = apply_union_confidence_rerank(
                                p_dev,
                                b_dev,
                                priors_p=pr_p,
                                priors_b=pr_b,
                                w_p=w_p,
                                w_b=w_b,
                                w_agree=w_agree,
                                tau_merge=0.5,
                                threshold=thr,
                                span_selector=span_sel,
                                nms_iou=0.5,
                                long_op_penalty=long_pen,
                            )
                            m = compute_semeval_v2_metrics(dev_gold, cand)
                            if best_s2_dev_m is None or _score_key(m) > _score_key(best_s2_dev_m):
                                best_s2_dev_m = m
                                best_s2_cfg = {
                                    "prior_mode": prior_mode,
                                    "w_p": w_p,
                                    "w_b": w_b,
                                    "w_agree": w_agree,
                                    "tau_merge": 0.5,
                                    "threshold": thr,
                                    "span_selector": span_sel,
                                    "nms_iou": 0.5,
                                    "long_op_penalty": long_pen,
                                }

    chosen_pr_p = priors_p if best_s2_cfg["prior_mode"] == "dev_pol_precision" else unit_priors
    chosen_pr_b = priors_b if best_s2_cfg["prior_mode"] == "dev_pol_precision" else unit_priors
    s2_apply_kwargs = {k: v for k, v in best_s2_cfg.items() if k != "prior_mode"}
    s2_test_preds = apply_union_confidence_rerank(
        p_test, b_test, priors_p=chosen_pr_p, priors_b=chosen_pr_b, **s2_apply_kwargs
    )
    s2_test_m = compute_semeval_v2_metrics(test_gold, s2_test_preds)

    # Select winning strategy strictly by DEV score (no test leakage!)
    assert best_s1_dev_m is not None and best_s2_dev_m is not None
    if _score_key(best_s2_dev_m) >= _score_key(best_s1_dev_m):
        winner_name = "union_confidence_rerank"
        winner_cfg = best_s2_cfg
        winner_dev_m = best_s2_dev_m
        winner_test_m = s2_test_m
        winner_test_preds = s2_test_preds
    else:
        winner_name = "iou_voting_intersection"
        winner_cfg = best_s1_cfg
        winner_dev_m = best_s1_dev_m
        winner_test_m = s1_test_m
        winner_test_preds = s1_test_preds

    elapsed_sec = round(time.time() - t0, 2)
    report: Dict[str, Any] = dict(winner_test_m)
    report["model_name"] = f"Ensemble PhoBERT-base-v2 + BARTpho-syllable ({winner_name})"
    report["format"] = "semeval_v2"
    report["seed"] = 42
    report["train_time"] = elapsed_sec
    report["train_time_sec"] = elapsed_sec
    report["selected_strategy"] = winner_name
    report["selected_config"] = winner_cfg
    report["selection_criterion"] = "dev_688_triplet_strict_f1_then_iou50_f1"
    report["inputs"] = {
        "dev_gold": dev_gold_path,
        "test_gold": test_gold_path,
        "phobert_dev_pred": phobert_dev_pred_path,
        "bartpho_dev_pred": bartpho_dev_pred_path,
        "phobert_test_pred": phobert_test_pred_path,
        "bartpho_test_pred": bartpho_test_pred_path,
    }
    report["dev_polarity_priors"] = {"phobert": priors_p, "bartpho": priors_b}
    report["strategy_comparison"] = {
        "single_phobert": {
            "dev_strict_f1": single_dev["phobert"]["Triplet_Strict_Match"]["F1"],
            "dev_iou50_f1": single_dev["phobert"]["Triplet_IoU_50"]["F1"],
            "test_metrics": single_test["phobert"],
        },
        "single_bartpho": {
            "dev_strict_f1": single_dev["bartpho"]["Triplet_Strict_Match"]["F1"],
            "dev_iou50_f1": single_dev["bartpho"]["Triplet_IoU_50"]["F1"],
            "test_metrics": single_test["bartpho"],
        },
        "iou_voting_intersection": {
            "best_dev_config": best_s1_cfg,
            "dev_strict_f1": best_s1_dev_m["Triplet_Strict_Match"]["F1"],
            "dev_iou50_f1": best_s1_dev_m["Triplet_IoU_50"]["F1"],
            "test_metrics": s1_test_m,
        },
        "union_confidence_rerank": {
            "best_dev_config": best_s2_cfg,
            "dev_strict_f1": best_s2_dev_m["Triplet_Strict_Match"]["F1"],
            "dev_iou50_f1": best_s2_dev_m["Triplet_IoU_50"]["F1"],
            "test_metrics": s2_test_m,
        },
    }

    pred_jsonl_path = resolve_predictions_jsonl_path(save_predictions, output_report)
    if pred_jsonl_path:
        extra_rows = [{"model_name": f"ensemble_{winner_name}", "seed": 42} for _ in test_gold_items]
        save_predictions_jsonl(pred_jsonl_path, test_gold_items, test_gold, winner_test_preds, extra_rows)
        report["predictions_file"] = pred_jsonl_path

    semeval_txt_path = resolve_semeval_txt_path(save_semeval_txt, output_report)
    if semeval_txt_path:
        save_semeval_v2_predictions_txt(semeval_txt_path, test_gold_items, winner_test_preds)
        report["semeval_predictions_file"] = semeval_txt_path

    if save_all_strategies and semeval_txt_path:
        base_dir = os.path.dirname(os.path.abspath(semeval_txt_path))
        stem = os.path.splitext(os.path.basename(output_report))[0]
        for suf in ("_metrics", "_report"):
            if stem.endswith(suf):
                stem = stem[: -len(suf)]
                break
        s1_txt = os.path.join(base_dir, f"{stem}_iou_voting_test_pred.txt")
        s2_txt = os.path.join(base_dir, f"{stem}_union_rerank_test_pred.txt")
        save_semeval_v2_predictions_txt(s1_txt, test_gold_items, s1_test_preds)
        save_semeval_v2_predictions_txt(s2_txt, test_gold_items, s2_test_preds)
        report["strategy_prediction_files"] = {
            "iou_voting_intersection": s1_txt,
            "union_confidence_rerank": s2_txt,
        }

    os.makedirs(os.path.dirname(os.path.abspath(output_report)), exist_ok=True)
    with open(output_report, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print("\n" + "=" * 78)
    print(f"🤝 ENSEMBLE EVALUATION: PhoBERT-base-v2 + BARTpho-syllable (N_dev={len(dev_gold)}, N_test={len(test_gold)})")
    print("=" * 78)
    for name, d_m, t_m in [
        ("PhoBERT-base-v2 (single)", single_dev["phobert"], single_test["phobert"]),
        ("BARTpho-syllable (single)", single_dev["bartpho"], single_test["bartpho"]),
        ("S1: IoU Voting/Intersection", best_s1_dev_m, s1_test_m),
        ("S2: Union-Confidence Rerank", best_s2_dev_m, s2_test_m),
    ]:
        star = " ⭐ [DEV WINNER]" if (
            (winner_name == "iou_voting_intersection" and name.startswith("S1"))
            or (winner_name == "union_confidence_rerank" and name.startswith("S2"))
        ) else ""
        print(
            f"  • {name:<28} | Dev Strict={d_m['Triplet_Strict_Match']['F1']:5.2f}% | "
            f"Test Strict={t_m['Triplet_Strict_Match']['F1']:5.2f}% | "
            f"IoU50={t_m['Triplet_IoU_50']['F1']:5.2f}% | "
            f"POS={t_m['Polarity_Per_Class']['POS']['F1']:5.2f}% | "
            f"NEU={t_m['Polarity_Per_Class']['NEU']['F1']:5.2f}% | "
            f"NEG={t_m['Polarity_Per_Class']['NEG']['F1']:5.2f}%{star}"
        )
    print(f"  • Winner Config : {json.dumps(winner_cfg)}")
    if semeval_txt_path:
        print(f"  ✓ Winner txt    -> {semeval_txt_path}")
    print(f"  ✓ Report JSON   -> {output_report}")
    print("=" * 78)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate PhoBERT + BARTpho Ensemble (dev-tuned, test-evaluated)")
    parser.add_argument(
        "--dev_gold",
        type=str,
        default=os.path.join(PROJECT_ROOT, "data", "processed", "aste_frozen_v2_real_only", "dev_triplets.txt"),
    )
    parser.add_argument(
        "--test_gold",
        type=str,
        default=os.path.join(PROJECT_ROOT, "data", "processed", "aste_frozen_v2_real_only", "test_triplets.txt"),
    )
    parser.add_argument("--phobert_dev_pred", type=str, required=True)
    parser.add_argument("--bartpho_dev_pred", type=str, required=True)
    parser.add_argument("--phobert_test_pred", type=str, required=True)
    parser.add_argument("--bartpho_test_pred", type=str, required=True)
    parser.add_argument(
        "--output_report",
        type=str,
        default=os.path.join(
            PROJECT_ROOT,
            "results",
            "v2_experiments",
            "classic_and_ensemble",
            "ensemble_phobert_bartpho_metrics.json",
        ),
    )
    parser.add_argument("--save_semeval_txt", nargs="?", const="AUTO", default="AUTO")
    parser.add_argument("--save_predictions", nargs="?", const="AUTO", default="AUTO")
    parser.add_argument("--no_all_strategies", action="store_true")
    args = parser.parse_args()

    tune_and_evaluate_ensemble(
        dev_gold_path=args.dev_gold,
        test_gold_path=args.test_gold,
        phobert_dev_pred_path=args.phobert_dev_pred,
        bartpho_dev_pred_path=args.bartpho_dev_pred,
        phobert_test_pred_path=args.phobert_test_pred,
        bartpho_test_pred_path=args.bartpho_test_pred,
        output_report=args.output_report,
        save_semeval_txt=args.save_semeval_txt,
        save_predictions=args.save_predictions,
        save_all_strategies=not args.no_all_strategies,
    )


if __name__ == "__main__":
    main()
