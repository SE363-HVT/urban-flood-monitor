# Phân tích lỗi trích xuất bộ ba ASTE — `phobert_base_v2_m6_top3_30_test_pred.txt`

Trong **688 câu**, có **959 bộ ba chuẩn** và **931 bộ ba dự đoán**. Mỗi bộ ba gồm đối tượng, cụm từ mô tả và nhãn cảm xúc.

Khớp chính xác yêu cầu cả ba thành phần đều đúng (453 bộ). Khi chấp nhận mức giao trên hợp (IoU) từ 0,5 cho từng cụm và vẫn yêu cầu đúng nhãn, có 610 bộ khớp.

## Kết quả chung (khoảng tin cậy 95%, 10,000 lần lấy mẫu Bootstrap, seed 42)
| Metric | Precision (%) | Recall (%) | **F1 (%)** | 95% Bootstrap CI |
| :--- | :---: | :---: | :---: | :---: |
| **Triplet Strict** | 48.66 | 47.24 | **47.94** | [43.86, 51.78] |
| **Triplet IoU ≥ 0.50** | 65.52 | 63.61 | **64.55** | [60.75, 68.15] |
| Aspect Strict | 82.59 | 75.40 | 78.83 | [75.41, 82.02] |
| Opinion Strict | 55.06 | 51.99 | 53.48 | [49.97, 56.85] |
| Empty-Sentence (`[]`) | 39.47 | 73.77 | 51.43 | — |
| Polarity `NEG` (Strict) | 50.97 | 51.91 | 51.43 | [46.84, 55.71] |
| Polarity `NEU` (Strict) | 42.16 | 32.58 | 36.75 | [27.41, 46.36] |
| Polarity `POS` (Strict) | 27.78 | 22.73 | 25.00 | [14.16, 36.70] |
| **Macro Polarity F1** | — | — | **37.73** | — |

## Bảng 7 · Phân nhóm lỗi `E1–E6` (Tổng số sự kiện = `679`, `FN=506`, `FP=478`)
| Code | Error Category | Events | Share (%) | FN | FP |
| :-: | :--- | :---: | :---: | :---: | :---: |
| **`E1`** | Aspect Boundary / Missing / Spurious | 309 | **45.51%** | 167 | 209 |
| **`E2`** | Opinion Boundary Drift (Near-Miss IoU>=0.5) | 111 | **16.35%** | 111 | 111 |
| **`E3`** | Multi-Clause / Comma Truncation (IoU<0.5) | 104 | **15.32%** | 104 | 104 |
| **`E4`** | Multi-Triplet Pairing Mismatch | 11 | **1.62%** | 9 | 11 |
| **`E5`** | Polarity Confusion (NEG/NEU/POS) | 14 | **2.06%** | 14 | 14 |
| **`E6`** | Empty-Sentence Hallucination / Missed | 130 | **19.15%** | 101 | 29 |

Một sự kiện có thể gồm cả bộ ba bị bỏ sót (FN) và bộ ba dự đoán sai (FP). Tỷ lệ tính theo tổng số sự kiện, không cộng FN với FP.

## Hình 2 · F1 theo độ dài cụm từ mô tả và dấu phẩy
![Hình 2](<phobert_base_v2.fig2.png>)

| Độ dài (token) | Gold | Pred | Strict F1 (%) | IoU ≥ 0.50 F1 (%) |
| :-: | :---: | :---: | :---: | :---: |
| `1-2` | 373 | 434 | 50.31 | 64.15 |
| `3-4` | 299 | 295 | 50.84 | 69.47 |
| `5-7` | 232 | 177 | 43.52 | 61.67 |
| `8+` | 55 | 25 | 25.00 | 48.00 |

## Bảng 8a · Kết quả theo dấu phẩy, nguồn đăng và tiền tố
| Slice | Sentences | Strict F1 (%) | IoU ≥ 0.50 F1 (%) | NEG F1 | NEU F1 | POS F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `sentence_no_comma` | 142 | 47.52 | 60.28 | 53.52 | 29.09 | 28.57 |
| `sentence_has_comma` | 546 | 48.01 | 65.30 | 51.10 | 39.11 | 24.53 |
| `news` | 316 | 46.98 | 65.24 | 49.37 | 28.57 | 40.00 |
| `social` | 372 | 48.71 | 63.99 | 53.22 | 40.24 | 10.00 |
| `prefix_doc_fallback` | 203 | 45.20 | 65.67 | 45.99 | 40.00 | 43.75 |
| `non_prefix_organic` | 485 | 48.84 | 64.18 | 53.26 | 35.87 | 18.18 |

Mỗi cách chia (dấu phẩy, nguồn đăng, tiền tố) xét lại cùng tập câu. Không cộng số câu giữa các cách chia. Tiền tố là phần văn bản được thêm vào đầu câu.

## Bảng 8b · Ma trận cảm xúc (đúng đối tượng, IoU cụm mô tả ≥ 0,5)
| Gold \ Pred | NEG | NEU | POS |
| :--- | :---: | :---: | :---: |
| **`NEG`** | 488 | 2 | 0 |
| **`NEU`** | 4 | 56 | 7 |
| **`POS`** | 1 | 0 | 20 |

Tổng cộng 578 cặp. Hàng là nhãn chuẩn, cột là nhãn dự đoán. Mỗi cặp chỉ được tính một lần.

## So sánh ghép cặp bằng Bootstrap (`phobert_base_v2_m6_top3_30_test_pred.txt` vs. `phobert_base_v2_real_only_test_pred.txt`, `B = 10000`)
| Metric | Model A (%) | Model B (%) | ΔF1 (điểm %) | 95% CI (Δ) | p-value (two-sided) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `triplet_strict_f1` | 47.94 | 45.87 | +2.06 | [-0.94, +5.06] | 0.1696 |
| `triplet_iou50_f1` | 64.55 | 63.56 | +0.99 | [-1.41, +3.43] | 0.4084 |
| `aspect_strict_f1` | 78.83 | 79.97 | -1.14 | [-3.27, +0.96] | 0.2930 |
| `opinion_strict_f1` | 53.48 | 51.98 | +1.50 | [-1.17, +4.20] | 0.2648 |
| `NEG_f1` | 51.43 | 48.51 | +2.93 | [-0.37, +6.30] | 0.0830 |
| `NEU_f1` | 36.75 | 37.65 | -0.89 | [-8.58, +7.06] | 0.8186 |
| `POS_f1` | 25.00 | 30.00 | -5.00 | [-16.22, +5.43] | 0.3686 |

### Bảng 7 · Chênh lệch số sự kiện lỗi (A − B)

Số âm cho biết A có ít lỗi hơn B.

| Nhóm | A | B | A − B |
|:---:|---:|---:|---:|
| E1 | 309 | 389 | -80 |
| E2 | 111 | 128 | -17 |
| E3 | 104 | 111 | -7 |
| E4 | 11 | 13 | -2 |
| E5 | 14 | 12 | +2 |
| E6 | 130 | 114 | +16 |

## Bảng 8c · Ví dụ theo từng nhóm lỗi

### `E1` — Aspect Boundary / Missing / Spurious
- **Dòng `1`** (`missed_aspect_or_triplet_fn`): `Chiều 12 / 9 , ghi nhận của phóng viên Dân trí , nước từ kênh Tẻ dâng nhanh , tràn qua hệ thống cống , gây ngập nhiều đoạn trên đường Trần Xuân Soạn .`
  - Gold: `(kênh Tẻ | dâng nhanh | NEG)` | Pred: `None`
- **Dòng `5`** (`aspect_boundary_drift`): `Ông Trần Văn Hoàng ( ngụ phường Tân Thuận ) cho biết , đường Trần Xuân Soạn thường xuyên xảy ra tình trạng ngập khi triều cường dâng cao .`
  - Gold: `(Trần Xuân Soạn | ngập | NEG)` | Pred: `(đường Trần Xuân Soạn | thường xuyên xảy ra tình trạng ngập | NEG)`

### `E2` — Opinion Boundary Drift (Near-Miss IoU>=0.5)
- **Dòng `1`** (`opinion_boundary_near_miss`): `Chiều 12 / 9 , ghi nhận của phóng viên Dân trí , nước từ kênh Tẻ dâng nhanh , tràn qua hệ thống cống , gây ngập nhiều đoạn trên đường Trần Xuân Soạn .`
  - Gold: `(đường Trần Xuân Soạn | ngập | NEG)` | Pred: `(đường Trần Xuân Soạn | ngập nhiều | NEG)`
- **Dòng `14`** (`opinion_boundary_near_miss`): `Tại TPHCM , Hồi chiều trời mưa , có ai đi ngang khu vực trung tâm dính ngập không anh em 🥲`
  - Gold: `(TPHCM | dính ngập không | NEU)` | Pred: `(TPHCM | dính ngập | NEU)`

### `E3` — Multi-Clause / Comma Truncation (IoU<0.5)
- **Dòng `4`** (`comma_clause_severe_drift`): `Tại TP. Hồ Chí Minh , Chiều cuối tuần , nhiều người đi chơi , mua sắm hoặc ghé các hàng quán ven đường cũng phải chật vật qua những đoạn ngập nước .`
  - Gold: `(TP. Hồ Chí Minh | chật vật qua những đoạn ngập nước | NEG)` | Pred: `(TP. Hồ Chí Minh | ngập nước | NEG)`
- **Dòng `6`** (`comma_clause_wrong_opinion`): `Cứ đến đợt triều cường ở TPHCM , nước lại dâng lên , nhất là vào lúc triều đạt đỉnh .`
  - Gold: `(triều cường ở TPHCM | đạt đỉnh | NEU)` | Pred: `(triều cường ở TPHCM | nước lại dâng lên | NEG)`

### `E4` — Multi-Triplet Pairing Mismatch
- **Dòng `82`** (`wrong_ao_pairing`): `Tại khu vực Thanh Đa , phường Bình Quới , nước từ sông Sài Gòn tràn qua đê chắn , ồ ạt đổ vào khu dân cư , biến toàn tuyến đường thành sông .`
  - Gold: `(sông Sài Gòn | tràn qua đê chắn | NEG)` | Pred: `(Thanh Đa | tràn qua đê chắn | NEG)`
- **Dòng `322`** (`wrong_ao_pairing_fp`): `TP HCM SAU MỖI TRẬN MƯA LỚN : 159 ĐIỂM NGẬP VÀ MỘT BÀI TOÁN CHƯA THỂ GIẢI QUYẾT DỨT ĐIỂM Những trận mưa lớn cuối tháng 9 , đầu tháng 10 tiếp tục cho thấy áp lực ngập nước tại TP HCM . Riêng ngày 30 / 9 , đường Phan Huy Í`
  - Gold: `None` | Pred: `(TP HCM | ngập | NEG)`

### `E5` — Polarity Confusion (NEG/NEU/POS)
- **Dòng `15`** (`near_o_wrong_pol`): `Tại TP. Hồ Chí Minh , Nhìn phát bik ngay ở đâu ngập mưa liền`
  - Gold: `(TP. Hồ Chí Minh | ngập mưa | NEU)` | Pred: `(TP. Hồ Chí Minh | ngập | NEG)`
- **Dòng `149`** (`near_o_wrong_pol`): `Lực lượng chức năng TP Thủ Đức đã chốt chặn hai đầu vào khu vực chợ Thủ Đức để hướng dẫn người dân đi đường khác , tránh ngập .`
  - Gold: `(chợ Thủ Đức | tránh ngập | POS)` | Pred: `(chợ Thủ Đức | ngập | NEG)`

### `E6` — Empty-Sentence Hallucination / Missed
- **Dòng `9`** (`empty_missed_fn`): `Từ 11 – 13 / 9 , TP. HCM và nhiều tỉnh Nam Bộ tiếp tục có mưa to đến rất to , tập trung chủ yếu vào chiều tối . Đáng chú ý , đợt mưa trùng kỳ triều cường , làm tăng nguy cơ ngập tại các khu vực trũng thấp . Người dân nên`
  - Gold: `(TP. HCM | tăng nguy cơ ngập | NEU)` | Pred: `None`
- **Dòng `10`** (`empty_missed_fn`): `Công trình có tổng mức đầu tư gần 7_800 tỷ đồng từ nguồn vốn ngân sách thành phố , giúp giải quyết tình trạng ô nhiễm , sạt lở và chống ngập triệt để cho khu vực phía Nam .`
  - Gold: `(Công trình | chống ngập triệt để | POS)` | Pred: `None`

---

# Đối chứng B

# Phân tích lỗi trích xuất bộ ba ASTE — `phobert_base_v2_real_only_test_pred.txt`

Trong **688 câu**, có **959 bộ ba chuẩn** và **1077 bộ ba dự đoán**. Mỗi bộ ba gồm đối tượng, cụm từ mô tả và nhãn cảm xúc.

Khớp chính xác yêu cầu cả ba thành phần đều đúng (467 bộ). Khi chấp nhận mức giao trên hợp (IoU) từ 0,5 cho từng cụm và vẫn yêu cầu đúng nhãn, có 647 bộ khớp.

## Kết quả chung (khoảng tin cậy 95%, 10,000 lần lấy mẫu Bootstrap, seed 42)
| Metric | Precision (%) | Recall (%) | **F1 (%)** | 95% Bootstrap CI |
| :--- | :---: | :---: | :---: | :---: |
| **Triplet Strict** | 43.36 | 48.70 | **45.87** | [41.90, 49.75] |
| **Triplet IoU ≥ 0.50** | 60.07 | 67.47 | **63.56** | [60.01, 67.03] |
| Aspect Strict | 81.63 | 78.39 | 79.97 | [76.44, 83.19] |
| Opinion Strict | 50.35 | 53.72 | 51.98 | [48.61, 55.18] |
| Empty-Sentence (`[]`) | 42.86 | 63.93 | 51.32 | — |
| Polarity `NEG` (Strict) | 45.23 | 52.30 | 48.51 | [43.84, 52.94] |
| Polarity `NEU` (Strict) | 39.02 | 36.36 | 37.65 | [28.43, 46.97] |
| Polarity `POS` (Strict) | 28.38 | 31.82 | 30.00 | [19.19, 41.06] |
| **Macro Polarity F1** | — | — | **38.72** | — |

## Bảng 7 · Phân nhóm lỗi `E1–E6` (Tổng số sự kiện = `767`, `FN=492`, `FP=610`)
| Code | Error Category | Events | Share (%) | FN | FP |
| :-: | :--- | :---: | :---: | :---: | :---: |
| **`E1`** | Aspect Boundary / Missing / Spurious | 389 | **50.72%** | 152 | 308 |
| **`E2`** | Opinion Boundary Drift (Near-Miss IoU>=0.5) | 128 | **16.69%** | 128 | 128 |
| **`E3`** | Multi-Clause / Comma Truncation (IoU<0.5) | 111 | **14.47%** | 111 | 111 |
| **`E4`** | Multi-Triplet Pairing Mismatch | 13 | **1.69%** | 13 | 13 |
| **`E5`** | Polarity Confusion (NEG/NEU/POS) | 12 | **1.56%** | 12 | 12 |
| **`E6`** | Empty-Sentence Hallucination / Missed | 114 | **14.86%** | 76 | 38 |

Một sự kiện có thể gồm cả bộ ba bị bỏ sót (FN) và bộ ba dự đoán sai (FP). Tỷ lệ tính theo tổng số sự kiện, không cộng FN với FP.

## Hình 2 · F1 theo độ dài cụm từ mô tả và dấu phẩy
![Hình 2](<phobert_base_v2.reference.fig2.png>)

| Độ dài (token) | Gold | Pred | Strict F1 (%) | IoU ≥ 0.50 F1 (%) |
| :-: | :---: | :---: | :---: | :---: |
| `1-2` | 373 | 456 | 47.04 | 60.06 |
| `3-4` | 299 | 365 | 50.00 | 70.01 |
| `5-7` | 232 | 217 | 42.76 | 63.34 |
| `8+` | 55 | 39 | 21.28 | 48.19 |

## Bảng 8a · Kết quả theo dấu phẩy, nguồn đăng và tiền tố
| Slice | Sentences | Strict F1 (%) | IoU ≥ 0.50 F1 (%) | NEG F1 | NEU F1 | POS F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `sentence_no_comma` | 142 | 53.52 | 63.38 | 59.53 | 35.71 | 30.77 |
| `sentence_has_comma` | 546 | 44.63 | 63.58 | 46.84 | 38.19 | 29.92 |
| `news` | 316 | 42.72 | 64.84 | 44.97 | 28.95 | 33.33 |
| `social` | 372 | 48.44 | 62.51 | 51.60 | 41.34 | 26.47 |
| `prefix_doc_fallback` | 203 | 41.43 | 64.54 | 42.26 | 35.71 | 41.03 |
| `non_prefix_organic` | 485 | 47.33 | 63.23 | 50.57 | 38.19 | 25.74 |

Mỗi cách chia (dấu phẩy, nguồn đăng, tiền tố) xét lại cùng tập câu. Không cộng số câu giữa các cách chia. Tiền tố là phần văn bản được thêm vào đầu câu.

## Bảng 8b · Ma trận cảm xúc (đúng đối tượng, IoU cụm mô tả ≥ 0,5)
| Gold \ Pred | NEG | NEU | POS |
| :--- | :---: | :---: | :---: |
| **`NEG`** | 510 | 4 | 1 |
| **`NEU`** | 2 | 59 | 4 |
| **`POS`** | 1 | 0 | 26 |

Tổng cộng 607 cặp. Hàng là nhãn chuẩn, cột là nhãn dự đoán. Mỗi cặp chỉ được tính một lần.

## Bảng 8c · Ví dụ theo từng nhóm lỗi

### `E1` — Aspect Boundary / Missing / Spurious
- **Dòng `1`** (`aspect_boundary_drift`): `Chiều 12 / 9 , ghi nhận của phóng viên Dân trí , nước từ kênh Tẻ dâng nhanh , tràn qua hệ thống cống , gây ngập nhiều đoạn trên đường Trần Xuân Soạn .`
  - Gold: `(kênh Tẻ | dâng nhanh | NEG)` | Pred: `(kênh | tràn qua hệ | NEG)`
- **Dòng `2`** (`spurious_aspect_or_triplet_fp`): `Tại TP. Hồ Chí Minh , Có thời điểm , nước dâng ngập mặt đường khoảng 20 - 30cm , khiến việc chạy xe gặp nhiều khó khăn .`
  - Gold: `None` | Pred: `(TP. Hồ Chí Minh | chạy | NEG)`

### `E2` — Opinion Boundary Drift (Near-Miss IoU>=0.5)
- **Dòng `2`** (`opinion_boundary_near_miss`): `Tại TP. Hồ Chí Minh , Có thời điểm , nước dâng ngập mặt đường khoảng 20 - 30cm , khiến việc chạy xe gặp nhiều khó khăn .`
  - Gold: `(TP. Hồ Chí Minh | nước dâng ngập mặt đường khoảng 20 - 30cm | NEG)` | Pred: `(TP. Hồ Chí Minh | dâng ngập mặt đường khoảng 20 - 30cm | NEG)`
- **Dòng `14`** (`opinion_boundary_near_miss`): `Tại TPHCM , Hồi chiều trời mưa , có ai đi ngang khu vực trung tâm dính ngập không anh em 🥲`
  - Gold: `(TPHCM | dính ngập không | NEU)` | Pred: `(TPHCM | dính ngập | NEU)`

### `E3` — Multi-Clause / Comma Truncation (IoU<0.5)
- **Dòng `1`** (`comma_clause_severe_drift`): `Chiều 12 / 9 , ghi nhận của phóng viên Dân trí , nước từ kênh Tẻ dâng nhanh , tràn qua hệ thống cống , gây ngập nhiều đoạn trên đường Trần Xuân Soạn .`
  - Gold: `(đường Trần Xuân Soạn | ngập | NEG)` | Pred: `(đường Trần Xuân Soạn | ngập nhiều đoạn | NEG)`
- **Dòng `4`** (`comma_clause_severe_drift`): `Tại TP. Hồ Chí Minh , Chiều cuối tuần , nhiều người đi chơi , mua sắm hoặc ghé các hàng quán ven đường cũng phải chật vật qua những đoạn ngập nước .`
  - Gold: `(TP. Hồ Chí Minh | chật vật qua những đoạn ngập nước | NEG)` | Pred: `(TP. Hồ Chí Minh | ngập nước | NEG)`

### `E4` — Multi-Triplet Pairing Mismatch
- **Dòng `61`** (`wrong_ao_pairing`): `Sài Gòn mùng 1 tháng 10 thất thủ : Mưa ngập , kẹt xe và cái kết bất ngờ khi chọn phương tiện giao thông văn minh là tàu Metro . Mưa lớn kết hợp triều cường TPHCM . Giữa lúc đường bộ chôn chân chịu trận ngập lụt khốc liệt`
  - Gold: `(Sài Gòn | thất thủ | NEG)` | Pred: `(Sài Gòn | ngập sâu cả tuần | NEG)`
- **Dòng `322`** (`wrong_ao_pairing`): `TP HCM SAU MỖI TRẬN MƯA LỚN : 159 ĐIỂM NGẬP VÀ MỘT BÀI TOÁN CHƯA THỂ GIẢI QUYẾT DỨT ĐIỂM Những trận mưa lớn cuối tháng 9 , đầu tháng 10 tiếp tục cho thấy áp lực ngập nước tại TP HCM . Riêng ngày 30 / 9 , đường Phan Huy Í`
  - Gold: `(TP HCM | CHƯA THỂ GIẢI QUYẾT DỨT ĐIỂM | NEG)` | Pred: `(đường Phan Huy Ích | CHƯA THỂ GIẢI QUYẾT DỨT ĐIỂM | NEG)`

### `E5` — Polarity Confusion (NEG/NEU/POS)
- **Dòng `58`** (`exact_ao_wrong_pol`): `Đường Phan Huy Ích Gò Vấp . Anh em nhớ né lúc trời mưa to tránh ngập nha AE 👌 👌`
  - Gold: `(Đường Phan Huy Ích | tránh ngập | NEG)` | Pred: `(Đường Phan Huy Ích | tránh ngập | NEU)`
- **Dòng `110`** (`near_o_wrong_pol`): `Tại TPHCM , Nhiều hộ dân nơi đây đang gấp rút dựng những tấm ván , bao cát để ngăn dòng nước tràn vào nhà , thậm chí chuẩn bị cả máy bơm để kịp thời bơm nước thoát ra ngoài .`
  - Gold: `(TPHCM | tràn vào nhà | NEG)` | Pred: `(TPHCM | ngăn dòng nước tràn vào nhà | POS)`

### `E6` — Empty-Sentence Hallucination / Missed
- **Dòng `9`** (`empty_missed_fn`): `Từ 11 – 13 / 9 , TP. HCM và nhiều tỉnh Nam Bộ tiếp tục có mưa to đến rất to , tập trung chủ yếu vào chiều tối . Đáng chú ý , đợt mưa trùng kỳ triều cường , làm tăng nguy cơ ngập tại các khu vực trũng thấp . Người dân nên`
  - Gold: `(TP. HCM | tăng nguy cơ ngập | NEU)` | Pred: `None`
- **Dòng `10`** (`empty_missed_fn`): `Công trình có tổng mức đầu tư gần 7_800 tỷ đồng từ nguồn vốn ngân sách thành phố , giúp giải quyết tình trạng ô nhiễm , sạt lở và chống ngập triệt để cho khu vực phía Nam .`
  - Gold: `(Công trình | chống ngập triệt để | POS)` | Pred: `None`
