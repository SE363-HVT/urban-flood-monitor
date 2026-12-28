# Phân tích lỗi trích xuất bộ ba ASTE — `ensemble_phobert_bartpho_real_only_test_pred.txt`

Trong **688 câu**, có **959 bộ ba chuẩn** và **1032 bộ ba dự đoán**. Mỗi bộ ba gồm đối tượng, cụm từ mô tả và nhãn cảm xúc.

Khớp chính xác yêu cầu cả ba thành phần đều đúng (460 bộ). Khi chấp nhận mức giao trên hợp (IoU) từ 0,5 cho từng cụm và vẫn yêu cầu đúng nhãn, có 637 bộ khớp.

## Kết quả chung (khoảng tin cậy 95%, 10,000 lần lấy mẫu Bootstrap, seed 42)
| Metric | Precision (%) | Recall (%) | **F1 (%)** | 95% Bootstrap CI |
| :--- | :---: | :---: | :---: | :---: |
| **Triplet Strict** | 44.57 | 47.97 | **46.21** | [42.11, 50.14] |
| **Triplet IoU ≥ 0.50** | 61.72 | 66.42 | **63.99** | [60.44, 67.39] |
| Aspect Strict | 82.58 | 77.14 | 79.77 | [76.18, 83.02] |
| Opinion Strict | 51.45 | 52.98 | 52.20 | [48.74, 55.37] |
| Empty-Sentence (`[]`) | 38.24 | 63.93 | 47.85 | — |
| Polarity `NEG` (Strict) | 45.23 | 52.30 | 48.51 | [43.84, 52.94] |
| Polarity `NEU` (Strict) | 39.02 | 36.36 | 37.65 | [28.43, 46.97] |
| Polarity `POS` (Strict) | 48.28 | 21.21 | 29.47 | [16.33, 42.55] |
| **Macro Polarity F1** | — | — | **38.54** | — |

## Bảng 7 · Phân nhóm lỗi `E1–E6` (Tổng số sự kiện = `743`, `FN=499`, `FP=572`)
| Code | Error Category | Events | Share (%) | FN | FP |
| :-: | :--- | :---: | :---: | :---: | :---: |
| **`E1`** | Aspect Boundary / Missing / Spurious | 356 | **47.91%** | 150 | 275 |
| **`E2`** | Opinion Boundary Drift (Near-Miss IoU>=0.5) | 126 | **16.96%** | 126 | 126 |
| **`E3`** | Multi-Clause / Comma Truncation (IoU<0.5) | 109 | **14.67%** | 109 | 109 |
| **`E4`** | Multi-Triplet Pairing Mismatch | 13 | **1.75%** | 13 | 13 |
| **`E5`** | Polarity Confusion (NEG/NEU/POS) | 11 | **1.48%** | 11 | 11 |
| **`E6`** | Empty-Sentence Hallucination / Missed | 128 | **17.23%** | 90 | 38 |

Một sự kiện có thể gồm cả bộ ba bị bỏ sót (FN) và bộ ba dự đoán sai (FP). Tỷ lệ tính theo tổng số sự kiện, không cộng FN với FP.

## Hình 2 · F1 theo độ dài cụm từ mô tả và dấu phẩy
![Hình 2](<ensemble_phobert_bartpho.fig2.png>)

| Độ dài (token) | Gold | Pred | Strict F1 (%) | IoU ≥ 0.50 F1 (%) |
| :-: | :---: | :---: | :---: | :---: |
| `1-2` | 373 | 443 | 47.55 | 60.80 |
| `3-4` | 299 | 346 | 50.85 | 71.25 |
| `5-7` | 232 | 204 | 42.20 | 62.41 |
| `8+` | 55 | 39 | 21.28 | 47.15 |

## Bảng 8a · Kết quả theo dấu phẩy, nguồn đăng và tiền tố
| Slice | Sentences | Strict F1 (%) | IoU ≥ 0.50 F1 (%) | NEG F1 | NEU F1 | POS F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `sentence_no_comma` | 142 | 53.38 | 63.35 | 59.53 | 35.71 | 20.00 |
| `sentence_has_comma` | 546 | 45.03 | 64.09 | 46.84 | 38.19 | 30.59 |
| `news` | 316 | 42.91 | 65.03 | 44.97 | 28.95 | 33.33 |
| `social` | 372 | 48.91 | 63.14 | 51.60 | 41.34 | 24.39 |
| `prefix_doc_fallback` | 203 | 41.30 | 64.78 | 42.26 | 35.71 | 38.71 |
| `non_prefix_organic` | 485 | 47.83 | 63.73 | 50.57 | 38.19 | 25.00 |

Mỗi cách chia (dấu phẩy, nguồn đăng, tiền tố) xét lại cùng tập câu. Không cộng số câu giữa các cách chia. Tiền tố là phần văn bản được thêm vào đầu câu.

## Bảng 8b · Ma trận cảm xúc (đúng đối tượng, IoU cụm mô tả ≥ 0,5)
| Gold \ Pred | NEG | NEU | POS |
| :--- | :---: | :---: | :---: |
| **`NEG`** | 510 | 4 | 1 |
| **`NEU`** | 2 | 59 | 3 |
| **`POS`** | 1 | 0 | 17 |

Tổng cộng 597 cặp. Hàng là nhãn chuẩn, cột là nhãn dự đoán. Mỗi cặp chỉ được tính một lần.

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
