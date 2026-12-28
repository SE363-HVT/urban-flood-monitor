#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="/home/counting/Workspaces/ryan/RadiNet"
PYTHON_BIN="/home/counting/anaconda3/envs/ryan_env/bin/python"
MT5_SCRIPT="${REPO_ROOT}/AI/mt5/base/semeval_v2/finetune/tune_and_train_mt5_semeval_v2.py"

OUT_DIR="${REPO_ROOT}/results/v2_experiments/main_table"
LOG_DIR="${OUT_DIR}/logs"
mkdir -p "${LOG_DIR}"

# Strictly bind to physical GPU 0 by UUID (AVOID GPU 1 which is in ERR!)
export CUDA_VISIBLE_DEVICES="GPU-402b1880-531f-0736-be2e-03a8a229590b"
export PYTHONUNBUFFERED=1
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True

cd "${REPO_ROOT}"

verify_pred_txt() {
  local f="$1"
  "${PYTHON_BIN}" -c "
import sys
from AI.adapters.semeval_v2_loader import load_semeval_v2_items
items = load_semeval_v2_items(sys.argv[1])
assert len(items) == 688, f'Expected 688 lines, got {len(items)}'
print(f'[OK] Verified {sys.argv[1]}: {len(items)} valid SemEval-V2 lines')
" "$f"
}

echo "[$(date -Is)] === [GPU 0] mT5-base (surface) on aste_frozen_v2_real_plus_allsyn (moved from GPU 3 queue) ==="
"${PYTHON_BIN}" -u "${MT5_SCRIPT}" \
  --data_dir "${REPO_ROOT}/data/processed/aste_frozen_v2_real_plus_allsyn" \
  --checkpoints_dir "${REPO_ROOT}/AI/mt5/base/semeval_v2/finetune/checkpoints_v2_ha1_allsyn" \
  --output_report "${OUT_DIR}/mt5_base_allsyn_metrics.json" \
  --save_predictions AUTO \
  --save_semeval_txt "${OUT_DIR}/mt5_base_allsyn_test_pred.txt" \
  --save_dev_pred_txt "${OUT_DIR}/mt5_base_allsyn_dev_pred.txt" \
  --target_mode surface \
  --num_beams 4 \
  --seed 42 \
  --device cuda "$@" 2>&1 | tee -a "${LOG_DIR}/mt5_base_allsyn.log"
verify_pred_txt "${OUT_DIR}/mt5_base_allsyn_test_pred.txt"
verify_pred_txt "${OUT_DIR}/mt5_base_allsyn_dev_pred.txt"

touch "${LOG_DIR}/gpu0_mt5_allsyn_done.flag"
echo "[$(date -Is)] GPU 0 H-A1 RUN (mT5-base allsyn) COMPLETED"
