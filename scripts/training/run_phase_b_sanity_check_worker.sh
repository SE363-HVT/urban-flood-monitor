#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -lt 4 ]; then
  echo "Usage: $0 <worker_name> <gpu_uuid> <xlm_roberta_base|mt5_base> <dataset1> [dataset2 ...]"
  exit 1
fi

WORKER_NAME="$1"
GPU_UUID="$2"
MODEL_KEY="$3"
shift 3
DATASETS=("$@")

# Safety guard: NEVER allow GPU 1 (ERR! state)
if [ "${GPU_UUID}" = "GPU-1b262241-392b-cb10-4537-d1120c377aa9" ] || [ "${GPU_UUID}" = "1" ]; then
  echo "[ERROR] Refusing to run on GPU 1 (hardware ERR! state)."
  exit 2
fi

REPO_ROOT="/home/counting/Workspaces/ryan/RadiNet"
PYTHON_BIN="/home/counting/anaconda3/envs/ryan_env/bin/python"
XLMR_SCRIPT="${REPO_ROOT}/AI/xlm_roberta/base/semeval_v2/finetune/tune_and_train_xlm_roberta_semeval_v2.py"
MT5_SCRIPT="${REPO_ROOT}/AI/mt5/base/semeval_v2/finetune/tune_and_train_mt5_semeval_v2.py"

DATA_ROOT="${REPO_ROOT}/data/external/semeval_aste_v2"
OUT_DIR="${REPO_ROOT}/results/v2_experiments/phase_b/sanity_check_semeval"
LOG_DIR="${OUT_DIR}/logs"
mkdir -p "${OUT_DIR}" "${LOG_DIR}"

export CUDA_VISIBLE_DEVICES="${GPU_UUID}"
export PYTHONUNBUFFERED=1
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True

cd "${REPO_ROOT}"
DATA_COMMIT="$(git rev-parse HEAD)"

verify_and_stamp() {
  local metrics_json="$1"
  local data_dir="$2"
  local test_pred="$3"
  local dev_pred="$4"
  local ckpt_dir="$5"
  local ds_tag="$6"
  local model_key="$7"
  "${PYTHON_BIN}" - "$metrics_json" "$data_dir" "$test_pred" "$dev_pred" "$ckpt_dir" "$ds_tag" "$model_key" "$DATA_COMMIT" <<'PY'
import hashlib, json, sys
from pathlib import Path
from AI.adapters.semeval_v2_loader import load_semeval_v2_items

metrics_path, data_dir, test_pred, dev_pred, ckpt_dir, ds_tag, model_key, data_commit = sys.argv[1:9]
data_dir_p = Path(data_dir)

expected_dev = len(load_semeval_v2_items(str(data_dir_p / "dev_triplets.txt")))
expected_test = len(load_semeval_v2_items(str(data_dir_p / "test_triplets.txt")))

got_dev = len(load_semeval_v2_items(dev_pred))
got_test = len(load_semeval_v2_items(test_pred))
assert got_dev == expected_dev, f"Dev mismatch: {got_dev} vs {expected_dev}"
assert got_test == expected_test, f"Test mismatch: {got_test} vs {expected_test}"
print(f"[OK] Verified {dev_pred} ({got_dev} lines) and {test_pred} ({got_test} lines)")

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

with open(metrics_path, "r", encoding="utf-8") as f:
    data = json.load(f)

data["phase"] = "phase_b_step23_sanity_check_semeval"
data["model_key"] = model_key
data["dataset"] = ds_tag
data["data_commit"] = data_commit
data["selection_criterion"] = "validation_strict_semeval_triplet_f1"
data["train_sha256"] = sha256_file(data_dir_p / "train_triplets.txt")
data["dev_sha256"] = sha256_file(data_dir_p / "dev_triplets.txt")
data["test_sha256"] = sha256_file(data_dir_p / "test_triplets.txt")
data["dev_predictions_file"] = dev_pred
data["test_predictions_file"] = test_pred
data["checkpoint_dir"] = ckpt_dir

with open(metrics_path, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
print(f"[OK] Stamped provenance into {metrics_path}")
PY
}

idx=0
total=${#DATASETS[@]}
for ds in "${DATASETS[@]}"; do
  idx=$((idx + 1))
  data_dir="${DATA_ROOT}/${ds}"
  metrics_json="${OUT_DIR}/${MODEL_KEY}_${ds}_metrics.json"
  test_pred="${OUT_DIR}/${MODEL_KEY}_${ds}_test_pred.txt"
  dev_pred="${OUT_DIR}/${MODEL_KEY}_${ds}_dev_pred.txt"
  log_file="${LOG_DIR}/${MODEL_KEY}_${ds}.log"

  if [ "${MODEL_KEY}" = "xlm_roberta_base" ]; then
    ckpt_dir="${REPO_ROOT}/AI/xlm_roberta/base/semeval_v2/finetune/checkpoints_v2_sanity_${ds}"
    echo "[$(date -Is)] === [${WORKER_NAME} | ${GPU_UUID}] ${idx}/${total}: XLM-RoBERTa-base on SemEval ${ds} ==="
    "${PYTHON_BIN}" -u "${XLMR_SCRIPT}" \
      --data_dir "${data_dir}" \
      --checkpoints_dir "${ckpt_dir}" \
      --output_report "${metrics_json}" \
      --save_predictions "${OUT_DIR}/${MODEL_KEY}_${ds}_predictions.jsonl" \
      --save_semeval_txt "${test_pred}" \
      --save_dev_pred_txt "${dev_pred}" \
      --n_trials 3 \
      --trial_epochs 5 \
      --final_epochs 25 \
      --final_patience 5 \
      --max_len 256 \
      --seed 42 \
      --no_archive \
      --version "sanity_${ds}" \
      --device cuda 2>&1 | tee "${log_file}"
  elif [ "${MODEL_KEY}" = "mt5_base" ]; then
    ckpt_dir="${REPO_ROOT}/AI/mt5/base/semeval_v2/finetune/checkpoints_v2_sanity_${ds}"
    echo "[$(date -Is)] === [${WORKER_NAME} | ${GPU_UUID}] ${idx}/${total}: mT5-base on SemEval ${ds} ==="
    "${PYTHON_BIN}" -u "${MT5_SCRIPT}" \
      --data_dir "${data_dir}" \
      --checkpoints_dir "${ckpt_dir}" \
      --output_report "${metrics_json}" \
      --save_predictions "${OUT_DIR}/${MODEL_KEY}_${ds}_predictions.jsonl" \
      --save_semeval_txt "${test_pred}" \
      --save_dev_pred_txt "${dev_pred}" \
      --n_trials 3 \
      --trial_epochs 5 \
      --final_epochs 25 \
      --final_patience 5 \
      --target_mode surface \
      --num_beams 4 \
      --seed 42 \
      --device cuda 2>&1 | tee "${log_file}"
  else
    echo "[ERROR] Unknown MODEL_KEY: ${MODEL_KEY}"
    exit 4
  fi

  verify_and_stamp "${metrics_json}" "${data_dir}" "${test_pred}" "${dev_pred}" "${ckpt_dir}" "${ds}" "${MODEL_KEY}"
done

touch "${LOG_DIR}/${WORKER_NAME}_done.flag"
echo "[$(date -Is)] === [${WORKER_NAME}] ALL DONE (${total}/${total}) ==="
