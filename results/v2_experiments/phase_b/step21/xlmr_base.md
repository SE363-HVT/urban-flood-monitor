# Phân tích lỗi trích xuất bộ ba ASTE — `xlmr_base_real_only_test_pred.txt`

Trong **688 câu**, có **959 bộ ba chuẩn** và **972 bộ ba dự đoán**. Mỗi bộ ba gồm đối tượng, cụm từ mô tả và nhãn cảm xúc.

Khớp chính xác yêu cầu cả ba thành phần đều đúng (449 bộ). Khi chấp nhận mức giao trên hợp (IoU) từ 0,5 cho từng cụm và vẫn yêu cầu đúng nhãn, có 609 bộ khớp.

## Kết quả chung (khoảng tin cậy 95%, 10,000 lần lấy mẫu Bootstrap, seed 42)
| Metric | Precision (%) | Recall (%) | **F1 (%)** | 95% Bootstrap CI |
| :--- | :---: | :---: | :---: | :---: |
| **Triplet Strict** | 46.19 | 46.82 | **46.50** | [42.49, 50.49] |
| **Triplet IoU ≥ 0.50** | 62.65 | 63.50 | **63.08** | [59.29, 66.91] |
| Aspect Strict | 81.61 | 75.53 | 78.45 | [74.66, 81.89] |
| Opinion Strict | 53.78 | 51.24 | 52.48 | [49.06, 55.81] |
| Empty-Sentence (`[]`) | 38.53 | 68.85 | 49.41 | — |
| Polarity `NEG` (Strict) | 50.78 | 51.38 | 51.08 | [46.58, 55.49] |
| Polarity `NEU` (Strict) | 28.57 | 31.82 | 30.11 | [21.62, 38.94] |
| Polarity `POS` (Strict) | 29.09 | 24.24 | 26.45 | [15.38, 37.97] |
| **Macro Polarity F1** | — | — | **35.88** | — |

## Bảng 7 · Phân nhóm lỗi `E1–E6` (Tổng số sự kiện = `731`, `FN=510`, `FP=523`)
| Code | Error Category | Events | Share (%) | FN | FP |
| :-: | :--- | :---: | :---: | :---: | :---: |
| **`E1`** | Aspect Boundary / Missing / Spurious | 344 | **47.06%** | 155 | 256 |
| **`E2`** | Opinion Boundary Drift (Near-Miss IoU>=0.5) | 115 | **15.73%** | 115 | 115 |
| **`E3`** | Multi-Clause / Comma Truncation (IoU<0.5) | 92 | **12.59%** | 92 | 92 |
| **`E4`** | Multi-Triplet Pairing Mismatch | 13 | **1.78%** | 9 | 13 |
| **`E5`** | Polarity Confusion (NEG/NEU/POS) | 19 | **2.60%** | 19 | 19 |
| **`E6`** | Empty-Sentence Hallucination / Missed | 148 | **20.25%** | 120 | 28 |

Một sự kiện có thể gồm cả bộ ba bị bỏ sót (FN) và bộ ba dự đoán sai (FP). Tỷ lệ tính theo tổng số sự kiện, không cộng FN với FP.

## Hình 2 · F1 theo độ dài cụm từ mô tả và dấu phẩy
![Hình 2](<xlmr_base.fig2.png>)

| Độ dài (token) | Gold | Pred | Strict F1 (%) | IoU ≥ 0.50 F1 (%) |
| :-: | :---: | :---: | :---: | :---: |
| `1-2` | 373 | 426 | 52.07 | 63.37 |
| `3-4` | 299 | 324 | 46.87 | 67.44 |
| `5-7` | 232 | 175 | 37.84 | 59.00 |
| `8+` | 55 | 47 | 35.29 | 51.57 |

## Bảng 8a · Kết quả theo dấu phẩy, nguồn đăng và tiền tố
| Slice | Sentences | Strict F1 (%) | IoU ≥ 0.50 F1 (%) | NEG F1 | NEU F1 | POS F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `sentence_no_comma` | 142 | 51.77 | 63.83 | 59.62 | 30.51 | 26.67 |
| `sentence_has_comma` | 546 | 45.60 | 62.95 | 49.74 | 30.00 | 26.42 |
| `news` | 316 | 46.53 | 67.24 | 49.93 | 24.66 | 33.90 |
| `social` | 372 | 46.49 | 60.00 | 52.02 | 32.04 | 19.35 |
| `prefix_doc_fallback` | 203 | 44.92 | 63.50 | 48.40 | 30.51 | 28.57 |
| `non_prefix_organic` | 485 | 47.00 | 62.94 | 51.95 | 30.00 | 25.81 |

Mỗi cách chia (dấu phẩy, nguồn đăng, tiền tố) xét lại cùng tập câu. Không cộng số câu giữa các cách chia. Tiền tố là phần văn bản được thêm vào đầu câu.

## Bảng 8b · Ma trận cảm xúc (đúng đối tượng, IoU cụm mô tả ≥ 0,5)
| Gold \ Pred | NEG | NEU | POS |
| :--- | :---: | :---: | :---: |
| **`NEG`** | 485 | 5 | 1 |
| **`NEU`** | 4 | 58 | 4 |
| **`POS`** | 4 | 1 | 21 |

Tổng cộng 583 cặp. Hàng là nhãn chuẩn, cột là nhãn dự đoán. Mỗi cặp chỉ được tính một lần.

## Bảng 8c · Ví dụ theo từng nhóm lỗi

### `E1` — Aspect Boundary / Missing / Spurious
- **Dòng `1`** (`missed_aspect_or_triplet_fn`): `Chiều 12 / 9 , ghi nhận của phóng viên Dân trí , nước từ kênh Tẻ dâng nhanh , tràn qua hệ thống cống , gây ngập nhiều đoạn trên đường Trần Xuân Soạn .`
  - Gold: `(kênh Tẻ | dâng nhanh | NEG)` | Pred: `None`
- **Dòng `5`** (`aspect_boundary_drift`): `Ông Trần Văn Hoàng ( ngụ phường Tân Thuận ) cho biết , đường Trần Xuân Soạn thường xuyên xảy ra tình trạng ngập khi triều cường dâng cao .`
  - Gold: `(Trần Xuân Soạn | ngập | NEG)` | Pred: `(đường Trần Xuân Soạn | thường xuyên xảy ra tình trạng ngập | NEG)`

### `E2` — Opinion Boundary Drift (Near-Miss IoU>=0.5)
- **Dòng `14`** (`opinion_boundary_near_miss`): `Tại TPHCM , Hồi chiều trời mưa , có ai đi ngang khu vực trung tâm dính ngập không anh em 🥲`
  - Gold: `(TPHCM | dính ngập không | NEU)` | Pred: `(TPHCM | dính ngập | NEU)`
- **Dòng `26`** (`opinion_boundary_near_miss`): `Tại TP. Hồ Chí Minh , Ngay sau đó , các phương tiện khi đến đây không dám di chuyển vì nước ngập và bắt đầu ùn ứ kéo dài .`
  - Gold: `(TP. Hồ Chí Minh | ngập | NEG)` | Pred: `(TP. Hồ Chí Minh | nước ngập | NEG)`

### `E3` — Multi-Clause / Comma Truncation (IoU<0.5)
- **Dòng `4`** (`comma_clause_severe_drift`): `Tại TP. Hồ Chí Minh , Chiều cuối tuần , nhiều người đi chơi , mua sắm hoặc ghé các hàng quán ven đường cũng phải chật vật qua những đoạn ngập nước .`
  - Gold: `(TP. Hồ Chí Minh | chật vật qua những đoạn ngập nước | NEG)` | Pred: `(TP. Hồ Chí Minh | ngập nước | NEG)`
- **Dòng `6`** (`comma_clause_wrong_opinion`): `Cứ đến đợt triều cường ở TPHCM , nước lại dâng lên , nhất là vào lúc triều đạt đỉnh .`
  - Gold: `(triều cường ở TPHCM | đạt đỉnh | NEU)` | Pred: `(triều cường ở TPHCM | nước lại dâng lên | NEG)`

### `E4` — Multi-Triplet Pairing Mismatch
- **Dòng `122`** (`wrong_ao_pairing_fp`): `Giao lộ Huỳnh Tấn Phát - Phú Thuận ngập rất sâu , CSGT trạm Đa Phước điều tiết giao thông và hỗ trợ người dân .`
  - Gold: `None` | Pred: `(Phú Thuận | điều tiết giao thông và hỗ trợ người dân | POS)`
- **Dòng `322`** (`wrong_ao_pairing_fp`): `TP HCM SAU MỖI TRẬN MƯA LỚN : 159 ĐIỂM NGẬP VÀ MỘT BÀI TOÁN CHƯA THỂ GIẢI QUYẾT DỨT ĐIỂM Những trận mưa lớn cuối tháng 9 , đầu tháng 10 tiếp tục cho thấy áp lực ngập nước tại TP HCM . Riêng ngày 30 / 9 , đường Phan Huy Í`
  - Gold: `None` | Pred: `(đường Phan Huy Ích | CHƯA THỂ GIẢI QUYẾT DỨT ĐIỂM | NEG)`

### `E5` — Polarity Confusion (NEG/NEU/POS)
- **Dòng `15`** (`near_o_wrong_pol`): `Tại TP. Hồ Chí Minh , Nhìn phát bik ngay ở đâu ngập mưa liền`
  - Gold: `(TP. Hồ Chí Minh | ngập mưa | NEU)` | Pred: `(TP. Hồ Chí Minh | ngập mưa liền | NEG)`
- **Dòng `44`** (`exact_ao_wrong_pol`): `Nhiều người dân dọc đường Trần Xuân Soạn mong đường sớm được nâng cấp , hệ thống chống ngập sớm vận hành đồng bộ để không còn bị ngập mỗi khi triều cường lên .`
  - Gold: `(đường Trần Xuân Soạn | không còn bị ngập | POS)` | Pred: `(đường Trần Xuân Soạn | không còn bị ngập | NEU)`

### `E6` — Empty-Sentence Hallucination / Missed
- **Dòng `10`** (`empty_missed_fn`): `Công trình có tổng mức đầu tư gần 7_800 tỷ đồng từ nguồn vốn ngân sách thành phố , giúp giải quyết tình trạng ô nhiễm , sạt lở và chống ngập triệt để cho khu vực phía Nam .`
  - Gold: `(Công trình | chống ngập triệt để | POS)` | Pred: `None`
- **Dòng `11`** (`empty_missed_fn`): `Mục tiêu lớn nhất của dự án là tiêu thoát nước và giảm ngập trực tiếp cho lưu vực rộng khoảng 470ha .`
  - Gold: `(dự án | tiêu thoát nước và giảm ngập trực tiếp | POS)` | Pred: `None`
