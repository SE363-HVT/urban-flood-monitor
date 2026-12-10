# Tóm Tắt Trình Bày Với Thầy: Đủ Cơ Sở Viết Paper ASTE (Bản Đóng Băng Sạch)

> **Mục tiêu định vị bài báo:** Công bố bộ dữ liệu & chuẩn đánh giá **Location-Anchored Flood Impact ASTE** (`6,880` câu thật + `5,869` synthetic = `12,749` câu) theo hướng **Resource + Evaluation Protocol Paper** (tương đồng *Polish-ASTE* 2025 và *EmoGRACE* Springer SNAM 2026).

---

## 1. Bảng Đối Chiếu Số Liệu Thuyết Phục Nhất (So Với 2 Paper Quốc Tế)

| Tiêu chí | **Polish-ASTE** *(Lango et al., 2025)* | **EmoGRACE** *(Springer SNAM 2026)* | **RadiNet** *(Bản sạch Stage-0)* |
|---|---|---|---|
| **Bài toán** | 3-tuple `(A, O, POL)`, bỏ câu rỗng ở train | **Chỉ 2-tuple** `(A, Emotion)`, không trích Opinion | **3-tuple `(A, O, POL)`** + giữ **`9.6%` câu rỗng `[]`** |
| **Quy mô tập thật** | `1,101` câu (`2,048` triplets) | `2,621` Tweets (25% cháy rừng/ngập lụt) | **`6,880` câu thật (`8,500` triplets)** (**`6.2×` Polish, `2.6×` EmoGRACE**) |
| **Độ dài Opinion TB** | `2.62` từ (SemEval Anh: `1.20`) | Không có Opinion | **`5.32` token** (test `4.85`, **`92.5%` đa token**, dài ~`2×` Polish) |
| **Độ chặt IAA & Lọc rò rỉ** | Gán lại `50` câu chọn lọc (`78%` giống câu), chưa audit near-dup | Họp thảo luận trực tiếp (`89%` ký tự, tự nhận lỗi *peer conformity*) | **2 người chấm mù 100%** (`200` câu, Polarity κ = 0.90–1.00); tách **`88` held-out**; khử **`91` cụm `TF-IDF ≥ 0.90`** & **`5,457` hashtag** |
| **Hiệu năng SOTA** | **Strict Triplet F1 = `44.72–46.07%`** (`EPISA`); `GTS`: `30.02–41.74%` | **Joint 2-tuple = `46.9%`**, **Aspect = `70.1%`** *(nới span tụt còn `46%`)* | **Strict Triplet = `44.27%`**, **IoU ≥ 0.50 = `60.24%`**, **Aspect = `85.05%`** (**hơn EmoGRACE `+14.95%`**) |

---

## 2. 4 Luận Điểm Trực Diện Giải Đáp Thắc Mắc Của Thầy

1. **Mức `44.27%` hoàn toàn đủ tầm công bố:** *Polish-ASTE* rơi từ `68.7%` (Anh) xuống `45.4%` chỉ vì Opinion dài `2.62` từ; *EmoGRACE* đăng *Springer SNAM 2026* làm bài toán dễ hơn (không có Opinion) cũng dừng ở `46.9%` Joint / `70.1%` Aspect. RadiNet đạt **`44.27%` Strict**, **`60.24% IoU ≥ 0.50`**, **`85.05%` Aspect**, bỏ xa `Heuristic` (`18.45%`, p = 0.0001) và `Gemma-4-26B` (`21.53%` 0-shot, `25.40%` 5-shot).
2. **`48.98% → 44.27%` là điểm cộng khử rò rỉ (Lee et al., ACL 2022):** Stage-0 bảo toàn `12,749/12,749` mẫu, bóc `5,457` hashtag nguồn (trên `1,900` dòng, gồm `84` dòng test), dồn `91` cụm trùng lặp `train↔test` về `train` và thay `129` câu test. Trên đúng **`501` câu test giữ nguyên y bản cũ**, `PhoBERT` đạt **`44.84%` Strict** vs **`43.05%`** trên `134` câu thay mới → giảm điểm do bỏ rò rỉ, không phải do dữ liệu yếu.
3. **Nút thắt nằm ở ranh giới Opinion dài & Giải oan “Model > IAA”:**
   - Ngữ nghĩa cực tính gần như tuyệt đối (κ = 0.9048–1.0000), nhưng Strict F1 giảm tuyến tính theo độ dài Opinion: **`50.07%` (`1–2` tok) → `47.49%` (`3–4`) → `39.76%` (`5–7`) → `32.15%` (`8+`)**.
   - **Vì sao lấy `Strict + IoU ≥ 0.50` làm metric chính thay `Relaxed` (`76.21%`)?** Đoán bừa cả câu (`Degenerate_WholeSent_NEG`) ăn tới **`62.76%` Relaxed**, nhưng **`IoU ≥ 0.50` dìm nó xuống `0.26%`** (vs **`60.24%`** của model).
   - **Giải thích `Model (44.27%) > IAA (31.16%)`:** Trên **`88` câu IAA held-out (`0` trùng train)**, model khớp `A1` (quy ước tập train) **`46.03–56.70%`**, nhưng chấm với người chấm độc lập `A2` chỉ đạt **`26.24–30.41%`** (≤ trần người `A1 vs A2 = 32.97%`). Ngược lại, `Gemma 0-shot` khớp `A2` (`34.73%`) hơn `A1` (`23.29%`). Ranh giới đa mệnh đề mang tính đa nghĩa quy ước, không phải lỗi nhãn.
4. **Phát hiện khoa học về Synthetic Data (`POS −14.03%`):** Bổ sung `5,869` mẫu synthetic chỉ tăng Relaxed (`+2.80%`, p = 0.0046), không tăng Strict (`+0.58%`, p = 0.3457) và kéo `POS F1` trên `XLM-R` giảm **`−14.03%`** (`33.33% → 19.30%`). KS-test chứng minh `CDA` và `Phase 4` nhồi span Opinion dài quá mức thực tế (`5.37` tok), phá biên lớp `POS`.

---

## 3. Các Kỹ Thuật Đã Áp Dụng Cho Synthetic Data (`5,869` mẫu, cách ly chỉ train)

| Nguồn (`#Câu` / `#Triplet`) | Kỹ thuật áp dụng trong repo | Đặc trưng phân phối & KS-test vs `Real Train = 5.37±4.69` tok |
|---|---|---|
| **Expert Curation** (`2,483` / `3,415`) | **Template + Gazetteer + Hậu kiểm chuyên gia** (`enrich_master_v3_to_10k.py`, `apply_expert_curation.py`, `reannotate_expert_batches.py`): ghép địa danh thật TP.HCM (NQ 1685), tiền tố thời gian, bộ mẫu 3 cực tính, lọc `FORBIDDEN_ASPECTS` và chống lỗi phủ định (`"không ngập"` → `POS`). | Opinion gọn **`4.41 ± 1.93`** tok (`51.3% POS`), KS = 0.2395 (p = 1.08e-114); `0%` dấu phẩy và câu rỗng. |
| **Controlled CDA** (`886` / `859`) | **Nghịch đảo ngữ nghĩa có kiểm soát** (`augment_cda_pos.py`, theo Kaushik et al., ICLR 2020): điền slot thực thể vào 4 nhóm template phục hồi (`RECOVERED` — khô ráo, rút nước, trạm bơm, CSGT) để bù lớp `POS`. Khi chuẩn hóa biên ASTE-V2, Opinion gán trọn vế sau dấu phẩy. | **`91.7% POS`**, Opinion phình tới **`13.51 ± 3.19`** tok (**`93.5% ≥ 8` tok**; KS = 0.7764, p = 1.50e-321) → nguyên nhân chính làm lệch biên `POS`. |
| **Phase 4 LLM** (`2,500` / `2,844`) | **Sinh câu đa kịch bản chuẩn SemEval-V2 bằng LLM** (`phase4.txt`): tạo câu đối lập đa bộ ba theo văn phong tin tức/giao thông (kèm tag nguồn như `| VnExpress`, `# tintuc` và `6.6%` câu rỗng `[]`). | Cân bằng 3 nhãn (`40.2% NEG / 28.2% NEU / 31.6% POS`), nhưng Opinion dài **`9.66 ± 3.90`** tok (**`92.4% ≥ 5` tok**; KS = 0.5237, p = 4.68e-321). |

> **Quản trị an toàn (Stage-0):** Bóc `2,125` hashtag trên `1,003` dòng synthetic, **cách ly 100% synthetic chỉ ở `train`** (`dev=688` và `test=688` hoàn toàn thật) và tách sẵn 3 tập ablation (`aste_frozen_ablation_{expert,cda,phase4}`).

---

## 4. Câu Chốt 30 Giây & Trích Dẫn Cốt Lõi

> **Chốt với thầy:** *“RadiNet đạt `44.27%` Strict / `60.24% IoU ≥ 0.50` / `85.05%` Aspect trên `6,880` câu thật sạch — ngang `EPISA (45.4%)` của Polish-ASTE dù Opinion dài gấp đôi và quy mô gấp 6 lần, đồng thời vượt EmoGRACE (Springer SNAM 2026) cả về độ khó lẫn quy mô. Chỉ cần chờ `ViT5`/`mT5` đang chạy xong và thêm 1 lượt sanity check trên English `SemEval 14res/16res`, bài đã đủ chắc để viết hướng Resource + Evaluation Protocol.”*

- **Lango et al. (2025).** *Polish-ASTE: Aspect-Sentiment Triplet Extraction Datasets for Polish.* arXiv:2502.20046 *(Mốc Strict ~45%, độ khó multi-word opinion, sanity check Anh).*
- **Zorenböhmer, C., Schmidt, S., & Resch, B. (2026).** *EmoGRACE: Aspect-based emotion analysis for social media data.* Springer SNAM *(Miền thiên tai, `2,621` Tweets, `70.1%` ATE, `46.9%` 2-tuple).*
- **Artstein & Poesio (2008)** (CL) & **Hripcsak & Rothschild (2005)** (JAMIA) *(IAA: κ cực tính + Pairwise F1 span).*
- **Lee et al. (2022)** (ACL), **Kaushik et al. (2020)** (ICLR), **Koehn (2004)** (EMNLP) *(Dedup rò rỉ, CDA, Bootstrap `10,000` lần).*
