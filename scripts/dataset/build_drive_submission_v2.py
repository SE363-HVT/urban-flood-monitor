#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
scripts/dataset/build_drive_submission_v2.py
--------------------------------------------------------------------------------
Assembles a complete, self-contained, PII-safe Google Drive submission folder
containing ALL verified deliverables from BOTH Trần Minh Thuận & Phan Huỳnh Hưng:
  D:\SE363_RAWDATA\drive_submission_v2_30122026\Nhóm 9\

Guarantees:
- Preserves the 18/12/2026 Progress Slide byte-for-byte identical (never altered).
- Zero broken internal Markdown links across the entire Drive package.
- Accurate README runbook using `scripts.benchmarks.install_ha1` & `verify_ha1 --activate`.
- Exact locked Stage-0 numbers (31,16% Strict / 49,32% IoU-50 / 71,92% Relaxed).
- Bundles runtime simulation & verify_ha1 reference files in `00_SourceCode_RadiNet_v2_Clean.zip`.
- Generates SHA-256 Checksum Manifest & Experiment Version Registry (.md + .json).
- Runs automated secret/PII scan AND relative link auditor before completing.
"""

import hashlib
import json
import re
import shutil
import subprocess
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STAGE_ROOT = ROOT / "drive_submission_v2_30122026"
TARGET = STAGE_ROOT / "Nhóm 9"
PCD = TARGET / "Project_Code_Dataset"

HA1_REPO = "RyanWithIT/radinet-v2-ha-checkpoints"
HA1_REV = "a602095b4582e59945a3b2e4c877cb5a15956bdb"
GITHUB_REPO = "https://github.com/SE363-HVT/urban-flood-monitor"
DRIVE_URL = "https://drive.google.com/drive/folders/18SWXYeYt5JnVMI9tUMfVIoZ5hS_yb8e7"


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def md5_file(p: Path) -> str:
    h = hashlib.md5()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().lower()


def copy_file(src: Path, dst: Path):
    if not src.exists():
        raise FileNotFoundError(f"Missing required source file: {src}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def copy_dir(src: Path, dst: Path, ignore_patterns=()):
    if not src.exists():
        raise FileNotFoundError(f"Missing required source dir: {src}")
    if dst.exists():
        shutil.rmtree(dst)
    ignore = shutil.ignore_patterns(*ignore_patterns) if ignore_patterns else None
    shutil.copytree(src, dst, ignore=ignore)


def git_cmd(args: list[str], fallback: str = "unknown") -> str:
    try:
        return subprocess.check_output(["git"] + args, cwd=ROOT, text=True).strip()
    except Exception:
        return fallback


def build_clean_source_zip(dst_zip: Path) -> int:
    """Pack complete clean source code of both Thuận & Hưng plus small essential
    runtime JSONs (GIS units, CSGT hotspots, simulation pool, verify_ha1 dev refs)
    excluding secrets, weights, caches, sqlite binaries, and private files."""
    include_dirs = ["bigdata", "pipeline", "dashboard", "core", "AI", "scripts", "tests"]
    include_root_files = [
        "README.md",
        "requirements.txt",
        "run_demo.ps1",
        ".env.example",
        ".gitignore",
    ]
    # Small runtime & verification data files so ZIP users can run both Simulation Mode
    # and `python -B -m scripts.benchmarks.verify_ha1 --activate` out of the box.
    include_extra_files = [
        "data/hcmc_168_administrative_units.json",
        "data/csgt_122_flood_hotspots.json",
        "data/gazetteer_dynamic_cache.json",
        "data/processed/hcmc_flood_annotated_v1.json",
        "data/processed/aste_frozen_v2_real_only/dev_triplets.txt",
        "results/v2_experiments/main_table/phobert_base_v2_allsyn_dev_pred.txt",
        "results/v2_experiments/main_table/bartpho_syllable_allsyn_dev_pred.txt",
    ]
    skip_dir_names = {
        "__pycache__", ".git", ".venv", "local_ha", "checkpoints", "logs",
        "node_modules", "scratch", "thu_nhan_json",
    }
    skip_exts = {".pyc", ".pyo", ".pt", ".pth", ".bin", ".safetensors", ".zip", ".log", ".sqlite3", ".db"}
    skip_names = {".env", "apify_token_pool.json", "human_decisions.json", "build_se363_script_pdf.py"}

    dst_zip.parent.mkdir(parents=True, exist_ok=True)
    added: set[str] = set()
    with zipfile.ZipFile(dst_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for rf in include_root_files + include_extra_files:
            p = ROOT / rf
            if p.exists() and p.is_file():
                arc = rf.replace("\\", "/")
                if arc not in added:
                    zf.write(p, arcname=arc)
                    added.add(arc)
        for dname in include_dirs:
            dpath = ROOT / dname
            if not dpath.exists():
                continue
            for p in sorted(dpath.rglob("*")):
                if not p.is_file():
                    continue
                rel = p.relative_to(ROOT)
                if any(part in skip_dir_names for part in rel.parts):
                    continue
                if p.suffix.lower() in skip_exts or p.name in skip_names:
                    continue
                if p.name.startswith(".env") and p.name != ".env.example":
                    continue
                arc = str(rel).replace("\\", "/")
                if arc not in added:
                    zf.write(p, arcname=arc)
                    added.add(arc)
    return len(added)


def build_readme() -> str:
    return rf"""# HỒ SƠ NỘP CUỐI KỲ SE363.R11 — NHÓM 09 (HỆ THỐNG RADINET v2.0)

- **Đề tài:** Hệ thống Giám sát và Cảnh báo Ngập lụt Đô thị Thời gian thực trên nền tảng Dữ liệu lớn và AI Đa phương thức (**RadiNet v2.0**)
- **Môn học:** SE363.R11 – Phát triển ứng dụng trên nền tảng dữ liệu lớn (HK1, 2026–2027)
- **Giảng viên hướng dẫn:** TS. Đỗ Trọng Hợp, ThS. Nguyễn Ngọc Quí
- **Nhóm thực hiện (Nhóm 09):**
  - Trần Minh Thuận — MSSV: `24521746`
  - Phan Huỳnh Hưng — MSSV: `24520623`
- **Ngày chốt bản nộp:** 30/12/2026

---

## 1. Liên kết Mã nguồn & Trọng số Mô hình (Chính thức)

- **Kho mã nguồn GitHub (đầy đủ source code, Docker, scripts kiểm định & dataset):**
  {GITHUB_REPO}
- **Kho trọng số vận hành AI `HA1 AllSyn` trên HuggingFace:**
  https://huggingface.co/{HA1_REPO}
  - Phiên bản khóa (revision): `{HA1_REV}`
  - Danh mục đối chiếu 14 tệp (~1,1 GB): `scripts/benchmarks/ha1_files.json` (bản sao trong gói Drive: [ha1_files.json](05_GIS_Va_Checkpoints/ha1_files.json))
  - Tải và kích hoạt bằng quy trình kiểm chứng 3 bước:
    1. `python -B -m scripts.benchmarks.install_ha1` (tải & xác minh SHA-256/SHA-1 đủ 14 tệp vào `AI/local_ha/{HA1_REV}/`)
    2. `python -B -m scripts.benchmarks.verify_ha1 --activate` (chạy đối chiếu 16 câu dev đầu + 2 API `/predict-fast`, `/predict-slow`, đạt 0 sai lệch mới ghi `active.json`)
    3. `python -B -m scripts.benchmarks.verify_ha1` (xác minh lại trong tiến trình độc lập)
- **Thư mục Google Drive Nhóm 9:**
  {DRIVE_URL}

---

## 2. Danh mục Tệp tin trong Thư mục Nộp (`Nhóm 9/`)

### A. Tệp Dẫn đường, Video Demo, Báo cáo & Slide (Gốc thư mục `Nhóm 9/`)
1. `00_DOC_TRUOC.pdf` — Tài liệu dẫn đường nhanh 2 trang cho Giảng viên (tóm tắt thành quả, thứ tự khuyến nghị đọc, cấu trúc thư mục, liên kết GitHub/HuggingFace và lệnh chạy nhanh).
2. `SE363.R11_Nhom9_Demo_HeThong_RadiNet_v2.mp4` — Video demo vận hành thực tế 3–5 phút (có lồng tiếng thuyết minh & nhạc nền nhẹ), ghi hình trực tiếp Docker Kafka KRaft, Redis, AI `:8001` (`HA1 AllSyn`), PySpark và Dashboard 7 phân hệ; phân tách minh bạch Chế độ Live (<24h) và Chế độ Mô phỏng lịch sử.
3. `SE363.R11_Nhom9_BaoCaoDoAn_RadiNet.docx` và `.pdf` — Báo cáo Đồ án cuối kỳ chuẩn mẫu UIT (bản hoàn thiện v2.0, 30 trang, 11 Hình cỡ chữ lớn gồm sơ đồ quy trình Dataset + 12 Bảng chuẩn, tên bảng/hình đặt dưới bảng/hình).
4. `SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet.pptx` và `.pdf` — Slide bảo vệ cuối kỳ (22 trang, chuẩn mẫu UIT Blue, cỡ chữ lớn, sơ đồ quy trình Dataset riêng và đầy đủ Đợt A, Đợt B, Veracity LogReg, Demo Docker).
5. `SE363.R11_Nhom9_Slide_BaoCaoTienDo_RadiNet.pptx` — Slide báo cáo tiến độ ngày 18/12/2026 (**giữ nguyên bản đã báo cáo**, nguyên vẹn MD5).
6. `BaoCao_TongHop_QuyTrinh_Dataset_DotA_DotB_RadiNet_30122026.pdf` — Báo cáo tổng hợp kỹ thuật 8 trang toàn bộ quy trình chuẩn hóa bộ dữ liệu, chuỗi thực nghiệm Đợt A, Đợt B, hoàn thành Task C1–C2 và kiến nghị xin phê duyệt Task C3.

### B. Mã nguồn, Dữ liệu, Minh chứng Đồng thuận, Benchmark & Kiểm toàn vẹn (`Project_Code_Dataset/`)
- [00_SHA256_VA_PHIEN_BAN_THUC_NGHIEM.md](00_SHA256_VA_PHIEN_BAN_THUC_NGHIEM.md) (và bản máy đọc `.json`) — Danh mục mã băm SHA-256 của toàn bộ tệp trọng yếu, phiên bản Git/HuggingFace/OSM phục vụ kiểm tra toàn vẹn và tái lập nghiên cứu.
- `00_SourceCode_RadiNet_v2_Clean.zip` — Bản đóng gói mã nguồn sạch đầy đủ của cả nhóm (`bigdata/`, `pipeline/`, `dashboard/`, `core/`, `AI/`, `scripts/`, `tests/`, `run_demo.ps1`) kèm sẵn các tệp JSON vận hành (`hcmc_168_administrative_units.json`, `csgt_122_flood_hotspots.json`, `gazetteer_dynamic_cache.json`, `hcmc_flood_annotated_v1.json`) và 3 tệp đối chiếu dev cho `verify_ha1`.
- `01_Dataset_RadiNet_v2_Clean/` — Toàn bộ 6 bộ dữ liệu đóng băng `aste_frozen_v2_*` (12.749 câu / 16.627 bộ ba; gồm `master_v2_clean_12k7.jsonl`, `dev=688`, `test=688`) và Cẩm nang gán nhãn [CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md](01_Dataset_RadiNet_v2_Clean/CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md) (`v2.3-final`).
- `02_Minh_Chung_Dong_Thuan_IAA_QC/` — Đầy đủ minh chứng đồng thuận hai người độc lập (Thuận & Hưng):
  - `stage0/`: Báo cáo chẩn đoán Stage-0 (200 câu thật: **Triplet Strict F1 `31,16%`**, **Triplet IoU-50 F1 `49,32%`**, **Triplet Relaxed F1 `71,92%`**, Opinion Strict `39,91%`, Aspect Strict `70,52%`, Empty κ `0,7436`, Schema Drift `2,50%`).
  - `iaa_4rounds/`: Toàn bộ bài làm mù của cả Thuận và Hưng, biên bản phân xử và đáp án vàng của 4 vòng Pilot (`R1–R4`, đạt **`85,80%` Strict F1 / `92,61%` IoU-50** ở `R4`), kèm biểu đồ `iaa_4rounds_learning_curve.png` và `iaa_4rounds_summary.json`.
  - `gd6_gd7_v2_reannotation/`: Bài làm chấm kép GĐ [6] của cả Thuận và Hưng (`test_118` đạt `87,03%`, `dev_146` đạt `85,28%`) và hồ sơ hậu kiểm độc lập GĐ [7] (`qc_200` do Hưng rà soát, tỷ lệ lỗi xác nhận **`2,50% < 5%`**).
  - `compute_iaa_round.py`: Mã nguồn chuẩn hóa dùng tính toàn bộ chỉ số IAA.
- `03_Ket_Qua_Benchmark_DotA_DotB/` — Toàn bộ kết quả huấn luyện GPU của Hưng & kiểm định/phân tích của Thuận:
  - `dot_A/`: `main_table/` (10 mô hình), `classic_and_ensemble/`, `ablation_6dirs/`, `phase_a_public/` (Định vị T-A1 & Veracity LogReg T-A2 đã ẩn danh), `a_final_20261228/` (toàn bộ phiếu kiểm định, kịch bản kiểm tra `check.py`, nhãn & log đối chiếu Đợt A), `T_A3_chot_20261228.*`, `doi_chieu_H_A_ebbd30a.json`.
  - `dot_B/`: [SO_LIEU_PAPER_B1_B2.md](03_Ket_Qua_Benchmark_DotA_DotB/dot_B/SO_LIEU_PAPER_B1_B2.md), [BAN_GIAO_B1_B2.md](03_Ket_Qua_Benchmark_DotA_DotB/dot_B/BAN_GIAO_B1_B2.md), [BAN_GIAO_M6.md](03_Ket_Qua_Benchmark_DotA_DotB/dot_B/BAN_GIAO_M6.md), `closure_step22_406668a.json`, `source_audit.json`, `m6_capacity_40e7ae7.json`, `m6_release_v1/` (`manifest.json` + `augmentation.json`), `m6_review_v1/`, `review_tools/`, `step21/`, `supplement/`, `release_v1/`, `benchmark_m1_m5/`, `dev_from_hung/`, `benchmark_m6/`, `sanity_check_semeval/`, `step23_thuan/`, `benchmark_h1_h6/`, `h24_v1/`, [HA1.md](03_Ket_Qua_Benchmark_DotA_DotB/dot_B/HA1.md), `ha1_service.json`, `ha1_dev.json`, `ha1_e2e.json`, `m5_ha1_surface.json`.
- `04_Bao_Cao_Kiem_Dinh_PDF/` — Bộ **8 báo cáo kiểm định PDF** qua mọi giai đoạn dự án.
- `05_GIS_Va_Checkpoints/` — Bản đồ đường phố ngoại tuyến OSM 3 cụm TP.HCM (`osm_named_roads.sqlite3`, 88.012 đoạn đường), ranh giới 168 phường/xã Nghị quyết 1685 (`hcmc_168_administrative_units.json`), 122 điểm ngập CSGT PC08 (`csgt_122_flood_hotspots.json`), `gazetteer_dynamic_cache.json`, danh mục 14 tệp trọng số [ha1_files.json](05_GIS_Va_Checkpoints/ha1_files.json), [HA1.md](05_GIS_Va_Checkpoints/HA1.md) và `ha_inventory.json`.
- `06_Bieu_Do_Va_Tai_Lieu_Ky_Thuat/` — Trọn bộ biểu đồ độ phân giải cao (2,5× DPI & vector SVG), tài liệu công thức đánh giá ([ASTE_BENCHMARK_METRICS_AND_FORMULAS.md](06_Bieu_Do_Va_Tai_Lieu_Ky_Thuat/ASTE_BENCHMARK_METRICS_AND_FORMULAS.md)), tài liệu kiến trúc & vận hành 5 tầng (`SYSTEM_ARCHITECTURE_AND_RUNBOOK.md`, `MODULAR_MULTI_PANEL_DASHBOARD_ARCHITECTURE.md`, `AI_MICROSERVICE_QUICKSTART.md`) và biên bản kiểm thử Live E2E Docker 30/12/2026.

---

## 3. Yêu cầu Môi trường & Vị trí Tài nguyên (Từ GitHub hoặc ZIP)

### 3.1. Phần mềm Hệ thống Bắt buộc
1. **Python 3.10+** (khuyến nghị 3.10–3.14, sử dụng môi trường ảo `.venv`).
2. **Java OpenJDK 17** (bắt buộc cho PySpark 4.2.0 & Delta Lake 4.4.1; đặt `JAVA_HOME` và thêm `%JAVA_HOME%\\bin` vào `PATH`).
3. **Docker Desktop** (để chạy `bigdata/docker-compose.yml`: Apache Kafka 4.3.1 KRaft `:9092`, Kafka-UI `:8080`, Redis 7.2 `:6379`).
4. **FFmpeg** (cần cho tách âm thanh Slow Path `PhoWhisper`; có thể cài qua `winget install Gyan.FFmpeg` hoặc qua gói Python `imageio-ffmpeg`).

### 3.2. Các Thư viện Python (Big Data + AI Đa phương thức)
- **Tệp `requirements.txt` (Big Data, Crawling, Lakehouse, Serving):**
  `requests`, `urllib3`, `beautifulsoup4`, `googlenewsdecoder`, `feedparser`, `kafka-python`, `pyspark==4.2.0`, `delta-spark==4.4.1`, `redis`, `duckdb`, `numpy`, `scipy`, `pydantic`, `Pillow`, `optuna`.
- **Thư viện AI & Đa phương thức (bắt buộc khi bật `--enable-ai` và chạy `verify_ha1`):**
  `torch` (CPU hoặc bản CUDA phù hợp GPU), `transformers`, `sentencepiece`, `fastapi`, `uvicorn`, `httpx` (dùng bởi `TestClient` trong `verify_ha1`), `yt-dlp`, `tqdm`, `opencv-python`, `imageio-ffmpeg`.
  *(Lưu ý: Hai mô hình bổ trợ `openai/clip-vit-base-patch32` và `vinai/phowhisper-base` tự động tải từ HuggingFace trong lần khởi động đầu tiên của AI Microservice `:8001`.)*

### 3.3. Vị trí Các Tệp Dữ liệu & Trọng số Bắt buộc Trước khi Chạy
| Thành phần | Đường dẫn đích trong thư mục gốc dự án | Nguồn lấy khi dùng GitHub / ZIP |
| :--- | :--- | :--- |
| **Chỉ mục đường phố OSM 3 cụm TP.HCM** (49,7 MB, gitignored) | `data/osm_named_roads.sqlite3` | Chép từ `Project_Code_Dataset/05_GIS_Va_Checkpoints/osm_named_roads.sqlite3` *(cần chép cho cả GitHub và ZIP)* |
| **Ranh giới 168 phường/xã & 122 điểm CSGT & Cache GIS** | `data/hcmc_168_administrative_units.json`<br>`data/csgt_122_flood_hotspots.json`<br>`data/gazetteer_dynamic_cache.json` | Đã có sẵn trong cả GitHub và `00_SourceCode_RadiNet_v2_Clean.zip` (cũng có bản sao trong `05_GIS_Va_Checkpoints/`) |
| **Dữ liệu Mô phỏng lịch sử (3.818 sự kiện sạch)** | `data/processed/hcmc_flood_annotated_v1.json` | Đã có sẵn trong cả GitHub và `00_SourceCode_RadiNet_v2_Clean.zip` |
| **Tệp đối chiếu `verify_ha1`** | `data/processed/aste_frozen_v2_real_only/dev_triplets.txt`<br>`results/v2_experiments/main_table/phobert_base_v2_allsyn_dev_pred.txt`<br>`results/v2_experiments/main_table/bartpho_syllable_allsyn_dev_pred.txt` | Đã có sẵn trong cả GitHub và `00_SourceCode_RadiNet_v2_Clean.zip` |
| **Cặp trọng số AI vận hành `HA1 AllSyn`** (~1,1 GB) | `AI/local_ha/{HA1_REV}/` (`phobert/`, `bartpho/`, `active.json`) | Tự động tải & xác minh bằng `python -B -m scripts.benchmarks.install_ha1` và `verify_ha1 --activate` |
| **Cấu hình khóa API (tùy chọn)** | `.env` (tạo từ `.env.example`) | Không bắt buộc cho 5 nguồn miễn phí & Simulation; chỉ cần khi bật thêm `--enable-apify` |

---

## 4. Hướng dẫn Cài đặt & Khởi chạy Đầy đủ (Windows PowerShell)

```powershell
# === BƯỚC 1: Chuẩn bị mã nguồn ===
# Cách A (từ GitHub):
git clone {GITHUB_REPO}.git
cd urban-flood-monitor
# Cách B (từ gói Drive): giải nén Project_Code_Dataset\00_SourceCode_RadiNet_v2_Clean.zip vào thư mục làm việc và cd vào đó.

# Chép chỉ mục đường phố OSM ngoại tuyến (49,7 MB, không lưu trên GitHub):
Copy-Item "<duong-dan-goi-Drive>\Project_Code_Dataset\05_GIS_Va_Checkpoints\osm_named_roads.sqlite3" "data\osm_named_roads.sqlite3"

# === BƯỚC 2: Tạo môi trường ảo & cài đầy đủ thư viện Big Data + AI ===
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install torch transformers sentencepiece fastapi uvicorn httpx yt-dlp tqdm opencv-python imageio-ffmpeg

# === BƯỚC 3: Tải, đối chiếu 14 tệp & kích hoạt cặp trọng số HA1 AllSyn ===
python -B -m scripts.benchmarks.install_ha1
python -B -m scripts.benchmarks.verify_ha1 --activate
python -B -m scripts.benchmarks.verify_ha1

# === BƯỚC 4: Khởi động cụm Docker (Kafka 4.3.1 KRaft :9092, Kafka-UI :8080, Redis 7.2 :6379) ===
docker compose -f bigdata/docker-compose.yml up -d

# === BƯỚC 5: Chạy toàn hệ thống (AI :8001 + PySpark + Dashboard :8050) ===
# Lưu ý: PySpark cần khoảng 30-50 giây để khởi động JVM và đẩy vi lô đầu tiên vào Redis.
.\run_demo.ps1 live-ai    # Chế độ Trực tiếp đa nguồn (<24h, 5 kênh miễn phí) + AI 4/4 mô hình
# Hoặc:
.\run_demo.ps1 sim-ai     # Chế độ Mô phỏng lịch sử (3.818 sự kiện sạch) + AI 4/4 mô hình
```

- **Giao diện điều hành GIS 7 phân hệ:** `http://127.0.0.1:8050`
- **Kiểm tra dịch vụ AI 4/4 mô hình (`ha1_revision = {HA1_REV}`):** `http://127.0.0.1:8001/health`
- **Giao diện giám sát Apache Kafka:** `http://127.0.0.1:8080`
- **Kiểm thử nhanh hệ thống không cần khởi chạy toàn pipeline:** `.\run_demo.ps1 test`
"""


def rewrite_drive_markdown_links(pcd: Path):
    """Rewrite relative links ONLY inside Drive copies (never touching repo sources)
    so 100% of internal links inside the Drive package resolve cleanly."""
    # 1. dot_B/HA1.md
    dot_b_ha1 = pcd / "03_Ket_Qua_Benchmark_DotA_DotB" / "dot_B" / "HA1.md"
    if dot_b_ha1.exists():
        txt = dot_b_ha1.read_text(encoding="utf-8")
        txt = txt.replace(
            "../../../scripts/benchmarks/ha1_files.json",
            "../../05_GIS_Va_Checkpoints/ha1_files.json",
        )
        dot_b_ha1.write_text(txt, encoding="utf-8")

    # 2. 05_GIS_Va_Checkpoints/HA1.md
    d05_ha1 = pcd / "05_GIS_Va_Checkpoints" / "HA1.md"
    if d05_ha1.exists():
        txt = d05_ha1.read_text(encoding="utf-8")
        replacements = [
            ("../../../scripts/benchmarks/ha1_files.json", "ha1_files.json"),
            ("(BAN_GIAO_B1_B2.md)", "(../03_Ket_Qua_Benchmark_DotA_DotB/dot_B/BAN_GIAO_B1_B2.md)"),
            ("(ha1_service.json)", "(../03_Ket_Qua_Benchmark_DotA_DotB/dot_B/ha1_service.json)"),
            ("(ha1_dev.json)", "(../03_Ket_Qua_Benchmark_DotA_DotB/dot_B/ha1_dev.json)"),
            ("(m5_ha1_surface.json)", "(../03_Ket_Qua_Benchmark_DotA_DotB/dot_B/m5_ha1_surface.json)"),
        ]
        for old, new in replacements:
            txt = txt.replace(old, new)
        d05_ha1.write_text(txt, encoding="utf-8")

    # 3. dot_B/SO_LIEU_PAPER_B1_B2.md
    so_lieu = pcd / "03_Ket_Qua_Benchmark_DotA_DotB" / "dot_B" / "SO_LIEU_PAPER_B1_B2.md"
    if so_lieu.exists():
        txt = so_lieu.read_text(encoding="utf-8")
        txt = txt.replace("../../../MO_DUYET_M6.html", "review_tools/MO_DUYET_M6.html")
        txt = txt.replace("../../../CHAM_100_M6.html", "review_tools/CHAM_100_M6.html")
        so_lieu.write_text(txt, encoding="utf-8")

    # 4. dot_B/README.md (replace untracked local form Thuan_duyet_500.html with locked manifest)
    dot_b_readme = pcd / "03_Ket_Qua_Benchmark_DotA_DotB" / "dot_B" / "README.md"
    if dot_b_readme.exists():
        txt = dot_b_readme.read_text(encoding="utf-8")
        txt = txt.replace(
            "[phiếu duyệt](Thuan_duyet_500.html)",
            "[hồ sơ kết quả duyệt 500 mẫu đã chốt](release_v1/manifest.json)",
        )
        dot_b_readme.write_text(txt, encoding="utf-8")

    # 4b. dot_B/BAN_GIAO_B1_B2.md, QUY_TRINH_GITHUB.md, TIN_NHAN_GUI_HUNG_B2.md
    ke_hoach_gh = f"{GITHUB_REPO}/blob/main/documents/dataset_pipeline_v2/KE_HOACH_THUC_HIEN_GIAI_DOAN_8_10_THUC_NGHIEM_VA_CHAY_MODEL.md"
    for fname in ("BAN_GIAO_B1_B2.md", "QUY_TRINH_GITHUB.md", "TIN_NHAN_GUI_HUNG_B2.md"):
        fp = pcd / "03_Ket_Qua_Benchmark_DotA_DotB" / "dot_B" / fname
        if fp.exists():
            txt = fp.read_text(encoding="utf-8")
            txt = txt.replace(
                "../../../documents/dataset_pipeline_v2/KE_HOACH_THUC_HIEN_GIAI_DOAN_8_10_THUC_NGHIEM_VA_CHAY_MODEL.md",
                ke_hoach_gh,
            )
            txt = txt.replace("../main_table/", "../dot_A/main_table/")
            txt = txt.replace("../../../CHAM_100_M6.html", "review_tools/CHAM_100_M6.html")
            txt = txt.replace("../../../MO_DUYET_M6.html", "review_tools/MO_DUYET_M6.html")
            fp.write_text(txt, encoding="utf-8")

    # 5. 06_Bieu_Do_Va_Tai_Lieu_Ky_Thuat/ASTE_BENCHMARK_METRICS_AND_FORMULAS.md
    aste_f = pcd / "06_Bieu_Do_Va_Tai_Lieu_Ky_Thuat" / "ASTE_BENCHMARK_METRICS_AND_FORMULAS.md"
    if aste_f.exists():
        txt = aste_f.read_text(encoding="utf-8")
        txt = re.sub(
            r"\[([^\]]+)\]\(file:///home/counting/Workspaces/ryan/RadiNet/([^)]+)\)",
            r"`\1` (`\2`)",
            txt,
        )
        aste_f.write_text(txt, encoding="utf-8")


def audit_markdown_links(root_dir: Path) -> list[tuple[str, str]]:
    """Verify every relative markdown link across the entire Drive package."""
    link_rx = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
    broken = []
    for md in sorted(root_dir.rglob("*.md")):
        txt = md.read_text(encoding="utf-8", errors="ignore")
        for m in link_rx.finditer(txt):
            target = m.group(2).strip()
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1].strip()
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path_part = target.split("#")[0].strip()
            if not path_part:
                continue
            resolved = (md.parent / path_part).resolve()
            if not resolved.exists():
                broken.append((str(md.relative_to(root_dir)), target))
    return broken


def scan_secrets(root_dir: Path) -> list[str]:
    secret_patterns = [
        ("APIFY_TOKEN", re.compile(r"apify_api_[A-Za-z0-9]{15,}")),
        ("HF_TOKEN", re.compile(r"\bhf_[A-Za-z0-9]{20,}\b")),
        ("GH_TOKEN", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
        ("OPENAI_KEY", re.compile(r"\bsk-[A-Za-z0-9]{20,}\b")),
        ("GOOGLE_KEY", re.compile(r"\bAIza[0-9A-Za-z\-_]{30,}\b")),
    ]
    hits = []
    text_exts = {".md", ".json", ".jsonl", ".txt", ".csv", ".py", ".html"}
    for p in root_dir.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in text_exts:
            continue
        try:
            txt = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for name, rx in secret_patterns:
            if rx.search(txt):
                hits.append(f"{name} in {p.relative_to(root_dir)}")
    return hits


def build_sha256_manifest(target: Path, pcd: Path):
    """Generate comprehensive SHA-256 Checksum Manifest & Experiment Version Registry
    in both Markdown and machine-readable JSON."""
    git_head = git_cmd(["rev-parse", "HEAD"])
    git_branch = git_cmd(["rev-parse", "--abbrev-ref", "HEAD"])
    now_iso = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Collect key groups of files inside TARGET
    root_files = sorted([p for p in target.iterdir() if p.is_file() and not p.name.startswith("~$")])

    key_pcd_patterns = [
        "00_SourceCode_RadiNet_v2_Clean.zip",
        "README_LINK_REPO_VA_HUONG_DAN.md",
        "01_Dataset_RadiNet_v2_Clean/CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md",
        "01_Dataset_RadiNet_v2_Clean/aste_frozen_v2_real_only/train_triplets.txt",
        "01_Dataset_RadiNet_v2_Clean/aste_frozen_v2_real_only/dev_triplets.txt",
        "01_Dataset_RadiNet_v2_Clean/aste_frozen_v2_real_only/test_triplets.txt",
        "01_Dataset_RadiNet_v2_Clean/aste_frozen_v2_real_only/split_metadata.json",
        "01_Dataset_RadiNet_v2_Clean/aste_frozen_v2_real_plus_allsyn/train_triplets.txt",
        "01_Dataset_RadiNet_v2_Clean/aste_frozen_v2_real_plus_allsyn/split_metadata.json",
        "02_Minh_Chung_Dong_Thuan_IAA_QC/stage0/iaa_200_metrics.json",
        "02_Minh_Chung_Dong_Thuan_IAA_QC/iaa_4rounds/iaa_4rounds_summary.json",
        "02_Minh_Chung_Dong_Thuan_IAA_QC/gd6_gd7_v2_reannotation/gd7_qc200_metrics.json",
        "03_Ket_Qua_Benchmark_DotA_DotB/doi_chieu_H_A_ebbd30a.json",
        "03_Ket_Qua_Benchmark_DotA_DotB/dot_A/T_A3_chot_20261228.json",
        "03_Ket_Qua_Benchmark_DotA_DotB/dot_A/a_final_20261228/results.json",
        "03_Ket_Qua_Benchmark_DotA_DotB/dot_B/SO_LIEU_PAPER_B1_B2.md",
        "03_Ket_Qua_Benchmark_DotA_DotB/dot_B/ha_scores.json",
        "03_Ket_Qua_Benchmark_DotA_DotB/dot_B/ha_paired.json",
        "03_Ket_Qua_Benchmark_DotA_DotB/dot_B/ha1_e2e.json",
        "03_Ket_Qua_Benchmark_DotA_DotB/dot_B/verified_m1_m5_40e7ae7.json",
        "03_Ket_Qua_Benchmark_DotA_DotB/dot_B/verified_hung_406668a.json",
        "03_Ket_Qua_Benchmark_DotA_DotB/dot_B/closure_step22_406668a.json",
        "03_Ket_Qua_Benchmark_DotA_DotB/dot_B/m6_release_v1/manifest.json",
        "03_Ket_Qua_Benchmark_DotA_DotB/dot_B/step23_thuan/audit.json",
        "03_Ket_Qua_Benchmark_DotA_DotB/dot_B/h24_v1/scores.json",
        "05_GIS_Va_Checkpoints/osm_named_roads.sqlite3",
        "05_GIS_Va_Checkpoints/hcmc_168_administrative_units.json",
        "05_GIS_Va_Checkpoints/csgt_122_flood_hotspots.json",
        "05_GIS_Va_Checkpoints/ha1_files.json",
        "05_GIS_Va_Checkpoints/ha_inventory.json",
    ]

    # Full inventory of every file (excluding the manifest files themselves)
    all_records = []
    for p in sorted(target.rglob("*")):
        if not p.is_file():
            continue
        if p.name.startswith("~$"):
            continue
        if p.name.startswith("00_SHA256_VA_PHIEN_BAN_THUC_NGHIEM."):
            continue
        rel = str(p.relative_to(target)).replace("\\", "/")
        all_records.append({
            "path": rel,
            "bytes": p.stat().st_size,
            "sha256": sha256_file(p),
            "md5": md5_file(p),
        })

    registry = {
        "project": "RadiNet v2.0 (SE363.R11 Nhóm 09)",
        "generated_at": now_iso,
        "versions": {
            "github_repo": GITHUB_REPO,
            "git_branch": git_branch,
            "git_head_commit": git_head,
            "dataset_version": "RadiNet v2.0 Clean (12,749 sentences / 16,627 triplets; guideline v2.3-final)",
            "dot_a_audit_commit": "ebbd30a",
            "dot_b_release_v1_commit": "6405f78",
            "dot_b_m1_m5_commit": "40e7ae7",
            "dot_b_m6_semeval_commit": "406668a (M6: dbc4062)",
            "dot_b_h1_h6_commit": "370dbd8 (data: edf056b)",
            "ha1_huggingface_repo": f"https://huggingface.co/{HA1_REPO}",
            "ha1_revision": HA1_REV,
            "osm_source_pbf": "vietnam-261121.osm.pbf",
            "osm_source_pbf_sha256": "7C1EB2A9D37BA3BCE4220C69DA59F2C0AFFFF12350168DA8A86A02B80EDB1EE2",
        },
        "summary": {
            "total_hashed_files": len(all_records),
            "total_bytes": sum(r["bytes"] for r in all_records),
        },
        "files": all_records,
    }

    manifest_json = pcd / "00_SHA256_VA_PHIEN_BAN_THUC_NGHIEM.json"
    manifest_json.write_text(json.dumps(registry, indent=2, ensure_ascii=False), encoding="utf-8")

    # Build clean human-readable Markdown manifest
    by_path = {r["path"]: r for r in all_records}
    lines = [
        "# DANH MỤC MÃ BĂM SHA-256 & PHIÊN BẢN THỰC NGHIỆM — RADINET v2.0",
        "",
        f"- **Dự án:** SE363.R11 Nhóm 09 — Hệ thống Giám sát Ngập lụt Đô thị Thời gian thực **RadiNet v2.0**",
        f"- **Thời điểm lập bảng kiểm toàn vẹn:** `{now_iso}`",
        f"- **Tổng số tệp được băm toàn phần trong gói JSON đi kèm:** `{len(all_records):,}` tệp (`{registry['summary']['total_bytes'] / (1024*1024):.2f} MiB`)",
        f"- **Bản đầy đủ máy đọc (toàn bộ `{len(all_records):,}` tệp + MD5 + SHA-256):** [00_SHA256_VA_PHIEN_BAN_THUC_NGHIEM.json](00_SHA256_VA_PHIEN_BAN_THUC_NGHIEM.json)",
        "",
        "---",
        "",
        "## 1. Sổ Phiên bản Thực nghiệm & Truy vết Tái lập (Version Registry)",
        "",
        "| Hạng mục | Kho / Mốc khóa | Phiên bản / Mã định danh |",
        "|:---|:---|:---|",
        f"| **Mã nguồn GitHub** | {GITHUB_REPO} | Nhánh `{git_branch}` · HEAD `{git_head}` |",
        "| **Bộ dữ liệu sạch** | `Project_Code_Dataset/01_Dataset_RadiNet_v2_Clean/` | `RadiNet v2.0 Clean` (12.749 câu · 16.627 bộ ba · Cẩm nang `v2.3-final`) |",
        "| **Đối chiếu Đợt A (Hưng + Thuận)** | `03_Ket_Qua_Benchmark_DotA_DotB/doi_chieu_H_A_ebbd30a.json` | Commit `ebbd30a` (10 mô hình + Ablation 6 nhánh + T-A1/A2/A3) |",
        "| **Đợt B · Phát hành M1–M5** | `03_Ket_Qua_Benchmark_DotA_DotB/dot_B/release_v1/` | Commit `6405f78` · Kiểm toán kết quả `40e7ae7` |",
        "| **Đợt B · M6 & SemEval 14res/16res** | `03_Ket_Qua_Benchmark_DotA_DotB/dot_B/m6_release_v1/` | Commit M6 `dbc4062` · Chốt B2.2–2.3 `406668a` |",
        "| **Đợt B · Đối chứng H1–H6 (Bảng 5)** | `03_Ket_Qua_Benchmark_DotA_DotB/dot_B/h24_v1/` | Dữ liệu `edf056b` · 12 lượt GPU Hưng `370dbd8` |",
        f"| **Trọng số AI vận hành `HA1 AllSyn`** | https://huggingface.co/{HA1_REPO} | Revision `{HA1_REV}` (14 tệp · `ha1_files.json`) |",
        "| **Chỉ mục đường phố OSM ngoại tuyến** | `05_GIS_Va_Checkpoints/osm_named_roads.sqlite3` | Nguồn `vietnam-261121.osm.pbf` (SHA-256 `7C1EB2A9…EDB1EE2`, 88.012 đường) |",
        "",
        "---",
        "",
        "## 2. Mã băm SHA-256 các Tệp Nộp Chính (Gốc Thư mục `Nhóm 9/`)",
        "",
        "| Tệp bàn giao | Dung lượng (Bytes) | SHA-256 | MD5 (đối chiếu Drive) |",
        "|:---|---:|:---|:---|",
    ]
    for p in root_files:
        rel = p.name
        rec = by_path[rel]
        lines.append(f"| `{rel}` | `{rec['bytes']:,}` | `{rec['sha256']}` | `{rec['md5']}` |")

    lines.extend([
        "",
        "---",
        "",
        "## 3. Mã băm SHA-256 Dữ liệu Khóa, GIS & Hồ sơ Kiểm định Trọng yếu",
        "",
        "| Đường dẫn trong `Project_Code_Dataset/` | Dung lượng (Bytes) | SHA-256 |",
        "|:---|---:|:---|",
    ])
    for rel_pcd in key_pcd_patterns:
        full_rel = f"Project_Code_Dataset/{rel_pcd}"
        rec = by_path.get(full_rel)
        if rec:
            lines.append(f"| `{rel_pcd}` | `{rec['bytes']:,}` | `{rec['sha256']}` |")

    lines.extend([
        "",
        "---",
        "",
        "## 4. Lệnh Kiểm tra Tính Toàn vẹn trên Windows PowerShell",
        "",
        "```powershell",
        "# Kiểm tra SHA-256 của một tệp bất kỳ (so khớp với bảng trên):",
        "Get-FileHash -Algorithm SHA256 'SE363.R11_Nhom9_BaoCaoDoAn_RadiNet.pdf'",
        "",
        "# Kiểm tra tự động toàn bộ gói bằng tệp JSON đi kèm:",
        "python -c \"import json,hashlib,pathlib; m=json.loads(pathlib.Path('Project_Code_Dataset/00_SHA256_VA_PHIEN_BAN_THUC_NGHIEM.json').read_text(encoding='utf-8')); bad=[f['path'] for f in m['files'] if hashlib.sha256(pathlib.Path(f['path']).read_bytes()).hexdigest().upper()!=f['sha256']]; print('OK' if not bad else bad)\"",
        "```",
        "",
    ])
    manifest_md = pcd / "00_SHA256_VA_PHIEN_BAN_THUC_NGHIEM.md"
    manifest_md.write_text("\n".join(lines), encoding="utf-8")
    return len(all_records)


def main():
    TARGET.mkdir(parents=True, exist_ok=True)
    if PCD.exists():
        shutil.rmtree(PCD)
    PCD.mkdir(parents=True, exist_ok=True)

    # 1. Root deliverables inside "Nhóm 9/"
    rep_dir = ROOT / "documents" / "se363_final_report"
    locked_files = []
    root_copies = [
        (rep_dir / "00_DOC_TRUOC.pdf", TARGET / "00_DOC_TRUOC.pdf"),
        (rep_dir / "SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.docx", TARGET / "SE363.R11_Nhom9_BaoCaoDoAn_RadiNet.docx"),
        (rep_dir / "SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.pdf", TARGET / "SE363.R11_Nhom9_BaoCaoDoAn_RadiNet.pdf"),
        (rep_dir / "SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pptx", TARGET / "SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet.pptx"),
        (rep_dir / "SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pdf", TARGET / "SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet.pdf"),
    ]
    demo_mp4 = rep_dir / "SE363.R11_Nhom9_Demo_HeThong_RadiNet_v2.mp4"
    if demo_mp4.exists():
        root_copies.append((demo_mp4, TARGET / demo_mp4.name))

    for src, dst in root_copies:
        try:
            copy_file(src, dst)
        except PermissionError:
            locked_files.append(dst.name)

    # Preserve official 18/12/2026 Progress Slide UNCHANGED (exact MD5 61671414f565bc422c397fd60ab67a2e from Drive)
    prog_locked = rep_dir / "SE363.R11_Nhom9_Slide_BaoCaoTienDo_RadiNet_1812_LOCKED.pptx"
    prog_src = prog_locked if prog_locked.exists() else (ROOT / "drive_submission" / "Nhóm 9" / "SE363.R11_Nhom9_Slide_BaoCaoTienDo_RadiNet.pptx")
    prog_dst = TARGET / "SE363.R11_Nhom9_Slide_BaoCaoTienDo_RadiNet.pptx"
    copy_file(prog_src, prog_dst)
    assert sha256_file(prog_src) == sha256_file(prog_dst), "Progress slide checksum mismatch!"

    # Master 8-page technical report
    master_pdf = ROOT / "documents" / "dataset_pipeline_v2" / "BaoCao_TongHop_QuyTrinh_Dataset_DotA_DotB_RadiNet_30122026.pdf"
    copy_file(master_pdf, TARGET / master_pdf.name)

    # 2. Clean Source Code ZIP + README
    zip_dst = PCD / "00_SourceCode_RadiNet_v2_Clean.zip"
    zip_n = build_clean_source_zip(zip_dst)
    (PCD / "README_LINK_REPO_VA_HUONG_DAN.md").write_text(build_readme(), encoding="utf-8")

    # 3. 01_Dataset_RadiNet_v2_Clean/
    d01 = PCD / "01_Dataset_RadiNet_v2_Clean"
    proc = ROOT / "data" / "processed"
    for folder_name in [
        "aste_frozen_v2_real_only",
        "aste_frozen_v2_real_plus_allsyn",
        "aste_frozen_v2_real_plus_v3syn",
        "aste_frozen_v2_ablation_cda",
        "aste_frozen_v2_ablation_expert",
        "aste_frozen_v2_ablation_phase4",
    ]:
        copy_dir(proc / folder_name, d01 / folder_name, ignore_patterns=("__pycache__", "*.pyc"))
    copy_file(
        ROOT / "documents" / "dataset_pipeline_v2" / "CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md",
        d01 / "CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md",
    )

    # 4. 02_Minh_Chung_Dong_Thuan_IAA_QC/
    d02 = PCD / "02_Minh_Chung_Dong_Thuan_IAA_QC"
    audit_dir = ROOT / "data" / "audit"
    for fname in [
        "STAGE0_AUDIT_AND_FREEZE_REPORT.md",
        "audit_200_drift_summary.json",
        "audit_200_gold.txt",
        "audit_200_manifest.json",
        "audit_200_schema_review.csv",
        "frozen_corpus_table1_stats.json",
        "iaa_200_blind_raw.txt",
        "iaa_200_metrics.json",
        "iaa_200_pass2.txt",
    ]:
        copy_file(audit_dir / fname, d02 / "stage0" / fname)
    copy_dir(audit_dir / "iaa_4rounds", d02 / "iaa_4rounds")
    copy_dir(audit_dir / "v2_reannotation", d02 / "gd6_gd7_v2_reannotation")
    copy_file(ROOT / "scripts" / "dataset" / "compute_iaa_round.py", d02 / "compute_iaa_round.py")

    # 5. 03_Ket_Qua_Benchmark_DotA_DotB/
    d03 = PCD / "03_Ket_Qua_Benchmark_DotA_DotB"
    v2e = ROOT / "results" / "v2_experiments"
    copy_file(v2e / "doi_chieu_H_A_ebbd30a.json", d03 / "doi_chieu_H_A_ebbd30a.json")
    for sub in ("main_table", "classic_and_ensemble", "ablation_6dirs", "phase_a_public", "a_final_20261228"):
        copy_dir(v2e / sub, d03 / "dot_A" / sub, ignore_patterns=("__pycache__", "*.pyc"))
    for fname in (
        "T_A3_chot_20261228.md",
        "T_A3_chot_20261228.json",
        "T_A3_chot_20261228.checks.json",
        "T_A3_chot_20261228.fig2.png",
        "kiem_tra_T_A3_20261228.json",
        "phan_tich_nguon_dot_A_20261228.json",
    ):
        copy_file(v2e / fname, d03 / "dot_A" / fname)
    copy_file(
        ROOT / "documents" / "BAO_CAO_KET_QUA_THUC_NGHIEM_HA_V2.md",
        d03 / "dot_A" / "BAO_CAO_KET_QUA_THUC_NGHIEM_HA_V2_HUNG.md",
    )

    pb = v2e / "phase_b"
    for fname in (
        "SO_LIEU_PAPER_B1_B2.md",
        "BAN_GIAO_B1_B2.md",
        "BAN_GIAO_M6.md",
        "TIN_NHAN_GUI_HUNG_B2.md",
        "TIN_NHAN_GUI_HUNG_M6.md",
        "QUY_TRINH_GITHUB.md",
        "README.md",
        "HA1.md",
        "ha_scores.json",
        "ha_paired.json",
        "ha1_e2e.json",
        "ha1_dev.json",
        "ha1_service.json",
        "ha1_service_serial.json",
        "ha1_http.json",
        "ha1_http_unified.json",
        "ha_inventory.json",
        "m5_ha1.json",
        "m5_ha1_surface.json",
        "m5_second_read.json",
        "m5_disagreements.json",
        "m6_capacity_40e7ae7.json",
        "closure_step22_406668a.json",
        "source_audit.json",
        "stats.json",
        "audit.json",
        "audit_hung_6882634.json",
        "verification.log",
        "SHA256.json",
        "Tong_hop_B1_B2.pdf",
        "verified_hung_406668a.json",
        "verified_m1_m5_40e7ae7.json",
    ):
        copy_file(pb / fname, d03 / "dot_B" / fname)

    # Git-tracked M6 HTML review tools referenced in SO_LIEU_PAPER_B1_B2.md
    copy_file(ROOT / "MO_DUYET_M6.html", d03 / "dot_B" / "review_tools" / "MO_DUYET_M6.html")
    copy_file(ROOT / "CHAM_100_M6.html", d03 / "dot_B" / "review_tools" / "CHAM_100_M6.html")

    for sub in (
        "step21",
        "supplement",
        "release_v1",
        "m6_release_v1",
        "m6_review_v1",
        "benchmark_m1_m5",
        "dev_from_hung",
        "benchmark_m6",
        "sanity_check_semeval",
        "step23_thuan",
        "benchmark_h1_h6",
        "h24_v1",
    ):
        copy_dir(
            pb / sub,
            d03 / "dot_B" / sub,
            ignore_patterns=("*.pt", "*.bin", "*.safetensors", "*.zip", "aste_v2_aug_*", "__pycache__"),
        )

    # 6. 04_Bao_Cao_Kiem_Dinh_PDF/
    d04 = PCD / "04_Bao_Cao_Kiem_Dinh_PDF"
    dpv2 = ROOT / "documents" / "dataset_pipeline_v2"
    copy_file(dpv2 / "BaoCao_TienDo_IAA_R1_Va_XinYKien_GVHD.pdf", d04 / "00_BaoCao_TienDo_IAA_R1_Va_XinYKien_GVHD.pdf")
    copy_file(dpv2 / "DOI_SANH_QUY_TRINH_GAN_NHAN_RADINET_VS_4_PAPER_QUOC_TE.pdf", d04 / "01_DoiSanh_QuyTrinh_GanNhan_RadiNet_vs_4_Paper_QuocTe.pdf")
    copy_file(dpv2 / "BaoCao_QuyTrinh_ChuanHoa_Dataset_RadiNet_v2.pdf", d04 / "02_BaoCao_QuyTrinh_ChuanHoa_Dataset_RadiNet_v2.pdf")
    copy_file(dpv2 / "BaoCao_RadiNet_Dot_A1_A2_CHOT_28122026_v2.pdf", d04 / "03_BaoCao_RadiNet_Dot_A1_A2_CHOT_28122026_v2.pdf")
    copy_file(v2e / "a_final_20261228" / "Phieu_kiem_dinh_A.pdf", d04 / "04_Phieu_kiem_dinh_Dot_A.pdf")
    copy_file(pb / "step23_thuan" / "Bao_cao_2_3.pdf", d04 / "05_BaoCao_PhanTichLoi_Buoc2_3.pdf")
    copy_file(pb / "Tong_hop_B1_B2.pdf", d04 / "06_TongHop_DotB_B1_B2.pdf")
    copy_file(master_pdf, d04 / "07_BaoCao_TongHop_QuyTrinh_Dataset_DotA_DotB_RadiNet_30122026.pdf")

    # 7. 05_GIS_Va_Checkpoints/
    d05 = PCD / "05_GIS_Va_Checkpoints"
    copy_file(ROOT / "data" / "hcmc_168_administrative_units.json", d05 / "hcmc_168_administrative_units.json")
    copy_file(ROOT / "data" / "csgt_122_flood_hotspots.json", d05 / "csgt_122_flood_hotspots.json")
    copy_file(ROOT / "data" / "gazetteer_dynamic_cache.json", d05 / "gazetteer_dynamic_cache.json")
    copy_file(ROOT / "data" / "osm_named_roads.sqlite3", d05 / "osm_named_roads.sqlite3")
    copy_file(ROOT / "scripts" / "benchmarks" / "ha1_files.json", d05 / "ha1_files.json")
    copy_file(pb / "HA1.md", d05 / "HA1.md")
    copy_file(pb / "ha_inventory.json", d05 / "ha_inventory.json")

    # 8. 06_Bieu_Do_Va_Tai_Lieu_Ky_Thuat/
    d06 = PCD / "06_Bieu_Do_Va_Tai_Lieu_Ky_Thuat"
    copy_dir(rep_dir / "figures_v2", d06 / "figures_high_dpi")
    copy_file(audit_dir / "iaa_4rounds" / "iaa_4rounds_learning_curve.png",
              d06 / "figures_high_dpi" / "iaa_4rounds_learning_curve.png")
    copy_file(rep_dir / "figures" / "fig_se363_06_dashboard_ui.png",
              d06 / "figures_high_dpi" / "fig_se363_06_dashboard_ui.png")
    copy_file(pb / "step23_thuan" / "Hinh_2.svg", d06 / "figures_high_dpi" / "Hinh_2.svg")
    copy_file(dpv2 / "ASTE_BENCHMARK_METRICS_AND_FORMULAS.md", d06 / "ASTE_BENCHMARK_METRICS_AND_FORMULAS.md")
    copy_file(ROOT / "documents" / "SYSTEM_ARCHITECTURE_AND_RUNBOOK.md", d06 / "SYSTEM_ARCHITECTURE_AND_RUNBOOK.md")
    copy_file(ROOT / "documents" / "MODULAR_MULTI_PANEL_DASHBOARD_ARCHITECTURE.md", d06 / "MODULAR_MULTI_PANEL_DASHBOARD_ARCHITECTURE.md")
    copy_file(ROOT / "documents" / "AI_MICROSERVICE_QUICKSTART.md", d06 / "AI_MICROSERVICE_QUICKSTART.md")
    live_e2e_src = Path(r"C:\Users\USER\.gemini\antigravity-cli\brain\dcfc1b10-f65d-4cae-b483-c92e7aec0c8e\scratch\live_e2e_demo.json")
    if live_e2e_src.exists():
        copy_file(live_e2e_src, d06 / "live_e2e_demo_verification_30122026.json")

    # 9. Rewrite internal markdown links ONLY inside Drive copies so 0 links are broken
    rewrite_drive_markdown_links(PCD)

    # 10. Generate SHA-256 Checksum Manifest & Experiment Version Registry
    hashed_n = build_sha256_manifest(TARGET, PCD)

    # 11. Independent automated audits: secrets + broken links
    secret_hits = scan_secrets(TARGET)
    if secret_hits:
        raise RuntimeError(f"Secret scan FAILED: {secret_hits}")

    broken_links = audit_markdown_links(TARGET)
    if broken_links:
        detail = "\n".join(f"  {src} -> {tgt}" for src, tgt in broken_links)
        raise RuntimeError(f"Broken internal Markdown links detected ({len(broken_links)}):\n{detail}")

    total_files = sum(1 for p in TARGET.rglob("*") if p.is_file() and not p.name.startswith("~$"))
    total_bytes = sum(p.stat().st_size for p in TARGET.rglob("*") if p.is_file() and not p.name.startswith("~$"))
    print(f"[OK] Built complete Drive v2 staging folder (Thuận + Hưng): {TARGET}")
    print(f"     Source ZIP: {zip_dst.name} ({zip_n} files, {zip_dst.stat().st_size / (1024*1024):.2f} MB)")
    print(f"     Total Files: {total_files:,} (SHA-256 indexed: {hashed_n:,}) | Total Size: {total_bytes / (1024*1024):.2f} MB")
    print(f"     Secrets found: 0 | Broken internal Markdown links: 0")
    print(f"     Progress slide 18/12 MD5 preserved: {md5_file(prog_dst)}")
    if demo_mp4.exists():
        print(f"     Demo Video included: {demo_mp4.name} ({demo_mp4.stat().st_size / (1024*1024):.2f} MB)")
    else:
        print("     [NOTE] Demo Video not built yet — re-run build_drive_submission_v2.py after video render.")
    if locked_files:
        print(f"[WARN] LOCKED_FILES_OPEN_IN_APP={locked_files}")


if __name__ == "__main__":
    main()
