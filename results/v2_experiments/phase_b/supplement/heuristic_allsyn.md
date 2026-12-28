# Phân tích lỗi trích xuất bộ ba ASTE — `heuristic_allsyn_test_pred.txt`

Trong **688 câu**, có **959 bộ ba chuẩn** và **1693 bộ ba dự đoán**. Mỗi bộ ba gồm đối tượng, cụm từ mô tả và nhãn cảm xúc.

Khớp chính xác yêu cầu cả ba thành phần đều đúng (249 bộ). Khi chấp nhận mức giao trên hợp (IoU) từ 0,5 cho từng cụm và vẫn yêu cầu đúng nhãn, có 406 bộ khớp.

## Kết quả chung (khoảng tin cậy 95%, 10,000 lần lấy mẫu Bootstrap, seed 42)
| Metric | Precision (%) | Recall (%) | **F1 (%)** | 95% Bootstrap CI |
| :--- | :---: | :---: | :---: | :---: |
| **Triplet Strict** | 14.71 | 25.96 | **18.78** | [16.36, 21.26] |
| **Triplet IoU ≥ 0.50** | 23.98 | 42.34 | **30.62** | [27.94, 33.42] |
| Aspect Strict | 39.58 | 82.36 | 53.47 | [50.89, 56.00] |
| Opinion Strict | 31.46 | 36.10 | 33.62 | [30.53, 36.74] |
| Empty-Sentence (`[]`) | 57.14 | 19.67 | 29.27 | — |
| Polarity `NEG` (Strict) | 14.58 | 26.81 | 18.89 | [16.28, 21.58] |
| Polarity `NEU` (Strict) | 16.56 | 20.45 | 18.31 | [11.81, 25.16] |
| Polarity `POS` (Strict) | 13.74 | 27.27 | 18.27 | [8.38, 28.71] |
| **Macro Polarity F1** | — | — | **18.49** | — |

## Bảng 7 · Phân nhóm lỗi `E1–E6` (Tổng số sự kiện = `1675`, `FN=710`, `FP=1444`)
| Code | Error Category | Events | Share (%) | FN | FP |
| :-: | :--- | :---: | :---: | :---: | :---: |
| **`E1`** | Aspect Boundary / Missing / Spurious | 1152 | **68.78%** | 283 | 935 |
| **`E2`** | Opinion Boundary Drift (Near-Miss IoU>=0.5) | 126 | **7.52%** | 126 | 126 |
| **`E3`** | Multi-Clause / Comma Truncation (IoU<0.5) | 246 | **14.69%** | 246 | 246 |
| **`E4`** | Multi-Triplet Pairing Mismatch | 11 | **0.66%** | 11 | 11 |
| **`E5`** | Polarity Confusion (NEG/NEU/POS) | 30 | **1.79%** | 30 | 30 |
| **`E6`** | Empty-Sentence Hallucination / Missed | 110 | **6.57%** | 14 | 96 |

Một sự kiện có thể gồm cả bộ ba bị bỏ sót (FN) và bộ ba dự đoán sai (FP). Tỷ lệ tính theo tổng số sự kiện, không cộng FN với FP.

## Hình 2 · F1 theo độ dài cụm từ mô tả và dấu phẩy
![Hình 2](<heuristic_allsyn.fig2.png>)

| Độ dài (token) | Gold | Pred | Strict F1 (%) | IoU ≥ 0.50 F1 (%) |
| :-: | :---: | :---: | :---: | :---: |
| `1-2` | 373 | 1045 | 21.72 | 31.53 |
| `3-4` | 299 | 507 | 18.61 | 34.75 |
| `5-7` | 232 | 115 | 8.07 | 20.26 |
| `8+` | 55 | 26 | 14.81 | 29.34 |

## Bảng 8a · Kết quả theo dấu phẩy, nguồn đăng và tiền tố
| Slice | Sentences | Strict F1 (%) | IoU ≥ 0.50 F1 (%) | NEG F1 | NEU F1 | POS F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `sentence_no_comma` | 142 | 23.06 | 37.09 | 25.47 | 22.73 | 0.00 |
| `sentence_has_comma` | 546 | 18.02 | 29.47 | 17.74 | 17.53 | 21.95 |
| `news` | 316 | 18.58 | 33.13 | 19.56 | 12.00 | 15.00 |
| `social` | 372 | 18.93 | 28.72 | 18.35 | 21.54 | 20.51 |
| `prefix_doc_fallback` | 203 | 20.93 | 32.89 | 20.44 | 17.39 | 35.29 |
| `non_prefix_organic` | 485 | 18.15 | 29.95 | 18.42 | 18.58 | 14.72 |

Mỗi cách chia (dấu phẩy, nguồn đăng, tiền tố) xét lại cùng tập câu. Không cộng số câu giữa các cách chia. Tiền tố là phần văn bản được thêm vào đầu câu.

## Bảng 8b · Ma trận cảm xúc (đúng đối tượng, IoU cụm mô tả ≥ 0,5)
| Gold \ Pred | NEG | NEU | POS |
| :--- | :---: | :---: | :---: |
| **`NEG`** | 317 | 4 | 0 |
| **`NEU`** | 13 | 37 | 9 |
| **`POS`** | 3 | 1 | 21 |

Tổng cộng 405 cặp. Hàng là nhãn chuẩn, cột là nhãn dự đoán. Mỗi cặp chỉ được tính một lần.

## Bảng 8c · Ví dụ theo từng nhóm lỗi

### `E1` — Aspect Boundary / Missing / Spurious
- **Dòng `1`** (`spurious_aspect_or_triplet_fp`): `Chiều 12 / 9 , ghi nhận của phóng viên Dân trí , nước từ kênh Tẻ dâng nhanh , tràn qua hệ thống cống , gây ngập nhiều đoạn trên đường Trần Xuân Soạn .`
  - Gold: `None` | Pred: `(12 | dâng | NEG)`
- **Dòng `2`** (`spurious_aspect_or_triplet_fp`): `Tại TP. Hồ Chí Minh , Có thời điểm , nước dâng ngập mặt đường khoảng 20 - 30cm , khiến việc chạy xe gặp nhiều khó khăn .`
  - Gold: `None` | Pred: `(nước | gặp nhiều khó khăn | NEG)`

### `E2` — Opinion Boundary Drift (Near-Miss IoU>=0.5)
- **Dòng `1`** (`opinion_boundary_near_miss`): `Chiều 12 / 9 , ghi nhận của phóng viên Dân trí , nước từ kênh Tẻ dâng nhanh , tràn qua hệ thống cống , gây ngập nhiều đoạn trên đường Trần Xuân Soạn .`
  - Gold: `(kênh Tẻ | dâng nhanh | NEG)` | Pred: `(kênh Tẻ | dâng | NEG)`
- **Dòng `2`** (`opinion_boundary_near_miss`): `Tại TP. Hồ Chí Minh , Có thời điểm , nước dâng ngập mặt đường khoảng 20 - 30cm , khiến việc chạy xe gặp nhiều khó khăn .`
  - Gold: `(TP. Hồ Chí Minh | nước dâng ngập mặt đường khoảng 20 - 30cm | NEG)` | Pred: `(TP. Hồ Chí Minh | nước dâng ngập mặt đường | NEG)`

### `E3` — Multi-Clause / Comma Truncation (IoU<0.5)
- **Dòng `1`** (`comma_clause_severe_drift`): `Chiều 12 / 9 , ghi nhận của phóng viên Dân trí , nước từ kênh Tẻ dâng nhanh , tràn qua hệ thống cống , gây ngập nhiều đoạn trên đường Trần Xuân Soạn .`
  - Gold: `(đường Trần Xuân Soạn | ngập | NEG)` | Pred: `(đường Trần Xuân Soạn | ngập nhiều đoạn | NEG)`
- **Dòng `6`** (`comma_clause_wrong_opinion`): `Cứ đến đợt triều cường ở TPHCM , nước lại dâng lên , nhất là vào lúc triều đạt đỉnh .`
  - Gold: `(triều cường ở TPHCM | đạt đỉnh | NEU)` | Pred: `(triều cường ở TPHCM | dâng | NEG)`

### `E4` — Multi-Triplet Pairing Mismatch
- **Dòng `119`** (`wrong_ao_pairing`): `Theo đó , triều cường ở TPHCM dâng cao đã khiến đường Trần Xuân Soạn ( quận 7 ) ngập sâu từ 0 , 3 đến 0 , 5m , nước từ kênh Tẻ tràn qua bờ kè đổ vào nhà dân .`
  - Gold: `(đường Trần Xuân Soạn | ngập sâu | NEG)` | Pred: `(đường Trần Xuân Soạn | dâng cao | NEG)`
- **Dòng `140`** (`wrong_ao_pairing`): `Anh Nguyễn Thanh Bằng ( 32 tuổi , ngụ Q. Thủ Đức ) đang chờ sửa xe cho biết , sáng nay sợ đi theo Điện Biên Phủ vào ngã tư Hàng Xanh kẹt xe , nên anh lưu thông qua đường Nguyễn Hữu Cảnh cho nhanh , thì gặp phải nước ngập`
  - Gold: `(Điện Biên Phủ | kẹt xe | NEG)` | Pred: `(đường Nguyễn Hữu Cảnh | kẹt xe | NEG)`

### `E5` — Polarity Confusion (NEG/NEU/POS)
- **Dòng `14`** (`near_o_wrong_pol`): `Tại TPHCM , Hồi chiều trời mưa , có ai đi ngang khu vực trung tâm dính ngập không anh em 🥲`
  - Gold: `(TPHCM | dính ngập không | NEU)` | Pred: `(TPHCM | dính ngập | NEG)`
- **Dòng `15`** (`near_o_wrong_pol`): `Tại TP. Hồ Chí Minh , Nhìn phát bik ngay ở đâu ngập mưa liền`
  - Gold: `(TP. Hồ Chí Minh | ngập mưa | NEU)` | Pred: `(TP. Hồ Chí Minh | ngập | NEG)`

### `E6` — Empty-Sentence Hallucination / Missed
- **Dòng `18`** (`empty_hallucination_fp`): `Tại TP. Hồ Chí Minh , Mưa gió mất điện trọ không có nước để tắm và cái kết , ngập lụt chill chill , Shop ngập rồi bà con ôiiii khổ lắm`
  - Gold: `None` | Pred: `(TP. Hồ Chí Minh | ngập lụt | NEG)`
- **Dòng `47`** (`empty_missed_fn`): `Theo ghi nhận , tại rạch Cầu Miễu , lực lượng phòng chống ngập lụt đã gia cố được 35m bờ bao bằng 400 bao cát và 100 cừ tràm ; đồng thời điều động xà lan , tàu cuốc đắp đất phía trong cao 0 , 5m .`
  - Gold: `(rạch Cầu Miễu | gia cố được 35m bờ bao | POS)` | Pred: `None`
