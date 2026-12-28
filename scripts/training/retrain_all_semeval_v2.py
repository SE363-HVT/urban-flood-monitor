#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unified Retraining & Benchmark Orchestrator for all 7 ASTE models in SemEval V2
format using `data/processed/aste_v3_format` (`{train,dev,test}_triplets.txt`).
"""

import argparse
import json
import os
import subprocess
import sys
import time
from typing import Dict, List

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from AI.adapters.semeval_v2_loader import DEFAULT_ASTE_V3_DIR, resolve_split_files

MODEL_REGISTRY: Dict[str, Dict[str, str]] = {
    "phobert_base": {
        "script": "AI/phobert/base_v2/semeval_v2/finetune/tune_and_train_phobert_semeval_v2.py",
        "report": "AI/phobert/base_v2/semeval_v2/test/benchmark_reports/phobert_base_v2_semeval_v2_report.json",
    },
    "phobert_large": {
        "script": "AI/phobert/large/semeval_v2/finetune/tune_and_train_phobert_large_semeval_v2.py",
        "report": "AI/phobert/large/semeval_v2/test/benchmark_reports/phobert_large_semeval_v2_report.json",
    },
    "xlm_roberta": {
        "script": "AI/xlm_roberta/base/semeval_v2/finetune/tune_and_train_xlm_roberta_semeval_v2.py",
        "report": "AI/xlm_roberta/base/semeval_v2/test/benchmark_reports/xlm_roberta_base_semeval_v2_report.json",
    },
    "xlm_v": {
        "script": "AI/xlm_v/base/semeval_v2/finetune/tune_and_train_xlm_v_semeval_v2.py",
        "report": "AI/xlm_v/base/semeval_v2/test/benchmark_reports/xlm_v_base_semeval_v2_report.json",
    },
    "bartpho_syllable": {
        "script": "AI/bartpho/syllable_base/semeval_v2/finetune/tune_and_train_bartpho_semeval_v2.py",
        "report": "AI/bartpho/syllable_base/semeval_v2/test/benchmark_reports/bartpho_syllable_semeval_v2_report.json",
    },
    "bartpho_word": {
        "script": "AI/bartpho/word_base/semeval_v2/finetune/tune_and_train_bartpho_word_semeval_v2.py",
        "report": "AI/bartpho/word_base/semeval_v2/test/benchmark_reports/bartpho_word_semeval_v2_report.json",
    },
    "mt5_base": {
        "script": "AI/mt5/base/semeval_v2/finetune/tune_and_train_mt5_semeval_v2.py",
        "report": "AI/mt5/base/semeval_v2/test/benchmark_reports/mt5_base_semeval_v2_report.json",
    },
    "vit5_base": {
        "script": "AI/vit5/base/semeval_v2/finetune/tune_and_train_vit5_semeval_v2.py",
        "report": "AI/vit5/base/semeval_v2/test/benchmark_reports/vit5_base_semeval_v2_report.json",
    },
}


def collect_summary(selected: List[str], out_json: str) -> None:
    summary = {}
    for key in selected:
        rpt_path = os.path.join(PROJECT_ROOT, MODEL_REGISTRY[key]["report"])
        if os.path.isfile(rpt_path):
            with open(rpt_path, "r", encoding="utf-8") as f:
                summary[key] = json.load(f)

    os.makedirs(os.path.dirname(out_json), exist_ok=True)
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print("\n" + "=" * 78)
    print("📊 SEMEVAL V2 (aste_v3_format) BENCHMARK SUMMARY")
    print("=" * 78)
    ranked = sorted(
        summary.items(),
        key=lambda kv: kv[1].get("Triplet_Strict_Match", {}).get("F1", -1.0),
        reverse=True,
    )
    for key, data in ranked:
        tm = data.get("Triplet_Strict_Match", {})
        print(
            f"  • {key:<18} | Triplet F1={tm.get('F1', 0):5.2f}% "
            f"(P={tm.get('Precision', 0):5.2f}%, R={tm.get('Recall', 0):5.2f}%) "
            f"| Macro-Pol F1={data.get('Macro_Polarity_F1', 0):5.2f}%"
        )
    print(f"Saved summary -> {out_json}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Retrain all SemEval V2 models on aste_v3_format")
    parser.add_argument("--data_dir", type=str, default=DEFAULT_ASTE_V3_DIR)
    parser.add_argument(
        "--models",
        nargs="+",
        default=list(MODEL_REGISTRY.keys()),
        choices=list(MODEL_REGISTRY.keys()),
        help="Subset of models to retrain",
    )
    parser.add_argument("--n_trials", type=int, default=3)
    parser.add_argument("--trial_epochs", type=int, default=5)
    parser.add_argument("--final_epochs", type=int, default=25)
    parser.add_argument("--final_patience", type=int, default=5)
    parser.add_argument(
        "--gpu",
        type=str,
        default="GPU-17220462-c4da-32ae-f317-0c0e97d6e63e",
        help="CUDA_VISIBLE_DEVICES index or UUID (defaults to physical GPU 3 UUID to avoid busy GPU 0 / error GPU 1)",
    )
    parser.add_argument(
        "--summary_out",
        type=str,
        default=os.path.join(PROJECT_ROOT, "AI", "results", "semeval_v2_aste_v3_comparison.json"),
    )
    args = parser.parse_args()

    train_p, dev_p, test_p = resolve_split_files(args.data_dir)
    print(f"Dataset verified:\n  train={train_p}\n  dev  ={dev_p}\n  test ={test_p}")

    env = dict(os.environ)
    env["CUDA_VISIBLE_DEVICES"] = args.gpu

    for key in args.models:
        script_path = os.path.join(PROJECT_ROOT, MODEL_REGISTRY[key]["script"])
        cmd = [
            sys.executable,
            "-u",
            script_path,
            "--data_dir",
            args.data_dir,
            "--n_trials",
            str(args.n_trials),
            "--trial_epochs",
            str(args.trial_epochs),
            "--final_epochs",
            str(args.final_epochs),
            "--final_patience",
            str(args.final_patience),
        ]
        print("\n" + "=" * 78)
        print(f"⏩ Running {key}: {' '.join(cmd)}")
        print("=" * 78, flush=True)
        t0 = time.time()
        res = subprocess.run(cmd, env=env)
        dur = time.time() - t0
        if res.returncode != 0:
            raise SystemExit(f"Model {key} failed with exit code {res.returncode} after {dur:.1f}s")
        print(f"✅ Finished {key} in {dur:.1f}s", flush=True)

    collect_summary(args.models, args.summary_out)


if __name__ == "__main__":
    main()
