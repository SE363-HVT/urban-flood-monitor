# RadiNet v2.0 — HCMC Urban Flood Monitoring, Real-Time Big Data Pipeline & Vietnamese ASTE Benchmark

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Apache Kafka](https://img.shields.io/badge/Apache%20Kafka-4.3.1%20KRaft-black.svg)](https://kafka.apache.org/)
[![Apache Spark](https://img.shields.io/badge/PySpark-4.2.0%20Streaming-E25A1C.svg)](https://spark.apache.org/)
[![Delta Lake](https://img.shields.io/badge/Delta%20Lake-4.4.1%20ACID-00ADD8.svg)](https://delta.io/)
[![Redis](https://img.shields.io/badge/Redis-7.2%20Hot%20Store-DC382D.svg)](https://redis.io/)
[![Dataset](https://img.shields.io/badge/Dataset-RadiNet%20v2.0%20Clean%20(12%2C749%20sent%20%7C%2016%2C627%20triplets)-2f5d50.svg)](data/processed/aste_frozen_v2_real_plus_allsyn/split_metadata.json)
[![Checkpoints](https://img.shields.io/badge/HuggingFace-HA1%20AllSyn%20(a602095b)-ffcc4d.svg)](https://huggingface.co/RyanWithIT/radinet-v2-ha-checkpoints)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An end-to-end real-time **Big Data Engineering & Multimodal AI Urban Flood Monitoring** system and **Vietnamese Aspect–Sentiment Triplet Extraction (ASTE)** research benchmark built for **Expanded Ho Chi Minh City (HCMC, Bình Dương & Bà Rịa–Vũng Tàu)**.

- **Course & Team:** SE363.R11 — Nhóm 09, University of Information Technology (UIT – VNU-HCM)
- **Members:** Trần Minh Thuận (`24521746`) & Phan Huỳnh Hưng (`24520623`)
- **Advisors:** TS. Đỗ Trọng Hợp, ThS. Nguyễn Ngọc Quí
- **Final Freeze Date:** 30/12/2026

---

## Quick Navigation for Advisors & Reviewers

| Deliverable | Path / Official Link | Highlights |
| :--- | :--- | :--- |
| **Quick Start Executive Guide** | [documents/se363_final_report/00_DOC_TRUOC.pdf](documents/se363_final_report/00_DOC_TRUOC.pdf) | 3-page advisor guide: KPIs, reading order, links & commands |
| **SE363 Final Project Report (v2.0)** | [SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.pdf](documents/se363_final_report/SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.pdf) ([DOCX](documents/se363_final_report/SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.docx)) | 30 pages (UIT template), 11 large figures & 12 verified tables |
| **SE363 Final Defense Slides (v2.0)** | [SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pdf](documents/se363_final_report/SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pdf) ([PPTX](documents/se363_final_report/SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pptx)) | 22 slides (UIT Blue), Dataset pipeline, Đợt A–B & Live Docker |
| **Master Technical Report (Dataset + Đợt A–B)** | [BaoCao_TongHop_QuyTrinh_Dataset_DotA_DotB_RadiNet_30122026.pdf](documents/dataset_pipeline_v2/BaoCao_TongHop_QuyTrinh_Dataset_DotA_DotB_RadiNet_30122026.pdf) | 8-page concise research summary (Task C1–C2 & Task C3 proposal) |
| **Paper Evidence Ledger (Đợt B)** | [results/v2_experiments/phase_b/SO_LIEU_PAPER_B1_B2.md](results/v2_experiments/phase_b/SO_LIEU_PAPER_B1_B2.md) | Locked Tables 5–8, SemEval sanity check, Paired Bootstrap |
| **Operational AI Checkpoints (`HA1 AllSyn`)** | [RyanWithIT/radinet-v2-ha-checkpoints](https://huggingface.co/RyanWithIT/radinet-v2-ha-checkpoints) ([HA1.md](results/v2_experiments/phase_b/HA1.md)) | Pinned revision `a602095b4582e59945a3b2e4c877cb5a15956bdb` (14 files) |
| **Google Drive Package (Video + OSM DB + SHA-256)** | [Google Drive — Nhóm 9](https://drive.google.com/drive/folders/18SWXYeYt5JnVMI9tUMfVIoZ5hS_yb8e7) | Real 3m50s system demo MP4, `osm_named_roads.sqlite3`, 743 files (MD5 verified) |

---

## 1. System Architecture (5-Tier Big Data + Dual-Path Multimodal AI)

```text
Multi-Source Feeds (1022 Portal, VOV, 5 News RSS, YouTube, Optional Apify / 3,818-Event Simulation)
                                    │
                                    ▼
         [Concurrent 16-Worker Ingestion & Kafka Producer]
      (Schema validation -> DLQ | Atomic local JSONL spool fallback)
                                    │
                                    ▼
             [Apache Kafka 4.3.1 (Pure KRaft, Docker :9092)]
          Topics: social.live.raw | social.sim.raw | social.flood.dlq
                                    │
                                    ▼
               [PySpark 4.2 Structured Streaming Worker]
              (Checkpointed foreachBatch + 24h Watermark)
                     │                               │
                     ▼                               ▼
     [GIS, Dual-Path AI & Veracity Engine]   [Delta Lake 4.4 + Parquet]
     ├─ Offline OSM SQLite (88,012 roads)    ├─ ACID MERGE (SHA-256 key)
     ├─ 168 Wards (NQ 1685) & 122 CSGT       ├─ Hourly Rollup (24h WM)
     ├─ AI :8001 HA1 AllSyn (PhoBERT Fast +  └─ Snappy Compaction Job
     │  Async CLIP + PhoWhisper + BARTpho)
     └─ Calibrated LogReg Veracity + 400m/45m Clusterer
                     │
                     ▼
        [Hot Serving Store: Redis 7.2] ──(80 ms Probe Failover)──> [Atomic Local JSON]
      (Sorted Sets + GEO + 24h TTL)                                 (live_stream_state.json)
                     │
                     ▼
        [7-Panel Operations Dashboard & Leaflet Heatmap (:8050)]
           (2s Cache · 2.77 ms · Strictly Confirmed Events Only)
```

---

## 2. Frozen Dataset: `RadiNet v2.0 Clean`

Standardized under the **Anti-Greedy Guideline `v2.3-final`** ([CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md](documents/dataset_pipeline_v2/CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md)) through 4 independent dual-annotator pilot rounds (**Thuận & Hưng**), dual-annotated evaluation splits, and independent 200-sample expert QC:

| Metric | Locked Result | Verification File |
| :--- | :--- | :--- |
| **Total Frozen Corpus (`Real + AllSyn`)** | **12,749 sentences / 16,627 triplets** (`train = 11,373`, `dev = 688`, `test = 688`; `Real-only train = 5,504`) | [split_metadata.json](data/processed/aste_frozen_v2_real_plus_allsyn/split_metadata.json) |
| **Zero Data Leakage** | **0** cross-split exact, parent-ID, TF-IDF ≥ 0.90, or bigram-Jaccard ≥ 0.90 overlap; **0** hashtags left in text | [split_metadata.json](data/processed/aste_frozen_v2_real_plus_allsyn/split_metadata.json) |
| **Stage-0 Diagnostic Baseline (`N = 200`)** | Triplet Strict **`31.16%`** \| IoU-50 **`49.32%`** \| Relaxed **`71.92%`** \| Schema Drift **`2.50%`** | [iaa_200_metrics.json](data/audit/iaa_200_metrics.json) |
| **Pilot IAA Round 4 (`v2.3-final`, `N = 100`)** | Triplet Strict **`85.80%`** \| IoU-50 **`92.61%`** \| Opinion IoU-50 **`94.41%`** \| Aspect **`96.27%`** \| Empty κ **`0.9280`** \| Pol κ **`0.9578`** | [iaa_4rounds_summary.json](data/audit/iaa_4rounds/iaa_4rounds_summary.json) |
| **Dual-Annotated Eval Splits (Stage 6)** | `test_118`: **`87.03%`** Strict (`94.81%` Opn IoU-50) \| `dev_146`: **`85.28%`** Strict (`90.80%` Opn IoU-50) | `data/audit/v2_reannotation/` |
| **Independent Train QC (Stage 7, `N = 200`)** | Raw **`6/200` (3.00%)** \| Confirmed error rate **`5/200` (`2.50% < 5%` gate)** | `data/audit/v2_reannotation/` |

---

## 3. Verified Locked Benchmarks (System, Đợt A & Đợt B)

### A. Big Data Infrastructure, Geolocation (T-A1) & Calibrated Veracity (T-A2 / v8)

| Benchmark | Workload / Scope | Locked Result |
| :--- | :--- | :--- |
| **Streaming Burst & Sustained Load** | `1,230` burst events + `1,530` sustained events into Delta Lake (`~10K` rows) | **`0` duplicate IDs**, `10.87 s` median batch, `16.99 s` P95 sink delay |
| **Crash-Replay & Redis Outage Failover** | Uncommitted checkpoint kill + Redis stop → JSON fallback → restore | **PASS** (`0` dupes); Dashboard **`2.77 ms`** cached, **`98.65 ms`** JSON failover (**70×** faster than 6.9 s timeout) |
| **3-Cluster OSM Geolocation (T-A1)** | Expanded HCMC (HCMC + Bình Dương + BR-VT, `88,012` ways, `≤ 1.5 km` snap) | Dev `194/200` (**`97.00%`**); Independent Random `N = 150`: **`135/150` (`90.00%`**, CI `84.16–93.85%`); **`28 → 0`** distant jumps |
| **Calibrated LogReg Veracity (T-A2 / v8)** | 5-fold CV (`N = 200`) + Independent Round 3 (`84` posts, `69` labelable) | 5-fold CV **`95.43%`** (`3` FP, AUC `0.9826`, Brier `0.0347`); Independent L3 **`86.96%`** (TP 30 / TN 30 / FP 5 / FN 4); **`0/80`** future leak |
| **Automated Test Suite & HA1 Replay** | Unit/contract tests + 400-post Kafka→Spark→AI→Delta→Redis replay | **`153` PASS / `1` skipped (`154` tests)**; `verify_ha1` **`0/16`** dev mismatch; Live E2E `335` confirmed clusters (`0` rejected leaked) |

### B. ASTE Model Benchmark — Đợt A & Đợt B (Single Locked Test Set: `688` Real Sentences, `959` Triplets)

| Study | Key Finding (Locked Metrics) | Source Ledger |
| :--- | :--- | :--- |
| **Đợt A — 10-Model Main Table** | **PhoBERT-base-v2 AllSyn** leads at **`49.67%` Strict / `66.73%` IoU-50** (`+3.80` vs. Real-only `45.87%`, `p = 0.0158`), outperforming Ensemble (`49.47%`), ViT5 (`48.79%`), mT5 (`48.23%`), XLM-R (`47.41%`), BiLSTM-CRF (`44.04%`), **BARTpho AllSyn (`42.80%`)**, Gemma-26B 5-shot (`23.43%`), and Heuristic (`18.56%`). | [doi_chieu_H_A_ebbd30a.json](results/v2_experiments/doi_chieu_H_A_ebbd30a.json) |
| **Đợt B (2.2) — `M0–M6` Span-Preserving Aug (Table 6)** | All 11/11 sets satisfy `KS < 0.25`; Human Accept-Rate `98.6%` (`493/500`, M1–M5) & `98.0%` (`98/100`, M6). Dev-selected **M6**: PhoBERT `47.94%` (`+2.06`), BARTpho `42.07%` (`+2.42`); highest post-hoc test: M4 `48.92%`, M5 `42.21%`. | [SO_LIEU_PAPER_B1_B2.md](results/v2_experiments/phase_b/SO_LIEU_PAPER_B1_B2.md) |
| **Đợt B (2.3) — Error Reduction `E1–E6` & SemEval Sanity** | M6 reduces atomic errors **`767 → 679` (`−11.47%`)** on PhoBERT and **`788 → 725` (`−7.99%`)** on BARTpho (strongest in `E1`: `−80` / `−49`). English SemEval `14res/16res` sanity check: XLM-R **`72.50% / 70.02%`**, mT5 **`72.05% / 68.03%`**. | [step23_thuan/audit.json](results/v2_experiments/phase_b/step23_thuan/audit.json) |
| **Đợt B (2.4) — Human vs. Local LLM `H1–H6` (Table 5)** | Controlled training over **`1,960` IDs (`1,955` distinct texts; Qwen3-4B local, 0 VND API)** evaluated on **`688` real test sentences** (Paired Bootstrap `10,000` resamples, Holm `m = 5`): replacing human labels (`H1 → H3`) drops Strict F1 by **`−10.56`** (PhoBERT) and **`−13.17`** (BARTpho), **`p_Holm = 0.0000`**. | [benchmark_h1_h6/summary.json](results/v2_experiments/phase_b/benchmark_h1_h6/summary.json) |

---

## 4. Reproducible Setup & Quick Start (Windows PowerShell)

### Prerequisites
- **Python 3.10+** (tested on Windows 11 with `.venv`)
- **OpenJDK 17** (`JAVA_HOME` configured for PySpark `4.2.0` & Delta Lake `4.4.1`)
- **Docker Desktop** (for `bigdata/docker-compose.yml`: Kafka `4.3.1` KRaft `:9092`, Kafka-UI `:8080`, Redis `7.2` `:6379`)
- **FFmpeg** (or Python `imageio-ffmpeg`) for Slow Path audio extraction

### Step-by-Step Installation & Launch

```powershell
# 1. Clone the group repository and create virtual environment
git clone https://github.com/SE363-HVT/urban-flood-monitor.git
cd urban-flood-monitor
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install Big Data dependencies + AI & Multimodal packages
pip install -r requirements.txt
pip install torch transformers sentencepiece fastapi uvicorn httpx yt-dlp tqdm opencv-python imageio-ffmpeg

# 3. Copy the offline OSM road index (49.7 MB, gitignored) from Google Drive Nhóm 9:
#    Project_Code_Dataset\05_GIS_Va_Checkpoints\osm_named_roads.sqlite3 -> data\osm_named_roads.sqlite3

# 4. Download, verify (14 files & 16 dev rows + both text APIs) and activate HA1 AllSyn checkpoints (~1.1 GB)
python -B -m scripts.benchmarks.install_ha1
python -B -m scripts.benchmarks.verify_ha1 --activate
python -B -m scripts.benchmarks.verify_ha1

# 5. Start Docker infrastructure (Kafka KRaft, Kafka-UI, Redis)
docker compose -f bigdata/docker-compose.yml up -d

# 6. Launch the full stack (AI :8001 + PySpark + Dashboard :8050)
.\run_demo.ps1 live-ai     # Live Mode (<24h real 5-channel crawl) + AI 4/4 active
.\run_demo.ps1 sim-ai      # Simulation Mode (3,818 cleaned historical events) + AI 4/4 active
```

- **7-Panel Operations Dashboard:** `http://127.0.0.1:8050`
- **AI Microservice Health (`ha1_revision = a602095b…`):** `http://127.0.0.1:8001/health`
- **Apache Kafka UI:** `http://127.0.0.1:8080`
- **Automated Verification Suite:** `.\run_demo.ps1 test`

> **Offline OSM Index Note:** Reviewed release `vietnam-261121.osm.pbf` (source SHA-256 `7c1eb2a9d37ba3bce4220c69da59f2c0affff12350168da8a86a02b80edb1ee2`; `88,012` named road ways / `35,349` unique names). Map data © OpenStreetMap contributors (ODbL) via Geofabrik Vietnam.

---

## 5. Authors & Acknowledgments

- **Trần Minh Thuận (`24521746`)** — 5-Tier Big Data Pipeline, Offline OSM 3-Cluster GIS, Calibrated LogReg Veracity, 7-Panel Dashboard, Dataset Standardization Lead & Đợt A–B–C Verification
- **Phan Huỳnh Hưng (`24520623`)** — Independent Dual Annotation (IAA R1–R4 & Stage 6), Expert QC-200, Full GPU Training & Evaluation (Đợt A, M1–M6, SemEval, H1–H6), HuggingFace `HA1 AllSyn` Release
- **Advisors:** TS. Đỗ Trọng Hợp & ThS. Nguyễn Ngọc Quí — Faculty of Software Engineering, UIT – VNU-HCM
