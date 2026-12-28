# ASTE Error Analysis Report — `heuristic_v2_real_only_test_pred.txt`

> Evaluated on **688 sentences** (`Gold=959`, `Pred=1405`).

## 1. Overall Metrics (with 95% Bootstrap CI, 10,000 resamples)
| Metric | Precision (%) | Recall (%) | **F1 (%)** | 95% Bootstrap CI |
| :--- | :---: | :---: | :---: | :---: |
| **Triplet Strict** | 17.51 | 25.65 | **20.81** | [18.30, 23.48] |
| **Triplet IoU ≥ 0.50** | 28.47 | 41.71 | **33.84** | [30.90, 36.91] |
| Aspect Strict | 45.77 | 79.88 | 58.19 | [55.50, 60.87] |
| Opinion Strict | 34.03 | 34.12 | 34.08 | [30.92, 37.28] |
| Empty-Sentence (`[]`) | 61.29 | 31.15 | 41.30 | — |
| Polarity `NEG` (Strict) | 17.17 | 26.81 | 20.93 | [18.13, 23.90] |
| Polarity `NEU` (Strict) | 25.64 | 22.73 | 24.10 | [16.60, 31.58] |
| Polarity `POS` (Strict) | 12.00 | 18.18 | 14.46 | [6.58, 22.54] |
| **Macro Polarity F1** | — | — | **19.83** | — |

## 2. Error Taxonomy `E1–E6` (Total Error Events = `1400`, `FN=713`, `FP=1159`)
| Code | Error Category | Events | Share (%) | FN | FP |
| :-: | :--- | :---: | :---: | :---: | :---: |
| **`E1`** | Aspect Boundary / Missing / Spurious | 919 | **65.64%** | 299 | 695 |
| **`E2`** | Opinion Boundary Drift (Near-Miss IoU>=0.5) | 115 | **8.21%** | 115 | 115 |
| **`E3`** | Multi-Clause / Comma Truncation (IoU<0.5) | 238 | **17.00%** | 238 | 238 |
| **`E4`** | Multi-Triplet Pairing Mismatch | 18 | **1.29%** | 18 | 18 |
| **`E5`** | Polarity Confusion (NEG/NEU/POS) | 26 | **1.86%** | 26 | 26 |
| **`E6`** | Empty-Sentence Hallucination / Missed | 84 | **6.00%** | 17 | 67 |

## 3. F1 by Opinion Length (Data for Figure 2)
| Opinion Length (tokens) | Gold | Pred | Strict F1 (%) | IoU ≥ 0.50 F1 (%) |
| :-: | :---: | :---: | :---: | :---: |
| `1-2` | 373 | 909 | 25.59 | 36.36 |
| `3-4` | 299 | 413 | 19.38 | 38.48 |
| `5-7` | 232 | 75 | 5.86 | 17.80 |
| `8+` | 55 | 8 | 12.70 | 26.87 |

## 4. Diagnostic Slices (Comma, News vs. Social, Prefix DOC_FALLBACK)
| Slice | Sentences | Strict F1 (%) | IoU ≥ 0.50 F1 (%) | NEG F1 | NEU F1 | POS F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `sentence_no_comma` | 142 | 25.14 | 40.00 | 27.66 | 27.03 | 0.00 |
| `sentence_has_comma` | 546 | 20.06 | 32.77 | 19.80 | 23.58 | 17.78 |
| `news` | 316 | 21.36 | 38.19 | 21.83 | 18.82 | 18.67 |
| `social` | 372 | 20.37 | 30.32 | 20.17 | 26.83 | 10.99 |
| `prefix_doc_fallback` | 203 | 23.64 | 38.55 | 22.62 | 24.62 | 35.29 |
| `non_prefix_organic` | 485 | 19.96 | 32.41 | 20.43 | 23.91 | 9.09 |

## 5. Polarity Confusion Matrix (`3×3` on Matched / Near-Matched Spans)
| Gold \ Pred | NEG | NEU | POS |
| :--- | :---: | :---: | :---: |
| **`NEG`** | 204 | 3 | 0 |
| **`NEU`** | 14 | 30 | 5 |
| **`POS`** | 3 | 1 | 12 |

## 6. Qualitative Case Studies (Up to 2 distinct sentences per `E1–E6`)

### `E1` — Aspect Boundary / Missing / Spurious
- **Line `0`** (`spurious_aspect_or_triplet_fp`): `Chiều 12 / 9 , ghi nhận của phóng viên Dân trí , nước từ kênh Tẻ dâng nhanh , tràn qua hệ thống cống , gây ngập nhiều đoạn trên đường Trần Xuân Soạn .`
  - Gold: `None` | Pred: `(12 | ngập | NEG)`
- **Line `1`** (`spurious_aspect_or_triplet_fp`): `Tại TP. Hồ Chí Minh , Có thời điểm , nước dâng ngập mặt đường khoảng 20 - 30cm , khiến việc chạy xe gặp nhiều khó khăn .`
  - Gold: `None` | Pred: `(nước | ngập | NEG)`

### `E2` — Opinion Boundary Drift (Near-Miss IoU>=0.5)
- **Line `19`** (`opinion_boundary_near_miss`): `Sài Gòn Mưa Lớn . Ngập Tràn`
  - Gold: `(Sài Gòn | Ngập Tràn | NEG)` | Pred: `(Sài Gòn | Ngập | NEG)`
- **Line `25`** (`opinion_boundary_near_miss`): `Tại TP. Hồ Chí Minh , Ngay sau đó , các phương tiện khi đến đây không dám di chuyển vì nước ngập và bắt đầu ùn ứ kéo dài .`
  - Gold: `(TP. Hồ Chí Minh | ngập | NEG)` | Pred: `(TP. Hồ Chí Minh | nước ngập | NEG)`

### `E3` — Multi-Clause / Comma Truncation (IoU<0.5)
- **Line `1`** (`comma_clause_severe_drift`): `Tại TP. Hồ Chí Minh , Có thời điểm , nước dâng ngập mặt đường khoảng 20 - 30cm , khiến việc chạy xe gặp nhiều khó khăn .`
  - Gold: `(TP. Hồ Chí Minh | nước dâng ngập mặt đường khoảng 20 - 30cm | NEG)` | Pred: `(TP. Hồ Chí Minh | ngập | NEG)`
- **Line `3`** (`comma_clause_severe_drift`): `Tại TP. Hồ Chí Minh , Chiều cuối tuần , nhiều người đi chơi , mua sắm hoặc ghé các hàng quán ven đường cũng phải chật vật qua những đoạn ngập nước .`
  - Gold: `(TP. Hồ Chí Minh | chật vật qua những đoạn ngập nước | NEG)` | Pred: `(TP. Hồ Chí Minh | chật vật | NEG)`

### `E4` — Multi-Triplet Pairing Mismatch
- **Line `0`** (`wrong_ao_pairing`): `Chiều 12 / 9 , ghi nhận của phóng viên Dân trí , nước từ kênh Tẻ dâng nhanh , tràn qua hệ thống cống , gây ngập nhiều đoạn trên đường Trần Xuân Soạn .`
  - Gold: `(kênh Tẻ | dâng nhanh | NEG)` | Pred: `(kênh Tẻ | ngập | NEG)`
- **Line `81`** (`wrong_ao_pairing`): `Tại khu vực Thanh Đa , phường Bình Quới , nước từ sông Sài Gòn tràn qua đê chắn , ồ ạt đổ vào khu dân cư , biến toàn tuyến đường thành sông .`
  - Gold: `(sông Sài Gòn | tràn qua đê chắn | NEG)` | Pred: `(sông Sài Gòn | đường thành sông | NEG)`

### `E5` — Polarity Confusion (NEG/NEU/POS)
- **Line `13`** (`near_o_wrong_pol`): `Tại TPHCM , Hồi chiều trời mưa , có ai đi ngang khu vực trung tâm dính ngập không anh em 🥲`
  - Gold: `(TPHCM | dính ngập không | NEU)` | Pred: `(TPHCM | dính ngập | NEG)`
- **Line `14`** (`near_o_wrong_pol`): `Tại TP. Hồ Chí Minh , Nhìn phát bik ngay ở đâu ngập mưa liền`
  - Gold: `(TP. Hồ Chí Minh | ngập mưa | NEU)` | Pred: `(TP. Hồ Chí Minh | ngập | NEG)`

### `E6` — Empty-Sentence Hallucination / Missed
- **Line `17`** (`empty_hallucination_fp`): `Tại TP. Hồ Chí Minh , Mưa gió mất điện trọ không có nước để tắm và cái kết , ngập lụt chill chill , Shop ngập rồi bà con ôiiii khổ lắm`
  - Gold: `None` | Pred: `(TP. Hồ Chí Minh | ngập lụt | NEG)`
- **Line `46`** (`empty_missed_fn`): `Theo ghi nhận , tại rạch Cầu Miễu , lực lượng phòng chống ngập lụt đã gia cố được 35m bờ bao bằng 400 bao cát và 100 cừ tràm ; đồng thời điều động xà lan , tàu cuốc đắp đất phía trong cao 0 , 5m .`
  - Gold: `(rạch Cầu Miễu | gia cố được 35m bờ bao | POS)` | Pred: `None`
