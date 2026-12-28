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
![Hình 2](<phobert_base_v2.fig2.png>)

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
