#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="/home/counting/Workspaces/ryan/RadiNet"
PYTHON_BIN="/home/counting/anaconda3/envs/ryan_env/bin/python"
SCRIPT="${REPO_ROOT}/AI/xlm_roberta/base/semeval_v2/finetune/tune_and_train_xlm_roberta_semeval_v2.py"
BOOT_SCRIPT="${REPO_ROOT}/scripts/benchmarks/bootstrap_significance.py"
LOG_DIR="${REPO_ROOT}/AI/results/p0/logs"
P0_DIR="${REPO_ROOT}/AI/results/p0"
mkdir -p "${LOG_DIR}"

# Strictly bind to physical GPU 3 by UUID (GPU 0 is busy, GPU 1 is in ERR!)
export CUDA_VISIBLE_DEVICES="GPU-17220462-c4da-32ae-f317-0c0e97d6e63e"
export PYTHONUNBUFFERED=1

cd "${REPO_ROOT}"

echo "[$(date -Is)] Starting P0.2: XLM-RoBERTa-base on aste_frozen_real_only (GPU 3)"
"${PYTHON_BIN}" -u "${SCRIPT}" \
  --data_dir "${REPO_ROOT}/data/processed/aste_frozen_real_only" \
  --checkpoints_dir "${REPO_ROOT}/AI/xlm_roberta/base/semeval_v2/finetune/checkpoints_p0_real_only" \
  --output_report "${P0_DIR}/p0_2_xlmr_real_only_report.json" \
  --save_predictions "${P0_DIR}/p0_2_xlmr_real_only_predictions.jsonl" \
  --version "p0_real_only" \
  --no_archive \
  --max_len 256 \
  --seed 42 \
  --device cuda 2>&1 | tee "${LOG_DIR}/p0_2_xlmr_real_only.log"

echo "[$(date -Is)] Starting P0.3: XLM-RoBERTa-base on aste_frozen_real_plus_allsyn (GPU 3)"
"${PYTHON_BIN}" -u "${SCRIPT}" \
  --data_dir "${REPO_ROOT}/data/processed/aste_frozen_real_plus_allsyn" \
  --checkpoints_dir "${REPO_ROOT}/AI/xlm_roberta/base/semeval_v2/finetune/checkpoints_p0_real_plus_allsyn" \
  --output_report "${P0_DIR}/p0_3_xlmr_real_plus_allsyn_report.json" \
  --save_predictions "${P0_DIR}/p0_3_xlmr_real_plus_allsyn_predictions.jsonl" \
  --version "p0_real_plus_allsyn" \
  --no_archive \
  --max_len 256 \
  --seed 42 \
  --device cuda 2>&1 | tee "${LOG_DIR}/p0_3_xlmr_real_plus_allsyn.log"

echo "[$(date -Is)] Starting P0.6: XLM-RoBERTa-base on aste_frozen_real_plus_v3syn (GPU 3)"
"${PYTHON_BIN}" -u "${SCRIPT}" \
  --data_dir "${REPO_ROOT}/data/processed/aste_frozen_real_plus_v3syn" \
  --checkpoints_dir "${REPO_ROOT}/AI/xlm_roberta/base/semeval_v2/finetune/checkpoints_p0_real_plus_v3syn" \
  --output_report "${P0_DIR}/p0_6_xlmr_real_plus_v3syn_report.json" \
  --save_predictions "${P0_DIR}/p0_6_xlmr_real_plus_v3syn_predictions.jsonl" \
  --version "p0_real_plus_v3syn" \
  --no_archive \
  --max_len 256 \
  --seed 42 \
  --device cuda 2>&1 | tee "${LOG_DIR}/p0_6_xlmr_real_plus_v3syn.log"

touch "${LOG_DIR}/gpu3_p0_done.flag"
echo "[$(date -Is)] ALL GPU 3 XLM-R P0 RUNS COMPLETED"

echo "[$(date -Is)] Waiting for GPU 2 PhoBERT runs to finish before running P0.8 bootstrap..."
while [[ ! -f "${LOG_DIR}/gpu2_p0_done.flag" ]]; do
  sleep 15
done

echo "[$(date -Is)] Starting P0.8: Paired Bootstrap Significance across P0.1-P0.7"
"${PYTHON_BIN}" -u "${BOOT_SCRIPT}" \
  --system "P0.1_PhoBERT_RealOnly=${P0_DIR}/p0_1_phobert_real_only_predictions.jsonl" \
  --system "P0.2_XLMR_RealOnly=${P0_DIR}/p0_2_xlmr_real_only_predictions.jsonl" \
  --system "P0.3_XLMR_AllSyn=${P0_DIR}/p0_3_xlmr_real_plus_allsyn_predictions.jsonl" \
  --system "P0.4_PhoBERT_AllSyn=${P0_DIR}/p0_4_phobert_real_plus_allsyn_predictions.jsonl" \
  --system "P0.5_PhoBERT_v3Syn=${P0_DIR}/p0_5_phobert_real_plus_v3syn_predictions.jsonl" \
  --system "P0.6_XLMR_v3Syn=${P0_DIR}/p0_6_xlmr_real_plus_v3syn_predictions.jsonl" \
  --system "P0.7_Heuristic=${P0_DIR}/heuristic_frozen_real_only_predictions.jsonl" \
  --pair P0.4_PhoBERT_AllSyn P0.1_PhoBERT_RealOnly \
  --pair P0.3_XLMR_AllSyn P0.2_XLMR_RealOnly \
  --pair P0.3_XLMR_AllSyn P0.4_PhoBERT_AllSyn \
  --pair P0.2_XLMR_RealOnly P0.1_PhoBERT_RealOnly \
  --pair P0.5_PhoBERT_v3Syn P0.1_PhoBERT_RealOnly \
  --pair P0.6_XLMR_v3Syn P0.2_XLMR_RealOnly \
  --pair P0.1_PhoBERT_RealOnly P0.7_Heuristic \
  --pair P0.2_XLMR_RealOnly P0.7_Heuristic \
  --provenance "${REPO_ROOT}/data/processed/aste_frozen_real_only/provenance_metadata.jsonl" \
  --n_bootstrap 10000 \
  --seed 42 \
  --output_json "${P0_DIR}/p0_bootstrap_significance.json" \
  --output_md "${P0_DIR}/p0_bootstrap_significance.md" \
  --output_tex "${P0_DIR}/p0_bootstrap_significance.tex" 2>&1 | tee "${LOG_DIR}/p0_8_bootstrap.log"

echo "[$(date -Is)] P0.8 BOOTSTRAP SIGNIFICANCE COMPLETED"
