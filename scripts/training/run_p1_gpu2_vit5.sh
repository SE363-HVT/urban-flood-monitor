#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="/home/counting/Workspaces/ryan/RadiNet"
PYTHON_BIN="/home/counting/anaconda3/envs/ryan_env/bin/python"
SCRIPT="${REPO_ROOT}/AI/vit5/base/semeval_v2/finetune/tune_and_train_vit5_semeval_v2.py"
P1_DIR="${REPO_ROOT}/AI/results/p1"
LOG_DIR="${P1_DIR}/logs"
mkdir -p "${LOG_DIR}"

# Strictly bind to physical GPU 2 by UUID (GPU 0 is busy, GPU 1 is in ERR!)
export CUDA_VISIBLE_DEVICES="GPU-40888ad5-fe5d-17c8-a236-4b0fd1d97e6f"
export PYTHONUNBUFFERED=1
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True

cd "${REPO_ROOT}"

echo "[$(date -Is)] Starting P1 ViT5-base (surface) on aste_frozen_real_only (GPU 2)"
"${PYTHON_BIN}" -u "${SCRIPT}" \
  --data_dir "${REPO_ROOT}/data/processed/aste_frozen_real_only" \
  --checkpoints_dir "${REPO_ROOT}/AI/vit5/base/semeval_v2/finetune/checkpoints_p1_real_only" \
  --output_report "${P1_DIR}/p1_vit5_real_only_report.json" \
  --save_predictions "${P1_DIR}/p1_vit5_real_only_predictions.jsonl" \
  --target_mode surface \
  --num_beams 4 \
  --seed 42 \
  --device cuda 2>&1 | tee "${LOG_DIR}/p1_vit5_real_only.log"

echo "[$(date -Is)] Starting P1 ViT5-base (surface) on aste_frozen_real_plus_allsyn (GPU 2)"
"${PYTHON_BIN}" -u "${SCRIPT}" \
  --data_dir "${REPO_ROOT}/data/processed/aste_frozen_real_plus_allsyn" \
  --checkpoints_dir "${REPO_ROOT}/AI/vit5/base/semeval_v2/finetune/checkpoints_p1_real_plus_allsyn" \
  --output_report "${P1_DIR}/p1_vit5_real_plus_allsyn_report.json" \
  --save_predictions "${P1_DIR}/p1_vit5_real_plus_allsyn_predictions.jsonl" \
  --target_mode surface \
  --num_beams 4 \
  --seed 42 \
  --device cuda 2>&1 | tee "${LOG_DIR}/p1_vit5_real_plus_allsyn.log"

touch "${LOG_DIR}/gpu2_p1_vit5_done.flag"
echo "[$(date -Is)] ALL GPU 2 VIT5 P1 RUNS COMPLETED"
