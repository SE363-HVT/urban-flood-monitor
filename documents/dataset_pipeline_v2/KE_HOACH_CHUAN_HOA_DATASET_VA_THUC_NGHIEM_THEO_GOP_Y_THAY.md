# KẾ HOẠCH CHUẨN HÓA DATASET QUỐC TẾ & THỰC NGHIỆM TOÀN DIỆN (THEO 5 GÓP Ý CỦA THẦY)

> **Dự án:** RadiNet — Khai phá Bộ ba Khía cạnh – Ý kiến – Cảm xúc (Location-Anchored Flood Impact ASTE) cho Giám sát Ngập lụt Đô thị TP.HCM  
> **Phạm vi dữ liệu nền:** Kế thừa trọn vẹn kho **`12,749` câu** đã đóng băng sạch sau Stage-0 (**`6,880` câu thật** + **`5,869` câu synthetic cách ly train-only**, `0` hashtag rò rỉ, `0` near-duplicate `train↔test`) — **KHÔNG gán lại từ đầu**, mà **chuẩn hóa bài bản theo quy trình 12 giai đoạn quốc tế** để lấy đầy đủ bộ thông số (IAA đa vòng, tỷ lệ sửa chuyên gia, KS-test, Ablation Human vs. LLM, Đa phương pháp Làm giàu, Phân tích Lỗi, và Kiến trúc Baseline đề xuất).  
> **Đội ngũ thực thi:** **2 thành viên (Thuận & Hưng)** — thiết kế tách luồng rõ ràng để bắt tay làm song song ngay lập tức.  
> **Tài liệu liên kết:**  
> - Quy trình 12 giai đoạn quốc tế: [`QUY_TRINH_CHUAN_BAO_CAO_BAI_BAO_ASTE.md`](QUY_TRINH_CHUAN_BAO_CAO_BAI_BAO_ASTE.md)  
> - Cẩm nang gán nhãn đã nâng cấp v2.1 (Anti-Greedy): [`CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md`](CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md)  
> - File phân công trực tiếp Giai đoạn 1 (Quy trình Gán nhãn & IAA 4 vòng + Prompt Agent): [`PHAN_CONG_QUY_TRINH_GAN_NHAN_VA_DO_IAA_2_NGUOI.md`](PHAN_CONG_QUY_TRINH_GAN_NHAN_VA_DO_IAA_2_NGUOI.md)  
> - Tóm tắt số liệu Stage-0 hiện tại: [`BAO_CAO_TRINH_BAY_THAY_PAPER_ASTE.md`](../BAO_CAO_TRINH_BAY_THAY_PAPER_ASTE.md)

> **Cập nhật đồng bộ Lộ trình Thực thi (Khớp với Bộ 2 Báo cáo PDF gửi Giảng viên):**  
> - **Giai đoạn 1 (Đang làm):** Giữ nguyên 100% quy trình 4 vòng Pilot IAA (`350` mẫu) → rà Anti-Greedy `1,432` câu → Expert QC `< 5%`. Ngưỡng R4 được gọi chuẩn xác là **Cổng Dừng Mục Tiêu** *(tham chiếu chuẩn Artstein & Poesio 2008, Landis & Koch 1977, UIT-ViSD4SA > 80%, Vi-AbSQA κ = 0.81, Polish-ASTE QC < 5%)*.  
> - **Giai đoạn 2 (Chốt thứ tự 4 bước sau khi khóa Master v2):** **`2.1` Phân tích lỗi nền (`E1–E6`) → `2.2` Làm giàu dữ liệu bảo toàn span (`M0–M6`) → `2.3` Phân tích lỗi đối chứng (After Augmentation) + Sanity Check `SemEval` → `2.4` Thực nghiệm bỏ mẫu gán tay vs. LLM**.  
> - **Khối E / Phần 6 (`FloodSpan-ASTE`):** **Tạm hoãn (Future Work ngoài phạm vi đợt này)** để tập trung hoàn thiện chất lượng dữ liệu, phân tích lỗi và thực nghiệm trên dàn mô hình nền đã xây (`PhoBERT`, `BARTpho`, `XLM-R/V`, `mT5`) kịp tiến độ.  
> - **Báo cáo PDF đồng bộ:** [`BAO_CAO_TONG_QUAN_HE_THONG_RADINET.pdf`](BAO_CAO_TONG_QUAN_HE_THONG_RADINET.pdf) & [`BAO_CAO_QUY_TRINH_GAN_NHAN_VA_CHUAN_HOA_DATASET_RADINET_V2.pdf`](BAO_CAO_QUY_TRINH_GAN_NHAN_VA_CHUAN_HOA_DATASET_RADINET_V2.pdf).


---

## TỔNG QUAN: ÁNH XẠ 5 GÓP Ý CỦA THẦY → 5 KHỐI CÔNG VIỆC & THÔNG SỐ ĐẦU RA

| # | Góp ý trực tiếp của Thầy | Lỗ hổng của quy trình cũ | Khối giải pháp chuẩn quốc tế trong Kế hoạch này | Thông số & Bảng/Hình bắt buộc đưa vào Paper |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **Làm rõ quy trình gán nhãn; đo Cohen's $\kappa$ nhiều vòng nhỏ thay vì `2,000` mẫu 1 lần** | Gán 1 cục `2,000` mẫu (`phase2.txt`) không qua vòng pilot hiệu chuẩn → thiếu *IAA learning curve*, lỗi biên Opinion dài (`21.5% ≥ 8` tok) kéo Strict F1 xuống `32.15%`. | **Khối A (Phần 2):** Áp dụng **Guideline v2.0** (*Focused Core Opinion & Controlled Splitting*) + **4 vòng Pilot mù tăng dần (`50 → 75 → 100 → 125` = `350` mẫu)** + chuẩn hóa có mục tiêu nhóm `1,829` triplet dài/dính dấu phẩy. | • **Hình 1:** Đường cong IAA 4 vòng (Pairwise Span-F1 & Polarity $\kappa$)<br>• **Bảng 2:** Thống kê IAA 4 vòng + Expert QC Correction Rate (`< 5%`)<br>• **Bảng 3:** Ablation `v1-frozen` vs. `v2-focused` |
| **2** | **Phân tích lỗi (Error Analysis)** | Mới chỉ có tổng Strict F1 (`44.27%`) và độ dài Opinion, chưa có phân loại 6 nhóm lỗi, lát cắt `News` vs. `Social`, `Prefix` vs. `Non-Prefix`, ma trận nhầm lẫn cực tính và case study. | **Khối D (Phần 5):** Xây dựng script `error_analysis_aste.py` chạy tự động trên đầu ra của các mô hình tốt nhất tại tập test `688` câu. | • **Bảng 7:** Phân rã 6 nhóm lỗi (`E1–E6`) theo %<br>• **Hình 2:** Đường cong suy giảm F1 theo độ dài & dấu phẩy<br>• **Bảng 8:** Lát cắt `News` vs. `Social`, `Prefix` vs. `Non-Prefix`, Confusion Matrix & 10 Case Studies |
| **3** | **Thử nhiều phương pháp làm giàu dữ liệu** | 2/3 nguồn synthetic cũ (`CDA` 13.51 tok, `Phase 4` 9.66 tok) bị phình Opinion, khiến `XLM-R POS F1` tụt `−14.03%`; chưa so sánh các kỹ thuật làm giàu bảo toàn span hiện đại. | **Khối C (Phần 4):** Benchmark **6 phương pháp tăng cường bảo toàn span** (*Expert Gazetteer*, *Minimal-Edit CDA v2*, *Entity Swap + PhoBERT-MLM*, *T2S/GenDA Label-to-Text*, *LLM + Self-Reflection Verifier*, *KS-Gated Mixture*), tất cả ràng buộc `len(O) ∈ [2, 6]` và **KS-test < 0.25**. | • **Bảng 6:** So sánh 6 phương pháp làm giàu (Strict, IoU-50, POS F1, KS-stat, Human Accept-Rate, Bootstrap $p$-value) |
| **4** | **Thử bỏ `2,000` record gán nhãn tay để so sánh hiệu năng giữa LLM gán và gán nhãn tay** | Chưa định lượng được giá trị gia tăng của công sức gán tay (`Phase 1 + Phase 2 ≈ 2,027` mẫu thật trong train) so với để LLM gán tự động theo cùng Guideline. | **Khối B (Phần 3):** Thực nghiệm **6 nhánh đối chứng chặt** trên cùng test `688` câu: `Full Real (5,504)` vs. `Drop 2k Human (3,477)` vs. `Replace 2k by LLM (5,504)` + **đối đầu cùng kích thước `2,027 Human` vs. `2,027 LLM Raw` vs. `2,027 LLM+Verifier`**. | • **Bảng 5:** Ma trận Ablation Human vs. LLM (Strict, IoU-50, POS F1, Label Noise %, Chi phí/Giờ công Pareto) |
| **5** | **Thử đề xuất 1 baseline** | Baseline hiện tại (`train_phobert_semeval_v2.py`) dùng BIO 5 nhãn phẳng (ghi đè span, lỗi `pad_id=0`, mean-pool mờ biên, thiếu hard-negative & empty-gate). | **Khối E (Phần 6):** Đề xuất kiến trúc **`FloodSpan-ASTE`** (*Boundary-Aware Span Encoder + Biaffine Distance Pair Scorer + Focal-Dice Loss + Hard-Negative Sampling + Empty-Sentence Gate*) + Sanity Check trên `SemEval 14res/16res`. | • **Hình 3:** Kiến trúc `FloodSpan-ASTE`<br>• **Bảng 9:** So sánh với SOTA baselines (`PhoBERT-BIO`, `XLM-R`, `ViT5`, `Gemma-4`, `FloodSpan-ASTE`)<br>• **Bảng 10:** Ablation 4 thành phần + Sanity Check tiếng Anh |

---

## PHẦN 1: ĐỐI CHIẾU QUY TRÌNH CHUẨN QUỐC TẾ (BENCHMARKING DATASET PAPERS)

Trước khi thực thi, nhóm đối chiếu trực tiếp quy trình xây dựng dữ liệu của **4 bài báo dataset quốc tế tiêu biểu** (cùng bài toán ASTE/ABSA tiếng Việt hoặc cùng miền thiên tai) theo đúng khung 12 giai đoạn trong [`QUY_TRINH_CHUAN_BAO_CAO_BAI_BAO_ASTE.md`](QUY_TRINH_CHUAN_BAO_CAO_BAI_BAO_ASTE.md):

| Tiêu chí quy trình | **UIT-ViSD4SA** *(PACLIC 2021)* | **Vi-AbSQA** *(ACM TALLIP 2024)* | **Polish-ASTE** *(LREC-COLING 2024 / arXiv:2502.20046)* | **EmoGRACE** *(Springer SNAM 2026)* | **RadiNet v2.0 (Đề xuất chuẩn hóa)** |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Ngôn ngữ & Miền** | Tiếng Việt (Smartphone) | Tiếng Việt (Nhà hàng) | Tiếng Ba Lan (Khách sạn, 2 miền) | Tiếng Anh (Thiên tai: cháy/ngập) | **Tiếng Việt (Ngập lụt đô thị TP.HCM)** |
| **Cấu trúc nhãn** | `(Aspect_Span, Category, Polarity)` | 4-tuple explicit + implicit | 3-tuple `(A, O, POL)` chuẩn SemEval | 2-tuple `(Aspect, Emotion)` (không có O) | **3-tuple `(A, O, POL)` + `9.6%` câu rỗng `[]`** |
| **Quy tắc biên Opinion** | **Span liên tục ngắn nhất** chứa ý kiến | Theo hướng dẫn phân tầng | **Span ngắn nhất bảo toàn cường độ** (TB `2.62` từ) | Không trích Opinion | **Anti-Greedy Core Opinion (lấy trọn ý chính liền mạch, KHÔNG ép trần cứng `≤ 7` tok, cấm tham lam sau dấu phẩy) + Tách đa bộ ba theo Cổng 4-Check** |
| **Huấn luyện & Pilot IAA** | **4 vòng lặp** × `30–70` mẫu/vòng; tính Pairwise F1 sau mỗi vòng; họp sửa guideline | **5 vòng lặp** hiệu chuẩn tới khi $\kappa = 0.81$ | Chuyên gia NLP viết guideline + Q&A; chấm lại `50` mẫu kiểm định (`78%` câu) | Họp thảo luận trực tiếp (`89%` ký tự — tự nhận yếu điểm *peer conformity*) | **4 vòng mù 100%** (`50 → 75 → 100 → 125` = `350` mẫu); tách hoàn toàn pha chấm mù & pha họp phân xử |
| **Thước đo IAA & Stopping Gate** | Pairwise F1 *(Hripcsak & Rothschild, 2005)*, **Gate `> 80%`** | Cohen's $\kappa = 0.81$ | Sentence agreement `78%` + **Expert QC Correction `< 5%`** | Character agreement | **Pairwise Span-F1** (Aspect `≥ 85%`, Op IoU-50 `≥ 80%`, Triplet Strict `≥ 65%`) + **Polarity $\kappa \ge 0.85$** + **QC `< 5%`** |
| **Chống rò rỉ & Khử trùng lặp** | Chia 7/1/2 | TF-IDF dedup + stratified 7/1/2 | Tách thông cáo báo chí thành OOD riêng; chia 60/20/20 | Lọc retweet | **Exact hash + `parent_id` + TF-IDF/Jaccard `≥ 0.90` (`0` rò rỉ)** + bóc `5,457` hashtag + tách cờ `News` vs. `Social` + `split_ids.json` SHA-256 |
| **Kiểm chứng mô hình & Tài liệu** | BiLSTM / PhoBERT | ViT5 / mT5 | `EPISA` (`45.4%`), `GTS` + **Sanity check English SemEval** + CC BY-SA | BERT/RoBERTa (`46.9%` 2-tuple) | **`FloodSpan-ASTE` (đề xuất)** + `PhoBERT` + `XLM-R` + `ViT5` + `Gemma-4` + **Sanity check English `SemEval 14res/16res`** + Datasheet & Data Statement v2 |

> **Kết luận chiến lược:** Khi hoàn tất 5 khối trong kế hoạch này, **RadiNet v2.0** sẽ **vượt chuẩn cả 4 paper tham chiếu** trên mọi tiêu chí phản biện của một *Resource + Evaluation Protocol Paper*.

---

## PHẦN 2 (GÓP Ý #1): QUY TRÌNH GÁN NHÃN & ĐO COHEN'S $\kappa$ / IAA ĐA VÒNG

### 2.1. Vì sao phải chia nhỏ thành 4 vòng thay vì đo 1 lần trên `2,000` mẫu?
* Trong lịch sử kho `data/validate_label/`, nhóm từng chạy `phase1.txt` (`500` câu) và `phase2.txt` (`2,000` câu) dồn thành 1 đợt lớn. Cách làm này có 2 nhược điểm học thuật mà hội đồng phản biện (và Thầy) chỉ ra ngay:
  1. **Không chứng minh được sự hội tụ (*Calibration Learning Curve*):** Không thấy chất lượng đồng thuận tăng dần sau mỗi lần cập nhật guideline như *UIT-ViSD4SA* (4 vòng) hay *Vi-AbSQA* (5 vòng).
  2. **Tích tụ lỗi hệ thống (Drift Accumulation):** Nếu người gán hiểu lệch một biên nhỏ (ví dụ cắt dính dấu phẩy hay bỏ qua vế `POS`), lỗi đó bị nhân bản ra cả 2,000 mẫu thay vì được chặn ngay từ mẫu thứ 50.

### 2.2. Thiết kế 4 Vòng Pilot & Hiệu Chuẩn Độc Lập (350 mẫu phân tầng, Mù 100%)

**Nguyên tắc lấy mẫu:** Trích ngẫu nhiên có phân tầng **350 câu thật không trùng lặp** từ tập `6,880` câu thật sạch (đã gỡ hashtag, giữ văn bản trắng **không kèm bất kỳ pre-label hay gợi ý AI nào**), chia thành 4 lô độc lập theo tỷ lệ thực tế của kho (`40% News / 60% Social`; `~70% NEG / 15% NEU / 10% POS / 10% Empty []`; cố tình đảm bảo mỗi vòng có **`≥ 35%` câu chứa Opinion dài hoặc dấu phẩy** để ép hai người cọ xát đúng vùng khó nhất!).

| Vòng | Số câu (`N`) | Quy trình thực thi bắt buộc (2 người: Thuận & Hưng) | Cập nhật Guideline sau vòng | Mục tiêu Cổng kiểm định (Gate) |
| :-: | :-: | :--- | :--- | :--- |
| **Vòng 1 (`R1`)** | **50 câu** | Đọc kỹ **Guideline v2.0** → Chấm **mù độc lập 100%** (cấm trao đổi trong lúc chấm) → Chạy script `compute_iaa_round.py` → Họp phân xử 100% ca lệch → Ghi biên bản *Error Log R1*. | Cập nhật **v2.0 → v2.1** (chốt các từ rìa hay lệch nhất như `phải`, `vẫn còn`, `nước`). | Chẩn đoán điểm lệch ban đầu *(không bắt buộc pass gate, dự kiến Triplet Strict ~`50–58%`, Polarity $\kappa \approx 0.78–0.85$)*. |
| **Vòng 2 (`R2`)** | **75 câu** | Áp dụng **v2.1** → Chấm mù độc lập → Tính đủ 6 chỉ số IAA → Họp phân xử các ca lệch ranh giới & ca tách đa triplet (Cổng 4-Check). | Cập nhật **v2.1 → v2.2** (bổ sung bảng FAQ 15 ca biên khó). | Aspect F1 `≥ 82%`, Op IoU-50 `≥ 74%`, Triplet Strict `≥ 58%`, Polarity $\kappa \ge 0.82$. |
| **Vòng 3 (`R3`)** | **100 câu** | Áp dụng **v2.2** → Chấm mù độc lập → Tính đủ 6 chỉ số IAA → Chốt toàn bộ ngoại lệ còn sót. | Đóng băng **Guideline v2.3 (Final)** — từ vòng này cấm sửa luật. | Aspect F1 `≥ 85%`, Op IoU-50 `≥ 78%`, Triplet Strict `≥ 63%`, Polarity $\kappa \ge 0.85$. |
| **Vòng 4 (`R4 — Certification`)** | **125 câu** | **Vòng kiểm định khóa chuẩn** trên Guideline v2.3 đã đóng băng → Chấm mù độc lập hoàn toàn → Chốt con số IAA công bố chính thức trong §3.5. | **Không sửa guideline.** Tập vàng sau phân xử lưu làm `iaa_r4_gold.txt`. | **CỔNG DỪNG MỤC TIÊU (tham chiếu chuẩn quốc tế):** Aspect F1 **`≥ 85%`**, Op IoU-50 **`≥ 80%`**, Op Strict **`≥ 70%`**, Triplet Strict **`≥ 65%`**, Polarity **$\kappa \ge 0.85$**, Empty **$\kappa \ge 0.80$**. |

> ⚠️ **Lưu ý quan trọng về đạo đức phương pháp (tránh lỗi *peer conformity* của EmoGRACE):**
> - Hai người chấm **tuyệt đối không trao đổi** khi đang chạy một vòng; mọi thảo luận chỉ diễn ra **sau khi script đã khóa file `round_k_metrics.json` kèm timestamp và SHA-256**.
> - **Đúng công thức học thuật** (*Artstein & Poesio, 2008*; *Hripcsak & Rothschild, 2005*): Dùng **Pairwise F1** cho span (vì số span âm tính là vô hạn nên $\kappa$ không dùng cho span) và chỉ dùng **Cohen's $\kappa$** cho các biến phân loại rời rạc (**Polarity `NEG/NEU/POS`** trên tập cặp khớp và **Empty vs. Non-Empty** ở cấp câu).

### 2.3. Bảng Log Thông Số Bắt Buộc Ghi Nhận Qua 4 Vòng (Mẫu sẵn điền vào Paper)

| Vòng | $N$ | Empty $\kappa$ | Polarity $\kappa$ *(matched)* | Aspect Pairwise F1 | Opinion Strict F1 | Opinion IoU-50 F1 | Triplet Strict F1 | Triplet IoU-50 F1 | Mean Op Len (A1 / A2) | Tỷ lệ sửa QC (%) |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| `R1` | 50 | `___` | `___` | `___%` | `___%` | `___%` | `___%` | `___%` | `___ / ___` | `___%` |
| `R2` | 75 | `___` | `___` | `___%` | `___%` | `___%` | `___%` | `___%` | `___ / ___` | `___%` |
| `R3` | 100 | `___` | `___` | `___%` | `___%` | `___%` | `___%` | `___%` | `___ / ___` | `___%` |
| `R4` | 125 | `___` | `___` | `___%` | `___%` | `___%` | `___%` | `___%` | `___ / ___` | `___%` |

### 2.4. Chuẩn Hóa Chống Tham Lam Có Mục Tiêu Trên Master `12,749` (Anti-Greedy v2.1)
Thay vì ép cắt cứng `≤ 7` token (dễ làm cụt các cụm vị từ tiếng Việt dài tự nhiên `8–10` token), bản Master chuẩn mới nhất `data/processed/aste_frozen_real_plus_allsyn/master_frozen_12k7.jsonl` gắn cờ mềm `needs_anti_greedy_review` chỉ cho các câu **Opinion dính dấu `,` / `;`** HOẶC **Opinion `≥ 10` token** (chi tiết phân công từng bước & Prompt Agent xem tại [`PHAN_CONG_QUY_TRINH_GAN_NHAN_VA_DO_IAA_2_NGUOI.md`](PHAN_CONG_QUY_TRINH_GAN_NHAN_VA_DO_IAA_2_NGUOI.md)):

| Phân vùng (Master sạch `master_frozen_12k7.jsonl`) | Tổng câu thật | Số câu bị gắn cờ `needs_anti_greedy_review` | Phân công xử lý (Thuận & Hưng) |
| :--- | :---: | :---: | :--- |
| `train` | `5,504` | **`1,168` câu** | Chia đôi 50–50: Thuận `584` câu, Hưng `584` câu (Agent đề xuất `KEEP / TRIM / SPLIT` + người dò lại). |
| `dev` | `688` | **`146` câu** | Double-checked 100% bởi cả Thuận & Hưng. |
| `test` | `688` | **`118` câu** | Double-checked 100% bởi cả Thuận & Hưng (**ưu tiên sạch tuyệt đối**). |
| **Tổng cộng (Real)** | **`6,880`** | **`1,432` câu** *(chỉ 20.8% tập thật)* | **Mỗi người chỉ rà `848` câu**; đo Expert QC cuối trên `200` câu (Gate `< 5%`); giữ song song `v1-frozen` vs. `v2-clean` để làm Bảng Ablation. |

---

## PHẦN 3 (GÓP Ý #4): THỰC NGHIỆM BỎ `2,000` MẪU GÁN TAY — SO SÁNH HUMAN VS. LLM ANNOTATION

### 3.1. Cơ sở dữ liệu chính xác từ Repo (Đã kiểm toán trực tiếp trên đĩa)
Đối chiếu [`data/validate_label/`](file:///D:/SE363_RAWDATA/data/validate_label) với tập huấn luyện thật đóng băng `aste_frozen_real_only/train_triplets.txt` (`5,504` câu):
* **`Phase 1` (`500` câu)** + **`Phase 2` (`2,000` câu — lô gán tay kiểm định đầu tiên của Thuận & Hưng)** đóng góp chính xác **`2,027` câu thật duy nhất** nằm trong `train_5504` (`405` câu từ `phase1.txt` + `1,622` câu bổ sung từ `phase2.txt`).
* Phần còn lại của `train_5504` là **`3,477` câu thật** (nguồn `Phase 3` + 20 câu mới sạch).
* **Tập đánh giá (`dev = 688`, `test = 688`) giữ ĐÓNG BĂNG 100% CỐ ĐỊNH** trên mọi nhánh thực nghiệm để so sánh công bằng tuyệt đối.

### 3.2. Ma trận Thực nghiệm 6 Nhánh Kiểm Soát Chặt (Tách biệt Yếu tố *Số lượng* vs. *Chất lượng Nhãn*)

Nếu chỉ bỏ đi `2,027` mẫu gán tay rồi thấy F1 giảm, phản biện sẽ hỏi ngược: *"Giảm là do mất chất lượng gán tay, hay chỉ vì tập train bị ít đi 37% dữ liệu?"*. Vì vậy, nhóm thiết kế ma trận **2 tầng (6 nhánh)** chặn đứng hoàn toàn yếu tố nhiễu kích thước:

| Mã nhánh | Cấu hình tập Train (trên cùng `dev=688`, `test=688` thật) | Số câu Train | Mục đích khoa học trả lời câu hỏi của Thầy |
| :---: | :--- | :---: | :--- |
| **`H1`** | **Full Real Train (`P1+P2 Human` + `P3 Rest`)** | `5,504` | Mốc tham chiếu đầy đủ hiện tại. |
| **`H2`** | **Drop 2k Human (`P3 Rest` only — bỏ hoàn toàn `2,027` câu `P1∪P2`)** | `3,477` | Đo **trực tiếp mức sụt giảm khi loại bỏ `2,027` record gán tay** theo đúng yêu cầu của Thầy. |
| **`H3`** | **Replace 2k Human → LLM-Annotated (`P3 Rest` + `2,027` câu gán bằng LLM)** | `5,504` | **Kiểm soát đồng kích thước (`5,504` vs `5,504`):** Thay đúng `2,027` câu đó bằng nhãn do LLM gán (few-shot chuẩn Guideline v2.0 + Auto-Verifier) → Cô lập 100% chênh lệch **chất lượng Human vs. LLM**. |
| **`H4`** | **Pure Human 2k (Chỉ train trên đúng `2,027` câu `P1∪P2` gán tay)** | `2,027` | Đối đầu trực tiếp 1-vs-1 trên **đúng cùng 2,027 văn bản gốc** với `H5` & `H6`. |
| **`H5`** | **Pure LLM-Raw 2k (Chỉ train trên đúng `2,027` câu đó do LLM gán thô)** | `2,027` | Đo hiệu năng **LLM gán nhãn trực tiếp** (ví dụ `Gemma-4-26B` / `Qwen2.5-32B` / `Gemini-2.5` 5-shot + Guideline v2.0). |
| **`H6`** | **Pure LLM + Verifier 2k (`H5` qua bộ lọc kiểm chứng tự động + biên v2.0)** | `2,027` | Kiểm chứng xem **LLM + Rule Verifier** thu hẹp được bao nhiêu khoảng cách so với người gán tay (`H4`). |

* *(Nhánh phụ đối chiếu Synthetic)*: So sánh song song **`Expert Curation` (`2,483` mẫu chuyên gia thiết kế + hậu kiểm)** vs. **`Phase 4 LLM` (`2,500` mẫu LLM sinh)** khi cộng vào cùng gốc `Real Train`.

### 3.3. Bộ Chỉ Số Bắt Buộc Ghi Nhận Cho Bảng 5 (Human vs. LLM)
1. **Chất lượng đầu ra nhãn (Label Audit trên `2,027` câu):** So khớp nhãn LLM (`H5`, `H6`) với nhãn vàng người gán (`H4`): Aspect F1, Opinion Strict/IoU-50 F1, Triplet Strict F1, Polarity $\kappa$, tỷ lệ vi phạm index/verbatim, và tỷ lệ sai `POS`/`Empty`.
2. **Hiệu năng mô hình hạ nguồn (Downstream Model F1 trên `test = 688`, 5 seeds, `mean ± std`):** Chạy trên ít nhất 2 kiến trúc (`PhoBERT-base-v2` và `FloodSpan-ASTE` hoặc `XLM-R-base`) + **Paired Bootstrap $p$-value (`10,000` lần, Koehn 2004)**.
3. **Đường biên Chi phí – Chất lượng (Cost-Quality Pareto):** Ghi rõ **số giờ công người gán** vs. **thời gian/chi phí GPU-API của LLM** cho mỗi điểm F1 đạt được → tạo luận điểm cực sắc bén cho phần Discussion.

---

## PHẦN 4 (GÓP Ý #3): THỬ NGHIỆM ĐA PHƯƠNG PHÁP LÀM GIÀU DỮ LIỆU (MULTI-METHOD AUGMENTATION)

### 4.1. Bài học định lượng từ Stage-0 (Động lực khoa học)
Phát hiện KS-test ở Stage-0 chứng minh nguyên nhân synthetic cũ làm hỏng lớp `POS` (`XLM-R POS F1: 33.33% → 19.30%`):
* `Real Train` có độ dài Opinion TB **`5.37 ± 4.69`** token (sau chuẩn hóa v2.0 dự kiến rút về **`~3.8–4.2`** token).
* Trong khi đó `CDA cũ` có Opinion **`13.51 ± 3.19`** (`KS = 0.7764`) và `Phase 4 cũ` có Opinion **`9.66 ± 3.90`** (`KS = 0.5237`) → mô hình bị lệch phân phối độ dài biên nghiêm trọng ở lớp `POS`!

### 4.2. Thiết kế 6 Phương pháp Làm giàu Bảo toàn Span (*Span-Consistent Augmentation Benchmark*)

**Quy tắc bất biến cho MỌI phương pháp:**
1. **Cách ly 100% chỉ đưa vào `train`** (`dev=688` và `test=688` tuyệt đối chỉ dùng dữ liệu thật).
2. **Không dùng Naive Back-Translation** *(trích dẫn Chen et al., COLING 2022 chứng minh Back-Translation phá hỏng chỉ số span trong ABSA/ASTE)*.
3. **Cổng Kiểm định Phân phối (*Distribution Gate*):** Mọi tập làm giàu phải qua Auto-Verifier (`0` lỗi index, `0` hashtag, `len(O) ∈ [2, 7]`, `0` dấu phẩy trong Opinion) và đo **KS-statistic** so với `Real Train` (mục tiêu `KS < 0.25`) + **Human Acceptance Rate** trên 100 mẫu rút ngẫu nhiên!

| Mã | Phương pháp làm giàu | Cơ sở học thuật quốc tế | Cách triển khai cụ thể trên `RadiNet` | Vai trò mục tiêu |
| :-: | :--- | :--- | :--- | :--- |
| **`M0`** | **`Real-Only` (Control)** | Baseline không tăng cường | `5,504` câu thật sạch (`v2-focused`). | Điểm chuẩn đối chiếu `ΔF1`. |
| **`M1`** | **`Expert Gazetteer Curation`** *(đã có)* | Rule + Gazetteer chuyên gia | `2,483` câu (`3,415` triplets, mean op `4.41` tok), chạy lọc lại biên v2.0. | Kiểm chứng sức mạnh của dữ liệu có cấu trúc chuẩn địa danh NQ 1685. |
| **`M2`** | **`Focused Minimal-Edit CDA v2`** *(nâng cấp `augment_cda_pos.py`)* | *Wu et al. (ACML 2023)*; *CEIB (Chang et al., AAAI 2024)*; *Kaushik et al. (ICLR 2020)* | Lấy câu thật `NEG`, **giữ nguyên 100% ngữ cảnh & Aspect**, chỉ **che đúng span Opinion** và thay thế tối tiểu bằng cụm phục hồi `POS` / cảnh báo `NEU` ngắn **`3–6` token** (ví dụ `ngập sâu nửa bánh xe` → `nước đã rút nhanh` [`POS`] hoặc `cảnh báo nguy cơ ngập` [`NEU`]). | Chữa triệt để lỗi phình 13.51 tok của `CDA v1`; bù lớp hiếm `POS (7.8%)` mà giữ `KS < 0.20`. |
| **`M3`** | **`Span-Preserving Entity Swap + PhoBERT-MLM Unmasking`** | *UDA-MLM (Chen et al., COLING 2022)* | Giữ cố định 100% token trong `[a_start..a_end]` và `[o_start..o_end]`: (a) hoán đổi tên đường/phường/cầu cùng loại (`LOCATION_STREET` ↔ `LOCATION_STREET` từ từ điển NQ 1685), và (b) mask `15%` token ngữ cảnh **nằm ngoài span** rồi dùng `vinai/phobert-base-v2` MLM điền từ thay thế tự nhiên. | Tăng đa dạng ngữ cảnh & địa danh hiếm mà **bảo toàn 100% ranh giới span** (khắc phục điểm yếu của Back-Translation). |
| **`M4`** | **`Label-to-Text Generative Augmentation (T2S / GenDA)`** | *T2S (Zhang et al., EMNLP 2023)*; *GenDA (Wang et al., \*SEM @ ACL 2023)* | Lấy mẫu có điều kiện từ các cặp `(Aspect, Opinion, POL)` thật thuộc lớp hiếm `POS` / `NEU` và cấu trúc đa triplet, yêu cầu LLM sinh câu tin tức/MXH hoàn toàn mới **chứa nguyên văn 100%** các span đó theo quy chuẩn Guideline v2.0. | Tạo câu tự nhiên giàu ngữ cảnh cho lớp hiếm `POS` & `NEU` (thay cho khuôn mẫu cứng). |
| **`M5`** | **`LLM Generator + Self-Reflection Verifier (Phase 4 v2)`** | *GeDa (Mai et al., KBS 2024)*; *IDG (2024)*; *Label-Consistent LLM Agents (2026)* | Tác tử 1 sinh câu đa kịch bản (`NEG/NEU/POS` + `8%` câu rỗng `[]`) với ràng buộc `len(O) ≤ 6`; Tác tử 2 (*Verifier độc lập*) kiểm tra chéo cực tính, ranh giới, cấm dấu phẩy, loại các mẫu không đồng thuận → ghi nhận **Verifier Rejection Rate** & **Human Accept-Rate** trên 100 mẫu. | Chứng minh tác dụng của **tầng Verifier + ràng buộc độ dài** so với `Phase 4 v1` (9.66 tok). |
| **`M6`** | **`KS-Gated Best Mixture`** | Tổ hợp có chọn lọc phân phối | Trộn Top 2–3 phương pháp có `Dev F1` cao nhất & `KS < 0.25`, cân chỉnh tỷ lệ pha trộn (`Real : Aug = 1 : 0.3`, `1 : 0.5`, `1 : 1.0`). | Tìm điểm ngọt (sweet spot) tối đa hóa đồng thời **Strict F1** và **POS F1**. |

---

## PHẦN 5 (GÓP Ý #2): QUY TRÌNH PHÂN TÍCH LỖI HỆ THỐNG (ERROR ANALYSIS PROTOCOL)

Xây dựng bộ công cụ thống nhất `scripts/eval/error_analysis_aste.py` nhận vào `gold_test.txt` (`688` câu) và `pred_test.txt` của mọi mô hình (`PhoBERT-BIO`, `XLM-R`, `ViT5`, `Gemma-4`, `FloodSpan-ASTE`) để xuất tự động 4 nhóm bằng chứng cho §6:

### 5.1. Phân loại Định lượng 6 Nhóm Lỗi Nguyên Tử (*Error Taxonomy*)
Mỗi lỗi *False Negative* / *False Positive* ở mức Strict Triplet được tự động phân vào đúng 1 trong 6 giỏ rời nhau (tổng `= 100%`):

| Mã lỗi | Tên nhóm lỗi | Điều kiện nhận diện tự động | Giả thuyết nguyên nhân & Liên kết kiến trúc |
| :-: | :--- | :--- | :--- |
| **`E1`** | **Aspect Boundary / Missing** | Aspect không khớp exact (hoặc sót hoàn toàn) dù câu có triplet | Thiếu tiền tố (`cầu`, `hầm chui`, `chợ`), sót thực thể phụ thứ 2 trong câu liệt kê đường. |
| **`E2`** | **Opinion Boundary Drift (Near-Miss)** | Aspect đúng + Polarity đúng + `IoU(O_pred, O_gold) ≥ 0.50` nhưng không exact | Trượt 1–2 token rìa (`phải`, `vẫn còn`, `rất`) do BIO/mean-pooling làm mờ ranh giới. |
| **`E3`** | **Multi-Clause / Comma Truncation** | Opinion lệch nặng (`0 < IoU < 0.50`) trên câu có dấu phẩy hoặc `len(O) ≥ 6` | Mô hình cắt cụt ở mệnh đề trước hoặc kéo lê sang mệnh đề sau. |
| **`E4`** | **Multi-Triplet Pairing Mismatch** | Cả `A_pred` và `O_pred` đều tồn tại trong gold nhưng ghép sai cặp `(A_i, O_j)` | Lỗi khoảng cách xa trong câu có `≥ 2` đường/phường (giải quyết bằng Distance-Aware Biaffine). |
| **`E5`** | **Polarity Confusion** | Cả `A` và `O` khớp (hoặc `IoU ≥ 0.50`) nhưng sai nhãn `NEG/NEU/POS` | Phủ định (`"không còn ngập"` bị đoán `NEG`), hoặc tin dự báo (`"nguy cơ ngập"` `NEU` bị đoán `NEG`). |
| **`E6`** | **Empty-Sentence Hallucination / Missed** | Gold = `[]` nhưng model đoán `≥ 1` triplet (hoặc ngược lại) | Không có cổng lọc câu ngoài TP.HCM / quảng cáo / câu hỏi không có trạng thái ngập. |

### 5.2. 4 Lát cắt Bắt Buộc Trong Báo Cáo Phân Tích Lỗi
1. **Đường cong suy giảm theo độ dài Opinion & Dấu phẩy:** Báo cáo Strict F1 & IoU-50 trên 4 thùng `1–2`, `3–4`, `5–7`, `8+` token và tách riêng câu `Có dấu phẩy` vs. `Không dấu phẩy` (đối chiếu trước & sau Guideline v2.0).
2. **Phân rã theo Miền nguồn (`News` `39.4%` vs. `Social` `60.6%`):** Trả lời câu hỏi mô hình mạnh hơn ở tin báo chí chuẩn mực hay bình luận mạng xã hội đầy tiếng lóng/teencode (theo đúng tiền lệ tách thông cáo báo chí của *Polish-ASTE*).
3. **Kiểm toán Đường tắt Tiền tố (`Prefix DOC_FALLBACK` vs. `Non-Prefix`):** Đo riêng F1 trên nhóm câu có tiền tố `Tại TP. Hồ Chí Minh , ...` vs. nhóm câu tự nhiên để chứng minh mô hình không gian lận bằng vị trí `[1,2,3,4]`.
4. **Ma trận Nhầm lẫn 3 Cực tính (`NEG / NEU / POS`) + Bảng 10–12 Case Studies Định tính:** Mỗi nhóm lỗi `E1–E6` trích 2 câu thật điển hình (hiển thị nguyên văn câu, Gold, Pred của `PhoBERT-BIO` cũ vs. `FloodSpan-ASTE` đề xuất) để minh họa rõ cơ chế cải thiện.

---

## PHẦN 6 (FUTURE WORK — TẠM HOÃN ĐỢT NÀY): Ý TƯỞNG KIẾN TRÚC `FloodSpan-ASTE`

### 6.1. Chẩn đoán 5 Điểm Nghẽn Thực Tế Trong Baseline Hiện Tại
Kiểm toán mã nguồn [`train_phobert_semeval_v2.py`](file:///D:/SE363_RAWDATA/AI/phobert/base_v2/semeval_v2/finetune/train_phobert_semeval_v2.py#L179-L256) chỉ ra **5 điểm yếu cấu trúc trực tiếp kìm hãm F1**:
1. **Lỗi mã Padding (`L213`):** `semeval_collate_fn` khởi tạo `input_ids = torch.zeros(...)` → pad bằng ID `0` (là token mở câu `<s>` của PhoBERT, thay vì `pad_token_id = 1`!).
2. **BIO 5 nhãn phẳng không có ràng buộc chuyển trạng thái (`L179–187`):** Ghi đè nhãn khi span chạm/chồng nhau và cho phép sinh chuỗi bất hợp lệ (`O → I-OPN`), thiếu tầng CRF hoặc đánh điểm cặp `(start, end)`.
3. **Mean-Pooling làm mờ ranh giới & mất thông tin độ dài (`L253–256`):** `sequence_output[s:e+1].mean(dim=0)` xóa nhòa tín hiệu token đầu/cuối và độ rộng span — cực hại cho Opinion đa token tiếng Việt.
4. **Exposure Bias & Mất cân bằng cực tính `7.8% POS` (`L249–251`):** Tầng ghép cặp chỉ huấn luyện trên *gold spans* (lúc suy luận phải ghép trên *predicted spans* bị nhiễu) và dùng Cross-Entropy thường với trọng số cứng `[1.0, 1.2, 1.8, 1.8]`.
5. **Thiếu Cổng Lọc Câu Rỗng (`9.6%` tập thật là `[]`):** Mô hình không có nhánh phân loại mức câu để từ chối tin ngoài TP.HCM/quảng cáo, dẫn tới lỗi `E6` (ảo giác triplet).

### 6.2. Kiến trúc Đề xuất: `FloodSpan-ASTE` (Boundary-Aware Span-Pair + Empty-Gate Network)

Kế thừa có chọn lọc các ý tưởng đã được kiểm chứng từ *Span-ASTE* (Xu et al., ACL 2021), *SBN* (Chen et al., EMNLP 2022), *EPISA* (PAKDD 2023) và *ASTE-Transformer* (Naglik & Lango, Findings of EMNLP 2024), nhưng **tối ưu hóa trực tiếp cho 4 đặc thù của ngập lụt đô thị tiếng Việt**:

```mermaid
flowchart TD
    IN["Câu tiếng Việt (đã sửa pad_token_id=1 & map Word↔BPE)"] --> ENC["Backbone Encoder: PhoBERT-base-v2 / XLM-R-base"]
    ENC --> CLS["[CLS] / Mean-Pool Câu"]
    ENC --> TOK["Biểu diễn mức Từ (Word-level h_1..h_n via First+Last BPE)"]

    CLS --> EG["Mô-đun 4: Auxiliary Empty-Sentence Gate\np(has_triplet | x) — BCE Loss"]

    TOK --> SP["Mô-đun 1: Dual-Channel Boundary-Aware Span Scorer\nStart/End Biaffine + Width Embedding e_w(j-i+1)\n+ Span Pruning Top-K_a (Aspect) & Top-K_o (Opinion)"]
    SP --> REPR["Biểu diễn Span Giàu Biên:\ng_{i,j} = [h_i ; h_j ; AttnPool(h_{i:j}) ; e_w(j-i+1)]"]

    REPR --> HN["Mô-đun 2: Distance-Aware Biaffine Pair Scorer\n+ Hard-Negative Sampling (Predicted Non-Gold Pairs)\nz(a,o) = [g_a ; g_o ; g_a ⊙ g_o ; e_dist(a,o)]"]
    HN --> LOSS["Mô-đun 3: Class-Balanced Focal (γ=2.0) + Soft-Dice Loss\n(Cứu trực diện lớp hiếm POS 7.8% & NEU 16.9%)"]

    EG --> DEC["Bộ Giải Mã Hậu Xử Lý (Conflict-Free Decoding)\nNgưỡng Gate τ_empty (tối ưu trên Dev) + NMS loại span chồng lấn"]
    LOSS --> DEC
    DEC --> OUT["Đầu ra chuẩn SemEval-V2:\n[([a_start..a_end], [o_start..o_end], 'POL'), ...] hoặc []"]
```

### 6.3. Công thức Hàm Mất Mát Tổng Hợp & 4 Thành Phần Có Thể Tách Ablation

$$\mathcal{L}_{\text{total}} = \mathcal{L}_{\text{span}} + \lambda_{\text{pair}}\,\mathcal{L}_{\text{pair}}^{\text{Focal+Dice}} + \lambda_{\text{empty}}\,\mathcal{L}_{\text{empty}}^{\text{BCE}}$$

1. **Mô-đun 1 — Dual-Channel Boundary-Aware Span Encoder (`\mathcal{L}_{\text{span}}`):**
   - Chiếu từ BPE về mức **từ/âm tiết gốc** bằng ghép `[h_first_bpe; h_last_bpe]` (khắc phục lỗi lệch subword của PhoBERT).
   - Liệt kê các ứng viên span Aspect (độ dài tối đa `L_a = 8`) và Opinion (`L_o = 10`, phù hợp Guideline v2.0), biểu diễn mỗi span bằng $\mathbf{g}_{i,j} = [\mathbf{h}_i;\ \mathbf{h}_j;\ \text{AttnPool}(\mathbf{h}_{i:j});\ \mathbf{e}_{\text{width}}(j-i+1)]$.
   - Tính điểm ứng viên bằng 2 kênh độc lập (Aspect Scorer & Opinion Scorer) với **Focal BCE Loss**, giữ Top-$K$ ứng viên tốt nhất theo độ dài câu ($K = \lceil \rho \cdot n \rceil$, với $\rho = 0.4$) tương tự *Span-ASTE*.
2. **Mô-đun 2 — Distance-Aware Biaffine Pair Scorer + Hard-Negative Sampling:**
   - Với mọi cặp ứng viên $(s_a, s_o) \in \mathcal{C}_a \times \mathcal{C}_o$, tạo đặc trưng $\mathbf{z}_{a,o} = [\mathbf{g}_a;\ \mathbf{g}_o;\ \mathbf{g}_a \odot \mathbf{g}_o;\ |\mathbf{g}_a - \mathbf{g}_o|;\ \mathbf{e}_{\text{dist}}(s_a, s_o)]$ (nhúng khoảng cách có dấu giữa hai span để chống lỗi `E4` ghép nhầm đường).
   - Trong lúc huấn luyện, đưa **cả các span dự đoán sai có xác suất cao (Hard Negatives)** vào tập cặp với nhãn `NONE` để triệt tiêu *exposure bias*.
3. **Mô-đun 3 — Class-Balanced Focal + Soft-Dice Loss (`\mathcal{L}_{\text{pair}}^{\text{Focal+Dice}}`):**
   - Áp dụng **Focal Loss ($\gamma = 2.0$, $\alpha$ nghịch đảo căn bậc hai tần suất lớp)** cộng **Soft-Dice Loss** (theo *ASTE-Transformer*, EMNLP 2024) để tối ưu trực tiếp gần với F1 trên lớp thiểu số `POS (7.8%)` và `NEU (16.9%)`.
4. **Mô-đun 4 — Auxiliary Empty-Sentence Gate (`\mathcal{L}_{\text{empty}}^{\text{BCE}}`) & NMS Decoding:**
   - Đầu phân loại nhị phân trên `[CLS]` dự đoán $p(\text{empty} \mid x)$. Lúc suy luận, nếu $p(\text{empty} \mid x) > \tau_{\text{empty}}$ (chọn ngưỡng tối ưu `Empty F1 + Strict F1` trên `dev`), khóa cứng đầu ra về `[]`; ngược lại giải mã các triplet không xung đột (Non-Maximum Suppression ưu tiên cặp xác suất cao nhất).

### 6.4. Kế hoạch Ablation & Kiểm Chứng Tái Lập (Sanity Check)
* **Bảng 9 (So sánh liên họ mô hình — 5 seeds, `mean ± std`, Bootstrap `10,000` lần):**
  1. `Rule/Heuristic Baseline` (`18.45%`)
  2. `Gemma-4-26B` (`0-shot` & `5-shot`)
  3. `PhoBERT-base-v2 + BIO` *(baseline hiện tại)*
  4. `XLM-RoBERTa-base + BIO`
  5. `ViT5-base / mT5-base` *(họ Generative Seq2Seq)*
  6. **`FloodSpan-ASTE (PhoBERT-base-v2)` (Đề xuất)** & **`FloodSpan-ASTE (XLM-R-base)`**
* **Bảng 10 (Ablation từng thành phần của `FloodSpan-ASTE`):**
  - `PhoBERT-BIO (gốc)` → `+ Fix pad_token_id=1` → `+ Boundary Span Encoder (M1)` → `+ Distance Pair & Hard-Neg (M2)` → `+ Focal-Dice Loss (M3)` → `+ Empty-Sentence Gate (M4) = Full FloodSpan-ASTE`.
* **English Sanity Check (1 dòng lá chắn phản biện — học *Polish-ASTE*):** Chạy nguyên mã nguồn **`FloodSpan-ASTE (RoBERTa-base)`** trên **`SemEval 14res`** và **`16res`** (định dạng `ASTE-Data-V2` giống hệt RadiNet). Đạt mốc ~`66–71%` Strict F1 sẽ chứng minh 100% kiến trúc không lỗi code và khoảng cách điểm trên RadiNet đến từ độ khó thực chất của miền ngập tiếng Việt.

---

## PHẦN 7: PHÂN CÔNG LỊCH TRÌNH CHI TIẾT CHO 2 NGƯỜI (THUẬN & HƯNG — 4 SPRINT)

Kế hoạch thiết kế theo **4 Sprint (mỗi Sprint 4–6 ngày, tổng ~3 tuần)**, chia rõ trách nhiệm chính (**Owner**) và vai trò đồng kiểm (**Co-Owner**) để 2 người chạy song song tối đa hiệu suất:

| Sprint | Mục tiêu trọng tâm | Công việc của **Thuận** | Công việc của **Hưng** | Script / Artifact đầu ra & Cổng Nghiệm Thu (DoD Gate) |
| :-: | :--- | :--- | :--- | :--- |
| **Sprint 1**<br>*(Ngày 1–5)* | **Khối A1: IAA 4 Vòng & Chốt Guideline v2.3** | • Viết script `sample_4round_pilot.py` & `compute_iaa_round.py`<br>• Chấm mù 4 vòng (`50→75→100→125` = `350` câu)<br>• Chủ trì cập nhật FAQ Guideline `v2.0 → v2.3` | • Chấm mù độc lập 4 vòng (`350` câu, cấm xem nhãn Thuận)<br>• Ghi log phân xử tranh chấp (`adjudication_log_r1..r4.csv`)<br>• Vẽ biểu đồ **Hình 1 (IAA Learning Curve)** | • `data/audit/iaa_4rounds/{r1..r4}_metrics.json`<br>• **GATE:** Vòng `R4` đạt Aspect `≥ 85%`, Op IoU-50 `≥ 80%`, Triplet Strict `≥ 65%`, Polarity $\kappa \ge 0.85$, Empty $\kappa \ge 0.80$. |
| **Sprint 2**<br>*(Ngày 6–11)* | **Khối A2 (Chuẩn hóa v2.0 có mục tiêu) + Khối B (Ablation Bỏ 2k Human vs. LLM)** | • Chạy `extract_v2_reannotation_queue.py` lọc `~1,970` câu dài/dính phẩy<br>• Hậu kiểm v2.0 nửa đầu `train` (`~800` câu) + đối soát chéo `dev/test`<br>• Chạy LLM gán nhãn cho `2,027` câu (`H3`, `H5`, `H6`) + đo Label Noise | • Hậu kiểm v2.0 nửa sau `train` (`~800` câu) + đối soát chéo `dev/test`<br>• Đóng băng `aste_frozen_v2_real_only` + chạy audit QC `200` mẫu (`< 5%`)<br>• Train 6 nhánh Human vs. LLM (`H1–H6`, 5 seeds) trên GPU | • `data/processed/aste_frozen_v2_real_only/` + `split_ids.json`<br>• `results/ablation_human_vs_llm_2k.json`<br>• **GATE:** `0` lỗi index, `0` dấu phẩy trong Opinion v2, QC `< 5%`, hoàn thiện **Bảng 2, 3, 5**. |
| **Sprint 3**<br>*(Ngày 12–17)* | **Khối C (6 Phương pháp Làm giàu) + Khối E (Code & Train `FloodSpan-ASTE`)** | • Thiết kế & sinh 4 nhánh làm giàu mới: `M2` (Minimal-Edit CDA v2), `M3` (Entity Swap + PhoBERT-MLM), `M4` (T2S/GenDA), `M5` (LLM + Verifier)<br>• Đo KS-test & chấm **Human Accept-Rate** trên `100` mẫu/phương pháp | • Code kiến trúc **`FloodSpan-ASTE`** (`AI/floodspan/train_floodspan_aste.py`) tích hợp đủ 4 mô-đun (M1–M4) & sửa `pad_token_id=1`<br>• Chạy Ablation 4 thành phần + **English Sanity Check `SemEval 14res/16res`** | • `data/processed/aste_v2_aug_{m1..m6}/`<br>• `AI/floodspan/train_floodspan_aste.py`<br>• `results/augmentation_benchmark.json`<br>• **GATE:** Mọi tập aug đạt `KS < 0.25`; `FloodSpan-ASTE` vượt `PhoBERT-BIO` có ý nghĩa thống kê ($p < 0.05$) và đạt `≥ 65%` trên `SemEval 14res`. |
| **Sprint 4**<br>*(Ngày 18–22)* | **Khối D (Phân tích Lỗi) + Hoàn thiện Bảng/Hình & Datasheet** | • Viết & chạy `scripts/eval/error_analysis_aste.py` xuất 6 nhóm lỗi `E1–E6`, lát cắt `News/Social`, `Prefix/Non-Prefix`, Confusion Matrix & 12 Case Studies<br>• Soạn **Datasheet + Data Statement v2** & tuyên bố bản quyền báo chí | • Chạy vòng chốt 5 seeds cho cấu hình tốt nhất (`FloodSpan-ASTE` + `M6` Best Mixture vs. `PhoBERT`, `XLM-R`, `ViT5`, `Gemma-4`)<br>• Tính Bootstrap `10,000` lần & xuất toàn bộ bảng LaTeX cho §3–§6 | • `results/error_analysis_report.json`<br>• `documents/DATASHEET_AND_DATA_STATEMENT_RADINET.md`<br>• **GATE:** Đủ 100% số liệu cho **10 Bảng + 3 Hình** chuẩn nộp bài báo quốc tế, đóng gói GitHub + Zenodo DOI. |

---

## CHECKLIST TỔNG HỢP 10 BẢNG & 3 HÌNH SẴN SÀNG CHO BÀI BÁO

- [ ] **Bảng 1:** Thống kê toàn kho ngữ liệu `RadiNet v2.0` đối chiếu *Polish-ASTE*, *EmoGRACE*, *Vi-AbSQA*, *SemEval 14res/16res* (§3.8).
- [ ] **Hình 1 & Bảng 2:** Đường cong học IAA qua 4 vòng (`R1–R4`, `350` mẫu) + Tỷ lệ chỉnh sửa chuyên gia QC `< 5%` (§3.5).
- [ ] **Bảng 3:** Hiệu quả chuẩn hóa Guideline `v1-frozen` → `v2-focused` (độ dài Opinion, % dấu phẩy, IAA, Strict F1) (§3.5 & §6).
- [ ] **Bảng 4:** Thống kê khử trùng lặp, tách hashtag (`5,457`), và Protocol Changelog (`v3 → v4 Stage-0 → v5 Focused v2.0`) (§3.4 & §3.7).
- [ ] **Bảng 5:** Thực nghiệm bỏ `2,000` mẫu gán tay — Đối chiếu 6 nhánh **Human vs. LLM Annotation** + Chi phí/Giờ công Pareto (§6).
- [ ] **Bảng 6:** Benchmark **6 Phương pháp Làm giàu Bảo toàn Span** (`M0–M6`) kèm KS-test & Human Acceptance Rate (§6).
- [ ] **Hình 2, Bảng 7 & Bảng 8:** Phân tích Lỗi 6 nhóm (`E1–E6`), đường cong độ dài Opinion, lát cắt `News` vs. `Social`, `Prefix` vs. `Non-Prefix`, Confusion Matrix & Case Studies (§6).
- [ ] **Hình 3, Bảng 9 & Bảng 10:** Kiến trúc **`FloodSpan-ASTE`**, so sánh đa họ mô hình (5 seeds + Bootstrap $p$-value), Ablation 4 thành phần & **Sanity Check `SemEval 14res/16res`** (§5 & §6).
- [ ] **Phụ lục A & B:** **Datasheet for Datasets** (*Gebru et al.*) + **Data Statement for NLP v2** (*Bender & Friedman, TACL 2018*) + Tuyên bố bản quyền phát hành.
