#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="/home/counting/Workspaces/ryan/RadiNet"
PYTHON_BIN="/home/counting/anaconda3/envs/ryan_env/bin/python"
SCRIPT="${REPO_ROOT}/scripts/training/train_bilstm_crf_aste.py"
OUT_DIR="${REPO_ROOT}/results/v2_experiments/classic_and_ensemble"
LOG_DIR="${OUT_DIR}/logs"
mkdir -p "${LOG_DIR}"

# Default to GPU 0 UUID (can pass GPU 2 or GPU 3 UUID as $1; NEVER use GPU 1!)
GPU_UUID="${1:-GPU-402b1880-531f-0736-be2e-03a8a229590b}"
if [[ "${GPU_UUID}" == "GPU-1b262241-392b-cb10-4537-d1120c377aa9" || "${GPU_UUID}" == "1" ]]; then
  echo "ERROR: Refusing to run on broken GPU 1!" >&2
  exit 1
fi

export CUDA_VISIBLE_DEVICES="${GPU_UUID}"
export PYTHONUNBUFFERED=1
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

echo "[$(date -Is)] === [H-A2] 1/2: BiLSTM-CRF on aste_frozen_v2_real_only ==="
"${PYTHON_BIN}" -u "${SCRIPT}" \
  --data_dir "${REPO_ROOT}/data/processed/aste_frozen_v2_real_only" \
  --checkpoints_dir "${REPO_ROOT}/AI/bilstm_crf/checkpoints_v2_ha2_real_only" \
  --output_report "${OUT_DIR}/bilstm_crf_real_only_metrics.json" \
  --save_semeval_txt "${OUT_DIR}/bilstm_crf_real_only_test_pred.txt" \
  --save_dev_pred_txt "${OUT_DIR}/bilstm_crf_real_only_dev_pred.txt" \
  --save_predictions AUTO \
  --epochs 40 \
  --patience 8 \
  --batch_size 32 \
  --lr 2e-3 \
  --seed 42 \
  --device cuda 2>&1 | tee "${LOG_DIR}/bilstm_crf_real_only.log"
verify_pred_txt "${OUT_DIR}/bilstm_crf_real_only_test_pred.txt"

echo "[$(date -Is)] === [H-A2] 2/2: BiLSTM-CRF on aste_frozen_v2_real_plus_allsyn ==="
"${PYTHON_BIN}" -u "${SCRIPT}" \
  --data_dir "${REPO_ROOT}/data/processed/aste_frozen_v2_real_plus_allsyn" \
  --checkpoints_dir "${REPO_ROOT}/AI/bilstm_crf/checkpoints_v2_ha2_allsyn" \
  --output_report "${OUT_DIR}/bilstm_crf_allsyn_metrics.json" \
  --save_semeval_txt "${OUT_DIR}/bilstm_crf_allsyn_test_pred.txt" \
  --save_dev_pred_txt "${OUT_DIR}/bilstm_crf_allsyn_dev_pred.txt" \
  --save_predictions AUTO \
  --epochs 40 \
  --patience 8 \
  --batch_size 32 \
  --lr 2e-3 \
  --seed 42 \
  --device cuda 2>&1 | tee "${LOG_DIR}/bilstm_crf_allsyn.log"
verify_pred_txt "${OUT_DIR}/bilstm_crf_allsyn_test_pred.txt"

touch "${LOG_DIR}/bilstm_crf_ha2_done.flag"
echo "[$(date -Is)] ALL BiLSTM-CRF H-A2 RUNS COMPLETED"
