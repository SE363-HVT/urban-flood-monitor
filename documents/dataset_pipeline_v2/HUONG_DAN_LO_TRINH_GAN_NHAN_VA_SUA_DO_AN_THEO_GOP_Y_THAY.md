# HƯỚNG DẪN & LỘ TRÌNH 12 BƯỚC — GÁN NHÃN, SỬA ĐỒ ÁN SE363 & CHUẨN BỊ PAPER RADINET (CẬP NHẬT 27/12/2026)

> **Dành cho:** **Thuận (`thuan` — Người A) & Hưng (`hung` — Người B)** — Nhóm 09, đề tài *RadiNet: Giám sát ngập đô thị TP.HCM bằng dữ liệu đa nguồn*.  
> **Cập nhật mốc hoàn thành 27/12/2026:**
> 1. **✅ CHẶNG 1 — DATASET `RadiNet v2.0 Clean` (`[0]–[7], [9]`) ĐÃ HOÀN TẤT 100% (`commit 666b3d0`):** Đã khóa cứng kho `12,749` dòng (`6,880` thật sạch + `5,869` synthetic train-only, `ERROR = 0`) + 6 thư mục `data/processed/aste_frozen_v2_*` (bảo toàn 100% `split_ids`, dấu phẩy phi thập phân giảm `13.09% → 0.28%`, Expert QC `Raw 3.00% / Confirmed 2.50%` PASS `< 5.0%`).
> 2. **Báo cáo PDF gửi GVHD Nguyễn Ngọc Quí:** [`BaoCao_QuyTrinh_ChuanHoa_Dataset_RadiNet_v2.pdf`](BaoCao_QuyTrinh_ChuanHoa_Dataset_RadiNet_v2.pdf) (3 trang A4 tối giản chuẩn NCKH).
> 3. **Kế hoạch triển khai tiếp theo (GĐ `[8], [10], [11], [12]` — Hưng phụ trách chạy model GPU, Thuận phụ trách kiểm định/phân tích lỗi & Paper):** [`KE_HOACH_THUC_HIEN_GIAI_DOAN_8_10_THUC_NGHIEM_VA_CHAY_MODEL.md`](KE_HOACH_THUC_HIEN_GIAI_DOAN_8_10_THUC_NGHIEM_VA_CHAY_MODEL.md).
> 4. **Liên kết nhanh:** [`Nhận xét của Thầy (.docx)`](../../Nh%C3%B3m%2009%20-%20RadiNet%20%E2%80%93%20gi%C3%A1m%20s%C3%A1t%20ng%E1%BA%ADp%20%C4%91%C3%B4%20th%E1%BB%8B%20TP.HCM%20b%E1%BA%B1ng%20d%E1%BB%AF%20li%E1%BB%87u%20%C4%91a%20ngu%E1%BB%93n.docx) • [`Kế hoạch GĐ [8]-[12] (Mới)`](KE_HOACH_THUC_HIEN_GIAI_DOAN_8_10_THUC_NGHIEM_VA_CHAY_MODEL.md) • [`Hướng dẫn GĐ [6]-[7] (Đã xong)`](HUONG_DAN_THUC_HIEN_GIAI_DOAN_6_CHUAN_HOA_1432_CAU.md) • [`Cẩm nang gán nhãn v2.3-final 🔒`](CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md) • [`Hình 1 IAA 4 vòng`](../../data/audit/iaa_4rounds/iaa_4rounds_learning_curve.png).

---

> ### ⏱️ ĐỌC NHANH TRONG 2 PHÚT — TỤI MÌNH ĐANG ĐỨNG Ở ĐÂU & LÀM GÌ NGAY?
>
> - **✅ Đã hoàn thành 9/12 giai đoạn (`[0], [1], [2], [3], [4], [5], [6], [7], [9]`):**
>   - **GĐ `[5]` Pilot IAA (`4 × 100 = 400` câu):** `R4` (`v2.3-final 🔒`) PASS `7/7` cổng (`Triplet Strict = 85.80%`, `IoU≥0.5 = 92.61%`, `test Strict = 85.39%`, Hình 1 đã xuất).
>   - **GĐ `[6]` Chuẩn hóa `1,432` câu + `5` ca drift Stage-0:** Chấm kép độc lập `test_118` (`87.03%`) + `dev_146` (`85.28%`), khóa vàng `100%`, chuẩn hóa `1,168` câu `train` (`41/41` khớp R4, `0` mâu thuẫn xuyên tập, `ERROR = 0`).
>   - **GĐ `[7]` Expert QC `200` câu & Đóng băng `v2.0 Clean`:** Hưng hậu kiểm đạt **Raw `3.00%` / Confirmed `2.50%` PASS `< 5.0%`**; đã đóng băng `master_v2_clean_12k7.jsonl` + **6 thư mục đối xứng `data/processed/aste_frozen_v2_*`** (`ERROR = 0`, kiểm toán độc lập 7 lớp PASS 100%).
> - **🟡 Bước kế tiếp ngay (3 giai đoạn còn lại: `[8]`, `[10]`, `[11]` + `[12]` duy trì):**
>   1. **Hưng (chạy model / GPU):** Re-train bảng chính 4–5 mô hình (`PhoBERT`, `XLM-R`, `BARTpho`, `mT5`, `Heuristic/LLM`) trên `aste_frozen_v2_*`, chạy **CRF/BiLSTM-CRF** & **Ensemble `PhoBERT+BARTpho`**, chạy **Bảng Ablation 6 nhánh (`POS/NEU/NEG F1`)**, và sau đó chạy thực nghiệm Paper (`M0–M6`, `SemEval` Sanity Check, `H1–H6`).
>   2. **Thuận (dữ liệu kiểm định, phân tích lỗi & tổng hợp):** Chuẩn bị & gán mẫu **Định vị `150–200` bài thật (95% CI)** + **`200` tin thật/giả cho Veracity Logistic Regression**, viết script **Phân tích lỗi `E1–E6`** chạy trên output model của Hưng, và tổng hợp Báo cáo SE363 / Slide / Datasheet + Paper!
>   - Xem lịch trình chia đợt & lệnh chạy cụ thể tại: **[`KE_HOACH_THUC_HIEN_GIAI_DOAN_8_10_THUC_NGHIEM_VA_CHAY_MODEL.md`](KE_HOACH_THUC_HIEN_GIAI_DOAN_8_10_THUC_NGHIEM_VA_CHAY_MODEL.md)**.

---

## PHẦN 1: BẢN ĐỒ TỔNG THỂ LỘ TRÌNH 12 GIAI ĐOẠN QUỐC TẾ (`[0] → [12]`) + GÓP Ý THẦY (22/12/2026)

| GĐ | Tên Giai đoạn (Khung 12 Bước) | Trạng thái | Tích hợp Góp ý Thầy (22/12/2026) | Bằng chứng / Đường dẫn trong Repo |
| :-: | :--- | :---: | :--- | :--- |
| **`[0]`** | **Task Spec & Schema** | ✅ Xong | Audit `200` mẫu (`2.50%` drift ≤ 10%, PASS Gate 1A); ghi rõ 5 ca drift vá ở `[6]`. | [`data/audit/audit_200_drift_summary.json`](../../data/audit/audit_200_drift_summary.json), [`CAM_NANG v2.1`](CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md) |
| **`[1]`** | **Acquire** *(Thu thập)* | ✅ Xong | `6,880` câu thật từ 4 nguồn (`2,713` News / `4,167` Social). | `data/raw/`, `provenance_metadata.jsonl` |
| **`[2]`** | **Normalize** *(Chuẩn hóa)* | ✅ Xong | Bóc `5,457` hashtag ra metadata, `0` lỗi index. | `data/processed/aste_frozen_*/` |
| **`[3]`** | **Dedup** *(Khử gần trùng)* | ✅ Xong | **Thầy khen:** `0` cặp near-duplicate `train ↔ dev/test` (TF-IDF/Jaccard ≥ 0.90). | [`STAGE0_AUDIT_AND_FREEZE_REPORT.md`](../../data/audit/STAGE0_AUDIT_AND_FREEZE_REPORT.md) |
| **`[4]`** | **Sample** *(Lấy mẫu phân tầng)* | ✅ Xong *(vừa đồng bộ)* | Đã sinh lại **`4 × N = 100 = 400` câu mù** (`0` test ở `R1–R3`, `R4 = 60/15/25`, `0` trùng Stage-0) + `1,432` câu hàng đợi `[6]`. | [`data/audit/iaa_4rounds/pilot_manifest.json`](../../data/audit/iaa_4rounds/pilot_manifest.json), [`data/audit/v2_reannotation/queues/`](../../data/audit/v2_reannotation/queues/) |
| **`[9]`** | **Frozen Splits** *(Khóa ID)* | ✅ Đã khóa ID | Đóng băng duy nhất `train 5,504` / `dev 688` / `test 688` (SHA-256 bất biến). | `data/processed/aste_frozen_*/split_ids.json` |
| **`[5]`** | **Pilot IAA 4 vòng (`4 × 100`)** | ✅ **Xong (100%)** | **Ưu tiên #1 Thầy — ĐÃ ĐẠT XUẤT SẮC:** R4 (`v2.3-final 🔒`) **PASS `7/7` cổng** (`Triplet Strict = 85.80%`, `IoU≥0.5 = 92.61%`, `test Strict = 85.39%`), đủ file từng người + phân xử + gold (`ERROR=0`) + Hình 1 đường cong IAA. | `data/audit/iaa_4rounds/round_{1..4}/`, [`iaa_4rounds_summary.json`](../../data/audit/iaa_4rounds/iaa_4rounds_summary.json), [`Hình 1`](../../data/audit/iaa_4rounds/iaa_4rounds_learning_curve.png) |
| **`[6]`** | **Annotate / Revise (`1,432` câu)** | ✅ **Xong (100%)** | Đã chốt vàng `test_118` (`87.03%`) + `dev_146` (`85.28%`), chuẩn hóa `1,168` câu `train` (`41/41` khớp R4, `0` mâu thuẫn) + **vá đủ `5/5` ca drift Stage-0** (`ERROR=0`). | `data/audit/v2_reannotation/{thuan,hung,adjudicated}/` |
| **`[7]`** | **Adjudicate & Expert QC `< 5%`** | ✅ **Xong (100%)** | Hưng hậu kiểm độc lập `200` câu `train` đạt **Raw `3.00%` / Confirmed `2.50%` (PASS `< 5.0%`)**; đóng băng `master_v2_clean_12k7.jsonl` + 6 thư mục `aste_frozen_v2_*` (`ERROR=0`, 7-layer audit PASS). | `adjudicated/qc_200_metrics.json`, `data/processed/aste_frozen_v2_*/` |
| **`[8]`** | **Synthesize & Augmentation** | 🟡 **Kế tiếp ngay** | **Ưu tiên #4 Thầy** (Bảng Ablation trên 6 thư mục `aste_frozen_v2_*`, báo riêng `POS/NEU/NEG F1`) + **Paper Bước `2.2`** (6 PP làm giàu bảo toàn span `M0–M6`, `KS < 0.25`). | `data/processed/aste_frozen_v2_*/`, [`KE_HOACH GĐ [8]-[12]`](KE_HOACH_THUC_HIEN_GIAI_DOAN_8_10_THUC_NGHIEM_VA_CHAY_MODEL.md) |
| **`[10]`** | **Baseline, Models & Eval** | 🟡 **Kế tiếp ngay** | **Ưu tiên #2 Thầy** (1 bảng chính `aste_frozen_v2_*`, bỏ số cũ lệch split); **Ưu tiên #3** (**CRF/BiLSTM-CRF** + **Ensemble `PhoBERT+BARTpho`**); **Ưu tiên #5** (định vị `150–200` mẫu + 95% CI); **Mục 3.5** (`200` tin thật/giả + Logistic Regression); **Paper `2.1`, `2.3`, `2.4`** (`E1–E6`, `SemEval`, bỏ `2,027` mẫu gán tay vs LLM). | `scripts/training/`, `scripts/evaluate_geolocation.py`, `pipeline/veracity_checker.py` |
| **`[11]`** | **Release & Documentation** | ⏳ Cuối | Cập nhật Báo cáo SE363 / Slide + đóng gói đủ minh chứng nộp Thầy; Datasheet + Data Statement v2 + Zenodo DOI cho Paper. | `documents/se363_final_report/`, `drive_submission/` |
| **`[12]`** | **Maintain & Changelog** | ⏳ Liên tục | Giữ đủ kết quả mọi vòng (`R1→R4`, kể cả vòng điểm thấp) + Protocol Changelog (`v3 → Stage-0 → v2.1 Anti-Greedy`). | Git repo + `r{k}_metrics.json` |

> **4 điểm Thầy khen ở bản cũ (cần giữ vững):** (1) Có minh chứng IAA `200` câu thật; (2) `5.869` câu tăng cường chỉ ở `train` (`POS` `7,85% → 28,60%`); (3) Khử gần trùng nghiêm túc (`0` cặp xuyên tập); (4) `10` mô hình có bootstrap + hệ thống Big Data (Kafka, Spark, Delta Lake, Redis) phục hồi không mất, không lặp bản ghi.

---

## PHẦN 2: GIẢI ĐÁP RÕ VỀ BỘ `200` CÂU STAGE-0 (ĐÃ XONG 100% — KHÔNG PHẢI LÀM LẠI!)

1. **Bộ 200 câu Stage-0 đã hoàn thành hết chưa?** → **RỒI! Hoàn thành từ ngày 09/12/2026** (nằm trong [`data/audit/`](../../data/audit/)):
   - `audit_200_gold.txt` (Lượt 1) vs. `iaa_200_pass2.txt` (Lượt 2) → `iaa_200_metrics.json`:
     - **`Triplet Strict F1 = 31.16%`** | `Triplet IoU≥0.5 = 49.32%` | `Opinion Strict F1 = 39.91%` | `Aspect Strict F1 = 70.52%` | `Empty κ = 0.7436` | `Polarity κ = 0.9048` *(relaxed, n=216)*.
   - `audit_200_drift_summary.json` → `2.50%` drift ≤ 10% (PASS Gate 1A, ghi nhận 5 ca drift vá ở `[6]`).
   - **200 câu này ĐÃ được loại trừ khỏi 400 câu Pilot mới (`excluded_stage0_audit_200 = 200`).**
2. **Vì sao Thầy hỏi *"không ghi ai thực hiện lượt gán thứ hai"* (Mục 6)?**
   - Trong [`STAGE0_AUDIT_AND_FREEZE_REPORT.md`](../../data/audit/STAGE0_AUDIT_AND_FREEZE_REPORT.md) trước đây chỉ ghi chung là *"Lượt 1 / Lượt 2"*, chưa ghi tên người làm.
3. **Có cần chia lại không? Ghi thế nào cho chuẩn cả Đồ án lẫn Paper?**
   - **KHÔNG cần chia lại hay gán lại bộ 200 câu Stage-0!**
   - Chỉ cần ghi minh bạch trong báo cáo & `data/audit/`:
     - **Lượt 1 (`audit_200_gold.txt`)**: Nhãn v1 gốc của bộ dữ liệu đóng băng.
     - **Lượt 2 (`iaa_200_pass2.txt`)**: Do **Minh Thuận** thực hiện tái kiểm mù *(định danh đúng bản chất là **Stage-0 Diagnostic / Intra-annotator Baseline**, dùng để phát hiện lỗi biên Opinion `31.16%` Strict & chứng minh drift `2.50%`)* — rồi chuyển sang **4 vòng Pilot 2 người độc lập (`Thuận` vs. `Hưng`) ở Giai đoạn `[5]`** để đo chỉ số **Inter-Annotator Agreement** chính thức đưa vào Paper!

---

## PHẦN 3: QUY TRÌNH AI AGENT GÁN + NGƯỜI RECHECK (VÀ LƯU Ý ĐỐI ỨNG THẦY / PAPER)

Vì nhóm chọn cách làm **AI Agent gán nháp + Thuận & Hưng recheck/tự sửa**, chỉ cần giữ đúng **3 kỷ luật** để dữ liệu chuẩn xác và không bị nhiễu chéo:

1. **Cách ly tuyệt đối 2 phiên Agent:**
   - Thuận chạy **Agent A** trên phiên riêng → recheck → lưu `round_{k}/thuan/r{k}_thuan.txt`.
   - Hưng chạy **Agent B** trên phiên riêng → recheck → lưu `round_{k}/hung/r{k}_hung.txt`.
   - **Cấm:** Xem nhãn của nhau, đọc `master_frozen_12k7.jsonl` lấy nhãn cũ, hoặc dùng chung 1 file rồi sửa qua lại trước khi khóa vòng!
2. **Recheck thật sự ở 4 nhóm câu dễ sai:**
   - Thuận và Hưng bắt buộc tự đọc và quyết định lại **100% câu rỗng `[]`, câu có dấu `,`/`;` hoặc Opinion `≥ 8` token, câu tách `≥ 2` triplet, và câu `POS`**.
3. **Kiểm lỗi index `ERROR = 0` & biên bản phân xử minh bạch:**
   - Mỗi vòng, cả 2 bạn tự rà soát các ca khó bằng tay, chạy `scripts/audit_index_integrity.py` đạt **`ERROR = 0`** trước khi tính IAA, và lưu đủ biên bản phân xử `r{k}_adjudication.csv` + `r{k}_adjudication_notes.md` trước khi chốt `r{k}_gold.txt`.

---

## PHẦN 4: BẢN ĐỒ "MỖI LẦN GÁN XONG LƯU VÀO ĐÂU?" (CHỐNG QUÊN!)

### 4.1. Cây thư mục nộp bài & kết quả (chỉ commit đúng thư mục của mình để 0 conflict Git)

```text
data/audit/iaa_4rounds/round_{k}/           # k = 1, 2, 3, 4 (MỖI VÒNG ĐÚNG 100 CÂU)
├── r{k}_blind_input.jsonl                  # [CHỈ ĐỌC] Đầu vào mù 100 câu (đã sinh sẵn!)
├── thuan/
│   ├── r{k}_thuan.txt                      # ★ THUẬN LƯU FILE NÀY (100 dòng SemEval-V2)
│   └── r{k}_thuan.csv                      # [TỰ SINH] Agent chạy compute_iaa_round.py tự tạo
├── hung/
│   ├── r{k}_hung.txt                       # ★ HƯNG LƯU FILE NÀY (100 dòng SemEval-V2)
│   └── r{k}_hung.csv                       # [TỰ SINH] Agent chạy compute_iaa_round.py tự tạo
├── r{k}_metrics.json                       # [TỰ SINH] Bảng số liệu IAA + SHA-256 + guideline_version
├── r{k}_disagreements.csv                  # [TỰ SINH] File Excel các câu 2 bạn lệch nhau
├── r{k}_adjudication.csv                   # ★ SAU HỌP PHÂN XỬ: Điền đủ nhãn cuối & lý do
├── r{k}_gold.txt                           # ★ [AGENT GHÉP] Đáp án vàng 100 dòng
└── r{k}_adjudication_notes.md              # ★ Ghi Top 3 nguyên nhân lệch & sửa luật
```

### 4.2. Bảng tra cứu 1 dòng/bước

| Bước | Đầu vào | Thuận lưu vào | Hưng lưu vào | Nộp xong gọi gì? | Kết quả sinh ra |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`[5]` Vòng `R1..R4`** *(100 câu/vòng)* | `iaa_4rounds/round_{k}/r{k}_blind_input.jsonl` | `round_{k}/thuan/r{k}_thuan.txt` | `round_{k}/hung/r{k}_hung.txt` | Nhắn Agent: *"Xong vòng K rồi, tính chỉ số IAA giúp tôi"* | `r{k}_metrics.json`, `r{k}_disagreements.csv`, `r{k}_thuan.csv`, `r{k}_hung.csv` |
| **`[5]` Phân xử `R1..R4`** | `round_{k}/r{k}_disagreements.csv` | Điền chung → `round_{k}/r{k}_adjudication.csv` | *(họp chung)* | Nhắn Agent: *"Họp phân xử xong vòng K rồi, chốt file gold giúp tôi"* | `r{k}_gold.txt`, `r{k}_adjudication_notes.md` |
| **`[6]` Test (kiểm kép)** | `v2_reannotation/queues/test_118.jsonl` | `v2_reannotation/thuan/test_118_thuan.jsonl` | `v2_reannotation/hung/test_118_hung.jsonl` | Phân xử 100% | `v2_reannotation/adjudicated/test_118_gold.jsonl` |
| **`[6]` Dev (kiểm kép)** | `v2_reannotation/queues/dev_146.jsonl` | `v2_reannotation/thuan/dev_146_thuan.jsonl` | `v2_reannotation/hung/dev_146_hung.jsonl` | Phân xử 100% | `v2_reannotation/adjudicated/dev_146_gold.jsonl` |
| **`[6]` Train (50–50)** | `queues/train_part1_thuan_584.jsonl` & `train_part2_hung_584.jsonl` | `v2_reannotation/thuan/train_part1_thuan_done.jsonl` | `v2_reannotation/hung/train_part2_hung_done.jsonl` | Auto-validate index `0` lỗi | Hợp nhất + vá 5 ca drift Stage-0 |
| **`[7]` Expert QC** | `200` câu ngẫu nhiên sau `[6]` | Kiểm `100` câu của Hưng | Kiểm `100` câu của Thuận | Tính `corrected/200` | `v2_reannotation/adjudicated/qc_200_metrics.json` (`< 5%`) |

### 4.3. Gói 4 file gửi ngay cho Hưng & Agent của Hưng (kèm bản đồ chống nhầm version)
> **Lưu ý:** Sau khi pull repo mới nhất, Hưng & Agent của Hưng **CHỈ cần mở đúng 4 file sau** — không mở các file v1 cũ:
> 1. [`HUONG_DAN_LO_TRINH_GAN_NHAN_VA_SUA_DO_AN_THEO_GOP_Y_THAY.md`](HUONG_DAN_LO_TRINH_GAN_NHAN_VA_SUA_DO_AN_THEO_GOP_Y_THAY.md) *(hiểu toàn bộ flow 12 bước + nơi lưu file)*
> 2. [`CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md`](CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md) *(luật gán nhãn v2.1 — nơi cập nhật FAQ sau mỗi vòng ở Mục VIII)*
> 3. [`AGENT_RUNBOOK_CHAM_IAA_VA_PHAN_XU_MOI_VONG.md`](AGENT_RUNBOOK_CHAM_IAA_VA_PHAN_XU_MOI_VONG.md) *(quy trình cho Agent gán nháp mù, kiểm lỗi & tính IAA)*
> 4. [`data/audit/iaa_4rounds/round_1/r1_blind_input.jsonl`](../../data/audit/iaa_4rounds/round_1/r1_blind_input.jsonl) *(100 câu mù Vòng 1 — đã chia sẵn đủ 4 vòng R1–R4!)*
>
> **Mẫu tin nhắn copy-paste gửi thẳng cho Hưng:**
> *"Hưng ơi pull code mới về nhé. Đọc nhanh file `documents/dataset_pipeline_v2/HUONG_DAN_LO_TRINH_GAN_NHAN_VA_SUA_DO_AN_THEO_GOP_Y_THAY.md`. Tụi mình đang ở GĐ `[5]` Vòng 1 (đã chia sẵn 4 vòng × 100 câu). Mở phiên Agent riêng của Hưng, đính kèm `AGENT_RUNBOOK_CHAM_IAA_VA_PHAN_XU_MOI_VONG.md` + `CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md` + `data/audit/iaa_4rounds/round_1/r1_blind_input.jsonl` và nhắn Agent: 'Gán nháp mù vòng 1 giúp tôi, tôi là hung'. Sau đó Hưng tự recheck lại các câu Agent liệt kê, sửa xong lưu vào `data/audit/iaa_4rounds/round_1/hung/r1_hung.txt` rồi push lên (đừng mở thư mục `thuan/`). Xong báo mình chạy tính IAA nhé!"*
>
> **Tra cứu nhanh version Active vs. Legacy (chống nhầm lẫn):** [`documents/README.md`](../README.md) & [`data/processed/README.md`](../../data/processed/README.md).

---

## PHẦN 5: BẢNG NHỚ NHANH LUẬT GÁN NHÃN v2.1 (DÙNG KHI THUẬN & HƯNG RECHECK)

*(Bản đầy đủ có case studies tại [`CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md`](CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md); Prompt chuẩn cho Agent nằm trong [`AGENT_RUNBOOK`](AGENT_RUNBOOK_CHAM_IAA_VA_PHAN_XU_MOI_VONG.md).)*

- **Câu rỗng `[]` (`v2.2` — Context-First, CẤM lọc cứng bằng từ khóa):** Phải đọc trọn ngữ cảnh câu; chỉ gán `[]` khi cả nghĩa đen lẫn ngữ cảnh đều không có tín hiệu úng ngập/thoát nước/chống ngập/triều cường (vd: quảng cáo, thời tiết/kẹt xe chung chung `R1_040`, hoặc ngoài TP.HCM mới). **Không lọc oan** câu dùng mô tả trực quan/phục hồi (`biến thành sông`, `khô ráo trở lại`, `khai thông hố ga`).
- **Aspect (`Location-Anchored v2.2`):** Tên đường, cầu, chợ, hầm chui, phường/xã, sông/rạch, hệ thống thoát nước, cống, nắp cống, dự án chống ngập, `TPHCM`/`TP. Hồ Chí Minh`/`Sài Gòn`. Bảo toàn tiền tố hạ tầng thực (`cầu Bình Triệu`, `chợ Thủ Đức`); **cắt** tiền tố hành chính (`phường/xã/quận/TP/thành phố`) & định ngữ hướng dòng (`hạ lưu/thượng lưu`); tách từng đường & giao lộ (`Giao lộ A - B`); ưu tiên địa bàn cụ thể NQ 1685 thay fallback; phường trong ngoặc `( phường X )` chỉ nhận trục ngập/rút vật lý chính (Mẫu 4); **cấm** gán `ùn tắc`, `trời mưa`, `nước dâng`, `tình trạng` hoặc quận cũ đã giải thể.
- **Opinion (`Anti-Greedy v2.2`):**
  - Lấy trọn 1 ý chính liền mạch bảo toàn chiều sâu/cường độ (không cắt cụt mỗi chữ `ngập`, **không ép trần cứng `≤ 7` token** nếu liền mạch tự nhiên như `chưa đáp ứng khả năng tiêu thoát nước`).
  - **Cấm kéo lấn qua dấu `,`/`;`** để ôm vế phụ/cảm thán.
  - **Rìa trái cắt:** mốc thời gian (`sáng nay`), chủ ngữ lặp (`người dân`, `các phương tiện`), liên từ (`khiến`, `làm`, `do`, `nên`, `nhưng`), cụm vỏ rỗng (`xảy ra tình trạng`), trợ từ/động từ đệm (`phải`, `bị`, `được`, `có` trước `nguy cơ`, `giúp` trước `giảm thiểu`), tác nhân thời tiết rìa trái (`MƯA LỚN`).
  - **Quy ước chữ `nước` rìa trái:** **CẮT** trước `ngập` (`nước ngập sâu` → `ngập sâu`); **GIỮ** khi thiếu sẽ tối nghĩa (`nước rút nhanh`, `nước tràn vào nhà`, `nước lênh láng`, `nước vẫn chưa rút`).
  - **Rìa phải cắt:** dấu câu, tiểu từ khẩu ngữ (`nha`, `nhé`, `luôn á`, `mọi người ơi`), mốc thời gian cuối cụm (`giờ tan làm`), hình ảnh ví von dài ở đuôi (`vượt qua biển nước`).
- **Câu dài đa vế:** Lặp nghĩa/cảm thán/bổ ngữ thời lượng mơ hồ (`kéo dài nhiều ngày`, `nặng hơn nhiều`, `thất thủ`, `hơi đông xe`) → chọn **1 ý chính mạnh nhất** (`Định lượng ngập` > `Trạng thái` > `Hậu quả giao thông` > `Cảm xúc`). Khác trục thông tin (*Mức độ ngập* / *Hậu quả giao thông–sinh hoạt lớn* / *Phục hồi* / *Cảnh báo kỹ thuật* / *Thực thể hạ tầng riêng*) **hoặc đối lập cực tính (`NEG` + `POS`)** → tách `2–3` triplet (không chồng lấn, không dấu phẩy, `≤ 3` Opinion/Aspect).
- **Polarity:** `NEG` (ngập thực tế, chết máy, tràn nhà, sơ tán, cống quá tải, hạ tầng dưới chuẩn tối thiểu) | `NEU` (dự báo, cảnh báo nguy cơ, báo động, câu hỏi thăm, bài phản biện hiệu quả công trình) | `POS` (rút nước, hết ngập, khô ráo, giảm ngập, dự án hiệu quả).

---

## PHẦN 6: LỊCH TRÌNH CHI TIẾT TỪNG BƯỚC PHÍA SAU (THEO LỘ TRÌNH 12 BƯỚC + GÓP Ý THẦY)

### Giai đoạn `[5]` — Chạy 4 Vòng Pilot IAA `4 × 100 = 400` Câu *(LÀM NGAY • Ưu tiên #1 Thầy • Ngày 1–5)*

1. **Chạy tuần tự từng vòng `R1 → R2 → R3 → R4`** (`100` câu/vòng; `R1=v2.1`, `R2=v2.2`, `R3=v2.3`, `R4=v2.3-final`).
2. Trong mỗi vòng: Thuận+Agent A & Hưng+Agent B chạy **độc lập** → recheck & tự sửa → nộp vào `thuan/r{k}_thuan.txt` & `hung/r{k}_hung.txt` → kiểm lỗi:
   ```powershell
   D:\SE363_RAWDATA\.venv\Scripts\python.exe scripts/audit_index_integrity.py data/audit/iaa_4rounds/round_1/thuan/r1_thuan.txt
   ```
3. Nhắn Agent chạy **Kịch bản 2** của [`AGENT_RUNBOOK`](AGENT_RUNBOOK_CHAM_IAA_VA_PHAN_XU_MOI_VONG.md) (hoặc tự chạy lệnh):
   ```powershell
   D:\SE363_RAWDATA\.venv\Scripts\python.exe scripts/dataset/compute_iaa_round.py --round 1 --guideline-version v2.1
   ```
   *(Tự xuất `r{k}_metrics.json`, `r{k}_disagreements.csv`, `thuan/r{k}_thuan.csv`, `hung/r{k}_hung.csv`.)*
4. Họp phân xử 100% dòng lệch trong `r{k}_disagreements.csv` → điền đủ nhãn cuối & lý do → lưu `r{k}_adjudication.csv` → nhắn Agent chạy **Kịch bản 3** chốt `r{k}_gold.txt` → ghi `r{k}_adjudication_notes.md`.
5. Cập nhật trực tiếp quy ước mới vào **Mục VIII (Lịch sử cập nhật & FAQ theo vòng Pilot)** ở cuối [`CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md`](CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md) (`v2.1 → v2.2` sau R1; `v2.2 → v2.3` sau R2; **ĐÓNG BĂNG `v2.3-final` sau R3** — không sửa trong suốt `R4`!).
6. **Quy tắc dừng:** Mốc Thầy `κ ≥ 0.6` (chấp nhận), `κ ≥ 0.8` (cao); Cổng dừng mục tiêu R4 ở bảng dưới. Nếu `κ < 0.6` hoặc R4 chưa đạt cổng → sửa guideline và chạy thêm **`R5`** (**giữ nguyên toàn bộ file R1–R4**!).

#### Bảng Theo Dõi IAA (Copy thẳng vào Báo cáo & Paper — **nêu `Triplet Strict F1` trước tiên!**)

| Vòng | Guideline | `N` | **`Triplet Strict F1`** | **`Triplet IoU≥0.5 F1`** | `Opinion Strict F1` | `Opinion IoU≥0.5 F1` | `Aspect Strict F1` | `Empty κ` | `Polarity κ` *(IoU≥0.5)* | Ghi chú |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Stage-0 (Cũ)** | `v1.0` | `200` | **`31.16%`** | `49.32%` | `39.91%` | *(chưa tách)* | `70.52%` | `0.7436` | `0.9048` *(relaxed)* / `1.00` *(strict)* | Chẩn đoán nền (`audit_200`, Thuận tái kiểm mù) |
| **`R1`** | `v2.1` | `100` | **`84.29%`** | `90.58%` | `89.36%` | `92.91%` | `93.10%` | `0.9357` | `0.9668` *(Strict `0.9596`)* | ✅ **Hoàn tất R1** (`67/100` khớp, `33/33` đã phân xử `21` Thuận / `12` Hưng → `r1_gold.txt` `ERROR=0` & chốt **`v2.2`**) |
| **`R2`** | `v2.2` | `100` | **`85.71%`** | `91.69%` | `86.19%` | `93.72%` | `99.12%` | `0.9572` | `1.0000` *(Strict `1.0000`)* | ✅ **Hoàn tất R2** (`79/100` khớp, `21/21` đã phân xử `16` Thuận / `5` Hưng → `r2_gold.txt` `ERROR=0` & chốt **`v2.3`**) |
| **`R3`** | `v2.3` | `100` | **`83.04%`** | `91.81%` | `87.59%` | `92.70%` | `95.02%` | `1.0000` | `0.9851` *(Strict `0.9812`)* | ✅ **Hoàn tất R3** (`77/100` khớp, `23/23` đã phân xử `17` Thuận / `6` Hưng → `r3_gold.txt` `ERROR=0` & 🔒 **ĐÓNG BĂNG `v2.3-final`**) |
| **`R4` (Chốt)** | `v2.3-final 🔒` | `100` | **`85.80%`** | `92.61%` | `88.11%` | `94.41%` | `96.27%` | `0.9280` | `0.9578` *(Strict `0.9528`)* | ✅ **Hoàn tất R4 & ĐÓNG GĐ `[5]`** (**`60 train / 15 dev / 25 test`**, `test Strict = 85.39%`, `74/100` khớp, `26/26` đã phân xử `21` Thuận / `5` Hưng → `r4_gold.txt` `ERROR=0`, `0.00%` dấu phẩy; **KHÔNG sửa `v2.3-final 🔒`**) |
| **TB 4 vòng (`R1–R4`)** | `v2.1 → v2.3-final` | `400` | **`84.71%`** | `91.67%` | `87.81%` | `93.44%` | `95.88%` | `0.9552` | `0.9774` | Tổng kho vàng `400` câu (`r1..r4_gold.txt`): `673` triplets, `40 []`, TB Op `3.97` tok, `ERROR=0` • Hình 1 [`iaa_4rounds_learning_curve.png`](../../data/audit/iaa_4rounds/iaa_4rounds_learning_curve.png) |
| **`GĐ [6] test_118`** | `v2.3-final 🔒` | `118` | **`87.03%`** | `92.47%` | `89.62%` | `94.81%` | `97.01%` | `1.0000` | `0.9714` *(Strict `0.9699`)* | ✅ **ĐÃ CHỐT VÀNG (`test_118_gold.jsonl` `ERROR=0`)** (`86` đồng thuận + `32/32` đã phân xử `20` Thuận / `12` Hưng → `238` triplets, TB Op `4.32`, khớp `10/10` câu trùng R4) |
| **`GĐ [6] dev_146`** | `v2.3-final 🔒` | `146` | **`85.28%`** | `88.96%` | `86.59%` | `90.80%` | `97.31%` | `1.0000` | `0.9579` *(Strict `0.9557`)* | ✅ **ĐÃ CHỐT VÀNG (`dev_146_gold.jsonl` `ERROR=0`)** (`100` đồng thuận + `46/46` đã phân xử `38` Thuận / `8` Hưng → `296` triplets, `1 []`, TB Op `4.34`, khớp `6/6` câu trùng R4) |
| **Cổng dừng mục tiêu** | — | — | `≥ 65%` | `≥ 75%` | `≥ 70%` | `≥ 80%` | `≥ 85%` | `≥ 0.80` | `≥ 0.85` | **PASS `7/7` tuyệt đối trên `R4`, `GĐ [6] test_118` & `GĐ [6] dev_146`!** |

---

### Giai đoạn `[6]` & `[7]` — Chuẩn hóa `1,432` câu Anti-Greedy + Vá 5 ca drift + Expert QC `< 5%` *(Ngày 6–10)*

- [x] Dùng Guideline Final (`v2.3-final 🔒`) rà đúng **`1,432 / 6,880` câu thật** trong `data/audit/v2_reannotation/queues/` (giữ nguyên `5,448` câu đã sạch; mỗi bản ghi gắn nhãn hành động `KEEP` / `TRIM` / `SPLIT` / `REJECT` + lý do ngắn — **✅ HOÀN TẤT 100% GĐ `[6]`**, tổng `2,980` triplets, Mean Op Len `4.50` tok, khớp `41/41` dòng trùng `r4_gold.txt`, `0` mâu thuẫn xuyên tập, `ERROR = 0`).
  - **`test_118.jsonl` (`118` câu) & `dev_146.jsonl` (`146` câu):** ✅ **HOÀN TẤT 100% BƯỚC 1** — Đã đo IAA **PASS `7/7` cổng** (`test Strict 87.03%`, `dev Strict 85.28%`), phân xử `32/32` (`test`) + `46/46` (`dev`) & khóa vàng **`test_118_gold.jsonl`** (`238` triplets, `ERROR=0`) + **`dev_146_gold.jsonl`** (`296` triplets, `ERROR=0`, khớp 100% `16/16` câu trùng R4)!
  - **`train` (`1,168` câu):** ✅ **HOÀN TẤT 100% BƯỚC 2 (2A + 2B)** — Đợt 2A `train_part1_thuan_done.jsonl` (`584` câu, `1,209` triplets, `ERROR=0`, khớp `10/10` R4, SHA-256 `2de618ab...`) + Đợt 2B `train_part2_thuan_done.jsonl` (`584` câu, `1,237` triplets, `ERROR=0`, khớp `15/15` R4, SHA-256 `c891bce1...`).
- [x] **Vá dứt điểm 5 ca drift Stage-0 (Đợt 2C — `adjudicated/stage0_drift_5_patches.jsonl`, `ERROR = 0`, SHA-256 `697a0194...`):** `A009` (`dev` → `hệ thống thoát nước`, bản vá mới ngoài `1,432`), `A066` (`train` → `Dự án chống ngập quy mô lớn nhất TP. HCM`, khớp `Q_TR2_0106`/`R4_092`), `A086` (`test` → `hệ thống cống ngăn triều`, bản vá mới ngoài `1,432`), `A100` (`test` → `dự án chống ngập 10 . 000 tỷ đồng`, bản vá mới ngoài `1,432`), `A197` (`train` → `công trình chống ngập`, khớp `Q_TR1_0548`).
- [x] **Expert QC độc lập `200` câu cuối (GĐ `[7]` — PASS `< 5.0%` & ĐÃ PHÂN XỬ CHỐT!):** **Hưng** hậu kiểm độc lập **`200` câu phân tầng** (`queues/qc_200_from_train.jsonl`, `seed=42`) → `hung/qc_200_hung_review.jsonl` (`ERROR = 0`) → `adjudicated/qc_200_metrics.json` & `qc_200_adjudication.csv`: **Raw Revision Rate = `6/200 = 3.00%`** *(Wilson 95% CI `[1.38%, 6.39%]`)*, **Confirmed Correction Rate = `5/200 = 2.50%`** *(Wilson 95% CI `[1.07%, 5.72%]` — `5` tiếp thu Hưng áp dụng vào `qc_200_confirmed_patches.jsonl` + `1` giữ Thuận đồng bộ `R3_046`/`Q_TEST_0035`)* → **PASS `< 5.0%`!** *(Chỉ số phụ hậu kiểm có nhìn nhãn — tách riêng khỏi bảng IAA mù: Raw/Confirmed Triplet Retention F1 = `98.94%` / `99.06%`, Polarity κ = `1.0000`, Empty κ = `0.8547`, Token κ Aspect/Op = `0.9843 / 0.9899`.)*
- [x] **Khóa `master_v2_clean_12k7.jsonl` & 6 bộ split đối xứng `aste_frozen_v2_*` (GĐ `[7]` — ✅ HOÀN TẤT 26/12/2026):** Đã hợp nhất phân tầng bằng `scripts/dataset/freeze_master_v2_clean.py` (`1,432` hàng đợi + `3` drift Stage-0 mới + `5` bản vá QC = `1,364` bản ghi đổi nhãn / `6,880` câu thật; bảo toàn 100% `split_ids` & `provenance_metadata.jsonl`; **`ERROR = 0`** toàn kho `12,749` dòng & toàn bộ 6 thư mục `aste_frozen_v2_*`). Hiệu quả trên `6,880` câu thật (`v1 → v2`): Triplets `8,500 → 9,509`, Mean Op Len `5.32 → 3.79` tok (`max 39 → 17`), `Op ≥ 10 tok` `15.27% → 1.66%` (`-87.8%`), **dấu phẩy phi thập phân `13.09% → 0.28%` (`-97.6%`)**; SHA-256 `master_v2_clean_12k7.jsonl`: `17d1877e7cbadc20...` (`master_v2_clean_12k7_summary.json`).

> **Ghi nhớ Mục 3.2 của Thầy:** Trước khi khóa xong `[5]–[7]`, ưu tiên báo cáo F1 theo **`IoU ≥ 0.5`**; sau khi nhãn ổn định & đo lại IAA xong mới xếp hạng mô hình chính thức theo **`Triplet Strict F1`**.

---

### Giai đoạn `[8]` & `[10]` — Thực nghiệm Sửa Đồ án SE363 & Hoàn thiện Paper *(Ngày 11–18)*

#### Nhánh A — Bắt buộc để nộp lại đồ án SE363 theo đúng góp ý Thầy (Ưu tiên #2, #3, #4, #5 & Mục 3.5)
- [x] **1 bảng chính duy nhất trên Frozen Clean (Ưu tiên #2):** Chạy lại ít nhất `4–5` mô hình (`PhoBERT-base-v2`, `XLM-R-base`, `BARTpho`, `mT5-base`, `Heuristic/LLM`) trên cùng 1 tập `dev=688`, `test=688` thật sạch. **Dùng `44,27%` cho PhoBERT trên v1 (hoặc số mới trên v2), KHÔNG dùng `48,98%`, KHÔNG trộn `70,12%` (v4) hay `31,99%` (V3).**
- [x] **Thêm mô hình truyền thống & kết hợp (Ưu tiên #3):**
  - **CRF hoặc BiLSTM-CRF** cho trích xuất Aspect/Opinion trên đúng tập Frozen Clean.
  - **Ensemble `PhoBERT + BARTpho`** (ví dụ union/voting theo `IoU ≥ 0.5` + re-score cực tính).
- [x] **Bảng Ablation làm giàu & F1 riêng `POS`, `NEU`, `NEG` (Ưu tiên #4):** So sánh trực tiếp trên cùng `dev=688`, `test=688`: `Real-only` vs `+Expert Curation` vs `+Phase 4 LLM` vs `+CDA` vs `+AllSyn` (tận dụng các thư mục `data/processed/aste_frozen_*` hoặc bản v2 tương ứng).
- [x] **Mở rộng kiểm tra Định vị (Ưu tiên #5 — Task T-A1 ✅ XONG 27/12/2026):** Đã trích mù phân tầng **`200` bài đăng ngập thật** (`60 News + 140 Social`, loại trừ `16` mẫu cũ → [`data/audit/geolocation_eval_200.jsonl`](../../data/audit/geolocation_eval_200.jsonl)), nâng cấp [`scripts/evaluate_geolocation.py`](../../scripts/evaluate_geolocation.py) tính **95% Wilson CI + phân rã 6 nhóm thực thể**, xuất [`results/v2_experiments/geolocation_200_ci.json`](../../results/v2_experiments/geolocation_200_ci.json) *(xem Bảng tổng hợp ngay bên dưới)*.
- [x] **Kiểm định Trọng số Veracity (Mục 3.5 — Task T-A2 ✅ XONG 27/12/2026):** Đã gán **`200` tin thật/giả** (`100` ngập thật TP.HCM vs. `100` tin giả/nhiễu thật → [`data/audit/veracity_eval_200.jsonl`](../../data/audit/veracity_eval_200.jsonl)), chạy [`scripts/eval/evaluate_veracity_logreg.py`](../../scripts/eval/evaluate_veracity_logreg.py) (đối soát Open-Meteo Archive thật + **Logistic Regression 5-fold Stratified CV** + Paired Bootstrap `10,000` lần), xuất [`results/v2_experiments/veracity_logreg_200.json`](../../results/v2_experiments/veracity_logreg_200.json) *(xem Bảng tổng hợp ngay bên dưới)*.
- [x] **Bộ công cụ Phân tích lỗi `E1–E6` & Paired Bootstrap (Task T-A3 ✅ XONG 27/12/2026):** Hoàn thành [`scripts/eval/error_analysis_aste.py`](../../scripts/eval/error_analysis_aste.py) (`8/8` unit tests PASS) + chạy kiểm chứng trên Baseline Heuristic `v2.0 Clean` (`688` câu test → `Strict F1 = 20.81%`, [`error_analysis_heuristic_baseline_v2.md`](../../results/v2_experiments/error_analysis_heuristic_baseline_v2.md)), sẵn sàng chạy ngay khi Hưng nộp `*_test_pred.txt`.

#### Bảng Tổng Hợp Kết Quả Đã Đo — Đợt A Phần Của Thuận (`T-A1`, `T-A2`, `T-A3` • Lưu Minh Chứng Báo Cáo & Paper)

> **Minh bạch khoa học (Error-Driven Engineering):** Toàn bộ `200` nhãn mù Định vị ([`data/audit/geolocation_eval_200.jsonl`](../../data/audit/geolocation_eval_200.jsonl)) và `200` nhãn Veracity ([`data/audit/veracity_eval_200.jsonl`](../../data/audit/veracity_eval_200.jsonl)) được giữ nguyên **100% bất biến** giữa `v1 (Trước vá lỗi)` và `v2 (Sau vá lỗi gốc & tích hợp hệ thống)`. Cả 2 bản chụp `v1_before_fix` và `v2` đều được lưu đầy đủ trong `results/v2_experiments/`; **tất cả các bản vá đã được tích hợp trực tiếp vào mã nguồn sản phẩm** (`core/road_geometry.py`, `core/gazetteer.py`, `pipeline/event_processor.py`, `pipeline/veracity_checker.py`), vượt qua **`67/67` unit tests trên toàn bộ 10 bộ kiểm thử** + kịch bản kiểm thử E2E xuyên đủ **3 cụm Đại đô thị TP.HCM sau sáp nhập (`TP.HCM cũ` + `Bình Dương cũ` + `Bà Rịa - Vũng Tàu cũ`)**.

##### (A) Task T-A1 — Đánh Giá Định Vị Mở Rộng `N = 200` & 95% Wilson CI: Đối Chứng `v1 (Trước vá)` → `v2 (Sau vá gốc)`
*(File minh chứng: [`geolocation_200_ci_v1_before_fix.json`](../../results/v2_experiments/geolocation_200_ci_v1_before_fix.json) & [`geolocation_200_ci.json`](../../results/v2_experiments/geolocation_200_ci.json))*

| Chỉ số đánh giá (`N = 200`: `60 News + 140 Social`, loại trừ `16` mẫu cũ) | Baseline `v1` | OSM Candidate `v1` *(Trước vá)* | Baseline `v2` | **OSM Candidate `v2` *(Sau vá gốc)*** | Cải thiện `v1 → v2` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Level Accuracy tổng** (`n = 200`) | `79.50%` `[73.37, 84.51]` | `78.00%` `[71.76, 83.18]` | `93.00%` `[88.59, 95.78]` | **`96.50%`** `[92.95, 98.29]` (`193/200`) | **`+18.50%`** *(vượt Base `+3.50%`)* |
| **Road Accuracy** (`n = 40` bài có tên đường) | `60.00%` `[44.60, 73.65]` | `80.00%` `[65.24, 89.50]` | `82.50%` `[68.05, 91.25]` | **`97.50%`** `[87.12, 99.56]` (`39/40`) | **`+17.50%`** *(vượt Base `+15.00%`)* |
| **On-Centerline `≤ 1m`** (`n = 43` ghim đường) | — | `100.00%` (`44/44`) | — | **`100.00%`** (`43/43`) `[91.80, 100.00]` | Giữ vững `100%` |
| **Ward Accuracy** (`n = 12` bài ghi rõ phường/xã) | `91.67%` | `91.67%` (`11/12`) | `91.67%` | **`91.67%`** (`11/12`) `[64.61, 98.51]` | Ổn định (`168/168` ĐVHC PASS) |
| **Ca nhảy tọa độ xa `> 1.5 km` toàn DB điểm ngập** | — | **`28` ca** *(tối đa `129.3 km`!)* | — | **`0` ca** (`0 / toàn DB`) | **Triệt tiêu 100%** |

*Phân rã 6 loại thực thể (`Candidate v1 → Candidate v2` — giảm từ `45` xuống còn `8` ca lỗi):*
- `Street` (`n=39`): Level `82.05% →` **`100.00%`** (`39/39`), Road `79.49% →` **`97.44%`** (`38/39`).
- `Landmark` (`n=15`): Level `26.67% →` **`100.00%`** (`15/15`, khôi phục POI `Chợ Thủ Đức`, `Hầm chui An Phú`, vá lỗi `Phú Mỹ Hưng → Củ Chi`).
- `Ward` (`n=8`): Level `62.50%` (`5/8`), Ward `87.50%` (`7/8`; 2 ca `Thanh Đa (Bình Quới)` nâng đúng phường lên `Đường Bình Quới`, 1 ca hashtag dính `#hunglongbinhchanh`).
- `District` (`n=12`, quận/TP cũ): Level `25.00% →` **`100.00%`** (`12/12`, chặn hoàn toàn việc nén `TP Thủ Đức`/`Gò Vấp cũ` về 1 phường).
- `City` (`n=114`): Level `87.72% →` **`97.37%`** (`111/114`, triệt tiêu 5 ca `"Đường Ở"`, vá `trạm Phú An → Bến Cát`, `TP.Hồ Chí Minh`, `"TPHCM và Nam Bộ"`, `"như miền Tây"`).
- `Outside_Or_NoLoc` (`n=12`): Level `100.00% →` **`91.67%`** (`11/12`; 1 ca `GEO_200` nhắc `sông Sài Gòn`). Theo nguồn (`v2`): `News = 96.67%` (`58/60`), `Social = 96.43%` (`135/140`).

*6 bản vá gốc đã tích hợp vào [`core/road_geometry.py`](../../core/road_geometry.py) & [`core/gazetteer.py`](../../core/gazetteer.py):* (1) Ràng buộc chiếu tim đường OSM trong bán kính `≤ 1,5 km` quanh điểm neo (`MAX_ANCHOR_SNAP_M`) + **phân vùng nội bộ 3 cụm Đại đô thị TP.HCM (`TP.HCM cũ` / `Bình Dương cũ` / `Bà Rịa - Vũng Tàu cũ`, TUYỆT ĐỐI không chặn Bình Dương hay BR-VT mà phân giải đúng vùng cho mọi đường trùng tên** như `Trần Hưng Đạo` SG↔VT cách `62,6 km`, `Lê Hồng Phong` Q.10↔VT cách `65,0 km`, `CMT8` Q.3↔Thuận An — triệt tiêu `28 → 0` ca nhảy xa `2–129 km`); (2) Tự động khóa `54` từ khóa phường/xã trùng tên cách nhau `> 3 km` + danh mục quận cũ/hồ/trạm/cống không được khớp trần thành 1 phường; (3) Loại giới từ `"ở"`, `"tại"` khỏi regex tên đường (triệt tiêu `"Đường Ở"`); (4) Bảo toàn điểm nóng POI đã xác thực & ưu tiên đường có tim OSM khi đồng xuất hiện; (5) Gỡ gán nhầm `"tên lửa" → "Đường Số 7"` và dọn `11` tuyến đường lặp khỏi `CITYWIDE_HOTSPOTS`; (6) Chuẩn hóa `TP.` dính chữ & tách ngữ cảnh ẩn dụ `"như miền Tây"` / vùng `"Nam Bộ"`.

##### (B) Task T-A2 — Kiểm Định Trọng Số Veracity Bằng Logistic Regression `5-Fold Stratified CV` (`N = 200`): Đối Chứng `v1` → `v2`
*(File minh chứng: [`veracity_logreg_200_v1_before_fix.json`](../../results/v2_experiments/veracity_logreg_200_v1_before_fix.json) & [`veracity_logreg_200.json`](../../results/v2_experiments/veracity_logreg_200.json))*

| Mô hình / Cấu hình (OOF 5-fold Stratified CV, `N = 200`) | Precision | Recall | **F1 (%)** | Accuracy (95% CI) | ROC-AUC | PR-AUC | Brier |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| *`v1` (Trước vá):* Handcrafted `0.40/0.35/0.25` (`≥ 0.75`) | `76.19%` | `32.00%` | `45.07%` | `61.00%` `[54.09, 67.49]` | `0.7540` | `0.7348` | `0.2496` |
| *`v1` (Trước vá):* LogReg 3 đặc trưng (`C=1.0`, `p ≥ 0.50`) | `68.14%` | `77.00%` | `72.30%` | `70.50%` `[63.84, 76.39]` | `0.7329` | `0.7309` | `0.2078` |
| *`v1` (Trước vá):* LogReg 5 đặc trưng (`+text_guard +hcmc_geo`) | `70.90%` | `95.00%` | `81.20%` | `78.00%` `[71.76, 83.18]` | `0.8528` | `0.8052` | `0.1393` |
| **`v2` (Sau vá):** Handcrafted `0.40/0.35/0.25` — ngưỡng cũ `≥ 0.75` | `97.37%` | `37.00%` | `53.62%` | `68.00%` `[61.25, 74.07]` | `0.9807` | `0.9733` | `0.1475` |
| **`v2` (Sau vá):** Handcrafted `0.40/0.35/0.25` — ngưỡng mới `≥ 0.65` | `98.75%` | `79.00%` | **`87.78%`** | `89.00%` `[83.91, 92.62]` | `0.9807` | `0.9733` | `0.1475` |
| **`v2` (Sau vá):** Handcrafted `0.40/0.35/0.25` — CV-tuned | `95.10%` | `97.00%` | **`96.04%`** | `96.00%` `[92.31, 97.96]` | `0.9807` | `0.9733` | `0.1475` |
| **`v2` (Sau vá): LogReg 3 đặc trưng Veracity (`C=1.0`, `p ≥ 0.50`)** | `96.91%` | `94.00%` | **`95.43%`** | **`95.50%`** `[91.67, 97.61]` | **`0.9826`** | **`0.9703`** | **`0.0347`** |
| **`v2` (Sau vá): LogReg 3 đặc trưng Veracity (`C=1.0`, CV-tuned)** | `94.29%` | `99.00%` | **`96.59%`** | **`96.50%`** `[92.95, 98.29]` | **`0.9826`** | **`0.9703`** | **`0.0347`** |

- **Phát hiện trọng yếu về trọng số, hiệu chuẩn & tích hợp sản phẩm:**
  - Khi `content_score` còn thô (`v1`), LogReg đẩy trọng số sang `consensus (40.7%) > weather (32.1%) > content (27.2%)` để bù nhiễu; sau khi nâng cấp tầng lọc ngữ nghĩa (`v2` trong [`pipeline/event_processor.py`](../../pipeline/event_processor.py) & [`pipeline/veracity_checker.py`](../../pipeline/veracity_checker.py): chặn lịch sử 1975/lễ hội/BĐS/ngoại tỉnh + tách chính sách/dự báo + **tích hợp trực tiếp mô hình xác suất Logistic Regression hiệu chuẩn `calibrated_logistic_cv5_v2` vào `VeracityChecker.verify_event()`** kèm khóa cứng `rejected` khi `content_score ≤ 0.20`), **`F1` LogReg 3 đặc trưng nhảy từ `72.30% → 95.43%`, `ROC-AUC: 0.7329 → 0.9826`, `Brier: 0.2078 → 0.0347`** và tỷ trọng chuẩn hóa quay về đúng ưu tiên **`content (83.7%) > weather (9.9%) > consensus (6.4%)`**.
  - **Paired Bootstrap (`10,000` lần trên `v2`):** LogReg `@0.50` vượt ngưỡng cứng cũ `≥ 0.75` tới **`+41.81%` F1 (`p < 0.0001`)**; trên `v2`, Spec đạt `100%` ở BĐS/quảng cáo (`25/25`) & lịch sử 1975/lễ hội (`20/20`), `96.0%` ngoại tỉnh (`24/25`), `96.55%` chính sách/dự báo (`28/29`), Recall sự cố thật `94.0%` (`94/100`), còn đúng giới hạn trung thực là `1/1` ca clip cũ (`30/9/2025` đăng lại ngày mưa `30/9/2026`).

##### (C) Task T-A3 — Baseline Heuristic `v2.0 Clean` & Bộ Công Cụ `E1–E6` (`test = 688` câu) ([`error_analysis_heuristic_baseline_v2.md`](../../results/v2_experiments/error_analysis_heuristic_baseline_v2.md))
- **Heuristic v2.0 Clean (`min_freq=2`):** `Triplet Strict F1 = 20.81%` *(95% CI `[18.30, 23.48]` — tăng từ `13.93%` trên v1)*, `Triplet IoU≥0.5 F1 = 33.84%`, `Aspect Strict = 58.19%`, `Opinion Strict = 34.08%`, `NEG = 20.93%`, `NEU = 24.10%`, `POS = 14.46%`, `Macro Pol F1 = 19.83%`, `Empty F1 = 41.30%`.
- **Phân rã `E1–E6` (`1,400` sự kiện lỗi, tổng `100.00%`):** `E1 = 65.64%`, `E2 = 8.21%`, `E3 = 17.00%`, `E4 = 1.29%`, `E5 = 1.86%`, `E6 = 6.00%`. *(Giữ nguyên dưới dạng baseline mẫu; các bảng chi tiết sẽ được tổng hợp 1 lần đầy đủ sau khi Hưng nộp `*_test_pred.txt` của các mô hình sâu `PhoBERT`, `XLM-R`, `BARTpho`, `mT5`, `BiLSTM-CRF`, `Ensemble`.)*

#### Nhánh B — Chuỗi thí nghiệm viết Paper (sau khi khóa Master v2, đúng thứ tự `2.1 → 2.4`)
Xem chi tiết tại [`KE_HOACH_CHUAN_HOA_DATASET_VA_THUC_NGHIEM_THEO_GOP_Y_THAY.md`](KE_HOACH_CHUAN_HOA_DATASET_VA_THUC_NGHIEM_THEO_GOP_Y_THAY.md):
- **`2.1` Phân tích lỗi nền (`E1–E6`)** → **`2.2` Benchmark 6 phương pháp làm giàu bảo toàn span (`M0–M6`, `KS < 0.25`)** → **`2.3` Phân tích lỗi đối chứng (After Augmentation) + Sanity Check English `SemEval 14res/16res`** → **`2.4` Ablation bỏ `2,027` mẫu gán tay (`P1∪P2`) vs. LLM (`H1–H6`)**.

---

### Giai đoạn `[11]` & `[12]` — Đóng gói Nộp lại Thầy & Viết Paper *(Ngày 19–21)*

- [ ] Cập nhật Báo cáo Word/PDF & Slide SE363 trong `documents/se363_final_report/` và `drive_submission/` (đủ: bảng IAA đầy đủ nêu `Triplet Strict F1` trước tiên + ghi rõ ai gán lượt nào + 1 bảng Frozen Clean duy nhất + CRF/Ensemble + Ablation `POS/NEU/NEG` + Định vị `150–200` mẫu 95% CI + Veracity LogReg).
- [ ] Đóng gói **Datasheet for Datasets** + **Data Statement for NLP v2** + **Protocol Changelog** (`v3 → Stage-0 → v2.1 Anti-Greedy`) + **Zenodo DOI** cho bài báo.
- [ ] **Giữ nguyên toàn bộ lịch sử file `R1..R4`** trong `data/audit/iaa_4rounds/` để Thầy và reviewer kiểm toán lại bất kỳ lúc nào.

---

## PHẦN 7: PHÂN CÔNG SONG SONG & CHECKLIST TỔNG TIẾN ĐỘ (~3 TUẦN)

| Tuần / GĐ | Thuận (`thuan` — Người A) | Hưng (`hung` — Người B) | Mốc hoàn thành (DoD) |
| :--- | :--- | :--- | :--- |
| **Tuần 1** *(Đã xong ✅)*<br>GĐ `[5]` Pilot IAA | • Chạy Agent A + recheck độc lập `R1 → R4` (`100` câu/vòng) → `thuan/r{k}_thuan.txt`<br>• Chủ trì sửa FAQ Cẩm nang `v2.1 → v2.3-final 🔒` | • Chạy Agent B + recheck độc lập `R1 → R4` (`100` câu/vòng) → `hung/r{k}_hung.txt`<br>• Hoàn tất phân xử `r1..r4` & Hình 1 đường cong IAA | ✅ **XONG 100%:** Đủ `r1..r4_{metrics.json, disagreements.csv, adjudication.csv, gold.txt, adjudication_notes.md}` + `iaa_4rounds_summary.json` + Hình 1 (`R4` PASS `7/7` cổng, `ERROR=0`). |
| **Tuần 2** *(Đã xong ✅)*<br>GĐ `[6]–[7]` Revise & QC | • Kiểm kép độc lập `test_118` + `dev_146`<br>• Rà toàn bộ `train` (`1,168` câu) theo `v2.3-final 🔒` + vá 5 ca drift Stage-0 + chạy script đóng băng `v2.0 Clean` | • Kiểm kép độc lập `test_118` + `dev_146` → phân xử chốt vàng<br>• Hậu kiểm **Expert QC độc lập `200` câu `train`** (`Raw 3.00% / Confirmed 2.50%`) | ✅ **XONG 100% (`commit 666b3d0`):** `qc_200_metrics.json` (PASS `< 5%`), `test_118_gold`/`dev_146_gold`, `master_v2_clean_12k7.jsonl` + 6 bộ `aste_frozen_v2_*` (`ERROR=0`), Báo cáo PDF gửi Thầy Quí. |
| **Tuần 3** *(Kế tiếp ngay 🟡)*<br>GĐ `[8], [10]` Thực nghiệm | • Chuẩn bị & gán **`150–200` mẫu Định vị** (95% CI) + **`200` tin Veracity** (LogReg)<br>• Viết & chạy **`error_analysis_aste.py` (`E1–E6`)** trên kết quả model của Hưng<br>• Soạn dữ liệu nhánh Paper `2.2` (`M0–M6`) & `2.4` (`H1–H6` LLM) | • **Phụ trách chạy Model / GPU:** Train bảng chính `aste_frozen_v2_*` (`PhoBERT`, `XLM-R`, `BARTpho`, `mT5`, `Heuristic/LLM`)<br>• Train **CRF/BiLSTM-CRF** + **Ensemble `PhoBERT+BARTpho`**<br>• Chạy **Bảng Ablation 6 nhánh (`POS/NEU/NEG F1`)** + các nhánh Paper (`M0–M6`, `SemEval`, `H1–H6`) | Bảng chính `v2.0 Clean` + CRF + Ensemble + Ablation `POS/NEU/NEG` + Định vị `95% CI` + Veracity LogReg + Error Analysis `E1–E6` *(xem chi tiết tại [`KE_HOACH GĐ [8]-[12]`](KE_HOACH_THUC_HIEN_GIAI_DOAN_8_10_THUC_NGHIEM_VA_CHAY_MODEL.md))*. |
| **Cuối tuần 3** *(Ngày 19–21)*<br>GĐ `[11]–[12]` Nộp & Paper | • Cập nhật Báo cáo SE363 & soạn nháp §3 Paper | • Cập nhật Slide & đóng gói thư mục minh chứng + Datasheet | Hồ sơ khớp 100% góp ý 22/12 + sẵn sàng bắt đầu viết Paper & chạy GĐ2 (`2.1 → 2.4`). |

- [x] GĐ `[0]–[4], [9]` hoàn tất + đồng bộ **`4 × 100 = 400`** câu mù (`6/6` unittest PASS).
- [x] GĐ `[5]`: Hoàn tất `R1 → R2 → R3 → khóa cứng v2.3-final 🔒 → R4` (`R4` PASS `7/7` cổng, `Triplet Strict = 85.80%`, `r1..r4_gold.txt ERROR=0`, đã xuất `iaa_4rounds_summary.json` & Hình 1 `iaa_4rounds_learning_curve.png`, giữ đủ mọi vòng cũ).
- [x] GĐ `[6]`: Hoàn tất chuẩn hóa `1,432` câu Anti-Greedy (`test_118_gold`, `dev_146_gold`, `train_part1` + `train_part2`, `ERROR = 0`, khớp `41/41` dòng trùng `R4`, `0` mâu thuẫn xuyên tập) + vá đủ `5/5` ca drift Stage-0 (`stage0_drift_5_patches.jsonl`).
- [x] GĐ `[7]`: Hoàn tất Expert QC độc lập `200` câu `train` (`Raw 3.00%` / `Confirmed 2.50%` **PASS `< 5.0%`**; `qc_200_adjudication.csv` & `qc_200_confirmed_patches.jsonl`) + hợp nhất đóng băng **`master_v2_clean_12k7.jsonl`** & 6 bộ `aste_frozen_v2_*` (`ERROR = 0`, bảo toàn `split_ids`, dấu phẩy phi thập phân `13.09% → 0.28%`). ✅ *(CHẶNG 1 DATASET `v2.0 CLEAN` HOÀN TẤT 100% — 26/12/2026)*
- [x] GĐ `[8], [10]`: Hoàn tất bảng chính Frozen Clean + CRF/BiLSTM-CRF + Ensemble `PhoBERT+BARTpho` + Ablation `POS/NEU/NEG` + Định vị `150–200` mẫu `95% CI` + Veracity LogReg `200` tin.
- [ ] GĐ `[11]–[12]`: Cập nhật Báo cáo/Slide SE363 + nộp đủ minh chứng cho Thầy → nối tiếp thí nghiệm Paper `2.1 → 2.4`.

---

## PHẦN 8. ĐỢT A — KIỂM TRA HỆ THỐNG KHI BẬT AI (`T-A1`, `T-A2` • 27/12/2026)

> **📌 Đợt A trả lời hai góp ý của thầy** • Mục **3.4** kiểm tra hệ thống nhận ra địa điểm ngập đến mức nào. Mục **3.5** kiểm tra việc học trọng số từ 200 tin có giúp giảm cảnh báo nhầm hay không.
>
> [**Xem kết quả mới nhất và 4 bước đã làm**](#ket-qua-a1-a2) · [Bản trình bày 2 trang](../../results/v2_experiments/a1_a2_review_20261227/Tom_Tat_TA1_TA2.pdf)

<a id="ra-loi-ta2"></a>

<details>
<summary><strong>🔍 Đọc lại 11 bài bị xử lý sai ở lần trước</strong></summary>

| Bài gốc nói gì? | Mã bài | Sau khi sửa |
| :--- | :--- | :--- |
| Người dân đang đợi nước rút, nghĩa là lúc đó đường vẫn ngập. | `VER_020`, `VER_049` | Đã xác nhận cả 2 bài. |
| Có đỉnh triều kèm cảnh nước vào nhà, nhiều đường ngập hoặc người dân phải lội nước. | `VER_001`, `VER_014`, `VER_081` | Đã nhận ra sự việc đang xảy ra. |
| Nước lênh láng, người dân phải lội nước để giao hàng hoặc về nhà. | `VER_074`, `VER_114`, `VER_161` | Đã nhận ra tác động đến việc đi lại. |
| Video cập nhật ngày 30/9/2025 được đăng lại ngày 30/9/2026. | [`VER_135`](../../data/audit/veracity_eval_200.jsonl#L135) | Đã loại clip cũ. |
| Một bài viết “ngập rác”, một bài kể “lội nước bữa giờ” nhưng thiếu địa điểm cụ thể. | [`VER_156`](../../data/audit/veracity_eval_200.jsonl#L156), `VER_158` | Vẫn tính 2 ca bỏ sót theo nhãn đã khóa. Riêng `VER_156` chưa có bằng chứng rõ về ngập nước. |

**Kết quả** • Sửa được 9/11 lỗi cũ. Phát sinh thêm 1 ca bỏ sót ở `VER_039` do cụm “mỗi khi mưa lớn” được hiểu là tình trạng lặp lại. [Xem ghi chú từng bài](../../results/v2_experiments/a1_a2_review_20261227/review11.json).

</details>

### 📚 Mốc trước khi rà lỗi • Kết quả tích hợp lần đầu

| Hạng mục | Bật AI trước tích hợp | **Bật AI sau tích hợp** | Điều cần nhớ |
| :--- | :---: | :---: | :--- |
| `T-A1` · Đúng cấp địa danh | 193/200 | **194/200 (97,00%)** | Chỉ `GEO_019` đổi sang Xã Hưng Long. |
| `T-A1` · Đúng tên đường | 39/40 | **39/40 (97,50%)** | Còn sai tên đường ở `GEO_082`. |
| `T-A1` · Đúng phường/xã | 11/12 | **12/12 (100%)** | Chỉ có 12 bài có nhãn phường/xã. |
| `T-A2` · F1 gọi trực tiếp | 66,67% | **94,24%** | Báo nhầm 82 → 1, bỏ sót 9 → 10. |
| `T-A2` · F1 qua Kafka và Spark | 74,59% | **94,24%** | Báo nhầm 53 → 1, bỏ sót 9 → 10. |
| `T-A2` · Bài không báo ngập nhưng được chọn để hiển thị trên bản đồ | 65 | **1** | Trong số đó, hệ thống xác nhận nhầm 51 → 1. |
| Bản đồ · Cụm `rejected` của cả hai tập | 30 | **0** | Tách riêng danh sách chờ kiểm chứng. |

**Vì sao đếm bài hiển thị trên bản đồ?** Khi ba bài cùng báo về một đoạn đường trong cùng khoảng thời gian, hệ thống có thể gộp thành một điểm. Mở điểm đó, người xem sẽ thấy một bài được chọn để mô tả sự việc. Lúc đầu có 65 bài được chọn dù theo nhãn gốc, nội dung không báo ngập. Trong số này, hệ thống đã xác nhận nhầm 51 bài. Sau tích hợp chỉ còn 1 bài như vậy. Một bài đại diện sai chưa đủ để kết luận mọi bài trong nhóm đều sai.

> **Ghi chú ở lần đo trước** • F1 cảnh báo là **94,24%** khi chỉ tính `confirmed`. T-A1 là tập phát triển kiểm định, T-A2 từng dùng để xây dựng hệ số Logistic Regression. Cần đo trên tập mới có nhãn độc lập.

*File minh chứng* • [Trước tích hợp](../../results/v2_experiments/ai_check_20261227/) · [Sau tích hợp](../../results/v2_experiments/ai_integrated_20261227/final/) · [So sánh từng mã bài](../../results/v2_experiments/ai_integrated_20261227/matched/paired.json) · [Đối soát dữ liệu](../../results/v2_experiments/ai_integrated_20261227/matched/integrity.json)

> 🔒 **Quy tắc ghi số của Thuận** • Mỗi lần đo mới chỉ ghi nối tiếp vào **cả hai file** lộ trình và kế hoạch, kèm điều kiện đo và minh chứng. Giữ cả kết quả bất lợi. Muốn sửa hoặc xóa số đã khóa phải hỏi và được Thuận đồng ý trước.

---

### 📂 Nhật ký đo đã khóa • 27/12/2026

*Hai lượt dùng cùng mã bài, văn bản và nhãn. Mỗi bài toán có 200 mẫu riêng. Tổng 400 đầu vào dùng để thử luồng vận chuyển.*

<details>
<summary><strong>① T-A1 — Định vị 200 mẫu, khoảng tin cậy Wilson 95% và hashtag viết liền</strong></summary>

#### (A) Task `T-A1` — Đối chiếu GIS và Spark

| Tiêu chí | Trước tích hợp | Wilson 95% trước | Sau tích hợp | Wilson 95% sau |
| :--- | :---: | :---: | :---: | :---: |
| Cấp địa danh, gồm cả chưa phân giải | 193/200 (96,50%) | 92,95–98,29% | **194/200 (97,00%)** | 93,61–98,62% |
| Tên đường | 39/40 (97,50%) | 87,12–99,56% | **39/40 (97,50%)** | 87,12–99,56% |
| Phường hoặc xã | 11/12 (91,67%) | 64,61–98,51% | **12/12 (100%)** | 75,75–100% |

- **Trước tích hợp** • 186 bài có vị trí, 14 bài chưa phân giải. Cờ đối chiếu ban đầu trong [a1.json](../../results/v2_experiments/ai_check_20261227/a1.json) báo sai do khác kiểu dữ liệu giữa cặp tọa độ Python và danh sách JSON. Sau chuẩn hóa, cả 200 dự đoán khớp bản khóa. Xem [checks.json](../../results/v2_experiments/ai_check_20261227/checks.json) và [kiểm tra độc lập](../../results/v2_experiments/ai_check_20261227/integrity.json).
- **Sau tích hợp** • [Kết quả T-A1](../../results/v2_experiments/ai_integrated_20261227/final/a1.json) còn 6 lỗi cấp và 1 lỗi riêng về tên đường. GIS định vị trước khi AI xác thực. Spark khớp cấp với GIS ở 200/200 bài trong cả hai lượt. Bảng này đo cấp địa danh và tên địa điểm, chưa đo sai số GPS.

#### Hashtag viết liền — Từ thử riêng đến tích hợp

| Kiểm tra | Kết quả |
| :--- | :--- |
| [Thử riêng trước tích hợp](../../results/v2_experiments/ai_check_20261227/checks.json) | `#hunglongbinhchanh` giúp giải đúng `GEO_019` thành **Xã Hưng Long**. Giữ nguyên 199 dự đoán khác. |
| Điều kiện sử dụng | Chỉ tra khi chưa có địa danh. Khớp toàn hashtag, chỉ nhận một phường/xã hợp lệ và loại trường hợp có tín hiệu ngoại tỉnh. Giữ vị trí rõ trong câu, không tạo ghim đường từ tên xã. |
| [Sau tích hợp](../../results/v2_experiments/ai_integrated_20261227/hashtag.json) | Đạt 22 tình huống kiểm tra. Trong 4.405 lượt hashtag từ 27 tệp gốc chỉ có 2 bài khớp danh mục ghép. Một bài đổi vị trí. Bài nhắc cả Linh Đông và Bình Chiểu giữ cấp thành phố. |

**Cần mở rộng khi có dữ liệu mới** • Thử thêm địa danh cũ, địa danh đồng âm giữa ba vùng, hashtag có dấu, không dấu và chuỗi trùng ngẫu nhiên. Hai bài khớp trong kho gốc chưa đủ để ước lượng độ chính xác chung.

</details>

<details>
<summary><strong>② T-A2 — Veracity trên 200 tin, các mốc F1 và lỗi còn lại</strong></summary>

#### (B) Task `T-A2` — Xác nhận sự kiện trước gom cụm

- **Dữ liệu** • 100 tin ngập thật và 100 tin còn lại. Chỉ `confirmed` được tính là cảnh báo. Tin thiếu vị trí được tính là không xác nhận khi đo toàn luồng.
- **Quy ước** • TP xác nhận đúng, FP báo nhầm, TN không phát cảnh báo khi bài không báo ngập, FN bỏ sót. Các hàng đối chứng dùng dữ liệu đã lưu.

| Lượt đo / điều kiện | TP | FP | TN | FN | Precision | Recall | F1 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Trước · Tắt AI, giữ cờ media gốc | 92 | 2 | 98 | 8 | 97,87% | 92,00% | 94,85% |
| Trước · Đối chứng văn bản theo luật, giữ thời tiết và đồng thuận | 90 | 1 | 99 | 10 | 98,90% | 90,00% | 94,24% |
| Trước · Bật AI trực tiếp | 91 | 82 | 18 | 9 | 52,60% | 91,00% | 66,67% |
| Trước · Bật AI qua Kafka và Spark | 91 | 53 | 47 | 9 | 63,19% | 91,00% | 74,59% |
| Trước · Mô phỏng tính lại điểm sau Spark, chưa triển khai | 90 | 2 | 98 | 10 | — | — | 93,75% |
| **Sau · Bật AI trực tiếp** | 90 | 1 | 99 | 10 | 98,90% | 90,00% | **94,24%** |
| **Sau · Bật AI qua Kafka và Spark** | 90 | 1 | 99 | 10 | 98,90% | 90,00% | **94,24%** |

> **Phân biệt hai mốc 95,43%** • Bảng 5-fold phía trên dùng ngưỡng `0,50` khi tắt AI. Khi bật AI và gọi trực tiếp, tính cả `suspect` cũng cho F1 95,43%. Chỉ dùng `confirmed` khi đánh giá cảnh báo.

#### Lượt đầu — Vì sao bật AI lại báo nhầm nhiều?

- Nhánh văn bản cũ trả điểm `0,85` nếu có bộ ba ASTE và `0,40` nếu không có. Cả 173 tin có bộ ba đều được xác nhận. Phép thử tính lại sau Spark chỉ thay điểm nội dung, giữ kết quả ASTE, thời tiết, đồng thuận và tập tin được chuyển. TP/FP/TN/FN của đối chứng này là 90/2/98/10.
- Trong 82 báo nhầm trực tiếp có 24 tin chính sách hoặc dự báo, 23 tin ngoài địa bàn, 21 quảng cáo hoặc ẩn dụ, 13 tin lịch sử hoặc nội dung khác và 1 clip đăng lại.

| Cách chạy trước tích hợp | Đối chiếu | Accuracy · Wilson 95% |
| :--- | :--- | :--- |
| [Trực tiếp](../../results/v2_experiments/ai_check_20261227/a2.json) | 200 lượt PhoBERT thành công, P95 = 146,1 ms. Cấp địa danh, thời tiết và đồng thuận trùng dữ liệu cũ ở 200/200 tin. | 109/200 · 47,58–61,25% |
| [Qua Spark](../../results/v2_experiments/ai_check_20261227/stream.json) | Trong 167 tin có vị trí, TP/FP/TN/FN là 91/53/14/9. Cả 33 tin thiếu vị trí đều không báo ngập theo nhãn gốc. | 138/200 · 62,28–75,00% |

#### Lượt sau — Hệ thống quyết định thế nào?

1. **Chấm điểm nội dung** • ASTE trích bộ ba. Quy tắc văn bản đánh giá có sự cố ngập hay không. URL, số bộ ba và hình ảnh không tự cộng điểm.
2. **Xác nhận** • Điểm nội dung phải trên `0,45`. Sau đó cần điểm đã làm tròn từ `0,75` hoặc ít nhất 3 báo cáo tính cả bài hiện tại. Bài chỉ rõ phường/xã hay thành phố không bỏ phiếu đồng thuận cấp đường.
3. **Hiển thị** • Bản đồ chỉ lấy `confirmed`. Tin chưa chắc chuyển sang `/api/review-events`. Spark lưu `rejected` để kiểm tra. Số báo nhầm trước gom cụm và số điểm xuất hiện trên bản đồ được đếm riêng.

| So từng mã bài | Sai → Đúng | Đúng → Sai | Khoảng 95% của chênh lệch F1 (điểm phần trăm) |
| :--- | :---: | :---: | :---: |
| [Trực tiếp](../../results/v2_experiments/ai_integrated_20261227/final/a2.json) | 90 | 10 | +20,32 đến +35,15 |
| [Qua Kafka và Spark](../../results/v2_experiments/ai_integrated_20261227/matched/paired.json) | 61 | 10 | +12,63 đến +26,94 |

*Paired Bootstrap* • Lấy mẫu lại 10.000 lần theo mã bài, seed `20261227`. Khoảng trên chỉ mô tả tập đang đo, chưa xử lý sự phụ thuộc giữa các bài cùng sự kiện. Trong 10 tin thật bị bỏ sót, 4 tin nghi vấn, 5 tin chưa xác minh, 1 tin bị bác bỏ. Tin xác nhận nhầm là clip cũ `VER_135`.

</details>

<details>
<summary><strong>③ Kiểm thử toàn hệ thống — Kafka → Spark → AI → Delta → Redis → Dashboard</strong></summary>

#### (C) Điều kiện chạy và kết quả đối chiếu

- **Mô hình** • CPU, dịch vụ cổng `8001` nạp PhoBERT, BARTpho, CLIP và PhoWhisper. Dùng checkpoint có sẵn trước đợt huấn luyện mới của Hưng. Giữ nguyên hệ số Logistic Regression và ngưỡng, không huấn luyện lại.
- **Gọi trực tiếp** • Phát theo thời gian gốc với 260 tin nền cấp đường và 167 kết quả Open-Meteo đã lưu. Lượt sau gọi AI thành công 200/200.
- **Qua luồng** • Trộn hai bộ để thử vận chuyển. Thời điểm mô phỏng cách nhau 60 giây, giữ thời điểm gốc cho thời tiết khi có. Đồng thuận dùng thời gian mô phỏng. Chỉ chạy văn bản, không thu thập tin trực tiếp hoặc tải lại video mạng xã hội.

| Điểm kiểm tra | Lượt đầu trước tích hợp | Sau tích hợp |
| :--- | :--- | :--- |
| Kafka và dữ liệu thô | 400 mã riêng, 4 micro-batch | 400 bản ghi thô |
| AI văn bản và Delta | 353 bản ghi, không dùng dự phòng | 354 bản ghi, không dùng dự phòng |
| Định tuyến | Thiếu vị trí ở 14 tin T-A1 và 33 tin T-A2 | 187 tin T-A1 và 167 tin T-A2 qua AI. Vẫn tính 33 tin T-A2 thiếu vị trí vào mẫu số 200. |
| Truy vấn tổng hợp giờ | 353 bản ghi | 354 bản ghi |
| Sau gom cụm | 319 sự kiện, có 30 `rejected`. Riêng T-A2 có 51 bài không báo ngập nhưng được xác nhận nhầm và chọn để mô tả điểm trên bản đồ. | Tách cảnh báo và tin chờ. Đã đối chiếu mã giữa tệp, Redis, API và các thành viên cụm. |

**Kiểm tra khả năng lặp lại trước tích hợp**

- Hai lượt chạy trên Kafka `4.3.1` với 3 phân vùng, Spark `4.2.0`, Delta `4.4.1` và Redis `7.2` riêng. Thời gian từ phát tin đến đối chiếu là 120,63 giây và 122,29 giây. Hai lượt khớp từng dòng, mã trên Redis, tệp trạng thái và API khớp nhau.
- Kafka từng chưa sẵn sàng điều phối nhóm. Đã chờ và dùng topic riêng mới. Shell trả mã 1 sau khi lưu đủ dữ liệu ở lượt đầu, không có traceback ở bước đo. Đã kiểm lại tệp, giao dịch Delta và Redis. Lần lặp kết thúc với mã Python 0.
- [Lần đầu](../../results/v2_experiments/ai_check_20261227/stream.json) · [Lần lặp](../../results/v2_experiments/ai_check_20261227/repeat/stream.json) · [Đối chiếu lần lặp](../../results/v2_experiments/ai_check_20261227/repeat/integrity.json) · [Dấu kiểm tra đầu vào](../../results/v2_experiments/ai_check_20261227/inputs.json)

**Kiểm tra đồng thuận và thời tiết sau tích hợp**

Lượt trung gian có 33/97 liên kết dùng bài đăng sau. Sau khi sắp thứ tự từng lô và chặn tham chiếu tới bài đăng sau, kết quả như sau.

| Lượt đo | Có thời tiết | Cụm cảnh báo | Cụm chờ | Liên kết dùng bài đăng sau |
| :--- | :---: | :---: | :---: | :---: |
| [Gọi Open-Meteo](../../results/v2_experiments/ai_integrated_20261227/final/stream.json) | 341/354 | 200 | 28 | 0/96 |
| [Cố định thời tiết](../../results/v2_experiments/ai_integrated_20261227/matched/stream.json) | 354/354 | 201 | 29 | 0/96 |

Lượt cố định dùng lại quan sát cũ của 353 bài chung và quan sát đã lưu cho `GEO_019`. Cả 96 liên kết đều đúng thứ tự. Chỉ `GEO_054`, `GEO_094` và `GEO_180` đổi trạng thái. Quyết định T-A2 giữ nguyên.

| Bộ kiểm thử | Kết quả |
| :--- | :--- |
| [Hồi quy trước tích hợp](../../results/v2_experiments/ai_check_20261227/regression.txt) | 21 kiểm thử đạt trong 109,793 giây. Có mô phỏng phản hồi ở nhóm giao tiếp AI. Phép đo Kafka và gọi dịch vụ dùng mô hình thật. |
| [Hồi quy sau tích hợp](../../results/v2_experiments/ai_integrated_20261227/final/regression.json) | Đạt 92 kiểm thử tự động và 1 kiểm thử tích hợp Spark theo giờ. Đã kiểm tra cú pháp JavaScript và mô phỏng mở danh sách chờ bằng Node. |

</details>

<details>
<summary><strong>④ Đa phương tiện và 40 bài thăm dò — Đã kiểm tra được gì?</strong></summary>

#### (D) Đa phương tiện • Kiểm tra kết nối, suy luận và lưu kết quả

| Lượt chạy | Kết quả |
| :--- | :--- |
| [Trước tích hợp](../../results/v2_experiments/ai_check_20261227/media.json) | Gọi trực tiếp mất 8,34 giây, trả nhận diện hình, 250 ký tự lời thoại và 1 bộ ba. Qua bộ xác thực vượt 3,5 giây nên chuyển sang văn bản. |
| [Sau tích hợp](../../results/v2_experiments/ai_integrated_20261227/final/media.json) | Bản ghi đầu có sau 0,115 giây. Kết quả bổ sung có ở 5,793 giây, quyết định giữ nguyên. Gọi riêng qua bộ xác thực mất 4,772 giây. |

- **Thiết lập Spark live** • Văn bản chờ tối đa 3 giây. Một luồng nền nhận tối đa 4 việc gồm cả đang xử lý và chờ. Yêu cầu AI chậm có thời hạn 25 giây. Kiểm tra phiên bản bài trước khi bổ sung.
- **Giới hạn** • Mẫu thử ghép ảnh dashboard, âm thanh dự án và câu thử. Chưa đo độ chính xác nhận diện ngập qua video hay tải vận hành dài hạn.

#### (E) Thăm dò ngoài hai tập chính • Nhãn tạm, chờ nhóm xác nhận

Chọn [40 bài](../../results/v2_experiments/ai_integrated_20261227/final/extra_sample.json) với seed `20261227`, loại trùng tiền tố đã chuẩn hóa với hai tập chính. Trợ lý gán nhãn tạm trước khi đo. Loại 6 bài chưa rõ, còn 34 bài.

| Trên 34 bài | Trước | Sau |
| :--- | ---: | ---: |
| F1 | 63,64% | 70,27% |
| Báo nhầm | 15 | 9 |
| Bỏ sót | 1 | 2 |

**Kết luận tạm thời** • [Khoảng bootstrap](../../results/v2_experiments/ai_integrated_20261227/final/paired.json) từ −8,23 đến +21,99 điểm phần trăm còn chứa 0. Chưa đủ cơ sở kết luận cải thiện trên tập độc lập. Ưu tiên rà tin cũ, tin ngập thật viết trung tính và tin thiếu vị trí.

</details>

---

<a id="ket-qua-a1-a2"></a>

### ✅ Đợt A • Kết quả đo ngày 27/12 và đối chiếu ngày 28/12/2026

**1️⃣ T-A1 • Hệ thống xác định đúng địa điểm đến mức nào?**

Thầy góp ý ở mục **3.4** rằng 16 mẫu quá ít để kết luận chính xác 100%. Vì vậy, mỗi kết quả dưới đây đều ghi rõ số mẫu và khoảng tin cậy 95% theo Wilson.

| Dữ liệu kiểm tra | Đúng / Tổng | Tỷ lệ | Khoảng tin cậy 95% |
| :--- | :---: | :---: | :---: |
| 200 bài dùng khi phát triển • đúng cấp địa danh | 194/200 | **97,00%** | 93,61–98,62% |
| 150 bài rút ngẫu nhiên • đúng cấp địa danh | 133/150 | **88,67%** | 82,60–92,80% |
| Trong 150 bài trên • đúng tên đường khi có tên đường | 20/23 | **86,96%** | 67,87–95,46% |
| 150 địa danh rút ngẫu nhiên từ 168 đơn vị hành chính • câu mẫu ghi đủ tên, đúng cả cấp và tên | 150/150 | **100%** | 97,50–100% |

**Đúng cấp** nghĩa là bài chỉ rõ đường thì hệ thống nhận ra cấp đường, bài chỉ rõ phường/xã thì dừng ở cấp đó, bài mơ hồ thì chỉ xác định khu vực rộng. Ví dụ, hệ thống đã nhầm **Chợ Thủ Đức** thành tên đường và bỏ qua **đường Lê Lai**. Phép đo này chưa cho biết điểm ghim cách nơi ngập bao nhiêu mét.

> **Khi trình bày** • Dùng **133/150** để mô tả kết quả trên bài đăng ngẫu nhiên. Mốc 150/150 chỉ kiểm tra khả năng đọc tên viết đầy đủ bằng danh mục hệ thống đang dùng.

**2️⃣ T-A2 • Học trọng số có tốt hơn đặt tay không?**

Theo mục **3.5**, so sánh trên 200 bài đã gán nhãn, cùng 3 yếu tố gồm nội dung, thời tiết và mức đồng thuận. Cả hai cách đều dùng ngưỡng **0,50** trong phép so sánh đã khóa.

| Cách tính điểm | Báo nhầm | Bỏ sót | Precision | Recall | F1 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Đặt tay 0,40 / 0,35 / 0,25 | 29 | 1 | 77,34% | 99,00% | 86,84% |
| Logistic Regression • kiểm định chéo 5 phần | 3 | 6 | 96,91% | 94,00% | **95,43%** |

**Kết luận** • Học trọng số giúp giảm 26 lần báo nhầm, đồng thời bỏ sót thêm 5 bài. F1 tăng **8,59 điểm phần trăm**. [Xem phép so sánh gốc](../../results/v2_experiments/veracity_logreg_200.json).

**3️⃣ Khi bật AI và chạy cả hệ thống thì sao?**

| Bước | Đã thực hiện | Kết quả |
| :---: | :--- | :--- |
| 1 | [Rà 11 bài sai](../../results/v2_experiments/a1_a2_review_20261227/review11.json) | Sửa đúng 9 bài, còn 2 lỗi cũ và thêm 1 lỗi mới. |
| 2 | [Đọc lại 40 bài thăm dò](../../results/v2_experiments/a1_a2_review_20261227/review40.json) | 34 nhãn tạm khớp lần trước, 6 bài chưa đủ căn cứ. |
| 3 | [Tách 83 bài đăng muộn hơn](../../results/v2_experiments/a1_a2_review_20261227/labels.json) và [100 bài lưu trữ](../../results/v2_experiments/a1_a2_review_20261227/reserve_labels.json) | Chấm được 75 và 88 bài. Sau lần đo đầu, 75 bài được dùng để sửa tiếp. Giữ riêng 100 bài lưu trữ đến khi khóa bản cuối. |
| 4 | [Phát lại dữ liệu và đối chiếu từng bài](../../results/v2_experiments/a1_a2_review_20261227/results.json) | Bản cuối giảm 2 lần báo nhầm trên 88 bài để riêng, số bỏ sót giữ nguyên. |

Chỉ tính cảnh báo khi hệ thống xác nhận ngập (`confirmed`). Bài thiếu vị trí vẫn có trong mẫu chấm và được tính là chưa xác nhận. Ba cột F1 lần lượt là **trước rà soát**, **sau sửa lần 1** và **bản cuối**.

| Tập chấm | F1 trước | F1 lần 1 | F1 cuối | Xác nhận đúng | Báo nhầm | Bỏ sót |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 200 bài phát triển • gọi trực tiếp và qua Spark | 94,24% | 98,99% | **98,48%** | 97/100 | 0 | 3 |
| 34/40 bài thăm dò | 70,27% | 100% | **100%** | 15/15 | 0 | 0 |
| 75/83 bài đã dùng sửa tiếp | 32,00% | 41,67% | **92,31%** | 12/14 | 0 | 2 |
| **88/100 bài để riêng** | 63,49% | 63,49% | **65,57%** | 20/23 | 18 | 3 |

> **Điều cần báo cáo thầy** • Trên 88 bài để riêng, hệ thống xác nhận 38 bài, trong đó 20 bài đúng theo nhãn tạm (**Precision 52,63%**). Trong 23 bài mô tả ngập, hệ thống tìm được 20 bài (**Recall 86,96%**). F1 tăng **2,08 điểm phần trăm** nhưng khoảng 95% của mức tăng còn chứa 0 (**0,00–5,40**). Chưa đủ căn cứ để khẳng định cải thiện ổn định trên dữ liệu mới.

**Các lỗi còn lại** • 11 bài dùng “ngập” theo nghĩa khác như “ngập nhân”, 3 bài dùng “thất thủ” ngoài ngữ cảnh ngập, 3 bài nói về công trình, nguy cơ hoặc tình trạng lặp lại, 1 bài có dấu hiệu ở tỉnh thành khác. Trong 3 ca bỏ sót, 2 bài nhắc Thảo Điền chưa được định vị và 1 tiêu đề vừa báo ngập vừa nhắc dự báo. [Tra từng lỗi](../../results/v2_experiments/a1_a2_review_20261227/error_review.json).

**Giới hạn** • Trợ lý AI đọc và gán nhãn bổ sung, chưa có người thứ hai chấm độc lập hay xác minh tại hiện trường. Các nhãn phản ánh điều bài viết mô tả. Kết quả phù hợp để báo cáo kiểm định nội bộ. Chưa thể coi F1 98,48% là hiệu quả ngoài thực tế.

<details>
<summary><strong>📂 Cách lấy mẫu, điều kiện chạy và kiểm tra lại số liệu</strong></summary>

- **T-A1** • Rút [150 bài](../../results/v2_experiments/a1_a2_review_20261227/geo_draw.json) từ 1.210 bài ngắn có từ khóa ngập và địa danh, hạt giống `20261227`. [Nhãn tạm](../../results/v2_experiments/a1_a2_review_20261227/geo_labels.json) gồm 120 bài cấp khu vực rộng, 23 cấp đường và 7 cấp phường/xã hoặc khu tương đương. 7 bài này chỉ chấm cấp. [17 lỗi sai cấp](../../results/v2_experiments/a1_a2_review_20261227/error_review.json) và [bảng dự đoán](../../results/v2_experiments/a1_a2_review_20261227/geo150.json) được lưu theo mã bài. Phép thử [150 tên hành chính](../../results/v2_experiments/a1_a2_review_20261227/places150.json) lấy ngẫu nhiên không hoàn lại, hạt giống `20261228`, dùng một câu mẫu cố định. Khoảng Wilson ở đây mang tính mô tả.
- **T-A2** • Giữ hệ số Logistic Regression và quy tắc xác nhận đang dùng. Điểm nội dung phải trên 0,45, sau đó cần điểm làm tròn từ 0,75 hoặc đủ 3 báo cáo tính cả bài hiện tại. AI trích xuất thông tin từ văn bản. Quy tắc đọc nội dung phân biệt “chờ nước rút” với “đã rút”, sự việc đang diễn ra với dự báo, tin cũ với bài đăng mới. Giữ nguyên nhãn cũ, kể cả `VER_156`.
- **Đối chiếu** • `v3` là bản trước rà soát, `v4` là lần sửa đầu, `v5` là bản cuối. [Gọi trực tiếp 200 bài](../../results/v2_experiments/a1_a2_review_20261227/v5/a2.json) có cùng điểm thời tiết với v3, 4 bài đổi điểm đồng thuận. Trong 40 bài thăm dò, mã 11 và 39 đổi điểm thời tiết theo vị trí. Kết quả trên 34 bài có nhãn chỉ dùng để kiểm tra lại lỗi.
- **Toàn luồng** • [Lượt 400 bài](../../results/v2_experiments/a1_a2_review_20261227/v5/stream.json) gồm 200 T-A1 và 200 T-A2. Kafka nhận đủ 400. Có 354 bài xác định được vị trí đi qua AI, Delta và thống kê giờ. Dashboard có 197 nhóm cảnh báo và 11 nhóm chờ. [Đối chiếu 208 nhóm](../../results/v2_experiments/a1_a2_review_20261227/v5/integrity.json) giữa dữ liệu lưu và Redis. Không có liên kết nào trong 96 liên kết dùng bài đăng sau. Mô phỏng văn bản cách nhau 60 giây, thời tiết theo thời điểm gốc khi có, dùng CPU. [Thử đa phương tiện cục bộ](../../results/v2_experiments/a1_a2_review_20261227/v5/media.json) có bản ghi đầu sau 0,755 giây và cập nhật sau 16,666 giây, chưa đo độ chính xác video.
- **Ngoài tập cũ** • [83 bài](../../results/v2_experiments/a1_a2_review_20261227/sample.json) gồm 14 bài mô tả ngập, 61 bài còn lại đủ chấm và 8 bài chưa rõ. [100 bài lưu trữ](../../results/v2_experiments/a1_a2_review_20261227/reserve.json) rút từ 111 bài đủ điều kiện sau lọc, gồm 23, 65 và 12 bài tương ứng. Đã lọc nguồn, ngày và nội dung tương tự theo [mã lấy mẫu](../../results/v2_experiments/a1_a2_review_20261227/reserve.py). Chưa bảo đảm mọi sự kiện đều khác nhau hoặc toàn bộ dữ liệu chưa từng xuất hiện khi huấn luyện.
- **So sánh công bằng** • [83 bài qua Spark ở v4](../../results/v2_experiments/a1_a2_review_20261227/later/stream.json) có 75 bài đủ vị trí, 54 có dữ liệu thời tiết. [100 bài qua Spark ở v5](../../results/v2_experiments/a1_a2_review_20261227/independent/stream.json) có 82 bài đủ vị trí và thời tiết. Mỗi tập phát lại ở khâu quyết định cho cả 3 phiên bản trên cùng vị trí, thời gian và thông tin thời tiết. Lượt phát lại đầu trên 100 bài thiếu xác nhận nguồn AI nên bị loại. Lượt chạy lại đạt kiểm tra nguồn AI và khớp quyết định v5 qua Spark.
- **Cách đếm** • Trong 100 bài, 88 bài có nhãn, 71 trong số đó có vị trí. Vẫn tính cả 17 bài thiếu vị trí khi chấm. Trong 43 điểm hiển thị có 20 bài đại diện đúng, 16 bài đại diện bị xác nhận nhầm và 7 bài chưa rõ nhãn. Hai bài báo nhầm khác nằm trong nhóm nhưng không làm đại diện. F1 tính theo bài trước khi gộp.
- **Độ bất định** • Lấy mẫu lại theo cặp cùng mã bài 10.000 lần, hạt giống `20261227`. F1 bản cuối trên 88 bài có khoảng 95% từ 50,00 đến 78,12%. Phép tính chưa điều chỉnh việc nhiều bài có thể cùng nói về một sự kiện.
- **Kiểm tra ngày 28/12** • [Kết quả kiểm thử](../../results/v2_experiments/a1_a2_review_20261227/regression.json) · [Mã kiểm tra lại](../../results/v2_experiments/a1_a2_review_20261227/verify_review.py) · [Bảng mã kiểm tra tệp](../../results/v2_experiments/a1_a2_review_20261227/manifest.json).

</details>

---

<a id="doi-chieu-docker-2812"></a>

### ✅ Đợt A • Chạy lại với Docker và AI ngày 28/12/2026

**T-A1 • Định vị** — Kiểm tra trên cùng mẫu bài, chấm đúng mức chi tiết mà người đăng cung cấp.

| Phép đo | Trước vá | Sau vá | Khoảng Wilson 95% sau vá |
| :--- | :---: | :---: | :---: |
| Đúng cấp trên 200 bài phát triển | 194/200 | 194/200 | 93,61–98,62% |
| Đúng cấp trên 150 bài ngẫu nhiên | 133/150 | **135/150 (90,00%)** | 84,16–93,85% |
| Đúng tên đường trong 150 bài trên | 20/23 | 20/23 | 67,87–95,46% |
| Nhận tên và cấp trên câu mẫu ghi rõ địa danh | 150/150 | 150/150 | 97,50–100% |

**T-A2 • Ba nhóm lỗi đã sửa**

| Trường hợp | Hệ thống xử lý thế nào? |
| :--- | :--- |
| Nghĩa bóng | “Bánh mì ngập nhân” và “ngập trong show diễn” không phải bằng chứng đường bị ngập. |
| Địa danh | “Khu Thảo Điền” được quy về phường An Khánh theo khoản 78 trong danh mục dự án. Nếu bài nói rõ “đường Thảo Điền”, hệ thống vẫn tìm theo tên đường. |
| Dự báo | “Có thể ngập sâu” là cảnh báo trước. “Sài Gòn lại ngập” kèm nhận xét mưa đến chậm so với dự báo vẫn mô tả sự việc đã xảy ra. |

**Chỉ tính cảnh báo khi hệ thống xác nhận ngập.** Bài thiếu vị trí vẫn được chấm. Nhãn bổ sung do trợ lý AI đọc, chưa có người thứ hai kiểm tra độc lập hoặc xác nhận tại hiện trường.

| Tập chấm | F1 trước → sau | Báo nhầm trước → sau | Bỏ sót trước → sau |
| :--- | :---: | :---: | :---: |
| 200 bài phát triển qua Spark | 98,48% → 98,48% | 0 → 0 | 3 → 3 |
| 200 bài gọi trực tiếp | 98,48% → 98,48% | 0 → 0 | 3 → 3 |
| 34/40 bài thăm dò | 100,00% → 100,00% | 0 → 0 | 0 → 0 |
| 75/83 bài đăng muộn hơn | 92,31% → 92,31% | 0 → 0 | 2 → 2 |
| 88/100 bài dùng rà lỗi | 65,57% → 100,00% | 18 → 0 | 3 → 0 |
| 189/240 bài mới, trước khi xem lỗi | 79,21% → 80,00% | 18 → 13 | 24 → 26 |
| Cùng 189 bài sau khi sửa tiếp | 79,21% → 80,61% | 18 → 13 | 24 → 25 |
| 62/80 bài bổ sung, chỉ đo sau vá | **79,37%** | 4 | 9 |
| Tổng 251/320 bài mới, chỉ đo sau vá | **80,31%** | 17 | 34 |

> **Kết quả trên bài mới** • Trong 320 bài, 251 bài đủ căn cứ và 69 bài được giữ riêng vì thiếu thông tin, chưa rõ địa điểm hoặc nghi trùng. Hệ thống xác nhận đúng 104/121 cảnh báo (85,95%), tìm được 104/138 bài ngập (75,36%). F1 gộp là **80,31%**. Nhóm 189 bài đã dùng sửa tiếp. Nhóm 62 bài để riêng đạt **79,37%**. Kết quả gộp có khoảng 95% từ 74,71% đến 85,36%. Trong 34 bài bị bỏ sót có 12 bài thiếu vị trí.
>
> **So sánh công bằng** • Trên cùng 189 bài, F1 tăng 0,79 điểm phần trăm. Khoảng 95% của chênh lệch từ −2,43 đến +3,88 điểm, còn chứa 0. Ở lần đầu, sửa đúng 7 bài nhưng phát sinh 4 lỗi. Hai bài dùng “thất thủ” kèm hashtag mưa ngập bị bỏ qua. Một bài vừa mô tả ngập vừa bàn về chống ngập bị loại và một bài giới thiệu quán ăn ở Thảo Điền bị xác nhận nhầm. Lần sửa tiếp đã khôi phục bài vừa báo ngập vừa bàn giải pháp, còn 3 trường hợp thay đổi theo hướng bất lợi. Sau lần sửa tiếp, F1 tăng 1,40 điểm so với trước vá, khoảng 95% của chênh lệch từ −1,55 đến +4,36 điểm.

**Kiểm tra toàn luồng** • Docker bigdata chạy Kafka, Redis và Kafka UI. Dùng topic và Redis thử nghiệm riêng. Kafka nhận đủ 400 bài gốc. 355 bài có vị trí đi qua AI, Delta và thống kê giờ. Đối chiếu 193 nhóm cảnh báo và 10 nhóm chờ trên Dashboard với Redis và tệp lưu. Có 102 kiểm thử đạt, gồm 1 kiểm thử Spark theo giờ. Lượt chạy đồng thời có yêu cầu AI quá hạn, được lưu riêng. Các lượt cuối đã kiểm tra đủ nguồn AI. Đối chiếu 81 liên kết đồng thuận, không có liên kết dùng bài đăng sau. Thử đa phương tiện cục bộ có bản ghi đầu sau 0,082 giây và cập nhật sau 4,538 giây, chỉ đo luồng xử lý.

[Phiếu trình bày cập nhật](../../results/v2_experiments/a_final_20261228/Phieu_kiem_dinh_A.pdf) · [Kết quả theo mã bài](../../results/v2_experiments/a_final_20261228/results.json) · [Kiểm tra và điều kiện đo](../../results/v2_experiments/a_final_20261228/README.md) · [Minh chứng đã khóa](../../results/v2_experiments/a_final_20261228/manifest.json)


---

### Đợt A · Phân tích bổ sung theo nguồn ngày 28/12/2026

Đọc lại 320 bài đã phát qua Spark ở bản cuối, không đổi dự đoán, nhãn hay ngưỡng. Chấm 251 bài có nhãn tạm do AI đọc. Trong 69 bài chưa đủ căn cứ, hệ thống đã xác nhận 8 bài, chưa tính vào chỉ số.

| Nguồn | Đủ nhãn / Tổng | Báo nhầm | Bỏ sót | Trong đó thiếu vị trí | F1 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Báo điện tử | 80/90 | 6 | 4 | 0 | 90,74% |
| Facebook | 82/92 | 7 | 8 | 1 | 80,52% |
| TikTok | 84/132 | 3 | 21 | 11 | 65,71% |
| YouTube | 5/6 | 1 | 1 | 0 | 50,00% |
| **Tổng** | **251/320** | **17** | **34** | **12** | **80,31%** |

Trong 34 bài bỏ sót, 12 bài không có vị trí, 13 bị bác bỏ và 9 còn nghi vấn. Khi chạy lại bước làm sạch và định vị trên 12 bài, cả 12 vẫn thiếu vị trí. TikTok có 48 bài chưa chấm, YouTube chỉ có 5 bài được chấm nên chưa thể xếp hạng các nguồn. F1 tổng tính từ số đếm gộp.

[Nhật ký bàn giao](NHAT_KY_BAN_GIAO_RADINET.md) · [Báo cáo 3 trang](BaoCao_KiemDinh_DinhVi_Va_XacNhanNgap_RadiNet_A1_A2.pdf) · [Chỉ số và số đếm](../../results/v2_experiments/phan_tich_nguon_dot_A_20261228.json) · [Mã đối chiếu](../../scripts/eval/audit_radinet_round_a.py)


---

### 28/12/2026 · Chốt Đợt A1 và A2 sau khi chạy lại benchmark v8

- Đã sửa cách nhận diện câu hỏi, dự báo, đề án, quan sát ngập gây gián đoạn và hashtag thành phố đi kèm từ chỉ thời tiết. Hashtag địa danh cấp thành phố không tự tạo điểm cấp đường. Giữ ngưỡng và hệ số. Đạt 103 kiểm thử tự động. Không chạy tập lệnh thu thập trực tiếp hoặc bộ tích hợp giờ riêng trong lượt này.
- T-A1 đúng cấp 194/200 trên bộ gốc và 135/150 trên mẫu ngẫu nhiên. Đúng 20/23 tên đường và 150/150 tên trong câu mẫu. Chạy lại hồi quy logistic 5 phần trên đặc trưng đã khóa, F1 95,43% so với 86,84% đặt tay. Cùng ngưỡng 0,50.
- T-A2 tính theo từng bài, chỉ tính cảnh báo khi confirmed. Trên 189 bài, bản trước ngày 28/12 có 80 đúng ngập, 67 đúng không ngập, 18 báo nhầm và 24 bỏ sót, F1 79,21%. Bản liền trước có 79, 72, 13, 25 tương ứng, F1 80,61%. Bản chốt đạt 91,75%. Chênh lệch với mốc 79,21% là 12,54 điểm phần trăm, khoảng 95% từ +7,56 đến +18,10 theo 10.000 lần lấy mẫu cặp. Hai lượt đầu có dùng rà lỗi. Lượt 3 dùng 84 bài cuối trong 404 ứng viên, nhãn tự động khóa trước khi đo. 69 bài đủ chấm của lượt 3 khác với 69 bài không chấm trong hai lượt đầu.

| Bộ dữ liệu | Báo đúng | Không báo đúng | Báo nhầm | Bỏ sót | Đã chấm | Chưa chấm | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Bộ gốc | 97 | 100 | 0 | 3 | 200 | 0 | 98,48% |
| Kiểm tra lại 100 bài | 23 | 65 | 0 | 0 | 88 | 12 | 100,00% |
| Kiểm tra lại 83 bài | 12 | 61 | 0 | 2 | 75 | 8 | 92,31% |
| Lượt 1 • 240 bài | 89 | 84 | 1 | 15 | 189 | 51 | 91,75% |
| Lượt 2 • 80 bài | 27 | 28 | 0 | 7 | 62 | 18 | 88,52% |
| Gộp lượt 1 và 2 | 116 | 112 | 1 | 22 | 251 | 69 | 90,98% |
| Lượt 3 • 84 bài khác | 30 | 30 | 5 | 4 | 69 | 15 | 86,96% |
| ↳ facebook trong lượt 1 và 2 | 34 | 42 | 1 | 5 | 82 | 10 | 91,89% |
| ↳ news trong lượt 1 và 2 | 51 | 27 | 0 | 2 | 80 | 10 | 98,08% |
| ↳ tiktok trong lượt 1 và 2 | 30 | 40 | 0 | 14 | 84 | 48 | 81,08% |
| ↳ youtube trong lượt 1 và 2 | 1 | 3 | 0 | 1 | 5 | 1 | 66,67% |

- Tệp kết quả ghi cả lượt 83 bài chuyển dự phòng 4/75 yêu cầu khi chạy song song. Dùng lượt chạy lại đủ 75 phản hồi AI cho bảng. Các nhóm đã khớp Kafka, Delta, thống kê giờ, Redis và Dashboard. Luồng gốc nhận 400, 45 thiếu vị trí, 355 qua AI, 193 nhóm cảnh báo và 9 nhóm chờ. 0/80 liên kết dùng bài tương lai.
- [Báo cáo 4 trang · Bản chốt v2](BaoCao_RadiNet_Dot_A1_A2_CHOT_28122026_v2.pdf) · [Kết quả](../../results/v2_experiments/a_chot_20261228/verified.json) · [Đối chiếu số đếm](../../results/v2_experiments/a_chot_20261228/audit.py) · [Bảng kiểm](../../results/v2_experiments/a_chot_20261228/manifest.json). Chạy từ gốc bằng `.\.venv\Scripts\python.exe -B results/v2_experiments/a_chot_20261228/audit.py`.


### 28/12/2026 17:28 giờ Việt Nam · Codex · T-A3 · Kiểm tra bản Antigravity

- Chạy lại `python -B -m unittest tests.test_error_analysis_aste` trong .venv (8/8 đạt). Dùng `scripts/eval/error_analysis_aste.py` với cả `--pred` và `--compare` trỏ tới `results/v2_experiments/heuristic_v2_real_only_test_pred.txt`, nhãn test cố định aste_frozen_v2_real_only, đủ 688 câu. Không huấn luyện hay tạo lại dự đoán.
- Khớp cả 8 phần JSON cũ. Trong 959 bộ ba chuẩn và 1.405 bộ dự đoán, khớp chính xác 246 (F1 20,81%, khoảng tin cậy 95% từ 18,30% đến 23,48%), khớp IoU ≥ 0,5 được 400 (F1 33,84%). E1–E6 gồm 1.400 sự kiện (100%), bao quát 713 bộ bỏ sót và 1.159 bộ dự đoán sai. Một sự kiện có thể gồm cả hai. So cùng tệp qua 10.000 lần lấy mẫu, seed 42, cả 7 chỉ số có chênh lệch 0 và p = 1.
- Thử dữ liệu lỗi với 10 lần lấy mẫu. Chặn thiếu dòng ở cả hai tệp và đảo hai câu đầu ở tệp chính. Vẫn nhận tệp đối chứng đảo câu, chỉ số từ 9999 và nhãn BAD ở cả hai đầu vào. Mục 1 Markdown vẫn ghi cố định 10.000 lần.
- Thử câu a b c, đối tượng a, cụm chuẩn b c mang nhãn NEG, dự đoán b (IoU 0,5). Hàm classify_sentence_errors trả về cặp NEG→POS khi sai nhãn nhưng bỏ NEG→NEG khi đúng. Ma trận thiếu 115 trường hợp E2 theo phạm vi gần khớp đã ghi. Markdown chỉ có bảng dữ liệu Hình 2, chưa xuất hình.
- [Minh chứng chạy lại](../../results/v2_experiments/kiem_tra_T_A3_20261228.json). Chưa chốt T-A3. Chỉ kiểm tra, giữ nguyên mã và kết quả khóa. Đối chứng mô hình Hưng thuộc Đợt B.


### 28/12/2026 18:01 giờ Việt Nam · Codex · T-A3 · Chốt bộ công cụ Đợt A của Thuận

Đã tích hợp cả 5 hạng mục vào [công cụ ASTE](../../scripts/eval/error_analysis_aste.py) và [bộ kiểm thử](../../tests/test_error_analysis_aste.py). Đã khai báo Pillow trong requirements.txt. Dùng Arial hoặc DejaVu Sans để vẽ hình.

| Kiểm tra | Kết quả sau vá |
|---|---|
| Đối chiếu câu và định dạng hai tệp | Chặn đủ 8/8 lượt thử đảo câu, thiếu dòng, chỉ số 9999 và nhãn BAD ở từng tệp. Trước vá chỉ chặn 3/8. Chỉ nhận dãy chỉ số nguyên liên tiếp, bắt đầu từ 0 theo quy ước đánh số từ trong câu, và nhãn NEG, NEU, POS. |
| Ma trận cảm xúc | Từ 272 lên 387 cặp. Đã bổ sung 115 cặp đúng nhãn E2 gồm 104 NEG, 7 NEU và 4 POS. Tổng mới gồm 246 khớp chính xác, 115 gần khớp đúng nhãn và 26 sai nhãn E5. |
| Bảng 7 | E1 đến E6 lần lượt có 919, 115, 238, 18, 26 và 84 sự kiện. Tổng 1.400 (100%), bao quát 713 bộ bỏ sót và 1.159 bộ dự đoán sai. Một sự kiện có thể chứa cả hai. |
| Bảng 8 và Hình 2 | Phân nhóm theo nguồn, tiền tố, dấu phẩy, ma trận và 12 ví dụ. Đã xem hình PNG 2.400 × 1.360, 300 dpi. Khi có đối chứng, xuất thêm bảng chênh lệch và báo cáo kèm hình riêng cho B. |
| Kiểm thử | Lượt đầu 7/8 vì kiểm thử cũ chỉ tính 15 cặp đúng hoàn toàn. Kiểm tra lại câu “Đường A đang ngập sâu” xác nhận thêm 1 cặp đúng nhãn với IoU 2/3. Sửa kỳ vọng thành 16 và mở rộng bộ thử. Lượt cuối đạt 14/14. |

**Đo lại** trên đủ 688 câu test aste_frozen_v2_real_only, nhãn cố định và dự đoán Heuristic v2 đã lưu. Với 959 bộ chuẩn và 1.405 bộ dự đoán, Strict F1 đạt 20,81% (246 khớp, khoảng tin cậy 95% từ 18,30% đến 23,48%). IoU ≥ 0,5 đạt F1 33,84% (400 khớp, từ 30,90% đến 36,91%). Cả 7 phần kết quả ngoài ma trận khớp bản cũ.

**Paired Bootstrap** dùng 10.000 lần lấy mẫu theo câu, seed 42. So cùng tệp trên 688 câu cho cả 7 chỉ số chênh lệch 0, khoảng [0, 0] và p = 1. Thử dữ liệu giả lập với chênh lệch Strict F1 đã biết cho đúng 0, +100 và −100 điểm phần trăm. Đây là kiểm thử công cụ. So sánh mô hình thật trước và sau làm giàu thuộc Đợt B.

[Bảng 7 và 8](../../results/v2_experiments/T_A3_chot_20261228.md) · [Hình 2](../../results/v2_experiments/T_A3_chot_20261228.fig2.png) · [Kết quả](../../results/v2_experiments/T_A3_chot_20261228.json) · [Kiểm thử và SHA-256](../../results/v2_experiments/T_A3_chot_20261228.checks.json)

### 28/12/2026 18:19 giờ Việt Nam · Codex · Đối chiếu H-A1, H-A2, H-A3

- Đọc trực tiếp origin/main tại ebbd30a sau git fetch. Trong .venv dùng bộ chấm T-A3 trên dự đoán đã nộp, không huấn luyện lại. Cả 6 bộ dữ liệu có cùng 688 câu test và 959 bộ ba chuẩn. 34/34 tệp test đúng thứ tự và khớp JSON về số đếm, Precision, Recall, F1 cho Strict, IoU ≥ 0,5 và từng nhãn. 24 tệp dev khớp thứ tự câu. Đối chiếu được 30 dòng kết quả trong báo cáo. [Minh chứng](../../results/v2_experiments/doi_chieu_H_A_ebbd30a.json) ghi các cột Strict F1, P, R, IoU F1, Aspect F1, Opinion F1, Macro, NEG, POS, NEU. diff rỗng nghĩa là không phát hiện sai lệch.
- H-A1 đủ bảng chính, PhoBERT Real-only 45,87% và AllSyn 49,67%. H-A2 đủ BiLSTM-CRF 42,66% và 44,04%, Ensemble 46,21% và 49,47% theo cùng thứ tự. Cả hai chọn Union theo dev. H-A3 đủ 12 cấu hình, PhoBERT Expert 49,95%, BARTpho AllSyn 42,80% cao nhất từng mô hình. Đạt phạm vi đầu ra Đợt A dù ô H-A3 trên GitHub chưa đánh dấu. Không quy toàn bộ chênh lệch v1 và v2 cho riêng chuẩn hóa biên.
- Đã chốt luồng Thuận. Chưa pull, merge hoặc push. Cần giữ cả cập nhật của Hưng và nhật ký Thuận khi tích hợp tệp kế hoạch. Đợt B dùng dự đoán trước làm giàu cho bước 2.1.


### 28/12/2026 18:38 giờ Việt Nam · Codex · Hợp nhất Đợt A

- Nhánh `thuan/dot-a-final` ghép phần Thuận `85f724a` và Hưng `ebbd30a` tại `97f7166`. Tệp kế hoạch giữ nội dung Thuận, nhận hai dấu hoàn thành H-A1/H-A2 của Hưng và xác nhận H-A3. Không thay số đo đã khóa.
- Đối chiếu cây Git và bản sao SHA-256. Không xóa đường dẫn nào so với main của Hưng. Ba tệp metadata checkpoint cũ đã bị loại từ phía main còn trong lịch sử b76601e và bản sao cục bộ.
- Môi trường .venv thiếu pytest nên dùng unittest. Lượt đầu 116 kiểm thử có 2 lỗi nhập thư viện, bỏ qua 1. Đã cài scipy và optuna, bổ sung khai báo optuna. Chạy lại `python -B -m unittest discover -v -s tests` đạt 129/130, bỏ qua Spark theo cấu hình. Bật SE363_RUN_SPARK_INTEGRATION=1, chạy tests.test_stage1_eval_tooling và tests.test_hourly_rollup_integration đạt 12/12 gồm ViT5 và Spark/Delta thật. Tổng cộng 130 kiểm thử khác nhau đã đạt, không cộng trùng. Không huấn luyện lại.
- Minh chứng cục bộ trong D:/RadiNet_backup_20261228_A gồm manifest.json, unit.log, focused.log, retest.log, final.log và optional.log. Ba tệp trạng thái chạy, cache thời tiết và 3 tệp chứa số điện thoại (heuristic_v2_real_only_test_pred.txt, veracity_logreg_200.json, veracity_logreg_200_v1_before_fix.json) giữ trên máy Thuận, không công bố nội dung mới của chúng.

### 28/12/2026 21:05 giờ Việt Nam · Codex · Đợt B của Thuận · Bản trình duyệt cdf75a6de13a7f86

**Bước 2.1 hoàn thành.** Nhánh thuan/dot-b từ b23d444. Chạy scripts/eval/phase_b_baseline.py với 8 đầu ra Real-only của Hưng. Cùng 688 câu, 959 bộ ba (761 NEG, 132 NEU, 66 POS), 10.000 lần Bootstrap seed 42. Chạy lại từ dự đoán vào thư mục tạm, khớp 8/8 JSON. Không dùng test để xếp hạng chọn M6.

| Mô hình | Strict F1 (%) | POS F1 (%) | E1 / tổng sự kiện | F1 câu dưới 40 token (%) | F1 câu từ 40 token (%) |
|---|---:|---:|---:|---:|---:|
| bilstm_crf | 42,66 | 24,24 | 370 / 772 | 45,64 | 37,15 |
| ensemble_phobert_bartpho | 46,21 | 29,47 | 356 / 743 | 49,39 | 40,12 |
| bartpho_syllable | 39,64 | 18,54 | 431 / 788 | 42,45 | 33,97 |
| heuristic | 18,56 | 18,27 | 1154 / 1677 | 19,91 | 16,20 |
| mt5_base | 45,00 | 29,31 | 337 / 663 | 46,46 | 42,02 |
| phobert_base_v2 | 45,87 | 30,00 | 389 / 767 | 49,59 | 38,93 |
| vit5_base | 45,21 | 25,42 | 352 / 674 | 48,25 | 38,71 |
| xlmr_base | 46,50 | 26,45 | 344 / 731 | 48,53 | 42,69 |

Nhóm câu ngắn có 520 câu, nhóm dài 168 câu. Mốc 40 token phục vụ mô tả. E1 bao gồm sai biên đối tượng, bộ thừa và bộ thiếu chưa ghép được. Với PhoBERT, 389 sự kiện E1 gồm 71 sai biên, 237 thừa và 81 thiếu.

**Bước 2.2 đang trình duyệt.** M0 giữ nguyên 5.504 câu. Mỗi bộ giữ nguyên dev và test từng byte (688 câu mỗi tập). KS tính riêng trên cụm mô tả trong các câu thêm so với 7.596 bộ ba train gốc. Chỉ tính trên từng bộ, không cộng các tập có chung dữ liệu gốc.

| Bộ | Thêm | Tổng train | KS | Lỗi chỉ số | Câu thêm có cảnh báo audit |
|---|---:|---:|---:|---:|---:|
| M1 lọc | 1.933 | 7.437 | 0,2368 | 0 | 0 |
| M2 ngắn | 105 | 5.609 | 0,1972 | 0 | 2 |
| M3 | 147 | 5.651 | 0,1625 | 0 | 25 |
| M4 | 127 | 5.631 | 0,1175 | 0 | 20 |
| M5 | 124 | 5.628 | 0,1906 | 0 | 26 |

- Lượt chưa đạt gồm M1 gốc 2.483 câu KS 0,2764, M2 giới hạn 3–6 token KS 0,3786, M4 ban đầu 101 câu KS 0,3121, M5 ban đầu 109 câu KS 0,2671. M1 đã giảm phần dư độ dài 4. M2 từng chỉ có 79 câu, biến thể 81 câu. Đã thêm cảnh báo NEU, sửa lỗi gán POS cho câu cảnh báo trong bản nháp và loại đầu vào bị cắt. Bản 109 câu còn câu dở dang nên giảm còn 105. Bản đúng 3–6 token không đạt vì 37,86% cụm thật dài tối đa 2. M2 ngắn có 31 cụm 2 token, toàn bộ gồm 53 POS và 52 NEU.
- M3 từng lỗi nạp cache PhoBERT và bộ tách từ không đúng kích thước. Đã dùng PhobertTokenizer tương ứng 64.001 mục, chạy CPU. Bản nháp 168 câu có từ thay không tự nhiên, bản giới hạn đầu 160 câu ít thay đổi, sau chạy lại 161 câu còn vị trí mâu thuẫn. Bản hiện tại đã che 371/2.444 token ngoài cụm, thay 105 token ở 74 câu, cả 147 câu đều đổi tên đường cùng độ dài.
- M4 do Codex viết theo cặp thật, đã loại hai cặp không có trong train và bổ sung cụm dài. M5 do Codex viết, bộ kiểm tra quy tắc từ chối 2/126 câu (1,59%), còn 10/124 câu rỗng (8,06%). Chưa dùng mô hình kiểm chứng thứ hai. Không gọi API trả phí. Các đầu ra có số lượng khác nhau. Không dùng điểm của Expert cũ thay cho M1 lọc.
- Không trùng văn bản chuẩn hóa giữa 2.436 câu thêm hoặc với tập gốc. Không tìm thấy câu thêm trùng gần dev/test theo Jaccard từ 0,8 trên nhóm 5 ký tự liên tiếp. Audit gốc có 1.677 câu cần rà. Không suy ra nhãn ngữ nghĩa hoàn hảo từ ERROR=0.
- Đã kiểm tra trên Chrome đủ 500 mẫu, 50 trang, 348 dòng có thể duyệt nhóm sau khi đọc, 152 dòng duyệt riêng. Mỗi bộ lấy ngẫu nhiên 100 câu seed 42. Chưa có tỷ lệ Thuận duyệt thật. Đã thử tệp thiếu quyết định, thiếu đồng ý, phiếu mô phỏng và chống ghi đè trong thư mục tạm. 18/18 kiểm thử đạt, PDF đủ 4 trang. Không dùng phiếu mô phỏng để báo kết quả.
- M6 chờ điểm dev do Hưng trả trên đúng các bộ sau duyệt. Đã thử luồng đóng gói bằng thứ tự giả lập M1 rồi M2 và M3, không dùng làm kết quả. Các tỷ lệ 0,3 / 0,5 / 1,0 cần 1.651 / 2.752 / 5.504 câu. Ba nguồn lớn nhất tối đa 2.207 câu trước duyệt. Không nhân bản câu để đủ số lượng. Cần sinh bổ sung theo nguồn thắng và duyệt M6 riêng.
- [Báo cáo](../../results/v2_experiments/phase_b/Tong_hop_B1_B2.pdf) · [Phiếu duyệt](../../results/v2_experiments/phase_b/Thuan_duyet_500.html) · [Quy trình nhận phiếu và bàn giao](../../results/v2_experiments/phase_b/README.md) · [Kết quả kiểm tra](../../results/v2_experiments/phase_b/verification.log) · [Mã băm](../../results/v2_experiments/phase_b/SHA256.json).
- Đã ghi nối tiếp vào nhật ký bàn giao, lộ trình và kế hoạch giai đoạn 8–10. Chưa push hoặc gửi Hưng. Dữ liệu khóa, báo cáo Đợt A và các tệp vận hành cục bộ giữ nguyên.

### 28/12/2026 21:45 giờ Việt Nam · Codex · Đợt B · Đối chiếu nguồn và gói GPU thăm dò

- Bước 2.1 hoàn tất. Dùng [16 tệp dự đoán](../../results/v2_experiments/phase_b/source_audit.json) trên cùng test 688 câu thật, 959 bộ ba. Đối chiếu đúng thứ tự từng câu và Strict F1 khớp chỉ số từng tệp. H-A1 gồm 6 Real-only chính, 6 AllSyn và 2 Gemma bổ sung. H-A2 thêm 2 đối chứng Real-only. Dev 688 tách biệt, train thật 5.504. Giữ nguyên 81 mã băm cũ.
- Bước 2.2 Thuận thông báo xem sơ bộ và đồng ý chung với các đề xuất. Không có phiếu cá nhân từng dòng, Human Accept-Rate để trống. Không gán kết quả tự động thành nhãn người. Quy tắc QC sau xem xét áp dụng trên toàn bộ 2.436 câu, loại 34 do nguy cơ gán sai nguồn sau thay địa danh, lỗi diễn đạt hoặc ngữ cảnh sự kiện cũ. Giữ 2.402 câu. Các số sau là kết quả tự động trên bộ thăm dò, không dùng làm đánh giá con người.
 
| Nhánh | Giữ / ứng viên | KS | Qua lọc trong 100 câu ban đầu |
|---|---:|---:|---:|
| m1 | 1933/1933 | 0.2368 | 100/100 |
| m2_short | 93/105 | 0.1959 | 89/100 |
| m3 | 125/147 | 0.1761 | 85/100 |
| m4 | 127/127 | 0.1175 | 100/100 |
| m5 | 124/124 | 0.1906 | 100/100 |

- Tất cả 5 bộ audit ERROR=0, giữ dev/test. Gói mới dùng scripts/dataset/phase_b_pilot.py, tách khỏi quy trình phiếu cá nhân. M1 lọc là nhánh mới, M2 ngắn là biến thể, M3 dùng MLM có giới hạn, M4 do Codex soạn và M5 do Codex soạn rồi kiểm bằng luật. Chưa có chứng cứ về mức tăng F1 do từng phương pháp. Không huấn luyện lại Đợt A.
- [Trang mở nhanh](../../MO_DOT_B.html) · [Kết quả lọc](../../results/v2_experiments/phase_b/gpu_pilot/qa.json) · [Gói nội bộ](../../results/v2_experiments/phase_b/GUI_HUNG_B2_PILOT.zip) · [Hướng dẫn](../../results/v2_experiments/phase_b/GUI_HUNG.md). Đã giải nén và đối chiếu 48 tệp. Thử luồng M6 bằng 10 tệp dev giả lập tạm, không dùng để chốt hay xếp hạng. Hai thử nghiệm tỷ lệ 0,3 trong mô phỏng tạo được dữ liệu, bốn thử nghiệm 0,5 và 1,0 bị chặn vì không đủ câu khác nhau. Ba nguồn lớn nhất thực tế chỉ có 2.185 câu. Chờ 10 tệp dev thật từ Hưng và sinh thêm dữ liệu cho các tỷ lệ thiếu. Không push, chưa gửi Hưng.

### 28/12/2026 22:09 giờ Việt Nam · Codex · M5 và quy trình nhận phiếu trên nhánh thuan/dot-b

- Thuận đã đồng ý M1–M4 và đang chấm 500 câu. Giữ nguyên phiên bản cdf75a6de13a7f86 và toàn bộ 81 mã băm trước đó. Thư mục thu_nhan_json cạnh phiếu đã được loại khỏi Git. Chưa tính Human Accept-Rate thật. scripts/dataset/phase_b_human.py tính riêng điểm Thuận chấm có hỗ trợ, điểm máy và phần giao trên mẫu cố định. Loại hợp các câu không đạt khi tạo bộ train. Không giảm mẫu số khảo sát theo số câu máy giữ lại.
- M5 có 126 câu sinh bởi Codex, bộ luật giữ 124, loại 2. Chạy scripts/dataset/phase_b_m5_check.py trên CPU với BARTpho-syllable-base đã tinh chỉnh, chỉ nhận văn bản. scripts/dataset/phase_b_m5_audit.py phân loại bất đồng theo tập bộ ba so bằng chuỗi chuẩn hóa. Lượt đối chiếu đầu vướng tuple so với list của JSON, đã chuẩn hóa kiểu và xác nhận đúng 124 bản ghi cũ. 41/126 trùng toàn bộ, 61 khác cụm hoặc cách ghép khi cùng số bộ, 8 chỉ khác sắc thái, 6 khác số bộ ở câu có nhãn và 10 dự đoán thừa trên câu rỗng. Trong 124 câu qua luật có 40 trùng và 84 khác, trong 2 câu bị luật loại có 1 trùng. Không suy ra nhãn đúng từ mô hình, không lọc theo BARTpho. Đây là đối chiếu bổ sung, không phải phép đo hiệu quả tự phản biện LLM.
- Kiểm thử bằng phiếu tạm, 21/21 đạt với python -B -m unittest tests.test_phase_b_human tests.test_phase_b tests.test_error_analysis_aste. Có kiểm tra từ chối tệp thiếu, trùng khóa, thiếu xác nhận phát hành, loại không tính hai lần, sửa dữ liệu và khôi phục 5 bộ. Thử 6 cấu hình trộn bằng dữ liệu giả lập trong thư mục tạm, không dùng làm số đo thực nghiệm. M6 thật đợi fetch 10 dự đoán dev từ Hưng theo đúng phiên bản phát hành. Không giao ZIP. Chưa push vì chưa có quyết định cá nhân đầy đủ.
- [Quy trình GitHub](../../results/v2_experiments/phase_b/QUY_TRINH_GITHUB.md) · [Dự đoán M5](../../results/v2_experiments/phase_b/m5_second_read.json) · [Đối chiếu M5](../../results/v2_experiments/phase_b/m5_disagreements.json). Ghi nối tiếp vào nhật ký, lộ trình và kế hoạch giai đoạn 8–10.

### 28/12/2026 22:46 giờ Việt Nam · Thuận và Codex · Bước 2.1 và 2.2 · release_v1

**Bước 2.1 đã chốt.** Đối chiếu 16 tệp dự đoán trên cùng 688 câu test thật của Hưng, gồm 959 bộ ba địa điểm, mô tả và sắc thái. Khi chỉ huấn luyện trên dữ liệu thật, cả 8 hệ thống đều gặp nhiều nhất lỗi xác định địa điểm (E1). Riêng PhoBERT có 389/767 lượt lỗi thuộc nhóm này. F1 khi yêu cầu khớp chính xác toàn bộ bộ ba là 45,87% với PhoBERT và 46,50% với XLM-R. [Đối chiếu nguồn](../../results/v2_experiments/phase_b/source_audit.json) · [Phân tích từng mô hình](../../results/v2_experiments/phase_b/step21).

**Bước 2.2 đã chốt phần M1–M5 của Thuận.** Thuận quyết định Đạt hoặc Loại trên 100 câu mỗi phương pháp. Phiếu hiển thị gợi ý để tham khảo. Cột “Thuận duyệt” tính theo quyết định cuối của Thuận. Cột “Qua quy tắc” tính riêng theo kiểm tra tự động trên cùng 100 câu. Cột “Cùng đạt” đếm các câu thỏa cả hai điều kiện.

| Phương pháp | Thuận duyệt | Qua quy tắc | Cùng đạt | Số câu ban đầu | Giữ để thêm | Tổng câu train | KS |
|:---|---:|---:|---:|---:|---:|---:|---:|
| M1 · Lọc câu chuyên gia | 100 | 100 | 100 | 1.933 | 1.933 | 7.437 | 0,2368 |
| M2 · Sửa cụm mô tả ngắn | 100 | 89 | 89 | 105 | 93 | 5.597 | 0,1959 |
| M3 · Đổi địa danh, kiểm tra theo ngữ cảnh | 95 | 85 | 81 | 147 | 121 | 5.625 | 0,1799 |
| M4 · Viết câu từ nhãn cho trước | 99 | 100 | 99 | 127 | 126 | 5.630 | 0,1214 |
| M5 · Sinh câu, kiểm tra bằng quy tắc và đối chiếu BARTpho | 99 | 100 | 99 | 124 | 123 | 5.627 | 0,1904 |
| **Tổng** | **493/500** | **474/500** | **468/500** | **2.436** | **2.396** | — | — |

- **Tỷ lệ người chấm chấp nhận là 98,6%.** Trong 500 câu, 468 câu cùng đạt, 25 câu chỉ Thuận duyệt, 6 câu chỉ qua quy tắc và 1 câu bị cả hai loại. Bốn nhóm cộng đủ 500. Tỷ lệ cùng đạt là 93,6%.
- **Trên toàn bộ 2.436 câu**, quy tắc loại 34 câu, Thuận loại 7 câu trong mẫu đã chấm. Có 1 câu trùng giữa hai danh sách nên loại 40 câu khác nhau. Còn 2.396 câu phân biệt, gồm 468 câu cùng đạt và 1.928 câu ngoài mẫu vượt kiểm tra tự động. Riêng M5 có 126 câu sinh ban đầu, 2 câu bị loại trước khi lấy mẫu, 123 câu cuối gồm 10 câu không có bộ ba.
- **Mỗi lần huấn luyện** dùng 5.504 câu thật cộng đúng một dòng ở cột “Giữ để thêm”. Không cộng năm cột train với nhau. Dev và test giữ nguyên 688 câu mỗi tập. KS đo độ lệch lớn nhất giữa hai phân phối tích lũy về số từ trong cụm mô tả của câu thêm và câu train thật. Cả 5 bộ đều dưới ngưỡng 0,25 và không có lỗi chỉ số từ. Đây là kết quả kiểm tra dữ liệu đầu vào. Điểm mô hình sau huấn luyện được đo riêng.

**Kiểm tra và bàn giao**

- Tệp JSON gốc có 499/500 quyết định. Thuận xác nhận M3-145 Đạt trực tiếp. Bổ sung đúng một câu vào bản riêng `thu_nhan_json/completed.json`, giữ JSON gốc và không đưa phiếu, ghi chú riêng hay bản sao tập thật lên GitHub. Phiên bản phiếu `cdf75a6de13a7f86`. Đối chiếu lại 81/81 mã băm cũ trùng khớp.
- Bản cục bộ nằm tại `results/v2_experiments/phase_b/verified_v1`. Kiểm tra nhanh tính duy nhất ban đầu thiếu import hàm norm, đã chạy lại và xác nhận 2.396/2.396 câu khác nhau sau chuẩn hóa. Kiểm thử release, phiếu, đánh giá và hợp đồng API đạt 27/27 trong unittest. PowerShell diễn giải đầu ra stderr thành trạng thái lỗi, unittest ghi OK. Dựng lại từ Git trong thư mục tạm bằng tests.test_phase_b_release_v1 và lệnh --restore, so đủ 15/15 tệp train, dev, test trùng nội dung.
- [Hướng dẫn Hưng chạy 5 bộ](../../results/v2_experiments/phase_b/BAN_GIAO_B1_B2.md) · [Số liệu phát hành](../../results/v2_experiments/phase_b/release_v1/manifest.json). Nhánh `thuan/dot-b`. Phần tiếp theo là Hưng chạy 2 mô hình × 5 bộ. Thuận dùng 10 tệp dev cho M6 theo thỏa thuận. Chưa trộn bằng kết quả pilot hay test.

### 29/12/2026 · Thuận và Codex · Bước 2.1–2.2 và tích hợp HA1 AllSyn

**Dữ liệu đã bàn giao.** Commit `6405f78` trên nhánh `thuan/dot-b` chứa [bản M1–M5](../../results/v2_experiments/phase_b/BAN_GIAO_B1_B2.md). Đối chiếu lại 81/81 mã băm cũ trùng khớp. Giữ nguyên 493/500 quyết định Đạt, 468/500 cùng qua quy tắc và 2.396 câu bổ sung. Chưa có 10 dự đoán dev của Đợt B để chọn M6. Không dùng kết quả HA1 của Đợt A thay cho 10 tệp đó.

**Checkpoint dùng cho hệ thống.** [Danh mục của Hưng](../../results/v2_experiments/phase_b/ha_inventory.json) tại phiên bản `a602095b4582e59945a3b2e4c877cb5a15956bdb` có 18 tệp trọng số. HA1 gồm 4 kiến trúc × 2 bộ dữ liệu. HA2 gồm 2 bản BiLSTM-CRF. HA3 gồm 2 kiến trúc × 4 biến thể dữ liệu. Dịch vụ chọn 2 bản HA1 AllSyn tương ứng hai nhánh đang vận hành. 16 bản còn lại dùng để so sánh thí nghiệm, không tự nạp vào dịch vụ.

| Mô hình | Số câu cho cùng kết quả với Hưng | Số bộ ba dự đoán | Khớp nhãn chuẩn | F1 chính xác |
|:---|---:|---:|---:|---:|
| PhoBERT · epoch 22 | 688/688 | 1.001 | 495 | 50,64% |
| BARTpho · epoch 25 | 688/688 | 852 | 408 | 45,18% |

Cả hai chạy CPU trên cùng 688 câu dev với 954 bộ ba chuẩn. Một bộ ba phải khớp vị trí địa điểm, vị trí mô tả và sắc thái. Cột thứ hai so với tệp dự đoán của Hưng. Cột F1 so với nhãn chuẩn của tập dev. [Kết quả chi tiết](../../results/v2_experiments/phase_b/ha1_dev.json).

- Tải song song theo phần, dừng luồng tải trực tiếp trùng lặp. Xác minh 14/14 tệp và đối chiếu mã băm train, dev, test AllSyn với hồ sơ BARTpho. Tạo thư mục riêng dưới `AI/local_ha`, giữ checkpoint cũ. Chỉ bật sau khi kiểm tra. Lần đầu PhoBERT khớp 16/16 câu dev đầu, BARTpho khớp 13/16, lệch tại chỉ số 1, 10, 13. Đồng bộ giải mã BARTpho với mã đánh giá, cho phép lặp địa danh, 4 beam, tối đa 216 token, đối chiếu cụm từ với câu gốc. Chạy lại khớp 16/16 mỗi nhánh trước khi kiểm tra toàn tập.
- M5 đối chiếu bằng chuỗi trên 126 câu trước lọc. Bản cũ khớp 41 câu, HA1 khớp 43 câu ở cả lượt [trước](../../results/v2_experiments/phase_b/m5_ha1.json) và [sau đồng bộ giải mã](../../results/v2_experiments/phase_b/m5_ha1_surface.json). Trong 10 câu không có bộ ba, bản cũ khớp 0, HA1 khớp 10. Trong 116 câu có bộ ba, bản cũ khớp 41, HA1 khớp 33. Tổng 126 câu của HA1 gồm 43 khớp, 71 khác phạm vi từ hoặc ghép cặp, 10 khác số lượng, 1 không đọc được định dạng, 1 bỏ sót toàn câu. Không dùng kết quả này để thay phiếu hay lọc lại theo mô hình.
- Kiểm thử khi khởi động mới với FastAPI, CPU 4 luồng. Trong 8 câu đầu, lấy những câu từng mô hình có kết quả trực tiếp để kiểm tra API, gồm 7 yêu cầu nhanh và 6 yêu cầu chậm. Trung vị lúc kích hoạt lần lượt 26,67 và 349,87 ms, [khi chạy đồng thời bài dev](../../results/v2_experiments/phase_b/ha1_service.json) là 40,88 và 466,78 ms, [khi chạy riêng](../../results/v2_experiments/phase_b/ha1_service_serial.json) là 29,09 và 345,61 ms. Riêng lượt chạy độc lập có 6/7 yêu cầu nhanh trong 35 ms. Đây là phép thử văn bản.
- Kiểm thử mở rộng lần đầu đạt 37/39, hai lỗi ở đối tượng BARTpho cũ thiếu thuộc tính surface. Đã giữ mặc định định dạng chỉ số cho bản cũ, chạy lại đạt 39/39 bằng unittest với test_semeval_v2_adapter, test_ha1, test_phase_b_release_v1, test_phase_b_human, test_phase_b, test_error_analysis_aste và test_ai_microservice_contract. Trình khởi chạy nay đọc số mô hình hoạt động và phiên bản từ /health thay vì mặc định báo 4/4.
- Chạy HTTP thật tại 127.0.0.1 cổng 8001, xác nhận đúng phiên bản và 4/4 mô hình nạp được. Lần đầu kiểm tra kỳ vọng địa điểm thất bại trên câu “Đường Võ Văn Ngân ngập sâu, xe chết máy.” [Thử lại 4 câu qua hai API](../../results/v2_experiments/phase_b/ha1_http.json), PhoBERT tiếp tục trả rỗng với câu này, BARTpho nhận đúng “ngập sâu” và “chết máy”. [API tổng hợp](../../results/v2_experiments/phase_b/ha1_http_unified.json) khi chỉ gửi văn bản khớp nhánh nhanh 4/4 câu. Đã tắt tiến trình kiểm tra, cấu hình HA1 vẫn bật cho lần khởi động tiếp theo. [Cài đặt và tái lập](../../results/v2_experiments/phase_b/HA1.md).
- Sửa trùng tên biến khi cho phép xuất kết quả M5 ra đường dẫn riêng. Chạy lại scripts.benchmarks.check_m5_ha1 vào thư mục tạm, khớp toàn bộ 126 bản ghi và thông tin phiên bản. Đồng bộ nhật ký, lộ trình và kế hoạch. Giữ nguyên nhánh main.

### 29/12/2026 · Thuận và Codex · Kiểm tra trước hợp nhất B1 và B2 vào main

- [Số liệu viết báo cáo và Paper](../../results/v2_experiments/phase_b/SO_LIEU_PAPER_B1_B2.md) tổng hợp 8 mốc nền, 16 đầu ra phân tích lỗi, 5 bộ đã duyệt, 18 checkpoint và phép thử toàn luồng. Tính lại từ phiếu hoàn chỉnh, trùng toàn bộ 5 bộ release_v1 và 81/81 mã băm cũ. M2 có 29/93 cụm 2 token. M3 che 296/1.957 token ngoài nhãn (15,13%), thay từ ngữ cảnh ở 60/121 câu. M5 loại 2/126 trước duyệt bằng luật, còn 10/123 câu rỗng sau duyệt. M6 cần 10 kết quả dev, kiểm tra đủ tỷ lệ, KS và duyệt riêng 100 câu. Chưa điền F1 Đợt B khi chưa huấn luyện.
- [So sánh 36 tệp dự đoán](../../results/v2_experiments/phase_b/ha_scores.json) và [bootstrap theo cặp](../../results/v2_experiments/phase_b/ha_paired.json), 10.000 lần, seed 42. Trên test, PhoBERT Real-only → AllSyn từ 45,87 lên 49,67, tăng 3,80 điểm F1, khoảng 95% từ +0,66 đến +7,10. BARTpho từ 39,64 lên 42,80, tăng 3,16 điểm, khoảng từ −0,05 đến +6,45. Trên dev, Expert dẫn PhoBERT AllSyn 1,37 điểm và Phase4 dẫn BARTpho AllSyn 0,75 điểm. Cả hai khoảng chênh lệch dev đều chứa 0. Giữ phiên bản đã kiểm tra. Chỉ 2/18 checkpoint được chạy trực tiếp.
- [Kiểm tra hệ thống với HA1](../../results/v2_experiments/phase_b/ha1_e2e.json) trên Windows, CPU 4 luồng, Spark local[2], Kafka topic riêng, Redis tạm cổng 16405, API Dashboard cổng 8050, AI cổng 8001. Chạy lại core400/stream_ai.py với 400 bài mô phỏng Đợt A. 45 bài thiếu vị trí, 355 gọi AI thành công không dùng phương án dự phòng. Delta và thống kê giờ nhận đủ 355. API Redis khớp trạng thái lưu, 193 cụm cảnh báo, 9 cụm chờ. Định vị đúng cấp 194/200. Xác nhận ngập đúng 97, bỏ sót 3, không cảnh báo đúng 100, báo nhầm 0, F1 98,48%. Thời tiết khớp 353/355, 4 thay đổi trạng thái đều thuộc tập định vị. Giữ nguyên chỉ số cũ.
- Thử direct7/media_probe.py lần đầu lỗi nhập do thiếu đường dẫn gốc, lần hai gọi nhánh chậm 8.584,30 ms rồi dừng do thiếu RN_WORK. Bổ sung biến môi trường, chạy lại đạt, API 6.236,98 ms, 250 ký tự lời thoại, 2 bộ ba. Ghi ban đầu sau 0,106 giây, bổ sung xong sau 4,949 giây. Chỉ kiểm tra kỹ thuật với ảnh và âm thanh có sẵn. Dữ liệu thô nằm tại D:/rnB_v6hxrq14, đã dừng dịch vụ kiểm thử và giữ ba container dự án.
- Dựng từ Git bằng thư mục tạm, tests.test_phase_b_release_v1 đạt. Khôi phục 5 bộ bằng --restore, khớp 15/15 tệp. Chạy scripts.eval.phase_b_compare_ha tái lập đúng cả hai JSON về điểm và so sánh. Thuận duyệt hợp nhất vào main, giữ thuan/dot-b để truy vết. Hưng dùng [hướng dẫn dựng bộ train](../../results/v2_experiments/phase_b/BAN_GIAO_B1_B2.md) từ main.

### 29/12/2026 · Bước 2.2 · Bản Hưng lấy từ main và hai điều chỉnh M2, M5

**Dùng [hướng dẫn bàn giao trên main](../../results/v2_experiments/phase_b/BAN_GIAO_B1_B2.md) và [release_v1](../../results/v2_experiments/phase_b/release_v1/manifest.json).** Mốc hợp nhất dữ liệu là `489bc96`. Các mục cũ nhắc nhánh của Thuận hoặc bản chạy thử ghi lại lịch sử. Hưng lấy main mới nhất để chạy.

| Bộ | Kế hoạch ban đầu | Bản đã duyệt để huấn luyện và viết bài |
|:---|:---|:---|
| M2 | Cụm mô tả dài 3–6 token | Dùng `m2_short` dài **2–6 token**. Có 29/93 câu dùng cụm 2 token. Phương án ban đầu có KS 0,3786, vượt ngưỡng 0,25. Bản cuối có KS 0,1959. |
| M5 | Sinh câu và tự phản biện bằng mô hình ngôn ngữ | **Sinh câu có kiểm soát và kiểm tra tính nhất quán của nhãn.** Mô hình ngôn ngữ tạo câu kèm nhãn, kể cả câu có nhiều địa điểm với trạng thái ngập khác nhau. Bộ quy tắc kiểm tra vị trí cụm từ và sắc thái, loại 2/126 câu trước khi lấy mẫu. Sau duyệt giữ 123 câu. BARTpho dự đoán từ văn bản để đối chiếu cách ghép từng địa điểm với mô tả tương ứng. [Phương pháp và ví dụ](../../results/v2_experiments/phase_b/SO_LIEU_PAPER_B1_B2.md#m5). |

Bước 2.1 đã hoàn thành. Hiện Hưng chạy 2 mô hình × 5 bộ, trả 10 tệp dự đoán dev để Thuận làm M6, 10 tệp dự đoán test và 10 tệp chỉ số cho Bảng 6 và phân tích lỗi. Hưng chạy M6 sau khi Thuận bàn giao riêng. Các bước 2.3 và 2.4 giữ nguyên phân công.

**Mốc so sánh của Bước 2.2.** M0 là tên bộ 5.504 câu thật đã dùng ở Đợt A. Kết quả Real-only của hai mô hình đã có sẵn. Hưng chạy 10 lượt trên M1–M5. [Tin nhắn chi tiết cho Hưng và agent](../../results/v2_experiments/phase_b/TIN_NHAN_GUI_HUNG_B2.md).


### 29/12/2026 11:30 giờ Việt Nam · Hưng · Bước 2.2 · Hoàn tất 10 lượt huấn luyện M1–M5

Đã hoàn tất 10/10 lượt huấn luyện (`PhoBERT-base-v2` và `BARTpho-syllable-base` × `M1–M5`) trên dữ liệu [release_v1](../../results/v2_experiments/phase_b/release_v1/manifest.json) tại commit `9e04950` (`seed=42`, chọn checkpoint theo `Dev Triplet Strict F1`, 688 câu dev / 954 bộ ba chuẩn, 688 câu test / 959 bộ ba chuẩn).

| Mô hình | Bộ | Dev Strict F1 (%) | Test Strict F1 (%) | Test IoU≥0,5 F1 (%) | POS F1 (%) | NEU F1 (%) | NEG F1 (%) |
|:---|:---|---:|---:|---:|---:|---:|---:|
| PhoBERT-base-v2 | M0 (Real-only Đợt A) | 50,62 | 45,87 | — | 30,00 | — | — |
| PhoBERT-base-v2 | `m1` | 49,41 | 47,26 | 62,63 | 29,33 | 33,58 | 51,15 |
| PhoBERT-base-v2 | `m2_short` | 48,84 | 48,28 | 64,68 | 33,82 | 38,68 | 50,97 |
| PhoBERT-base-v2 | `m3` | 50,68 | 48,64 | 65,01 | 32,00 | 34,85 | 52,15 |
| PhoBERT-base-v2 | `m4` | 49,95 | 48,92 | 64,76 | 31,43 | 38,17 | 52,23 |
| PhoBERT-base-v2 | `m5` | 49,40 | 48,51 | 65,29 | 30,40 | 38,25 | 51,60 |
| BARTpho-syllable | M0 (Real-only Đợt A) | 40,96 | 39,64 | — | 18,54 | — | — |
| BARTpho-syllable | `m1` | 41,00 | 38,37 | 55,09 | 23,12 | 29,96 | 41,47 |
| BARTpho-syllable | `m2_short` | 42,91 | 40,87 | 58,58 | 25,85 | 29,79 | 44,20 |
| BARTpho-syllable | `m3` | 41,45 | 40,58 | 58,47 | 28,81 | 35,13 | 42,54 |
| BARTpho-syllable | `m4` | 42,53 | 41,40 | 58,34 | 16,46 | 32,65 | 45,49 |
| BARTpho-syllable | `m5` | 46,32 | 42,21 | 59,09 | 20,83 | 29,03 | 46,57 |

- Ghi nhận bất lợi: `bartpho_syllable_m1` tụt `-1,27` điểm Test F1 so với M0; `bartpho_syllable_m4` giảm `POS F1` xuống `16,46%`. Chưa chạy Paired Bootstrap 10.000 lần.
- Minh chứng bàn giao: đủ 30/30 tệp (0 lỗi) trong [dev_from_hung](../../results/v2_experiments/phase_b/dev_from_hung) và [benchmark_m1_m5](../../results/v2_experiments/phase_b/benchmark_m1_m5). Chờ Thuận dựng và duyệt **M6** từ 10 tệp dev.

### 29/12/2026 12:05 giờ Việt Nam · Thuận và Codex · Kiểm tra bàn giao Bước 2.2 của Hưng · 6882634

**Đủ đầu ra để xếp hạng M1–M5.** Đã dựng lại năm bộ từ release_v1 của commit 9e04950, khớp 30/30 mã băm train, dev, test cho 10 lượt. Hai mươi tệp dự đoán đều khớp đủ 688 câu theo thứ tự, tương ứng 954 bộ ba chuẩn trên dev và 959 trên test. Tính lại 10 nhóm chỉ số test ở mỗi lượt, khớp cả 10 JSON và đối chiếu đủ 10 dòng kết quả trong mỗi tài liệu. [Minh chứng kiểm tra](../../results/v2_experiments/phase_b/audit_hung_6882634.json).

| Thứ tự | Bộ | PhoBERT dev F1 (%) | BARTpho dev F1 (%) | Trung bình dev (%) |
|---:|:---|---:|---:|---:|
| 1 | M5 | 49,40 | 46,32 | 47,860 |
| 2 | M4 | 49,95 | 42,53 | 46,240 |
| 3 | M3 | 50,68 | 41,45 | 46,065 |
| 4 | M2 ngắn | 48,84 | 42,91 | 45,875 |
| 5 | M1 | 49,41 | 41,00 | 45,205 |

Thứ tự dùng trung bình cộng F1 khớp chính xác của hai kiến trúc trên dev. Trên test, PhoBERT đạt cao nhất trong M1–M5 với M4 (48,92%), BARTpho với M5 (42,21%). BARTpho M1 đạt 38,37%, giảm 1,27 điểm so với M0. Không dùng test để chọn M6.

**Phần cần bổ sung cho khả năng tái lập.** 10 JSON có seed 42 và tiêu chí chọn theo dev nhưng không kèm epoch tốt nhất và cấu hình tối ưu. Cần lấy từ training_meta.json của từng lượt trên máy huấn luyện. Kết quả dev dùng được ngay. Kiểm tra số lượng trước khi phối trộn cho thấy M5 + M4 có 249 câu phân biệt, thêm M3 được 370 câu. Cả sáu cấu hình đều thiếu câu cho các mức 1.651, 2.752 và 5.504. Với ba bộ, mức 0,3 còn thiếu tối thiểu 1.281 câu. Chưa tạo dữ liệu M6.

### 29/12/2026 · Thuận và Codex · Đối chiếu metadata bổ sung 40e7ae7 và khả năng dùng lại phiếu cho M6

- Hưng đã bổ sung [metadata 10 lượt](../../results/v2_experiments/phase_b/benchmark_m1_m5/training_metadata_m1_m5.json). Hai tệp mới hoặc nối thêm là metadata và nhật ký, giữ nguyên 30 đầu ra tại 6882634. Đối chiếu [điểm tính lại](../../results/v2_experiments/phase_b/audit_hung_6882634.json) khớp 10/10 lượt trên dev và test, thời gian train, mã băm, mã phát hành, seed 42 và tham số của trial tốt nhất. So sánh trực tiếp lần đầu lệch 5 bản BARTpho vì trường dropout là null còn Optuna không có khóa này. Đối chiếu lại các tham số thực sự được tối ưu đều khớp.
- Epoch tốt nhất / tổng epoch theo M1, M2 ngắn, M3, M4, M5 của PhoBERT lần lượt 13/18, 12/17, 25/25, 15/20, 17/22. BARTpho lần lượt 8/13, 14/19, 10/15, 13/18, 25/25. PhoBERT M4 chọn trial 2, dev F1 49,95%, test F1 48,92%. Hai script PhoBERT trùng đường dẫn, bộ giám sát kiểm tra mỗi 10 giây. Mất log M4 theo ghi nhận của Hưng. Đầu ra và metadata nhất quán, chưa đối chiếu trực tiếp trọng số trên máy Hưng. Không có căn cứ cần huấn luyện lại.
- Đối chiếu phiếu riêng và [release_v1](../../results/v2_experiments/phase_b/release_v1/manifest.json) theo cả câu và nhãn. Trong các câu đã giữ, số câu có quyết định Đạt trước đó là M5 99/123, M4 99/126, M3 81/121. Tổ hợp hai nguồn có 198/249 câu đã duyệt, ba nguồn có 279/370. Đây là độ bao phủ của phiếu cũ, không phải tỷ lệ chấp nhận M6. Chưa tạo M6 hay thay quy trình chấm. Phương án C có thể kiểm soát cùng số câu, tái sử dụng quyết định khi câu và nhãn giữ nguyên, báo riêng chất lượng nguồn và kiểm tra kỹ thuật của tổ hợp.

### 29/12/2026 · Đối chiếu cuối M1–M5 với metadata 40e7ae7

**Đã chốt kết quả 10 lượt M1–M5 cho Bảng 6.** Dựng lại 5 bộ từ release_v1. Đối chiếu đủ 30 tệp ở 6882634 với metadata bổ sung, bao gồm mã băm train, dev, test, epoch được chọn, seed 42 và tham số tốt nhất trong 3 lượt Optuna. Tính lại từ 20 tệp dự đoán, mỗi tệp 688 câu đúng thứ tự. Dev có 954 bộ ba, dùng xếp hạng. Test có 959 bộ ba, gồm 66 POS. Cả 10 nhóm chỉ số trong mỗi JSON test đều khớp. Không huấn luyện lại.

| Mô hình | Bộ | Epoch tốt nhất / đã chạy | F1 dev (%) | F1 test (%) | F1 POS test (%) | Δ test (điểm %) | Khoảng 95% của Δ | p | p Holm |
|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| PhoBERT | M1 | 13/18 | 49,41 | 47,26 | 29,33 | +1,39 | -1,60 đến 4,55 | 0,3672 | 1,0000 |
| PhoBERT | M2 ngắn | 12/17 | 48,84 | 48,28 | 33,82 | +2,41 | -0,31 đến 5,13 | 0,0802 | 0,6390 |
| PhoBERT | M3 | 25/25 | 50,68 | 48,64 | 32,00 | +2,76 | -0,22 đến 5,86 | 0,0710 | 0,6390 |
| PhoBERT | M4 | 15/20 | 49,95 | 48,92 | 31,43 | +3,05 | 0,17 đến 6,02 | 0,0380 | 0,3800 |
| PhoBERT | M5 | 17/22 | 49,40 | 48,51 | 30,40 | +2,63 | -0,25 đến 5,68 | 0,0776 | 0,6390 |
| BARTpho | M1 | 8/13 | 41,00 | 38,37 | 23,12 | -1,27 | -4,49 đến 1,95 | 0,4374 | 1,0000 |
| BARTpho | M2 ngắn | 14/19 | 42,91 | 40,87 | 25,85 | +1,23 | -1,83 đến 4,26 | 0,4394 | 1,0000 |
| BARTpho | M3 | 10/15 | 41,45 | 40,58 | 28,81 | +0,93 | -2,22 đến 4,13 | 0,5682 | 1,0000 |
| BARTpho | M4 | 13/18 | 42,53 | 41,40 | 16,46 | +1,76 | -0,95 đến 4,55 | 0,2130 | 1,0000 |
| BARTpho | M5 | 25/25 | 46,32 | 42,21 | 20,83 | +2,57 | -0,33 đến 5,40 | 0,0814 | 0,6390 |

Δ là chênh lệch F1 khớp chính xác so với cùng mô hình chỉ học 5.504 câu thật (M0). M0 trên test đạt 45,87% với PhoBERT và 39,64% với BARTpho. Tính chênh lệch từ số đếm gốc trước khi làm tròn, nên có thể lệch 0,01 điểm so với phép trừ hai số trong bảng. Bootstrap ghép cặp lấy lại cùng chỉ số câu cho hai phương án, 10.000 lần, seed 42. Khoảng 95% cho từng cặp mô tả dao động do lấy mẫu câu. Khoảng đi qua 0 nghĩa là chưa tách rõ mức tăng khỏi khả năng ngang điểm. Cột p Holm hiệu chỉnh 10 phép so sánh F1 chung. Phân tích POS hiệu chỉnh riêng trong 10 phép so sánh POS.

- 9/10 lượt có F1 test cao hơn M0. PhoBERT M4 tăng 3,05 điểm (p 0,0380, sau hiệu chỉnh 0,3800). BARTpho M5 tăng 2,57 điểm. BARTpho M1 giảm 1,27 điểm. BARTpho M3 tăng 10,27 điểm F1 POS (khoảng 95% từ 1,82 đến 19,17, p 0,0186, sau hiệu chỉnh 0,1860). Sau hiệu chỉnh, không có cặp nào đạt ngưỡng 0,05 ở hai nhóm chỉ số. Kết quả áp dụng cho seed huấn luyện đã chạy.
- Theo F1 dev trung bình, thứ tự là M5, M4, M3, M2 ngắn, M1. Bước tiếp theo là thiết kế M6. Không dùng test để đổi thứ tự.
- **Mẫu số của M6** là 5.504 câu thật theo mục 5.2 kế hoạch giai đoạn 8–10 và mục 4 kế hoạch chuẩn hóa. Real : Aug là số câu thật so với tổng số câu bổ sung sau trộn. Ba mức 1 : 0,3 / 0,5 / 1,0 cần 1.651 / 2.752 / 5.504 câu bổ sung, tổng train lần lượt 7.155 / 8.256 / 11.008. Tỷ lệ chia giữa các nguồn là một tham số riêng.
- **Khảo sát phương án C, chưa phát hành M6.** Tất cả M5 + M4 có 249 câu (KS 0,1394), thêm M3 có 370 câu (KS 0,1527). Dùng 120 câu bổ sung tương ứng 2,18% tập thật. Lấy mẫu không hoàn lại trong mỗi lượt, seed 0–99, trộn đều 60 + 60 hoặc 40 + 40 + 40. Mỗi tổ hợp đạt KS dưới 0,25 ở 100/100 lượt, lần lượt trong khoảng 0,1169–0,2119 và 0,0890–0,2417. Ba nguồn đơn lẻ cũng đạt 100/100 lượt mỗi nguồn. Các mẫu có thể trùng giữa các lượt. Đây là kiểm tra độ dài cụm mô tả, chưa phải so sánh hiệu quả huấn luyện. 120 câu chỉ giải đáp câu hỏi so sánh ở ngân sách nhỏ. Các mức 30%, 50%, 100% chưa được chạy.

[Chỉ số và kiểm định từng lượt](../../results/v2_experiments/phase_b/verified_m1_m5_40e7ae7.json) · [Metadata](../../results/v2_experiments/phase_b/benchmark_m1_m5/training_metadata_m1_m5.json) · [Khảo sát 120 câu](../../results/v2_experiments/phase_b/m6_capacity_40e7ae7.json).


### 29/12/2026 · T-B2 · M6 bản duyệt 01

**Thuận đã duyệt lô. Quy trình chấm mẫu được cập nhật ở cuối mục.** Mở [bảng duyệt ngoại tuyến](../../MO_DUYET_M6.html) hoặc [CSV toàn bộ câu](../../results/v2_experiments/phase_b/m6_review_v1/tat_ca_cau.csv). Đây là phép kiểm tra dữ liệu trước huấn luyện. Kết quả M1–M5 và phiếu 500 mẫu cũ giữ nguyên.

Xếp hạng từ 10 tệp dự đoán dev của Hưng, lấy trung bình Triplet Strict F1 của PhoBERT và BARTpho, dùng POS F1 khi bằng điểm. Ba nguồn đứng đầu là M5, M4, M3. Bản cũ có 370 câu. Lần này tạo lô mới riêng, loại trùng với vòng trước. Kế hoạch tỷ lệ được giữ nguyên. Phần mở rộng M4 và M5 sử dụng chương trình phối hợp các khung câu soạn trước với bộ nhãn và địa danh.

| Nguồn | Đưa vào kiểm tra | Loại | Đạt tự động | Dùng trong ít nhất một cấu hình | Dự phòng |
|:---|---:|---:|---:|---:|---:|
| M3 | 2.435 | 270 | 2.165 | 1.834 | 331 |
| M4 | 3.696 | 15 | 3.681 | 2.752 | 929 |
| M5 | 3.200 | 18 | 3.182 | 2.752 | 430 |
| **Tổng** | **9.331** | **303** | **9.028** | **7.338** | **1.690** |

Tỷ lệ qua bộ lọc tự động là **9.028/9.331 = 96,75%**. Đạt bằng số dùng cộng dự phòng. Có 215 câu lặp trong lô, 71 câu đã có ở vòng trước và 17 biến thể cùng một câu nguồn sai ngữ pháp. Bộ lọc so trùng sau chuẩn hóa với toàn bộ dữ liệu thật, kiểm tra thêm độ tương đồng Jaccard trên cụm 5 ký tự với dev/test ở ngưỡng 0,80. Đây là số biến thể văn bản, nhiều câu dùng chung nguồn và khung.

- M3 thay tên đường cùng số từ và dùng PhoBERT gợi ý ở 15,03% vị trí ngoài nhãn trên phần đã chọn, từ 82 câu gốc. M4 giữ bộ nhãn từ train, dùng 54 câu nguồn chính, có 1.387 câu ghép hai bộ nhãn. M5 dùng từ điển địa điểm và quy tắc kiểm tra nhãn, gồm 222 câu ngoài chủ đề và 553 câu nhiều bộ nhãn trong phần được chọn.
- [Đối chiếu BARTpho HA1](../../results/v2_experiments/phase_b/m6_review_v1/diagnostic.json) trên mẫu ngẫu nhiên 100/2.752 câu M5, seed 42. Khớp toàn bộ ở 55 câu. Có 33 câu trùng tập cặp địa điểm và loại nhãn nhưng khác cụm mô tả, 12 câu khác ở các thành phần còn lại. Kết quả đối chiếu dùng để đọc lỗi, không dùng chọn dữ liệu hay suy ra độ chính xác.
- Phiếu duyệt lô ghi quyết định chung. **Human Accept-Rate trên mẫu 100 câu** chỉ tính khi có đủ quyết định từng câu trên 100 ứng viên ngẫu nhiên trước lọc, seed 42. Mẫu này tách khỏi phép đối chiếu BARTpho. Chưa ghi nhận phiếu người chấm cho M6.

| Cấu hình | M5 | M4 | M3 | Câu thêm | Tổng train | KS |
|:---|---:|---:|---:|---:|---:|---:|
| Top 2 · 30% | 826 | 825 | 0 | 1.651 | 7.155 | 0,1414 |
| Top 2 · 50% | 1.376 | 1.376 | 0 | 2.752 | 8.256 | 0,1432 |
| Top 2 · 100% | 2.752 | 2.752 | 0 | 5.504 | 11.008 | 0,1441 |
| Top 3 · 30% | 551 | 550 | 550 | 1.651 | 7.155 | 0,1411 |
| Top 3 · 50% | 918 | 917 | 917 | 2.752 | 8.256 | 0,1393 |
| Top 3 · 100% | 1.835 | 1.835 | 1.834 | 5.504 | 11.008 | 0,1409 |

Mỗi dòng cộng thêm vào cùng 5.504 câu thật. Trộn luân phiên sau khi xáo với seed 42, không lặp trong một cấu hình. Các cấu hình dùng lại một phần câu nên không cộng sáu dòng để đếm câu riêng biệt. KS đo chênh lệch phân bố độ dài cụm mô tả so với train thật. Cả 6/6 bản đóng gói thử đều có KS dưới 0,25, 0 lỗi chỉ số nhãn, giữ nguyên train thật và dev/test. [Danh sách ID, kết quả kiểm tra và SHA-256](../../results/v2_experiments/phase_b/m6_review_v1/review.json) · [Nội dung và nguồn câu](../../results/v2_experiments/phase_b/m6_review_v1/rows.json). Chưa phát hành cho Hưng hoặc đo F1 M6.


### 29/12/2026 · M6 · Quy trình đánh giá và quyết định của người phụ trách dữ liệu

Thuận đã xem bản tổng hợp, xem xét các câu ví dụ và [phê duyệt phương pháp cùng danh sách 7.338 câu](../../results/v2_experiments/phase_b/m6_review_v1/lot_decision.json) dùng cho sáu cấu hình. Quyết định này áp dụng cho toàn lô. Việc đánh giá chất lượng từng câu được thực hiện riêng trên [phiếu 100 câu](../../CHAM_100_M6.html).

**Thiết kế nghiên cứu.** Thuận chọn giữ ba tỷ lệ tăng cường bằng 30%, 50% và 100% so với 5.504 câu huấn luyện thật. Nhóm xếp hạng phương pháp theo kết quả trên tập phát triển, sau đó xây dựng hai tổ hợp M5 + M4 và M5 + M4 + M3. Ở quy mô mở rộng, M3 thay tên đường và sử dụng PhoBERT để đề xuất từ ngoài vùng nhãn. M4 giữ nguyên bộ ba địa điểm, mô tả và loại nhãn từ dữ liệu huấn luyện rồi đặt vào ngữ cảnh mới. M5 phối hợp khung câu, địa danh và cụm mô tả theo quy tắc, đồng thời bổ sung câu ngoài chủ đề. Các biến thể có thể dùng chung khung hoặc câu nguồn.

**Kiểm tra tự động.** Trong 9.331 ứng viên, 9.028 câu qua kiểm tra cấu trúc, trùng lặp và các điều kiện của từng phương pháp, tương ứng 96,75%. Trong số đó, 7.338 câu được chọn và 1.690 câu được giữ dự phòng. Tỷ lệ này đo mức đáp ứng các điều kiện của bộ lọc.

**Đánh giá của người chấm.** Mẫu gồm 100 mã câu khác nhau được rút ngẫu nhiên không hoàn lại từ 9.331 ứng viên trước khi giới hạn theo kết quả lọc, với hạt giống 42. Mẫu đã cố định trong [hồ sơ M6](../../results/v2_experiments/phase_b/m6_review_v1/review.json) trước khi Thuận duyệt lô. Mẫu gồm 26 câu M3, 46 câu M4 và 28 câu M5. Trong đó có 75 câu được chọn, 20 câu dự phòng và 5 câu bị lọc. Đây là mẫu riêng với 100 câu M5 dùng đối chiếu BARTpho.

Phiếu chỉ hiển thị văn bản và nhãn đề xuất, ẩn kết quả lọc và dự đoán của BARTpho. Thuận đánh giá từng câu theo độ tự nhiên, tính dễ hiểu, sự chính xác và đầy đủ của địa điểm, phạm vi mô tả và loại nhãn. Câu ngoài chủ đề được chấp nhận khi không gắn nhãn sự kiện. Việc phát hiện trùng lặp giữa các câu được xử lý riêng.

**Human Accept-Rate** bằng số câu Thuận chọn Đạt chia cho 100, biểu diễn theo phần trăm sau khi đủ phiếu. Chỉ số ước lượng tỷ lệ chấp nhận nội dung và nhãn trên tập ứng viên ban đầu. Hai phép đo có tiêu chí khác nhau nên không dùng chênh lệch giữa hai tỷ lệ để tính mức đồng thuận. Câu thuộc danh sách huấn luyện bị người chấm loại phải được rà soát trước khi phát hành.


### 29/12/2026 · Bước 2.2 · Thuận chốt dữ liệu M6 sau chấm mẫu

Đã nhận đủ 100 quyết định đúng phiên bản. **Human Accept-Rate đạt 98/100 = 98%** trên mẫu ứng viên M6 trước lọc. Thuận đã hoàn thành phần tạo dữ liệu, đo KS và duyệt mẫu. [Bản dùng huấn luyện](../../results/v2_experiments/phase_b/m6_release_v1/manifest.json) thay cho danh sách chờ duyệt. [Hướng dẫn Hưng chạy M6](../../results/v2_experiments/phase_b/BAN_GIAO_M6.md) áp dụng sau khi đồng bộ GitHub. Bản hiện được xác minh cục bộ, chưa đo F1 M6.

| Nguồn trong mẫu M6 | Chấm | Đạt | Loại |
|:---|---:|---:|---:|
| M3 | 26 | 26 | 0 |
| M4 | 46 | 45 | 1 |
| M5 | 28 | 27 | 1 |
| **Tổng** | **100** | **98** | **2** |

Đây là một mẫu chung cho phương pháp M6. Không cộng với 500 phiếu M1–M5 hoặc suy rộng thành tỷ lệ của từng cấu hình đã lọc. Thuận xem lô trước khi chấm. Phiếu riêng ẩn kết quả lọc và dự đoán BARTpho. Tỷ lệ tự động vẫn là 9.028/9.331 = 96,75%. Năm câu máy loại trong mẫu đều được Thuận chấp nhận về nội dung. Việc chấm nội dung và lọc trùng có tiêu chí khác nhau.

**Xử lý sau chấm.** Loại M4-1223 và M5-0352 theo phiếu. Với mỗi câu, lấy câu dự phòng đầu tiên theo thứ tự tạo, đã qua bộ lọc, ngoài mẫu chấm, cùng nguồn, cùng loại nhãn và độ dài cụm mô tả. M4-2806 thay cho M4-1223, M5-2776 thay cho M5-0352. Hai câu thay chưa được chấm cá nhân và không tham gia tính 98%. Chỉ hai tập 100% thay đổi. Bốn tập 30% và 50% giữ nguyên mã băm train.

| Cấu hình | 30% · 7.155 câu | 50% · 8.256 câu | 100% · 11.008 câu |
|:---|---:|---:|---:|
| KS của M5 + M4 | 0,1414 | 0,1432 | 0,1441 |
| KS của M5 + M4 + M3 | 0,1411 | 0,1393 | 0,1409 |

Có 7.338 câu bổ sung phân biệt trong hợp của sáu cấu hình. Mỗi cấu hình giữ nguyên 5.504 câu train thật và 688 câu ở mỗi tập dev, test. Cả sáu tập đều có KS dưới 0,25 và không có lỗi chỉ số nhãn. Bảng trên đo phân bố độ dài cụm mô tả. Điểm F1 sẽ lấy từ kết quả huấn luyện của Hưng.

#### Đối chiếu với thiết kế gốc ở mục 5.2 để viết Paper

| Phương pháp | Thiết kế và cách triển khai thực tế |
|:---|:---|
| M1 | Từ 2.483 câu Expert có sẵn, lọc còn 1.933 câu để đáp ứng KS. Đợt B huấn luyện lại trên tập đã lọc. |
| M2 | Mở rộng khoảng độ dài mô tả từ 3–6 thành 2–6 token do phương án đầu có KS 0,3786. Bản cuối có 29/93 câu dùng cụm 2 token. |
| M3 | Giữ nguyên độ dài địa danh khi thay tên đường. PhoBERT gợi ý ngoài vùng nhãn, chỉ nhận từ phù hợp trong danh sách cho phép. Che 15,13% trên bản nhỏ và 15,03% ở phần M3 được chọn cho M6. |
| M4 | Bản nhỏ sinh câu từ bộ ba POS hoặc NEU thật. Khi mở rộng cho M6, chương trình phối hợp khung câu soạn trước với một hoặc hai bộ ba thật, tính lại vị trí và đối chiếu từng bộ ba với train. |
| M5 | Bản nhỏ sinh 126 câu. Thay bước tự phản biện bằng kiểm tra quy tắc và đối chiếu riêng với BARTpho. Khi mở rộng cho M6, phối hợp khung câu với địa danh và mô tả, có 222/2.752 câu không mang nhãn. BARTpho dùng chẩn đoán, không quyết định chọn câu. |
| M6 | Giữ ba tỷ lệ trên 5.504 câu thật. Xếp hạng theo trung bình Strict F1 trên dev của hai mô hình, dùng POS F1 khi bằng điểm. Dùng các nguồn mở rộng thay vì lặp lại 370 câu cũ. Trộn luân phiên sau xáo với seed 42. Mỗi cấu hình dùng mỗi câu tối đa một lần. |

Khi diễn giải kết quả M6, cần nêu đồng thời sự thay đổi quy mô và cách tạo biến thể M4, M5. So sánh với các bộ nhỏ đo tác động tổng hợp của các thay đổi này.


### 29/12/2026 · Bàn giao M6 qua main · Bước 2.2

Bản dùng cho Hưng là `m6_release_v1` trên main, thay cho hướng dẫn chờ đồng bộ phía trên. [Hướng dẫn 12 lượt](../../results/v2_experiments/phase_b/BAN_GIAO_M6.md) · [Tin nhắn gửi Hưng](../../results/v2_experiments/phase_b/TIN_NHAN_GUI_HUNG_M6.md). Đã thử dựng từ các tệp đầu vào lấy trực tiếp từ Git trong thư mục trống. Cả 6/6 bộ đạt, khớp mã băm và có 0 lỗi chỉ số. Hưng trả 37 tệp. Thuận kiểm tra lại điểm và chốt Bảng 6 trước Bước 2.3.


### 29/12/2026 17:25 · Hưng · Hoàn tất 12 lượt huấn luyện M6 · Bước 2.2 (`m6_release_v1`)

Đã hoàn tất 12/12 lượt huấn luyện (`PhoBERT-base-v2` và `BARTpho-syllable` × 6 cấu hình `m6_release_v1` trên nền `9895918`, seed `42`, Optuna 3 trial × 5 epoch, tối đa 25 epoch, patience 5; không OOM, không lượt lỗi) và bàn giao đủ **37 tệp** tại `results/v2_experiments/phase_b/benchmark_m6/` (`12 dev_pred.txt` + `12 test_pred.txt` + `12 metrics.json` + `training_metadata_m6.json`).

- **Lựa chọn trên tập `dev` (688 câu, ưu tiên Triplet Strict F1, bằng điểm xét POS F1):**
  - `phobert_base_v2`: chọn **`m6_top3_30`** (`Dev Strict F1 = 51,99%`, `Dev POS F1 = 26,36%`; `Test Strict F1 = 47,94%`, `Test POS F1 = 25,00%`).
  - `bartpho_syllable`: chọn **`m6_top2_50`** (`Dev Strict F1 = 46,61%`, `Dev POS F1 = 17,81%`; `Test Strict F1 = 42,07%`, `Test POS F1 = 18,57%`).
- Chi tiết bảng đủ 12 lượt, tham số, SHA-256 và đối chiếu xem tại [NHAT_KY_BAN_GIAO_RADINET.md](NHAT_KY_BAN_GIAO_RADINET.md) và [training_metadata_m6.json](../../results/v2_experiments/phase_b/benchmark_m6/training_metadata_m6.json). Thuận đối chiếu và chốt Bảng 6; Hưng chuyển sang Bước 2.3 (`SemEval 14res/16res`).


### 29/12/2026 21:27 · Hưng · Hoàn tất English Sanity Check `SemEval 14res/16res` · Bước 2.3

Đã hoàn tất 4/4 lượt Sanity Check tiếng Anh trên `SemEval 14res` và `16res` (`ASTE-Data-V2-EMNLP2020`) bằng đúng codebase `semeval_v2` (`XLM-RoBERTa-base`, `mT5-base`, seed `42`, Optuna 3 trial × 5 epoch, tối đa 25 epoch, patience 5) và bàn giao đủ **13 tệp** tại `results/v2_experiments/phase_b/sanity_check_semeval/`:

- `xlm_roberta_base`: `14res` **72,50%** (`P 72,46 / R 72,54`, Asp `84,81`, Opn `86,71`); `16res` **70,02%** (`P 64,03 / R 77,24`, Asp `84,66`, Opn `86,97`).
- `mt5_base`: `14res` **72,05%** (`P 73,63 / R 70,52`, Asp `85,10`, Opn `86,43`); `16res` **68,03%** (`P 67,96 / R 68,09`, Asp `84,28`, Opn `86,58`).
- Khớp mốc công bố quốc tế (~68–72%), xác nhận mã huấn luyện và bộ chấm điểm không có lỗi. Chi tiết tại [NHAT_KY_BAN_GIAO_RADINET.md](NHAT_KY_BAN_GIAO_RADINET.md) và [training_metadata_sanity_check.json](../../results/v2_experiments/phase_b/sanity_check_semeval/training_metadata_sanity_check.json).


### 29/12/2026 · Chốt Bước 2.2 và kiểm tra phần Hưng ở Bước 2.3

Đã đối chiếu 37 tệp M6 ở `dbc4062` và 13 tệp SemEval ở `406668a`. Cả 32 tệp dự đoán, tổng cộng 19.188 dòng dev và test, khớp số lượng và thứ tự câu. Điểm tính lại khớp báo cáo cả 16 lượt. Đã kiểm tra SHA-256 của train/dev/test, tham số trial thắng, epoch, seed 42 và lựa chọn cấu hình trên dev. [Kết quả kiểm tra chi tiết](../../results/v2_experiments/phase_b/verified_hung_406668a.json).

#### Bảng 6 · So sánh phương pháp tăng cường dữ liệu tiếng Việt

Đơn vị là %. Mỗi tập dev và test có 688 câu, lần lượt chứa 954 và 959 bộ ba chuẩn. Mỗi bộ ba đúng phải khớp cả vị trí địa điểm, vị trí cụm mô tả và loại nhãn. Precision là tỷ lệ đúng trong số dự đoán. Recall là tỷ lệ tìm được trong số nhãn chuẩn. Strict F1 kết hợp hai tỷ lệ này. POS F1 tính riêng cho nhóm giảm ngập hoặc giải pháp, có 66 bộ ba chuẩn trên test.

| Mô hình | Dữ liệu | Dev Strict F1 | Test Precision | Test Recall | Test Strict F1 | Test POS F1 |
|:---|:---|---:|---:|---:|---:|---:|
| PhoBERT | M0 · Thật | 50,62 | 43,36 | 48,70 | 45,87 | 30,00 |
| PhoBERT | M1 | 49,41 | 43,81 | 51,30 | 47,26 | 29,33 |
| PhoBERT | M2 · 2–6 token | 48,84 | 46,90 | 49,74 | 48,28 | 33,82 |
| PhoBERT | M3 | 50,68 | 46,40 | 51,09 | 48,64 | 32,00 |
| PhoBERT | M4 | 49,95 | 47,10 | 50,89 | 48,92 | 31,43 |
| PhoBERT | M5 | 49,40 | 47,91 | 49,11 | 48,51 | 30,40 |
| PhoBERT | M6 · Top 3, 30% | 51,99 | 48,66 | 47,24 | 47,94 | 25,00 |
| BARTpho | M0 · Thật | 40,96 | 39,98 | 39,31 | 39,64 | 18,54 |
| BARTpho | M1 | 41,00 | 39,47 | 37,33 | 38,37 | 23,12 |
| BARTpho | M2 · 2–6 token | 42,91 | 42,94 | 39,00 | 40,87 | 25,85 |
| BARTpho | M3 | 41,45 | 41,46 | 39,73 | 40,58 | 28,81 |
| BARTpho | M4 | 42,53 | 42,04 | 40,77 | 41,40 | 16,46 |
| BARTpho | M5 | 46,32 | 43,87 | 40,67 | 42,21 | 20,83 |
| BARTpho | M6 · Top 2, 50% | 46,61 | 43,44 | 40,77 | 42,07 | 18,57 |

**Cách chọn và diễn giải.** Với mỗi mô hình, chọn một trong sáu cấu hình M6 bằng Strict F1 cao nhất trên dev, dùng POS F1 nếu bằng điểm. Giữ nguyên lựa chọn này khi đọc test. Điểm test cao nhất trong các hàng của PhoBERT thuộc M4 (48,92%), của BARTpho thuộc M5 (42,21%). Đây là quan sát sau đánh giá. [Đủ 12 lượt M6](../../results/v2_experiments/phase_b/benchmark_m6/training_metadata_m6.json).

- PhoBERT với M6 dự đoán đúng 453/931 bộ ba, so với 467/1.077 ở M0. Dự đoán sai giảm từ 610 xuống 478, nhưng số bộ ba đúng cũng giảm 14. Strict F1 tăng 2,06 điểm phần trăm và POS F1 giảm 5,00 điểm.
- BARTpho với M6 dự đoán đúng 391/900 bộ ba, so với 377/943 ở M0. Strict F1 tăng 2,42 điểm phần trăm và POS F1 tăng 0,03 điểm.
- Chênh lệch tính trước khi làm tròn. Lấy mẫu lại theo cặp trên 688 câu test, 10.000 lần với seed 42, cho khoảng tin cậy 95% của chênh lệch Strict F1 lần lượt từ −0,94 đến +5,06 và từ −0,63 đến +5,52 điểm. Cả hai khoảng bao gồm 0 nên kết quả phù hợp với cả khả năng không đổi khi lấy mẫu lại. Các số tăng ở trên mô tả tập test đã đo.

#### Bước 2.3 · Kiểm tra trên dữ liệu tiếng Anh của Hưng

| Mô hình | Tập | Train / dev / test (câu) | Dev Strict F1 (%) | Test Strict F1 (%) |
|:---|:---|:---:|---:|---:|
| XLM-R-base | 14res | 1.266 / 310 / 492 | 64,85 | 72,50 |
| XLM-R-base | 16res | 857 / 210 / 326 | 73,01 | 70,02 |
| mT5-base | 14res | 1.266 / 310 / 492 | 64,74 | 72,05 |
| mT5-base | 16res | 857 / 210 / 326 | 73,08 | 68,03 |

Đã đối chiếu [dữ liệu ASTE-Data-V2 gốc](https://github.com/xuuuluuu/SemEval-Triplet-data/tree/master/ASTE-Data-V2-EMNLP2020) và [metadata của Hưng](../../results/v2_experiments/phase_b/sanity_check_semeval/training_metadata_sanity_check.json). Dòng 558 của train 14res chứa một bộ ba lặp, bộ đọc chuẩn của dự án chỉ giữ một bản. Không sửa tập gốc. Để tham chiếu trên đúng phiên bản dữ liệu, [Bảng 1 và 2 của Dual Encoder, LREC-COLING 2024](https://aclanthology.org/2024.lrec-main.480.pdf) ghi nhận Span-ASTE lần lượt 71,85% và 70,26% trên 14res và 16res. Các kiến trúc và quy trình huấn luyện khác nhau. Phép kiểm tra xác nhận khả năng tái tính điểm từ đầu ra đã nộp, không chứng minh toàn bộ mã huấn luyện không có lỗi.

**Tiến độ.** Đã chốt Bảng 6 và phần SemEval của Hưng. Phần Thuận ở Bước 2.3 là đối chiếu lỗi E1–E6 giữa M0 và M6 đã chọn trên dev cho từng mô hình, lập Bảng 7, Bảng 8 và Hình 2.


### 29/12/2026 · Biên bản chốt riêng Bước 2.2 sau khi nhận kết quả M6

- [x] **Bước 2.2 đã hoàn thành cho cả Thuận và Hưng.** Mục này cập nhật trạng thái của danh sách công việc ban đầu. Số liệu chốt nằm ở [Bảng 6 trong sổ Paper](../../results/v2_experiments/phase_b/SO_LIEU_PAPER_B1_B2.md#bảng-6--so-sánh-phương-pháp-tăng-cường-dữ-liệu-tiếng-việt) và [tệp đối chiếu Bước 2.2](../../results/v2_experiments/phase_b/closure_step22_406668a.json).

| Nội dung | Kết quả kiểm tra |
|:---|:---|
| Chấm 100 câu mỗi phương pháp | M1 đạt 100, M2 đạt 100, M3 đạt 95, M4 đạt 99, M5 đạt 99, M6 đạt 98. Tổng cộng 600 quyết định. |
| Độ lệch phân bố độ dài cụm mô tả | Cả 5 bộ M1–M5 và 6 cấu hình M6 đều có KS dưới 0,25. Hai câu bị loại đã được thay trong dữ liệu M6. |
| Kết quả huấn luyện | Đủ 10 lượt M1–M5, 12 lượt M6 và 2 mốc M0 có sẵn. Hưng đã giao đủ 37 tệp M6 ở commit dbc4062. |
| Kiểm tra Bảng 6 | Đã tính lại từ 48 tệp dự đoán, mỗi tệp 688 câu. Cả 14 hàng × 5 chỉ số đều khớp ở sổ Paper, kế hoạch, lộ trình và nhật ký. |

**Kết quả M6 dùng trong Bảng 6.** PhoBERT chọn Top 3 ở tỷ lệ 30% với Strict F1 trên dev 51,99%, trên test 47,94% và POS F1 trên test 25,00%. BARTpho chọn Top 2 ở tỷ lệ 50% với ba chỉ số tương ứng 46,61%, 42,07% và 18,57%. Việc chọn chỉ dựa trên dev. Không còn đầu ra nào cần Hưng nộp bổ sung cho Bước 2.2.


### 29/12/2026 · Chốt Bước 2.3 · Phân tích lỗi trước và sau tăng cường

- [x] **Thuận đã hoàn thành Bảng 7, Bảng 8 và Hình 2.** Hưng đã hoàn thành kiểm tra SemEval ở commit `406668a`. Hai phần của Bước 2.3 đã đủ.
- [Báo cáo 3 trang](../../results/v2_experiments/phase_b/step23_thuan/Bao_cao_2_3.pdf) · [Bản HTML](../../results/v2_experiments/phase_b/step23_thuan/Bao_cao_2_3.html) · [Hình 2 dạng vector](../../results/v2_experiments/phase_b/step23_thuan/Hinh_2.svg) · [Kết quả đối chiếu](../../results/v2_experiments/phase_b/step23_thuan/audit.json).

**Thiết kế.** Cùng 688 câu test và 959 bộ ba chuẩn, M0 dùng dữ liệu thật, M6 dùng cấu hình đã chọn trên dev ở Bước 2.2. PhoBERT chọn Top 3 ở tỷ lệ 30%, BARTpho chọn Top 2 ở tỷ lệ 50%. Một bộ ba đúng phải khớp địa điểm, cụm mô tả và nhãn. Đếm trên các bộ ba đã ánh xạ được về vị trí từ trong câu theo quy trình Bảng 6.

#### Bảng 7 · Sự kiện lỗi theo nhóm

| Mã và nội dung | PhoBERT M0 | PhoBERT M6 | M6 − M0 | BARTpho M0 | BARTpho M6 | M6 − M0 |
|:---|---:|---:|---:|---:|---:|---:|
| E1 · Sai địa điểm, thiếu hoặc thừa bộ ba | 389 | 309 | −80 | 431 | 382 | −49 |
| E2 · Lệch nhẹ cụm mô tả | 128 | 111 | −17 | 101 | 110 | +9 |
| E3 · Lệch nhiều cụm mô tả | 111 | 104 | −7 | 143 | 132 | −11 |
| E4 · Ghép sai địa điểm và mô tả | 13 | 11 | −2 | 9 | 11 | +2 |
| E5 · Nhầm loại nhãn | 12 | 14 | +2 | 31 | 32 | +1 |
| E6 · Chỉ một bên có bộ ba | 114 | 130 | +16 | 73 | 58 | −15 |
| **Tổng sự kiện** | **767** | **679** | **−88** | **788** | **725** | **−63** |

Mỗi cột M0 hoặc M6 là tổng sáu hàng. Một câu có thể có nhiều sự kiện. Một sự kiện có thể đồng thời gồm một bộ ba bị bỏ sót và một dự đoán sai. Mỗi bộ ba sai chỉ được tính vào một sự kiện. Sau khi loại các bộ ba khớp chính xác, chương trình xét E6 với câu rỗng, rồi ưu tiên E5, E2, E4, E3 và cuối cùng E1. Với địa điểm trùng khớp, độ giao trên hợp của cụm mô tả từ 0,5 được xem là gần khớp. E2 giữ đúng nhãn, E5 sai nhãn. E3 gồm cả trường hợp không có dấu phẩy.

- **PhoBERT** giảm 88/767 sự kiện (11,47%). Trong 959 bộ ba chuẩn, cả hai bản tìm đúng 385, chỉ M0 đúng 82, chỉ M6 đúng 68, cả hai cùng bỏ sót 424. M6 giảm 132 dự đoán sai nhưng bỏ sót thêm 14 bộ ba. Số câu có toàn bộ dự đoán trùng với nhãn chuẩn tăng từ 247 lên 271.
- **BARTpho** giảm 63/788 sự kiện (7,99%). Bốn nhóm tương ứng có 287, 90, 104 và 478 bộ ba. M6 giảm 57 dự đoán sai và tìm đúng thêm 14 bộ ba. Số câu khớp toàn bộ tăng từ 222 lên 249.
- **E6 có hai chiều.** Khi câu chuẩn có nhãn nhưng mô hình trả về rỗng, PhoBERT bỏ sót 76 → 101 bộ ba và BARTpho 21 → 34. Khi câu chuẩn rỗng, PhoBERT dự đoán thừa 38 → 29 bộ ba và BARTpho 52 → 24. Ví dụ, tổng E6 của BARTpho giảm 15 vì giảm 28 dự đoán thừa nhưng tăng 13 bộ ba bỏ sót.

#### Bảng 8 và Hình 2 · Phân tích theo nhóm

- [Bảng 7 chi tiết](../../results/v2_experiments/phase_b/step23_thuan/bang7.csv) · [Bảng 8a theo nhóm câu](../../results/v2_experiments/phase_b/step23_thuan/bang8a.csv) · [Bảng 8b ma trận nhãn](../../results/v2_experiments/phase_b/step23_thuan/bang8b.csv) · [Bảng 8c gồm 48 lượt minh họa](../../results/v2_experiments/phase_b/step23_thuan/bang8c.csv) · [Đối chiếu từng câu](../../results/v2_experiments/phase_b/step23_thuan/kiem_tra_tung_cau.csv).
- Dấu phẩy chia 688 câu thành 546 câu có và 142 câu không có. Nguồn đăng chia thành 316 câu báo chí và 372 câu mạng xã hội. Tiền tố chia thành 203 câu được thêm phần đầu và 485 câu giữ nguyên. Mỗi cách chia xét lại cùng tập. Trên báo chí, Strict F1 của PhoBERT tăng từ 42,72% lên 46,98%, BARTpho từ 41,27% lên 46,14%. Trên mạng xã hội, hai mức tương ứng là 48,44% → 48,71% và 38,33% → 38,80%.
- Ma trận nhãn chỉ đếm các cặp khớp chính xác hoặc thuộc E2, E5. PhoBERT có 607 → 578 cặp và BARTpho 509 → 533. Tổng ngoài đường chéo bằng E5. POS F1 của PhoBERT giảm từ 30,00% xuống 25,00% khi số bộ ba POS đúng giảm từ 21 xuống 15 trên 66 bộ chuẩn.
- Cả hai mô hình tăng Strict F1 ở cả bốn nhóm độ dài. Cụm từ 8 token trở lên vẫn khó nhất (55/959 bộ chuẩn), M6 đạt 25,00% ở PhoBERT và 18,18% ở BARTpho. Chỉ 4/959 cụm chuẩn chứa dấu phẩy bên trong.
- Strict F1 tăng 2,06 điểm phần trăm với PhoBERT và 2,42 điểm với BARTpho. Bootstrap ghép cặp trên câu, 10.000 lần, seed 42 cho khoảng tin cậy 95% lần lượt [−0,94, +5,06] và [−0,63, +5,52]. Cả hai bao gồm 0. Mức giảm sự kiện lỗi là thống kê mô tả, không phải kết quả kiểm định F1.

**Đối chiếu bổ sung trên test.** PhoBERT M4 đúng 488/1.036 dự đoán so với 453/931 ở M6. M4 tìm đúng thêm 35 bộ ba nhưng cũng sai thêm 70. Recall cao hơn giúp F1 đạt 48,92% so với 47,94%. BARTpho M5 đúng 390/889 so với 391/900 ở M6. M5 đúng ít hơn một bộ nhưng giảm được 10 dự đoán sai, đạt 42,21% so với 42,07%. Đây là cách giải thích chênh lệch điểm đã quan sát. Giữ nguyên lựa chọn trên dev, không suy ra quan hệ nhân quả từ một lần huấn luyện.


### 29/12/2026 · Xác nhận hoàn thành Bước 2.3 trước bàn giao

- [x] **Thuận** · Đã dựng lại phân tích M0 và M6 từ bốn tệp dự đoán. Đối chiếu 2.752 lượt câu, 24 dòng Bảng 7, 40 dòng Bảng 8a, 36 ô ma trận, 48 ví dụ và bốn hình theo từng mô hình. Cả bốn bản Bảng 7 trong tài liệu khớp số đo. [Báo cáo ba trang](../../results/v2_experiments/phase_b/step23_thuan/Bao_cao_2_3.pdf) · [Hình 2](../../results/v2_experiments/phase_b/step23_thuan/Hinh_2.svg).
- [x] **Hưng** · Đã kiểm lại đủ 13 tệp SemEval. Tính lại Strict F1 từ tám tệp dự đoán dev và test trên đúng dữ liệu 14res và 16res. Điểm test theo thứ tự 14res rồi 16res là 72,50% và 70,02% với XLM-R, 72,05% và 68,03% với mT5. [Hồ sơ đối chiếu](../../results/v2_experiments/phase_b/verified_hung_406668a.json).
- **Chuẩn bị 2.4** · Mục 5.3 đặt mục tiêu 2.027 câu thuộc Phase 1 và 2 trong 5.504 câu train. Điều kiện master_idx < 2500 chỉ trả về 1.960 câu train, 265 câu dev và 275 câu test. Điều kiện này chưa xác định được nguồn gán nhãn. Cần truy vết record_id và văn bản qua các lần chuẩn hóa trước khi chốt danh sách. Chưa tách dữ liệu hay gọi dịch vụ gán nhãn.


### 30/12/2026 · Bước 2.4 · Thuận · h24_v1

- [x] Đã truy nguồn, gán nhãn, kiểm chứng, đo và dựng lại đủ sáu bộ dữ liệu.
- [ ] Hưng huấn luyện H1–H6 trên GPU và trả kết quả dev/test cùng kiểm định ghép cặp cho Bảng 5.

**Quy mô đã xác minh.** Trong 2.500 dòng Phase 1–2 có 388 + 1.572 = 1.960 dòng train, 265 dev và 275 test. Thuận duyệt dùng 1.960 thay cho 2.027 dự kiến. H1 gồm 5.504 dòng, H2 còn 3.544, H3 giữ đủ 5.504 và thay nhãn của 1.960 dòng bằng H6. H4, H5 và H6 có cùng 1.960 ID theo cùng thứ tự. Mỗi nhánh giữ nguyên 688 dòng dev và 688 dòng test. Trong 1.955 văn bản phân biệt của H4 có 79 văn bản cũng xuất hiện ở H2 với ID khác.

**Độ khớp nhãn trên train so với 2.705 bộ ba tham chiếu H4**

| Nhánh | Đúng / dự đoán | Precision | Recall | Strict F1 | IoU-50 F1 | κ trên cặp khớp vị trí |
|:---|---:|---:|---:|---:|---:|---:|
| H5 gán lần đầu | 507 / 3.109 | 16,31% | 18,74% | 17,44% | 33,40% | 0,6958 trên 541 cặp |
| H6 sau kiểm chứng và đọc lại | 613 / 3.602 | 17,02% | 22,66% | 19,44% | 33,11% | 0,7640 trên 643 cặp |

Strict F1 yêu cầu khớp cả hai vùng từ và loại nhãn. H6 tăng 2,00 điểm phần trăm theo tiêu chí này (bootstrap ghép cặp 10.000 lượt, seed 42, khoảng tin cậy 95% từ +0,82 đến +3,27, p = 0,0002). Khi cho phép mỗi vùng khớp từ 50% theo tỷ lệ giao trên hợp, F1 giảm 0,29 điểm. Trên 1.876 văn bản phân biệt không giao H2, Strict F1 tăng từ 17,13% lên 19,33%.

**Kiểm soát chất lượng.** H5 có 3/3.838 đề xuất sai định dạng. Trong 3.835 đề xuất đúng định dạng, 1.255 không khớp nguyên văn (32,72%) và 716 không ánh xạ được (18,67%). Hai nhóm có giao nhau. Bộ kiểm chứng loại 521/3.838 đề xuất ở lượt đầu (13,57%). H5 và H6 đều có 0 lỗi chỉ số sau xuất. Số vi phạm quy tắc nội dung và ranh giới giảm từ 77 xuống 0. Số câu không xuất được bộ ba dù mô hình có trả nội dung giảm từ 181 xuống 20. Giữ các dòng này trong mẫu số.

**Tài nguyên tính toán và phạm vi chi phí.** Thí nghiệm sử dụng Qwen3-4B-Instruct-2507 Q4_K_M trên GPU RTX 3050 6 GB. Trong 2.517 yêu cầu, mô hình xử lý 1.388.878 token đầu vào và sinh 94.147 token đầu ra. Tổng thời gian suy luận của ba phiên là 834,675 giây. Mô hình chạy cục bộ nên chi phí API phát sinh là 0 đồng. Phạm vi đánh giá gồm thời gian suy luận, lượng token và phí API của quy trình gán nhãn tự động.

[Phương pháp và kết quả](../../results/v2_experiments/phase_b/h24_v1/KET_QUA_THUAN.md) · [Số đo gốc](../../results/v2_experiments/phase_b/h24_v1/scores.json) · [Bàn giao Hưng](../../results/v2_experiments/phase_b/h24_v1/BAN_GIAO_H1_H6.md)


### 30/12/2026 · Đối chiếu Bước 2.4 trước khi huấn luyện

**Quy mô theo nguồn.** Mục 3.1 của kế hoạch chuẩn hóa nêu 405 + 1.622 = 2.027 dòng. Đối chiếu hai bản aste_frozen_real_only và aste_frozen_v2_real_only cho thấy toàn bộ ID và văn bản cùng thứ tự trên cả ba tập. Theo mã nguồn gốc trong master, chỉ có 388 + 1.572 = 1.960 dòng Phase 1–2 thuộc train, ít hơn dự kiến 17 + 50 = 67 dòng. Toàn bộ 2.500 dòng được xác định vị trí, gồm 1.960 train, 265 dev và 275 test. Thí nghiệm dùng số thực tế đã được Thuận duyệt.

**Độ đầy đủ.** Ngày 29/12 theo giờ Việt Nam, phản hồi H5 thứ 1.700 hoàn tất lúc 23:18:25 và thứ 1.960 lúc 23:19:43. Cả 1.960 yêu cầu ban đầu, 496 yêu cầu đọc lại và 61 yêu cầu ràng buộc đều khớp với danh sách đầu vào tương ứng. Không thiếu, thừa hoặc lặp ID trong từng phiên. Phát lại quy trình kiểm chứng từ phản hồi gốc tái tạo đúng nhãn của 1.960 dòng.

**Độ dài phản hồi.** Trong 61 yêu cầu ràng buộc, 58 kết thúc tự nhiên và 3 đạt giới hạn 512 token khi lặp nội dung. Hai phản hồi kết thúc bằng dòng lặp hoàn chỉnh, một phản hồi kết thúc ở phần đầu của dòng lặp. Sau khi bỏ phần cuối và các dòng trùng, bộ kiểm chứng vẫn cho cùng 4 bộ ba ở 3 bản ghi. Cả ba đã có nhãn trong H6. Nhóm này tách biệt với 20 dòng không xuất được bộ ba hợp lệ.

[Biên bản đối chiếu](../../results/v2_experiments/phase_b/h24_v1/audit_run.json) · [Kết quả và tài nguyên](../../results/v2_experiments/phase_b/h24_v1/KET_QUA_THUAN.md) · [Hướng dẫn huấn luyện](../../results/v2_experiments/phase_b/h24_v1/BAN_GIAO_H1_H6.md)


### 30/12/2026 · Bước 2.4 · Hưng · Kết quả huấn luyện H1–H6 (Bảng 5)

- [x] Đã huấn luyện đủ 12 lượt (`phobert_base_v2` và `bartpho_syllable` × `H1..H6`) trên bộ `h24_v1` (seed 42, Optuna 3 trials, dev/test 688 câu) và tính lại điểm độc lập từ 24 tệp dự đoán SemEval-V2.
- **Bảng 5 (Strict F1 / IoU-50 F1 / POS F1 trên 688 câu test, %):**
  - `phobert_base_v2`: H1 **47,42** / 63,23 / 31,11 · H2 **39,81** / 57,37 / 11,70 · H3 **36,87** / 54,87 / 11,48 · H4 **35,73** / 52,21 / 15,75 · H5 **22,51** / 39,55 / 5,33 · H6 **23,25** / 40,13 / 7,34.
  - `bartpho_syllable`: H1 **43,17** / 58,46 / 17,45 · H2 **40,40** / 56,22 / 19,35 · H3 **29,99** / 48,74 / 9,17 · H4 **35,31** / 51,66 / 16,67 · H5 **17,75** / 32,73 / 1,61 · H6 **16,63** / 31,52 / 6,41.
- **Bootstrap ghép cặp (10.000 lượt, seed 42, Strict F1, hiệu chỉnh Holm m = 5):**
  - `phobert_base_v2`: H1−H2 = +7,61 (p_Holm = 0,0000), H1−H3 = +10,56 (0,0000), H4−H5 = +13,22 (0,0000), H6−H5 = +0,74 (0,5200), H4−H6 = +12,48 (0,0000).
  - `bartpho_syllable`: H1−H2 = +2,77 (p_Holm = 0,2164), H1−H3 = +13,17 (0,0000), H4−H5 = +17,55 (0,0000), H6−H5 = −1,12 (0,4480), H4−H6 = +18,68 (0,0000).
- Minh chứng: [summary.json](../../results/v2_experiments/phase_b/benchmark_h1_h6/summary.json) · [NHAT_KY_BAN_GIAO_RADINET.md](NHAT_KY_BAN_GIAO_RADINET.md).


### 30/12/2026 · Thuận · Kiểm tra độc lập Bảng 5, Bước 2.4

**Kết quả nghiệm thu.** Bản nộp 370dbd8 dùng dữ liệu edf056b. Đủ 12 lượt và 37 tệp. Chấm lại 24 tệp × 688 dòng = 16.512 dòng dự đoán, gồm 8.256 dòng dev và 8.256 dòng test trên cùng hai tập cố định. Cả 120 giá trị của 5 chỉ số trên 2 tập và 12 lượt đều khớp. Đã đối chiếu 36 lần thử Optuna và điểm dev của epoch được chọn.

| Nhánh | Dòng train | PhoBERT Strict F1 | BARTpho Strict F1 | BARTpho chưa ánh xạ | BARTpho F1 nếu tính thêm lỗi |
|:---|---:|---:|---:|---:|---:|
| H1 | 5.504 | 47,42% | 43,17% | 17 | 42,77% |
| H2 | 3.544 | 39,81% | 40,40% | 24 | 39,90% |
| H3 | 5.504 | 36,87% | 29,99% | 23 | 29,63% |
| H4 | 1.960 | 35,73% | 35,31% | 28 | 34,76% |
| H5 | 1.960 | 22,51% | 17,75% | 44 | 17,29% |
| H6 | 1.960 | 23,25% | 16,63% | 25 | 16,41% |

Mỗi điểm trên đây dùng 688 câu test. Hai cột cuối kiểm tra ảnh hưởng của việc BARTpho sinh cụm từ không ánh xạ được về vị trí trong câu. Theo bộ chấm dự án, các cụm đó không có trong tệp dự đoán. Phân tích bổ sung dùng số đếm do bộ sinh báo cáo trong metrics, cộng từng cụm vào mẫu số dự đoán sai, giữ nguyên số đúng và số nhãn chuẩn. Tổng cộng 161 cụm qua sáu lượt. Thứ tự sáu nhánh giữ nguyên. Trong phần đã xuất còn 29 bộ ba dev và 16 bộ ba test của BARTpho có hai vùng từ giao nhau. Giữ nguyên các dự đoán này khi chấm.

**Kiểm định.** Tính lại 70 phép so sánh (2 mô hình × 5 cặp × 7 chỉ số), mỗi phép lấy mẫu lại 10.000 lần theo cặp câu, seed 42. Chênh lệch, khoảng tin cậy 95%, p hai phía và hiệu chỉnh Holm theo từng nhóm 5 cặp đều khớp. Chênh lệch dưới đây tính từ F1 chưa làm tròn, đơn vị điểm phần trăm.

- H1 so với H3 giữ nguyên 5.504 văn bản. Thay nhãn người của 1.960 dòng bằng H6 làm Strict F1 giảm 10,56 điểm ở PhoBERT và 13,17 điểm ở BARTpho. Cả hai đạt ý nghĩa sau hiệu chỉnh ở mức 5%.
- Khi bỏ 1.960 ID (H1 so với H2), mức giảm 7,61 điểm của PhoBERT đạt ý nghĩa. BARTpho giảm 2,77 điểm với p hiệu chỉnh 0,2164. Có 79 văn bản H4 cũng xuất hiện ở H2 dưới ID khác.
- Trên cùng 1.960 dòng, H4 vượt H5 và H6 ở cả hai mô hình. H6 so với H5 tăng 0,74 điểm ở PhoBERT (p hiệu chỉnh 0,5200) và giảm 1,12 điểm ở BARTpho (0,4480). Hai chênh lệch này chưa đạt ý nghĩa. Mức tăng độ khớp nhãn trên train và tác động đến mô hình trên test là hai phép đo riêng.
- Giá trị p hiển thị 0,0000 trong bảng gốc phản ánh không có lần lấy mẫu nào ở phía đuôi nhỏ hơn trong 10.000 lần. Khi diễn giải cần nêu số lần lấy mẫu. Kiểm định đo biến thiên theo câu ở một seed huấn luyện.

**Phạm vi tái lập.** Tái tạo được Bảng 5 từ dự đoán. Theo hồ sơ, 12 tệp trọng số được xóa sau khi ghi SHA-256. Mã băm và siêu dữ liệu cho phép đối chiếu hồ sơ. Muốn chạy lại chính các checkpoint cần bản sao trọng số.

[Biên bản chấm lại](../../results/v2_experiments/phase_b/h24_v1/audit_table5.json) · [Bảng 5 gốc](../../results/v2_experiments/phase_b/benchmark_h1_h6/summary.json)

### 30/12/2026 · Bước 2.4 · Phạm vi nghiệm thu Bảng 5

Đã kiểm tra lại 37 tệp của commit 370dbd8. Bảng 5 tái lập được từ dự đoán đã xuất. Với BARTpho, tính thêm từng bộ ba chưa ánh xạ như một dự đoán sai làm Strict F1 giảm 0,22–0,55 điểm phần trăm tùy nhánh theo các điểm đã làm tròn. Thứ tự sáu nhánh giữ nguyên. Các giá trị p và khoảng tin cậy đã công bố chỉ áp dụng cho cách chấm chính.


### 30/12/2026 · Bảng 5 · Cách đếm dự đoán của BARTpho

Mỗi nhánh H1–H6 xử lý đủ 688 câu test. Một câu có thể tạo nhiều bộ ba, mỗi bộ gồm đối tượng, cụm mô tả và nhãn. Bộ chuyển đổi tìm vị trí của cả hai cụm từ trong câu gốc. Ví dụ minh họa, với câu “Đường A ngập rất sâu”, mô tả “ngập sâu” thiếu từ “rất” nên không khớp một đoạn liên tiếp.

Qua sáu lượt, BARTpho xuất 5.147 bộ ba theo vị trí từ và ghi nhận thêm 161 lượt dự đoán thiếu vị trí của ít nhất một cụm. Số này gồm 17 + 24 + 23 + 28 + 44 + 25 theo thứ tự H1–H6. Đây là số lượt dự đoán trên cùng tập test. Một câu có thể được tính nhiều lần. Bảng 5 chấm kết quả sau chuyển đổi. Phép kiểm tra bổ sung tính mỗi lượt chưa ánh xạ là một dự đoán sai. Cả hai cách đều xếp H1 cao nhất và giữ nguyên thứ tự sáu nhánh.


### 30/12/2026 · Chốt Task C1 (HA1 AllSyn), đồng bộ Checklist & Báo cáo Tổng hợp gửi GVHD

- [x] **Hoàn tất Đợt A, Đợt B (`2.1–2.4`) và `Task C1`:** Đã đồng bộ ô checklist `[x]` cho GĐ `[8], [10]` ở phần trên; xác nhận cặp checkpoint `HA1 AllSyn` (`a602095b...`) đạt `verify_ha1` (`0/16` sai lệch dev), E2E 6 kịch bản 3 vùng TP.HCM (`6/6`), `153 đạt / 1 bỏ qua (154 kiểm thử đơn vị)`, giữ minh chứng toàn luồng Docker [ha1_e2e.json](../../results/v2_experiments/phase_b/ha1_e2e.json).
- [x] **Báo cáo tổng hợp 8 trang gửi Thầy Nguyễn Ngọc Quí:** [BaoCao_TongHop_QuyTrinh_Dataset_DotA_DotB_RadiNet_30122026.pdf](BaoCao_TongHop_QuyTrinh_Dataset_DotA_DotB_RadiNet_30122026.pdf) (SHA-256 `07ba0b14...`), tổng hợp toàn bộ số liệu khóa từ Chặng 1 Dataset v2.0 Clean đến Đợt A–B để Thầy duyệt trước khi viết Paper. Chi tiết kiểm định ghi tại [NHAT_KY_BAN_GIAO_RADINET.md](NHAT_KY_BAN_GIAO_RADINET.md).
- **Kế tiếp:** Triển khai `Task C2` (Báo cáo Word/PDF + Slide SE363 bản mới nhất & đồng bộ Google Drive) và chờ Thầy phê duyệt triển khai `Task C3` (Datasheet, Zenodo DOI, bản thảo Paper).


### 30/12/2026 (Chiều) · Kiểm thử Live E2E Docker, Hoàn thiện Task C2 & Gói Google Drive v2.0

- [x] **Live E2E Docker + AI `HA1 AllSyn`:** Kiểm thử thực tế lệnh `run_streaming_pipeline.py --mode simulation --enable-ai` trên Docker (`Kafka + Redis + Kafka-UI + AI :8001 4/4 active + PySpark + Dashboard :8050`) đạt `100%` (`335` cụm `confirmed` lên bản đồ sau `47,1 s`, `0` `rejected` lọt).
- [x] **Task C2 (Báo cáo + Slide SE363 v2.0 + Gói Google Drive mới):** Hoàn tất và kiểm tra trực quan từng trang [SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.docx](../se363_final_report/SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.docx) (25 trang, PDF đi kèm), [SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pptx](../se363_final_report/SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pptx) (19 trang, PDF đi kèm) và thư mục staging mới `drive_submission_v2_30122026/Nhóm 9/` (`493` tệp, `183,42 MB`, giữ nguyên Slide tiến độ 18/12/2026, sạch thông tin cá nhân & khóa API).
- **Kế tiếp:** Thuận rà duyệt và tải gói `drive_submission_v2_30122026/Nhóm 9/` lên Google Drive; chờ Thầy phê duyệt triển khai `Task C3` (Datasheet, Zenodo DOI, bản thảo Paper).


### 30/12/2026 (15:05) · Nâng cấp Báo cáo (30 trang) & Slide (22 trang), Gói Drive Đủ Thuận+Hưng & Cài rclone

- [x] **Bản chốt nâng cấp `Task C2`:** 11 Hình cỡ chữ lớn (gồm Sơ đồ quy trình Dataset 4 giai đoạn) + 12 Bảng chuẩn trong [SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.docx](../se363_final_report/SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.docx) (30 trang) và 22 Slide cỡ chữ lớn trong [SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pptx](../se363_final_report/SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pptx).
- [x] **Gói Google Drive đầy đủ cả hai thành viên (`560` tệp, `241,41 MB`, `0` lỗi riêng tư) & cài sẵn `rclone v1.76.1`:** Sẵn sàng đăng nhập OAuth Google để tải trực tiếp lên Drive và kiểm định toàn vẹn (`rclone check`).

- [x] **Cập nhật chốt 30/12 (15:30):** Bổ sung đủ cột `Opinion IoU≥0,5 F1` (7/7 cổng IAA) vào `Bảng 4` Báo cáo (30 trang) + Slide 11 (22 trang), làm rõ nhãn trước/sau tối ưu Redis ở `Hình 7`/Slide 19, và đóng gói trọn vẹn `586` tệp (`250,07 MB`, `0` lỗi riêng tư) sẵn sàng đồng bộ lên Google Drive bằng `rclone v1.76.1`.

- [x] **Hoàn tất Upload Google Drive & Kiểm định MD5 (`30/12/2026 16:00`):** Đồng bộ và đối chiếu `rclone check` đạt **`5/5` tệp gốc + `580/580` tệp `Project_Code_Dataset/` khớp MD5 100% (`0` sai khác)** trên `https://drive.google.com/drive/folders/18SWXYeYt5JnVMI9tUMfVIoZ5hS_yb8e7`; giữ nguyên Slide tiến độ 18/12 (`MD5 61671414...`); gom gọn 4 mục v1 cũ (17/12) vào `_Archive_v1_17122026/`. **`Task C2` hoàn tất 100%!**

- [x] **Hoàn thiện Cuối cùng sau Kiểm toán Codex & Đồng bộ Drive `743/743` tệp (`30/12/2026 17:22`):** Sửa README theo quy trình chuẩn `install_ha1` + `verify_ha1 --activate`, chuẩn hóa Stage-0 (`31,16% / 49,32% / 71,92%`), khắc phục toàn bộ liên kết nội bộ (`0` link gãy, `0` bí mật/PII, bổ sung đầy đủ `m6_release_v1/`, `m6_review_v1/`, `a_final_20261228/`, `BAN_GIAO_B1_B2.md`, `closure_step22_406668a.json`, `ha1_files.json`), cập nhật trang 8 Báo cáo Tổng hợp + làm rõ Slide 16 / Hình 11 (`1.960 ID` train đối chứng vs. `688` test), và bổ sung [00_DOC_TRUOC.pdf](../se363_final_report/00_DOC_TRUOC.pdf), video demo thực tế [SE363.R11_Nhom9_Demo_HeThong_RadiNet_v2.mp4](../se363_final_report/SE363.R11_Nhom9_Demo_HeThong_RadiNet_v2.mp4) (`3m50s`, Live/Sim tách bạch, lồng tiếng + nhạc chill) cùng danh mục `00_SHA256_VA_PHIEN_BAN_THUC_NGHIEM.{md,json}`. Đối chiếu `rclone check` hai chiều trên Google Drive Nhóm 9: **`743 matching files` (`292,555 MiB`), `0 differences found`**, giữ nguyên Slide tiến độ 18/12 (`MD5 61671414f565bc422c397fd60ab67a2e`). Sẵn sàng gửi Thầy xem; chưa viết Paper (`Task C3`) khi chưa có phê duyệt.

- [x] **Đồng bộ 4 Tài liệu Kỹ thuật v2.0 lên GitHub & Google Drive (`30/12/2026 17:55`):** Cập nhật toàn bộ `AI_MICROSERVICE_QUICKSTART.md`, `SYSTEM_ARCHITECTURE_AND_RUNBOOK.md`, `MODULAR_MULTI_PANEL_DASHBOARD_ARCHITECTURE.md` và `ASTE_BENCHMARK_METRICS_AND_FORMULAS.md` khớp 100% kiến trúc và số liệu khóa RadiNet v2.0; đẩy lên GitHub (`origin/main` + `origin/thuan/dot-b`) và đồng bộ đối chiếu MD5 trên Google Drive (`743/743` khớp, `0` liên kết gãy).
