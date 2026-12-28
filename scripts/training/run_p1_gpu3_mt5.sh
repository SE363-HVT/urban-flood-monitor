#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="/home/counting/Workspaces/ryan/RadiNet"
PYTHON_BIN="/home/counting/anaconda3/envs/ryan_env/bin/python"
SCRIPT="${REPO_ROOT}/AI/mt5/base/semeval_v2/finetune/tune_and_train_mt5_semeval_v2.py"
BOOT_SCRIPT="${REPO_ROOT}/scripts/benchmarks/bootstrap_significance.py"
P0_DIR="${REPO_ROOT}/AI/results/p0"
P1_DIR="${REPO_ROOT}/AI/results/p1"
LOG_DIR="${P1_DIR}/logs"
mkdir -p "${LOG_DIR}"

# Strictly bind to physical GPU 3 by UUID (GPU 0 is busy, GPU 1 is in ERR!)
export CUDA_VISIBLE_DEVICES="GPU-17220462-c4da-32ae-f317-0c0e97d6e63e"
export PYTHONUNBUFFERED=1
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True

cd "${REPO_ROOT}"

echo "[$(date -Is)] Starting P1 mT5-base (surface) on aste_frozen_real_only (GPU 3)"
"${PYTHON_BIN}" -u "${SCRIPT}" \
  --data_dir "${REPO_ROOT}/data/processed/aste_frozen_real_only" \
  --checkpoints_dir "${REPO_ROOT}/AI/mt5/base/semeval_v2/finetune/checkpoints_p1_real_only" \
  --output_report "${P1_DIR}/p1_mt5_real_only_report.json" \
  --save_predictions "${P1_DIR}/p1_mt5_real_only_predictions.jsonl" \
  --target_mode surface \
  --num_beams 4 \
  --seed 42 \
  --device cuda 2>&1 | tee "${LOG_DIR}/p1_mt5_real_only.log"

echo "[$(date -Is)] Starting P1 mT5-base (surface) on aste_frozen_real_plus_allsyn (GPU 3)"
"${PYTHON_BIN}" -u "${SCRIPT}" \
  --data_dir "${REPO_ROOT}/data/processed/aste_frozen_real_plus_allsyn" \
  --checkpoints_dir "${REPO_ROOT}/AI/mt5/base/semeval_v2/finetune/checkpoints_p1_real_plus_allsyn" \
  --output_report "${P1_DIR}/p1_mt5_real_plus_allsyn_report.json" \
  --save_predictions "${P1_DIR}/p1_mt5_real_plus_allsyn_predictions.jsonl" \
  --target_mode surface \
  --num_beams 4 \
  --seed 42 \
  --device cuda 2>&1 | tee "${LOG_DIR}/p1_mt5_real_plus_allsyn.log"

touch "${LOG_DIR}/gpu3_p1_mt5_done.flag"
echo "[$(date -Is)] ALL GPU 3 MT5 P1 RUNS COMPLETED"

echo "[$(date -Is)] Waiting for GPU 2 ViT5 runs to finish before running P1 bootstrap..."
while [[ ! -f "${LOG_DIR}/gpu2_p1_vit5_done.flag" ]]; do
  sleep 15
done

echo "[$(date -Is)] Starting P1 Seq2Seq vs Encoder/LLM Paired Bootstrap Significance"
"${PYTHON_BIN}" -u "${BOOT_SCRIPT}" \
  --system "ViT5_RealOnly=${P1_DIR}/p1_vit5_real_only_predictions.jsonl" \
  --system "ViT5_AllSyn=${P1_DIR}/p1_vit5_real_plus_allsyn_predictions.jsonl" \
  --system "mT5_RealOnly=${P1_DIR}/p1_mt5_real_only_predictions.jsonl" \
  --system "mT5_AllSyn=${P1_DIR}/p1_mt5_real_plus_allsyn_predictions.jsonl" \
  --system "PhoBERT_RealOnly=${P0_DIR}/p0_1_phobert_real_only_predictions.jsonl" \
  --system "PhoBERT_AllSyn=${P0_DIR}/p0_4_phobert_real_plus_allsyn_predictions.jsonl" \
  --system "XLMR_RealOnly=${P0_DIR}/p0_2_xlmr_real_only_predictions.jsonl" \
  --system "XLMR_AllSyn=${P0_DIR}/p0_3_xlmr_real_plus_allsyn_predictions.jsonl" \
  --system "Gemma_5shot=${REPO_ROOT}/AI/llm/gemma_26b/test/predictions_frozen_test_fs5.jsonl" \
  --pair ViT5_AllSyn ViT5_RealOnly \
  --pair mT5_AllSyn mT5_RealOnly \
  --pair ViT5_AllSyn PhoBERT_AllSyn \
  --pair mT5_AllSyn PhoBERT_AllSyn \
  --pair ViT5_AllSyn mT5_AllSyn \
  --pair ViT5_RealOnly PhoBERT_RealOnly \
  --pair mT5_RealOnly PhoBERT_RealOnly \
  --pair ViT5_AllSyn Gemma_5shot \
  --provenance "${REPO_ROOT}/data/processed/aste_frozen_real_only/provenance_metadata.jsonl" \
  --n_bootstrap 10000 \
  --seed 42 \
  --output_json "${P1_DIR}/p1_seq2seq_bootstrap.json" \
  --output_md "${P1_DIR}/p1_seq2seq_bootstrap.md" \
  --output_tex "${P1_DIR}/p1_seq2seq_bootstrap.tex" 2>&1 | tee "${LOG_DIR}/p1_bootstrap.log"

echo "[$(date -Is)] P1 SEQ2SEQ BOOTSTRAP COMPLETED"
