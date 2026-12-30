#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -lt 4 ]; then
  echo "Usage: $0 <worker_name> <gpu_uuid> <phobert_base_v2|bartpho_syllable> <H1|H2|...> [H2 ...]"
  exit 1
fi

WORKER_NAME="$1"
GPU_UUID="$2"
MODEL_KEY="$3"
shift 3
BRANCHES=("$@")

# Safety guard: NEVER allow GPU 1 (hardware ERR! state)
if [ "${GPU_UUID}" = "GPU-1b262241-392b-cb10-4537-d1120c377aa9" ] || [ "${GPU_UUID}" = "1" ]; then
  echo "[ERROR] Refusing to run on GPU 1 (hardware ERR! state)."
  exit 2
fi

REPO_ROOT="/home/counting/Workspaces/ryan/RadiNet"
PYTHON_BIN="/home/counting/anaconda3/envs/ryan_env/bin/python"
PHOBERT_SCRIPT="${REPO_ROOT}/AI/phobert/base_v2/semeval_v2/finetune/tune_and_train_phobert_semeval_v2.py"
BARTPHO_SCRIPT="${REPO_ROOT}/AI/bartpho/syllable_base/semeval_v2/finetune/tune_and_train_bartpho_semeval_v2.py"

DATA_ROOT="${REPO_ROOT}/results/v2_experiments/phase_b/h24_v1/sets"
MANIFEST_PATH="${REPO_ROOT}/results/v2_experiments/phase_b/h24_v1/manifest.json"
BENCH_DIR="${REPO_ROOT}/results/v2_experiments/phase_b/benchmark_h1_h6"
LOG_DIR="${BENCH_DIR}/logs"
mkdir -p "${BENCH_DIR}" "${LOG_DIR}"

export CUDA_VISIBLE_DEVICES="${GPU_UUID}"
export PYTHONUNBUFFERED=1
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
export OMP_NUM_THREADS=4
export TOKENIZERS_PARALLELISM=false

cd "${REPO_ROOT}"

preflight_check() {
  local branch="$1"
  local data_dir="$2"
  "${PYTHON_BIN}" - "$branch" "$data_dir" "$MANIFEST_PATH" <<'PY'
import hashlib, json, sys
from pathlib import Path
from AI.adapters.semeval_v2_loader import load_semeval_v2_items

branch, data_dir, manifest_path = sys.argv[1:4]
manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
info = manifest["sets"][branch]

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

for fname, expected_sha in info["files"].items():
    p = Path(data_dir) / fname
    assert p.is_file(), f"Missing {p}"
    assert sha256_file(p) == expected_sha, f"SHA-256 mismatch for {p}"

train_items = load_semeval_v2_items(str(Path(data_dir) / "train_triplets.txt"))
dev_items = load_semeval_v2_items(str(Path(data_dir) / "dev_triplets.txt"))
test_items = load_semeval_v2_items(str(Path(data_dir) / "test_triplets.txt"))

assert len(train_items) == info["train"]
assert len(dev_items) == info["dev"] == 688
assert len(test_items) == info["test"] == 688
print(f"[PREFLIGHT OK] {branch}: train={len(train_items)}, dev={len(dev_items)}, test={len(test_items)}, SHA-256 matched")
PY
}

idx=0
total=${#BRANCHES[@]}
for branch in "${BRANCHES[@]}"; do
  idx=$((idx + 1))
  branch_lower="$(echo "${branch}" | tr '[:upper:]' '[:lower:]')"
  data_dir="${DATA_ROOT}/${branch}"

  preflight_check "${branch}" "${data_dir}"

  metrics_json="${BENCH_DIR}/${MODEL_KEY}_${branch_lower}_metrics.json"
  test_pred="${BENCH_DIR}/${MODEL_KEY}_${branch_lower}_test_pred.txt"
  dev_pred="${BENCH_DIR}/${MODEL_KEY}_${branch_lower}_dev_pred.txt"
  log_file="${LOG_DIR}/${MODEL_KEY}_${branch_lower}.log"

  if [ "${MODEL_KEY}" = "phobert_base_v2" ]; then
    ckpt_dir="${REPO_ROOT}/AI/phobert/base_v2/semeval_v2/finetune/checkpoints_v2_phaseb_h24_${branch_lower}"
    echo "[$(date -Is)] === [${WORKER_NAME} | ${GPU_UUID}] ${idx}/${total}: PhoBERT-base-v2 on ${branch} ==="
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
    ckpt_dir="${REPO_ROOT}/AI/bartpho/syllable_base/semeval_v2/finetune/checkpoints_v2_phaseb_h24_${branch_lower}"
    echo "[$(date -Is)] === [${WORKER_NAME} | ${GPU_UUID}] ${idx}/${total}: BARTpho-syllable (surface) on ${branch} ==="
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

  "${PYTHON_BIN}" -m scripts.eval.stamp_phase_b_h24 \
    "${metrics_json}" "${data_dir}" "${test_pred}" "${dev_pred}" "${ckpt_dir}" "${branch}" "${MODEL_KEY}" "${GPU_UUID}"
done

touch "${LOG_DIR}/${WORKER_NAME}_done.flag"
echo "[$(date -Is)] ALL RUNS FOR ${WORKER_NAME} COMPLETED"
