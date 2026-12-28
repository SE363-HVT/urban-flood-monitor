#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="/home/counting/Workspaces/ryan/RadiNet"
PYTHON_BIN="/home/counting/anaconda3/envs/ryan_env/bin/python"
PHOBERT_SCRIPT="${REPO_ROOT}/AI/phobert/base_v2/semeval_v2/finetune/tune_and_train_phobert_semeval_v2.py"

MAIN_DIR="${REPO_ROOT}/results/v2_experiments/main_table"
OUT_DIR="${REPO_ROOT}/results/v2_experiments/ablation_6dirs"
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

# Reuse real_only and allsyn from H-A1 so all 6 ablation branches live together
for tag in real_only allsyn; do
  for ext in metrics.json test_pred.txt dev_pred.txt predictions.jsonl; do
    if [[ -f "${MAIN_DIR}/phobert_base_v2_${tag}_${ext}" ]]; then
      cp -f "${MAIN_DIR}/phobert_base_v2_${tag}_${ext}" "${OUT_DIR}/phobert_base_v2_${tag}_${ext}"
    fi
  done
done

BRANCHES=(
  "ablation_cda:aste_frozen_v2_ablation_cda"
  "ablation_expert:aste_frozen_v2_ablation_expert"
  "ablation_phase4:aste_frozen_v2_ablation_phase4"
  "real_plus_v3syn:aste_frozen_v2_real_plus_v3syn"
)

idx=0
total=${#BRANCHES[@]}
for entry in "${BRANCHES[@]}"; do
  idx=$((idx + 1))
  tag="${entry%%:*}"
  data_subdir="${entry##*:}"
  echo "[$(date -Is)] === [GPU 0 | H-A3] ${idx}/${total}: PhoBERT-base-v2 on ${data_subdir} ==="
  "${PYTHON_BIN}" -u "${PHOBERT_SCRIPT}" \
    --data_dir "${REPO_ROOT}/data/processed/${data_subdir}" \
    --checkpoints_dir "${REPO_ROOT}/AI/phobert/base_v2/semeval_v2/finetune/checkpoints_v2_ha3_${tag}" \
    --output_report "${OUT_DIR}/phobert_base_v2_${tag}_metrics.json" \
    --save_predictions AUTO \
    --save_semeval_txt "${OUT_DIR}/phobert_base_v2_${tag}_test_pred.txt" \
    --save_dev_pred_txt "${OUT_DIR}/phobert_base_v2_${tag}_dev_pred.txt" \
    --max_len 256 \
    --seed 42 \
    --device cuda 2>&1 | tee "${LOG_DIR}/phobert_base_v2_${tag}.log"
  verify_pred_txt "${OUT_DIR}/phobert_base_v2_${tag}_test_pred.txt"
  verify_pred_txt "${OUT_DIR}/phobert_base_v2_${tag}_dev_pred.txt"
done

touch "${LOG_DIR}/gpu0_ha3_phobert_done.flag"
echo "[$(date -Is)] ALL GPU 0 H-A3 RUNS (PhoBERT-base-v2 6-dir ablation) COMPLETED"
