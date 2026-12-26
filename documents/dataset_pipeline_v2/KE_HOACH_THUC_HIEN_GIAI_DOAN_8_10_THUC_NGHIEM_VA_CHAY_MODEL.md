# KẾ HOẠCH & LỊCH TRÌNH THỰC HIỆN GIAI ĐOẠN `[8]`, `[10]`, `[11]`, `[12]` — THỰC NGHIỆM CHẠY MODEL, SỬA ĐỒ ÁN SE363 & HOÀN THIỆN PAPER

> **Cập nhật:** 27/12/2026 — **Mốc khởi điểm:** Chặng 1 Dataset **`RadiNet v2.0 Clean`** (`[0]–[7], [9]`) đã **HOÀN TẤT 100%** (`commit 666b3d0`, `ERROR = 0`, Expert QC `Raw 3.00% / Confirmed 2.50%` PASS `< 5.0%`, 6 thư mục `data/processed/aste_frozen_v2_*` dùng chung `dev=688` & `test=688` thật sạch).  
> **Phân vai chính đã thống nhất:**
> - **Hưng (`hung`):** Phụ trách **chạy Model / GPU** (retrain các kiến trúc ASTE, CRF/BiLSTM-CRF, Ensemble, Ablation 6 nhánh, Sanity Check `SemEval`, các nhánh Paper `M0–M6` & `H1–H6`), xuất đầy đủ **`test_pred.txt` + `metrics.json`** đẩy vào `results/v2_experiments/`.
> - **Thuận (`thuan`):** Phụ trách **Dữ liệu kiểm định & Phân tích** (mở rộng Định vị `150–200` mẫu 95% CI, gán `200` tin Veracity & chạy Logistic Regression, chạy **Phân tích lỗi `E1–E6`** trên file prediction của Hưng, chuẩn bị tập tăng cường `M0–M6` & nhãn LLM `2,027` câu `H1–H6`, tổng hợp Báo cáo SE363 / Slide / Datasheet & bản thảo Paper).

---

## 1. CHECKLIST TỔNG TIẾN ĐỘ 12 GIAI ĐOẠN (ĐÃ XONG `9/12` — CÒN LẠI `3` GIAI ĐOẠN + BẢO TRÌ)

### ✅ Phần ĐÃ HOÀN THÀNH (`9/12` — KHÔNG làm lại!)
- [x] **GĐ `[0]`–`[4]`, `[9]` (Stage-0 Nền tảng):** Audit 200 câu (`2.50%` drift PASS Gate 1A), bóc `5,457` hashtag, khử `0` near-duplicate `train↔dev↔test`, khóa `split_ids.json`.
- [x] **GĐ `[5]` (Pilot IAA 4 vòng `4 × 100 = 400` câu):** `R4` (`v2.3-final 🔒`) **PASS `7/7` cổng** (`Triplet Strict = 85.80%`, `IoU≥0.5 = 92.61%`, `test Strict = 85.39%`), Hình 1 `iaa_4rounds_learning_curve.png`.
- [x] **GĐ `[6]` (Chuẩn hóa `1,432` câu + `5` ca drift Stage-0):** Chấm kép độc lập `test_118` (`87.03%`) & `dev_146` (`85.28%`), khóa vàng 100%, chuẩn hóa `1,168` câu `train` (`41/41` khớp R4, `0` mâu thuẫn, `ERROR = 0`).
- [x] **GĐ `[7]` (Expert QC `200` câu & Đóng băng `RadiNet v2.0 Clean`):** Hưng hậu kiểm đạt **Raw `3.00%` / Confirmed `2.50%` (PASS `< 5.0%`)**; xuất `master_v2_clean_12k7.jsonl` + **6 thư mục `data/processed/aste_frozen_v2_*`** (`ERROR = 0`, kiểm toán độc lập 7 lớp PASS 100%, dấu phẩy phi thập phân giảm `13.09% → 0.28%`); đã xuất PDF báo cáo gửi Thầy Nguyễn Ngọc Quí ([`BaoCao_QuyTrinh_ChuanHoa_Dataset_RadiNet_v2.pdf`](BaoCao_QuyTrinh_ChuanHoa_Dataset_RadiNet_v2.pdf)).

### 🟡 Phần CÒN LẠI CẦN TRIỂN KHAI (`GĐ [8], [10], [11], [12]`)
Chia làm **3 Đợt rõ ràng** — hoàn thành dứt điểm **Đợt A** là đủ 100% góp ý ngày 22/12 để nộp lại Đồ án SE363 cho Thầy; nối tiếp **Đợt B** là đủ 100% bảng/hình cho bài báo quốc tế!

---

## 2. ĐỢT A — BẮT BUỘC SỬA ĐỒ ÁN SE363 THEO GÓP Ý THẦY (CHẠY SONG SONG HƯNG & THUẬN • 5–6 NGÀY)

> **Quy ước xuất kết quả BẮT BUỘC cho Hưng (để KHÔNG bao giờ phải train lại!):**
> 1. **Chỉ dùng dữ liệu từ `data/processed/aste_frozen_v2_*/`** (tuyệt đối không dùng thư mục `v1` cũ trừ khi chạy đối chứng `v1` vs `v2` có ghi nhãn rõ!). Cả 6 thư mục `v2` đều dùng chung 1 bộ `dev=688` (`SHA-256: d1200069...`) & `test=688` (`SHA-256: 9546bb2e...`).
> 2. **Mỗi lần chạy xong 1 mô hình/nhánh, lưu đủ 2 file vào `results/v2_experiments/`:**
>    - `<run_id>_metrics.json`: ghi đủ `Triplet Strict F1`, `Triplet IoU≥0.5 F1`, `Aspect F1`, `Opinion Strict/IoU-50 F1`, **F1 riêng từng lớp `POS / NEU / NEG`**, `Empty F1`, `seed`, `train_time`.
>    - **`<run_id>_test_pred.txt`** (đúng 688 dòng định dạng SemEval-V2 `text####[(a, o, 'POL'), ...]`) → để Thuận chạy **Phân tích lỗi `E1–E6`**, **Paired Bootstrap `10,000` lần** và ghép **Ensemble `PhoBERT + BARTpho`** mà không cần GPU!

### Luồng của HƯNG (Chạy Model & GPU — Ưu tiên #2, #3, #4 của Thầy)

- [ ] **Task H-A1 — Bảng kết quả chính duy nhất trên `RadiNet v2.0 Clean` (Ưu tiên #2 Thầy):**
  - Chạy lại **4–5 mô hình cốt lõi** trên **`aste_frozen_v2_real_plus_allsyn`** *(và chạy kèm mốc `aste_frozen_v2_real_only` cho 2 mô hình chính để so `Real-only` vs `Real+AllSyn`)*:
    1. `PhoBERT-base-v2` *(tái sử dụng `scripts/training/train_phobert_aste.py` / `tune_and_train_phobert.py`)*
    2. `XLM-R-base` *(tái sử dụng `scripts/training/train_xlm_roberta_aste.py`)*
    3. `BARTpho-syllable` *(tái sử dụng `scripts/training/train_bartpho_syllable_base.py`)*
    4. `mT5-base` *(tái sử dụng `scripts/training/train_mt5_aste.py`)*
    5. `Heuristic` / `LLM zero-few-shot` *(tái sử dụng `scripts/benchmarks/benchmark_heuristic_baseline.py` & `benchmark_llm_eval.py`)*
  - **Đầu ra:** `results/v2_experiments/main_table/{model}_{real_only|allsyn}_{metrics.json, test_pred.txt}` + đối chiếu trực tiếp mức tăng `v1-frozen` (`PhoBERT 44.27%`) → `v2.0 Clean`. *(Lưu ý: ưu tiên chạy đa seed `3–5` seeds nếu kịp GPU, tối thiểu `seed=42` chuẩn hóa trước để chốt bảng nhanh!)*

- [ ] **Task H-A2 — Bổ sung mô hình tuần tự truyền thống & Ensemble (Ưu tiên #3 Thầy):**
  - **CRF hoặc BiLSTM-CRF** (mới: `scripts/training/train_bilstm_crf_aste.py`): trích xuất BIO cho Aspect/Opinion + phân loại cặp cực tính trên đúng `aste_frozen_v2_real_only` & `aste_frozen_v2_real_plus_allsyn`.
  - **Ensemble `PhoBERT + BARTpho`** (mới: `scripts/benchmarks/evaluate_ensemble_phobert_bartpho.py`): kết hợp trực tiếp từ `phobert_test_pred.txt` & `bartpho_test_pred.txt` (thử 2 chiến lược: *IoU≥0.5 Voting/Intersection* + *Union-Confidence Re-ranking*, tune ngưỡng trên `dev=688`, báo kết quả trên `test=688`).
  - **Đầu ra:** `results/v2_experiments/classic_and_ensemble/{bilstm_crf, ensemble_phobert_bartpho}_{metrics.json, test_pred.txt}`.

- [ ] **Task H-A3 — Bảng Ablation làm giàu dữ liệu & F1 riêng `POS / NEU / NEG` (Ưu tiên #4 Thầy):**
  - Chạy **đủ 6 thư mục `aste_frozen_v2_*`** trên **ít nhất 2 mô hình đại diện** (`PhoBERT-base-v2` + `BARTpho-syllable` hoặc `XLM-R-base`):
    1. `aste_frozen_v2_real_only` (`5,504`)
    2. `aste_frozen_v2_ablation_cda` (`6,390`)
    3. `aste_frozen_v2_ablation_expert` (`7,987`)
    4. `aste_frozen_v2_ablation_phase4` (`8,004`)
    5. `aste_frozen_v2_real_plus_v3syn` (`8,873`)
    6. `aste_frozen_v2_real_plus_allsyn` (`11,373`)
  - **Đầu ra:** `results/v2_experiments/ablation_6dirs/` — bảng đầy đủ `Strict F1`, `IoU≥0.5 F1`, **`POS F1`**, **`NEU F1`**, **`NEG F1`** cho từng cấu hình!

---

### Luồng của THUẬN (Chạy song song — KHÔNG phải chờ Hưng train xong!)

- [ ] **Task T-A1 — Mở rộng kiểm tra Định vị lên `150–200` bài đăng thật + 95% Wilson CI (Ưu tiên #5 Thầy):**
  - Trích ngẫu nhiên **`180–200` bài đăng ngập thật** (phân tầng `News` / `Social`, không lấy lại `16` mẫu cũ bị Thầy nhận xét quá nhỏ), gán nhãn tọa độ/địa chỉ chuẩn theo đúng schema [`data/processed/geolocation_review_sample.jsonl`](../../data/processed/geolocation_review_sample.jsonl).
  - Chạy [`scripts/evaluate_geolocation.py`](../../scripts/evaluate_geolocation.py) (bổ sung tính **khoảng tin cậy 95% Wilson CI** + phân rã sai số theo `Street / Ward / District / Landmark`).
  - **Đầu ra:** `data/audit/geolocation_eval_200.jsonl` & `results/v2_experiments/geolocation_200_ci.json`.

- [ ] **Task T-A2 — Kiểm định trọng số Veracity bằng Logistic Regression trên `200` tin thật/giả (Mục 3.5 Thầy):**
  - Lấy mẫu **`200` tin** (cân bằng tin ngập thật vs. tin giả/nhiễu/ngoài TP.HCM/cũ đăng lại), gán nhãn `is_real_flood ∈ {0, 1}`.
  - Trích 3 đặc trưng `(content_score, weather_score, consensus_score)` từ [`pipeline/veracity_checker.py`](../../pipeline/veracity_checker.py), viết script `scripts/eval/evaluate_veracity_logreg.py` huấn luyện **Logistic Regression (5-fold Stratified CV)** → so trực tiếp `Precision / Recall / F1 / ROC-AUC` với bộ trọng số đặt tay **`0.40 / 0.35 / 0.25`**.
  - **Đầu ra:** `data/audit/veracity_eval_200.jsonl` & `results/v2_experiments/veracity_logreg_200.json`.

- [ ] **Task T-A3 — Chuẩn bị sẵn bộ công cụ Phân tích lỗi `E1–E6` & Paired Bootstrap (sẵn sàng chạy ngay khi Hưng nộp `test_pred.txt`!):**
  - Viết script `scripts/eval/error_analysis_aste.py` nhận vào `aste_frozen_v2_real_only/test_triplets.txt` (`688` câu) + bất kỳ `*_test_pred.txt` nào của Hưng → tự xuất:
    - Phân rã 6 nhóm lỗi `E1–E6` (`%`, xem bảng định nghĩa tường minh ở **Mục 5.1**)
    - Đường cong F1 theo độ dài Opinion (`1–2`, `3–4`, `5–7`, `8+` tok) & Có/Không dấu phẩy
    - Lát cắt `News` vs. `Social` & `Prefix DOC_FALLBACK` vs. `Non-Prefix`
    - Confusion Matrix 3 cực tính (`NEG / NEU / POS`) + Top 12 Case Studies + **Paired Bootstrap (`10,000` lần, Koehn 2004)** tính `p-value` kiểm định ý nghĩa thống kê!
  - **Đầu ra:** `scripts/eval/error_analysis_aste.py` → `results/v2_experiments/error_analysis_before_aug.json` & **Hình 2 + Bảng 7/8**.

---

## 3. ĐỢT B — CHUỖI THỰC NGHIỆM CHUYÊN SÂU CHO PAPER (BƯỚC `2.1 → 2.4` • 7–10 NGÀY)

*(Chạy ngay sau khi chốt xong Đợt A — mọi ký hiệu `E1–E6`, `M0–M6`, `H1–H6` đã được giải thích tường minh tại **Mục 5** bên dưới để cả 2 thành viên và AI Agent triển khai đúng kỹ thuật:)*

- [ ] **Bước `2.1` — Phân tích lỗi nền (`E1–E6`) trên `v2.0 Clean`:**
  - **Thuận** chạy `error_analysis_aste.py` trên các `test_pred.txt` từ Task H-A1 → định vị chính xác điểm yếu nhất của mô hình trước làm giàu (`E1–E6`, đặc biệt lớp `POS` & câu dài).
- [ ] **Bước `2.2` — Benchmark 6 phương pháp làm giàu bảo toàn span (`M0–M6`, xem Mục 5.2, điều kiện `KS < 0.25`):**
  - **Thuận:** Sinh dữ liệu `M2` (*Minimal-Edit CDA v2*), `M3` (*Entity Swap + PhoBERT-MLM*), `M4` (*T2S/GenDA Label-to-Text*), `M5` (*LLM + Self-Reflection Verifier*), `M6` (*KS-Gated Mixture*); đo KS-test (`< 0.25`) & chấm **Human Accept-Rate (`100` mẫu/PP)**. *(Lưu ý: `M0` và `M1` đã có sẵn từ `aste_frozen_v2_real_only` & `aste_frozen_v2_ablation_expert`!)*
  - **Hưng:** Train **1–2 mô hình trụ cột** (`PhoBERT-base-v2` + `BARTpho-syllable`) trên từng tập `data/processed/aste_v2_aug_{m1..m6}/` → xuất `metrics.json` & `test_pred.txt` (**Bảng 6 Paper**).
- [ ] **Bước `2.3` — Phân tích lỗi đối chứng (Before vs. After) + English Sanity Check `SemEval 14res/16res`:**
  - **Thuận:** Chạy `error_analysis_aste.py` đối chứng giảm lỗi `E1–E6` trước/sau làm giàu (**Bảng 7 & 8 + Hình 2**).
  - **Hưng:** Chạy nhanh **Sanity Check trên tập chuẩn tiếng Anh `SemEval 14res/16res`** bằng đúng codebase `XLM-R`/`mT5` của nhóm (chứng minh mã huấn luyện không có bug khi đối chiếu với kết quả công bố quốc tế).
- [ ] **Bước `2.4` — Ablation bỏ `2,027` mẫu gán tay vs. LLM Annotation (`H1–H6`, xem Mục 5.3):**
  - **Thuận:** Tách chính xác `2,027` câu `Phase 1 ∪ Phase 2` khỏi `train_5504`, chạy LLM gán nhãn thô (`H5`) + LLM+Verifier (`H6`) cho đúng `2,027` câu đó; đo **chỉ số thực tế có log kiểm chứng** gồm: *(a) Độ khớp nhãn LLM vs. Gold (`Strict/IoU-50 F1`, `Polarity κ`, tỷ lệ lỗi index/verbatim)* và *(b) Tài nguyên máy đo thật từ script (`wall-clock time`, tổng `input/output tokens`, chi phí API quy đổi & tỷ lệ Verifier từ chối — **không ước đoán giờ công gán tay** vì không có log bấm giờ)*.
  - **Hưng:** Train 6 nhánh `H1–H6` trên GPU (trên cùng `dev=688`, `test=688`, kèm `Paired Bootstrap p-value`) → xuất **Bảng 5 Paper**.

---

## 4. ĐỢT C — GĐ `[11]` & `[12]` (ĐÓNG GÓI NỘP LẠI ĐỒ ÁN SE363 & VIẾT PAPER • 3–4 NGÀY)

- [ ] **Task C1 (Hưng + Thuận):** Tích hợp checkpoint mô hình `v2.0 Clean` tốt nhất vào dịch vụ AI `:8001` và kiểm thử End-to-End 1 lượt.
- [ ] **Task C2 (Thuận chủ trì, Hưng rà soát):** Cập nhật **Báo cáo Word/PDF & Slide SE363** (`documents/se363_final_report/`, `drive_submission/`):
  - Đủ bảng IAA (nêu `Triplet Strict F1` trước tiên + ghi rõ Thuận/Hưng) + Expert QC `< 5%`
  - **1 bảng kết quả chính duy nhất** trên `v2.0 Clean` (bỏ toàn bộ số cũ trộn split `70,12%` / `31,99%` / `48,98%`)
  - Kết quả **CRF/BiLSTM-CRF** & **Ensemble `PhoBERT + BARTpho`**
  - **Bảng Ablation 6 nhánh + F1 `POS / NEU / NEG`**
  - **Định vị `150–200` mẫu (95% Wilson CI)** & **Veracity Logistic Regression (`200` tin)**
- [ ] **Task C3 (Thuận + Hưng — Chuẩn Paper):** Hoàn thiện **Datasheet for Datasets**, **Data Statement for NLP v2**, **Protocol Changelog (`GĐ [12]`)**, đăng ký **Zenodo DOI** và viết bản thảo Paper (đủ **8 Bảng + 2 Hình**).

---

## 5. TỪ ĐIỂN TƯỜNG MINH CÁC MÃ THỰC NGHIỆM & THUẬT NGỮ (DÀNH CHO THUẬN, HƯNG & AI AGENT)

> **Mục đích:** Mọi ký hiệu viết tắt (`E1–E6`, `M0–M6`, `H1–H6`) và phép kiểm định thống kê được định nghĩa tường minh ngay tại đây để người làm và AI Agent triển khai chính xác mà không cần dò chéo nhiều tài liệu.

### 5.1. Hệ thống 6 nhóm lỗi nguyên tử `E1–E6` (Error Taxonomy cho `error_analysis_aste.py`)
Mỗi lỗi dự đoán sai (False Negative / False Positive ở mức *Strict Triplet* trên `test = 688` câu) được phân loại tự động vào đúng **1 trong 6 nhóm rời nhau** (tổng `= 100%`):

| Mã lỗi | Tên nhóm lỗi | Điều kiện nhận diện lập trình tự động | Ví dụ minh họa trên miền ngập TP.HCM |
| :-: | :--- | :--- | :--- |
| **`E1`** | **Aspect Boundary / Missing** *(Lỗi địa danh / thực thể)* | Aspect dự đoán không khớp exact với Gold (lệch ranh giới) hoặc bỏ sót hoàn toàn thực thể dù câu có nhãn. | Gold: `cầu Bình Triệu` → Model đoán `Bình Triệu` (thiếu tiền tố `cầu`), hoặc sót tuyến đường thứ 2 trong câu liệt kê 3 đường. |
| **`E2`** | **Opinion Boundary Drift** *(Trượt nhẹ biên Opinion — Near-Miss)* | Aspect đúng exact + Polarity đúng + `IoU(O_pred, O_gold) ≥ 0.50` nhưng không khớp exact 100%. | Gold: `ngập sâu` → Model đoán `đang ngập sâu` hoặc `bị ngập sâu` (dính 1–2 từ rìa thừa). |
| **`E3`** | **Multi-Clause / Comma Truncation** *(Cắt cụt / Kéo nhầm câu dài)* | Aspect đúng nhưng Opinion lệch nặng (`0 < IoU < 0.50`) trên câu có dấu phẩy hoặc nhiều mệnh đề. | Câu nhiều vế ngăn bởi `,`: model cắt cụt mất phần cường độ hoặc kéo lê sang mệnh đề phụ phía sau. |
| **`E4`** | **Multi-Triplet Pairing Mismatch** *(Ghép nhầm cặp A–O)* | Cả `A_pred` và `O_pred` đều có mặt trong Gold của câu đó, nhưng ghép sai cặp `(A_i, O_j)`. | Câu có 2 tuyến đường + 2 trạng thái khác nhau; model nhận đủ cả 2 nhưng nối nhầm `Đường A ↔ Trạng thái B`. |
| **`E5`** | **Polarity Confusion** *(Nhầm cực tính `NEG/NEU/POS`)* | Cả Aspect và Opinion khớp (exact hoặc `IoU ≥ 0.50`), nhưng đoán sai nhãn sắc thái `NEG / NEU / POS`. | Gold: `nguy cơ ngập` (`NEU`, tin dự báo) → Model thấy chữ `ngập` đoán nhầm sang `NEG`; hoặc `không còn ngập` (`POS`) đoán thành `NEG`. |
| **`E6`** | **Empty-Sentence Hallucination / Missed** *(Ảo giác / Sót câu rỗng `[]`)* | Gold là câu rỗng `[]` nhưng model vẫn sinh `≥ 1` triplet (ảo giác), hoặc Gold có nhãn nhưng model trả `[]`. | Câu quảng cáo/ngoài TP.HCM (`gold = []`) nhưng model vẫn trích địa danh và gán `NEG`. |

### 5.2. Sáu phương pháp làm giàu dữ liệu bảo toàn Span `M0–M6` (Bước `2.2`)
**Ràng buộc bắt buộc cho mọi nhánh `M1–M6`:** Chỉ thêm vào tập `train` (`dev=688` và `test=688` giữ nguyên 100% dữ liệu thật); mọi mẫu sinh ra phải đạt `audit_index_integrity.py` **`ERROR = 0`**, không dính hashtag, không dính dấu phẩy tham lam, và độ dài Opinion bám sát phân phối thật (**`KS-statistic < 0.25`** so với `Real Train v2`).

| Mã | Tên phương pháp | Tình trạng & Cách triển khai cụ thể |
| :-: | :--- | :--- |
| **`M0`** | **Real-Only (Control Baseline)** | **Đã có sẵn:** `data/processed/aste_frozen_v2_real_only/` (`5,504` câu thật). Mốc chuẩn để tính mức tăng `ΔF1`. |
| **`M1`** | **Expert Gazetteer Curation** | **Đã có sẵn:** `data/processed/aste_frozen_v2_ablation_expert/` (`+2,483` câu chuyên gia chuẩn từ điển NQ 1685). |
| **`M2`** | **Minimal-Edit CDA v2** *(Tăng cường đối nghịch chỉnh sửa tối tiểu)* | Nâng cấp `scripts/dataset/augment_cda_pos.py`: giữ nguyên câu thật `NEG` & Aspect, chỉ thay đúng span Opinion bằng cụm phục hồi `POS` / cảnh báo `NEU` ngắn `3–6` tok (vd `ngập sâu nửa bánh xe` → `nước đã rút nhanh` `POS`), chữa triệt để lỗi Opinion dài `13.51` tok của `CDA v1`. |
| **`M3`** | **Span-Preserving Entity Swap + PhoBERT-MLM** | Giữ cố định 100% vị trí `[a_idx]` và `[o_idx]`: (a) thay tên đường/phường cùng loại từ từ điển TP.HCM NQ 1685, (b) che `15%` token ngữ cảnh **nằm ngoài span** rồi dùng `vinai/phobert-base-v2` (MLM) điền từ thay thế tự nhiên. |
| **`M4`** | **Label-to-Text Generative Augmentation (T2S / GenDA)** | Lấy các cặp `(Aspect, Opinion, POL)` thật thuộc lớp hiếm `POS`/`NEU`, dùng LLM viết câu tin tức/MXH hoàn toàn mới **chứa nguyên văn 100%** cặp span đó rồi tính lại chỉ số 0-based bằng Python (`ERROR = 0`). |
| **`M5`** | **LLM Generator + Self-Reflection Verifier (Phase 4 v2)** | Bước 1: LLM sinh câu mới đa cực tính + `~8%` câu rỗng `[]` với ràng buộc Opinion ngắn `≤ 6` tok, không dấu phẩy; Bước 2: bộ kiểm chứng độc lập (*Verifier*) rà chéo biên & cực tính, loại bỏ các câu không đạt chuẩn và ghi lại *Verifier Rejection Rate (%)*. |
| **`M6`** | **KS-Gated Best Mixture** *(Tổ hợp tối ưu)* | Ghép Top 2–3 phương pháp đạt `Dev F1` cao nhất và thỏa `KS < 0.25`, thử tỷ lệ pha trộn (`Real : Aug = 1 : 0.3 / 0.5 / 1.0`) để tối đa hóa đồng thời `Triplet Strict F1` và `POS F1`. |

### 5.3. Sáu nhánh thực nghiệm bỏ `2,027` mẫu gán tay vs. LLM `H1–H6` (Bước `2.4`)
Cơ sở từ kho `train_5504`: nhóm gán tay `Phase 1 (500) ∪ Phase 2 (2,000)` đóng góp chính xác **`2,027` câu thật duy nhất**; phần còn lại là **`3,477` câu** (`Phase 3` + bổ sung). Cả 6 nhánh đánh giá trên cùng `dev=688` và `test=688` thật sạch:

| Mã | Tập huấn luyện (`Train`) | Số câu | Mục tiêu kiểm chứng |
| :-: | :--- | :---: | :--- |
| **`H1`** | **Full Real Train** (`2,027` Human `P1∪P2` + `3,477` Rest) | `5,504` | Mốc tham chiếu đầy đủ dữ liệu thật. |
| **`H2`** | **Drop 2k Human** (Chỉ giữ `3,477` Rest, bỏ hoàn toàn `2,027` câu gán tay) | `3,477` | Đo trực tiếp mức sụt giảm khi loại bỏ nhóm mẫu gán tay (Góp ý #4 Thầy). |
| **`H3`** | **Replace 2k by LLM** (`3,477` Rest + `2,027` câu đó gán lại bằng LLM+Verifier) | `5,504` | **Kiểm soát đồng kích thước (`5,504` vs `5,504`):** tách biệt chất lượng nhãn Human vs. LLM khỏi yếu tố mất số lượng mẫu. |
| **`H4`** | **Pure Human 2k** (Chỉ train trên đúng `2,027` câu `P1∪P2` nhãn người/chuẩn v2) | `2,027` | Đối đầu 1-vs-1 trực tiếp với `H5` & `H6` trên cùng `2,027` văn bản gốc. |
| **`H5`** | **Pure LLM-Raw 2k** (Cùng `2,027` câu đó do LLM gán trực tiếp theo `v2.3-final`) | `2,027` | Đo hiệu năng và độ nhiễu nhãn của LLM gán thô (không qua bộ lọc sửa biên). |
| **`H6`** | **Pure LLM + Verifier 2k** (`H5` đi qua bộ lọc kiểm chứng tự động + biên `v2.3-final`) | `2,027` | Đo mức thu hẹp khoảng cách với `H4` khi có tầng Verifier; ghi log thật về thời gian chạy, tổng token & chi phí API (không phỏng đoán giờ công người). |

### 5.4. Giải thích nhanh các phép kiểm định thống kê & thuật ngữ dùng trong Đợt A–B
- **Paired Bootstrap (`10,000` lần, Koehn 2004):** Lấy mẫu lại có hoàn lại `688` câu `test` lặp `10,000` lần từ 2 file `test_pred.txt` để tính **`p-value`** — chứng minh mô hình A vượt mô hình B có ý nghĩa thống kê thật (`p < 0.05`), không phải do ngẫu nhiên; chạy CPU ~3 giây.
- **Wilson 95% Confidence Interval (CI):** Khoảng tin cậy 95% chuẩn thống kê cho tỷ lệ chính xác (dùng cho Expert QC `N=200` và Định vị `N=150–200`, thay vì chỉ báo 1 con số điểm trên mẫu nhỏ).
- **KS-test (Kolmogorov–Smirnov statistic):** Đo khoảng cách giữa phân phối độ dài Opinion của tập tăng cường (`M1–M6`) với phân phối của `Real Train` (`0` = giống hệt, `1` = lệch hoàn toàn; yêu cầu **`KS < 0.25`** để tránh làm lệch biên mô hình như `CDA v1` từng bị `KS = 0.78`).
- **English Sanity Check (`SemEval 14res/16res`):** Chạy chính codebase huấn luyện của nhóm trên 2 bộ chuẩn ASTE tiếng Anh nổi tiếng (`14res`, `16res`) để chứng minh kết quả khớp chuẩn công bố quốc tế và mã huấn luyện hoàn toàn chính xác.
- **Veracity Logistic Regression (`5-fold CV`):** Huấn luyện mô hình hồi quy logistic trên 3 điểm thành phần `(content_score, weather_score, consensus_score)` từ `200` tin thật/giả có nhãn để so khách quan trọng số học từ dữ liệu với bộ trọng số đặt tay `0.40 / 0.35 / 0.25`.

---

## 6. MẪU TIN NHẮN COPY-PASTE GỬI HƯNG ĐỂ TRIỂN KHAI ĐỢT A

> *"Hưng ơi, Chặng 1 Dataset `RadiNet v2.0 Clean` xong 100% và mình đã làm xong file PDF báo cáo để gửi Thầy Quí rồi nha! Hưng `git pull origin main` về (commit mới nhất có đủ 6 thư mục `data/processed/aste_frozen_v2_*` và kế hoạch chi tiết GĐ `[8]–[12]` ở `documents/dataset_pipeline_v2/KE_HOACH_THUC_HIEN_GIAI_DOAN_8_10_THUC_NGHIEM_VA_CHAY_MODEL.md`).*  
> *Mình đã chia lịch trình Đợt A (ưu tiên để nộp lại đồ án SE363 theo góp ý Thầy) cực gọn cho tụi mình chạy song song luôn:*  
> *- **Phần của Hưng (chạy model / GPU trên bộ `aste_frozen_v2_*`):**  *
>   *1. **H-A1:** Re-train bảng chính 4–5 mô hình (`PhoBERT-base-v2`, `XLM-R-base`, `BARTpho-syllable`, `mT5-base`, `Heuristic/LLM`) trên `aste_frozen_v2_real_plus_allsyn` & `aste_frozen_v2_real_only`.*  
>   *2. **H-A2:** Code & chạy thêm **CRF/BiLSTM-CRF** và ghép **Ensemble `PhoBERT + BARTpho`**.*  
>   *3. **H-A3:** Chạy **Bảng Ablation đủ 6 thư mục `aste_frozen_v2_*`** (nhớ log đầy đủ **F1 riêng từng lớp `POS / NEU / NEG`**).*  
>   *⚠️ **Lưu ý siêu quan trọng:** Mỗi lần chạy xong 1 model, Hưng nhớ lưu lại file dự đoán trên tập test (`<run_id>_test_pred.txt`, 688 dòng SemEval-V2) kèm `metrics.json` vào `results/v2_experiments/` rồi push lên để mình lấy ghép Ensemble, chạy Bootstrap và chạy Phân tích lỗi `E1–E6` mà không cần chạy lại GPU nha!*  
> *- **Phần của mình chạy song song:** Gán `150–200` mẫu kiểm định **Định vị (95% CI)**, gán `200` tin thật/giả chạy **Logistic Regression Veracity**, và viết sẵn script **Phân tích lỗi `E1–E6`** chờ lấy file `test_pred.txt` của Hưng về chạy liền! Xong Đợt A tụi mình qua Đợt B (6 PP làm giàu `M0–M6` + Ablation bỏ 2k mẫu gán tay vs LLM) là đủ toàn bộ bảng cho Paper luôn!"*
