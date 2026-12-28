#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="/home/counting/Workspaces/ryan/RadiNet"
PYTHON_BIN="/home/counting/anaconda3/envs/ryan_env/bin/python"
LLM_SCRIPT="${REPO_ROOT}/scripts/benchmarks/benchmark_llm_eval.py"

OUT_DIR="${REPO_ROOT}/results/v2_experiments/main_table"
LOG_DIR="${OUT_DIR}/logs"
mkdir -p "${LOG_DIR}"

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

echo "[$(date -Is)] === [CPU/API] 1/2: Qwen4-35B-A3B 0-shot on aste_frozen_v2_real_only/test (paced <= 9.2 RPM) ==="
"${PYTHON_BIN}" -u "${LLM_SCRIPT}" \
  --model qwen4_fpt \
  --test_file "${REPO_ROOT}/data/processed/aste_frozen_v2_real_only/test_triplets.txt" \
  --few_shot 0 \
  --tag frozen_v2_zs0 \
  --workers 2 \
  --rpm 9.2 \
  --output_report "${OUT_DIR}/qwen4_35b_zs0_metrics.json" \
  --save_predictions AUTO \
  --save_semeval_txt "${OUT_DIR}/qwen4_35b_zs0_test_pred.txt" 2>&1 | tee "${LOG_DIR}/qwen4_35b_zs0.log"
verify_pred_txt "${OUT_DIR}/qwen4_35b_zs0_test_pred.txt"

echo "[$(date -Is)] === [CPU/API] 2/2: Qwen4-35B-A3B 5-shot (v2 few-shot examples) on aste_frozen_v2_real_only/test (paced <= 9.2 RPM) ==="
"${PYTHON_BIN}" -u "${LLM_SCRIPT}" \
  --model qwen4_fpt \
  --test_file "${REPO_ROOT}/data/processed/aste_frozen_v2_real_only/test_triplets.txt" \
  --few_shot 5 \
  --few_shot_source "${REPO_ROOT}/data/processed/aste_frozen_v2_real_only/train_triplets.txt" \
  --tag frozen_v2_fs5 \
  --workers 2 \
  --rpm 9.2 \
  --output_report "${OUT_DIR}/qwen4_35b_fs5_metrics.json" \
  --save_predictions AUTO \
  --save_semeval_txt "${OUT_DIR}/qwen4_35b_fs5_test_pred.txt" 2>&1 | tee "${LOG_DIR}/qwen4_35b_fs5.log"
verify_pred_txt "${OUT_DIR}/qwen4_35b_fs5_test_pred.txt"

touch "${LOG_DIR}/llm_qwen4_fpt_ha1_done.flag"
echo "[$(date -Is)] QWEN4-35B-A3B (0-SHOT + 5-SHOT) V2 H-A1 COMPLETED"
