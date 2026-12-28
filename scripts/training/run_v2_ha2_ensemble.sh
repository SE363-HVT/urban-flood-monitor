#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="/home/counting/Workspaces/ryan/RadiNet"
PYTHON_BIN="/home/counting/anaconda3/envs/ryan_env/bin/python"
SCRIPT="${REPO_ROOT}/scripts/benchmarks/evaluate_ensemble_phobert_bartpho.py"

MAIN_DIR="${REPO_ROOT}/results/v2_experiments/main_table"
OUT_DIR="${REPO_ROOT}/results/v2_experiments/classic_and_ensemble"
LOG_DIR="${OUT_DIR}/logs"
mkdir -p "${LOG_DIR}"

DEV_GOLD="${REPO_ROOT}/data/processed/aste_frozen_v2_real_only/dev_triplets.txt"
TEST_GOLD="${REPO_ROOT}/data/processed/aste_frozen_v2_real_only/test_triplets.txt"

cd "${REPO_ROOT}"

echo "[$(date -Is)] === [H-A2] 1/2: Ensemble PhoBERT + BARTpho (real_only) ==="
"${PYTHON_BIN}" -u "${SCRIPT}" \
  --dev_gold "${DEV_GOLD}" \
  --test_gold "${TEST_GOLD}" \
  --phobert_dev_pred "${MAIN_DIR}/phobert_base_v2_real_only_dev_pred.txt" \
  --bartpho_dev_pred "${MAIN_DIR}/bartpho_syllable_real_only_dev_pred.txt" \
  --phobert_test_pred "${MAIN_DIR}/phobert_base_v2_real_only_test_pred.txt" \
  --bartpho_test_pred "${MAIN_DIR}/bartpho_syllable_real_only_test_pred.txt" \
  --output_report "${OUT_DIR}/ensemble_phobert_bartpho_real_only_metrics.json" \
  --save_semeval_txt "${OUT_DIR}/ensemble_phobert_bartpho_real_only_test_pred.txt" \
  --save_predictions AUTO 2>&1 | tee "${LOG_DIR}/ensemble_real_only.log"

echo "[$(date -Is)] === [H-A2] 2/2: Ensemble PhoBERT + BARTpho (allsyn) ==="
"${PYTHON_BIN}" -u "${SCRIPT}" \
  --dev_gold "${DEV_GOLD}" \
  --test_gold "${TEST_GOLD}" \
  --phobert_dev_pred "${MAIN_DIR}/phobert_base_v2_allsyn_dev_pred.txt" \
  --bartpho_dev_pred "${MAIN_DIR}/bartpho_syllable_allsyn_dev_pred.txt" \
  --phobert_test_pred "${MAIN_DIR}/phobert_base_v2_allsyn_test_pred.txt" \
  --bartpho_test_pred "${MAIN_DIR}/bartpho_syllable_allsyn_test_pred.txt" \
  --output_report "${OUT_DIR}/ensemble_phobert_bartpho_allsyn_metrics.json" \
  --save_semeval_txt "${OUT_DIR}/ensemble_phobert_bartpho_allsyn_test_pred.txt" \
  --save_predictions AUTO 2>&1 | tee "${LOG_DIR}/ensemble_allsyn.log"

touch "${LOG_DIR}/ensemble_ha2_done.flag"
echo "[$(date -Is)] ALL ENSEMBLE H-A2 RUNS COMPLETED"
