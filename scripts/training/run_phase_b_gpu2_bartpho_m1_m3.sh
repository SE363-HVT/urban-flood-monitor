#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="/home/counting/Workspaces/ryan/RadiNet"
PYTHON_BIN="/home/counting/anaconda3/envs/ryan_env/bin/python"
BARTPHO_SCRIPT="${REPO_ROOT}/AI/bartpho/syllable_base/semeval_v2/finetune/tune_and_train_bartpho_semeval_v2.py"

DATA_ROOT="${REPO_ROOT}/data/processed/thu_nhan_b_v1"
DEV_OUT_DIR="${REPO_ROOT}/results/v2_experiments/phase_b/dev_from_hung"
BENCH_DIR="${REPO_ROOT}/results/v2_experiments/phase_b/benchmark_m1_m5"
LOG_DIR="${BENCH_DIR}/logs"
mkdir -p "${DEV_OUT_DIR}" "${BENCH_DIR}" "${LOG_DIR}"

# Strictly bind to physical GPU 2 by UUID (AVOID GPU 1 which is in ERR!)
export CUDA_VISIBLE_DEVICES="GPU-40888ad5-fe5d-17c8-a236-4b0fd1d97e6f"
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
  local method_tag="$6"
  "${PYTHON_BIN}" - "$metrics_json" "$data_dir" "$test_pred" "$dev_pred" "$ckpt_dir" "$method_tag" "$DATA_COMMIT" <<'PY'
import hashlib, json, sys
from pathlib import Path
from AI.adapters.semeval_v2_loader import load_semeval_v2_items

metrics_path, data_dir, test_pred, dev_pred, ckpt_dir, method_tag, data_commit = sys.argv[1:8]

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

data["phase"] = "phase_b_step22_m1_m5"
data["method"] = method_tag
data["data_commit"] = data_commit
data["release_id"] = "cdf75a6de13a7f86"
data["selection_criterion"] = "dev_triplet_strict_f1"
data["train_file"] = str(Path(data_dir) / "train_triplets.txt")
data["train_sha256"] = sha256_file(Path(data_dir) / "train_triplets.txt")
data["dev_sha256"] = sha256_file(Path(data_dir) / "dev_triplets.txt")
data["test_sha256"] = sha256_file(Path(data_dir) / "test_triplets.txt")
data["dev_predictions_file"] = dev_pred

meta_path = Path(ckpt_dir) / "training_meta.json"
if meta_path.exists():
    with open(meta_path, "r", encoding="utf-8") as mf:
        tmeta = json.load(mf)
    for k in ("best_epoch", "best_dev_f1", "best_val_f1", "epochs", "learning_rate", "batch_size"):
        if k in tmeta:
            data[f"ckpt_{k}"] = tmeta[k]

with open(metrics_path, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
print(f"[OK] Stamped provenance metadata into {metrics_path}")
PY
}

BRANCHES=(
  "m1:aste_v2_aug_m1"
  "m2_short:aste_v2_aug_m2_short"
  "m3:aste_v2_aug_m3"
)

idx=0
total=${#BRANCHES[@]}
for entry in "${BRANCHES[@]}"; do
  idx=$((idx + 1))
  tag="${entry%%:*}"
  data_subdir="${entry##*:}"
  data_dir="${DATA_ROOT}/${data_subdir}"
  ckpt_dir="${REPO_ROOT}/AI/bartpho/syllable_base/semeval_v2/finetune/checkpoints_v2_phaseb_${tag}"
  metrics_json="${BENCH_DIR}/bartpho_syllable_${tag}_metrics.json"
  test_pred="${BENCH_DIR}/bartpho_syllable_${tag}_test_pred.txt"
  dev_pred="${DEV_OUT_DIR}/bartpho_syllable_${tag}_dev_pred.txt"

  echo "[$(date -Is)] === [GPU 2 | Phase B] ${idx}/${total}: BARTpho-syllable (surface) on ${data_subdir} ==="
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
    --device cuda 2>&1 | tee "${LOG_DIR}/bartpho_syllable_${tag}.log"

  verify_and_stamp "${metrics_json}" "${data_dir}" "${test_pred}" "${dev_pred}" "${ckpt_dir}" "${tag}"
done

touch "${LOG_DIR}/gpu2_phaseb_bartpho_m1_m3_done.flag"
echo "[$(date -Is)] ALL GPU 2 PHASE B RUNS (BARTpho-syllable M1-M3) COMPLETED"
