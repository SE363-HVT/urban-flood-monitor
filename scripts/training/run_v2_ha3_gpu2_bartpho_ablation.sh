#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="/home/counting/Workspaces/ryan/RadiNet"
PYTHON_BIN="/home/counting/anaconda3/envs/ryan_env/bin/python"
BARTPHO_SCRIPT="${REPO_ROOT}/AI/bartpho/syllable_base/semeval_v2/finetune/tune_and_train_bartpho_semeval_v2.py"

MAIN_DIR="${REPO_ROOT}/results/v2_experiments/main_table"
OUT_DIR="${REPO_ROOT}/results/v2_experiments/ablation_6dirs"
LOG_DIR="${OUT_DIR}/logs"
mkdir -p "${LOG_DIR}"

# Strictly bind to physical GPU 2 by UUID (AVOID GPU 1 which is in ERR!)
export CUDA_VISIBLE_DEVICES="GPU-40888ad5-fe5d-17c8-a236-4b0fd1d97e6f"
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
    if [[ -f "${MAIN_DIR}/bartpho_syllable_${tag}_${ext}" ]]; then
      cp -f "${MAIN_DIR}/bartpho_syllable_${tag}_${ext}" "${OUT_DIR}/bartpho_syllable_${tag}_${ext}"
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
  echo "[$(date -Is)] === [GPU 2 | H-A3] ${idx}/${total}: BARTpho-syllable (surface) on ${data_subdir} ==="
  "${PYTHON_BIN}" -u "${BARTPHO_SCRIPT}" \
    --data_dir "${REPO_ROOT}/data/processed/${data_subdir}" \
    --checkpoints_dir "${REPO_ROOT}/AI/bartpho/syllable_base/semeval_v2/finetune/checkpoints_v2_ha3_${tag}" \
    --output_report "${OUT_DIR}/bartpho_syllable_${tag}_metrics.json" \
    --save_predictions AUTO \
    --save_semeval_txt "${OUT_DIR}/bartpho_syllable_${tag}_test_pred.txt" \
    --save_dev_pred_txt "${OUT_DIR}/bartpho_syllable_${tag}_dev_pred.txt" \
    --target_mode surface \
    --num_beams 4 \
    --seed 42 \
    --device cuda 2>&1 | tee "${LOG_DIR}/bartpho_syllable_${tag}.log"
  verify_pred_txt "${OUT_DIR}/bartpho_syllable_${tag}_test_pred.txt"
  verify_pred_txt "${OUT_DIR}/bartpho_syllable_${tag}_dev_pred.txt"
done

touch "${LOG_DIR}/gpu2_ha3_bartpho_done.flag"
echo "[$(date -Is)] ALL GPU 2 H-A3 RUNS (BARTpho-syllable 6-dir ablation) COMPLETED"
