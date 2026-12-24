# THƯ MỤC QUY TRÌNH XÂY DỰNG & CHUẨN HÓA DATASET ASTE (v2.1)

> **Mục đích:** Gom toàn bộ tài liệu liên quan đến **Quy trình gán nhãn, đo chỉ số IAA đa vòng (Cohen's $\kappa$ + Pairwise Span-F1), chuẩn hóa dữ liệu chống tham lam (Anti-Greedy v2.1), kiểm định chất lượng (QC) và kế hoạch thực nghiệm** vào một thư mục duy nhất để **Thuận, Hưng và các AI Agent** tra cứu trực tiếp, không bị lẫn với tài liệu hệ thống/dashboard.  
> **Bản đồ phân biệt Active vs. Legacy (chống nhầm version):** [`documents/README.md`](../README.md) & [`data/processed/README.md`](../../data/processed/README.md).

---

## 1. Thứ tự đọc & làm việc trong thư mục này (`documents/dataset_pipeline_v2/`)

| Thứ tự | Tệp tài liệu | Vai trò & Đối tượng đọc |
| :-: | :--- | :--- |
| **0 ★** | **[`HUONG_DAN_LO_TRINH_GAN_NHAN_VA_SUA_DO_AN_THEO_GOP_Y_THAY.md`](HUONG_DAN_LO_TRINH_GAN_NHAN_VA_SUA_DO_AN_THEO_GOP_Y_THAY.md)** | **ĐỌC TRƯỚC TIÊN (Cập nhật 24/12/2026):** Hướng dẫn tổng hợp theo **lộ trình 12 bước (`[0] → [12]`) + góp ý Thầy 22/12**, cỡ mẫu **`4 × 100 = 400`**, quy trình **Agent gán nháp & Thuận/Hưng recheck**, giải đáp Stage-0 `200` câu & bản đồ lưu file chống quên. |
| **0.5 ★** | **[`AGENT_RUNBOOK_CHAM_IAA_VA_PHAN_XU_MOI_VONG.md`](AGENT_RUNBOOK_CHAM_IAA_VA_PHAN_XU_MOI_VONG.md)** | **Runbook dành riêng cho AI Agent:** 3 kịch bản chuẩn (gán nháp mù `N=100`, tính chỉ số IAA + tự xuất `.csv` minh chứng Thầy sau mỗi vòng, và ghép file `r{k}_gold.txt` sau phân xử). |
| **1 ★** | **[`PHAN_CONG_QUY_TRINH_GAN_NHAN_VA_DO_IAA_2_NGUOI.md`](PHAN_CONG_QUY_TRINH_GAN_NHAN_VA_DO_IAA_2_NGUOI.md)** | **Giai đoạn 1 (đã đồng bộ `4 × 100 = 400`):** Phân công chi tiết cho **Thuận & Hưng** chạy 4 vòng Pilot IAA (`4 × 100 = 400` mẫu), rà soát `1,432` câu Anti-Greedy, đo Expert QC `< 5%`, kèm Prompt #2 cho Bước 2. |
| **2 ★** | **[`CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md`](CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md)** | **Luật gán nhãn chính thức (v2.1 — Anti-Greedy):** Quy định Aspect, Opinion trọn ý chính (KHÔNG ép trần cứng `≤ 7` token, cấm kéo lấn qua dấu phẩy `,`/`;`), Cổng 4-Check tách đa triplet, Polarity, Case Studies & Adapter SemEval-V2. |
| **3** | **[`QUY_TRINH_CHUAN_BAO_CAO_BAI_BAO_ASTE.md`](QUY_TRINH_CHUAN_BAO_CAO_BAI_BAO_ASTE.md)** | Khung **12 giai đoạn chuẩn quốc tế** (*Polish-ASTE*, *UIT-ViSD4SA*, *Vi-AbSQA*), bảng ánh xạ mục §3–§4 và ngân hàng trích dẫn học thuật. |
| **4** | **[`ASTE_BENCHMARK_METRICS_AND_FORMULAS.md`](ASTE_BENCHMARK_METRICS_AND_FORMULAS.md)** | Công thức toán học chuẩn của Cohen's $\kappa$, Pairwise Span-F1, Strict/IoU-50 F1 và Empty-Rejection F1. |
| **5** | **[`HUONG_DAN_CONG_CU_AUDIT_ASTE.md`](HUONG_DAN_CONG_CU_AUDIT_ASTE.md)** | Hướng dẫn sử dụng công cụ kiểm định chỉ số token 0-based và rà soát nhãn. |
| **6** | **[`KE_HOACH_CHUAN_HOA_DATASET_VA_THUC_NGHIEM_THEO_GOP_Y_THAY.md`](KE_HOACH_CHUAN_HOA_DATASET_VA_THUC_NGHIEM_THEO_GOP_Y_THAY.md)** | **Lộ trình tổng thể Giai đoạn 1 & Giai đoạn 2** (`2.1` Phân tích lỗi nền → `2.2` 6 PP làm giàu → `2.3` Phân tích lỗi đối chứng → `2.4` Bỏ mẫu gán tay vs. LLM). |
| **7** | **[`BAO_CAO_TONG_QUAN_HE_THONG_RADINET.pdf`](BAO_CAO_TONG_QUAN_HE_THONG_RADINET.pdf)** & **[`BAO_CAO_QUY_TRINH_GAN_NHAN_VA_CHUAN_HOA_DATASET_RADINET_V2.pdf`](BAO_CAO_QUY_TRINH_GAN_NHAN_VA_CHUAN_HOA_DATASET_RADINET_V2.pdf)** | **Bộ 2 Báo cáo PDF đồng bộ gửi Giảng viên Hướng dẫn** (Tổng quan Hệ thống 2 trang + Quy trình Gán nhãn & IAA 3 trang). |

---

## 2. Vị trí Dữ liệu Master 12,749 Sạch & Scripts liên quan

*(Dữ liệu nặng giữ nguyên trong `data/processed/` và mã nguồn giữ nguyên trong `scripts/dataset/` theo chuẩn cấu trúc repo — KHÔNG copy file data vào thư mục `documents/`.)*

| Hạng mục | Đường dẫn chính xác | Ghi chú |
| :--- | :--- | :--- |
| **Master JSONL (Nguồn sự thật duy nhất)** | `data/processed/aste_frozen_real_plus_allsyn/master_frozen_12k7.jsonl` | `12,749` câu (`6,880` thật + `5,869` syn), thứ tự dòng khớp 1-1 `0..12,748` với `master_v4_12k7`, có sẵn `split`, `is_real`, `source_group`, `needs_anti_greedy_review` (`1,432` câu thật). |
| **Master TXT (SemEval-V2 phẳng)** | `data/processed/aste_frozen_real_plus_allsyn/master_frozen_12k7_triplets.txt` | `12,749` dòng, `15,618` triplets, `0` hashtag rò rỉ, `0` lỗi index, thứ tự gốc `0..12,748`. |
| **Tóm tắt thống kê Master** | `data/processed/aste_frozen_real_plus_allsyn/master_frozen_12k7_summary.json` | Thống kê phân bố `train/dev/test`, `news/social/synthetic`, cờ Anti-Greedy và SHA-256. |
| **Các tập Split đóng băng Stage-0** | `data/processed/aste_frozen_real_only/` & `data/processed/aste_frozen_real_plus_allsyn/` | `{train, dev, test}_triplets.txt` + `split_ids.json` + `provenance_metadata.jsonl`. |
| **Báo cáo Stage-0 (`[0]–[4], [9]`)** | `data/audit/STAGE0_AUDIT_AND_FREEZE_REPORT.md` & `data/audit/audit_200_drift_summary.json` | Audit 200 mẫu (`2.50%` drift PASS Gate 1A, 5 ca drift cần vá ở Bước 2), IAA mốc Before (`31.16%`), bóc `5,457` hashtag & `0` near-duplicate. |
| **4 Bộ Pilot mù IAA (`400` câu)** | `data/audit/iaa_4rounds/round_{1..4}/` (`r{k}_blind_input.jsonl`, `thuan/`, `hung/`) | Văn bản trắng 100% (`4 × 100 = 400`), `0` trùng Stage-0, `0` câu `test` trong `R1–R3`, `R4 = 60/15/25`; tách riêng `thuan/` & `hung/` từng vòng. |
| **4 Hàng đợi Anti-Greedy Bước 2 (`1,432` câu)** | `data/audit/v2_reannotation/` (`queues/`, `thuan/`, `hung/`, `adjudicated/`) | Chia cân bằng 50–50 cho Thuận & Hưng kèm `queue_manifest.json` (SHA-256). |
| **Scripts Quy trình Gán nhãn & IAA** | `scripts/dataset/sample_4round_pilot.py`, `scripts/dataset/compute_iaa_round.py`, `scripts/dataset/extract_v2_reannotation_queue.py`, `scripts/dataset/build_frozen_master_12k7.py`, `scripts/audit_index_integrity.py` | Trích mẫu 4 vòng mù, chấm IAA tự tìm `thuan/` & `hung/` chỉ với `--round K`, xuất hàng đợi Bước 2 & kiểm định chỉ số (`tests/test_iaa_round_tooling.py`). |
