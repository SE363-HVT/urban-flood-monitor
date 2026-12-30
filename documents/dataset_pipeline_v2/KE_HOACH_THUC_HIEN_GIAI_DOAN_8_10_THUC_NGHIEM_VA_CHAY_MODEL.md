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

- [x] **Task H-A1 — Bảng kết quả chính duy nhất trên `RadiNet v2.0 Clean` (Ưu tiên #2 Thầy):**
  - Chạy lại **4–5 mô hình cốt lõi** trên **`aste_frozen_v2_real_plus_allsyn`** *(và chạy kèm mốc `aste_frozen_v2_real_only` cho 2 mô hình chính để so `Real-only` vs `Real+AllSyn`)*:
    1. `PhoBERT-base-v2` *(tái sử dụng `scripts/training/train_phobert_aste.py` / `tune_and_train_phobert.py`)*
    2. `XLM-R-base` *(tái sử dụng `scripts/training/train_xlm_roberta_aste.py`)*
    3. `BARTpho-syllable` *(tái sử dụng `scripts/training/train_bartpho_syllable_base.py`)*
    4. `mT5-base` *(tái sử dụng `scripts/training/train_mt5_aste.py`)*
    5. `Heuristic` / `LLM zero-few-shot` *(tái sử dụng `scripts/benchmarks/benchmark_heuristic_baseline.py` & `benchmark_llm_eval.py`)*
  - **Đầu ra:** `results/v2_experiments/main_table/{model}_{real_only|allsyn}_{metrics.json, test_pred.txt}` + đối chiếu trực tiếp mức tăng `v1-frozen` (`PhoBERT 44.27%`) → `v2.0 Clean`. *(Lưu ý: ưu tiên chạy đa seed `3–5` seeds nếu kịp GPU, tối thiểu `seed=42` chuẩn hóa trước để chốt bảng nhanh!)*

- [x] **Task H-A2 — Bổ sung mô hình tuần tự truyền thống & Ensemble (Ưu tiên #3 Thầy):**
  - **CRF hoặc BiLSTM-CRF** (mới: `scripts/training/train_bilstm_crf_aste.py`): trích xuất BIO cho Aspect/Opinion + phân loại cặp cực tính trên đúng `aste_frozen_v2_real_only` & `aste_frozen_v2_real_plus_allsyn`.
  - **Ensemble `PhoBERT + BARTpho`** (mới: `scripts/benchmarks/evaluate_ensemble_phobert_bartpho.py`): kết hợp trực tiếp từ `phobert_test_pred.txt` & `bartpho_test_pred.txt` (thử 2 chiến lược: *IoU≥0.5 Voting/Intersection* + *Union-Confidence Re-ranking*, tune ngưỡng trên `dev=688`, báo kết quả trên `test=688`).
  - **Đầu ra:** `results/v2_experiments/classic_and_ensemble/{bilstm_crf, ensemble_phobert_bartpho}_{metrics.json, test_pred.txt}`.

- [x] **Task H-A3 — Bảng Ablation làm giàu dữ liệu & F1 riêng `POS / NEU / NEG` (Ưu tiên #4 Thầy):**
  - Chạy **đủ 6 thư mục `aste_frozen_v2_*`** trên **ít nhất 2 mô hình đại diện** (`PhoBERT-base-v2` + `BARTpho-syllable` hoặc `XLM-R-base`):
    1. `aste_frozen_v2_real_only` (`5,504`)
    2. `aste_frozen_v2_ablation_cda` (`6,390`)
    3. `aste_frozen_v2_ablation_expert` (`7,987`)
    4. `aste_frozen_v2_ablation_phase4` (`8,004`)
    5. `aste_frozen_v2_real_plus_v3syn` (`8,873`)
    6. `aste_frozen_v2_real_plus_allsyn` (`11,373`)
  - **Đầu ra:** `results/v2_experiments/ablation_6dirs/` — bảng đầy đủ `Strict F1`, `IoU≥0.5 F1`, **`POS F1`**, **`NEU F1`**, **`NEG F1`** cho từng cấu hình!

---

### Luồng của THUẬN (Chạy song song — ĐÃ HOÀN TẤT `3/3` TASK ĐỢT A! ✅)

- [x] **Task T-A1 — Mở rộng kiểm tra Định vị lên `200` bài đăng thật + 95% Wilson CI & Vá lỗi gốc hệ thống (Ưu tiên #5 Thầy):** *(HOÀN THÀNH + ĐÃ TÍCH HỢP HỆ THỐNG `v1 → v2`)*
  - Tập chuẩn mù **`200` bài ngập thật** (`60 News + 140 Social`, `seed=42`, loại trừ `16` mẫu cũ) → [`data/audit/geolocation_eval_200.jsonl`](../../data/audit/geolocation_eval_200.jsonl); nâng cấp [`scripts/evaluate_geolocation.py`](../../scripts/evaluate_geolocation.py).
  - **Đã vá tận gốc & tích hợp trực tiếp** trong [`core/road_geometry.py`](../../core/road_geometry.py) & [`core/gazetteer.py`](../../core/gazetteer.py) (chiếu tim đường OSM `≤ 1,5 km` quanh điểm neo, phân vùng nội bộ đủ 3 cụm Đại đô thị TP.HCM `TP.HCM cũ / Bình Dương cũ / BR-VT cũ` **không chặn Bình Dương hay BR-VT** mà phân giải đúng vùng cho đường trùng tên, chặn triệt để `28 → 0` ca nhảy xa `2–129 km`, tự động khóa `54` từ khóa phường/xã trùng tên cách nhau `> 3 km`, tách quận cũ khỏi phường mới, diệt `"Đường Ở"`, bảo toàn điểm nóng POI & chuẩn hóa `TP.` / `Nam Bộ`).
  - **Kết quả đối chứng `v1 → v2`** ([`v1_before_fix.json`](../../results/v2_experiments/geolocation_200_ci_v1_before_fix.json) → [`geolocation_200_ci.json`](../../results/v2_experiments/geolocation_200_ci.json)): **Level Accuracy `78.00% → 96.50%` (`[92.95, 98.29]`, vượt Baseline `93.00%`)**, **Road Accuracy `80.00% → 97.50%` (`[87.12, 99.56]`, vượt Baseline `+15.00%`)**, **On-Centerline `100.00%` (`43/43`)**, **`0` ca nhảy xa `> 1.5 km` toàn DB** (`67/67` unit tests toàn hệ thống + E2E 3 cụm PASS).

- [x] **Task T-A2 — Kiểm định trọng số Veracity bằng Logistic Regression `5-fold Stratified CV` (`200` tin) & Hiệu chuẩn hệ thống (Mục 3.5 Thầy):** *(HOÀN THÀNH + ĐÃ TÍCH HỢP HỆ THỐNG `v1 → v2`)*
  - Tập cân bằng **`200` tin thật/giả từ `data/raw/episodes/`** → [`data/audit/veracity_eval_200.jsonl`](../../data/audit/veracity_eval_200.jsonl); script [`scripts/eval/evaluate_veracity_logreg.py`](../../scripts/eval/evaluate_veracity_logreg.py) (đối soát Open-Meteo Archive thật + đồng thuận 60 phút không rò rỉ tương lai + Paired Bootstrap `10,000` lần).
  - **Đã nâng cấp & tích hợp trực tiếp** [`pipeline/event_processor.py`](../../pipeline/event_processor.py) & [`pipeline/veracity_checker.py`](../../pipeline/veracity_checker.py) (chặn 1975/lễ hội/BĐS/ngoại tỉnh, tách tin chính sách/dự báo `122/159 điểm` & `10.000 tỷ`, hiệu chuẩn `content_score` ngữ nghĩa & **tích hợp trực tiếp mô hình xác suất Logistic Regression `calibrated_logistic_cv5_v2` vào `VeracityChecker.verify_event()`** + chặn cứng `rejected` khi `content_score ≤ 0.20`).
  - **Kết quả đối chứng `v1 → v2`** ([`v1_before_fix.json`](../../results/v2_experiments/veracity_logreg_200_v1_before_fix.json) → [`veracity_logreg_200.json`](../../results/v2_experiments/veracity_logreg_200.json)): **LogReg 3 đặc trưng (5-fold CV) nhảy từ `F1 72.30% / AUC 0.7329 / Brier 0.2078` → `F1 95.43% (96.59% CV-tuned) / AUC 0.9826 / Brier 0.0347`** (`Acc 95.50% [91.67, 97.61]`), vượt ngưỡng cứng cũ `≥ 0.75` tới **`+41.81%` F1 (`p < 0.0001`)**; ngưỡng Handcrafted hiệu chuẩn `≥ 0.65` tăng từ `45.07% → 87.78%` F1 (`P = 98.75%`).

- [x] **Task T-A3 — Chuẩn bị sẵn bộ công cụ Phân tích lỗi `E1–E6` & Paired Bootstrap (sẵn sàng chạy ngay khi Hưng nộp `test_pred.txt`!):** *(HOÀN THÀNH)*
  - Viết hoàn chỉnh [`scripts/eval/error_analysis_aste.py`](../../scripts/eval/error_analysis_aste.py) + bộ kiểm thử đơn vị [`tests/test_error_analysis_aste.py`](../../tests/test_error_analysis_aste.py) (**`8/8` test PASS** trong `0.03s`, bảo đảm `sum(E1..E6) = 100.0%` và mọi bin độ dài nằm chặt trong `[0, 100%]`).
  - Đã chạy kiểm chứng toàn trình trên `test_triplets.txt` (`688` câu thật) bằng mô hình nền Heuristic `v2.0 Clean` ([`scripts/benchmarks/export_heuristic_v2_pred.py`](../../scripts/benchmarks/export_heuristic_v2_pred.py)) → xuất [`results/v2_experiments/heuristic_v2_real_only_test_pred.txt`](../../results/v2_experiments/heuristic_v2_real_only_test_pred.txt) (`Strict F1 = 20.81% [18.30, 23.48]`, `IoU≥0.5 F1 = 33.84%`) và báo cáo mẫu [`error_analysis_heuristic_baseline_v2.json`](../../results/v2_experiments/error_analysis_heuristic_baseline_v2.json) + [`.md`](../../results/v2_experiments/error_analysis_heuristic_baseline_v2.md). Khi Hưng nộp bất kỳ `*_test_pred.txt` nào, chỉ cần chạy 1 lệnh là xuất ngay Bảng 7, Bảng 8, Hình 2 & Paired Bootstrap `p-value` trong ~3 giây!

---

## 3. ĐỢT B — CHUỖI THỰC NGHIỆM CHUYÊN SÂU CHO PAPER (BƯỚC `2.1 → 2.4` • 7–10 NGÀY)

*(Chạy ngay sau khi chốt xong Đợt A — mọi ký hiệu `E1–E6`, `M0–M6`, `H1–H6` đã được giải thích tường minh tại **Mục 5** bên dưới để cả 2 thành viên và AI Agent triển khai đúng kỹ thuật:)*

- [x] **Bước `2.1` — Phân tích lỗi nền (`E1–E6`) trên `v2.0 Clean`:**
  - **Thuận** chạy `error_analysis_aste.py` trên các `test_pred.txt` từ Task H-A1 → định vị chính xác điểm yếu nhất của mô hình trước làm giàu (`E1–E6`, đặc biệt lớp `POS` & câu dài).
- [x] **Bước `2.2` — Benchmark 6 phương pháp làm giàu bảo toàn span (`M0–M6`, xem Mục 5.2, điều kiện `KS < 0.25`):**
  - **Thuận:** Sinh dữ liệu `M2` (*Minimal-Edit CDA v2*), `M3` (*Entity Swap + PhoBERT-MLM*), `M4` (*T2S/GenDA Label-to-Text*), `M5` (*LLM + Self-Reflection Verifier*), `M6` (*KS-Gated Mixture*); đo KS-test (`< 0.25`) & chấm **Human Accept-Rate (`100` mẫu/PP)**. *(Lưu ý: `M0` và `M1` đã có sẵn từ `aste_frozen_v2_real_only` & `aste_frozen_v2_ablation_expert`!)*
  - **Hưng:** Train **1–2 mô hình trụ cột** (`PhoBERT-base-v2` + `BARTpho-syllable`) trên từng tập `data/processed/aste_v2_aug_{m1..m6}/` → xuất `metrics.json` & `test_pred.txt` (**Bảng 6 Paper**).
- [x] **Bước `2.3` — Phân tích lỗi đối chứng (Before vs. After) + English Sanity Check `SemEval 14res/16res`:**
  - **Thuận:** Chạy `error_analysis_aste.py` đối chứng giảm lỗi `E1–E6` trước/sau làm giàu (**Bảng 7 & 8 + Hình 2**).
  - **Hưng:** Chạy nhanh **Sanity Check trên tập chuẩn tiếng Anh `SemEval 14res/16res`** bằng đúng codebase `XLM-R`/`mT5` của nhóm (chứng minh mã huấn luyện không có bug khi đối chiếu với kết quả công bố quốc tế).
- [x] **Bước `2.4` — Ablation bỏ `2,027` mẫu gán tay vs. LLM Annotation (`H1–H6`, xem Mục 5.3):**
  - **Thuận:** Tách chính xác `2,027` câu `Phase 1 ∪ Phase 2` khỏi `train_5504`, chạy LLM gán nhãn thô (`H5`) + LLM+Verifier (`H6`) cho đúng `2,027` câu đó; đo **chỉ số thực tế có log kiểm chứng** gồm: *(a) Độ khớp nhãn LLM vs. Gold (`Strict/IoU-50 F1`, `Polarity κ`, tỷ lệ lỗi index/verbatim)* và *(b) Tài nguyên máy đo thật từ script (`wall-clock time`, tổng `input/output tokens`, chi phí API quy đổi & tỷ lệ Verifier từ chối — **không ước đoán giờ công gán tay** vì không có log bấm giờ)*.
  - **Hưng:** Train 6 nhánh `H1–H6` trên GPU (trên cùng `dev=688`, `test=688`, kèm `Paired Bootstrap p-value`) → xuất **Bảng 5 Paper**.

---

## 4. ĐỢT C — GĐ `[11]` & `[12]` (ĐÓNG GÓI NỘP LẠI ĐỒ ÁN SE363 & VIẾT PAPER • 3–4 NGÀY)

- [x] **Task C1 (Hưng + Thuận):** Tích hợp checkpoint mô hình `v2.0 Clean` tốt nhất vào dịch vụ AI `:8001` và kiểm thử End-to-End 1 lượt.
- [x] **Task C2 (Thuận chủ trì, Hưng rà soát — ✅ HOÀN TẤT 100% & ĐÃ UPLOAD + KIỂM ĐỊNH MD5 TRÊN GOOGLE DRIVE 30/12/2026):** Cập nhật **Báo cáo Word/PDF & Slide SE363** (`documents/se363_final_report/`, `drive_submission_v2_30122026/Nhóm 9/`):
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

---

## 7. ĐỢT A — CHECKLIST SAU KHI BẬT AI (`T-A1`, `T-A2` • 27/12/2026)

> **📌 Đợt A trả lời hai góp ý của thầy** • Mục **3.4** kiểm tra hệ thống nhận ra địa điểm ngập đến mức nào. Mục **3.5** kiểm tra việc học trọng số từ 200 tin có giúp giảm cảnh báo nhầm hay không.
>
> [**Xem kết quả mới nhất và 4 bước đã làm**](#ket-qua-a1-a2) · [Bản trình bày 2 trang](../../results/v2_experiments/a1_a2_review_20261227/Tom_Tat_TA1_TA2.pdf)

### 📚 Mốc trước khi rà lỗi • 5 việc đã hoàn thành

| Công việc | Kết quả đã kiểm tra |
| :--- | :--- |
| ✅ Tách ASTE khỏi điểm nội dung | F1 trực tiếp **66,67% → 94,24%**. |
| ✅ Tách cảnh báo khỏi tin chờ và tin bị bác bỏ | Cụm `rejected` trên bản đồ **30 → 0**. |
| ✅ Giải hashtag viết liền | Đúng cấp **193/200 → 194/200**. Chỉ `GEO_019` đổi vị trí. Đúng đường **39/40 → 39/40**, đúng phường/xã **11/12 → 12/12**. |
| ✅ Xử lý đa phương tiện ở luồng nền | Mẫu cục bộ có bản ghi đầu sau **0,115 giây**, bổ sung ở **5,793 giây**. Chưa đo độ chính xác video. |
| ✅ Kiểm định toàn luồng Kafka và Spark | Trên 200 bài T-A2, F1 **74,59% → 94,24%**. Báo nhầm **53 → 1**, bỏ sót **9 → 10**. |

> **Ghi chú ở lần đo trước** • Chỉ `confirmed` được tính là cảnh báo. Precision **98,90%**, recall **90,00%**. T-A2 từng được dùng để xây dựng hệ số. Giữ riêng kết quả 5-fold cũ và chờ kiểm định độc lập.

> 🔒 **Quy tắc ghi số của Thuận** • Mỗi lần đo mới chỉ ghi nối tiếp vào **cả hai file** lộ trình và kế hoạch, kèm điều kiện đo và minh chứng. Giữ cả kết quả bất lợi. Muốn sửa hoặc xóa số đã khóa phải hỏi và được Thuận đồng ý trước.

<details>
<summary><strong>① Nhật ký lần đầu • Bật AI trước khi tích hợp 5 thay đổi</strong></summary>

| Phép đo | Kết quả lúc đó |
| :--- | :--- |
| T-A1 | Cấp địa danh 193/200, tên đường 39/40, phường/xã 11/12. Spark và GIS độc lập khớp cấp ở cả 200 bài. |
| T-A2 trực tiếp | F1 xác nhận 66,67%, 82 lần báo nhầm. Đối chứng văn bản theo luật đạt F1 94,24%, 1 lần báo nhầm. |
| T-A2 qua Kafka và Spark | F1 xác nhận 74,59%, 53 lần báo nhầm. Có 167/200 tin qua AI, tính 33 tin thiếu vị trí là không xác nhận. |
| Đa phương tiện | Gọi trực tiếp 8,34 giây trên CPU. Qua bộ xác thực quá hạn 3,5 giây nên chuyển sang văn bản. Chỉ thử kết nối với mẫu cục bộ. |
| Hashtag | Lúc thử riêng, giải đúng `GEO_019` và giữ nguyên 199 bài còn lại. Khi đó chưa tích hợp. |

**Đề xuất tại lần đầu** • Tạm hoãn chốt báo cáo. Tách ASTE khỏi xác nhận ngập, kiểm tra địa danh đồng âm, mâu thuẫn và ngoại tỉnh, bổ sung kiểm định độc lập. [Dữ liệu và mã kiểm tra lần đầu](../../results/v2_experiments/ai_check_20261227/)

</details>

<details>
<summary><strong>② Nhật ký sau tích hợp • Đối chứng thời tiết và kiểm tra độ ổn định</strong></summary>

- **Điều kiện** • Hai tập 200 bài, bốn mô hình trên CPU, giữ hệ số và ngưỡng. T-A2 qua Spark có 61 bài từ sai thành đúng, 10 bài từ đúng thành sai. Tính cả 33 tin thiếu vị trí vào mẫu số 200. Còn 1 clip cũ bị xác nhận.
- **Hashtag** • Kiểm tra 22 tình huống và quét 4.405 lượt trong 27 tệp.
- **Toàn luồng** • Nhận 400 bản ghi, 354 qua AI, Delta và tổng hợp giờ. Lượt trung gian có 33/97 liên kết dùng tin đăng sau. Đã sửa thứ tự tính đồng thuận.

| Đối chứng | Có thời tiết | Cụm cảnh báo | Cụm chờ | Dùng tin đăng sau |
| :--- | :---: | :---: | :---: | :---: |
| [Gọi thời tiết thực](../../results/v2_experiments/ai_integrated_20261227/final/stream.json) | 341/354 | 200 | 28 | 0/96 |
| [Cố định thời tiết](../../results/v2_experiments/ai_integrated_20261227/matched/stream.json) | 354/354 | 201 | 29 | 0/96 |

- **Đối chiếu** • Cả 96 liên kết sau sửa đều đúng thứ tự. Chỉ `GEO_054`, `GEO_094` và `GEO_180` đổi trạng thái. Quyết định T-A2 giữ nguyên ở cả hai lượt.
- **Kiểm thử** • [92 kiểm thử tự động và 1 kiểm thử tích hợp Spark theo giờ](../../results/v2_experiments/ai_integrated_20261227/final/regression.json) đều qua. Đã kiểm tra cú pháp JavaScript và mô phỏng thao tác mở danh sách chờ bằng Node.
- **Thăm dò** • 34/40 bài đủ nhãn tạm, F1 63,64% → 70,27%, bỏ sót 1 → 2. Nhóm chưa xác nhận nhãn.

</details>

[Nhật ký chi tiết và khoảng tin cậy](HUONG_DAN_LO_TRINH_GAN_NHAN_VA_SUA_DO_AN_THEO_GOP_Y_THAY.md) · [Đối chiếu từng mã bài](../../results/v2_experiments/ai_integrated_20261227/matched/paired.json)

---

<a id="ket-qua-a1-a2"></a>

### ✅ Đợt A • Đã rà đủ 4 bước, đối chiếu ngày 28/12/2026

| Bước | Kết quả |
| :---: | :--- |
| 1 | [Rà đủ 11 lỗi](../../results/v2_experiments/a1_a2_review_20261227/review11.json). Sửa được 9, còn 2 và phát sinh thêm 1 ca bỏ sót. |
| 2 | [Đọc lại 40 bài](../../results/v2_experiments/a1_a2_review_20261227/review40.json). Giữ 34 nhãn tạm, để riêng 6 bài chưa rõ. |
| 3 | Chọn 83 bài đăng muộn hơn và 100 bài lưu trữ. Chỉ dùng nhóm 83 bài để sửa tiếp. |
| 4 | So 3 phiên bản trên cùng dữ liệu từng nhóm. Bật AI và kiểm tra từ Kafka đến Dashboard. |

**T-A1 • Góp ý 3.4 của thầy**

| Phép đo | Kết quả | Khoảng tin cậy 95% |
| :--- | :---: | :---: |
| Đúng cấp địa danh trên bộ phát triển | 194/200 • 97,00% | 93,61–98,62% |
| Đúng cấp trên 150 bài rút ngẫu nhiên từ 1.210 bài ngắn | **133/150 • 88,67%** | 82,60–92,80% |
| Đúng tên đường trong mẫu rút ngẫu nhiên | 20/23 • 86,96% | 67,87–95,46% |
| Nhận đúng tên và cấp của 150 địa danh viết đầy đủ trong câu mẫu | 150/150 • 100% | 97,50–100% |

**T-A2 • Góp ý 3.5 của thầy** • Trên 200 bài ở cùng ngưỡng 0,50, trọng số đặt tay đạt F1 **86,84%**, Logistic Regression kiểm định chéo 5 phần đạt **95,43%**. Báo nhầm giảm 29 → 3, bỏ sót tăng 1 → 6.

**Khi chạy hệ thống** • Chỉ tính bài được xác nhận ngập. Ba phiên bản giữ nguyên ngưỡng vận hành và hệ số đã học.

| Tập chấm | F1 trước | F1 lần 1 | F1 cuối | Báo nhầm / Bỏ sót ở bản cuối |
| :--- | ---: | ---: | ---: | :---: |
| 200 bài phát triển • trực tiếp và qua Spark | 94,24% | 98,99% | 98,48% | 0 / 3 |
| 34/40 bài thăm dò | 70,27% | 100% | 100% | 0 / 0 |
| 75/83 bài dùng sửa tiếp | 32,00% | 41,67% | 92,31% | 0 / 2 |
| **88/100 bài để riêng** | 63,49% | 63,49% | **65,57%** | 18 / 3 |

> **Khi báo cáo thầy** • Trên 88 bài, hệ thống xác nhận đúng 20/38 cảnh báo (52,63%) và tìm được 20/23 bài ngập (86,96%). Khoảng 95% của mức tăng F1 là 0,00–5,40 điểm phần trăm. Chưa đủ bằng chứng về mức cải thiện ổn định. Nhãn mới do trợ lý AI đọc, chưa có người thứ hai xác nhận.

**Điều kiện đo** • Phát lại văn bản, bật AI trên CPU. 400 bài vào Kafka, 354 qua AI và Delta, 197 nhóm cảnh báo và 11 nhóm chờ. Tập 83 bài chạy qua Spark ở lần 1, tập 100 bài ở bản cuối. So lại khâu quyết định với cùng vị trí, thời gian và thời tiết cho từng tập.

[Nhật ký, giới hạn và ví dụ](HUONG_DAN_LO_TRINH_GAN_NHAN_VA_SUA_DO_AN_THEO_GOP_Y_THAY.md#ket-qua-a1-a2) · [Chỉ số từng phiên bản](../../results/v2_experiments/a1_a2_review_20261227/results.json) · [Các lỗi còn lại](../../results/v2_experiments/a1_a2_review_20261227/error_review.json) · [Kiểm thử](../../results/v2_experiments/a1_a2_review_20261227/regression.json)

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
- [Báo cáo 4 trang](BaoCao_RadiNet_Dot_A1_A2_CHOT_28122026.pdf) · [Kết quả](../../results/v2_experiments/a_chot_20261228/verified.json) · [Đối chiếu số đếm](../../results/v2_experiments/a_chot_20261228/audit.py) · [Bảng kiểm](../../results/v2_experiments/a_chot_20261228/manifest.json). Chạy từ gốc bằng `.\.venv\Scripts\python.exe -B results/v2_experiments/a_chot_20261228/audit.py`.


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

- [x] **Task C1 (vận hành `:8001`):** Xác nhận giữ cặp checkpoint `HA1 AllSyn` (`a602095b4582e59945a3b2e4c877cb5a15956bdb`) là phương án vận hành ổn định nhất (chênh lệch dev của `PhoBERT Expert` và `BARTpho Phase4` đều chứa `0` trên Paired Bootstrap; `BARTpho AllSyn` cao nhất họ BARTpho trên test `42,80%`). Kiểm chứng lại trực tiếp ngày 30/12: `verify_ha1` đạt `0/16` sai lệch dev (PhoBERT `24,7–39,4 ms`, BARTpho `335,7–689,0 ms`), E2E trực tiếp 6 kịch bản 3 vùng TP.HCM đạt `6/6`, toàn bộ kiểm thử đơn vị đạt `153 đạt / 1 bỏ qua (154 test)`, giữ minh chứng toàn luồng Docker [ha1_e2e.json](../../results/v2_experiments/phase_b/ha1_e2e.json).
- [x] **Đồng bộ checklist & sửa liên kết:** Đã cập nhật ô `[x]` cho Bước `2.1–2.4` và `Task C1` ở mục 3–4; sửa liên kết hỏng tại [SO_LIEU_PAPER_B1_B2.md](../../results/v2_experiments/phase_b/SO_LIEU_PAPER_B1_B2.md#L387) (`0` liên kết hỏng trên 4 tài liệu chính).
- [x] **Báo cáo tổng hợp gửi Thầy Nguyễn Ngọc Quí:** Đã xuất mới bản PDF tối giản 8 trang [BaoCao_TongHop_QuyTrinh_Dataset_DotA_DotB_RadiNet_30122026.pdf](BaoCao_TongHop_QuyTrinh_Dataset_DotA_DotB_RadiNet_30122026.pdf) (SHA-256 `07ba0b14...`), tổng hợp trọn vẹn Dataset v2.0 Clean + Đợt A + Đợt B + Task C1 để trình Thầy duyệt trước khi viết Paper.
- **Việc còn lại của Đợt C:** `Task C2` (cập nhật Báo cáo Word/PDF, Slide SE363 bản mới nhất & đồng bộ Google Drive theo yêu cầu của Thầy) và `Task C3` (Datasheet, Data Statement v2, Protocol Changelog, Zenodo DOI & bản thảo Paper sau khi Thầy phê duyệt).


### 30/12/2026 (Chiều) · Kiểm thử Live E2E Docker, Hoàn thiện Task C2 (Báo cáo & Slide SE363 v2.0) & Gói Google Drive mới

- [x] **Kiểm thử Live E2E toàn luồng trên Docker thật (`run_streaming_pipeline.py --mode simulation --enable-ai --interval 5`):** Kafka 4.3.1 + Redis 7.2 + Kafka-UI + AI `HA1 AllSyn` (`:8001`, 4/4 active, `a602095b`) + PySpark 4.2 + Dashboard (`:8050`) vận hành thông suốt; PySpark nạp Redis sau `47,1 s` (`335` cụm `confirmed`, `0` tin `rejected` lọt bản đồ, `1.047` event keys), 6/6 API `:8050` trả `200 OK`.
- [x] **Hoàn thiện `Task C2` (đã kiểm duyệt trực quan từng trang & đối chiếu 100% số liệu khóa):**
  - Báo cáo đồ án SE363 v2.0 (25 trang, mẫu UIT, 8 Hình + 12 Bảng đặt tên dưới bảng/hình): [SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.docx](../se363_final_report/SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.docx) & [PDF](../se363_final_report/SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.pdf).
  - Slide bảo vệ cuối kỳ SE363 v2.0 (19 trang, mẫu UIT Blue): [SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pptx](../se363_final_report/SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pptx) & [PDF](../se363_final_report/SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pdf).
  - Gói nộp Google Drive mới tách biệt hoàn toàn với thư mục cũ: `drive_submission_v2_30122026/Nhóm 9/` (`493` tệp, `183,42 MB`, `0` bí mật/tệp nhạy cảm, giữ nguyên Slide tiến độ 18/12/2026).
- **Việc còn lại:** Thuận rà duyệt gói `drive_submission_v2_30122026/Nhóm 9/` và cập nhật lên thư mục Google Drive của nhóm; sau đó chờ Thầy phê duyệt để triển khai `Task C3` (Datasheet, Zenodo DOI, bản thảo Paper).


### 30/12/2026 (15:05) · Nâng cấp Báo cáo (30 trang) & Slide (22 trang), Đủ Tài nguyên Thuận+Hưng & Cài rclone

- [x] **Nâng cấp trình bày `Task C2`:** Tách 9 hình cỡ chữ lớn (thêm Sơ đồ 4 giai đoạn chuẩn hóa Dataset), nâng cấp định dạng Báo cáo SE363 lên 30 trang ([DOCX](../se363_final_report/SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.docx) / [PDF](../se363_final_report/SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.pdf)) và Slide cuối kỳ lên 22 trang cỡ chữ lớn ([PPTX](../se363_final_report/SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pptx) / [PDF](../se363_final_report/SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pdf)).
- [x] **Hoàn thiện gói nộp đầy đủ cả Thuận và Hưng (`drive_submission_v2_30122026/Nhóm 9/`):** `560` tệp (`241,41 MB`, bổ sung `00_SourceCode_RadiNet_v2_Clean.zip`, `dev_from_hung/`, `step21/`, `supplement/`, `release_v1/`, `0` tệp nhạy cảm) và cài sẵn `rclone v1.76.1` chờ Thuận cấp quyền OAuth Google để đồng bộ trực tiếp lên Drive và kiểm tra đối chiếu 100%.

- [x] **Cập nhật chốt 30/12 (15:30):** Đã bổ sung đầy đủ cột `Opinion IoU≥0,5 F1` (7/7 cổng) vào `Bảng 4` Báo cáo SE363 (30 trang, `B1DA3DF8...`) và Slide 11 (22 trang, `A1AD24B7...`), làm rõ nhãn `"Trước tối ưu (ngắt Redis — đã khắc phục)"` ở `Hình 7`/Slide 19, và hoàn thiện gói Drive `drive_submission_v2_30122026/Nhóm 9/` (`586` tệp · `250,07 MB` · thêm báo cáo Đợt A của Hưng, PDF Đối sánh 4 bài báo quốc tế, PDF Tiến độ IAA R1 và thư mục `06_Bieu_Do_Va_Tai_Lieu_Ky_Thuat/`). Sẵn sàng upload bằng `rclone v1.76.1`.

- [x] **Hoàn tất Upload Google Drive & Kiểm định MD5 (`30/12/2026 16:00`):** Đã đồng bộ trọn vẹn lên thư mục `Nhóm 9` (`18SWXYeYt5JnVMI9tUMfVIoZ5hS_yb8e7`) bằng `rclone v1.76.1`: **`5/5` tệp gốc + `580/580` tệp `Project_Code_Dataset/` khớp MD5 100% (`0 differences found`)**, giữ nguyên tuyệt đối Slide tiến độ 18/12 (`MD5 61671414...`), tách gọn 4 mục v1 cũ (17/12) vào `_Archive_v1_17122026/`. **`Task C2` hoàn tất 100%!**

- [x] **Hoàn thiện Cuối cùng sau Kiểm toán Codex & Đồng bộ Drive `743/743` tệp (`30/12/2026 17:22`):** Đã sửa README sang quy trình chuẩn `scripts.benchmarks.install_ha1` + `verify_ha1 --activate`, chuẩn hóa chỉ số Stage-0 (`31,16% / 49,32% / 71,92%`), khắc phục 100% liên kết nội bộ gãy (`0` link gãy, `0` bí mật/PII, bổ sung đủ `m6_release_v1/`, `m6_review_v1/`, `a_final_20261228/`, `BAN_GIAO_B1_B2.md`, `closure_step22_406668a.json`, `ha1_files.json`), cập nhật trang 8 Báo cáo Tổng hợp + làm rõ Slide 16 / Hình 11 (`1.960 ID` train đối chứng vs. `688` câu test Bootstrap 10.000 lượt), và bổ sung 3 tài nguyên mới gồm [00_DOC_TRUOC.pdf](../se363_final_report/00_DOC_TRUOC.pdf) (3 trang), video demo vận hành thực tế [SE363.R11_Nhom9_Demo_HeThong_RadiNet_v2.mp4](../se363_final_report/SE363.R11_Nhom9_Demo_HeThong_RadiNet_v2.mp4) (`3m50s`, tách bạch Live Mode & Simulation Mode, lồng tiếng + nhạc chill) và danh mục `00_SHA256_VA_PHIEN_BAN_THUC_NGHIEM.{md,json}` (`741/741` khớp). Đối chiếu `rclone check` hai chiều trên Google Drive Nhóm 9: **`743 matching files` (`292,555 MiB`), `0 differences found`**, giữ nguyên Slide tiến độ 18/12 (`MD5 61671414f565bc422c397fd60ab67a2e`). Sẵn sàng báo cáo Giảng viên; chờ phê duyệt trước khi triển khai `Task C3`.

- [x] **Đồng bộ 4 Tài liệu Kỹ thuật v2.0 lên GitHub & Google Drive (`30/12/2026 17:55`):** Đã nâng cấp trọn vẹn `AI_MICROSERVICE_QUICKSTART.md`, `SYSTEM_ARCHITECTURE_AND_RUNBOOK.md`, `MODULAR_MULTI_PANEL_DASHBOARD_ARCHITECTURE.md` và `ASTE_BENCHMARK_METRICS_AND_FORMULAS.md` sang đúng kiến trúc, cổng `:8001` (`HA1 AllSyn`), 7 phân hệ Dashboard, `RadiNet v2.0 Clean` (`688` test / `959` bộ ba) và xóa sạch nội dung v1/V3 cũ; đẩy đồng bộ lên GitHub (`origin/main` + `origin/thuan/dot-b`) và cập nhật Google Drive (`743/743` tệp khớp MD5 hai chiều, `0` liên kết gãy).
