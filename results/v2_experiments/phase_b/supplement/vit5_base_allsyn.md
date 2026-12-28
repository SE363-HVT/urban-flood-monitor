# Phân tích lỗi trích xuất bộ ba ASTE — `vit5_base_allsyn_test_pred.txt`

Trong **688 câu**, có **959 bộ ba chuẩn** và **943 bộ ba dự đoán**. Mỗi bộ ba gồm đối tượng, cụm từ mô tả và nhãn cảm xúc.

Khớp chính xác yêu cầu cả ba thành phần đều đúng (464 bộ). Khi chấp nhận mức giao trên hợp (IoU) từ 0,5 cho từng cụm và vẫn yêu cầu đúng nhãn, có 602 bộ khớp.

## Kết quả chung (khoảng tin cậy 95%, 10,000 lần lấy mẫu Bootstrap, seed 42)
| Metric | Precision (%) | Recall (%) | **F1 (%)** | 95% Bootstrap CI |
| :--- | :---: | :---: | :---: | :---: |
| **Triplet Strict** | 49.20 | 48.38 | **48.79** | [45.05, 52.51] |
| **Triplet IoU ≥ 0.50** | 63.84 | 62.77 | **63.30** | [59.78, 66.67] |
| Aspect Strict | 81.74 | 79.50 | 80.60 | [77.46, 83.58] |
| Opinion Strict | 57.52 | 57.44 | 57.48 | [54.10, 60.71] |
| Empty-Sentence (`[]`) | 59.68 | 60.66 | 60.16 | — |
| Polarity `NEG` (Strict) | 51.83 | 52.04 | 51.93 | [47.66, 56.14] |
| Polarity `NEU` (Strict) | 42.98 | 37.12 | 39.84 | [30.71, 48.89] |
| Polarity `POS` (Strict) | 29.23 | 28.79 | 29.01 | [17.14, 41.27] |
| **Macro Polarity F1** | — | — | **40.26** | — |

## Bảng 7 · Phân nhóm lỗi `E1–E6` (Tổng số sự kiện = `661`, `FN=495`, `FP=479`)
| Code | Error Category | Events | Share (%) | FN | FP |
| :-: | :--- | :---: | :---: | :---: | :---: |
| **`E1`** | Aspect Boundary / Missing / Spurious | 337 | **50.98%** | 206 | 190 |
| **`E2`** | Opinion Boundary Drift (Near-Miss IoU>=0.5) | 102 | **15.43%** | 102 | 102 |
| **`E3`** | Multi-Clause / Comma Truncation (IoU<0.5) | 115 | **17.40%** | 115 | 115 |
| **`E4`** | Multi-Triplet Pairing Mismatch | 15 | **2.27%** | 15 | 15 |
| **`E5`** | Polarity Confusion (NEG/NEU/POS) | 22 | **3.33%** | 22 | 22 |
| **`E6`** | Empty-Sentence Hallucination / Missed | 70 | **10.59%** | 35 | 35 |

Một sự kiện có thể gồm cả bộ ba bị bỏ sót (FN) và bộ ba dự đoán sai (FP). Tỷ lệ tính theo tổng số sự kiện, không cộng FN với FP.

## Hình 2 · F1 theo độ dài cụm từ mô tả và dấu phẩy
![Hình 2](<vit5_base_allsyn.fig2.png>)

| Độ dài (token) | Gold | Pred | Strict F1 (%) | IoU ≥ 0.50 F1 (%) |
| :-: | :---: | :---: | :---: | :---: |
| `1-2` | 373 | 380 | 54.18 | 65.07 |
| `3-4` | 299 | 307 | 49.50 | 67.81 |
| `5-7` | 232 | 196 | 45.33 | 59.63 |
| `8+` | 55 | 60 | 22.61 | 41.74 |

## Bảng 8a · Kết quả theo dấu phẩy, nguồn đăng và tiền tố
| Slice | Sentences | Strict F1 (%) | IoU ≥ 0.50 F1 (%) | NEG F1 | NEU F1 | POS F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `sentence_no_comma` | 142 | 47.52 | 61.70 | 53.70 | 28.57 | 23.53 |
| `sentence_has_comma` | 546 | 49.01 | 63.58 | 51.64 | 42.64 | 29.82 |
| `news` | 316 | 48.41 | 65.10 | 50.99 | 35.90 | 35.82 |
| `social` | 372 | 49.10 | 61.85 | 52.75 | 41.67 | 21.87 |
| `prefix_doc_fallback` | 203 | 52.40 | 66.81 | 52.69 | 53.85 | 47.06 |
| `non_prefix_organic` | 485 | 47.65 | 62.19 | 51.69 | 36.08 | 22.68 |

Mỗi cách chia (dấu phẩy, nguồn đăng, tiền tố) xét lại cùng tập câu. Không cộng số câu giữa các cách chia. Tiền tố là phần văn bản được thêm vào đầu câu.

## Bảng 8b · Ma trận cảm xúc (đúng đối tượng, IoU cụm mô tả ≥ 0,5)
| Gold \ Pred | NEG | NEU | POS |
| :--- | :---: | :---: | :---: |
| **`NEG`** | 486 | 5 | 2 |
| **`NEU`** | 6 | 57 | 6 |
| **`POS`** | 2 | 1 | 23 |

Tổng cộng 588 cặp. Hàng là nhãn chuẩn, cột là nhãn dự đoán. Mỗi cặp chỉ được tính một lần.

## Bảng 8c · Ví dụ theo từng nhóm lỗi

### `E1` — Aspect Boundary / Missing / Spurious
- **Dòng `5`** (`aspect_boundary_drift`): `Ông Trần Văn Hoàng ( ngụ phường Tân Thuận ) cho biết , đường Trần Xuân Soạn thường xuyên xảy ra tình trạng ngập khi triều cường dâng cao .`
  - Gold: `(Trần Xuân Soạn | ngập | NEG)` | Pred: `(đường Trần Xuân Soạn | thường xuyên xảy ra tình trạng ngập | NEG)`
- **Dòng `12`** (`missed_aspect_or_triplet_fn`): `Đặc biệt , dự án đóng vai trò chiến lược ' chia lửa ' cùng Dự án Giải quyết ngập do triều giai đoạn 1 , giúp tăng năng lực thoát nước cho khu vực 570km² với 6 , 5 triệu dân thuộc bờ hữu sông Sài Gòn và trung tâm TPHCM .`
  - Gold: `(sông Sài Gòn | tăng năng lực thoát nước | POS)` | Pred: `None`

### `E2` — Opinion Boundary Drift (Near-Miss IoU>=0.5)
- **Dòng `11`** (`opinion_boundary_near_miss`): `Mục tiêu lớn nhất của dự án là tiêu thoát nước và giảm ngập trực tiếp cho lưu vực rộng khoảng 470ha .`
  - Gold: `(dự án | tiêu thoát nước và giảm ngập trực tiếp | POS)` | Pred: `(dự án | giảm ngập trực tiếp | POS)`
- **Dòng `14`** (`opinion_boundary_near_miss`): `Tại TPHCM , Hồi chiều trời mưa , có ai đi ngang khu vực trung tâm dính ngập không anh em 🥲`
  - Gold: `(TPHCM | dính ngập không | NEU)` | Pred: `(TPHCM | dính ngập không anh em | NEU)`

### `E3` — Multi-Clause / Comma Truncation (IoU<0.5)
- **Dòng `1`** (`comma_clause_severe_drift`): `Chiều 12 / 9 , ghi nhận của phóng viên Dân trí , nước từ kênh Tẻ dâng nhanh , tràn qua hệ thống cống , gây ngập nhiều đoạn trên đường Trần Xuân Soạn .`
  - Gold: `(đường Trần Xuân Soạn | ngập | NEG)` | Pred: `(đường Trần Xuân Soạn | ngập nhiều đoạn | NEG)`
- **Dòng `6`** (`comma_clause_wrong_opinion`): `Cứ đến đợt triều cường ở TPHCM , nước lại dâng lên , nhất là vào lúc triều đạt đỉnh .`
  - Gold: `(triều cường ở TPHCM | đạt đỉnh | NEU)` | Pred: `(triều cường ở TPHCM | nước lại dâng lên | NEG)`

### `E4` — Multi-Triplet Pairing Mismatch
- **Dòng `61`** (`wrong_ao_pairing`): `Sài Gòn mùng 1 tháng 10 thất thủ : Mưa ngập , kẹt xe và cái kết bất ngờ khi chọn phương tiện giao thông văn minh là tàu Metro . Mưa lớn kết hợp triều cường TPHCM . Giữa lúc đường bộ chôn chân chịu trận ngập lụt khốc liệt`
  - Gold: `(Sài Gòn | thất thủ | NEG)` | Pred: `(Sài Gòn | ngập sâu cả tuần | NEG)`
- **Dòng `64`** (`wrong_ao_pairing`): `Mưa lớn cộng triều cường , Khu Nam ngập triền miên . Vậy có cách nào chống ngập không ? 🌧 ️ Dự án chống ngập 10 . 000 tỷ đồng với 6 cống ngăn triều : Bến Nghé , Tân Thuận , Phú Xuân , Mương Chuối , Cây Khô , Phú Định , v`
  - Gold: `(Tân Thuận | chống ngập | POS)` | Pred: `(Tân Thuận | ngập triền miên | NEG)`

### `E5` — Polarity Confusion (NEG/NEU/POS)
- **Dòng `15`** (`near_o_wrong_pol`): `Tại TP. Hồ Chí Minh , Nhìn phát bik ngay ở đâu ngập mưa liền`
  - Gold: `(TP. Hồ Chí Minh | ngập mưa | NEU)` | Pred: `(TP. Hồ Chí Minh | ngập | NEG)`
- **Dòng `46`** (`exact_ao_wrong_pol`): `Tại TPHCM , Trong 4 ngày cao điểm ( từ 25 đến 28 - 9 ) , phường đã huy động 47 lượt dân quân và 67 lượt người dân tham gia phòng chống ngập úng , triều cường ; duy trì 2 xà lan và 2 tàu cuốc để ứng trực , xử lý các sự cố`
  - Gold: `(TPHCM | phòng chống ngập úng | POS)` | Pred: `(TPHCM | phòng chống ngập úng | NEU)`

### `E6` — Empty-Sentence Hallucination / Missed
- **Dòng `9`** (`empty_missed_fn`): `Từ 11 – 13 / 9 , TP. HCM và nhiều tỉnh Nam Bộ tiếp tục có mưa to đến rất to , tập trung chủ yếu vào chiều tối . Đáng chú ý , đợt mưa trùng kỳ triều cường , làm tăng nguy cơ ngập tại các khu vực trũng thấp . Người dân nên`
  - Gold: `(TP. HCM | tăng nguy cơ ngập | NEU)` | Pred: `None`
- **Dòng `10`** (`empty_missed_fn`): `Công trình có tổng mức đầu tư gần 7_800 tỷ đồng từ nguồn vốn ngân sách thành phố , giúp giải quyết tình trạng ô nhiễm , sạt lở và chống ngập triệt để cho khu vực phía Nam .`
  - Gold: `(Công trình | chống ngập triệt để | POS)` | Pred: `None`
