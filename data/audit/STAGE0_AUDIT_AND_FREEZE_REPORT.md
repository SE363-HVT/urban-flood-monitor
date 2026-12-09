# Báo Cáo Tổng Kết Giai Đoạn 0 — Audit Schema Drift, IAA 200 Mẫu, Dọn Rác Provenance & Đóng Băng Split Chuẩn

- **Căn cứ thực hiện**: `documents/KE_HOACH_XU_LY_REVIEW_VA_HOAN_THIEN_BAI_BAO_ASTE.md` & `documents/QUY_TRINH_CHUAN_BAO_CAO_BAI_BAO_ASTE.md`
- **Tập nguồn đối chiếu**: `data/processed/aste_real_eval_syn_train/` (giữ nguyên làm mốc trước kiểm toán; dữ liệu đóng băng sạch được xuất sang 6 thư mục `data/processed/aste_frozen_*`)
- **Random seed cố định**: `42`
- **Trạng thái kiểm định**: **HOÀN TẤT 100% — PASS TẤT CẢ CÁC CỔNG KIỂM ĐỊNH (`ERROR = 0` trên toàn bộ tệp, `37/37` unit tests PASS)**

---

## 1. Giai Đoạn 0.1 — Audit 200 Mẫu Thật & Đo Độ Đồng Thuận (IAA)

### 1.1. Lấy mẫu phân tầng cố định (`scripts/dataset/audit_200_schema_drift.py`)
- **Phân bổ mẫu (`n = 200`, `seed = 42`, 100% câu thật)**:
  - `clean_dev`: `50` mẫu | `clean_test`: `50` mẫu | `real_train`: `100` mẫu
  - Nguồn dữ liệu: `social = 121` (`60.5%`), `news = 79` (`39.5%`) — sát tỷ lệ toàn tập thật (`60.57%` vs `39.43%`).
  - Nhãn phân cực: `NEG = 129`, `NEU = 33`, `POS = 18`, `EMPTY ([]) = 20`.
  - Đặc trưng cấu trúc: `has_city_aspect = 95`, `has_infra_keyword = 32`, `has_city_and_infra = 12`, `has_artificial_prefix = 62` (`31.0%`), `op_has_comma = 33`.
- **Bộ tệp sạch trong `data/audit/` (không trùng lặp)**:
  - `data/audit/audit_200_schema_review.csv` — 200 mẫu thật đã chấm hoàn chỉnh 3 nhóm Schema Drift.
  - `data/audit/audit_200_drift_summary.json` — tổng hợp tỷ lệ drift & quyết định Gate 1A.
  - `data/audit/audit_200_manifest.json` — manifest truy xuất nguồn gốc 200 mẫu (`seed = 42`).
  - `data/audit/iaa_200_blind_raw.txt` — 200 câu văn bản trắng **0 pre-label**.
  - `data/audit/audit_200_gold.txt` — 200 câu nhãn Lượt 1 (`audit_index_integrity.py`: **`ERROR = 0`**).
  - `data/audit/iaa_200_pass2.txt` — 200 câu nhãn gán mù độc lập Lượt 2 (`audit_index_integrity.py`: **`ERROR = 0`**).
  - `data/audit/iaa_200_metrics.json` — kết quả IAA (`audit_200_gold.txt` vs `iaa_200_pass2.txt`).
  - `data/audit/frozen_corpus_table1_stats.json` — thông số Bảng 1 kiểu Polish-ASTE trên bản đóng băng.

### 1.2. Kết quả Audit 3 Nhóm Schema Drift & Cổng Quyết Định Gate 1A

| Nhóm kiểm định | Số mẫu | Tỷ lệ | Phân bổ (`dev / test / train`) |
| :--- | :---: | :---: | :---: |
| **Nhóm 1 — `1_valid_location_anchored`** (gán đúng địa danh/tuyến đường/công trình hoặc `[]` chuẩn) | **146** | **73.00%** | `39 / 37 / 70` |
| **Nhóm 2 — `2_intentional_prefix_fallback`** (câu thiếu địa danh cụ thể, chủ đích fallback về `Tại TP. Hồ Chí Minh ,` / `Tại TPHCM ,` hoặc có tiền tố nhưng vẫn bám địa danh thân câu) | **49** | **24.50%** | `10 / 10 / 29` |
| **Nhóm 3 — `3_true_annotation_drift`** (gán lệch hạ tầng/dự án cụ thể sang địa danh thành phố) | **5** | **2.50%** | `1 / 3 / 1` |
| **Tổng cộng** | **200** | **100.0%** | **`50 / 50 / 100`** |

- **Khoảng tin cậy 95% Wilson CI cho tỷ lệ drift thật**: **`[1.07%, 5.72%]`** (nếu tính cả 2 ca borderline về chủ thể hành chính `A059`, `A174` thì tỷ lệ là `7/200 = 3.50%`, vẫn thấp hơn rất xa ngưỡng `10%`).
- **5 ca `3_true_annotation_drift` cụ thể**:
  1. `A009` (`clean_dev`, `news`): Gold `TPHCM` → nên là `hệ thống thoát nước` (borderline/strict).
  2. `A066` (`clean_test`, `social`): Gold `TP. HCM` → nên là `Dự án chống ngập quy mô lớn nhất TP. HCM`.
  3. `A086` (`clean_test`, `news`): Gold `TP. HCM` → nên là `hệ thống cống ngăn triều`.
  4. `A100` (`clean_test`, `social`): Gold `TPHCM` → nên là `dự án chống ngập 10 . 000 tỷ đồng`.
  5. `A197` (`real_train`, `news`): Gold `TPHCM` → nên là `công trình chống ngập`.
- **Quyết định Cổng Gate 1A (`<= 10%`)**: **PASS (`2.50% <= 10.0%`) → CHỐT PHƯƠNG ÁN 1A**: Giữ nguyên bộ nhãn hiện hành, định danh rõ bài toán trong §3 là **Location-Anchored Flood Impact Triplet Extraction**.

### 1.3. Kết quả Đo Độ Đồng Thuận IAA (`scripts/dataset/compute_iaa_200.py`)
Đối chiếu `data/audit/audit_200_gold.txt` (264 bộ ba) vs. `data/audit/iaa_200_pass2.txt` (320 bộ ba), lưu tại `data/audit/iaa_200_metrics.json`:

| Chỉ số đồng thuận (Pairwise IAA trên 200 câu) | Giá trị | Diễn giải |
| :--- | :---: | :--- |
| **Polarity Cohen's $\kappa$ (Strict matched, $n=91$)** | **`1.0000`** | Đồng thuận `100.0%` |
| **Polarity Cohen's $\kappa$ (Relaxed matched, $n=216$)** | **`0.9048`** | Đồng thuận `96.76%` |
| **Pairwise Aspect Span F1 (Strict / Relaxed)** | **`70.52%` / `81.72%`** | Recall `79.75%` (Strict) / `92.41%` (Relaxed) |
| **Token-level Cohen's $\kappa$ — Aspect ($N=6{,}669$)** | **`0.7448`** | Đồng thuận `94.93%` |
| **Empty/Rejection Cohen's $\kappa$ / F1 ($n=200$)** | **`0.7436` / `76.47%`** | Đồng thuận `96.0%` |
| **Pairwise Opinion Span F1 (Strict / Relaxed)** | **`39.91%` / `81.15%`** | Đồng thuận cao về vùng tác động, biến thiên biên cụm dài |
| **Token-level Cohen's $\kappa$ — Opinion ($N=6{,}669$)** | **`0.5971`** | Do bản chất cụm *Maximal-Evidence Impact Span* |
| **Pairwise Triplet F1 (Strict / IoU≥0.5 / Relaxed)** | **`31.16%` / `49.32%` / `71.92%`** | Chứng minh sự cần thiết của **Chốt 2A** (báo cáo song song Strict + Relaxed/IoU) |

---

## 2. Giai Đoạn 0.2 — Dọn Rác Provenance, Kiểm Toán Near-Duplicate & Đóng Băng 6 Bộ Split

Toàn bộ quy trình được tái lập 100% bằng `scripts/dataset/strip_provenance_and_freeze_splits.py` (`seed = 42`).

### 2.1. Dọn rác Provenance Hashtags & Gắn cờ nguồn (`news` vs. `social`)
- **Bảo toàn 100% dữ liệu**: `12,749 / 12,749` mẫu (**0 mẫu bị xóa**, **0 câu dài bị cắt**, **0 nguồn synthetic bị loại tay**).
- **Dọn hashtag**:
  - Đã bóc **`5,457` hashtag provenance** trên **`1,900` dòng** (`897` dòng thật / `3,332` hashtag + `1,003` dòng synthetic / `2,125` hashtag) ra tệp `provenance_metadata.jsonl`.
  - Xử lý an toàn **`18` dòng** có token đứng ngay sau `#` nằm trong gold span (chỉ bỏ ký tự `#`, giữ nguyên token địa danh/tác động) → **0 span bị gãy**, **0 token `#` còn sót lại trên toàn bộ 18/18 tệp**.
- **Thành phần nguồn của 6,880 mẫu thật** (phục vụ §3.2 & §4):
  - `news`: **`2,713` (`39.43%`)** (`train=2,141`, `dev=256`, `test=316`)
  - `social`: **`4,167` (`60.57%`)** — gồm `facebook=2,777` (`40.36%`), `tiktok=1,344` (`19.53%`), `youtube=46` (`0.67%`) (`train=3,363`, `dev=432`, `test=372`)

### 2.2. Thống kê Dedup & Kiểm toán Near-Duplicate (Chuẩn SplitGuard: TF-IDF ≥ 0.90 + Bigram Jaccard ≥ 0.90)
- **Thống kê gom cụm liên thông trên 6,880 mẫu thật** (phục vụ §3.4):
  - Số bài gốc `parent_id` duy nhất: **`3,114`**
  - Số câu trùng khớp tuyệt đối sau bóc hashtag: **`141`** (`6,739` câu duy nhất)
  - Số câu trùng sau chuẩn hóa bỏ tiền tố & dấu câu: **`424`** (`6,456` khóa chuẩn hóa duy nhất)
  - Số cặp gần trùng nội bộ real được gom cụm: **`628` cặp TF-IDF 1–2 gram cosine ≥ 0.90** và **`479` cặp word-bigram Jaccard ≥ 0.90** → hợp nhất thành **`2,607` thành phần liên thông độc lập**.
- **Neo giữ tối đa tập đánh giá của `aste_real_eval_syn_train`**:
  - Giữ nguyên **`503 / 688` (`73.11%`)** mẫu sạch của `dev` và **`559 / 688` (`81.25%`)** mẫu sạch của `test`; chỉ gom `91` cụm liên thông bị vắt ngang tập về `train` và bù lại từ các cụm `train` sạch theo đúng phân tầng `(POS, NEU, EMPTY, NEG) × (news, social)`.

| Cặp tập kiểm toán | Trước (`aste_real_eval_syn_train`) TF-IDF ≥ 0.90 | Trước Jaccard ≥ 0.90 | Sau (Frozen 6 thư mục) TF-IDF ≥ 0.90 | Sau Jaccard ≥ 0.90 | Exact Norm & `parent_id` overlap sau |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `train ↔ dev` | `63` | `46` | **`0`** | **`0`** | **`0` / `0`** |
| `train ↔ test` | `49` | `31` | **`0`** | **`0`** | **`0` / `0`** |
| `dev ↔ test` | `2` | `2` | **`0`** | **`0`** | **`0` / `0`** |
| `synthetic ↔ dev` | `0` | `0` | **`0`** | **`0`** | **`0`** |
| `synthetic ↔ test` | `0` | `0` | **`0`** | **`0`** | **`0`** |

### 2.3. Đóng băng 1 cặp `dev` / `test` 100% thật duy nhất & 6 thư mục thực nghiệm
- **Canonical `dev_triplets.txt` (`688` mẫu thật, `853` bộ ba, `NEG=660 [77.37%] / NEU=124 [14.54%] / POS=69 [8.09%]`, `empty=69 [10.03%]`)**:
  - `SHA-256`: `81399ddc77497e4c1bbe8f02c614ec8c585f5200c519e3d36370529465399f72` (khớp **6/6** thư mục)
- **Canonical `test_triplets.txt` (`688` mẫu thật, `880` bộ ba, `NEG=678 [77.05%] / NEU=134 [15.23%] / POS=68 [7.73%]`, `empty=61 [8.87%]`)**:
  - `SHA-256`: `9065f77e404f8bb564940d8dee3c4ea33a240a24830c25eb46335396c25b6dc2` (khớp **6/6** thư mục)

| Thư mục đóng băng (`data/processed/...`) | Train | Dev | Test | `train_triplets.txt` SHA-256 | `audit_index_integrity.py` | `#` còn lại |
| :--- | :---: | :---: | :---: | :--- | :---: | :---: |
| `aste_frozen_real_only` | `5,504` | `688` | `688` | `abeb473806f670d83f832eef6a08d554912cd42dd19b987d58222105c381ce8e` | PASS (`ERROR=0`) | `0` |
| `aste_frozen_real_plus_v3syn` | `8,873` | `688` | `688` | `1f3fff2375d93c00d60b3a2e3dec7607c55492207c9b34f454604d5d758361b9` | PASS (`ERROR=0`) | `0` |
| `aste_frozen_real_plus_allsyn` | `11,373` | `688` | `688` | `97577d4107377c430c0f50a51bbdc7ba00daaca6000e6765eb5f9e58a5501080` | PASS (`ERROR=0`) | `0` |
| `aste_frozen_ablation_expert` | `7,987` | `688` | `688` | `49d2166e2eec627155fc7e169985fabcc6c68d02f98ea5fa10dc6ede6a69b6a2` | PASS (`ERROR=0`) | `0` |
| `aste_frozen_ablation_cda` | `6,390` | `688` | `688` | `5a31a0bfe78a6a2408fa099e682a89906f3bab48127029af449007415c4ab420` | PASS (`ERROR=0`) | `0` |
| `aste_frozen_ablation_phase4` | `8,004` | `688` | `688` | `745518a8638d8f945989a398bee0f9b325d492927dd19d56d0506fed1d4b82b8` | PASS (`ERROR=0`) | `0` |

### 2.4. Bảng Thống Kê Kiểu Polish-ASTE (Table 1) Chính Thức Trên Bản Đóng Băng (`data/audit/frozen_corpus_table1_stats.json`)

| Chỉ số thống kê | **Real-only (`6,880`)** | **Real Train (`5,504`)** | **Train+AllSyn (`11,373`)** | **Frozen Dev (`688`)** | **Frozen Test (`688`)** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Tổng số câu (`#Sentences`)** | `6,880` (`6,220` nhãn / `660` rỗng) | `5,504` | `11,373` | `688` | `688` |
| **Tỷ lệ câu rỗng `[]` (%)** | `9.59%` | `9.63%` (`530`) | `6.35%` (`722`) | `10.03%` (`69`) | `8.87%` (`61`) |
| **Tổng số bộ ba (`#Triplets`)** | `8,500` | `6,767` | `13,885` | `853` | `880` |
| **Triplet / câu (toàn tập / có nhãn)** | `1.24` / `1.37` | `1.23` / `1.36` | `1.22` / `1.30` | `1.24` / `1.38` | `1.28` / `1.40` |
| **Số lượng `NEG` (%)** | `6,392` (`75.20%`) | `5,054` (`74.69%`) | `7,357` (`52.99%`) | `660` (`77.37%`) | `678` (`77.05%`) |
| **Số lượng `NEU` (%)** | `1,440` (`16.94%`) | `1,182` (`17.47%`) | `2,557` (`18.42%`) | `124` (`14.54%`) | `134` (`15.23%`) |
| **Số lượng `POS` (%)** | `668` (`7.86%`) | `531` (`7.85%`) | `3,971` (`28.60%`) | `69` (`8.09%`) | `68` (`7.73%`) |
| **Aspect đa token (>1 token)** | `7,082` (`83.32%`) | `5,630` (`83.20%`) | `12,585` (`90.64%`) | `717` (`84.06%`) | `735` (`83.52%`) |
| **Opinion đa token (>1 token)** | `7,871` (`92.60%`) | `6,264` (`92.57%`) | `13,382` (`96.38%`) | `793` (`92.97%`) | `814` (`92.50%`) |
| **Quan hệ 1-nhiều (`1 Aspect → ≥2 Opinions`)** | `677` | `526` | `1,588` | `71` | `80` |
| **Quan hệ nhiều-1 (`≥2 Aspects → 1 Opinion`)** | `583` | `468` | `598` | `58` | `57` |
| **Số câu đa bộ ba (`≥2` triplets)** | `1,470` (`21.37%`) | `1,172` (`21.29%`) | `2,484` (`21.84%`) | `146` (`21.22%`) | `152` (`22.09%`) |
| **Độ dài câu TB (tokens, sau bóc hashtag)** | `32.84` | `32.73` | `29.73` | `34.51` | `32.02` |
| **Độ dài Aspect TB (tokens)** | `2.84` | `2.84` | `3.10` | `2.86` | `2.82` |
| **Độ dài Opinion TB (tokens)** | `5.32` | `5.37` | `6.52` | `5.38` | `4.85` |
| **Opinion chứa dấu `,` / `;` (%)** | `14.40%` | `14.81%` | `16.41%` | `14.30%` | `11.36%` |
