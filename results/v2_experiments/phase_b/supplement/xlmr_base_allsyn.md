# Phân tích lỗi trích xuất bộ ba ASTE — `xlmr_base_allsyn_test_pred.txt`

Trong **688 câu**, có **959 bộ ba chuẩn** và **990 bộ ba dự đoán**. Mỗi bộ ba gồm đối tượng, cụm từ mô tả và nhãn cảm xúc.

Khớp chính xác yêu cầu cả ba thành phần đều đúng (462 bộ). Khi chấp nhận mức giao trên hợp (IoU) từ 0,5 cho từng cụm và vẫn yêu cầu đúng nhãn, có 618 bộ khớp.

## Kết quả chung (khoảng tin cậy 95%, 10,000 lần lấy mẫu Bootstrap, seed 42)
| Metric | Precision (%) | Recall (%) | **F1 (%)** | 95% Bootstrap CI |
| :--- | :---: | :---: | :---: | :---: |
| **Triplet Strict** | 46.67 | 48.18 | **47.41** | [43.09, 51.76] |
| **Triplet IoU ≥ 0.50** | 62.42 | 64.44 | **63.42** | [59.48, 67.22] |
| Aspect Strict | 79.69 | 77.02 | 78.33 | [74.69, 81.65] |
| Opinion Strict | 58.03 | 54.71 | 56.32 | [52.90, 59.68] |
| Empty-Sentence (`[]`) | 41.18 | 68.85 | 51.53 | — |
| Polarity `NEG` (Strict) | 50.84 | 51.77 | 51.30 | [46.42, 55.96] |
| Polarity `NEU` (Strict) | 33.11 | 37.88 | 35.34 | [26.15, 44.77] |
| Polarity `POS` (Strict) | 28.12 | 27.27 | 27.69 | [16.67, 40.00] |
| **Macro Polarity F1** | — | — | **38.11** | — |

## Bảng 7 · Phân nhóm lỗi `E1–E6` (Tổng số sự kiện = `727`, `FN=497`, `FP=528`)
| Code | Error Category | Events | Share (%) | FN | FP |
| :-: | :--- | :---: | :---: | :---: | :---: |
| **`E1`** | Aspect Boundary / Missing / Spurious | 374 | **51.44%** | 174 | 268 |
| **`E2`** | Opinion Boundary Drift (Near-Miss IoU>=0.5) | 110 | **15.13%** | 110 | 110 |
| **`E3`** | Multi-Clause / Comma Truncation (IoU<0.5) | 89 | **12.24%** | 89 | 89 |
| **`E4`** | Multi-Triplet Pairing Mismatch | 13 | **1.79%** | 9 | 13 |
| **`E5`** | Polarity Confusion (NEG/NEU/POS) | 22 | **3.03%** | 22 | 22 |
| **`E6`** | Empty-Sentence Hallucination / Missed | 119 | **16.37%** | 93 | 26 |

Một sự kiện có thể gồm cả bộ ba bị bỏ sót (FN) và bộ ba dự đoán sai (FP). Tỷ lệ tính theo tổng số sự kiện, không cộng FN với FP.

## Hình 2 · F1 theo độ dài cụm từ mô tả và dấu phẩy
![Hình 2](<xlmr_base_allsyn.fig2.png>)

| Độ dài (token) | Gold | Pred | Strict F1 (%) | IoU ≥ 0.50 F1 (%) |
| :-: | :---: | :---: | :---: | :---: |
| `1-2` | 373 | 403 | 50.52 | 63.24 |
| `3-4` | 299 | 361 | 51.52 | 69.54 |
| `5-7` | 232 | 193 | 39.06 | 56.82 |
| `8+` | 55 | 33 | 29.55 | 52.75 |

## Bảng 8a · Kết quả theo dấu phẩy, nguồn đăng và tiền tố
| Slice | Sentences | Strict F1 (%) | IoU ≥ 0.50 F1 (%) | NEG F1 | NEU F1 | POS F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `sentence_no_comma` | 142 | 49.13 | 64.36 | 54.72 | 33.33 | 35.29 |
| `sentence_has_comma` | 546 | 47.11 | 63.25 | 50.76 | 35.87 | 26.55 |
| `news` | 316 | 50.69 | 68.06 | 53.24 | 33.77 | 41.94 |
| `social` | 372 | 44.79 | 59.72 | 49.57 | 35.92 | 14.71 |
| `prefix_doc_fallback` | 203 | 47.29 | 65.51 | 49.60 | 37.93 | 35.71 |
| `non_prefix_organic` | 485 | 47.45 | 62.77 | 51.85 | 34.67 | 25.49 |

Mỗi cách chia (dấu phẩy, nguồn đăng, tiền tố) xét lại cùng tập câu. Không cộng số câu giữa các cách chia. Tiền tố là phần văn bản được thêm vào đầu câu.

## Bảng 8b · Ma trận cảm xúc (đúng đối tượng, IoU cụm mô tả ≥ 0,5)
| Gold \ Pred | NEG | NEU | POS |
| :--- | :---: | :---: | :---: |
| **`NEG`** | 481 | 7 | 1 |
| **`NEU`** | 4 | 67 | 7 |
| **`POS`** | 2 | 1 | 24 |

Tổng cộng 594 cặp. Hàng là nhãn chuẩn, cột là nhãn dự đoán. Mỗi cặp chỉ được tính một lần.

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
  - Gold: `(TP. Hồ Chí Minh | chật vật qua những đoạn ngập nước | NEG)` | Pred: `(TP. Hồ Chí Minh | chật vật | NEG)`
- **Dòng `6`** (`comma_clause_wrong_opinion`): `Cứ đến đợt triều cường ở TPHCM , nước lại dâng lên , nhất là vào lúc triều đạt đỉnh .`
  - Gold: `(triều cường ở TPHCM | đạt đỉnh | NEU)` | Pred: `(triều cường ở TPHCM | nước lại dâng lên | NEG)`

### `E4` — Multi-Triplet Pairing Mismatch
- **Dòng `119`** (`wrong_ao_pairing`): `Theo đó , triều cường ở TPHCM dâng cao đã khiến đường Trần Xuân Soạn ( quận 7 ) ngập sâu từ 0 , 3 đến 0 , 5m , nước từ kênh Tẻ tràn qua bờ kè đổ vào nhà dân .`
  - Gold: `(đường Trần Xuân Soạn | ngập sâu | NEG)` | Pred: `(đường Trần Xuân Soạn | tràn qua bờ kè đổ vào nhà dân | NEG)`
- **Dòng `122`** (`wrong_ao_pairing_fp`): `Giao lộ Huỳnh Tấn Phát - Phú Thuận ngập rất sâu , CSGT trạm Đa Phước điều tiết giao thông và hỗ trợ người dân .`
  - Gold: `None` | Pred: `(Phú Thuận | điều tiết giao thông và hỗ trợ người dân | POS)`

### `E5` — Polarity Confusion (NEG/NEU/POS)
- **Dòng `44`** (`exact_ao_wrong_pol`): `Nhiều người dân dọc đường Trần Xuân Soạn mong đường sớm được nâng cấp , hệ thống chống ngập sớm vận hành đồng bộ để không còn bị ngập mỗi khi triều cường lên .`
  - Gold: `(đường Trần Xuân Soạn | không còn bị ngập | POS)` | Pred: `(đường Trần Xuân Soạn | không còn bị ngập | NEU)`
- **Dòng `58`** (`exact_ao_wrong_pol`): `Đường Phan Huy Ích Gò Vấp . Anh em nhớ né lúc trời mưa to tránh ngập nha AE 👌 👌`
  - Gold: `(Đường Phan Huy Ích | tránh ngập | NEG)` | Pred: `(Đường Phan Huy Ích | tránh ngập | NEU)`

### `E6` — Empty-Sentence Hallucination / Missed
- **Dòng `10`** (`empty_missed_fn`): `Công trình có tổng mức đầu tư gần 7_800 tỷ đồng từ nguồn vốn ngân sách thành phố , giúp giải quyết tình trạng ô nhiễm , sạt lở và chống ngập triệt để cho khu vực phía Nam .`
  - Gold: `(Công trình | chống ngập triệt để | POS)` | Pred: `None`
- **Dòng `12`** (`empty_missed_fn`): `Đặc biệt , dự án đóng vai trò chiến lược ' chia lửa ' cùng Dự án Giải quyết ngập do triều giai đoạn 1 , giúp tăng năng lực thoát nước cho khu vực 570km² với 6 , 5 triệu dân thuộc bờ hữu sông Sài Gòn và trung tâm TPHCM .`
  - Gold: `(sông Sài Gòn | tăng năng lực thoát nước | POS)` | Pred: `None`
