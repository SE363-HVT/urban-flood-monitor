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

WORKERS="${1:-4}"
RPM="${2:-35}"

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

echo "[$(date -Is)] === [CPU/API] 1/2: Kimi-K3.1-Pro 0-shot on aste_frozen_v2_real_only/test (workers=${WORKERS}, rpm=${RPM}) ==="
"${PYTHON_BIN}" -u "${LLM_SCRIPT}" \
  --model kimi \
  --test_file "${REPO_ROOT}/data/processed/aste_frozen_v2_real_only/test_triplets.txt" \
  --few_shot 0 \
  --tag frozen_v2_zs0 \
  --workers "${WORKERS}" \
  --rpm "${RPM}" \
  --output_report "${OUT_DIR}/kimi_k31_zs0_metrics.json" \
  --save_predictions AUTO \
  --save_semeval_txt "${OUT_DIR}/kimi_k31_zs0_test_pred.txt" 2>&1 | tee "${LOG_DIR}/kimi_k31_zs0.log"
verify_pred_txt "${OUT_DIR}/kimi_k31_zs0_test_pred.txt"

echo "[$(date -Is)] === [CPU/API] 2/2: Kimi-K3.1-Pro 5-shot (v2 few-shot examples) on aste_frozen_v2_real_only/test (workers=${WORKERS}, rpm=${RPM}) ==="
"${PYTHON_BIN}" -u "${LLM_SCRIPT}" \
  --model kimi \
  --test_file "${REPO_ROOT}/data/processed/aste_frozen_v2_real_only/test_triplets.txt" \
  --few_shot 5 \
  --few_shot_source "${REPO_ROOT}/data/processed/aste_frozen_v2_real_only/train_triplets.txt" \
  --tag frozen_v2_fs5 \
  --workers "${WORKERS}" \
  --rpm "${RPM}" \
  --output_report "${OUT_DIR}/kimi_k31_fs5_metrics.json" \
  --save_predictions AUTO \
  --save_semeval_txt "${OUT_DIR}/kimi_k31_fs5_test_pred.txt" 2>&1 | tee "${LOG_DIR}/kimi_k31_fs5.log"
verify_pred_txt "${OUT_DIR}/kimi_k31_fs5_test_pred.txt"

touch "${LOG_DIR}/llm_kimi_ha1_done.flag"
echo "[$(date -Is)] KIMI-K3.1-PRO (0-SHOT + 5-SHOT) V2 H-A1 COMPLETED"
