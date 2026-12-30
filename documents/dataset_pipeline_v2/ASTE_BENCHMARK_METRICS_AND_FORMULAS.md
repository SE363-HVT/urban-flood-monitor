# Giao thức Đánh giá & Công thức Toán học cho Benchmark ASTE — RadiNet v2.0 Clean

- **Phiên bản tài liệu:** `v2.0` (Cập nhật đồng bộ hoàn chỉnh theo bộ dữ liệu khóa chốt 30/12/2026)
- **Bài toán mục tiêu:** Trích xuất Bộ ba Khía cạnh – Mô tả – Sắc thái (Aspect–Sentiment–Opinion Triplet Extraction — **ASTE**) cho miền ngập lụt đô thị tiếng Việt.
- **Bộ dữ liệu khóa chính thức:** **`RadiNet v2.0 Clean`** (`12.749` câu / `16.627` bộ ba trên 6 nhánh đóng băng `data/processed/aste_frozen_v2_*`; Cẩm nang `v2.3-final`).
- **Tập đánh giá cố định duy nhất (Zero Leakage):**
  - **`dev` (chọn mô hình / siêu tham số):** `688` câu thật (`618` câu có nhãn, `70` câu rỗng `[]` = `10,17%`), **`954` bộ ba chuẩn** (`NEG: 760`, `NEU: 124`, `POS: 70`).
  - **`test` (báo cáo duy nhất):** `688` câu thật (`627` câu có nhãn, `61` câu rỗng `[]` = `8,87%`), **`959` bộ ba chuẩn** (`NEG: 761` [79,35%], `NEU: 132` [13,76%], `POS: 66` [6,88%]).
- **Mã nguồn thực thi chuẩn hóa:**
  - Chấm đồng thuận IAA 7 cổng: `scripts/dataset/compute_iaa_round.py`
  - Chấm mô hình, phân loại lỗi nguyên tử `E1–E6` & kiểm định Bootstrap: `scripts/eval/error_analysis_aste.py`, `scripts/eval/phase_b_compare_ha.py`, `AI/adapters/semeval_v2_loader.py`

---

## 1. Định nghĩa Bài toán & Quy ước Chỉ số Token (`RadiNet v2.0 Clean`)

Cho một câu đầu vào đã tách token theo khoảng trắng và tách riêng dấu câu thành token độc lập:
$$S = (w_0, w_1, \dots, w_{n-1})$$

Mỗi bộ ba chuẩn được biểu diễn ở mức **chỉ số âm tiết/khoảng trắng đánh số từ `0`, đóng ở cả hai đầu (0-based inclusive token spans)**:
$$T_k = \big( A_k,\, O_k,\, P_k \big), \qquad A_k = [s_a, e_a], \quad O_k = [s_o, e_o], \quad P_k \in \{\text{NEG}, \text{NEU}, \text{POS}\}$$

Trong đó:
- **Aspect ($A_k$):** Cụm từ liên tiếp chỉ địa điểm ngập (tên đường, giao lộ, cầu, phường/xã, quận/huyện, khu dân cư) hoặc thực thể hạ tầng/thủy văn trực tiếp.
- **Opinion ($O_k$):** Cụm từ liên tiếp gọn (tuân thủ **luật Anti-Greedy `v2.3-final`**, tách theo dấu phẩy mệnh đề) mô tả trạng thái ngập, hậu quả giao thông hoặc tín hiệu nước rút.
- **Polarity ($P_k$):** `NEG` (ngập lụt, chết máy, ùn tắc, sự cố bất lợi), `NEU` (dự báo thủy văn, đo mực nước khách quan, thông tin trung tính), `POS` (nước đã rút, đường thông thoáng, giải pháp chống ngập hiệu quả).
- **Câu ngoài phạm vi (Empty Gate):** Câu không mô tả trạng thái ngập hoặc cảnh báo liên quan mang danh sách nhãn rỗng $\mathcal{G}(s) = \emptyset$.

> **Phân biệt quy ước token:** `RadiNet v2.0 Clean` sử dụng chỉ số token mức khoảng trắng/âm tiết (`0-based inclusive`), phân biệt rõ với Vi-AbSQA (tách từ ghép bằng `_`) và UIT-ViSD4SA (chỉ số ký tự `character offsets`). Với mô hình sinh văn bản (như `BARTpho`, `ViT5`, `mT5`), bộ chuyển đổi `align_text_triplets_to_indices` ánh xạ cụm từ sinh ra về đúng đoạn chỉ số liên tiếp trong câu gốc; các lượt không ánh xạ được được ghi nhận riêng cho phép kiểm tra độ nhạy ở Mục 6.

---

## 2. Hệ thống 4 Tầng Chỉ số Đánh giá trong RadiNet v2.0

```mermaid
flowchart TD
    T1["Tầng 1: Chỉ số Chính (Headline Benchmark)<br><b>Micro Triplet Strict F1</b> &amp; <b>Triplet IoU-50 F1</b>"]
    T2["Tầng 2: Chỉ số Thành phần &amp; Từng Lớp Sắc thái<br>Aspect Strict F1 · Opinion Strict / IoU-50 F1 · NEG / NEU / POS F1 · Macro-Pol F1"]
    T3["Tầng 3: Kiểm soát Chất lượng Dữ liệu &amp; Tăng cường<br>IAA 7 Cổng (F1 + Cohen's κ) · Expert QC Error Rate (&lt; 5%) · KS-Statistic (&lt; 0,25)"]
    T4["Tầng 4: Kiểm định Thống kê &amp; Phân tích Lỗi Chuyên sâu<br>Paired Bootstrap 10.000 lượt + Holm–Bonferroni · Phân loại lỗi nguyên tử E1–E6"]
    T1 --> T2 --> T3 --> T4
```

---

## 3. Tầng 1 & 2: Khớp Tuyệt đối (`Strict`), Khớp Biên (`IoU ≥ 0,5`) & Lớp Sắc thái

### 3.1. Micro Triplet Strict F1 (Chỉ số Chính Bắt buộc)
Trên từng câu $s \in \mathcal{S}$ ($|\mathcal{S}| = 688$), một bộ ba dự đoán $\hat{T} = (\hat{A}, \hat{O}, \hat{P})$ được tính là **khớp chính xác (True Positive)** khi và chỉ khi trùng đồng thời cả 3 thành phần (đúng chính xác vị trí đầu–cuối của `Aspect`, vị trí đầu–cuối của `Opinion` và nhãn `Polarity`) với một bộ ba chuẩn $T^* = (A^*, O^*, P^*) \in \mathcal{G}(s)$:

$$\text{TP}_{\text{strict}} = \sum_{s \in \mathcal{S}} \big| \mathcal{P}(s) \cap \mathcal{G}(s) \big|, \qquad \text{FP}_{\text{strict}} = \sum_{s \in \mathcal{S}} |\mathcal{P}(s)| - \text{TP}_{\text{strict}}, \qquad \text{FN}_{\text{strict}} = \sum_{s \in \mathcal{S}} |\mathcal{G}(s)| - \text{TP}_{\text{strict}}$$

$$\text{P} = \frac{\text{TP}_{\text{strict}}}{\text{TP}_{\text{strict}} + \text{FP}_{\text{strict}}}, \qquad \text{R} = \frac{\text{TP}_{\text{strict}}}{\text{TP}_{\text{strict}} + \text{FN}_{\text{strict}}}, \qquad \textbf{Strict F1} = \frac{2 \cdot \text{P} \cdot \text{R}}{\text{P} + \text{R}}$$

*(Quy ước biên: mẫu số bằng 0 trả về `0,00%`.)*

### 3.2. Độ giao trên hợp Span (`IoU`) & Triplet IoU-50 F1 (`IoU ≥ 0,5`)
Để đánh giá riêng mức độ chính xác ngữ nghĩa khi chỉ lệch nhẹ 1–2 từ phụ ở ranh giới cụm mô tả tiếng Việt, định nghĩa độ giao trên hợp trên tập chỉ số token của hai đoạn $X, Y$:

$$\text{IoU}(X, Y) = \frac{|X \cap Y|}{|X \cup Y|}$$

Một bộ ba dự đoán $\hat{T}$ khớp một-một (ghép cặp tham lam theo tổng IoU giảm dần, mỗi bộ chuẩn khớp tối đa 1 lần) với $T^*$ ở ngưỡng **`IoU-50`** khi và chỉ khi:

$$\text{IoU}(\hat{A}, A^*) \ge 0{,}5 \;\land\; \text{IoU}(\hat{O}, O^*) \ge 0{,}5 \;\land\; \hat{P} = P^*$$

Từ số cặp khớp $\text{TP}_{\text{IoU50}}$ tính tương tự Precision, Recall và **Triplet IoU-50 F1** (và **Opinion IoU-50 F1** khi chỉ xét riêng vùng cụm mô tả).

### 3.3. Chỉ số Thành phần (`Aspect F1`, `Opinion F1`) & Từng Lớp (`NEG / NEU / POS / Macro-Pol`)
- **Aspect Strict F1 / Opinion Strict F1:** Khớp tập duy nhất các đoạn chỉ số $A$ (hoặc $O$) trên từng câu và cộng dồn Micro toàn tập.
- **Per-Class F1 ($c \in \{\text{NEG}, \text{NEU}, \text{POS}\}$):** Lọc $\mathcal{G}_c(s), \mathcal{P}_c(s)$ theo từng nhãn $c$ và tính $\text{F1}_c$ theo chuẩn khớp tuyệt đối. Do tập dữ liệu thiên về lớp `NEG` (79,35%), **$\text{F1}_{\text{POS}}$** (`66` bộ ba chuẩn trên test) và **Macro Polarity F1** được theo dõi song song:

$$\textbf{Macro-Pol F1} = \frac{\text{F1}_{\text{NEG}} + \text{F1}_{\text{NEU}} + \text{F1}_{\text{POS}}}{3}$$

---

## 4. Tầng 3: Kiểm soát Chất lượng Dữ liệu (IAA 7 Cổng, QC & KS-Statistic)

### 4.1. Bộ 7 Cổng Chứng nhận Đồng thuận Hai Người Độc lập (IAA — `compute_iaa_round.py`)
Hai người gán nhãn độc lập (Thuận & Hưng) được đánh giá đồng thời trên 7 cổng định lượng:
1. **Triplet Strict F1** (mục tiêu $\ge 65\%$; đạt `R4 = 85,80%`, `test_118 = 87,03%`, `dev_146 = 85,28%`)
2. **Triplet IoU-50 F1** (mục tiêu $\ge 75\%$; đạt `R4 = 92,61%`)
3. **Opinion Strict F1** (mục tiêu $\ge 70\%$; đạt `R4 = 88,11%`)
4. **Opinion IoU-50 F1** (mục tiêu $\ge 80\%$; đạt `R4 = 94,41%`, `test_118 = 94,81%`, `dev_146 = 90,80%`)
5. **Aspect Strict F1** (mục tiêu $\ge 85\%$; đạt `R4 = 96,27%`)
6. **Empty-Gate Cohen's $\kappa$** trên quyết định nhị phân câu có nhãn vs. câu rỗng `[]` (mục tiêu $\ge 0{,}80$; đạt `R4 = 0,9280`, `test_118 = 1,0000`)
7. **Polarity Cohen's $\kappa$ (IoU-50)** trên các cặp khớp vị trí ở ngưỡng `IoU ≥ 0,5` (mục tiêu $\ge 0{,}85$; đạt `R4 = 0,9578`):

$$\kappa = \frac{p_o - p_e}{1 - p_e}$$

### 4.2. Hậu kiểm Độc lập (`QC-200`) & Kiểm soát Phân phối Độ dài (`KS-Statistic`)
- **Tỷ lệ lỗi hậu kiểm (`Expert QC Error Rate`):** Rút ngẫu nhiên phân tầng $N = 200$ câu từ `1.168` câu gán mới của tập `train` cho người thứ hai (Hưng) rà soát độc lập; cổng nghiệm thu $< 5\%$. Kết quả đạt **`6/200` (`3,00%`) thô** và **`5/200` (`2,50% < 5%`) lỗi xác nhận** sau phân xử.
- **Thống kê Kolmogorov–Smirnov (`KS-Statistic`):** Dùng trong Đợt B (`M1–M6`) để bảo đảm dữ liệu tăng cường không làm phình dài phân phối độ dài cụm mô tả so với tập thật `M0` (`5.504` câu):

$$D_{\text{KS}} = \sup_{x} \big| F_{\text{aug}}(x) - F_{\text{real}}(x) \big| < 0{,}25$$

Cả `11/11` tập tăng cường (`M1–M5` và 6 cấu hình `M6`) đều thỏa $D_{\text{KS}} < 0{,}25$ (`0,1214` – `0,2368`).

---

## 5. Tầng 4: Kiểm định Thống kê & Phân loại Lỗi Nguyên tử `E1–E6`

### 5.1. Paired Bootstrap Hai phía (`B = 10.000`, `seed = 42`) & Hiệu chỉnh Holm–Bonferroni
Để so sánh hai hệ thống $M_A$ và $M_B$ trên cùng tập đánh giá cố định $N = 688$ câu test:
1. Lặp $b = 1, \dots, 10.000$ lần (hạt giống `seed = 42`): rút mẫu có hoàn lại đúng $688$ chỉ số câu dùng chung cho cả hai hệ thống, tính $\Delta^{(b)} = \text{F1}(M_A^{(b)}) - \text{F1}(M_B^{(b)})$.
2. **Khoảng tin cậy 95% (`95% CI`):** Lấy phân vị thứ $2{,}5\%$ và $97{,}5\%$ của $\{\Delta^{(b)}\}$. Nếu khoảng tin cậy chứa `0`, chưa đủ bằng chứng bác bỏ khả năng ngang điểm khi lấy mẫu lại câu.
3. **Giá trị $p$ hai phía & Hiệu chỉnh Holm–Bonferroni:** Tính xác suất hai phía từ phân phối chênh lệch bootstrap; khi thực hiện đồng thời $m$ phép so sánh trong cùng họ thí nghiệm (ví dụ $m = 5$ cặp trong từng mô hình của Bảng 5 `H1–H6`, hoặc $m = 10$ trong Bảng 6 `M1–M5`), sắp xếp $p_{(1)} \le \dots \le p_{(m)}$ và tính:

$$p_{\text{Holm},(i)} = \min\!\Big(1,\; \max_{j \le i} \big((m - j + 1) \cdot p_{(j)}\big)\Big)$$

*(Giá trị `0,0000` trong bảng kết quả có nghĩa là `0/10.000` lượt lấy mẫu lại đi về phía đuôi đối lập.)*

### 5.2. Hệ thống 6 Nhóm Lỗi Nguyên tử (`E1–E6` — `scripts/eval/error_analysis_aste.py`)
Sau khi loại toàn bộ bộ ba khớp chính xác trên từng câu, mỗi bộ ba sai/bỏ sót còn lại được gán duy nhất một mã lỗi theo thứ tự ưu tiên tất định:
1. **`E6` (Empty-Gate mismatch):** Một bên có nhãn còn bên kia trả rỗng `[]` (gồm cả 2 chiều: bỏ sót toàn bộ bộ ba hoặc dự đoán thừa trên câu rỗng).
2. **`E5` (Polarity error):** Khớp địa điểm (`Aspect`) và gần khớp cụm mô tả (`IoU ≥ 0,5`) nhưng sai nhãn sắc thái (`NEG/NEU/POS`).
3. **`E2` (Near-miss Opinion boundary):** Khớp địa điểm, đúng nhãn sắc thái, cụm mô tả lệch nhẹ với `0,5 ≤ IoU < 1,0`.
4. **`E4` (Pairing error):** Cả địa điểm và cụm mô tả đều xuất hiện đúng trong câu nhưng ghép nhầm cặp `Aspect ↔ Opinion`.
5. **`E3` (Severe Opinion boundary mismatch):** Khớp địa điểm nhưng cụm mô tả lệch lớn (`0 < IoU < 0,5`, bao gồm cả lỗi kéo dài qua dấu phẩy).
6. **`E1` (Aspect / Missing / Spurious triplet):** Sai ranh giới địa điểm, bỏ sót địa điểm hoặc dự đoán thừa bộ ba không tương ứng.

---

## 6. Kiểm tra Độ nhạy Ánh xạ (`BARTpho` Unaligned Sensitivity Check) & Phép đo Hệ thống

- **Kiểm tra độ nhạy cho mô hình sinh (`BARTpho` ở Bảng 5 `H1–H6`):** Bên cạnh cách chấm chính trên các bộ ba đã ánh xạ về chỉ số từ (`5.147` bộ ba qua 6 nhánh), nhóm thực hiện thêm phép kiểm tra độ nhạy cộng toàn bộ `161` lượt dự đoán không ánh xạ được vào mẫu số dự đoán sai (`FP`). Kết quả làm Strict F1 giảm `0,22–0,55` điểm phần trăm tùy nhánh nhưng **giữ nguyên 100% thứ hạng cả 6 nhánh (`H1 > H2 > H4 > H3 > H5 > H6`)**.
- **Chỉ số Kiểm định Hệ thống Đầu cuối (Định vị T-A1 & Veracity T-A2 / v8):**
  - **Định vị (T-A1):** Tỷ lệ đúng cấp định vị kèm **Khoảng tin cậy Wilson 95%** (mẫu độc lập $N = 150$: `135/150 = 90,00%`, Wilson CI `[84,16%; 93,85%]`) và số ca nhảy tọa độ xa `> 1,5 km` (`28 → 0`).
  - **Veracity (T-A2 / v8):** Precision, Recall, F1 (chỉ tính cảnh báo khi `confirmed`), **ROC-AUC** (`0,9826`) và **Brier Score** (`0,0347`) đo độ hiệu chuẩn xác suất trên 5-fold Stratified CV ($N = 200$) cùng kiểm chứng tập mới độc lập Lượt 3 (`86,96%` F1, `0/80` rò rỉ tương lai).

---

## 7. Ví dụ Minh họa Tính Chỉ số Chuẩn (Trên 2 Câu Thực tế)

- **Câu 1:** *"Đường Nguyễn Hữu Cảnh ngập sâu , xe máy chết máy ."*
  - Nhãn chuẩn $\mathcal{G}_1$: `([0..4], [5..6], NEG)` *(Đường Nguyễn Hữu Cảnh · ngập sâu)* và `([8..9], [10..11], NEG)` *(xe máy · chết máy)*.
  - Dự đoán $\mathcal{P}_1$: đúng chính xác bộ 1 (**TP**), dự đoán bộ 2 lệch nhẹ cụm mô tả `[10..10]` (`IoU = 1/2 = 0,5` → sai **Strict / FP** nhưng đạt **IoU-50 / TP**, xếp vào lỗi **`E2`**).
- **Câu 2:** *"Cầu vượt Hàng Xanh đã thông thoáng ."*
  - Nhãn chuẩn $\mathcal{G}_2$: `([0..3], [5..6], POS)` *(Cầu vượt Hàng Xanh · thông thoáng)*.
  - Dự đoán $\mathcal{P}_2$: `([0..3], [5..6], NEU)` → sai nhãn sắc thái (**FP** cả Strict lẫn IoU-50, xếp vào lỗi **`E5`**).
- **Tổng hợp:** $|\mathcal{G}| = 3$, $|\mathcal{P}| = 3$:
  - **Strict:** $\text{TP} = 1 \Rightarrow \text{P} = \text{R} = \textbf{Strict F1} = \mathbf{33{,}33\%}$.
  - **IoU-50:** $\text{TP} = 2 \Rightarrow \text{P} = \text{R} = \textbf{IoU-50 F1} = \mathbf{66{,}67\%}$.
  - **Từng lớp (Strict):** $\text{F1}_{\text{NEG}} = 50{,}00\%$, $\text{F1}_{\text{POS}} = 0{,}00\%$, $\text{F1}_{\text{NEU}} = 0{,}00\% \Rightarrow \textbf{Macro-Pol F1} = \mathbf{16{,}67\%}$.
