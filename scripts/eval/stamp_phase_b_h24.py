#!/usr/bin/env python3
"""Verify, stamp provenance/metrics metadata, and prune weight binary for one Phase B Step 2.4 run."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import torch

from AI.adapters.semeval_v2_loader import load_semeval_v2_items
from scripts.eval.error_analysis_aste import compute_sentence_stats, load_semeval_file, summarize_stats

REPO_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = REPO_ROOT / "results/v2_experiments/phase_b/h24_v1/manifest.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def eval_pred_file(gold_path: Path, pred_path: Path) -> dict:
    gx, gt = load_semeval_file(gold_path)
    px, pt = load_semeval_file(pred_path)
    assert len(gx) == len(px) == 688, f"Line count mismatch: gold={len(gx)}, pred={len(px)}"
    assert gx == px, f"Sentence order/text mismatch between {gold_path} and {pred_path}"
    arr = compute_sentence_stats(gt, pt)
    s = summarize_stats(arr)
    return {
        "Precision": s["triplet_strict"]["precision"],
        "Recall": s["triplet_strict"]["recall"],
        "Strict_F1": s["triplet_strict"]["f1"],
        "IoU_50_F1": s["triplet_iou50"]["f1"],
        "POS_F1": s["per_polarity"]["POS"]["strict"]["f1"],
        "full_stats": s,
    }


def main() -> None:
    if len(sys.argv) < 8:
        print(
            "Usage: stamp_phase_b_h24.py <metrics_json> <data_dir> <test_pred> <dev_pred> <ckpt_dir> <branch> <model_key> [gpu_uuid]"
        )
        sys.exit(1)

    metrics_path = Path(sys.argv[1])
    data_dir = Path(sys.argv[2])
    test_pred = Path(sys.argv[3])
    dev_pred = Path(sys.argv[4])
    ckpt_dir = Path(sys.argv[5])
    branch = sys.argv[6].upper()
    model_key = sys.argv[7]
    gpu_uuid = sys.argv[8] if len(sys.argv) > 8 else "unknown"

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    info = manifest["sets"][branch]
    data_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True).strip()

    for p in (test_pred, dev_pred):
        items = load_semeval_v2_items(str(p))
        assert len(items) == 688, f"Expected 688 lines in {p}, got {len(items)}"
        print(f"[OK] Verified {p}: {len(items)} valid SemEval-V2 lines")

    data = json.loads(metrics_path.read_text(encoding="utf-8"))
    train_path = data_dir / "train_triplets.txt"
    dev_path = data_dir / "dev_triplets.txt"
    test_path = data_dir / "test_triplets.txt"

    data["phase"] = "phase_b_step24_h1_h6"
    data["model_key"] = model_key
    data["branch"] = branch
    data["branch_lower"] = branch.lower()
    data["data_commit"] = data_commit
    data["release_id"] = "h24_v1"
    data["selection_criterion"] = "dev_triplet_strict_f1"
    data["gpu_uuid"] = gpu_uuid
    data["gpu_name"] = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "NVIDIA GeForce RTX 2080 Ti"
    data["train_file"] = str(train_path)
    data["dev_file"] = str(dev_path)
    data["test_file"] = str(test_path)
    data["train_rows_loaded"] = len(load_semeval_v2_items(str(train_path)))
    data["dev_rows_loaded"] = len(load_semeval_v2_items(str(dev_path)))
    data["test_rows_loaded"] = len(load_semeval_v2_items(str(test_path)))
    assert data["train_rows_loaded"] == info["train"]
    data["train_sha256"] = sha256_file(train_path)
    data["dev_sha256"] = sha256_file(dev_path)
    data["test_sha256"] = sha256_file(test_path)
    assert data["train_sha256"] == info["files"]["train_triplets.txt"]
    assert data["dev_sha256"] == info["files"]["dev_triplets.txt"]
    assert data["test_sha256"] == info["files"]["test_triplets.txt"]
    data["dev_predictions_file"] = str(dev_pred)
    data["test_predictions_file"] = str(test_pred)
    data["checkpoint_dir"] = str(ckpt_dir)

    weight_candidates = [
        ckpt_dir / "best_model" / "phobert_aste_weights.pt",
        ckpt_dir / "best_aste_model" / "model.safetensors",
        ckpt_dir / "best_aste_model" / "pytorch_model.bin",
    ]
    pruned_weights = []
    for wp in weight_candidates:
        if wp.is_file():
            data["checkpoint_weights_file"] = str(wp)
            data["checkpoint_weights_sha256"] = sha256_file(wp)
            pruned_weights.append(wp)
            break

    optuna_path = ckpt_dir / "optuna_study.json"
    if optuna_path.is_file():
        data["optuna_study"] = json.loads(optuna_path.read_text(encoding="utf-8"))

    for sub in ("best_model/training_meta.json", "best_aste_model/training_meta.json", "training_meta.json"):
        meta_path = ckpt_dir / sub
        if meta_path.is_file():
            tmeta = json.loads(meta_path.read_text(encoding="utf-8"))
            for k in (
                "best_epoch",
                "best_dev_f1",
                "best_val_f1",
                "best_val_triplet_f1",
                "epochs",
                "best_params",
                "hyperparameters",
            ):
                if k in tmeta:
                    data[f"ckpt_{k}"] = tmeta[k]
            break

    data["verified_dev_metrics"] = eval_pred_file(dev_path, dev_pred)
    data["verified_test_metrics"] = eval_pred_file(test_path, test_pred)

    for wp in pruned_weights:
        wp.unlink()
        data["checkpoint_weights_pruned_after_hash"] = True
        print(f"[DISK CLEANUP] Pruned verified weight binary: {wp}")

    metrics_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"[OK] Stamped {metrics_path.name} | "
        f"Dev Strict F1={data['verified_dev_metrics']['Strict_F1']:.2f} | "
        f"Test Strict F1={data['verified_test_metrics']['Strict_F1']:.2f} | "
        f"IoU50={data['verified_test_metrics']['IoU_50_F1']:.2f} | "
        f"POS={data['verified_test_metrics']['POS_F1']:.2f}"
    )


if __name__ == "__main__":
    main()
