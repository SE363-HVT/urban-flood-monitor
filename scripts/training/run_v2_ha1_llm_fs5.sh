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

echo "[$(date -Is)] === [CPU/API] Gemma-4-26B 5-shot (v2 few-shot examples) on aste_frozen_v2_real_only/test ==="
"${PYTHON_BIN}" -u "${LLM_SCRIPT}" \
  --model gemma \
  --test_file "${REPO_ROOT}/data/processed/aste_frozen_v2_real_only/test_triplets.txt" \
  --few_shot 5 \
  --few_shot_source "${REPO_ROOT}/data/processed/aste_frozen_v2_real_only/train_triplets.txt" \
  --tag frozen_v2_fs5 \
  --workers 2 \
  --rpm 60 \
  --output_report "${OUT_DIR}/gemma_26b_fs5_metrics.json" \
  --save_predictions AUTO \
  --save_semeval_txt "${OUT_DIR}/gemma_26b_fs5_test_pred.txt" 2>&1 | tee "${LOG_DIR}/gemma_26b_fs5.log"

"${PYTHON_BIN}" -c "
from AI.adapters.semeval_v2_loader import load_semeval_v2_items
items = load_semeval_v2_items('${OUT_DIR}/gemma_26b_fs5_test_pred.txt')
assert len(items) == 688, f'Expected 688 lines, got {len(items)}'
print(f'[OK] Verified gemma_26b_fs5_test_pred.txt: {len(items)} valid SemEval-V2 lines')
"

touch "${LOG_DIR}/llm_fs5_ha1_done.flag"
echo "[$(date -Is)] GEMMA 5-SHOT V2 H-A1 COMPLETED"
