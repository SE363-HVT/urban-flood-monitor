# PHÂN CÔNG QUY TRÌNH GÁN NHÃN, ĐO IAA ĐA VÒNG & CHUẨN HÓA MASTER 12.7K (CHO THUẬN, HƯNG & AI AGENT)

> **Phạm vi tài liệu này:** Tập trung **100% vào Giai đoạn 1 — Chuẩn hóa Quy trình Gán nhãn & Lấy trọn bộ Thông số IAA / QC chuẩn quốc tế** (theo góp ý #1 của Thầy và Quy trình 12 giai đoạn). Các hạng mục Giai đoạn 2 sẽ triển khai theo đúng trình tự 4 bước *(2.1 Phân tích lỗi nền → 2.2 Làm giàu bảo toàn span → 2.3 Phân tích lỗi đối chứng → 2.4 Thực nghiệm bỏ mẫu gán tay vs. LLM)* sau khi khóa xong bộ dữ liệu chuẩn này (xem tổng thể tại [`KE_HOACH_CHUAN_HOA_DATASET_VA_THUC_NGHIEM_THEO_GOP_Y_THAY.md`](KE_HOACH_CHUAN_HOA_DATASET_VA_THUC_NGHIEM_THEO_GOP_Y_THAY.md)).  
> **Quy tắc gán nhãn bắt buộc:** [`CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md`](CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md) *(Phiên bản v2.1 — Anti-Greedy Core Opinion: giữ trọn ý chính tự nhiên, KHÔNG ép trần cứng `≤ 7` token, chỉ chặn tham lam kéo lấn sau dấu phẩy và từ rìa thừa)*.
> **Bộ Báo cáo PDF đồng bộ gửi Giảng viên:** [`BAO_CAO_TONG_QUAN_HE_THONG_RADINET.pdf`](BAO_CAO_TONG_QUAN_HE_THONG_RADINET.pdf) *(2 trang)* & [`BAO_CAO_QUY_TRINH_GAN_NHAN_VA_CHUAN_HOA_DATASET_RADINET_V2.pdf`](BAO_CAO_QUY_TRINH_GAN_NHAN_VA_CHUAN_HOA_DATASET_RADINET_V2.pdf) *(3 trang)*.

---

## PHẦN 0: TỔNG QUAN TÍCH HỢP STAGE-0 & KHUNG 12 GIAI ĐOẠN QUỐC TẾ (CHỐNG QUÊN)

Quy trình gán nhãn hiện tại kế thừa **100% thành quả Stage-0** ([`data/audit/STAGE0_AUDIT_AND_FREEZE_REPORT.md`](../../data/audit/STAGE0_AUDIT_AND_FREEZE_REPORT.md)) và khớp nối trọn vẹn **12/12 giai đoạn chuẩn quốc tế** ([`QUY_TRINH_CHUAN_BAO_CAO_BAI_BAO_ASTE.md`](QUY_TRINH_CHUAN_BAO_CAO_BAI_BAO_ASTE.md)) — không làm lại thừa, không bỏ sót bước nào:

| Khối 12 Giai đoạn Quốc tế | Trạng thái | Tích hợp & Bằng chứng đã khóa trong Repo |
| :--- | :---: | :--- |
| **`[0]` Task Spec & Schema** | ✅ Xong | Chốt **Location-Anchored Flood Impact ASTE** + Cẩm nang **v2.1 Anti-Greedy**; Stage-0 Audit 200 mẫu (`audit_200_drift_summary.json`) đạt **`2.50%` drift `≤ 10%` (Gate 1A PASS)** → không phải gán lại toàn bộ `6,880` câu thật. |
| **`[1]` Acquire** | ✅ Xong | `6,880` câu thật từ 4 nền tảng, đã tách cờ nguồn `news` (`2,713` = `39.4%`) vs. `social` (`4,167` = `60.6%`). |
| **`[2]` Normalize** | ✅ Xong | Đã bóc sạch **`5,457` hashtag provenance** ra metadata (`0` ký tự `#` còn lại), giữ nguyên 100% span (`0` lỗi index). |
| **`[3]` Dedup** | ✅ Xong | Exact hash + `parent_id` (`3,114` nguồn) + TF-IDF/Jaccard `≥ 0.90` → **`0` cặp near-duplicate `train↔dev/test`**. |
| **`[4]` Sample** | ✅ Xong | Đã trích sẵn **`400` mẫu Pilot 4 vòng (`4 × 100`)** (loại trừ `200` mẫu Stage-0, `0` câu `test` trong `R1–R3`, `R4 = 60 train / 15 dev / 25 test`, `400/400` `parent_id` độc lập) + **`1,432` câu hàng đợi Bước 2**. |
| **`[9]` Frozen Splits** | ✅ Đã khóa ID | Đóng băng duy nhất `train 5,504` / `dev 688` / `test 688` (`split_ids.json` + SHA-256 bất biến). |
| **`[5]` Pilot IAA (4 vòng)** | ✅ **Xong (100%)** | **Phần 3 tài liệu này — ĐÃ HOÀN TẤT:** Đủ 4 vòng (`4 × 100 = 400`); `R4` (`v2.3-final 🔒`) **PASS `7/7` cổng** (`Triplet Strict = 85.80%`, `IoU≥0.5 = 92.61%`, `test Strict = 85.39%`), `r1..r4_gold.txt` **`ERROR = 0`**, đã xuất [`iaa_4rounds_summary.json`](../../data/audit/iaa_4rounds/iaa_4rounds_summary.json) & Hình 1 [`iaa_4rounds_learning_curve.png`](../../data/audit/iaa_4rounds/iaa_4rounds_learning_curve.png) (đối chiếu Stage-0 `31.16%`). |
| **`[6]`–`[7]` Standardize & QC `< 5%`** | 🟡 **Kế tiếp ngay** | **Phần 4 tài liệu này:** Rà Anti-Greedy `1,432` câu thật (`dev_146` & `test_118` chấm độc lập 2 người 100%; `train 1,168` Thuận 1 lượt) + **vá luôn 5 ca drift Stage-0 (`A009`, `A066`, `A086`, `A100`, `A197`)** + **Hưng hậu kiểm Expert QC độc lập `200` câu `train` `< 5%`**. |
| **`[8]`, `[10]`, `[11]–[12]`** | ⏳ **Giai đoạn 2** | Nằm ở [`KE_HOACH_CHUAN_HOA_DATASET_VA_THUC_NGHIEM_THEO_GOP_Y_THAY.md`](KE_HOACH_CHUAN_HOA_DATASET_VA_THUC_NGHIEM_THEO_GOP_Y_THAY.md): Trình tự 4 bước: `2.1` Phân tích lỗi nền (`E1–E6`) → `2.2` Làm giàu bảo toàn span (`M0–M6`) → `2.3` Phân tích lỗi đối chứng + Sanity check `SemEval` → `2.4` Ablation bỏ mẫu gán tay vs. LLM; Datasheet/Data Statement v2 & Zenodo DOI. |

> **Ghi nhớ chống quên — 5 ca `3_true_annotation_drift` từ Stage-0 bắt buộc vá khi chốt `master_v2_clean_12k7.jsonl`:**  
> `A009` (`dev`, `TPHCM` → `hệ thống thoát nước`), `A066` (`test`, `TP. HCM` → `Dự án chống ngập quy mô lớn nhất TP. HCM`), `A086` (`test`, `TP. HCM` → `hệ thống cống ngăn triều`), `A100` (`test`, `TPHCM` → `dự án chống ngập 10 . 000 tỷ đồng`), `A197` (`train`, `TPHCM` → `công trình chống ngập`). *(Chi tiết xem [`data/audit/audit_200_drift_summary.json`](../../data/audit/audit_200_drift_summary.json)).*

---

## PHẦN 1: CHỐT FILE MASTER 12,749 MỚI NHẤT (NGUỒN SỰ THẬT DUY NHẤT)

Bản Master tổng hợp sạch sau Stage-0 (đã bóc sạch **`5,457` hashtag**, khử `0` near-duplicate `train↔test`, `0` lỗi index) đã được tạo sẵn và kiểm định tại thư mục `data/processed/aste_frozen_real_plus_allsyn/` bằng script [`scripts/dataset/build_frozen_master_12k7.py`](../../scripts/dataset/build_frozen_master_12k7.py):

| Tệp Master chuẩn mới nhất | Vai trò sử dụng | Quy mô & Mã băm SHA-256 |
| :--- | :--- | :--- |
| **`data/processed/aste_frozen_real_plus_allsyn/master_frozen_12k7.jsonl`** | **Nguồn gốc duy nhất (Single Source of Truth)** cho mọi bước lấy mẫu Pilot IAA và lọc hàng đợi rà soát Anti-Greedy. Chứa đủ `record_id`, `split`, `is_real`, `source_group` (`news`/`social`/`synthetic_*`), `text`, `triplets_semeval_v2`, `triplets_readable`, `has_comma_in_opinion`, `max_opinion_len`, `needs_anti_greedy_review`. | `12,749` câu (`6,880` thật + `5,869` synthetic)<br>`15,618` triplets<br>`SHA-256: 35a6a36f... (khớp 1-1 thứ tự dòng `0..12748` của `master_v4_12k7`)` |
| **`data/processed/aste_frozen_real_plus_allsyn/master_frozen_12k7_triplets.txt`** | Bản phẳng chuẩn SemEval-V2 (`text####[...]`) khớp 1-1 với `{train, dev, test}_triplets.txt`. | `12,749` dòng (`train 11,373` / `dev 688` / `test 688`)<br>`SHA-256: e507fcd0... (khớp 1-1 thứ tự dòng `0..12748` của `master_v4_12k7`)` |
| **`data/processed/aste_frozen_real_plus_allsyn/master_frozen_12k7_summary.json`** | Bảng tổng hợp thống kê & số lượng câu bị gắn cờ `needs_anti_greedy_review`. | Real cần rà soát: **`1,432 / 6,880` câu** (`train 1,168`, `dev 146`, `test 118`). |

> **Lưu ý về cờ `needs_anti_greedy_review` trong Master:** Cờ này **KHÔNG loại bỏ hay tự cắt ngắn** câu dài. Nó chỉ đánh dấu các câu có **Opinion chứa dấu `,` / `;` (`1,052` câu thật)** hoặc **Opinion dài `≥ 10` token (`1,153` câu thật)** để người/Agent mở ra kiểm tra xem có bị tham lam ôm mệnh đề bổ nghĩa phụ hay không. Nếu là 1 ý chính liền mạch tự nhiên thì **giữ nguyên (`KEEP`)**.

---

## PHẦN 2: NGUYÊN TẮC VẬN HÀNH 2 NGƯỜI + AI AGENT (CHUẨN KHOA HỌC & CHỐNG RÒ RỈ)

Trong thực tế, **Thuận** và **Hưng** sử dụng **AI Agent để hỗ trợ gán nhãn nhanh và chuẩn hóa chỉ số**, sau đó **mỗi người trực tiếp dò soát và chịu trách nhiệm cuối cùng** trên bộ nhãn của mình trước khi tính chỉ số đồng thuận (*Human-Verified Independent Annotation*). Để chỉ số **Cohen's $\kappa$ và Pairwise Span-F1** trung thực, có giá trị khoa học và không bị sai lệch (*leakage* / *peer conformity*), **bắt buộc tuân thủ 5 quy tắc sắt**:

1. **Cách ly 2 phiên độc lập (Strict Blind Isolation):**
   - **Thuận** chạy **Agent A** trên máy/phiên của Thuận → tự dò lại kết quả → lưu vào thư mục riêng `round_{k}/thuan/r{k}_thuan.txt`.
   - **Hưng** chạy **Agent B** trên máy/phiên của Hưng → tự dò lại kết quả → lưu vào thư mục riêng `round_{k}/hung/r{k}_hung.txt`.
   - **CẤM TUYỆT ĐỐI:** Không dùng chung 1 file kết quả rồi sửa qua lại, không đưa nhãn cũ của tập Master vào input của 4 vòng Pilot IAA, không gửi file cho nhau xem trước khi cả 2 khóa vòng!
2. **Input 4 vòng Pilot phải là Văn bản Trắng 100% (`*_blind_input.jsonl`):**
   - Chỉ chứa `pilot_id`, `record_id`, `text` (đã tách dấu câu sạch, **không có** cột `triplets`).
3. **Bắt buộc có bước Người Dò Lại (Human Spot-Check & Final Sign-off):**
   - Sau khi Agent xuất nháp cho mỗi lô (`100` câu), Thuận và Hưng **bắt buộc đọc rà toàn bộ các ca có `[]`, các ca có dấu phẩy, và các ca tách `≥ 2` triplet** để xác nhận đúng ý hiểu của chính mình (Agent có thể trượt biên hoặc hiểu sai ngữ cảnh địa phương TP.HCM).
4. **Chỉ họp phân xử SAU KHI khóa số liệu vòng `k`:**
   - Chạy script tính IAA trước → lưu cố định `round_k_metrics.json` → **sau đó mới mở file `round_k_disagreements.csv`** để 2 người đối chiếu từng ca lệch, thống nhất đáp án vàng `round_k_gold.txt`, và cập nhật quy tắc biên vào Guideline trước khi bước sang vòng `k + 1`.
5. **Tách rõ thư mục `thuan/` & `hung/` trong từng vòng để 0 xung đột Git (Zero Merge Conflict):**
   ```text
   data/audit/iaa_4rounds/round_{1..4}/
   ├── r{k}_blind_input.jsonl          # File mù chung (chỉ đọc)
   ├── thuan/r{k}_thuan.txt            # Thuận chỉ commit/push vào đây
   ├── hung/r{k}_hung.txt              # Hưng chỉ commit/push vào đây
   ├── r{k}_metrics.json               # Tự sinh khi chạy compute_iaa_round.py --round {k}
   ├── r{k}_disagreements.csv          # Tự sinh để 2 người mở Excel họp phân xử
   ├── r{k}_gold.txt                   # Đáp án vàng chung sau họp
   └── r{k}_adjudication_notes.md      # Ghi chú top 3 nguyên nhân lệch biên
   ```
   *(Bước 2 cũng tách y hệt: `data/audit/v2_reannotation/{queues,thuan,hung,adjudicated}/`.)*

---

## PHẦN 3: BƯỚC 1 — CHẠY 4 VÒNG PILOT ĐO COHEN'S $\kappa$ & PAIRWISE SPAN-F1 (`4 × 100 = 400` MẪU)

Thay vì gán 1 cục `2,000` mẫu như `phase2.txt` trước đây, nhóm thực hiện **4 vòng Pilot cỡ mẫu đồng đều (`4 × N = 100 = 400` câu)** theo tinh thần của *UIT-ViSD4SA* (PACLIC 2021) và *Vi-AbSQA* (ACM TALLIP 2024) để giữ phương sai ổn định trên **Đường cong học IAA (*IAA Learning Curve*)** đưa thẳng vào §3.5 của bài báo. *(Xem thêm kịch bản chạy tự động cho Agent tại [`AGENT_RUNBOOK_CHAM_IAA_VA_PHAN_XU_MOI_VONG.md`](AGENT_RUNBOOK_CHAM_IAA_VA_PHAN_XU_MOI_VONG.md).)*

### 3.1. Cấu trúc 4 Lô Mẫu Phân Tầng Đồng đều (`4 × 100 = 400` câu từ `master_frozen_12k7.jsonl`, `is_real == true`, không trùng lặp)

| Vòng | Số câu (`N`) | Thành phần phân tầng bắt buộc trong mỗi vòng (7 tầng số nguyên tròn) | Thư mục làm việc | File đầu vào mù (text trắng) |
| :-: | :-: | :--- | :--- | :--- |
| **Vòng 1 (`R1`)** | **100 câu** | `41% News / 59% Social`; `10%` câu rỗng `[]`; **`40%`** câu khó (`needs_anti_greedy_review`); **100% từ `train/dev` (`84 train + 16 dev`, `0` câu `test`)**; `100/100` `parent_id` độc lập. | `data/audit/iaa_4rounds/round_1/` | `r1_blind_input.jsonl` ✅ |
| **Vòng 2 (`R2`)** | **100 câu** | `38% News / 62% Social`; `10%` câu rỗng `[]`; **`40%`** câu khó; **100% từ `train/dev` (`89 train + 11 dev`, `0` câu `test`)**; không trùng `R1`. | `data/audit/iaa_4rounds/round_2/` | `r2_blind_input.jsonl` ✅ |
| **Vòng 3 (`R3`)** | **100 câu** | `39% News / 61% Social`; `10%` câu rỗng `[]`; **`40%`** câu khó; **100% từ `train/dev` (`90 train + 10 dev`, `0` câu `test`)**; không trùng `R1–R2`. | `data/audit/iaa_4rounds/round_3/` | `r3_blind_input.jsonl` ✅ |
| **Vòng 4 (`R4 — Chốt chuẩn`)** | **100 câu** | `39% News / 61% Social`; `10%` câu rỗng `[]`; **`40%`** câu khó; chấm trên **Guideline đã đóng băng (`v2.3-final`)** (gồm **`60 train + 15 dev + 25 test`** để kiểm chứng tổng quát hóa sang eval). | `data/audit/iaa_4rounds/round_4/` | `r4_blind_input.jsonl` ✅ |

> **Tổng 4 vòng:** **`400` câu thật độc lập (`5.81%` tập thật)** (vượt xa `50` câu của *Polish-ASTE* và ngang chuẩn kiểm định kép `5–10%` của *Artstein & Poesio, 2008*). Đã loại trừ hoàn toàn `200` câu Stage-0 trước đó (`0` trùng lặp) và cách ly `0` câu `test` khỏi `R1–R3` để tránh rò rỉ tập test vào quá trình chỉnh sửa Guideline!

### 3.2. Phân Công Chi Tiết Từng Bước Cho Thuận & Hưng Trong Mỗi Vòng `R1 → R4`

| Bước | Người phụ trách | Hành động cụ thể (Làm tuần tự từng vòng `R1`, xong mới sang `R2`...) | Đầu ra bắt buộc |
| :-: | :---: | :--- | :--- |
| **1.1** | **Thuận** *(ĐÃ XONG ✅)* | Đã chạy `scripts/dataset/sample_4round_pilot.py` trích sẵn 4 bộ mù `r1..r4_blind_input.jsonl` (`4 × 100 = 400`, `seed=42`, chỉ lấy câu thật `is_real=true`, xóa sạch cột `triplets`) và đồng bộ lên repo. | `data/audit/iaa_4rounds/round_{1..4}/r{k}_blind_input.jsonl` + `pilot_manifest.json` ✅ |
| **1.2A** | **Thuận + Agent A** | Giao `r{k}_blind_input.jsonl` + **Cẩm nang v2.1** + **Prompt #1 (Phần 5 / `AGENT_RUNBOOK`)** cho Agent A gán mù → **Thuận tự dò lại toàn bộ 100 câu** (đặc biệt các câu có dấu phẩy, câu `POS`, câu rỗng `[]`) → Chạy kiểm tra index `0` lỗi. | `data/audit/iaa_4rounds/round_{k}/thuan/r{k}_thuan.txt` *(+ `.csv` tự sinh khi chấm IAA)* |
| **1.2B** | **Hưng + Agent B** | *(Song song, độc lập 100% với Thuận)* Giao đúng `r{k}_blind_input.jsonl` + **Cẩm nang v2.1** + **Prompt #1 (Phần 5 / `AGENT_RUNBOOK`)** cho Agent B gán mù → **Hưng tự dò lại toàn bộ 100 câu** → Chạy kiểm tra index `0` lỗi. | `data/audit/iaa_4rounds/round_{k}/hung/r{k}_hung.txt` *(+ `.csv` tự sinh khi chấm IAA)* |
| **1.3** | **Thuận** *(hoặc Hưng / Agent)* | Sau khi **cả 2 file `thuan/r{k}_thuan.txt` và `hung/r{k}_hung.txt` đã nằm trên đĩa**, chạy đúng 1 lệnh `compute_iaa_round.py --round {k} --guideline-version <ver>` để tự động tính đủ chỉ số IAA, xuất `r{k}_disagreements.csv` và **tự xuất `.csv` minh chứng Thầy** cho từng người. | `r{k}_metrics.json` + `r{k}_disagreements.csv` + `thuan/r{k}_thuan.csv` + `hung/r{k}_hung.csv` |
| **1.4** | **Thuận & Hưng** *(họp 20–30 phút)* | Mở `r{k}_disagreements.csv`, phân xử 100% ca lệch thành `r{k}_adjudication.csv` (ghi đủ nhãn cuối & lý do) → nhờ Agent chốt đáp án vàng chung `r{k}_gold.txt`. Ghi rõ **top 3 nguyên nhân lệch biên** của vòng đó. | `r{k}_adjudication.csv` + `r{k}_gold.txt` + `r{k}_adjudication_notes.md` |
| **1.5** | **Thuận** *(chủ trì)* & **Hưng** *(duyệt)* | Bổ sung các quy ước vừa thống nhất ở Bước 1.4 vào mục FAQ / Bảng cắt tỉa rìa của [`CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md`](CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md) (`v2.1 → v2.2 → v2.3`), sau đó mới chuyển sang vòng `k + 1`. *(Riêng sau `R3`, **đóng băng Guideline** để đo `R4` khách quan!)* | Bản Guideline cập nhật (`v2.2` sau R1, `v2.3` sau R2, **Final Lock `v2.3-final`** sau R3) |

**Lệnh PowerShell chạy sẵn cho mỗi vòng (Copy-Paste trực tiếp từ thư mục gốc repo):**
```powershell
# 1) Tự kiểm tra 0 lỗi index trước khi nộp (thay hung/r1_hung.txt hoặc thuan/r1_thuan.txt)
.\.venv\Scripts\python.exe scripts/audit_index_integrity.py data/audit/iaa_4rounds/round_1/hung/r1_hung.txt

# 2) Khi CẢ 2 file đã có trong thuan/ và hung/ → Chạy đúng 1 lệnh tự tìm file, chấm IAA & xuất CSV minh chứng Thầy:
.\.venv\Scripts\python.exe scripts/dataset/compute_iaa_round.py --round 1 --guideline-version v2.1
```

### 3.3. 6 Thông Số Bắt Buộc Ghi Nhận Sau Mỗi Vòng & Cổng Dừng Mục Tiêu (Target Stopping Gate)

| Vòng | $N$ | `Empty κ` *(Câu rỗng vs Có nhãn)* | `Polarity κ` *(Trên cặp khớp)* | `Aspect Pairwise F1` | `Opinion Strict F1` | `Opinion IoU≥0.50 F1` | `Triplet Strict F1` | `Triplet IoU≥0.50 F1` | Ghi chú cập nhật Guideline |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :--- |
| **`R1`** | `100` | `0.9357` | `0.9668` | `93.10%` | `89.36%` | `92.91%` | **`84.29%`** | `90.58%` | ✅ **Hoàn tất R1** (`33/33` đã phân xử → `r1_gold.txt` `ERROR=0` & chốt **`v2.2`**) |
| **`R2`** | `100` | `0.9572` | `1.0000` | `99.12%` | `86.19%` | `93.72%` | **`85.71%`** | `91.69%` | ✅ **Hoàn tất R2** (`21/21` đã phân xử → `r2_gold.txt` `ERROR=0` & chốt **`v2.3`**) |
| **`R3`** | `100` | `1.0000` | `0.9851` | `95.02%` | `87.59%` | `92.70%` | **`83.04%`** | `91.81%` | ✅ **Hoàn tất R3** (`23/23` đã phân xử → `r3_gold.txt` `ERROR=0` & 🔒 **ĐÓNG BĂNG CỨNG `v2.3-final`**) |
| **`R4`** | `100` | `0.9280` | `0.9578` | `96.27%` | `88.11%` | `94.41%` | **`85.80%`** | `92.61%` | ✅ **Hoàn tất R4 & ĐÓNG GĐ `[5]`** (`v2.3-final 🔒`, `60 train / 15 dev / 25 test`, `test Strict = 85.39%`, `26/26` đã phân xử `21` Thuận / `5` Hưng → `r4_gold.txt` `ERROR=0`, **KHÔNG sửa Guideline**) |
| **TB 4 vòng** | `400` | `0.9552` | `0.9774` | `95.88%` | `87.81%` | `93.44%` | **`84.71%`** | `91.67%` | Kho vàng `400` câu: `673` triplets, `40 []`, TB Op `3.97` tok, `0.00%` dấu phẩy tại R4 • Hình 1 [`iaa_4rounds_learning_curve.png`](../../data/audit/iaa_4rounds/iaa_4rounds_learning_curve.png) |
| **`GĐ [6] test_118`** | `118` | `1.0000` | `0.9714` | `97.01%` | `89.62%` | `94.81%` | **`87.03%`** | `92.47%` | ✅ **HOÀN TẤT & CHỐT VÀNG (26/12/2026) — PASS `7/7`** (`v2.3-final 🔒`, `32/32` đã phân xử `20` Thuận / `12` Hưng → `test_118_gold.jsonl` `ERROR=0`, khớp `10/10` R4) |
| **`GĐ [6] dev_146`** | `146` | `1.0000` | `0.9579` | `97.31%` | `86.59%` | `90.80%` | **`85.28%`** | `88.96%` | ✅ **HOÀN TẤT & CHỐT VÀNG (26/12/2026) — PASS `7/7`** (`v2.3-final 🔒`, `46/46` đã phân xử `38` Thuận / `8` Hưng → `dev_146_gold.jsonl` `ERROR=0`, khớp `6/6` R4) |
| **Gate mục tiêu** | — | **`≥ 0.80`** | **`≥ 0.85`** | **`≥ 85%`** | **`≥ 70%`** | **`≥ 80%`** | **`≥ 65%`** | **`≥ 75%`** | **PASS `7/7` CỔNG TRÊN `R4`, `GĐ [6] test_118` & `GĐ [6] dev_146`!** *(tham chiếu chuẩn quốc tế: Artstein & Poesio 2008, Landis & Koch 1977, UIT-ViSD4SA > 80%, Vi-AbSQA κ = 0.81, Polish-ASTE QC < 5%)* |

> **Nếu Vòng 4 chưa vượt Gate?** Chạy thêm **Vòng 5 (`R5 = 100` câu)** — giống *Vi-AbSQA* (5 vòng) — cho đến khi `R_final` vượt đủ ngưỡng Gate rồi mới khóa Guideline và chuyển sang Phần 4!

---

## PHẦN 4: BƯỚC 2 — CHUẨN HÓA CHỐNG THAM LAM (v2.1) TRÊN `1,432` CÂU THẬT & ĐO TỶ LỆ QC (`< 5%`)

Sau khi **Guideline Final** đã vượt cổng `R4`, nhóm áp dụng chính bộ quy tắc đó để xử lý đúng nhóm **`1,432` câu thật** đang bị gắn cờ `needs_anti_greedy_review == true` trong `master_frozen_12k7.jsonl` (**không chạm vào `5,448` câu thật đã gọn sạch sẵn!**).

### 4.1. Phân Công Thực Thi Đã Thống Nhất Giữa Thuận & Hưng (Tối Ưu Tốc Độ & Độ Sạch Eval)

| Tập dữ liệu cần rà soát Anti-Greedy | Số câu bị gắn cờ | Phân công thực hiện (đã thống nhất) | Hình thức kiểm định chất lượng |
| :--- | :---: | :--- | :--- |
| **`test` (ưu tiên sạch tuyệt đối)** | **`118` câu** | Input: `queues/test_118.jsonl` → Thuận ✅ + Hưng ✅ → IAA **`87.03%` Strict / `92.47%` IoU-50 (PASS 7/7)** → ✅ **ĐÃ CHỐT VÀNG `adjudicated/test_118_gold.jsonl`** (`ERROR=0`, `238` triplets). | **Độc lập 2 người 100% + phân xử 32/32 hoàn tất** (`test_118_adjudication.csv`). |
| **`dev`** | **`146` câu** | Input: `queues/dev_146.jsonl` → Thuận ✅ + Hưng ✅ → IAA **`85.28%` Strict / `88.96%` IoU-50 (PASS 7/7)** → ✅ **ĐÃ CHỐT VÀNG `adjudicated/dev_146_gold.jsonl`** (`ERROR=0`, `296` triplets). | **Độc lập 2 người 100% + phân xử 46/46 hoàn tất** (`dev_146_adjudication.csv`). |
| **`train` (`1,168` câu — ghép 2 lô `584 + 584`)** | **`1,168` câu** | ✅ **ĐÃ CHỐT 100% (2A + 2B + 2C):** `train_part1_thuan_done.jsonl` (`584` câu, `1,209` triplets, `ERROR=0`) + `train_part2_thuan_done.jsonl` (`584` câu, `1,237` triplets, `ERROR=0`) + **`stage0_drift_5_patches.jsonl`** (`5/5` ca drift Stage-0, `ERROR=0`). | Auto-validator index `0` lỗi + kiểm toán 5 lớp (`41/41` khớp R4, `0` mâu thuẫn xuyên tập) + bước kế tiếp: **Hưng Expert QC độc lập `200` câu**. |
| **Tổng cộng (Dữ liệu thật)** | **`1,432` câu** | **Thuận:** `1,168 train + 264 dev/test + 5 drift`; **Hưng:** `264 dev/test` độc lập + **`200` câu Expert QC độc lập trên `train`**! | Hợp nhất thành **`master_v2_clean_12k7.jsonl`** (giữ nguyên `split_ids.json` bất biến). |

### 4.2. Bước Khóa Chất Lượng Cuối — Đo Tỷ Lệ Chỉnh Sửa Chuyên Gia (*Expert QC Correction Rate*, Chuẩn Polish-ASTE `< 5%`)
* Sau khi Thuận hoàn tất chuẩn hóa `1,168` câu `train`, rút ngẫu nhiên phân tầng **`200` câu thật** từ phần `train` để **Hưng hậu kiểm độc lập 100%** (đảm bảo tính khách quan tuyệt đối vì người QC không phải người gán `train`).
* Ghi lại chính xác:
  - Số câu giữ nguyên hoàn toàn (`accepted_as_is`)
  - Số câu phải chỉnh sửa (`corrected`) → Tính **`Expert QC Correction Rate = corrected / 200 × 100%`**.
  - **Cổng nghiệm thu quốc tế:** **`< 5.0%`** (theo đúng tiêu chuẩn báo cáo của *Polish-ASTE*, LREC-COLING 2024). Nếu `> 5%`, rà lại nhóm lỗi lặp lại rồi tái kiểm định!

---

## PHẦN 5: HƯỚNG DẪN & PROMPT CHUẨN CHO AI AGENT (COPY-PASTE CHẠY NGAY)

> **Tại sao viết Prompt theo thuật toán 6 bước dưới đây?** AI Agent rất dễ mắc 3 lỗi kinh điển trên ASTE tiếng Việt: *(1) đếm sai chỉ số token 0-based do không tách dấu câu*, *(2) tham lam kéo Opinion qua dấu phẩy*, *(3) tự ý cắt cụt Opinion dài hợp nghĩa hoặc bịa từ không có trong câu*. Hai Prompt dưới đây khóa chặt cả 3 lỗi đó.

### 5.1. PROMPT #1 — Dành cho AI Agent ở 4 Vòng Pilot IAA (Chấm Mù Từ Văn Bản Trắng)

> **Cách dùng:** Thuận (hoặc Hưng) đính kèm file [`CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md`](CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md) và file `r{k}_blind_input.jsonl`, rồi dán nguyên văn Prompt sau:

```text
VAI TRÒ: Bạn là Chuyên gia gán nhãn ASTE miền Ngập lụt Đô thị TP.HCM (RadiNet).
NHIỆM VỤ: Gán nhãn MÙ 100% (từ văn bản trắng) cho toàn bộ các câu trong file `data/audit/iaa_4rounds/round_{k}/r{k}_blind_input.jsonl` theo đúng Cẩm nang v2.1 trong `documents/dataset_pipeline_v2/CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md`, xuất ra file `data/audit/iaa_4rounds/round_{k}/{thuan|hung}/r{k}_{thuan|hung}.txt` đúng định dạng SemEval-V2.

QUY TRÌNH BẮT BUỘC 6 BƯỚC CHO MỖI CÂU (KHÔNG BỎ SÓT BƯỚC NÀO):
Bước 1 — TÁCH TOKEN 0-BASED:
  - Tách câu đầu vào theo khoảng trắng (`tokens = text.split()`). Dấu câu đã được tách sẵn thành token riêng.
  - TUYỆT ĐỐI KHÔNG chỉnh sửa, thêm, bớt hay gộp bất kỳ ký tự/token nào của `text`.

Bước 2 — KIỂM TRA PHẠM VI (EMPTY GATE):
  - Nếu câu là quảng cáo, spam, meme không nói tình trạng ngập/thoát nước, hoặc ngập ở tỉnh khác (Hà Nội, Đà Nẵng, miền Trung...) KHÔNG liên quan TP.HCM → xuất ngay `text####[]` và dừng.

Bước 3 — BÓC TÁCH ASPECT (LOCATION-ANCHORED):
  - Lấy đúng thực thể địa danh/hạ tầng/thủy văn (`đường`, `cầu`, `chợ`, `hầm chui`, `phường`, `sông/rạch`, `hệ thống thoát nước`, `cống`, `dự án chống ngập`, `TPHCM`/`TP. Hồ Chí Minh`/`Sài Gòn`).
  - Bảo toàn tiền tố hạ tầng (`cầu Bình Triệu`, `chợ Thủ Đức`, `hầm chui ...`).
  - Cắt sạch từ thừa đầu/đuôi (`thường xuyên`, `xảy ra tình trạng`, `nha`).
  - Nếu liệt kê nhiều tuyến đường (`Lã Xuân Oai , Nguyễn Duy Trinh`) → tách thành các Aspect độc lập.
  - Nếu câu có tiền tố `Tại TP. Hồ Chí Minh , ...` thì Aspect toàn thành phố nằm tại `[1, 2, 3, 4]`.
  - CẤM gán `ùn tắc`, `nước dâng`, `trời mưa`, `tình trạng` làm Aspect.

Bước 4 — BÓC TÁCH OPINION THEO LUẬT CHỐNG THAM LAM (ANTI-GREEDY v2.1):
  - Lấy trọn cụm vị từ / tính từ / mô tả ý chính liền mạch bảo toàn đầy đủ cường độ/chiều sâu ngập (`ngập sâu lút bánh xe`, `ngập hơn nửa bánh xe máy`, `chưa đáp ứng khả năng tiêu thoát nước`).
  - KHÔNG ép cắt ngắn cơ học nếu đó là 1 ý chính liền mạch dài 8–10 token hợp nghĩa.
  - CẤM 2 LỖI:
    (a) CẤM cộc lốc chỉ lấy chữ `ngập` khi câu có định lượng chiều sâu đi kèm; CẤM lấy danh từ vị trí `"đoạn ngập"`.
    (b) CẤM tham lam kéo 1 span Opinion vắt qua dấu phẩy `,` hoặc `;` để ôm thêm mệnh đề bổ nghĩa phụ / cảm thán phía sau.
  - CẮT SẠCH RÌA:
    * Rìa trái bỏ: mốc thời gian (`sáng nay`, `chiều 28/9`), liên từ (`khiến`, `làm`, `do`, `nên`, `nhưng`), cụm vỏ rỗng (`xảy ra tình trạng`), chủ ngữ lặp không cần thiết (`người dân`, `các phương tiện`).
    * Rìa phải bỏ: dấu câu (`,`, `.`, `!`, `?`), tiểu từ khẩu ngữ (`nha`, `nhé`, `luôn á`, `mọi người ơi`).
  - XỬ LÝ CÂU DÀI ĐA VẾ:
    * Nếu vế sau dấu `,` chỉ là giải thích lặp lại / cảm thán → CẮT BỎ, chỉ giữ 1 Opinion ý chính mạnh nhất.
    * Nếu vế sau dấu `,` diễn đạt 1 trục trạng thái ĐỘC LẬP (Mức độ ngập vật lý vs. Hậu quả giao thông như `xe chết máy` vs. Phục hồi `nước rút nhanh` vs. Cảnh báo kỹ thuật `vượt báo động 3`) HOẶC có CỰC TÍNH ĐỐI LẬP (`NEG` + `POS`) → TÁCH thành 2–3 triplet độc lập chia sẻ cùng Aspect (tối đa ≤ 3 Opinion/Aspect, không chồng lấn, không lặp nghĩa).

Bước 5 — GÁN NHÃN POLARITY THEO NGỮ CẢNH:
  - `POS`: nước rút, khô ráo, hết ngập, giảm ngập, khen thoát nước tốt, dự án/giải pháp chống ngập hiệu quả.
  - `NEU`: dự báo, cảnh báo nguy cơ, mức báo động, theo dõi/quan trắc, câu hỏi thăm tình hình (`có ngập không`).
  - `NEG`: ngập thực tế, nước tràn vào nhà, xe chết máy, dắt bộ, ùn tắc do ngập, hệ thống cống quá tải.

Bước 6 — TỰ KIỂM CHỨNG CHỈ SỐ (REVERSE ASSERTION BẮT BUỘC):
  - Trước khi ghi từng dòng, bắt buộc chạy đoạn code Python kiểm tra:
    1) Mọi chỉ số trong `a_idx`, `o_idx` đều liên tục, 0-based, nằm trong `[0, len(tokens)-1]`.
    2) Ghép `" ".join(tokens[i] for i in a_idx)` và `" ".join(tokens[i] for i in o_idx)` phải khớp 100% nguyên văn từ đã chọn, KHÔNG chứa dấu phẩy `,`/`;` ở đầu/đuôi hoặc cắt ngang 2 mệnh đề.
    3) Số dòng xuất ra bằng CHÍNH XÁC số dòng file đầu vào và đúng thứ tự.

ĐỊNH DẠNG ĐẦU RA (`r{k}_{thuan|hung}.txt` — mỗi câu đúng 1 dòng, KHÔNG thêm số thứ tự hay markdown):
<text_nguyên_văn>####[([a_start, ..., a_end], [o_start, ..., o_end], 'POL'), ...]
(Nếu câu rỗng: `<text_nguyên_văn>####[]`)
```

---

### 5.2. PROMPT #2 — Dành cho AI Agent Ở Bước 2 (Rà soát Chống Tham lam v2.1 trên `1,432` câu bị gắn cờ)

> **Cách dùng:** Dùng cho hàng đợi `needs_anti_greedy_review == true` (`train` 584 câu/người, `dev` 146 câu, `test` 118 câu). Agent **phải phân loại rõ 3 hành động (`KEEP` / `TRIM` / `SPLIT`) kèm lý do ngắn** để Thuận/Hưng dò lại cực nhanh trước khi chốt!

```text
VAI TRÒ: Bạn là Chuyên gia Kiểm định Chất lượng (QA Auditor) bộ dữ liệu ASTE Ngập lụt TP.HCM (RadiNet v2.1).
NHIỆM VỤ: Rà soát các bản ghi bị gắn cờ `needs_anti_greedy_review == true` (Opinion chứa dấu phẩy `,`/`;` hoặc dài ≥ 10 token) theo đúng Cẩm nang v2.1 (`documents/dataset_pipeline_v2/CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md`).

NGUYÊN TẮC CỐT LÕI (ANTI-GREEDY, KHÔNG CẮT CỨNG ĐỘ DÀI):
Với mỗi câu đầu vào (có sẵn `record_id`, `text`, `triplets_readable`), đánh giá từng triplet và chọn ĐÚNG 1 TRONG 3 HÀNH ĐỘNG:
1. `KEEP` (Giữ nguyên 100%): Khi Opinion tuy dài (ví dụ 8–11 token) nhưng là MỘT ý chính liền mạch tự nhiên, không chứa dấu phẩy `,`/`;`, không dính mệnh đề bổ nghĩa phụ hay từ rìa thừa (VD: `chưa đáp ứng khả năng tiêu thoát nước`).
2. `TRIM` (Rút gọn ý chính): Khi Opinion đang tham lam kéo dính dấu phẩy `,`/`;`, vế cảm thán/bình luận lặp nghĩa, mốc thời gian, liên từ (`khiến`, `làm`, `nhưng`), hoặc tiểu từ (`nha`, `luôn á`). Cắt sạch phần thừa nhưng GIỮ TRỌN định lượng & cường độ cốt lõi của ý chính.
3. `SPLIT` (Tách đa bộ ba có kiểm soát): Khi 1 Opinion cũ đang gộp 2–3 vế độc lập ngăn cách bởi dấu phẩy hoặc liên từ thuộc các trục khác nhau (VD: Mức độ ngập `ngập sâu 0,5m` + Hậu quả giao thông `hàng loạt xe chết máy`, HOẶC đối lập cực tính `NEG` + `POS`). Chỉ tách khi đạt đủ Cổng 4-Check (độc lập trục, không chồng lấn, không dấu phẩy, tối đa ≤ 3 Opinion/Aspect).

YÊU CẦU BẮT BUỘC:
- Giữ nguyên tuyệt đối `text` gốc (không sửa token), bảo toàn các Aspect đúng (chỉ sửa Aspect nếu thấy rõ lỗi dính từ rác hoặc sót tiền tố hạ tầng).
- Chạy script Python tự kiểm tra Reverse Assertion 100% cho mọi chỉ số 0-based trước khi xuất file.

ĐỊNH DẠNG ĐẦU RA (JSONL — mỗi dòng 1 JSON hợp lệ để người dùng dò soát nhanh):
{
  "record_id": "...",
  "action": "KEEP | TRIM | SPLIT",
  "reason": "Giải thích ngắn gọn <= 20 từ vì sao KEEP/TRIM/SPLIT",
  "old_triplets_readable": [...],
  "new_triplets_readable": [{"aspect": "...", "opinion": "...", "polarity": "NEG|NEU|POS"}],
  "new_triplets_semeval_v2": [[[a_idx], [o_idx], "POL"], ...]
}
```

---

## PHẦN 6: CHECKLIST NGHIỆM THU GIAI ĐOẠN 1 (TRƯỚC KHI SANG GIAI ĐOẠN 2)

Hoàn thành xong 6 gạch đầu dòng dưới đây nghĩa là **nhóm đã có trọn vẹn toàn bộ thông số chuẩn quốc tế cho phần Quy trình Gán nhãn (§3.5) của bài báo** và sẵn sàng chuyển sang Giai đoạn 2 (*2.1 Phân tích lỗi nền → 2.2 Làm giàu bảo toàn span → 2.3 Phân tích lỗi đối chứng → 2.4 Thực nghiệm bỏ mẫu gán tay vs. LLM*):

- [x] **Stage-0 nền móng đã khóa (`[0]–[4], [9]`):** Audit 200 mẫu (`2.50%` drift PASS Gate 1A, IAA mốc Before `31.16%`), bóc `5,457` hashtag, `0` near-duplicate `train↔test`, khóa `master_frozen_12k7.jsonl` & `split_ids.json`. ✅ *(Đã hoàn thành)*
- [x] **Cẩm nang v2.1 Anti-Greedy & Bộ công cụ IAA đã chốt:** Không ép trần cứng `≤ 7` token, tạo sẵn 4 vòng mù (`4 × 100 = 400` câu), 4 hàng đợi Bước 2 (`1,432` câu), thư mục tách `thuan/` & `hung/` từng vòng, và script tự chấm `compute_iaa_round.py --round K --guideline-version <ver>` (xuất thêm CSV minh chứng Thầy). ✅ *(Đã hoàn thành)*
- [x] **Đường cong IAA 4 vòng (`400` câu):** Đủ `r1..r4_metrics.json`, `r1..r4_adjudication.csv`, `r1..r4_gold.txt` (`ERROR = 0`), `r1..r4_adjudication_notes.md`, `thuan/r{k}_thuan.csv`, `hung/r{k}_hung.csv`, `iaa_4rounds_summary.json` & **Hình 1 [`iaa_4rounds_learning_curve.png`](../../data/audit/iaa_4rounds/iaa_4rounds_learning_curve.png)** — **`R4` (`v2.3-final 🔒`) PASS `7/7` cổng** (`Triplet Strict 85.80%`, `IoU≥0.5 92.61%`, `Aspect 96.27%`, `Op IoU-50 94.41%`, `Polarity κ 0.9578`, `Empty κ 0.9280`, `test Strict 85.39%`). ✅ *(Đã hoàn thành 100% — 26/12/2026)*
- [x] **Chuẩn hóa Anti-Greedy `1,432` câu thật + Vá 5 ca drift Stage-0 (`A009`, `A066`, `A086`, `A100`, `A197`):** `dev_146` & `test_118` đã chấm độc lập 2 người 100% + phân xử khóa vàng (`PASS 7/7`); `train` (`1,168`) Thuận đã hoàn tất 100% theo `v2.3-final 🔒` (`ERROR = 0`, `41/41` khớp R4, `0` mâu thuẫn xuyên tập) + `stage0_drift_5_patches.jsonl` (`ERROR = 0`). ✅ *(Đã hoàn thành 100% — 26/12/2026)*
- [x] **Expert QC Correction/Revision Rate `< 5%`:** Hưng hậu kiểm độc lập phân tầng `200` câu `train` (`hung/qc_200_hung_review.jsonl`, `ERROR = 0`) → `adjudicated/qc_200_metrics.json` & `qc_200_adjudication.csv`: **Raw `6/200 = 3.00%`** *(CI `[1.38%, 6.39%]`)* / **Confirmed `5/200 = 2.50%`** *(CI `[1.07%, 5.72%]`)* → **PASS `< 5.0%`!** *(Chỉ số phụ hậu kiểm có nhìn nhãn — tách riêng khỏi bảng IAA mù: Raw/Confirmed Triplet Retention F1 = `98.94%` / `99.06%`, Polarity κ = `1.0000`, Empty κ = `0.8547`.)* ✅ *(Hoàn tất 100% — 26/12/2026)*
- [x] **Đóng băng Master v2 & Đồng bộ 6 bộ splits đối xứng:** Xuất `data/processed/aste_frozen_v2_real_plus_allsyn/master_v2_clean_12k7.jsonl` (`12,749` dòng, SHA-256 `17d1877e7cbadc20...`, `ERROR = 0`) + 6 thư mục `aste_frozen_v2_*` (giữ nguyên 100% `split_ids` & `provenance_metadata.jsonl`; trên `6,880` câu thật: Triplets `8,500 → 9,509`, Mean Op `5.32 → 3.79` tok, `Op ≥ 10 tok` `15.27% → 1.66%`, dấu phẩy phi thập phân `13.09% → 0.28%`). ✅ *(Hoàn tất 100% — 26/12/2026)*
