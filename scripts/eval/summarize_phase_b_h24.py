#!/usr/bin/env python3
"""Verify all 12 Phase B Step 2.4 (H1-H6) runs, compute Table 5 scores, and run Paired Bootstrap + Holm tests."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np

from scripts.eval.error_analysis_aste import (
    compute_sentence_stats,
    load_semeval_file,
    paired_bootstrap_compare,
    summarize_stats,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
H24_ROOT = REPO_ROOT / "results/v2_experiments/phase_b/h24_v1"
BENCH_DIR = REPO_ROOT / "results/v2_experiments/phase_b/benchmark_h1_h6"
MANIFEST_PATH = H24_ROOT / "manifest.json"

MODELS = ["phobert_base_v2", "bartpho_syllable"]
BRANCHES = ["H1", "H2", "H3", "H4", "H5", "H6"]
BOOTSTRAP_PAIRS: List[Tuple[str, str]] = [
    ("H1", "H2"),
    ("H1", "H3"),
    ("H4", "H5"),
    ("H6", "H5"),
    ("H4", "H6"),
]
N_RESAMPLES = 10000
SEED = 42


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def holm_adjust(p_values: List[float]) -> List[float]:
    """Holm-Bonferroni step-down adjusted p-values."""
    m = len(p_values)
    order = sorted(range(m), key=lambda i: p_values[i])
    adjusted = [0.0] * m
    running_max = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, (m - rank) * p_values[idx])
        running_max = max(running_max, val)
        adjusted[idx] = round(running_max, 4)
    return adjusted


def eval_split(gold_path: Path, pred_path: Path) -> Tuple[Dict[str, Any], Dict[str, np.ndarray]]:
    gx, gt = load_semeval_file(Path(gold_path))
    px, pt = load_semeval_file(Path(pred_path))
    assert len(gx) == len(px) == 688, f"Expected 688 lines in {pred_path}, got {len(px)}"
    assert gx == px, f"Sentence mismatch between {gold_path} and {pred_path}"
    arrs = compute_sentence_stats(gt, pt)
    summary = summarize_stats(arrs)
    compact = {
        "Precision": summary["triplet_strict"]["precision"],
        "Recall": summary["triplet_strict"]["recall"],
        "Strict_F1": summary["triplet_strict"]["f1"],
        "IoU_50_F1": summary["triplet_iou50"]["f1"],
        "POS_F1": summary["per_polarity"]["POS"]["strict"]["f1"],
        "Gold": summary["triplet_strict"]["gold"],
        "Predicted": summary["triplet_strict"]["pred"],
        "Correct": summary["triplet_strict"]["tp"],
    }
    return compact, arrs


def main() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    git_head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True).strip()

    runs_status: Dict[str, Dict[str, Any]] = {}
    table5_rows: List[Dict[str, Any]] = []
    test_arrays: Dict[str, Dict[str, Dict[str, np.ndarray]]] = {m: {} for m in MODELS}

    for model in MODELS:
        for branch in BRANCHES:
            b_low = branch.lower()
            run_key = f"{model}_{b_low}"
            dev_pred = BENCH_DIR / f"{run_key}_dev_pred.txt"
            test_pred = BENCH_DIR / f"{run_key}_test_pred.txt"
            metrics_path = BENCH_DIR / f"{run_key}_metrics.json"

            for p in (dev_pred, test_pred, metrics_path):
                if not p.is_file():
                    raise FileNotFoundError(f"Missing required artifact: {p}")

            set_dir = H24_ROOT / "sets" / branch
            info = manifest["sets"][branch]
            train_path = set_dir / "train_triplets.txt"
            dev_path = set_dir / "dev_triplets.txt"
            test_path = set_dir / "test_triplets.txt"

            assert sha256_file(train_path) == info["files"]["train_triplets.txt"]
            assert sha256_file(dev_path) == info["files"]["dev_triplets.txt"]
            assert sha256_file(test_path) == info["files"]["test_triplets.txt"]

            dev_metrics, _ = eval_split(dev_path, dev_pred)
            test_metrics, test_arr = eval_split(test_path, test_pred)
            test_arrays[model][branch] = test_arr

            mdata = json.loads(metrics_path.read_text(encoding="utf-8"))
            # Verify consistency with reported test Strict F1
            reported_strict = mdata.get("Triplet_Strict_Match", {}).get("F1")
            if reported_strict is not None:
                assert abs(float(reported_strict) - float(test_metrics["Strict_F1"])) <= 0.02, (
                    f"{run_key} Strict F1 mismatch: metrics.json={reported_strict} vs recomputed={test_metrics['Strict_F1']}"
                )

            runs_status[run_key] = {
                "status": "completed",
                "model_key": model,
                "branch": branch,
                "train_rows": info["train"],
                "dev_rows": 688,
                "test_rows": 688,
                "train_sha256": info["files"]["train_triplets.txt"],
                "dev_sha256": info["files"]["dev_triplets.txt"],
                "test_sha256": info["files"]["test_triplets.txt"],
                "dev_pred_file": str(dev_pred.relative_to(REPO_ROOT)),
                "test_pred_file": str(test_pred.relative_to(REPO_ROOT)),
                "metrics_file": str(metrics_path.relative_to(REPO_ROOT)),
                "dev_pred_sha256": sha256_file(dev_pred),
                "test_pred_sha256": sha256_file(test_pred),
                "gpu_name": mdata.get("gpu_name"),
                "gpu_uuid": mdata.get("gpu_uuid"),
                "seed": mdata.get("seed", 42),
                "best_epoch": mdata.get("ckpt_best_epoch"),
                "best_params": mdata.get("ckpt_best_params") or mdata.get("ckpt_hyperparameters"),
                "train_time_sec": mdata.get("train_time_sec"),
                "total_tune_and_train_time_sec": mdata.get("total_tune_and_train_time_sec"),
                "checkpoint_dir": mdata.get("checkpoint_dir"),
                "checkpoint_weights_file": mdata.get("checkpoint_weights_file"),
                "checkpoint_weights_sha256": mdata.get("checkpoint_weights_sha256"),
                "dev": dev_metrics,
                "test": test_metrics,
            }
            table5_rows.append(
                {
                    "model_key": model,
                    "branch": branch,
                    "train_rows": info["train"],
                    "dev_Precision": dev_metrics["Precision"],
                    "dev_Recall": dev_metrics["Recall"],
                    "dev_Strict_F1": dev_metrics["Strict_F1"],
                    "dev_IoU_50_F1": dev_metrics["IoU_50_F1"],
                    "dev_POS_F1": dev_metrics["POS_F1"],
                    "test_Precision": test_metrics["Precision"],
                    "test_Recall": test_metrics["Recall"],
                    "test_Strict_F1": test_metrics["Strict_F1"],
                    "test_IoU_50_F1": test_metrics["IoU_50_F1"],
                    "test_POS_F1": test_metrics["POS_F1"],
                }
            )

    # Paired bootstrap + Holm-Bonferroni correction per metric within each model
    paired_tests: Dict[str, Dict[str, Any]] = {}
    for model in MODELS:
        model_pairs: Dict[str, Any] = {}
        pair_labels: List[str] = []
        for a, b in BOOTSTRAP_PAIRS:
            label = f"{a}_minus_{b}"
            pair_labels.append(label)
            res = paired_bootstrap_compare(
                test_arrays[model][a],
                test_arrays[model][b],
                n_resamples=N_RESAMPLES,
                seed=SEED,
            )
            model_pairs[label] = {
                "branch_a": a,
                "branch_b": b,
                "n_resamples": N_RESAMPLES,
                "seed": SEED,
                "metrics": res["metrics"],
            }

        # Apply Holm adjustment across the 5 comparisons for each metric within this model
        metric_names = list(model_pairs[pair_labels[0]]["metrics"].keys())
        for mname in metric_names:
            raw_ps = [float(model_pairs[lbl]["metrics"][mname]["p_value_two_sided"]) for lbl in pair_labels]
            adj_ps = holm_adjust(raw_ps)
            for lbl, p_holm in zip(pair_labels, adj_ps):
                model_pairs[lbl]["metrics"][mname]["p_value_holm"] = p_holm
                model_pairs[lbl]["metrics"][mname]["significant_holm_0_05"] = bool(p_holm < 0.05)

        paired_tests[model] = model_pairs

    summary_out = {
        "phase": "phase_b_step24_h1_h6",
        "release_id": "h24_v1",
        "git_commit": git_head,
        "shared_config": {
            "models": MODELS,
            "branches": BRANCHES,
            "seed": SEED,
            "dev_rows": 688,
            "test_rows": 688,
            "selection_criterion": "dev_triplet_strict_f1",
            "phobert_max_len": 256,
            "bartpho_target_mode": "surface",
            "bartpho_num_beams": 4,
            "optuna_trials": 3,
            "bootstrap_resamples": N_RESAMPLES,
            "bootstrap_seed": SEED,
            "bootstrap_pairs": [f"{a}-{b}" for a, b in BOOTSTRAP_PAIRS],
            "multiple_testing_correction": "Holm-Bonferroni per metric within each model (m=5)",
        },
        "total_runs": len(runs_status),
        "completed_runs": sum(1 for r in runs_status.values() if r["status"] == "completed"),
        "failed_runs": [],
        "table5": table5_rows,
        "paired_bootstrap_test": paired_tests,
        "runs": runs_status,
    }

    out_path = BENCH_DIR / "summary.json"
    out_path.write_text(json.dumps(summary_out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[OK] Wrote {out_path} ({len(runs_status)}/12 runs verified)")
    print("\n=== TABLE 5 (TEST 688 SENTENCES) ===")
    header = f"{'Model':<18} {'Branch':<6} {'Train':>5} {'DevF1':>7} {'P':>7} {'R':>7} {'StrictF1':>9} {'IoU50':>7} {'POSF1':>7}"
    print(header)
    print("-" * len(header))
    for r in table5_rows:
        print(
            f"{r['model_key']:<18} {r['branch']:<6} {r['train_rows']:>5} "
            f"{r['dev_Strict_F1']:>7.2f} {r['test_Precision']:>7.2f} {r['test_Recall']:>7.2f} "
            f"{r['test_Strict_F1']:>9.2f} {r['test_IoU_50_F1']:>7.2f} {r['test_POS_F1']:>7.2f}"
        )

    print("\n=== PAIRED BOOTSTRAP (10,000 resamples, seed=42, Strict F1) ===")
    for model in MODELS:
        print(f"\n[{model}]")
        for a, b in BOOTSTRAP_PAIRS:
            lbl = f"{a}_minus_{b}"
            m = paired_tests[model][lbl]["metrics"]["triplet_strict_f1"]
            print(
                f"  {a}-{b}: delta={m['delta_f1']:+.2f} "
                f"95% CI [{m['delta_ci95'][0]:+.2f}, {m['delta_ci95'][1]:+.2f}] "
                f"p={m['p_value_two_sided']:.4f} p_holm={m['p_value_holm']:.4f}"
            )


if __name__ == "__main__":
    main()
