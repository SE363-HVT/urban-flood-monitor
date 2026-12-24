# BẢN ĐỒ THƯ MỤC `data/processed/` (CHỐNG NHẦM VERSION DATASET)

> **Quy tắc vàng:** **KHÔNG di chuyển hoặc xóa** các thư mục cũ vì nhiều script trong `scripts/` và `AI/` còn tham chiếu trực tiếp tới chúng. Khi huấn luyện, đánh giá hoặc viết báo cáo mới, **chỉ dùng Nhóm 1** (và sau GĐ `[7]` là **Nhóm 2**).

---

## 1. NHÓM 1 — ĐANG DÙNG CHÍNH (Đóng băng Stage-0 — Nguồn chuẩn duy nhất hiện tại)

Tất cả 6 thư mục `aste_frozen_*` dùng **chung 1 bộ `dev = 688` / `test = 688` thật 100%, `0` hashtag, `0` near-duplicate**:

| Thư mục / Tệp | Quy mô (`train / dev / test`) | Dùng để làm gì? |
| :--- | :---: | :--- |
| **`aste_frozen_real_plus_allsyn/`** | `11,373 / 688 / 688` | Chứa **`master_frozen_12k7.jsonl`** (nguồn sự thật duy nhất của `12,749` câu) + `master_frozen_12k7_triplets.txt` + `master_frozen_12k7_summary.json` + nhánh `+AllSyn`. |
| **`aste_frozen_real_only/`** | `5,504 / 688 / 688` | **Bảng chính Real-only** (mốc không tăng cường cho Ablation Ưu tiên #4 của Thầy). |
| `aste_frozen_ablation_expert/` | `7,987 / 688 / 688` | Ablation: Real + câu biên tập (*Expert Curation*, `2,483` câu). |
| `aste_frozen_ablation_phase4/` | `8,004 / 688 / 688` | Ablation: Real + câu LLM (*Phase 4*, `2,500` câu). |
| `aste_frozen_ablation_cda/` | `6,390 / 688 / 688` | Ablation: Real + câu CDA (`886` câu). |
| `aste_frozen_real_plus_v3syn/` | `8,873 / 688 / 688` | Ablation: Real + Expert + CDA (`3,369` câu). |

---

## 2. NHÓM 2 — SẼ SINH RA SAU GIAI ĐOẠN `[7]` (Sau khi hoàn tất R1–R4 + `1,432` câu Anti-Greedy + QC `< 5%`)
- `master_v2_clean_12k7.jsonl`
- Bộ `aste_frozen_v2_*` *(giữ nguyên `split_ids.json` bất biến để so trực tiếp `v1-frozen` vs. `v2-clean`)*.

---

## 3. NHÓM 3 — ĐÁNH GIÁ ĐỊNH VỊ (Ưu tiên #5 của Thầy)
- `geolocation_review_sample.jsonl` (`16` mẫu hiện tại — mẫu schema chuẩn để mở rộng lên `150–200` mẫu)
- `geolocation_additional_sample.jsonl`
- `geolocation_review_results.json` *(lưu ý: `16/16` có cận dưới 95% CI ~81%, cần mở rộng lên `150–200` mẫu)*

---

## 4. NHÓM 4 — LỊCH SỬ CŨ (GIỮ NGUYÊN ĐỂ KHÔNG GÃY SCRIPT CŨ — ⚠️ KHÔNG DÙNG TRAIN/BÁO CÁO MỚI)

| Thư mục / Tệp | Vì sao KHÔNG dùng cho kết quả chính mới? |
| :--- | :--- |
| `aste_v2_format/`, `aste_v3_format/`, `aste_v4_format/` | Bản cũ trước Stage-0 (còn hashtag / synthetic trong eval / chia trước khử gần trùng — VD: số `70,12%` v4, `31,99%` v3). |
| `aste_v4_train_only_syn/` | Kế thừa tập test v3 cũ (vẫn còn `317` câu synthetic trong test). |
| `aste_real_eval_syn_train/` | Bản ngay trước Stage-0 (chưa bóc hashtag & còn near-duplicate — VD: PhoBERT `48,98%`). |
| `splits/` | Bản JSON split cũ ngày 30/10 (còn synthetic trong test). |
| `hcmc_flood_annotated_v1.json`, `v2_multimodal.json`, `v3_multimodal*.json` | Dữ liệu thô trung gian trước khi chuyển định dạng SemEval-V2 & đóng băng Stage-0. |
| `DATASET_GUIDE.md`, `ASTE_DATASET_REPORT.md`, `aste_dataset_metrics.json` | Tài liệu/thống kê đời cũ (tháng 10/2026). |

---

## Liên kết nhanh sang thư mục làm việc gán nhãn hiện hành (`data/audit/`)
- **4 vòng Pilot IAA đang làm NGAY (GĐ `[5]`):** [`../audit/iaa_4rounds/`](../audit/iaa_4rounds/) (`round_{1..4}/r{k}_blind_input.jsonl`, **`4 × 100 = 400` câu**).
- **Hàng đợi chuẩn hóa Anti-Greedy `1,432` câu (GĐ `[6]–[7]`):** [`../audit/v2_reannotation/`](../audit/v2_reannotation/).
- **Bằng chứng Stage-0 đã xong (200 câu chẩn đoán):** [`../audit/STAGE0_AUDIT_AND_FREEZE_REPORT.md`](../audit/STAGE0_AUDIT_AND_FREEZE_REPORT.md).
