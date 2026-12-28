# Kết quả Thực nghiệm Đợt A (H-A1, H-A2, H-A3) — RadiNet v2.0 Clean

> **Tập đánh giá cố định (100% dữ liệu thật, không trùng lặp):** `dev = 688` câu (`954` triplets) | `test = 688` câu (`959` triplets: `761 NEG`, `66 POS`, `132 NEU`) | `seed = 42`  
> **Thước đo chính:** **Triplet Strict F1** (khớp chính xác tuyệt đối) và **Triplet IoU@50 F1** (khớp biên $\ge 50\%$ + đúng cực tính).

---

## 1. Bảng kết quả chính — 5 nhóm mô hình, BiLSTM-CRF & Ensemble (`H-A1` + `H-A2`)

| Nhóm | Mô hình | Chế độ Train | **Strict F1** | P / R | **IoU@50 F1** | Aspect F1 | Opinion F1 | Macro Pol | NEG / POS / NEU |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Luật | `Heuristic` | `real_only` | 18.56 | 14.54 / 25.65 | 30.48 | 53.33 | 33.53 | 18.40 | 18.62 / 18.27 / 18.31 |
| Luật | `Heuristic` | `allsyn` | 18.78 | 14.71 / 25.96 | 30.62 | 53.47 | 33.62 | 18.49 | 18.89 / 18.27 / 18.31 |
| LLM | `Gemma-4-26B` | `0-shot` | 21.16 | 21.05 / 21.27 | 38.49 | 62.71 | 32.98 | 11.59 | 24.70 / 4.58 / 5.50 |
| LLM | `Gemma-4-26B` | `5-shot` | 23.43 | 23.19 / 23.67 | 38.91 | 69.22 | 32.95 | 15.10 | 26.84 / 9.72 / 8.73 |
| Cổ điển | `BiLSTM-CRF` | `real_only` | 42.66 | 42.58 / 42.75 | 60.77 | 74.73 | 52.24 | 34.11 | 45.66 / 24.24 / 32.43 |
| Cổ điển | `BiLSTM-CRF` | `allsyn` | 44.04 | 43.07 / 45.05 | 60.14 | 74.01 | 53.23 | 33.67 | 47.94 / 22.06 / 31.02 |
| Seq2Seq | `BARTpho-syllable` | `real_only` | 39.64 | 39.98 / 39.31 | 56.05 | 73.54 | 51.91 | 31.03 | 43.11 / 18.54 / 31.45 |
| Seq2Seq | `BARTpho-syllable` | `allsyn` | 42.80 | 44.67 / 41.08 | 58.99 | 78.34 | 52.58 | 31.62 | 47.55 / 17.69 / 29.63 |
| Seq2Seq | `mT5-base` | `real_only` | 45.00 | 47.88 / 42.44 | 60.92 | 79.16 | 52.19 | 37.74 | 47.84 / 29.31 / 36.08 |
| Seq2Seq | `mT5-base` | `allsyn` | 48.23 | 49.61 / 46.92 | 62.92 | 80.10 | 56.74 | 40.15 | 51.15 / 24.49 / **44.81** |
| Seq2Seq | `ViT5-base` | `real_only` | 45.21 | 46.97 / 43.59 | 62.95 | 76.81 | 56.10 | 36.73 | 48.34 / 25.42 / 36.43 |
| Seq2Seq | **`ViT5-base`** | **`allsyn`** | **48.79** | 49.20 / 48.38 | 63.30 | **80.60** | **57.48** | 40.26 | 51.93 / 29.01 / 39.84 |
| Extractive | `XLM-R-base` | `real_only` | 46.50 | 46.19 / 46.82 | 63.08 | 78.45 | 52.48 | 35.88 | 51.08 / 26.45 / 30.11 |
| Extractive | `XLM-R-base` | `allsyn` | 47.41 | 46.67 / 48.18 | 63.42 | 78.33 | 56.32 | 38.11 | 51.30 / 27.69 / 35.34 |
| Extractive | `PhoBERT-base-v2` | `real_only` | 45.87 | 43.36 / 48.70 | 63.56 | 79.97 | 51.98 | 38.72 | 48.51 / 30.00 / 37.65 |
| Extractive | **`PhoBERT-base-v2`** | **`allsyn`** | **49.67** | 47.87 / **51.62** | 66.73 | 79.98 | 57.06 | **42.21** | 52.55 / **33.33** / 40.74 |
| Ensemble | `PhoBERT + BARTpho` | `real_only` | 46.21 | 44.57 / 47.97 | 63.99 | 79.77 | 52.20 | 38.54 | 48.51 / 29.47 / 37.65 |
| Ensemble | **`PhoBERT + BARTpho`** | **`allsyn`** | **49.47** | **50.38** / 48.59 | **66.88** | 77.12 | 56.65 | 38.41 | **52.58** / 27.66 / 35.00 |

---

## 2. Bảng Ablation 6 nhánh dữ liệu tăng cường (`H-A3`)

### 2.1. `PhoBERT-base-v2` (Extractive)

| Nhánh dữ liệu Train | Số câu Train | **Strict F1** ($\Delta$) | P / R | **IoU@50 F1** | Aspect F1 | Opinion F1 | Macro Pol | NEG / POS / NEU |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `real_only` (Gốc) | 5,504 | **45.87** | 43.36 / 48.70 | 63.56 | 79.97 | 51.98 | 38.72 | 48.51 / 30.00 / 37.65 |
| `ablation_cda` (+CDA) | 6,390 | **47.76** (+1.89) | 46.12 / 49.53 | 65.36 | **80.18** | 54.46 | 39.63 | 50.72 / 28.79 / 39.39 |
| **`ablation_expert` (+Expert)** | 7,987 | **49.95** (+4.08) | **48.85** / 51.09 | 66.46 | 79.75 | **57.45** | **43.16** | **52.97** / **39.10** / 37.40 |
| `ablation_phase4` (+Phase4 LLM) | 8,004 | **46.41** (+0.54) | 43.42 / 49.84 | 63.50 | 80.15 | 51.78 | 38.33 | 50.15 / 34.38 / 30.45 |
| `real_plus_v3syn` (+CDA+Expert) | 8,873 | **47.14** (+1.27) | 46.63 / 47.65 | 64.47 | 79.29 | 54.32 | 39.14 | 50.16 / 29.85 / 37.40 |
| **`allsyn` (Tất cả)** | 11,373 | **49.67** (+3.80) | 47.87 / **51.62** | **66.73** | 79.98 | 57.06 | 42.21 | 52.55 / 33.33 / **40.74** |

### 2.2. `BARTpho-syllable` (Generative Seq2Seq)

| Nhánh dữ liệu Train | Số câu Train | **Strict F1** ($\Delta$) | P / R | **IoU@50 F1** | Aspect F1 | Opinion F1 | Macro Pol | NEG / POS / NEU |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `real_only` (Gốc) | 5,504 | **39.64** | 39.98 / 39.31 | 56.05 | 73.54 | 51.91 | 31.03 | 43.11 / 18.54 / 31.45 |
| `ablation_cda` (+CDA) | 6,390 | **40.88** (+1.24) | 41.98 / 39.83 | 57.57 | 76.90 | 49.71 | 33.28 | 44.38 / **24.69** / 30.77 |
| `ablation_expert` (+Expert) | 7,987 | **41.48** (+1.84) | 43.26 / 39.83 | 57.87 | 77.43 | 52.68 | 30.83 | 46.31 / 18.06 / 28.11 |
| `ablation_phase4` (+Phase4 LLM) | 8,004 | **41.89** (+2.25) | 43.80 / 40.15 | **59.19** | 77.88 | **53.20** | **33.62** | 45.40 / 21.19 / **34.26** |
| `real_plus_v3syn` (+CDA+Expert) | 8,873 | **37.99** (-1.65) | 40.91 / 35.45 | 55.98 | 76.89 | 49.51 | 30.60 | 41.28 / 22.54 / 27.98 |
| **`allsyn` (Tất cả)** | 11,373 | **42.80** (+3.16) | **44.67** / **41.08** | 58.99 | **78.34** | 52.58 | 31.62 | **47.55** / 17.69 / 29.63 |

---

## 3. Điểm nhấn chính (Tóm tắt nhanh)

1. **Chuẩn hóa `v2.0 Clean` giúp tăng mạnh hiệu năng:** Riêng việc chuẩn hóa biên nhãn đã nâng `PhoBERT-base-v2` từ `44.27%` (`v1-frozen`) lên **`49.67%`** (`+5.40` điểm Strict F1).
2. **Mô hình tiếng Việt fine-tune vượt xa LLM 26B:** `PhoBERT-base-v2` (`49.67%`) và `ViT5-base` (`48.79%`) cao hơn **hơn 2 lần** so với `Gemma-4-26B` (`21.16%–23.43%`) và vượt trội `BiLSTM-CRF` (`44.04%`).
3. **Ensemble cải thiện độ chính xác & IoU@50:** Ghép `PhoBERT + BARTpho` đạt **Strict Precision cao nhất (`50.38%`)** và **IoU@50 F1 cao nhất (`66.88%`)**.
4. **Hiệu quả làm giàu dữ liệu (`H-A3`):**
   - Trên `PhoBERT`, nhánh **`ablation_expert`** đạt đỉnh **49.95% Strict F1** (`+4.08`) và kéo lớp hiếm **`POS` lên `39.10%`** (`+9.10`), cao nhất toàn bộ thí nghiệm.
   - Trên `BARTpho`, **`allsyn`** đạt cao nhất (**`42.80%`**, `+3.16`), còn `ablation_phase4` dẫn đầu IoU@50 (`59.19%`) và Macro Polarity (`33.62%`).
