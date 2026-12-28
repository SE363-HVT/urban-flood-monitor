#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="/home/counting/Workspaces/ryan/RadiNet"
PYTHON_BIN="/home/counting/anaconda3/envs/ryan_env/bin/python"
SCRIPT="${REPO_ROOT}/AI/phobert/base_v2/semeval_v2/finetune/tune_and_train_phobert_semeval_v2.py"
LOG_DIR="${REPO_ROOT}/AI/results/p0/logs"
mkdir -p "${LOG_DIR}"

# Strictly bind to physical GPU 2 by UUID (GPU 0 is busy, GPU 1 is in ERR!)
export CUDA_VISIBLE_DEVICES="GPU-40888ad5-fe5d-17c8-a236-4b0fd1d97e6f"
export PYTHONUNBUFFERED=1
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1

cd "${REPO_ROOT}"

echo "[$(date -Is)] Starting P0.1: PhoBERT-base-v2 on aste_frozen_real_only (GPU 2)"
"${PYTHON_BIN}" -u "${SCRIPT}" \
  --data_dir "${REPO_ROOT}/data/processed/aste_frozen_real_only" \
  --checkpoints_dir "${REPO_ROOT}/AI/phobert/base_v2/semeval_v2/finetune/checkpoints_p0_real_only" \
  --output_report "${REPO_ROOT}/AI/results/p0/p0_1_phobert_real_only_report.json" \
  --save_predictions "${REPO_ROOT}/AI/results/p0/p0_1_phobert_real_only_predictions.jsonl" \
  --max_len 256 \
  --seed 42 \
  --device cuda 2>&1 | tee "${LOG_DIR}/p0_1_phobert_real_only.log"

echo "[$(date -Is)] Starting P0.4: PhoBERT-base-v2 on aste_frozen_real_plus_allsyn (GPU 2)"
"${PYTHON_BIN}" -u "${SCRIPT}" \
  --data_dir "${REPO_ROOT}/data/processed/aste_frozen_real_plus_allsyn" \
  --checkpoints_dir "${REPO_ROOT}/AI/phobert/base_v2/semeval_v2/finetune/checkpoints_p0_real_plus_allsyn" \
  --output_report "${REPO_ROOT}/AI/results/p0/p0_4_phobert_real_plus_allsyn_report.json" \
  --save_predictions "${REPO_ROOT}/AI/results/p0/p0_4_phobert_real_plus_allsyn_predictions.jsonl" \
  --max_len 256 \
  --seed 42 \
  --device cuda 2>&1 | tee "${LOG_DIR}/p0_4_phobert_real_plus_allsyn.log"

echo "[$(date -Is)] Starting P0.5: PhoBERT-base-v2 on aste_frozen_real_plus_v3syn (GPU 2)"
"${PYTHON_BIN}" -u "${SCRIPT}" \
  --data_dir "${REPO_ROOT}/data/processed/aste_frozen_real_plus_v3syn" \
  --checkpoints_dir "${REPO_ROOT}/AI/phobert/base_v2/semeval_v2/finetune/checkpoints_p0_real_plus_v3syn" \
  --output_report "${REPO_ROOT}/AI/results/p0/p0_5_phobert_real_plus_v3syn_report.json" \
  --save_predictions "${REPO_ROOT}/AI/results/p0/p0_5_phobert_real_plus_v3syn_predictions.jsonl" \
  --max_len 256 \
  --seed 42 \
  --device cuda 2>&1 | tee "${LOG_DIR}/p0_5_phobert_real_plus_v3syn.log"

touch "${LOG_DIR}/gpu2_p0_done.flag"
echo "[$(date -Is)] ALL GPU 2 PHOBERT P0 RUNS COMPLETED"
