# BẢN ĐỒ THƯ MỤC `documents/` (PHÂN BIỆT FILE ĐANG DÙNG VS. LỊCH SỬ CŨ)

> **Lưu ý:** Không di chuyển hay xóa các file cũ để tránh làm hỏng liên kết tham chiếu. Khi làm quy trình gán nhãn và chuẩn bị Paper, **chỉ cần mở đúng Nhóm 1 bên dưới**.

---

## 1. NHÓM 1 — ĐANG DÙNG NGAY (`documents/dataset_pipeline_v2/`)

### 4 file làm việc hằng ngày (ưu tiên mở trước)
| Tệp | Khi nào mở? |
| :--- | :--- |
| [`dataset_pipeline_v2/HUONG_DAN_LO_TRINH_GAN_NHAN_VA_SUA_DO_AN_THEO_GOP_Y_THAY.md`](dataset_pipeline_v2/HUONG_DAN_LO_TRINH_GAN_NHAN_VA_SUA_DO_AN_THEO_GOP_Y_THAY.md) | **Mở đầu tiên** — lộ trình 12 bước (`[0] → [12]`), góp ý Thầy 22/12, bản đồ lưu file, gói bàn giao cho Hưng. |
| [`dataset_pipeline_v2/CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md`](dataset_pipeline_v2/CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md) | **Luật gán nhãn v2.1 chính thức** — mở khi recheck & cập nhật **Mục VIII** sau mỗi vòng phân xử (`v2.1 → v2.3-final`). |
| [`dataset_pipeline_v2/AGENT_RUNBOOK_CHAM_IAA_VA_PHAN_XU_MOI_VONG.md`](dataset_pipeline_v2/AGENT_RUNBOOK_CHAM_IAA_VA_PHAN_XU_MOI_VONG.md) | **Đưa cho AI Agent** khi gán nháp mù `N=100`, chấm IAA sau mỗi vòng và chốt `r{k}_gold.txt`. |
| [`dataset_pipeline_v2/KE_HOACH_CHUAN_HOA_DATASET_VA_THUC_NGHIEM_THEO_GOP_Y_THAY.md`](dataset_pipeline_v2/KE_HOACH_CHUAN_HOA_DATASET_VA_THUC_NGHIEM_THEO_GOP_Y_THAY.md) | **Kế hoạch Giai đoạn 2 (viết Paper)** — mở sau khi khóa Master v2 (`2.1 → 2.4`). |

### Các file tham khảo & PDF đã xuất trong `dataset_pipeline_v2/`
- `PHAN_CONG_QUY_TRINH_GAN_NHAN_VA_DO_IAA_2_NGUOI.md` — bản phân công chi tiết & Prompt #2 cho Bước `[6]` (`1,432` câu Anti-Greedy).
- `QUY_TRINH_CHUAN_BAO_CAO_BAI_BAO_ASTE.md` — khung 12 giai đoạn quốc tế & ngân hàng trích dẫn.
- `ASTE_BENCHMARK_METRICS_AND_FORMULAS.md` — công thức toán học Cohen's κ, Pairwise Span-F1, IoU-50.
- `HUONG_DAN_CONG_CU_AUDIT_ASTE.md` — cách dùng `audit_index_integrity.py`, `verify_batch_50.py`, `span_helper.py`.
- `GHI_CHU_LY_GIAI_CO_MAU_N100_VA_DOI_SANH.md` — lý giải thống kê cỡ mẫu `N=100/vòng`.
- `BAO_CAO_TONG_QUAN_HE_THONG_RADINET.pdf`, `BAO_CAO_QUY_TRINH_GAN_NHAN_VA_CHUAN_HOA_DATASET_RADINET_V2.pdf`, `DOI_SANH_QUY_TRINH_GAN_NHAN_RADINET_VS_4_PAPER_QUOC_TE.pdf` — bộ PDF đã gửi Thầy (16/12/2026).

---

## 2. NHÓM 2 — BÁO CÁO & SLIDE ĐỒ ÁN SE363 (`documents/se363_final_report/`)
Chỉ mở khi cập nhật báo cáo Word/PDF và slide nộp lại Thầy ở **Giai đoạn `[11]`** (sau khi hoàn tất `[5]–[10]`).

---

## 3. NHÓM 3 — HỆ THỐNG & LỊCH SỬ CŨ (`documents/*.md` ở thư mục gốc)

### 3A. Tài liệu hệ thống / Big Data / Dashboard *(không liên quan gán nhãn)*
- `AI_MICROSERVICE_QUICKSTART.md`
- `SYSTEM_ARCHITECTURE_AND_RUNBOOK.md`
- `UNIFIED_SYSTEM_GUIDE.md`
- `MODULAR_MULTI_PANEL_DASHBOARD_ARCHITECTURE.md`
- `PROJECT_HANDOVER_AND_SYSTEM_OVERVIEW.md`
- `KE_HOACH_CAI_THIEN_STREAMING_LAKEHOUSE_CLUSTERING_ROUTING.md`
- `BAO_CAO_KIEM_TRA_VAN_HANH_2026_11_18.md`

### 3B. Lịch sử dataset & audit v1 cũ *(ĐÃ THAY THẾ bởi `dataset_pipeline_v2/` — KHÔNG dùng để gán nhãn!)*
- `BI_QUYET_GAN_NHAN_VA_AUDIT_DATASET_ASTE.md` *(⚠️ bản v1 cũ — **đừng dùng**, hãy dùng `CAM_NANG` v2.1 ở Nhóm 1)*
- `PHASE2_EVALUATION_COHEN_KAPPA_AND_PHASE3_ALLOCATION.md`
- `PHASE3_RECOVERY_AUDIT_REPORT.md`
- `CHECKPOINT_AUDIT_PHASE3_THUAN.md`
- `BAO_CAO_RA_SOAT_TOAN_VAN_PHASE3_THUAN.md`
- `BAO_CAO_THAM_DINH_TINH_HOP_LE_BAI_BAO_VA_DE_XUAT_BASELINE.md`
- `KE_HOACH_XU_LY_REVIEW_VA_HOAN_THIEN_BAI_BAO_ASTE.md`
- `BAO_CAO_TRINH_BAY_THAY_PAPER_ASTE.md`
