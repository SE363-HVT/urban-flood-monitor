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
- [ ] **1 bảng chính duy nhất trên Frozen Clean (Ưu tiên #2):** Chạy lại ít nhất `4–5` mô hình (`PhoBERT-base-v2`, `XLM-R-base`, `BARTpho`, `mT5-base`, `Heuristic/LLM`) trên cùng 1 tập `dev=688`, `test=688` thật sạch. **Dùng `44,27%` cho PhoBERT trên v1 (hoặc số mới trên v2), KHÔNG dùng `48,98%`, KHÔNG trộn `70,12%` (v4) hay `31,99%` (V3).**
- [ ] **Thêm mô hình truyền thống & kết hợp (Ưu tiên #3):**
  - **CRF hoặc BiLSTM-CRF** cho trích xuất Aspect/Opinion trên đúng tập Frozen Clean.
  - **Ensemble `PhoBERT + BARTpho`** (ví dụ union/voting theo `IoU ≥ 0.5` + re-score cực tính).
- [ ] **Bảng Ablation làm giàu & F1 riêng `POS`, `NEU`, `NEG` (Ưu tiên #4):** So sánh trực tiếp trên cùng `dev=688`, `test=688`: `Real-only` vs `+Expert Curation` vs `+Phase 4 LLM` vs `+CDA` vs `+AllSyn` (tận dụng các thư mục `data/processed/aste_frozen_*` hoặc bản v2 tương ứng).
- [ ] **Mở rộng kiểm tra Định vị (Ưu tiên #5):** Lấy ngẫu nhiên **`150–200` bài đăng ngập thật**, gán chuẩn theo schema [`data/processed/geolocation_review_sample.jsonl`](../../data/processed/geolocation_review_sample.jsonl), chạy [`scripts/evaluate_geolocation.py`](../../scripts/evaluate_geolocation.py) và báo **khoảng tin cậy 95% (Wilson CI)** thay cho `"100%"` trên `16` mẫu.
- [ ] **Kiểm định Trọng số Veracity (Mục 3.5):** Gán **`200` tin thật/giả** (`is_real_flood`), trích `(content_score, weather_score, consensus_score)` từ [`pipeline/veracity_checker.py`](../../pipeline/veracity_checker.py), học trọng số bằng **Logistic Regression** (k-fold CV) và so Precision/Recall/F1/AUC với bộ đặt tay **`0,40 / 0,35 / 0,25`**.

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
- [ ] GĐ `[8], [10]`: Hoàn tất bảng chính Frozen Clean + CRF/BiLSTM-CRF + Ensemble `PhoBERT+BARTpho` + Ablation `POS/NEU/NEG` + Định vị `150–200` mẫu `95% CI` + Veracity LogReg `200` tin.
- [ ] GĐ `[11]–[12]`: Cập nhật Báo cáo/Slide SE363 + nộp đủ minh chứng cho Thầy → nối tiếp thí nghiệm Paper `2.1 → 2.4`.
