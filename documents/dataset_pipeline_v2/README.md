# THƯ MỤC QUY TRÌNH XÂY DỰNG & CHUẨN HÓA DATASET ASTE (v2.1)

> **Mục đích:** Gom toàn bộ tài liệu liên quan đến **Quy trình gán nhãn, đo chỉ số IAA đa vòng (Cohen's $\kappa$ + Pairwise Span-F1), chuẩn hóa dữ liệu chống tham lam (Anti-Greedy v2.1), kiểm định chất lượng (QC) và kế hoạch thực nghiệm** vào một thư mục duy nhất để **Thuận, Hưng và các AI Agent** tra cứu trực tiếp, không bị lẫn với tài liệu hệ thống/dashboard.  
> **Bản đồ phân biệt Active vs. Legacy (chống nhầm version):** [`documents/README.md`](../README.md) & [`data/processed/README.md`](../../data/processed/README.md).

---

## 1. Thứ tự đọc & làm việc trong thư mục này (`documents/dataset_pipeline_v2/`)

| Thứ tự | Tệp tài liệu | Vai trò & Đối tượng đọc |
| :-: | :--- | :--- |
| **0 ★** | **[`KE_HOACH_THUC_HIEN_GIAI_DOAN_8_10_THUC_NGHIEM_VA_CHAY_MODEL.md`](KE_HOACH_THUC_HIEN_GIAI_DOAN_8_10_THUC_NGHIEM_VA_CHAY_MODEL.md)** | **ĐỌC NGAY (Cập nhật 27/12/2026 — CHẶNG ĐANG LÀM):** Lịch trình chi tiết & phân công **GĐ `[8], [10], [11], [12]`** (**Hưng chạy Model/GPU**, **Thuận làm Định vị/Veracity/Error Analysis & Báo cáo**), checklist đầy đủ & tin nhắn gửi Hưng. |
| **0.1** | **[`HUONG_DAN_LO_TRINH_GAN_NHAN_VA_SUA_DO_AN_THEO_GOP_Y_THAY.md`](HUONG_DAN_LO_TRINH_GAN_NHAN_VA_SUA_DO_AN_THEO_GOP_Y_THAY.md)** | Bản đồ tổng thể **12 giai đoạn (`[0] → [12]`) + góp ý Thầy 22/12**, đã đánh dấu hoàn thành **9/12 giai đoạn (`[0]–[7], [9]`)**. |
| **0.5** | **[`HUONG_DAN_THUC_HIEN_GIAI_DOAN_6_CHUAN_HOA_1432_CAU.md`](HUONG_DAN_THUC_HIEN_GIAI_DOAN_6_CHUAN_HOA_1432_CAU.md)** & **[`AGENT_RUNBOOK_CHAM_IAA_VA_PHAN_XU_MOI_VONG.md`](AGENT_RUNBOOK_CHAM_IAA_VA_PHAN_XU_MOI_VONG.md)** | Hồ sơ quy trình đã hoàn tất cho GĐ `[5]` (`400` câu IAA) và GĐ `[6]–[7]` (`1,432` câu + Expert QC `200` câu). |
| **1** | **[`PHAN_CONG_QUY_TRINH_GAN_NHAN_VA_DO_IAA_2_NGUOI.md`](PHAN_CONG_QUY_TRINH_GAN_NHAN_VA_DO_IAA_2_NGUOI.md)** | Nhật ký chỉ số IAA 4 vòng + Eval Gold + Expert QC (`[x]` hoàn tất toàn bộ Chặng 1). |
| **2 ★** | **[`CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md`](CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md)** | **Luật gán nhãn ĐÓNG BĂNG (`v2.3-final 🔒`):** Không sửa đổi; dùng làm tham chiếu cho Error Analysis & phần phương pháp Paper. |
| **3** | **[`QUY_TRINH_CHUAN_BAO_CAO_BAI_BAO_ASTE.md`](QUY_TRINH_CHUAN_BAO_CAO_BAI_BAO_ASTE.md)** | Khung **12 giai đoạn chuẩn quốc tế** (*Polish-ASTE*, *UIT-ViSD4SA*, *Vi-AbSQA*), bảng ánh xạ mục §3–§4 và ngân hàng trích dẫn học thuật. |
| **4** | **[`ASTE_BENCHMARK_METRICS_AND_FORMULAS.md`](ASTE_BENCHMARK_METRICS_AND_FORMULAS.md)** | Công thức toán học chuẩn của Cohen's $\kappa$, Pairwise Span-F1, Strict/IoU-50 F1 và Empty-Rejection F1. |
| **5** | **[`HUONG_DAN_CONG_CU_AUDIT_ASTE.md`](HUONG_DAN_CONG_CU_AUDIT_ASTE.md)** | Hướng dẫn sử dụng công cụ kiểm định chỉ số token 0-based và rà soát nhãn. |
| **6** | **[`KE_HOACH_CHUAN_HOA_DATASET_VA_THUC_NGHIEM_THEO_GOP_Y_THAY.md`](KE_HOACH_CHUAN_HOA_DATASET_VA_THUC_NGHIEM_THEO_GOP_Y_THAY.md)** | **Kế hoạch tổng thể GĐ 1 (✅ xong) & GĐ 2 (🟡 đang mở):** thiết kế `2.1` Error Analysis `E1–E6` → `2.2` 6 PP làm giàu `M0–M6` → `2.3` đối chứng & `SemEval` → `2.4` bỏ `2,027` mẫu gán tay vs. LLM. |
| **7** | **[`BaoCao_QuyTrinh_ChuanHoa_Dataset_RadiNet_v2.pdf`](BaoCao_QuyTrinh_ChuanHoa_Dataset_RadiNet_v2.pdf)** | **Báo cáo PDF 3 trang A4 tối giản (26/12/2026) gửi Thầy Nguyễn Ngọc Quí** tổng kết hoàn tất Dataset `RadiNet v2.0 Clean`. |

---

## 2. Vị trí Dữ liệu Master 12,749 Sạch & Scripts liên quan

*(Dữ liệu nặng giữ nguyên trong `data/processed/` và mã nguồn giữ nguyên trong `scripts/dataset/` theo chuẩn cấu trúc repo — KHÔNG copy file data vào thư mục `documents/`.)*

| Hạng mục | Đường dẫn chính xác | Ghi chú |
| :--- | :--- | :--- |
| **★ Master v2.0 Clean (CHÍNH THỨC DÙNG TỪ GĐ `[8]`!)** | `data/processed/aste_frozen_v2_real_plus_allsyn/master_v2_clean_12k7.jsonl` | **`12,749` dòng (`6,880` thật sạch v2 + `5,869` syn train-only), `ERROR = 0`, SHA-256 `17d1877e...`**, bảo toàn 100% `split_ids`. |
| **★ 6 Bộ Split v2.0 Clean (Ablation & Train chính)** | `data/processed/aste_frozen_v2_{real_only, ablation_cda, ablation_expert, ablation_phase4, real_plus_v3syn, real_plus_allsyn}/` | Cả 6 dùng **chung 1 bộ `dev=688` (`d1200069...`) & `test=688` (`9546bb2e...`) thật sạch**; sẵn sàng chạy GĐ `[8]` & `[10]`. |
| **Thống kê đối chiếu `v1 → v2` (Bảng 3 Paper)** | `data/processed/aste_frozen_v2_real_plus_allsyn/master_v2_clean_12k7_summary.json` | Đủ số liệu `v1-frozen` vs `v2.0 Clean` (Mean Op `5.32 → 3.79`, phi thập phân `13.09% → 0.28%`). |
| **Master v1-frozen (Mốc đối chiếu cũ — KHÔNG dùng train chính)** | `data/processed/aste_frozen_real_plus_allsyn/master_frozen_12k7.jsonl` | Chỉ dùng để so sánh `v1-frozen` vs `v2.0 Clean`. |
| **Báo cáo Stage-0 (`[0]–[4], [9]`)** | `data/audit/STAGE0_AUDIT_AND_FREEZE_REPORT.md` & `data/audit/audit_200_drift_summary.json` | Audit 200 mẫu (`2.50%` drift PASS Gate 1A, 5 ca drift cần vá ở Bước 2), IAA mốc Before (`31.16%`), bóc `5,457` hashtag & `0` near-duplicate. |
| **4 Bộ Pilot mù IAA (`400` câu)** | `data/audit/iaa_4rounds/round_{1..4}/` (`r{k}_blind_input.jsonl`, `thuan/`, `hung/`) | Văn bản trắng 100% (`4 × 100 = 400`), `0` trùng Stage-0, `0` câu `test` trong `R1–R3`, `R4 = 60/15/25`; tách riêng `thuan/` & `hung/` từng vòng. |
| **4 Hàng đợi Anti-Greedy Bước 2 (`1,432` câu)** | `data/audit/v2_reannotation/` (`queues/`, `thuan/`, `hung/`, `adjudicated/`) | Chia cân bằng 50–50 cho Thuận & Hưng kèm `queue_manifest.json` (SHA-256). |
| **Scripts Quy trình Gán nhãn & IAA** | `scripts/dataset/sample_4round_pilot.py`, `scripts/dataset/compute_iaa_round.py`, `scripts/dataset/extract_v2_reannotation_queue.py`, `scripts/dataset/build_frozen_master_12k7.py`, `scripts/audit_index_integrity.py` | Trích mẫu 4 vòng mù, chấm IAA tự tìm `thuan/` & `hung/` chỉ với `--round K`, xuất hàng đợi Bước 2 & kiểm định chỉ số (`tests/test_iaa_round_tooling.py`). |
