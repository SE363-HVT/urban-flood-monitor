# Phân tích lỗi trích xuất bộ ba ASTE — `bartpho_syllable_m6_top2_50_test_pred.txt`

Trong **688 câu**, có **959 bộ ba chuẩn** và **900 bộ ba dự đoán**. Mỗi bộ ba gồm đối tượng, cụm từ mô tả và nhãn cảm xúc.

Khớp chính xác yêu cầu cả ba thành phần đều đúng (391 bộ). Khi chấp nhận mức giao trên hợp (IoU) từ 0,5 cho từng cụm và vẫn yêu cầu đúng nhãn, có 547 bộ khớp.

## Kết quả chung (khoảng tin cậy 95%, 10,000 lần lấy mẫu Bootstrap, seed 42)
| Metric | Precision (%) | Recall (%) | **F1 (%)** | 95% Bootstrap CI |
| :--- | :---: | :---: | :---: | :---: |
| **Triplet Strict** | 43.44 | 40.77 | **42.07** | [38.31, 45.84] |
| **Triplet IoU ≥ 0.50** | 60.78 | 57.04 | **58.85** | [55.16, 62.54] |
| Aspect Strict | 77.96 | 76.89 | 77.42 | [73.84, 80.64] |
| Opinion Strict | 55.17 | 51.61 | 53.33 | [49.90, 56.66] |
| Empty-Sentence (`[]`) | 61.76 | 68.85 | 65.12 | — |
| Polarity `NEG` (Strict) | 47.80 | 44.28 | 45.98 | [41.63, 50.17] |
| Polarity `NEU` (Strict) | 33.88 | 31.06 | 32.41 | [24.39, 40.85] |
| Polarity `POS` (Strict) | 17.57 | 19.70 | 18.57 | [9.88, 27.94] |
| **Macro Polarity F1** | — | — | **32.32** | — |

## Bảng 7 · Phân nhóm lỗi `E1–E6` (Tổng số sự kiện = `725`, `FN=568`, `FP=509`)
| Code | Error Category | Events | Share (%) | FN | FP |
| :-: | :--- | :---: | :---: | :---: | :---: |
| **`E1`** | Aspect Boundary / Missing / Spurious | 382 | **52.69%** | 249 | 200 |
| **`E2`** | Opinion Boundary Drift (Near-Miss IoU>=0.5) | 110 | **15.17%** | 110 | 110 |
| **`E3`** | Multi-Clause / Comma Truncation (IoU<0.5) | 132 | **18.21%** | 132 | 132 |
| **`E4`** | Multi-Triplet Pairing Mismatch | 11 | **1.52%** | 11 | 11 |
| **`E5`** | Polarity Confusion (NEG/NEU/POS) | 32 | **4.41%** | 32 | 32 |
| **`E6`** | Empty-Sentence Hallucination / Missed | 58 | **8.00%** | 34 | 24 |

Một sự kiện có thể gồm cả bộ ba bị bỏ sót (FN) và bộ ba dự đoán sai (FP). Tỷ lệ tính theo tổng số sự kiện, không cộng FN với FP.

## Hình 2 · F1 theo độ dài cụm từ mô tả và dấu phẩy
![Hình 2](<bartpho_syllable.fig2.png>)

| Độ dài (token) | Gold | Pred | Strict F1 (%) | IoU ≥ 0.50 F1 (%) |
| :-: | :---: | :---: | :---: | :---: |
| `1-2` | 373 | 391 | 47.12 | 60.22 |
| `3-4` | 299 | 314 | 45.35 | 65.42 |
| `5-7` | 232 | 162 | 32.49 | 50.76 |
| `8+` | 55 | 33 | 18.18 | 39.26 |

## Bảng 8a · Kết quả theo dấu phẩy, nguồn đăng và tiền tố
| Slice | Sentences | Strict F1 (%) | IoU ≥ 0.50 F1 (%) | NEG F1 | NEU F1 | POS F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `sentence_no_comma` | 142 | 43.80 | 57.66 | 49.28 | 23.53 | 37.50 |
| `sentence_has_comma` | 546 | 41.77 | 59.05 | 45.43 | 34.65 | 16.13 |
| `news` | 316 | 46.14 | 66.91 | 48.97 | 35.00 | 30.30 |
| `social` | 372 | 38.80 | 52.38 | 43.37 | 31.21 | 8.11 |
| `prefix_doc_fallback` | 203 | 42.33 | 61.40 | 47.93 | 25.45 | 16.22 |
| `non_prefix_organic` | 485 | 41.99 | 58.08 | 45.39 | 34.34 | 19.42 |

Mỗi cách chia (dấu phẩy, nguồn đăng, tiền tố) xét lại cùng tập câu. Không cộng số câu giữa các cách chia. Tiền tố là phần văn bản được thêm vào đầu câu.

## Bảng 8b · Ma trận cảm xúc (đúng đối tượng, IoU cụm mô tả ≥ 0,5)
| Gold \ Pred | NEG | NEU | POS |
| :--- | :---: | :---: | :---: |
| **`NEG`** | 428 | 11 | 1 |
| **`NEU`** | 2 | 54 | 11 |
| **`POS`** | 7 | 0 | 19 |

Tổng cộng 533 cặp. Hàng là nhãn chuẩn, cột là nhãn dự đoán. Mỗi cặp chỉ được tính một lần.

## So sánh ghép cặp bằng Bootstrap (`bartpho_syllable_m6_top2_50_test_pred.txt` vs. `bartpho_syllable_real_only_test_pred.txt`, `B = 10000`)
| Metric | Model A (%) | Model B (%) | ΔF1 (điểm %) | 95% CI (Δ) | p-value (two-sided) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `triplet_strict_f1` | 42.07 | 39.64 | +2.42 | [-0.63, +5.52] | 0.1154 |
| `triplet_iou50_f1` | 58.85 | 56.05 | **+2.80** | [+0.01, +5.66] | 0.0494 |
| `aspect_strict_f1` | 77.42 | 73.54 | **+3.89** | [+1.42, +6.44] | 0.0026 |
| `opinion_strict_f1` | 53.33 | 51.91 | +1.42 | [-1.56, +4.37] | 0.3550 |
| `NEG_f1` | 45.98 | 43.11 | +2.86 | [-0.78, +6.51] | 0.1184 |
| `NEU_f1` | 32.41 | 31.45 | +0.96 | [-5.26, +7.29] | 0.7646 |
| `POS_f1` | 18.57 | 18.54 | +0.03 | [-7.85, +8.19] | 0.9910 |

### Bảng 7 · Chênh lệch số sự kiện lỗi (A − B)

Số âm cho biết A có ít lỗi hơn B.

| Nhóm | A | B | A − B |
|:---:|---:|---:|---:|
| E1 | 382 | 431 | -49 |
| E2 | 110 | 101 | +9 |
| E3 | 132 | 143 | -11 |
| E4 | 11 | 9 | +2 |
| E5 | 32 | 31 | +1 |
| E6 | 58 | 73 | -15 |

## Bảng 8c · Ví dụ theo từng nhóm lỗi

### `E1` — Aspect Boundary / Missing / Spurious
- **Dòng `5`** (`aspect_boundary_drift`): `Ông Trần Văn Hoàng ( ngụ phường Tân Thuận ) cho biết , đường Trần Xuân Soạn thường xuyên xảy ra tình trạng ngập khi triều cường dâng cao .`
  - Gold: `(Trần Xuân Soạn | ngập | NEG)` | Pred: `(đường Trần Xuân Soạn | ngập | NEG)`
- **Dòng `10`** (`missed_aspect_or_triplet_fn`): `Công trình có tổng mức đầu tư gần 7_800 tỷ đồng từ nguồn vốn ngân sách thành phố , giúp giải quyết tình trạng ô nhiễm , sạt lở và chống ngập triệt để cho khu vực phía Nam .`
  - Gold: `(Công trình | chống ngập triệt để | POS)` | Pred: `None`

### `E2` — Opinion Boundary Drift (Near-Miss IoU>=0.5)
- **Dòng `15`** (`opinion_boundary_near_miss`): `Tại TP. Hồ Chí Minh , Nhìn phát bik ngay ở đâu ngập mưa liền`
  - Gold: `(TP. Hồ Chí Minh | ngập mưa | NEU)` | Pred: `(TP. Hồ Chí Minh | ngập | NEU)`
- **Dòng `26`** (`opinion_boundary_near_miss`): `Tại TP. Hồ Chí Minh , Ngay sau đó , các phương tiện khi đến đây không dám di chuyển vì nước ngập và bắt đầu ùn ứ kéo dài .`
  - Gold: `(TP. Hồ Chí Minh | ngập | NEG)` | Pred: `(TP. Hồ Chí Minh | nước ngập | NEG)`

### `E3` — Multi-Clause / Comma Truncation (IoU<0.5)
- **Dòng `1`** (`comma_clause_severe_drift`): `Chiều 12 / 9 , ghi nhận của phóng viên Dân trí , nước từ kênh Tẻ dâng nhanh , tràn qua hệ thống cống , gây ngập nhiều đoạn trên đường Trần Xuân Soạn .`
  - Gold: `(đường Trần Xuân Soạn | ngập | NEG)` | Pred: `(đường Trần Xuân Soạn | ngập nhiều đoạn | NEG)`
- **Dòng `2`** (`comma_clause_severe_drift`): `Tại TP. Hồ Chí Minh , Có thời điểm , nước dâng ngập mặt đường khoảng 20 - 30cm , khiến việc chạy xe gặp nhiều khó khăn .`
  - Gold: `(TP. Hồ Chí Minh | nước dâng ngập mặt đường khoảng 20 - 30cm | NEG)` | Pred: `(TP. Hồ Chí Minh | nước dâng ngập | NEG)`

### `E4` — Multi-Triplet Pairing Mismatch
- **Dòng `64`** (`wrong_ao_pairing`): `Mưa lớn cộng triều cường , Khu Nam ngập triền miên . Vậy có cách nào chống ngập không ? 🌧 ️ Dự án chống ngập 10 . 000 tỷ đồng với 6 cống ngăn triều : Bến Nghé , Tân Thuận , Phú Xuân , Mương Chuối , Cây Khô , Phú Định , v`
  - Gold: `(Bến Nghé | chống ngập | POS)` | Pred: `(Bến Nghé | ngập triền miên | NEG)`
- **Dòng `82`** (`wrong_ao_pairing`): `Tại khu vực Thanh Đa , phường Bình Quới , nước từ sông Sài Gòn tràn qua đê chắn , ồ ạt đổ vào khu dân cư , biến toàn tuyến đường thành sông .`
  - Gold: `(sông Sài Gòn | tràn qua đê chắn | NEG)` | Pred: `(Thanh Đa | tràn qua đê chắn | NEG)`

### `E5` — Polarity Confusion (NEG/NEU/POS)
- **Dòng `58`** (`exact_ao_wrong_pol`): `Đường Phan Huy Ích Gò Vấp . Anh em nhớ né lúc trời mưa to tránh ngập nha AE 👌 👌`
  - Gold: `(Đường Phan Huy Ích | tránh ngập | NEG)` | Pred: `(Đường Phan Huy Ích | tránh ngập | NEU)`
- **Dòng `64`** (`near_o_wrong_pol`): `Mưa lớn cộng triều cường , Khu Nam ngập triền miên . Vậy có cách nào chống ngập không ? 🌧 ️ Dự án chống ngập 10 . 000 tỷ đồng với 6 cống ngăn triều : Bến Nghé , Tân Thuận , Phú Xuân , Mương Chuối , Cây Khô , Phú Định , v`
  - Gold: `(Tân Thuận | chống ngập | POS)` | Pred: `(Tân Thuận | ngập | NEG)`

### `E6` — Empty-Sentence Hallucination / Missed
- **Dòng `16`** (`empty_missed_fn`): `Tại TP. Hồ Chí Minh , NGẬP CỠ NÀY THÌ KHACH KHỨA GÌ NỮA CHỊ EM ƠI 🥲 🥲 🥲 thôi off sớm đóng cửa ngủ bớt đau lòng`
  - Gold: `(TP. Hồ Chí Minh | NGẬP CỠ NÀY THÌ KHACH KHỨA GÌ NỮA | NEG)` | Pred: `None`
- **Dòng `57`** (`empty_hallucination_fp`): `Tại TP. Hồ Chí Minh , Nước ngập như biển luôn , có thuyền bơi cho mát`
  - Gold: `None` | Pred: `(TP. Hồ Chí Minh | ngập như biển luôn | NEG)`

---

# Đối chứng B

# Phân tích lỗi trích xuất bộ ba ASTE — `bartpho_syllable_real_only_test_pred.txt`

Trong **688 câu**, có **959 bộ ba chuẩn** và **943 bộ ba dự đoán**. Mỗi bộ ba gồm đối tượng, cụm từ mô tả và nhãn cảm xúc.

Khớp chính xác yêu cầu cả ba thành phần đều đúng (377 bộ). Khi chấp nhận mức giao trên hợp (IoU) từ 0,5 cho từng cụm và vẫn yêu cầu đúng nhãn, có 533 bộ khớp.

## Kết quả chung (khoảng tin cậy 95%, 10,000 lần lấy mẫu Bootstrap, seed 42)
| Metric | Precision (%) | Recall (%) | **F1 (%)** | 95% Bootstrap CI |
| :--- | :---: | :---: | :---: | :---: |
| **Triplet Strict** | 39.98 | 39.31 | **39.64** | [36.00, 43.36] |
| **Triplet IoU ≥ 0.50** | 56.52 | 55.58 | **56.05** | [52.58, 59.59] |
| Aspect Strict | 72.22 | 74.91 | 73.54 | [69.97, 76.85] |
| Opinion Strict | 52.47 | 51.36 | 51.91 | [48.59, 55.16] |
| Empty-Sentence (`[]`) | 60.00 | 39.34 | 47.52 | — |
| Polarity `NEG` (Strict) | 43.67 | 42.58 | 43.11 | [38.91, 47.24] |
| Polarity `NEU` (Strict) | 33.62 | 29.55 | 31.45 | [23.43, 39.86] |
| Polarity `POS` (Strict) | 16.47 | 21.21 | 18.54 | [9.73, 28.12] |
| **Macro Polarity F1** | — | — | **31.03** | — |

## Bảng 7 · Phân nhóm lỗi `E1–E6` (Tổng số sự kiện = `788`, `FN=582`, `FP=566`)
| Code | Error Category | Events | Share (%) | FN | FP |
| :-: | :--- | :---: | :---: | :---: | :---: |
| **`E1`** | Aspect Boundary / Missing / Spurious | 431 | **54.70%** | 277 | 230 |
| **`E2`** | Opinion Boundary Drift (Near-Miss IoU>=0.5) | 101 | **12.82%** | 101 | 101 |
| **`E3`** | Multi-Clause / Comma Truncation (IoU<0.5) | 143 | **18.15%** | 143 | 143 |
| **`E4`** | Multi-Triplet Pairing Mismatch | 9 | **1.14%** | 9 | 9 |
| **`E5`** | Polarity Confusion (NEG/NEU/POS) | 31 | **3.93%** | 31 | 31 |
| **`E6`** | Empty-Sentence Hallucination / Missed | 73 | **9.26%** | 21 | 52 |

Một sự kiện có thể gồm cả bộ ba bị bỏ sót (FN) và bộ ba dự đoán sai (FP). Tỷ lệ tính theo tổng số sự kiện, không cộng FN với FP.

## Hình 2 · F1 theo độ dài cụm từ mô tả và dấu phẩy
![Hình 2](<bartpho_syllable.reference.fig2.png>)

| Độ dài (token) | Gold | Pred | Strict F1 (%) | IoU ≥ 0.50 F1 (%) |
| :-: | :---: | :---: | :---: | :---: |
| `1-2` | 373 | 437 | 45.68 | 57.73 |
| `3-4` | 299 | 293 | 42.91 | 61.99 |
| `5-7` | 232 | 176 | 27.94 | 47.66 |
| `8+` | 55 | 37 | 17.39 | 41.56 |

## Bảng 8a · Kết quả theo dấu phẩy, nguồn đăng và tiền tố
| Slice | Sentences | Strict F1 (%) | IoU ≥ 0.50 F1 (%) | NEG F1 | NEU F1 | POS F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `sentence_no_comma` | 142 | 42.66 | 58.04 | 46.43 | 31.82 | 22.22 |
| `sentence_has_comma` | 546 | 39.11 | 55.69 | 42.53 | 31.37 | 18.05 |
| `news` | 316 | 41.27 | 59.43 | 44.73 | 28.92 | 22.22 |
| `social` | 372 | 38.33 | 53.32 | 41.73 | 32.73 | 15.19 |
| `prefix_doc_fallback` | 203 | 38.22 | 53.78 | 41.69 | 22.64 | 28.57 |
| `non_prefix_organic` | 485 | 40.08 | 56.75 | 43.55 | 33.85 | 14.68 |

Mỗi cách chia (dấu phẩy, nguồn đăng, tiền tố) xét lại cùng tập câu. Không cộng số câu giữa các cách chia. Tiền tố là phần văn bản được thêm vào đầu câu.

## Bảng 8b · Ma trận cảm xúc (đúng đối tượng, IoU cụm mô tả ≥ 0,5)
| Gold \ Pred | NEG | NEU | POS |
| :--- | :---: | :---: | :---: |
| **`NEG`** | 407 | 1 | 2 |
| **`NEU`** | 5 | 51 | 11 |
| **`POS`** | 1 | 11 | 20 |

Tổng cộng 509 cặp. Hàng là nhãn chuẩn, cột là nhãn dự đoán. Mỗi cặp chỉ được tính một lần.

## Bảng 8c · Ví dụ theo từng nhóm lỗi

### `E1` — Aspect Boundary / Missing / Spurious
- **Dòng `5`** (`aspect_boundary_drift`): `Ông Trần Văn Hoàng ( ngụ phường Tân Thuận ) cho biết , đường Trần Xuân Soạn thường xuyên xảy ra tình trạng ngập khi triều cường dâng cao .`
  - Gold: `(Trần Xuân Soạn | ngập | NEG)` | Pred: `(đường Trần Xuân Soạn | ngập | NEG)`
- **Dòng `10`** (`missed_aspect_or_triplet_fn`): `Công trình có tổng mức đầu tư gần 7_800 tỷ đồng từ nguồn vốn ngân sách thành phố , giúp giải quyết tình trạng ô nhiễm , sạt lở và chống ngập triệt để cho khu vực phía Nam .`
  - Gold: `(Công trình | chống ngập triệt để | POS)` | Pred: `None`

### `E2` — Opinion Boundary Drift (Near-Miss IoU>=0.5)
- **Dòng `2`** (`opinion_boundary_near_miss`): `Tại TP. Hồ Chí Minh , Có thời điểm , nước dâng ngập mặt đường khoảng 20 - 30cm , khiến việc chạy xe gặp nhiều khó khăn .`
  - Gold: `(TP. Hồ Chí Minh | nước dâng ngập mặt đường khoảng 20 - 30cm | NEG)` | Pred: `(TP. Hồ Chí Minh | ngập mặt đường khoảng 20 - 30cm | NEG)`
- **Dòng `11`** (`opinion_boundary_near_miss`): `Mục tiêu lớn nhất của dự án là tiêu thoát nước và giảm ngập trực tiếp cho lưu vực rộng khoảng 470ha .`
  - Gold: `(dự án | tiêu thoát nước và giảm ngập trực tiếp | POS)` | Pred: `(dự án | giảm ngập trực tiếp | POS)`

### `E3` — Multi-Clause / Comma Truncation (IoU<0.5)
- **Dòng `4`** (`comma_clause_severe_drift`): `Tại TP. Hồ Chí Minh , Chiều cuối tuần , nhiều người đi chơi , mua sắm hoặc ghé các hàng quán ven đường cũng phải chật vật qua những đoạn ngập nước .`
  - Gold: `(TP. Hồ Chí Minh | chật vật qua những đoạn ngập nước | NEG)` | Pred: `(TP. Hồ Chí Minh | ngập nước | NEG)`
- **Dòng `6`** (`comma_clause_wrong_opinion`): `Cứ đến đợt triều cường ở TPHCM , nước lại dâng lên , nhất là vào lúc triều đạt đỉnh .`
  - Gold: `(triều cường ở TPHCM | đạt đỉnh | NEU)` | Pred: `(triều cường ở TPHCM | nước lại dâng lên | NEG)`

### `E4` — Multi-Triplet Pairing Mismatch
- **Dòng `82`** (`wrong_ao_pairing`): `Tại khu vực Thanh Đa , phường Bình Quới , nước từ sông Sài Gòn tràn qua đê chắn , ồ ạt đổ vào khu dân cư , biến toàn tuyến đường thành sông .`
  - Gold: `(Thanh Đa | đường thành sông | NEG)` | Pred: `(Thanh Đa | tràn qua đê chắn | NEG)`
- **Dòng `122`** (`wrong_ao_pairing`): `Giao lộ Huỳnh Tấn Phát - Phú Thuận ngập rất sâu , CSGT trạm Đa Phước điều tiết giao thông và hỗ trợ người dân .`
  - Gold: `(Huỳnh Tấn Phát | điều tiết giao thông và hỗ trợ người dân | POS)` | Pred: `(Phú Thuận | điều tiết giao thông và hỗ trợ người dân | POS)`

### `E5` — Polarity Confusion (NEG/NEU/POS)
- **Dòng `15`** (`near_o_wrong_pol`): `Tại TP. Hồ Chí Minh , Nhìn phát bik ngay ở đâu ngập mưa liền`
  - Gold: `(TP. Hồ Chí Minh | ngập mưa | NEU)` | Pred: `(TP. Hồ Chí Minh | ngập | NEG)`
- **Dòng `64`** (`exact_ao_wrong_pol`): `Mưa lớn cộng triều cường , Khu Nam ngập triền miên . Vậy có cách nào chống ngập không ? 🌧 ️ Dự án chống ngập 10 . 000 tỷ đồng với 6 cống ngăn triều : Bến Nghé , Tân Thuận , Phú Xuân , Mương Chuối , Cây Khô , Phú Định , v`
  - Gold: `(Bến Nghé | chống ngập | POS)` | Pred: `(Bến Nghé | chống ngập | NEU)`

### `E6` — Empty-Sentence Hallucination / Missed
- **Dòng `18`** (`empty_hallucination_fp`): `Tại TP. Hồ Chí Minh , Mưa gió mất điện trọ không có nước để tắm và cái kết , ngập lụt chill chill , Shop ngập rồi bà con ôiiii khổ lắm`
  - Gold: `None` | Pred: `(TP. Hồ Chí Minh | ngập | NEG)`
- **Dòng `40`** (`empty_missed_fn`): `Người dân TPHCM và khu vực Nam Bộ cần chủ động ứng phó trước nguy cơ ngập úng tại các vùng trũng thấp .`
  - Gold: `(TPHCM | chủ động ứng phó trước nguy cơ ngập úng | NEU)` | Pred: `None`
