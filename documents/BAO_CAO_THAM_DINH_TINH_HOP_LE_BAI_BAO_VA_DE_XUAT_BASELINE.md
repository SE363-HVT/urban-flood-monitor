# Báo Cáo Thẩm Định Tính Hợp Lệ Cho Bài Báo Khoa Học (Từ Dữ Liệu Đến Mã Nguồn) & Đề Xuất Đặc Trưng Mô Hình Baseline

> **Dự án:** RadiNet — Khai phá Bộ ba Khía cạnh – Ý kiến – Cảm xúc (ASTE) cho Giám sát Ngập lụt Đô thị TP.HCM  
> **Phạm vi thẩm định:** Toàn bộ kho dữ liệu (`data/`), quy trình gán nhãn & độ đồng thuận IAA (`data/validate_label/`, `documents/`), mã nguồn huấn luyện/đánh giá (`AI/`, `scripts/`), và kết quả thực nghiệm trên các checkpoint đã lưu.  
> **Ngày thẩm định:** 02/12/2026

---

## Kết Luận Tổng Quan: **Chưa Hợp Lệ Để Công Bố Ngay (Nhưng Có Thể Khắc Phục Hoàn Toàn)**

Phần **dữ liệu thực tế cốt lõi** của dự án rất có giá trị học thuật: sau khi loại bỏ hoàn toàn dữ liệu tổng hợp (synthetic), kho dữ liệu vẫn còn **6.955 câu thực tế ngoài đời thực** với **8.570 bộ ba ASTE** phủ đủ 3 sắc thái (`NEG`, `NEU`, `POS`) cùng **665 mẫu rỗng/loại bỏ (`[]`)** — quy mô tương đương hoặc lớn hơn nhiều bộ dữ liệu chuẩn SemEval ASTE quốc tế và hoàn toàn đủ mạnh để viết một bài báo đóng góp bộ dữ liệu (*dataset paper*).

Tuy nhiên, **không có phân vùng kiểm thử (`dev`/`test`) hay bảng kết quả nào hiện tại có thể đưa trực tiếp vào bài báo** do tồn tại **5 lỗi nghiêm trọng có thể khiến bài báo bị từ chối ngay ở vòng phản biện** (từ rò rỉ dữ liệu tổng hợp, biến đổi văn bản nhân tạo, sai lệch quy trình báo cáo Cohen's Kappa, cho đến lỗi thiết kế bài toán và đánh giá trong mã nguồn).

---

## Phần 1: Các Phát Hiện Thẩm Định (Dữ Liệu → Gán Nhãn → Mã Nguồn → Thực Nghiệm)

### 🚨 Nhóm 1: 5 Lỗi Nghiêm Trọng Cản Trở Công Bố (Paper-Blocking)

#### 1. Rò rỉ nghiêm trọng dữ liệu tổng hợp theo mẫu (Synthetic Template) vào *mọi* tập Dev/Test (Mâu thuẫn trực tiếp với tuyên bố bài báo)
Tài liệu [README.md](../README.md#L70-L72) tuyên bố: *"Zero synthetic fabrication in evaluation splits... các mẫu tăng cường CDA (890 mẫu) được gắn cờ `TRAIN_ONLY`, đảm bảo tập kiểm thử đại diện 100% bài đăng thực tế từ cộng đồng."*

Trên thực tế:
- Script chia tập [scripts/dataset/create_splits.py](../scripts/dataset/create_splits.py#L42-L98) **không hề lọc bỏ** `is_counterfactual_augmented` hay `data_split_recommendation == "TRAIN_ONLY"`, mà thậm chí phân tầng (stratify) các mẫu này vào cả `dev` và `test`.
- Script [scripts/dataset/enrich_master_v3_to_10k.py](../scripts/dataset/enrich_master_v3_to_10k.py#L385-L494) đã sinh thêm **2.483 câu tổng hợp theo mẫu cố định** (`expert_curation`: tổ hợp `19 tiền tố thời gian × 39 tên đường × 22 khuôn mẫu câu`) cộng dồn với **886 câu** `cda_synthetic_inversion` từ [scripts/dataset/augment_cda_pos.py](../scripts/dataset/augment_cda_pos.py), và chia đều các khuôn mẫu giống hệt nhau này vào cả `train`, `dev` và `test`:

| Phân vùng Kiểm thử (Test Split) | Tổng số câu Test | Số câu Synthetic trong Test | Số mẫu gắn cờ `TRAIN_ONLY` bị lọt vào Test | Tỷ lệ triplet `POS` trong Test đến từ Synthetic |
| :--- | :---: | :---: | :---: | :---: |
| [AI/bartpho/data/test.json](../AI/bartpho/data/test.json) *(dùng trong [BENCHMARK_TABLE.md](../AI/results/BENCHMARK_TABLE.md))* | 462 | **90 (19.5%)** | 90 | **63.8%** (90 / 141) |
| [data/processed/splits/test.json](../data/processed/splits/test.json) | 1.025 | **335 (32.7%)** | 87 | **87.1%** (303 / 348) |
| [data/processed/aste_v3_format/test_triplets.txt](../data/processed/aste_v3_format/test_triplets.txt) | 1.025 | **317 (30.9%)** | 82 | **78.8%** (253 / 321) |
| [data/processed/aste_v4_format/test_triplets.txt](../data/processed/aste_v4_format/test_triplets.txt) | 1.275 | **576 (45.2%)** | 78 | **77.8%** (319 / 410) |
| [data/processed/aste_v4_train_only_syn/test_triplets.txt](../data/processed/aste_v4_train_only_syn/test_triplets.txt) | 1.025 | **317 (30.9%)** | 82 | **78.8%** (253 / 321) *(vẫn kế thừa tập test v3!)* |

**Bằng chứng thực nghiệm về độ thổi phồng điểm số (Chạy đánh giá chỉ đọc trực tiếp trên các checkpoint đã huấn luyện với `aste_v3_format/test_triplets.txt`):**

| Checkpoint Mô hình | Kết quả báo cáo `ALL` (N=1.025) | Chỉ tính `SYNTHETIC` (N=317, 408 gold) | Chỉ tính `REAL` (N=708, 870 gold) | `POS` F1 trên dữ liệu thật (so với báo cáo) |
| :--- | :---: | :---: | :---: | :---: |
| **XLM-R Base (v3)** | 64.44% | **100.00%** (408/408) | **48.21%** (-16.23) | **38.93%** (so với 86.11%) |
| **PhoBERT Base v2 (v3)** | 63.15% | **100.00%** (408/408) | **45.35%** (-17.80) | **35.71%** (so với 86.07%) |
| **BARTpho-word (beams=1)** | 54.87% | **100.00%** (408/408) | **33.56%** (-21.31) | **14.71%** (so với 81.93%) |
| **XLM-R Base (`v4_train_only_syn`)** | 60.77% | 99.02% | **41.73%** (-6.48 so với v3!) | **37.50%** (so với 84.92%) |

Hai phát hiện cực kỳ quan trọng từ phép đo này:
1. Mọi mô hình tinh chỉnh đều **học thuộc lòng 100.00% (408/408)** trên 317 câu tổng hợp nằm trong tập test, làm thổi phồng giả tạo Strict F1 tổng thể thêm **+16 đến +21 điểm** và thổi phồng `POS` F1 thêm **+47 đến +67 điểm**.
2. Khi giữ 2.500 câu synthetic `phase4` chỉ ở tập train (`v4_train_only_syn`), điểm Strict F1 trên dữ liệu thật **sụt giảm mạnh -6.48 điểm** (`48.21% → 41.73%`), riêng `NEU` F1 trên dữ liệu thật rơi từ `46.58%` xuống **`25.55%`** (-21.03 điểm). Điều này chứng minh việc trộn dữ liệu tổng hợp theo mẫu hiện tại đang gây lệch phân phối (distribution shift) và làm hại năng lực tổng quát hóa thực tế.

---

#### 2. Biến đổi văn bản đầu vào nhân tạo (`"Tại TP. Hồ Chí Minh , "` / `"triều cường ở TPHCM"`) và lấy chính tiền tố đó làm nhãn vàng Aspect
Theo [BI_QUYET_GAN_NHAN_VA_AUDIT_DATASET_ASTE.md](BI_QUYET_GAN_NHAN_VA_AUDIT_DATASET_ASTE.md#L49-L71), các bài đăng thiếu tên đường cụ thể đã bị **chèn nhân tạo** tiền tố `"Tại TP. Hồ Chí Minh , "` hoặc `"Tại TPHCM , "` vào đầu câu (và sửa chữ `"triều cường"` thành `"triều cường ở TPHCM"`).
- Trong `aste_v3_format`: **23.0% tập train (1.885 câu)**, **24.0% tập dev (246 câu)** và **22.8% tập test (234 câu)** có chứa tiền tố nhân tạo này.
- Trong tập test, **173 câu (186 triplet = 14.6% tổng số nhãn vàng của test)** gán chính tiền tố chèn thêm (`token [1..4]` hoặc `[1]`) làm **Aspect**.
- Hệ quả: mô hình dễ dàng học **đường tắt vị trí (spurious shortcut)** — chỉ cần thấy đầu câu có `"Tại TP. Hồ Chí Minh ,"` là gán Aspect ngay (đạt `A-F1 = 87.00%` trên nhóm này, nhưng `O-F1` chỉ đạt `37.33%` và `POS F1` chỉ còn **`11.11%`**). Khi triển khai ngoài thực tế, người dùng mạng xã hội không bao giờ tự gõ tiền tố này vào bài đăng.
- Lưu ý thêm: báo cáo [PHASE2_EVALUATION_COHEN_KAPPA_AND_PHASE3_ALLOCATION.md](PHASE2_EVALUATION_COHEN_KAPPA_AND_PHASE3_ALLOCATION.md#L126-L127) khẳng định bản của Thuận ở Phase 2 đã xóa sạch tiền tố nhân tạo, nhưng kiểm tra trực tiếp [data/validate_label/thuan/phase2.txt](../data/validate_label/thuan/phase2.txt) cho thấy vẫn còn **766 dòng (38.3%)** mang tiền tố này.

---

#### 3. Vấn đề tính liêm chính và phương pháp luận trong báo cáo Độ đồng thuận Liên đánh giá viên (Cohen's Kappa)
Tài liệu [PHASE2_EVALUATION_COHEN_KAPPA_AND_PHASE3_ALLOCATION.md](PHASE2_EVALUATION_COHEN_KAPPA_AND_PHASE3_ALLOCATION.md#L15-L23) soạn sẵn đoạn văn LaTeX cho bài báo khẳng định: *"2.000 câu (20% toàn bộ kho dữ liệu) được hai người gán nhãn độc lập hoàn toàn (double-blind)... không trao đổi chéo"*, báo cáo Relaxed Triplet F1 = `70.37%` và Polarity $\kappa = 0.8806$.

Có **4 lỗ hổng phương pháp nghiêm trọng** nếu báo cáo nguyên văn như vậy:
1. **Dùng tiến trình tự động gọi AI Agent nhưng báo cáo là gán nhãn người độc lập:** Tệp log [data/validate_label/hung/phase2_daemon.log](../data/validate_label/hung/phase2_daemon.log#L1-L120) cho thấy tệp `phase2.txt` của Hưng được sinh bởi **daemon tự động gọi CLI `agy`** qua 32 lô, trong đó **6 lô (300 câu) bị timeout và rơi về kịch bản kiểm định fallback tự động**. Việc báo cáo đây là *"double-blind independent human annotation"* là không hợp lệ về mặt đạo đức và chuẩn mực nghiên cứu.
2. **Thiên lệch neo nhãn ban đầu (Pre-label Anchoring Bias):** Cả hai phía đều bắt đầu chỉnh sửa từ cùng một tệp đã gán nhãn sẵn [master_10k_triplets.txt](../data/processed/aste_v2_format/master_10k_triplets.txt) (**35.0%** số dòng của Hưng và **16.4%** của Thuận giữ y nguyên nhãn gốc tự động; **12.9%** giống nhau ở cả 3 bản). Khi cùng sửa trên một bản pre-label chung, độ đồng thuận bị đẩy cao hơn đáng kể so với gán nhãn độc lập từ văn bản trắng.
3. **Lệch chuẩn đo lường (Relaxed IAA vs. Strict Benchmark):** Toàn bộ các mô hình đều được chấm bằng **Strict Triplet F1**, nhưng IAA chỉ báo cáo **Relaxed Triplet F1 (`70.37%`)**. Khi đo trực tiếp **Strict Triplet Agreement** giữa [thuan/phase2.txt](../data/validate_label/thuan/phase2.txt) và [hung/phase2.txt](../data/validate_label/hung/phase2.txt), độ đồng thuận khớp tuyệt đối chỉ đạt **`35.56% F1`** (`P=36.26%`, `R=34.88%`, chỉ khớp tuyệt đối 908/2.603 triplet) — nguyên nhân chính là sai lệch ranh giới cụm Opinion (`Opinion token F1 = 65.36%`).
4. **Lệch phân bố ở Phase 3:** Có tới **64.1%** (2.483 / 3.874 câu) trong [data/validate_label/hung/phase3.txt](../data/validate_label/hung/phase3.txt) là câu tổng hợp `expert_curation`.

---

#### 4. Rò rỉ văn bản trùng lặp xuyên phân vùng & Mâu thuẫn nhãn trong `aste_v3_format`
Tệp [data/processed/aste_v3_format/split_metadata.json](../data/processed/aste_v3_format/split_metadata.json#L8-L12) ghi `"cross_split_norm_text_overlap": 0`. Tuy nhiên, khi chuẩn hóa bỏ dấu câu/ký tự đặc biệt và tiền tố nhân tạo, vẫn phát hiện:
- **17 cặp trùng hoàn toàn giữa `train ∩ test`** (15 cặp ngay cả khi chưa bỏ tiền tố), **21 cặp giữa `train ∩ dev`** và **3 cặp giữa `dev ∩ test`** (chỉ khác nhau ở dấu ngoặc kép `"`, dấu `*`, emoji `👇` ở cuối, hoặc `Tại TPHCM` vs `Tại TP. Hồ Chí Minh`).
- Nghiêm trọng hơn, các câu giống hệt nhau lại bị **gán nhãn mâu thuẫn** giữa các tập (ví dụ: dòng 315 tập test gán `NEG` còn dòng 4393 tập train gán `NEU`; dòng 76 tập test có 1 triplet còn dòng 4775 tập train có 2 triplet).

---

#### 5. Các lỗi lớn trong Mã nguồn Mô hình, Dạng thức Tác vụ & Giao thức Đánh giá

| Hạng mục | Lỗi phát hiện | Vị trí mã nguồn | Tác động khoa học |
| :--- | :--- | :--- | :--- |
| **Dạng thức Seq2Seq bất hợp lý** | Đưa vào **câu văn thô không đánh số token**, nhưng ép BARTpho/mT5 sinh ra **chỉ số nguyên 0-based** `( 25 26 27 \| 28 29 30 \| NEG )`. | [AI/adapters/seq2seq_semeval_v2.py](../AI/adapters/seq2seq_semeval_v2.py#L140-L167), [semeval_v2_loader.py](../AI/adapters/semeval_v2_loader.py#L105-L121) | Kiến trúc Transformer rất kém trong việc đếm vị trí token thủ công qua subword → BARTpho rơi xuống **33.56% F1** trên dữ liệu thật (thậm chí sinh chỉ số vượt độ dài câu), làm phép đối sánh Seq2Seq vs. Extractive mất giá trị. |
| **Lệch giải mã giữa Val và Test (`beams=1` vs `4`)** | Chọn checkpoint trên tập val bằng `num_beams=1` (greedy), nhưng đánh giá test bằng `num_beams=4, early_stopping=True`. | [AI/adapters/seq2seq_semeval_v2.py](../AI/adapters/seq2seq_semeval_v2.py#L368), [L438](../AI/adapters/seq2seq_semeval_v2.py#L438) | Làm BARTpho-word sụt **-4.91 điểm F1** (`54.87% → 49.96%`) chỉ do đổi cấu hình giải mã. |
| **Thiếu tách từ (Word Segmentation) cho mô hình cấp từ** | `vinai/phobert-base-v2`, `phobert-large`, `bartpho-word-base` được tiền huấn luyện trên tiếng Việt có tách từ ghép (`_`), nhưng mã nguồn nạp âm tiết tách bằng khoảng trắng thô. | [train_phobert_semeval_v2.py](../AI/phobert/base_v2/semeval_v2/finetune/train_phobert_semeval_v2.py#L97-L118), [seq2seq_semeval_v2.py](../AI/adapters/seq2seq_semeval_v2.py#L154) | Gây bất lợi không công bằng cho nhóm mô hình đặc thù tiếng Việt khi so với mô hình đa ngữ SentencePiece (làm sai lệch kết luận đối sánh C2/C5). |
| **Không kiểm soát đồng nhất kiến trúc & hàm mất mát** | `XLM-R` và `PhoBERT-large` dùng `ReLU` + `weight_pol=[0.2, 1.0, 1.2, 1.8]`; `PhoBERT-base` và `XLM-V` dùng `GELU` + `[1.0, 1.2, 1.8, 1.8]`. `XLM-V` đóng băng 692.5M tham số embedding trong khi các mô hình khác huấn luyện toàn bộ. | [train_xlm_roberta_semeval_v2.py](../AI/xlm_roberta/base/semeval_v2/finetune/train_xlm_roberta_semeval_v2.py#L218-L226), [train_phobert_semeval_v2.py](../AI/phobert/base_v2/semeval_v2/finetune/train_phobert_semeval_v2.py#L244-L250), [train_xlm_v_semeval_v2.py](../AI/xlm_v/base/semeval_v2/finetune/train_xlm_v_semeval_v2.py#L216-L237) | Vi phạm nguyên tắc đối chứng có kiểm soát (*chỉ thay đổi đúng 1 biến số*). |
| **Sai `pad_token_id` khi collate** | Dùng `torch.zeros(...)` nên gán ID `0` (`<s>`) cho vị trí padding thay vì `tokenizer.pad_token_id` (`1` ở RoBERTa/PhoBERT/XLM-R/XLM-V). | [train_xlm_roberta_semeval_v2.py](../AI/xlm_roberta/base/semeval_v2/finetune/train_xlm_roberta_semeval_v2.py#L186), [train_phobert_semeval_v2.py](../AI/phobert/base_v2/semeval_v2/finetune/train_phobert_semeval_v2.py#L213) | Sai chuẩn padding của họ RoBERTa (`padding_idx=1`), dù `attention_mask=0` giúp giảm nhẹ hậu quả. |
| **Thiếu mẫu âm (`NONE`) cho bộ phân loại ghép cặp** | Chỉ tạo cặp `NONE` từ tích chéo các span *nhãn vàng* trong cùng câu. Vì ~76% số câu chỉ có 1 triplet (hoặc 1 opinion dùng chung cho nhiều đường), mô hình gần như **không thấy cặp `NONE` nào** khi huấn luyện, cộng thêm `XLM-R` giảm trọng số `NONE` xuống `0.2`. | [train_xlm_roberta_semeval_v2.py](../AI/xlm_roberta/base/semeval_v2/finetune/train_xlm_roberta_semeval_v2.py#L271-L284) | Gây chênh lệch phân phối giữa lúc train (chỉ thấy span vàng) và lúc suy luận (gặp span dự đoán nhiễu), dẫn đến ghép cặp giả. |
| **Bảng kết quả không đồng nhất & chưa hoàn tất** | [BENCHMARK_TABLE.md](../AI/results/BENCHMARK_TABLE.md) vẫn báo cáo bộ test cũ **462 câu** (lại bị lệch `Gold=635` ở một số mô hình và `636` ở mô hình khác do có 1 triplet trùng lặp không phân biệt hoa thường trong câu!), trong khi `semeval_v2` chạy trên **1.025 câu**, **mT5 chưa có báo cáo `semeval_v2`**, và **Qwen-27B chưa chạy trên `aste_v3_format`**. | [AI/results/BENCHMARK_TABLE.md](../AI/results/BENCHMARK_TABLE.md), [benchmark_comparison.json](../AI/results/benchmark_comparison.json) | Số liệu mâu thuẫn xuyên suốt các tài liệu (`README`: 4.770; `BENCHMARK_TABLE`: 462 test; `aste_v3`: 10.249; `aste_v4`: 12.749). |
| **Chạy đơn hạt giống (Single-seed) & Optuna quá mỏng** | Toàn bộ kết quả mới chạy 1 seed (`42`), chưa có `mean ± std` trên ≥3 seed; Optuna chỉ chạy `3 trials × 5 epochs` (nhỏ hơn pha khởi tạo ngẫu nhiên 10 trial của TPE và quá sớm cho Seq2Seq vốn đạt đỉnh ở epoch 22). | [AI/adapters/seq2seq_semeval_v2.py](../AI/adapters/seq2seq_semeval_v2.py#L617-L674), các file `tune_and_train_*.py` | Chưa đủ độ chặt thống kê cho các hội nghị hàng đầu (ICWSM / ACL / EMNLP / LREC-COLING). |

---

### ⚠️ Nhóm 2: Các Vấn Đề Bổ Sung Về Định Vị Bài Báo, Tài Liệu & Bảo Mật

1. **Tuyên bố "Đa phương thức (Multimodal)" chưa khớp thực tế dữ liệu và mô hình:**
   - [README.md](../README.md#L63-L99) định vị đây là bộ dữ liệu *"Multimodal Gold Standard"*, nhưng chỉ **1.545 / 10.249** bản ghi có `media_urls`, đa số là link CDN có chữ ký tạm thời (`tiktokcdn-us.com`, `fbcdn.net`) sẽ hết hạn theo thời gian; kho lưu trữ không đóng gói đặc trưng ảnh/video và **0/9 mô hình trong `AI/` sử dụng đầu vào thị giác/âm thanh**.
   - *Khuyến nghị:* Định vị rõ bài báo là **Bộ dữ liệu ASTE Văn bản + Định vị Không gian cho Ngập lụt Đô thị** (URL đa phương thức là metadata bổ trợ), **hoặc** trích xuất và lưu trữ sẵn embedding ảnh bền vững (ví dụ CLIP embeddings) kèm ít nhất 1 baseline đa phương thức.
2. **Tài liệu hỏng liên kết và lỗi sao chép:**
   - [BENCHMARK_TABLE.md](../AI/results/BENCHMARK_TABLE.md#L6) trỏ tới `documents/HEURISTIC_WORD_MATCHING_GUIDE.md` — tệp này **không tồn tại**.
   - [ASTE_BENCHMARK_METRICS_AND_FORMULAS.md](ASTE_BENCHMARK_METRICS_AND_FORMULAS.md#L209-L247) bị lặp và dán lỗi mục `5.2` và `5.3` với công thức $p$-value mâu thuẫn nhau (một chỗ có hiệu chỉnh Koehn `(1 + count)/(B + 1)`, một chỗ không có).
3. **Lộ khóa API trực tiếp trong mã nguồn:**
   - Tệp [scripts/benchmarks/benchmark_llm_eval.py](../scripts/benchmarks/benchmark_llm_eval.py#L67) chứa cứng `API_KEY` dạng văn bản rõ. Cần **xóa ngay khỏi mã nguồn, dọn lịch sử git và thu hồi/đổi khóa** trước khi công khai kho mã nguồn.
4. **Tính độc lập theo đợt thiên tai (Episode-Disjoint / Temporal Split):**
   - Hiện tại tập dữ liệu mới tách theo `parent_id` ngẫu nhiên chứ chưa tách theo đợt bão/thời gian. Vì dữ liệu thực tế trải dài qua nhiều năm và nhiều đợt ngập rõ rệt (2021–2026, `episode_01`–`episode_05`), nên cân nhắc bổ sung một phân vùng kiểm thử **độc lập theo đợt sự kiện hoặc theo thời gian (temporal/episode-disjoint split)** để chứng minh khả năng tổng quát hóa với đợt ngập mới chưa từng thấy.

---

## Phần 2: Danh Sách Việc Cần Làm Trước Khi Viết & Nộp Bài Báo

Thực hiện tuần tự 5 bước sau để biến dự án thành một công bố khoa học vững chắc:

1. **Chốt phân vùng Vàng 100% Dữ Liệu Thật (`dev` & `test` sạch tuyệt đối):**
   - Loại bỏ hoàn toàn `cda_synthetic_inversion`, `expert_curation` và `phase4` khỏi `dev` và `test`.
   - Quy mô sạch thực tế hiện có đã rất tốt: **6.955 câu thực tế**, **8.570 bộ ba** (`train ≈ 5.558`, `dev ≈ 689`, `test ≈ 708`; riêng tập test có `NEG=652`, `NEU=150`, `POS=68`, `Empty=68` — mọi lớp đều vượt xa ngưỡng ổn định thống kê $n \ge 30$).
   - Nếu vẫn muốn khảo sát dữ liệu tổng hợp (CDA / Phase 4), chỉ đưa vào **riêng tập train như một thí nghiệm đối chứng (ablation study)** và báo cáo trung thực tác động lên tập test thật.
2. **Xóa bỏ đường tắt tiền tố nhân tạo:**
   - Gỡ bỏ hoàn toàn các tiền tố chèn thêm `"Tại TP. Hồ Chí Minh , "` / `"Tại TPHCM , "` khỏi câu văn gốc.
   - Với các câu báo ngập thật nhưng không nêu tên đường/địa danh cụ thể, biểu diễn theo chuẩn **Implicit Aspect (`IMPLICIT` / `NULL`)** (chuẩn mực quốc tế trong bài toán ACOS / Implicit-ASTE) thay vì sửa văn bản người dùng.
3. **Khử trùng lặp xuyên tập nghiêm ngặt:**
   - Chuẩn hóa dấu câu, dấu ngoặc, emoji, hashtag kết hợp gom cụm gần trùng (MinHash / Jaccard $\ge 0.85$) và gom nhóm `parent_id` để đảm bảo tuyệt đối `train ∩ dev ∩ test = ∅`, đồng thời xử lý các câu trùng bị lệch nhãn.
4. **Đo lại Cohen's Kappa trung thực bằng người thật:**
   - Cho **2 người gán nhãn độc lập** gán nhãn từ **văn bản thô chưa có nhãn sẵn** (không dùng daemon AI, không neo vào pre-label) trên mẫu ngẫu nhiên **300–500 câu thực tế**.
   - Báo cáo đồng thời **Strict Triplet F1**, **Relaxed Triplet F1**, $\kappa$ mức token cho Aspect/Opinion, và $\kappa$ cho Polarity.
5. **Đồng nhất mã nguồn huấn luyện & đánh giá:**
   - Dùng duy nhất một hàm đánh giá chuẩn cho tất cả mô hình (báo cáo **Strict Triplet F1** làm chỉ số chính, kèm **Relaxed/IoU Triplet F1**, **Macro Polarity F1**, và **Empty-Sample Rejection F1**).
   - Dùng chung đầu phân loại/hàm mất mát giữa các encoder; áp dụng tách từ đúng chuẩn cho PhoBERT/BARTpho-word (hoặc phân tích rõ ràng ảnh hưởng của tách từ); chạy tối thiểu **3 random seeds (mean ± std)**; chuyển Seq2Seq sang dạng sinh **chuỗi văn bản bề mặt** (hoặc đánh số token ở đầu vào) với cấu hình giải mã đồng nhất giữa val và test.

---

## Phần 3: Đề Xuất Mô Hình Baseline & Các Đặc Trưng Cốt Lõi Cần Có

Với một **dataset paper**, người phản biện không đòi hỏi một kiến trúc cầu kỳ khó tái lập, mà cần một **baseline tham chiếu gọn gàng, có cơ sở khoa học rõ ràng, giải quyết đúng những đặc thù khó nhất của bộ dữ liệu này**.

### Chẩn Đoán Lỗi Thực Tế Của Mô Hình Tốt Nhất Hiện Tại (`XLM-R Base` trên Tập Test Thật, N=708, 870 Triplet Vàng)

Phân tích lỗi chi tiết trên dữ liệu thực tế cho thấy chính xác bài toán đang bị nghẽn ở đâu:
- **Strict Triplet F1 = `48.21%`**, nhưng **Relaxed Overlap F1 = `75.39%`** — tồn tại **khoảng cách ranh giới khổng lồ `+27.18` điểm F1**!
- **Phân rã toàn bộ 439 triplet vàng bị bỏ sót trên dữ liệu thật:**
  - **60.8% (267 / 439):** **Sai ranh giới cụm Opinion** (mô hình tìm đúng Aspect và tìm trúng vùng Opinion nhưng lệch điểm đầu/cuối của cụm Opinion dài).
  - **21.2% (93 / 439):** Bỏ sót thực thể Aspect.
  - **10.7% (47 / 439):** Bỏ sót cụm Opinion.
  - **3.6% (16 / 439):** Chỉ sai nhãn cảm xúc (đúng cả 2 span).
  - **3.2% (14 / 439):** Sai ranh giới Aspect.
  - **0.5% (2 / 439):** Chỉ sai ghép cặp (đúng cả 2 span).
- **Đặc trưng cụm Opinion tiếng Việt rất dài và đa vế:** Khác với SemEval tiếng Anh (độ dài Opinion trung bình chỉ ~1.4 từ), Opinion thực tế trong bộ dữ liệu này có **trung bình 5.3 từ, phân vị p90 = 13 từ, p95 = 15 từ, tối đa 39 từ** (ví dụ: *"ngập sâu , hàng loạt xe tắt máy , người dân bì bõm lội nước"*). Recall khớp tuyệt đối sụt từ `56.2%` (1–2 từ) xuống còn **`39.4%–41.5%`** (5–12 từ), dù Relaxed Recall vẫn giữ ở mức `73%–85%`.
- **Khả năng lọc mẫu rác/ngoài địa bàn (`[]`) yếu:** Chỉ đạt **`60.3%`** (`27/68` bài viết không thuộc ngập lụt TP.HCM vẫn bị sinh ảo giác thành triplet).
- **Cấu trúc đa bộ ba phức tạp:** **23.9%** câu có $\ge 2$ triplet, gồm cả **Nhiều-với-1** (liệt kê nhiều tuyến đường cùng 1 trạng thái ngập) và **1-với-Nhiều** (1 tuyến đường có nhiều trạng thái, kể cả 2 cực trái ngược `NEG` + `POS`, nơi F1 tụt xuống **`43.98%`**, Recall chỉ `38.13%`).
- **Mất cân bằng lớp tự nhiên:** Dữ liệu thật gồm `74.6% NEG / 16.9% NEU / 8.5% POS` (`POS` F1 thực tế hiện chỉ `38.93%`).

---

### 7 Đặc Trưng Bắt Buộc Của Baseline Đề Xuất

Mọi thành phần thiết kế của baseline đều phải xuất phát trực tiếp từ 7 đặc tính dữ liệu trên:

| # | Đặc trưng của Baseline | Lý do xuất phát trực tiếp từ bộ dữ liệu | Cơ chế kỹ thuật đề xuất |
| :-: | :--- | :--- | :--- |
| **1** | **Bộ mã hóa bền vững với văn phong mạng xã hội tiếng Việt & hỗ trợ câu dài** | Văn bản pha trộn báo chí và TikTok/Facebook (teencode, hashtag, không dấu, tên đường riêng), có câu dài đến 339–758 từ. | Dùng encoder tiền huấn luyện web đa ngữ (`XLM-R-base/large` hoặc `ViDeBERTa`) làm trụ cột, đối sánh công bằng với `PhoBERT-v2` **có tách từ đúng chuẩn**. Tăng `max_len` lên `384` hoặc `512`. |
| **2** | **Mô hình hóa ranh giới span dài & đa vế (Thay cho BIO phẳng đơn lẻ)** | **60.8% lỗi** là sai ranh giới trên cụm Opinion dài 5–39 từ; BIO dùng `argmax` độc lập không ràng buộc chuyển trạng thái, làm rớt các thẻ `I-*` mồ côi và không biểu diễn được span chồng lấn. | **Phương án A (Khuyến nghị mạnh — Ma trận Cặp từ / Grid Tagging kiểu GTS hoặc BDTF):** Bảng 2D `(i, j)` mô hình hóa trực tiếp span có độ dài tùy ý (không bị giới hạn `max_span_len=8` như Span-ASTE truyền thống), đồng thời xử lý tự nhiên cấu trúc Nhiều-1, 1-Nhiều và chồng lấn.<br>**Phương án B (Dual-Head BIO-CRF + Biaffine Pair Scorer):** Tách riêng 2 nhánh CRF (hoặc Start/End Pointer) cho Aspect và Opinion để loại bỏ hoàn toàn chuyển trạng thái BIO bất hợp lệ và lỗi ghi đè thẻ. |
| **3** | **Cổng lọc sự kiện cấp câu (Empty-Sample Gate `[]`)** | Khoảng **10%** dữ liệu cào thực tế là tin tỉnh ngoài, quảng cáo, meme (`[]`); mô hình hiện tại sinh ảo giác trên **40%** số mẫu này. | Bổ sung một **bộ phân loại nhị phân phụ trợ trên `[CLS]`** (`is_valid_hcmc_flood_event`) huấn luyện đồng thời bằng BCE Loss để chặn việc sinh triplet trên các bài viết ngoài phạm vi. |
| **4** | **Huấn luyện với mẫu âm khó (Hard-Negative Span Sampling)** | Bộ ghép cặp hiện tại không có cặp `NONE` trên câu đơn triplet và chỉ thấy span vàng khi train → sai lệch khi suy luận. | Lấy mẫu cặp âm từ: (a) cặp chéo giữa các span vàng không liên kết, (b) top-$K$ **span ứng viên dự đoán nhiễu** sinh ra ngay trong quá trình huấn luyện (scheduled sampling), và (c) span ngẫu nhiên ngoài nhãn vàng, giữ trọng số `NONE = 1.0`. |
| **5** | **Học phân loại cảm xúc chống mất cân bằng lớp (`POS` & `NEU`)** | Lớp `POS` thực tế chỉ chiếm **8.5%** (F1 = `38.9%`) và `NEU` chiếm **16.9%** (F1 = `46.6%`); còn dữ liệu tổng hợp lại làm tụt F1 thật `-6.5` điểm. | Dùng **Focal Loss** hoặc **Logit Adjustment theo tần suất lớp** (Menon et al., ICLR 2021) cho nhánh phân loại cực tính thay vì bơm câu tổng hợp theo mẫu vào tập huấn luyện. |
| **6** | **Hỗ trợ Khía cạnh Hàm ẩn (Implicit Aspect) mà không sửa văn bản gốc** | ~23% câu thật mô tả ngập tại TP.HCM nhưng không nêu tên đường cụ thể (hiện đang phải "vá" bằng tiền tố `"Tại TP. Hồ Chí Minh ,"`). | Bổ sung một token ảo học được `[IMPLICIT_LOC]` (hoặc ánh xạ vào vị trí `[CLS]`) trong không gian span/grid để mô hình xuất `(IMPLICIT, opinion, polarity)` mà vẫn giữ nguyên 100% văn bản tự nhiên. |
| **7** | **Nhánh đối chứng Sinh chuỗi (Seq2Seq) đúng chuẩn học thuật** | BARTpho hiện chỉ đạt `33.6%` F1 thật là do bị ép đếm chỉ số số nguyên từ văn bản không đánh số. | Tuyến tính hóa đầu ra bằng **chuỗi văn bản bề mặt** `(aspect \| opinion \| polarity)` rồi ánh xạ khớp nguyên văn về chỉ số token (hoặc đánh số trực tiếp `0:Chiều 1:nay ...` ở đầu vào), giữ thống nhất chiến lược giải mã (`num_beams`) giữa val và test. |

---

### Bộ Baseline Tham Chiếu Đề Xuất Cho Bài Báo

Để bài báo đóng góp bộ dữ liệu đạt chuẩn công bố quốc tế (ICWSM / LREC-COLING / ACL Resources Track), nên trình bày **4 nhóm mô hình đối chứng + 1 baseline tham chiếu đề xuất** trên **cùng một tập test 100% dữ liệu thật**:

1. **Ngưỡng đáy (Lower-Bound Floor):** Heuristic Word Matching (từ điển trích xuất từ tập train thật + ghép cặp khoảng cách gần nhất).
2. **Baseline Đề Xuất Chính (Proposed Reference Baseline) — *Gated Grid-ASTE* (hoặc *Gated Dual-CRF Biaffine-ASTE*):**
   - Chạy trên `XLM-R-base` và `PhoBERT-base-v2` (có tách từ chuẩn).
   - Tích hợp trọn vẹn 4 cải tiến hướng dữ liệu: **Grid/CRF ranh giới dài + Cổng lọc `[CLS]` (`[]`) + Hard-Negative Pair Sampling + Focal/Logit-Adjusted Polarity + hỗ trợ `[IMPLICIT_LOC]`**.
   - Kèm bảng **Ablation Study** chứng minh từng đặc trưng (CRF/Grid, `[CLS]` Gate, Hard Negatives, Logit Adjustment, có/không thêm CDA chỉ ở train) đóng góp cụ thể bao nhiêu điểm F1 trên dữ liệu thật.
3. **Nhóm Sinh Chuỗi (Generative Seq2Seq đúng chuẩn):** `BARTpho-word` (có tách từ), `BARTpho-syllable`, và `mT5-base` dùng định dạng **chuỗi văn bản bề mặt** (sửa triệt để lỗi đếm chỉ số mù).
4. **Nhóm Mô Hình Ngôn Ngữ Lớn (LLMs):**
   - **Zero-shot & Few-shot ($k=5$)** với `Gemma-4-26B` và `Qwen-27B` trên đúng tập test thật sạch.
   - *(Tùy chọn tăng sức nặng)* **Fine-tuned LLM (QLoRA trên model 7B/8B)** để cung cấp mốc trần công bằng giữa mô hình tiền huấn luyện cỡ nhỏ và LLM có thích ứng miền.
