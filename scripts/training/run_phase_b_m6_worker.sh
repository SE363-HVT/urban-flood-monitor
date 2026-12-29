#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -lt 4 ]; then
  echo "Usage: $0 <worker_name> <gpu_uuid> <phobert_base_v2|bartpho_syllable> <config1> [config2 ...]"
  exit 1
fi

WORKER_NAME="$1"
GPU_UUID="$2"
MODEL_KEY="$3"
shift 3
CONFIGS=("$@")

# Safety guard: NEVER allow GPU 1 (ERR! state)
if [ "${GPU_UUID}" = "GPU-1b262241-392b-cb10-4537-d1120c377aa9" ] || [ "${GPU_UUID}" = "1" ]; then
  echo "[ERROR] Refusing to run on GPU 1 (hardware ERR! state)."
  exit 2
fi

REPO_ROOT="/home/counting/Workspaces/ryan/RadiNet"
PYTHON_BIN="/home/counting/anaconda3/envs/ryan_env/bin/python"
PHOBERT_SCRIPT="${REPO_ROOT}/AI/phobert/base_v2/semeval_v2/finetune/tune_and_train_phobert_semeval_v2.py"
BARTPHO_SCRIPT="${REPO_ROOT}/AI/bartpho/syllable_base/semeval_v2/finetune/tune_and_train_bartpho_semeval_v2.py"

DATA_ROOT="${REPO_ROOT}/results/v2_experiments/phase_b/m6_release_v1"
BENCH_DIR="${REPO_ROOT}/results/v2_experiments/phase_b/benchmark_m6"
LOG_DIR="${BENCH_DIR}/logs"
mkdir -p "${BENCH_DIR}" "${LOG_DIR}"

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
  local cfg_tag="$6"
  local model_key="$7"
  "${PYTHON_BIN}" - "$metrics_json" "$data_dir" "$test_pred" "$dev_pred" "$ckpt_dir" "$cfg_tag" "$model_key" "$DATA_COMMIT" <<'PY'
import hashlib, json, sys
from pathlib import Path
from AI.adapters.semeval_v2_loader import load_semeval_v2_items

metrics_path, data_dir, test_pred, dev_pred, ckpt_dir, cfg_tag, model_key, data_commit = sys.argv[1:9]

for p in (test_pred, dev_pred):
    items = load_semeval_v2_items(p)
    assert len(items) == 688, f"Expected 688 lines in {p}, got {len(items)}"
    print(f"[OK] Verified {p}: {len(items)} valid SemEval-V2 lines")

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

with open(metrics_path, "r", encoding="utf-8") as f:
    data = json.load(f)

data["phase"] = "phase_b_step22_m6"
data["model_key"] = model_key
data["method"] = cfg_tag
data["data_commit"] = data_commit
data["release_id"] = "m6_release_v1"
data["selection_criterion"] = "dev_triplet_strict_f1"
data["train_file"] = str(Path(data_dir) / "train_triplets.txt")
data["train_sha256"] = sha256_file(Path(data_dir) / "train_triplets.txt")
data["dev_sha256"] = sha256_file(Path(data_dir) / "dev_triplets.txt")
data["test_sha256"] = sha256_file(Path(data_dir) / "test_triplets.txt")
data["dev_predictions_file"] = dev_pred
data["test_predictions_file"] = test_pred
data["checkpoint_dir"] = ckpt_dir

for sub in ("best_model/training_meta.json", "best_aste_model/training_meta.json", "training_meta.json"):
    meta_path = Path(ckpt_dir) / sub
    if meta_path.exists():
        with open(meta_path, "r", encoding="utf-8") as mf:
            tmeta = json.load(mf)
        for k in ("best_epoch", "best_dev_f1", "best_val_f1", "best_val_triplet_f1", "epochs", "best_params", "hyperparameters"):
            if k in tmeta:
                data[f"ckpt_{k}"] = tmeta[k]
        break

with open(metrics_path, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
print(f"[OK] Stamped provenance metadata into {metrics_path}")
PY
}

idx=0
total=${#CONFIGS[@]}
for cfg in "${CONFIGS[@]}"; do
  idx=$((idx + 1))
  data_subdir="aste_v2_aug_${cfg}"
  data_dir="${DATA_ROOT}/${data_subdir}"
  if [ ! -f "${data_dir}/train_triplets.txt" ]; then
    echo "[ERROR] Missing dataset: ${data_dir}/train_triplets.txt"
    exit 3
  fi

  metrics_json="${BENCH_DIR}/${MODEL_KEY}_${cfg}_metrics.json"
  test_pred="${BENCH_DIR}/${MODEL_KEY}_${cfg}_test_pred.txt"
  dev_pred="${BENCH_DIR}/${MODEL_KEY}_${cfg}_dev_pred.txt"
  log_file="${LOG_DIR}/${MODEL_KEY}_${cfg}.log"

  if [ "${MODEL_KEY}" = "phobert_base_v2" ]; then
    ckpt_dir="${REPO_ROOT}/AI/phobert/base_v2/semeval_v2/finetune/checkpoints_v2_phaseb_${cfg}"
    echo "[$(date -Is)] === [${WORKER_NAME} | ${GPU_UUID}] ${idx}/${total}: PhoBERT-base-v2 on ${data_subdir} ==="
    "${PYTHON_BIN}" -u "${PHOBERT_SCRIPT}" \
      --data_dir "${data_dir}" \
      --checkpoints_dir "${ckpt_dir}" \
      --output_report "${metrics_json}" \
      --save_predictions AUTO \
      --save_semeval_txt "${test_pred}" \
      --save_dev_pred_txt "${dev_pred}" \
      --max_len 256 \
      --seed 42 \
      --device cuda 2>&1 | tee "${log_file}"
  elif [ "${MODEL_KEY}" = "bartpho_syllable" ]; then
    ckpt_dir="${REPO_ROOT}/AI/bartpho/syllable_base/semeval_v2/finetune/checkpoints_v2_phaseb_${cfg}"
    echo "[$(date -Is)] === [${WORKER_NAME} | ${GPU_UUID}] ${idx}/${total}: BARTpho-syllable (surface) on ${data_subdir} ==="
    "${PYTHON_BIN}" -u "${BARTPHO_SCRIPT}" \
      --data_dir "${data_dir}" \
      --checkpoints_dir "${ckpt_dir}" \
      --output_report "${metrics_json}" \
      --save_predictions AUTO \
      --save_semeval_txt "${test_pred}" \
      --save_dev_pred_txt "${dev_pred}" \
      --target_mode surface \
      --num_beams 4 \
      --seed 42 \
      --device cuda 2>&1 | tee "${log_file}"
  else
    echo "[ERROR] Unknown model key: ${MODEL_KEY}"
    exit 4
  fi

  verify_and_stamp "${metrics_json}" "${data_dir}" "${test_pred}" "${dev_pred}" "${ckpt_dir}" "${cfg}" "${MODEL_KEY}"
done

touch "${LOG_DIR}/${WORKER_NAME}_done.flag"
echo "[$(date -Is)] ALL RUNS FOR ${WORKER_NAME} COMPLETED"
