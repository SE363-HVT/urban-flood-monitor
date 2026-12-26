# HƯỚNG DẪN CHI TIẾT GIAI ĐOẠN `[6]` & `[7]` — CHUẨN HÓA `1,432` CÂU THẬT, EXPERT QC `< 5%` & KHÓA DATASET `v2.0 CLEAN`

> **Phạm vi:** Tập trung **100% vào Chặng 1 — Giai đoạn `[6]` & `[7]`** để hoàn thiện và đóng băng trọn vẹn bộ dữ liệu **`RadiNet v2.0 Clean` (`master_v2_clean_12k7.jsonl`)** theo đúng chuẩn Paper. *(Các hạng mục Định vị, Veracity và huấn luyện mô hình sẽ làm sau khi khóa xong Dataset v2.)*  
> **Người thực hiện:** **Thuận (`thuan` + Agent A)** và **Hưng (`hung` + Agent B)** — Nhóm 09 RadiNet (SE363).  
> **Guideline ĐÓNG BĂNG DUY NHẤT (CẤM SỬA):** [`CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md`](CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md) (**`v2.3-final 🔒`**).  
> **Script kiểm lỗi & chấm IAA tự động:** [`scripts/dataset/validate_and_score_stage6.py`](../../scripts/dataset/validate_and_score_stage6.py).

---

## 1. BẢN ĐỒ THƯ MỤC ĐẦY ĐỦ — "GĐ `[6]` & `[7]` LÀM Ở ĐÂU, LƯU VÀO ĐÂU?" (CHỐNG NHẦM TUYỆT ĐỐI)

Toàn bộ công việc gán nhãn, kiểm định, phân xử và Expert QC của **GĐ `[6]` & `[7]`** nằm gọn trong **1 thư mục làm việc duy nhất**: **`data/audit/v2_reannotation/`**, rồi xuất thành phẩm đóng băng sang **`data/processed/aste_frozen_v2_*/`**:

```text
data/audit/v2_reannotation/                       # ★ THƯ MỤC LÀM VIỆC CHÍNH CỦA GĐ [6] & [7]
│
├── queues/                                       # [CHỈ ĐỌC — ĐẦU VÀO ĐÃ KHÓA SHA-256]
│   ├── test_118.jsonl                            # (Bước 1) 118 câu test — Thuận & Hưng cùng làm độc lập
│   ├── dev_146.jsonl                             # (Bước 1) 146 câu dev  — Thuận & Hưng cùng làm độc lập
│   ├── train_part1_thuan_584.jsonl               # (Bước 2) 584 câu train lô 1 — Thuận làm
│   ├── train_part2_hung_584.jsonl                # (Bước 2) 584 câu train lô 2 — Thuận làm (giữ nguyên tên file đầu vào!)
│   ├── queue_manifest.json                       # Thông tin khóa SHA-256 của 4 file trên
│   ├── qc_200_from_train.jsonl                   # (Bước 3 - GĐ [7]) Đã rút 200 câu train phân tầng (seed=42) cho Hưng QC
│   └── qc_200_manifest.json                      # Thông tin khóa SHA-256 & phân bố tầng của qc_200_from_train.jsonl
│
├── thuan/                                        # ★ THUẬN CHỈ LƯU & PUSH VÀO THƯ MỤC NÀY (0 conflict Git!)
│   ├── test_118_thuan.jsonl                      # (Bước 1) Đầu ra 118 câu test của Thuận
│   ├── dev_146_thuan.jsonl                       # (Bước 1) Đầu ra 146 câu dev  của Thuận
│   ├── train_part1_thuan_done.jsonl              # (Bước 2) Đầu ra 584 câu train lô 1 của Thuận
│   └── train_part2_thuan_done.jsonl              # (Bước 2) Đầu ra 584 câu train lô 2 của Thuận
│
├── hung/                                         # ★ HƯNG CHỈ LƯU & PUSH VÀO THƯ MỤC NÀY (0 conflict Git!)
│   ├── test_118_hung.jsonl                       # (Bước 1) Đầu ra 118 câu test của Hưng
│   ├── dev_146_hung.jsonl                        # (Bước 1) Đầu ra 146 câu dev  của Hưng
│   └── qc_200_hung_review.jsonl                  # (Bước 3 - GĐ [7]) Kết quả Hưng hậu kiểm Expert QC 200 câu train
│
└── adjudicated/                                  # ★ KẾT QUẢ CHẤM IAA, PHÂN XỬ & CHỐT VÀNG GĐ [6]-[7]
    ├── test_118_iaa_metrics.json                 # [TỰ SINH] Chỉ số IAA đối chứng trên test_118
    ├── test_118_disagreements.csv                # [TỰ SINH] Các câu lệch trên test_118 (có cột r4_gold_ref)
    ├── test_118_adjudication.csv                 # Biên bản phân xử test_118 (ghi đủ nhãn cuối & lý do)
    ├── test_118_gold.jsonl                       # ★ ĐÁP ÁN VÀNG 118 câu test
    ├── dev_146_iaa_metrics.json                  # [TỰ SINH] Chỉ số IAA đối chứng trên dev_146
    ├── dev_146_disagreements.csv                 # [TỰ SINH] Các câu lệch trên dev_146 (có cột r4_gold_ref)
    ├── dev_146_adjudication.csv                  # Biên bản phân xử dev_146 (ghi đủ nhãn cuối & lý do)
    ├── dev_146_gold.jsonl                        # ★ ĐÁP ÁN VÀNG 146 câu dev
    ├── stage0_drift_5_patches.jsonl              # ★ Bản vá 5 ca drift Stage-0 (A009, A066, A086, A100, A197)
    ├── qc_200_revisions.csv                      # [TỰ SINH] Danh sách các câu Hưng gắn REVISE để Thuận duyệt chốt
    └── qc_200_metrics.json                       # ★ Kết quả GĐ [7]: Expert QC Correction/Revision Rate (< 5.0% PASS!)

data/processed/aste_frozen_v2_*/                  # ★ THÀNH PHẨM ĐÓNG BĂNG CUỐI CÙNG SAU GĐ [7]
├── aste_frozen_v2_real_plus_allsyn/
│   ├── master_v2_clean_12k7.jsonl                # Kho Master v2.0 Clean (6,880 thật sạch + 5,869 syn)
│   ├── {train,dev,test}_triplets.txt             # Giữ NGUYÊN split_ids.json SHA-256 bất biến so với v1!
│   └── master_v2_clean_12k7_summary.json         # Bảng đối chiếu v1-frozen vs v2-clean (Bảng 3 Paper)
└── aste_frozen_v2_real_only/                     # Tập thật sạch v2 (5,504 train / 688 dev / 688 test)
```

---

## 2. LỊCH TRÌNH 3 BƯỚC GỌN SẠCH — CHỐT XONG 100% DATASET `v2.0 CLEAN`

### BƯỚC 1 (GĐ `[6]` — ĐỢT 1 • LÀM NGAY): Chuẩn hóa ĐỘC LẬP `test_118` + `dev_146` (`264` câu) — **NỘP 1 LẦN, CHẤM IAA 1 LẦN!**

> **Vì sao làm liền cả `test_118` + `dev_146` rồi nộp & chấm IAA 1 lần luôn?**
> - Guideline `v2.3-final 🔒` đã đóng băng cứng nên không sửa luật giữa chừng; làm liền cả 2 tập rồi mới mở bài nhau giúp **không rò rỉ tâm lý (*zero peer leakage*)** từ buổi phân xử `test` sang `dev`, lại **tiết kiệm 1 lượt push/pull & gộp gọn đúng 1 buổi phân xử**!

| Ai làm? | Đọc đầu vào (`queues/`) | Lưu đầu ra (đúng tên!) | Kiểm lỗi trước khi push |
| :--- | :--- | :--- | :--- |
| **Thuận + Agent A** *(độc lập 100%)* | 1) `queues/test_118.jsonl` (`118` câu)<br>2) `queues/dev_146.jsonl` (`146` câu) | 1) `thuan/test_118_thuan.jsonl`<br>2) `thuan/dev_146_thuan.jsonl` | Chạy `--validate` cả 2 file đạt **`ERROR = 0`** → tự recheck câu khó → push 1 lần vào `thuan/`! |
| **Hưng + Agent B** *(độc lập 100%, CẤM xem `thuan/`)* | 1) `queues/test_118.jsonl` (`118` câu)<br>2) `queues/dev_146.jsonl` (`146` câu) | 1) `hung/test_118_hung.jsonl`<br>2) `hung/dev_146_hung.jsonl` | Chạy `--validate` cả 2 file đạt **`ERROR = 0`** → tự recheck câu khó → push 1 lần vào `hung/`! |

- **Khi cả 2 push xong cả 2 file (`test_118` + `dev_146`):**
  1. Chạy 2 lệnh chấm IAA liền nhau:
     ```powershell
     D:\SE363_RAWDATA\.venv\Scripts\python.exe scripts/dataset/validate_and_score_stage6.py --score-iaa --split test
     D:\SE363_RAWDATA\.venv\Scripts\python.exe scripts/dataset/validate_and_score_stage6.py --score-iaa --split dev
     ```
  2. Họp phân xử 1 lần duy nhất các câu lệch trong `adjudicated/test_118_disagreements.csv` và `adjudicated/dev_146_disagreements.csv` *(có sẵn cột `r4_gold_ref` để giữ nhất quán 100% với đáp án vàng `R4`)* → chốt vàng **`adjudicated/test_118_gold.jsonl`** & **`adjudicated/dev_146_gold.jsonl`**!

---

### BƯỚC 2 (GĐ `[6]` — ĐỢT 2): Thuận Chuẩn Hóa `train` (`1,168` câu = `584 + 584`) + Vá `5` ca drift Stage-0

- **Thuận + Agent A** chạy lần lượt 2 file đầu vào có sẵn *(không cần gộp 2 file đầu vào để giữ nguyên `SHA-256` trong `queue_manifest.json`; bên trong mỗi file chia từng lô ~100 câu làm thật tỉ mỉ + recheck)*:
  1. `queues/train_part1_thuan_584.jsonl` (`584` câu) → lưu **`thuan/train_part1_thuan_done.jsonl`** → chạy `--validate` đạt **`ERROR = 0`**.
  2. `queues/train_part2_hung_584.jsonl` (`584` câu) → lưu **`thuan/train_part2_thuan_done.jsonl`** → chạy `--validate` đạt **`ERROR = 0`**.
- **Vá dứt điểm 5 ca drift Stage-0** (`A009` `dev`, `A066` `test/train`, `A086` `test`, `A100` `test`, `A197` `train`) lưu tại **`adjudicated/stage0_drift_5_patches.jsonl`**.
- Push lên `origin/main` để chuyển sang Bước 3 (GĐ `[7]`).

---

### BƯỚC 3 (GĐ `[7]` — CHỐT NGHIỆM THU & KHÓA DATASET `v2.0 CLEAN`): Hưng Expert QC `200` câu (`< 5.0%`)

1. **Rút mẫu QC ngẫu nhiên phân tầng (`seed=42`) — ✅ ĐÃ TẠO & KHÓA SHA-256:** Đã rút **`200` câu** từ `1,168` câu `train` Thuận đã chốt (`100` từ 2A + `100` từ 2B; `49 news / 151 social`; `104 SPLIT / 83 TRIM / 10 KEEP / 3 REJECT`; `427` triplets; `ERROR = 0`) → lưu tại **`queues/qc_200_from_train.jsonl`** & **`queues/qc_200_manifest.json`** (SHA-256 `3bb790e983086a1d...`).
2. **Hưng + Agent B hậu kiểm độc lập `200` câu (chuẩn nhãn khoa học `ACCEPT` / `REVISE`):**
   - Đọc kỹ từng câu + nhãn Thuận đề xuất theo đúng **`v2.3-final 🔒`** → xuất 1 dòng JSONL/câu vào **`hung/qc_200_hung_review.jsonl`** theo đúng 2 nhãn không gây nhầm lẫn:
     - **`"qc_verdict": "ACCEPT"`** *(Accepted as-is)*: Nhãn của Thuận đã đạt chuẩn `v2.3-final 🔒`, giữ nguyên bộ triplets (`error_type: null`).
     - **`"qc_verdict": "REVISE"`** *(Revised — cần hiệu chỉnh)*: Chỉ gắn khi phát hiện **lỗi sai luật thật sự** theo `v2.3-final 🔒` (không bắt bẻ cảm tính khi cả 2 cách đều hợp lệ), ghi rõ `error_type` (`ASPECT` | `OPINION_BOUNDARY` | `SPLIT` | `POLARITY` | `EMPTY_GATE` | `INDEX` | `MULTIPLE`), `qc_comment` (≤ 25 từ), `revised_triplets_semeval_v2` & `revised_triplets_readable`.
   - Chạy lệnh kiểm lỗi tự động đạt **`ERROR = 0`** rồi push 1 file duy nhất **`hung/qc_200_hung_review.jsonl`**:
     ```powershell
     D:\SE363_RAWDATA\.venv\Scripts\python.exe scripts/dataset/validate_and_score_stage7_qc.py --validate data/audit/v2_reannotation/hung/qc_200_hung_review.jsonl
     ```
3. **Thuận kéo về, tính cổng nghiệm thu quốc tế (chuẩn *Polish-ASTE, LREC-COLING 2024*):**
   - Chạy `scripts/dataset/validate_and_score_stage7_qc.py --score` → xuất **`adjudicated/qc_200_metrics.json`** & **`adjudicated/qc_200_revisions.csv`**.
   - **Cổng ĐẠT:** **`Expert QC Correction/Revision Rate = số câu REVISE / 200 × 100% < 5.0%`** (tối đa `≤ 9/200` câu lỗi thật). Thuận rà lại từng ca `REVISE` trong `qc_200_revisions.csv` để xác nhận vá vào `train` trước khi đóng băng.
4. **Chính Thuận bấm nút đóng băng Dataset `v2.0 Clean`:**
   - Script tự động hợp nhất `5,448` câu thật sạch sẵn + `test_118_gold.jsonl` + `dev_146_gold.jsonl` + `train_part1_thuan_done.jsonl` + `train_part2_thuan_done.jsonl` + `stage0_drift_5_patches.jsonl` (+ bản vá xác nhận sau QC 200 nếu có) + `5,869` synthetic cũ (train-only) → xuất **`data/processed/aste_frozen_v2_real_plus_allsyn/master_v2_clean_12k7.jsonl`** & đồng bộ bộ split **`aste_frozen_v2_*`** (**giữ nguyên 100% `split_ids.json` SHA-256** để so công bằng `v1-frozen` vs `v2-clean`), kiểm toán `audit_index_integrity.py` **`ERROR = 0`**!

### KẾT QUẢ ĐO IAA BƯỚC 1 (`test_118` & `dev_146`) & TIẾN ĐỘ BƯỚC 2 *(Cập nhật 26/12/2026)*

| Tập Eval (`v2.3-final 🔒`) | `N` | **`Triplet Strict F1`** | **`Triplet IoU≥0.5 F1`** | `Op Strict / IoU-50` | `Aspect Strict` | `Empty κ` | `Polarity κ (IoU-50)` | `Exact Sent / Action Agree` | Phân xử & Đáp án vàng | Trạng thái |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **`test_118`** | `118` | **`87.03%`** | **`92.47%`** | `89.62%` / `94.81%` | `97.01%` | `1.0000` | `0.9714` | `86/118 (72.9%)` / `89.0%` | `32/32` (`20` Thuận / `12` Hưng) → **`test_118_gold.jsonl`** (`238` triplets, TB Op `4.32`, khớp `10/10` R4) | ✅ **HOÀN TẤT (`ERROR=0`)** |
| **`dev_146`** | `146` | **`85.28%`** | **`88.96%`** | `86.59%` / `90.80%` | `97.31%` | `1.0000` | `0.9579` | `100/146 (68.5%)` / `91.1%` | `46/46` (`38` Thuận / `8` Hưng) → **`dev_146_gold.jsonl`** (`296` triplets, `1 []`, TB Op `4.34`, khớp `6/6` R4) | ✅ **HOÀN TẤT (`ERROR=0`)** |

- **Đã chốt Bước 1 (`test_118_gold.jsonl` + `dev_146_gold.jsonl`):** 100% tập đánh giá (`264` câu khó) đã khóa vàng (`ERROR = 0`), đủ biên bản `test_118_adjudication.csv` & `dev_146_adjudication.csv`, khớp 100% (`16/16`) câu trùng với `r4_gold.txt`.
- **Đã chốt Bước 2 — Đợt 2A (`train_part1_thuan_done.jsonl`):** `584/584` câu (`281 SPLIT / 264 TRIM / 31 KEEP / 8 REJECT`, `1,209` triplets, Mean Op Len `4.49`, khớp `10/10` câu trùng R4, **`ERROR = 0`**, SHA-256 `2de618ab2fd743a6598d33c9817d175bf2c17fbf3b91f4a4a7f7beb6764f25dd`).
- **Đã chốt Bước 2 — Đợt 2B (`train_part2_thuan_done.jsonl`):** `584/584` câu (`330 SPLIT / 218 TRIM / 31 KEEP / 5 REJECT`, `1,237` triplets, Mean Op Len `4.57`, khớp `15/15` câu trùng R4, **`ERROR = 0`**, SHA-256 `c891bce19a76add5a5e6db3cb0fb5df2a595b99c694fd051d563647b952aaf50`).
- **Đã chốt Bước 2 — Đợt 2C (`stage0_drift_5_patches.jsonl`):** Vá đủ **`5/5`** ca `3_true_annotation_drift` từ Stage-0 (`3` bản vá mới ngoài hàng đợi anti-greedy `1,432`: `A009 [dev]`, `A086 [test]`, `A100 [test]` + `2` bản đồng bộ khớp 100% với hàng đợi: `A066 == Q_TR2_0106`, `A197 == Q_TR1_0548`; `6` triplets, **`ERROR = 0`**, SHA-256 `697a019432ebd919eabab161010fd94d617d3a19f9fe664b1b5a4f2540c04cc6`).
- **✅ HOÀN TẤT 100% GIAI ĐOẠN `[6]`:** Tổng cộng **`1,432`** câu hàng đợi (`2,980` triplets: `2,409 NEG / 377 NEU / 194 POS`, `14 []`, Mean Op Len **`4.50` tok**, khớp **`41/41`** dòng trùng `r4_gold.txt`, **`31/31`** nhóm trùng văn bản xuyên tập đạt **`0` mâu thuẫn**, `4/4` queue gốc SHA-256 bất biến) + **`3`** bản vá mới Đợt 2C = **`1,435`** bản ghi sạch sẵn sàng cho GĐ `[7]`!
- **✅ HOÀN TẤT 100% GIAI ĐOẠN `[7]` — EXPERT QC (`< 5.0%` PASS) & KHÓA DATASET `RADINET v2.0 CLEAN` *(26/12/2026)*:**
  - **Cổng chính Expert QC (*Polish-ASTE, LREC-COLING 2024*, `N = 200` mẫu phân tầng `train`, `seed=42`):** Hưng nộp `hung/qc_200_hung_review.jsonl` (`ERROR = 0`, SHA-256 `fbf136bf01890dfe...`).
    - **Raw Expert QC Revision Rate (Hưng gắn cờ):** **`6 / 200 = 3.00%`** *(Wilson 95% CI `[1.38%, 6.39%]`)* → **PASS `< 5.0%`** (`194/200` `ACCEPT`).
    - **Confirmed Expert QC Correction Rate (sau phân xử `5` theo Hưng + `1` giữ Thuận đồng bộ `R3_046`/`Q_TEST_0035`):** **`5 / 200 = 2.50%`** *(Wilson 95% CI `[1.07%, 5.72%]`)* → **PASS `< 5.0%`** (`2 SPLIT`, `1 ASPECT`, `1 OPINION_BOUNDARY`, `1 EMPTY_GATE`, `0 POLARITY`, `0 INDEX`). Biên bản khóa tại `adjudicated/qc_200_adjudication.csv` & `adjudicated/qc_200_confirmed_patches.jsonl`.
  - **Chỉ số phụ hậu kiểm (*Unblinded Post-QC Triplet Retention* — ghi tách riêng, KHÔNG gộp vào bảng IAA mù độc lập):**
    - Raw (Thuận vs. Hưng QC): `Triplet Strict F1 = 98.94%`, `Aspect = 99.01%`, `Opinion = 98.89%`, `Polarity κ = 1.0000`, `Empty κ = 0.8547`, `Token κ (Aspect/Opinion) = 0.9843 / 0.9899`.
    - Confirmed (Thuận vs. Final Adjudicated): `Triplet Strict F1 = 99.06%`, `Aspect = 99.21%`, `Opinion = 98.89%`, `Polarity κ = 1.0000`, `Empty κ = 0.8547`.
  - **Đóng băng kho Master & 6 bộ split đối xứng `data/processed/aste_frozen_v2_*` (`scripts/dataset/freeze_master_v2_clean.py`):**
    - `master_v2_clean_12k7.jsonl` (`12,749` dòng = `6,880` thật sạch + `5,869` synthetic train-only nguyên bản; SHA-256 `17d1877e7cbadc20...`; kiểm toán **`ERROR = 0`** toàn kho & trên toàn bộ `6` thư mục đối xứng `aste_frozen_v2_{real_plus_allsyn, real_only, ablation_expert, ablation_phase4, ablation_cda, real_plus_v3syn}` bảo toàn **100% `split_ids` & `provenance_metadata.jsonl`**!).

#### Bảng đối chiếu chuẩn Paper (Bảng 3): `RadiNet v1-frozen` vs. `RadiNet v2.0 Clean` (`6,880` câu thật)

| Chỉ số trên `6,880` câu thật (`train 5,504 / dev 688 / test 688`) | **`v1-frozen`** | **`v2.0 Clean`** | Hiệu quả chuẩn hóa `v2.3-final` |
| :--- | :---: | :---: | :--- |
| **Tổng số câu thật (`split_ids` bất biến 100%)** | `6,880` | `6,880` | `1,364` câu cập nhật nhãn (`19.83%`); `0` thay đổi split |
| **Tổng số Triplets (`NEG / NEU / POS`)** | `8,500` (`6,392 / 1,440 / 668`) | **`9,509`** (`7,449 / 1,397 / 663`) | **`+1,009` (`+11.87%`)** nhờ tách đa trục nguyên tử |
| **Câu rỗng `[]` (Empty Gate)** | `660` (`9.59%`) | **`675` (`9.81%`)** | `+15` câu ngoài phạm vi / hashtag rác bị lọc chuẩn |
| **Mean Opinion Length (tok) / Max** | `5.32` tok *(max `39`)* | **`3.79` tok** *(max **`17`**)* | **Giảm `-28.8%`** TB; cắt hẳn đuôi dài `39 → 17` tok |
| **Opinion dài `≥ 10` token** | `1,298` (`15.27%`) | **`158` (`1.66%`)** | **Giảm `-87.8%`** (chỉ giữ ý chính liền mạch hợp nghĩa) |
| **Opinion chứa dấu phẩy (tổng / phi thập phân)** | `1,224` (`14.40%`) / `1,113` (`13.09%`) | **`75` (`0.79%`) / `27` (`0.28%`)** | **Giảm `-93.9%` tổng / `-97.6%` dấu phẩy phi thập phân!** |
| **Phân rã `v2` theo split (`Triplets` / `Mean Op` / `Non-dec Comma`)** | — | `train`: `7,596` / `3.82` / `0.30%`<br>`dev`: `954` / `3.71` / `0.21%`<br>`test`: `959` / `3.68` / `0.21%` | Tập `dev`/`test` cực gọn sạch (`0.21%` dấu phẩy phi thập phân, **`ERROR = 0`**) |

- **🎉 CHẶNG 1 (DATASET `v2.0 CLEAN` — GĐ `[0]–[7], [9]`) ĐÃ HOÀN TẤT 100%!** Sẵn sàng bước sang **Giai đoạn `[8]` & `[10]`** (Huấn luyện bảng chính Frozen Clean v2, CRF/BiLSTM-CRF, Ensemble PhoBERT+BARTpho, Ablation `POS/NEU/NEG`, Định vị `150–200` mẫu 95% CI, Veracity LogReg).

---

## 3. ĐỊNH DẠNG JSONL ĐẦU RA & 4 HÀNH ĐỘNG CHUẨN (BẮT BUỘC CHÍNH XÁC 100%)

Mỗi dòng trong file `*.jsonl` đầu ra (`test_118_*.jsonl`, `dev_146_*.jsonl`, `train_part*_done.jsonl`) là **1 JSON object hợp lệ trên 1 dòng** (UTF-8), đúng thứ tự `1..N` của file `queues/*.jsonl`:

```json
{"queue_id": "Q_TEST_0001", "record_id": "master_00176", "master_line_idx": 176, "split": "test", "action": "SPLIT", "reason": "Tách 2 trục độc lập (Trục 1 ngập sâu + Trục 2 chật vật di chuyển), cắt dấu phẩy và chủ ngữ lặp 'người dân'.", "text": "Mưa lớn kéo dài những ngày qua khiến nhiều tuyến đường TP. HCM ngập sâu , người dân chật vật di chuyển Theo Phụ nữ mới Ảnh & Clip : Di Anh", "new_triplets_semeval_v2": [[[11, 12], [13, 14], "NEG"], [[11, 12], [18, 19, 20, 21], "NEG"]], "new_triplets_readable": [{"aspect": "TP. HCM", "aspect_indices": [11, 12], "opinion": "ngập sâu", "opinion_indices": [13, 14], "polarity": "NEG"}, {"aspect": "TP. HCM", "aspect_indices": [11, 12], "opinion": "chật vật di chuyển", "opinion_indices": [18, 19, 20, 21], "polarity": "NEG"}]}
```

| `action` | Khi nào chọn? | Quy tắc kiểm tra tự động của script |
| :---: | :--- | :--- |
| **`KEEP`** | Nhãn `v1` cũ **đã chuẩn 100% theo `v2.3-final 🔒`** (dù dài `≥ 10` tok nhưng là 1 ý chính liền mạch tự nhiên, **không** chứa `,`/`;`, không thừa rìa, đúng Aspect & Polarity). | `new_triplets_semeval_v2` **bắt buộc giống hệt** `v1`. |
| **`TRIM`** | Giữ cấu trúc đơn/cũ nhưng **cắt tỉa rìa thừa**, cắt vế phụ lặp nghĩa/cảm thán sau dấu `,`/`;`, hoặc chỉnh biên Aspect / nhãn Polarity theo `v2.3-final 🔒`. | `new_triplets_semeval_v2` **phải khác** `v1` và **khác `[]`**. |
| **`SPLIT`** | Tách `1` Opinion `v1` tham lam gộp nhiều vế (qua `,`/`;`/liên từ) thành **`2–3` triplet độc lập** đạt đủ **Cổng 4-Check `v2.3-final 🔒`** (khác trục thông tin hoặc đối lập cực tính). | `new_triplets_semeval_v2` **phải khác** `v1` và **khác `[]`**. |
| **`REJECT`** | Đọc trọn ngữ cảnh (*Empty Gate Context-First `v2.3-final`*) xác định câu ngoài TP.HCM, spam/quảng cáo hoặc không mô tả tình trạng ngập/thoát nước/triều cường. | `new_triplets_semeval_v2` **bắt buộc `[]`** & `new_triplets_readable` **`[]`**. |

### 5 Kỷ Luật Sắt Chống Sai Sót Khi Chạy Agent
1. **Cách ly tuyệt đối ở Bước 1 (`test_118` + `dev_146`):** CẤM đọc thư mục của người còn lại (`thuan/` vs `hung/`) và CẤM đọc `r1..r4_gold.txt`!
2. **KHÔNG tin mù quáng nhãn `v1` cũ:** Đọc từng chữ của `text` từ đầu đến cuối theo `v2.3-final 🔒` (kiểm tra cả Aspect: tiền tố `cầu/chợ/hầm chui/dự án`, đường liệt kê, Mẫu 4 phường trong ngoặc; Opinion: không dấu `,`/`;`, cắt rìa trái `có` trước `nguy cơ/khả năng`, `việc`, `xuất hiện`, `vượt`, `hầu như`, cắt rìa phải `trong nước`, `hơn mọi năm`; Polarity: `NEU` dự báo/chỉ đạo/thông số kỹ thuật vs `NEG` ngập thật vs `POS` tiến độ/giải pháp hiệu quả).
3. **KHÔNG cắt cụt máy móc hay bỏ câu chỉ vì `≥ 10/12` token** (đúng chốt `v2.3-final` #3).
4. **TUYỆT ĐỐI KHÔNG sửa 1 ký tự nào của `text`** — tính chỉ số 0-based bằng Python (`tokens = text.split()`) + Reverse Assertion 100% khớp giữa `semeval_v2` và `readable`.
5. **BẮT BUỘC chạy `--validate` đạt `ERROR = 0`** + Human Recheck kỹ 4 nhóm (`REJECT`, `KEEP ≥ 10 tok`, `POS/NEU`, `SPLIT ≥ 3` triplet) trước khi push!

---

## 4. PROMPT COPY-PASTE CHO AGENT & LỆNH KIỂM LỖI TỰ ĐỘNG

### 4.1. Prompt chuẩn Bước 1 — Làm liền `test_118` + `dev_146` (`264` câu)

> **Thay `<WHO>` = `thuan` hoặc `hung`**

```text
VAI TRÒ: Bạn là Chuyên gia Kiểm định & Chuẩn hóa ASTE Ngập lụt Đô thị TP.HCM (RadiNet — GĐ [6] Bước 1).
NGƯỜI GÁN: <WHO> (cách ly độc lập 100%, TUYỆT ĐỐI KHÔNG đọc thư mục của người còn lại và KHÔNG đọc r1..r4_gold.txt).

TỆP ĐƯỢC PHÉP ĐỌC:
1) Guideline ĐÓNG BĂNG DUY NHẤT: documents/dataset_pipeline_v2/CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md (v2.3-final)
2) Hướng dẫn GĐ [6]-[7]: documents/dataset_pipeline_v2/HUONG_DAN_THUC_HIEN_GIAI_DOAN_6_CHUAN_HOA_1432_CAU.md
3) Hai hàng đợi đầu vào:
   - data/audit/v2_reannotation/queues/test_118.jsonl (118 câu)
   - data/audit/v2_reannotation/queues/dev_146.jsonl  (146 câu)

NHIỆM VỤ:
- Xử lý thật tỉ mỉ TỪNG FILE MỘT (xong test_118 rồi làm tiếp dev_146). Đọc từng chữ và hiểu rõ ngữ cảnh từng câu theo đúng v2.3-final (KHÔNG tin mù quáng nhãn v1 cũ; kiểm tra đủ Empty Gate Context-First, Aspect Location-Anchored & Mẫu 4, Opinion Anti-Greedy không dấu phẩy, Cổng 4-Check, và Polarity NEG/NEU/POS).
- Gán đúng 1 hành động KEEP | TRIM | SPLIT | REJECT kèm lý do ngắn (<= 25 từ).
- TUYỆT ĐỐI KHÔNG sửa ký tự nào của `text`. Tính chỉ số 0-based bằng Python (`tokens = text.split()`) và kiểm tra Reverse Assertion 100% khớp nguyên văn giữa `new_triplets_semeval_v2` và `new_triplets_readable`.
- Xuất đúng định dạng JSONL vào 2 file:
  1) data/audit/v2_reannotation/<WHO>/test_118_<WHO>.jsonl (đủ 118 dòng)
  2) data/audit/v2_reannotation/<WHO>/dev_146_<WHO>.jsonl  (đủ 146 dòng)
- BẮT BUỘC chạy lệnh tự kiểm lỗi đạt ERROR = 0 cho CẢ 2 FILE:
  D:\SE363_RAWDATA\.venv\Scripts\python.exe scripts/dataset/validate_and_score_stage6.py --validate data/audit/v2_reannotation/<WHO>/test_118_<WHO>.jsonl
  D:\SE363_RAWDATA\.venv\Scripts\python.exe scripts/dataset/validate_and_score_stage6.py --validate data/audit/v2_reannotation/<WHO>/dev_146_<WHO>.jsonl
- Tóm tắt thống kê từng file (KEEP/TRIM/SPLIT/REJECT, Mean Op Len, Comma %, NEG/NEU/POS) và liệt kê các câu khó (REJECT, KEEP >= 10 tok, POS/NEU, SPLIT phức tạp) để tôi tự recheck trước khi push 1 lần lên GitHub!
```

### 4.2. Lệnh PowerShell kiểm lỗi & chấm IAA 1 lần cho cả `test_118` + `dev_146`

```powershell
# 1) Tự kiểm lỗi trước khi push (thay thuan hoặc hung):
D:\SE363_RAWDATA\.venv\Scripts\python.exe scripts/dataset/validate_and_score_stage6.py --validate data/audit/v2_reannotation/hung/test_118_hung.jsonl
D:\SE363_RAWDATA\.venv\Scripts\python.exe scripts/dataset/validate_and_score_stage6.py --validate data/audit/v2_reannotation/hung/dev_146_hung.jsonl

# 2) Khi CẢ 2 ĐÃ PUSH XONG test_118 + dev_146 -> Chấm IAA 1 lần cho cả 2 tập:
D:\SE363_RAWDATA\.venv\Scripts\python.exe scripts/dataset/validate_and_score_stage6.py --score-iaa --split test
D:\SE363_RAWDATA\.venv\Scripts\python.exe scripts/dataset/validate_and_score_stage6.py --score-iaa --split dev
```

### 4.3. Prompt chuẩn Bước 3 (GĐ `[7]`) — Dành cho Hưng + Agent B (Expert QC `200` câu `train`, chuẩn `ACCEPT` / `REVISE`)

```text
VAI TRÒ: Bạn là Chuyên gia Hậu kiểm Chất lượng Độc lập (Independent Expert QC Auditor — RadiNet GĐ [7]).
NGƯỜI HẬU KIỂM: hung (độc lập, khách quan, đối chiếu nghiêm ngặt theo đúng Guideline v2.3-final ĐÃ ĐÓNG BĂNG).

TỆP ĐƯỢC PHÉP ĐỌC:
1) Guideline ĐÓNG BĂNG DUY NHẤT: documents/dataset_pipeline_v2/CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md (v2.3-final)
2) Lô mẫu QC 200 câu đầu vào: data/audit/v2_reannotation/queues/qc_200_from_train.jsonl (QC_001..QC_200)

NHIỆM VỤ:
- Đọc kỹ TỪNG CÂU (200 câu, KHÔNG rút gọn) cùng bộ nhãn đề xuất của Thuận (`thuan_triplets_readable`, `thuan_triplets_semeval_v2`) và đối chiếu với `v2.3-final`.
- Gắn ĐÚNG 1 trong 2 nhãn quyết định (`qc_verdict`) — TUYỆT ĐỐI KHÔNG dùng chữ "CORRECT":
  1) "ACCEPT" : Nhãn của Thuận đã đạt chuẩn `v2.3-final` → giữ nguyên `revised_triplets_semeval_v2 = thuan_triplets_semeval_v2`, `revised_triplets_readable = thuan_triplets_readable`, `error_type = null`, `qc_comment = "Đạt chuẩn v2.3-final"`.
  2) "REVISE" : CHỈ gắn khi phát hiện LỖI SAI LUẬT THẬT SỰ theo `v2.3-final` (sai cực tính NEG/NEU/POS, sót địa danh/Mẫu 4, kéo dính dấu phẩy sai luật, sai Empty Gate `[]`, sai chỉ số 0-based — KHÔNG bắt bẻ cảm tính khi cả hai cách diễn đạt đều hợp lệ). Khi gắn "REVISE", bắt buộc điền:
     - `error_type`: 1 giá trị trong {"ASPECT", "OPINION_BOUNDARY", "SPLIT", "POLARITY", "EMPTY_GATE", "INDEX", "MULTIPLE"}
     - `qc_comment`: lý do cụ thể căn cứ điều khoản nào trong `v2.3-final` (<= 25 từ)
     - `revised_triplets_semeval_v2` & `revised_triplets_readable`: bộ nhãn đã hiệu chỉnh, tính chỉ số 0-based bằng Python (`tokens = text.split()`) và kiểm tra Reverse Assertion 100%.
- TUYỆT ĐỐI KHÔNG sửa ký tự nào của `text`, `qc_id`, `queue_id`, `record_id`.
- Lưu đủ 200 dòng JSONL vào: data/audit/v2_reannotation/hung/qc_200_hung_review.jsonl
  (mỗi dòng gồm đủ các trường: qc_id, queue_id, record_id, text, qc_verdict, error_type, qc_comment, revised_triplets_semeval_v2, revised_triplets_readable).
- BẮT BUỘC chạy lệnh kiểm lỗi tự động đạt ERROR = 0 trước khi báo cáo:
  D:\SE363_RAWDATA\.venv\Scripts\python.exe scripts/dataset/validate_and_score_stage7_qc.py --validate data/audit/v2_reannotation/hung/qc_200_hung_review.jsonl
- Tóm tắt số lượng ACCEPT vs REVISE, tỷ lệ Revision Rate (%), và liệt kê chi tiết TẤT CẢ các câu gắn REVISE để Hưng tự rà lại lần cuối trước khi push lên GitHub!
```

---

## 5. MẪU TIN NHẮN COPY-PASTE GỬI HƯNG — BƯỚC 3 (GĐ `[7]` EXPERT QC `200` CÂU)

> *"Hưng ơi, mình đã chốt xong 100% GĐ `[6]` (toàn bộ `1,168` câu `train` + `5` ca drift Stage-0, `ERROR = 0`) và đã rút sẵn lô mẫu phân tầng **GĐ `[7]` — Expert QC `200` câu** push lên GitHub rồi nha!*  
> *Đây là bước hậu kiểm cuối cùng để khóa Dataset `RadiNet v2.0 Clean`. Hưng `git pull origin main` về và làm theo đúng hướng dẫn Bước 3 trong `documents/dataset_pipeline_v2/HUONG_DAN_THUC_HIEN_GIAI_DOAN_6_CHUAN_HOA_1432_CAU.md` (có sẵn Prompt copy-paste Mục 4.3 cho Agent B):*  
> *- **Đọc đầu vào:** `data/audit/v2_reannotation/queues/qc_200_from_train.jsonl` (`200` câu `QC_001..QC_200`) + đối chiếu `CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md` (`v2.3-final 🔒`, không sửa guideline).*  
> *- **Lưu đầu ra (1 file duy nhất):** `data/audit/v2_reannotation/hung/qc_200_hung_review.jsonl` dùng chuẩn 2 nhãn **`ACCEPT`** (đạt chuẩn, giữ nguyên) và **`REVISE`** (chỉ gắn khi có lỗi sai luật thật sự theo `v2.3-final`, ghi rõ `error_type`, `qc_comment` và `revised_triplets_*`).*  
> *- **Kiểm lỗi đạt `ERROR = 0` trước khi push:** `D:\SE363_RAWDATA\.venv\Scripts\python.exe scripts/dataset/validate_and_score_stage7_qc.py --validate data/audit/v2_reannotation/hung/qc_200_hung_review.jsonl`*  
> *Hưng push xong báo mình để mình chấm chỉ số Expert QC Correction/Revision Rate (`< 5.0%` PASS) rồi hợp nhất đóng băng `master_v2_clean_12k7.jsonl` luôn nha!"*
