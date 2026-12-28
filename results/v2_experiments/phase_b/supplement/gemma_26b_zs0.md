# Phân tích lỗi trích xuất bộ ba ASTE — `gemma_26b_zs0_test_pred.txt`

Trong **688 câu**, có **959 bộ ba chuẩn** và **969 bộ ba dự đoán**. Mỗi bộ ba gồm đối tượng, cụm từ mô tả và nhãn cảm xúc.

Khớp chính xác yêu cầu cả ba thành phần đều đúng (204 bộ). Khi chấp nhận mức giao trên hợp (IoU) từ 0,5 cho từng cụm và vẫn yêu cầu đúng nhãn, có 371 bộ khớp.

## Kết quả chung (khoảng tin cậy 95%, 10,000 lần lấy mẫu Bootstrap, seed 42)
| Metric | Precision (%) | Recall (%) | **F1 (%)** | 95% Bootstrap CI |
| :--- | :---: | :---: | :---: | :---: |
| **Triplet Strict** | 21.05 | 21.27 | **21.16** | [17.99, 24.48] |
| **Triplet IoU ≥ 0.50** | 38.29 | 38.69 | **38.49** | [34.81, 42.11] |
| Aspect Strict | 59.47 | 66.34 | 62.71 | [59.06, 66.42] |
| Opinion Strict | 33.08 | 32.88 | 32.98 | [29.73, 36.32] |
| Empty-Sentence (`[]`) | 64.29 | 44.26 | 52.43 | — |
| Polarity `NEG` (Strict) | 23.84 | 25.62 | 24.70 | [20.99, 28.47] |
| Polarity `NEU` (Strict) | 6.98 | 4.55 | 5.50 | [1.00, 10.87] |
| Polarity `POS` (Strict) | 4.62 | 4.55 | 4.58 | [0.00, 10.26] |
| **Macro Polarity F1** | — | — | **11.59** | — |

## Bảng 7 · Phân nhóm lỗi `E1–E6` (Tổng số sự kiện = `978`, `FN=755`, `FP=765`)
| Code | Error Category | Events | Share (%) | FN | FP |
| :-: | :--- | :---: | :---: | :---: | :---: |
| **`E1`** | Aspect Boundary / Missing / Spurious | 550 | **56.24%** | 374 | 359 |
| **`E2`** | Opinion Boundary Drift (Near-Miss IoU>=0.5) | 105 | **10.74%** | 105 | 105 |
| **`E3`** | Multi-Clause / Comma Truncation (IoU<0.5) | 223 | **22.80%** | 223 | 223 |
| **`E4`** | Multi-Triplet Pairing Mismatch | 0 | **0.00%** | 0 | 0 |
| **`E5`** | Polarity Confusion (NEG/NEU/POS) | 31 | **3.17%** | 31 | 31 |
| **`E6`** | Empty-Sentence Hallucination / Missed | 69 | **7.06%** | 22 | 47 |

Một sự kiện có thể gồm cả bộ ba bị bỏ sót (FN) và bộ ba dự đoán sai (FP). Tỷ lệ tính theo tổng số sự kiện, không cộng FN với FP.

## Hình 2 · F1 theo độ dài cụm từ mô tả và dấu phẩy
![Hình 2](<gemma_26b_zs0.fig2.png>)

| Độ dài (token) | Gold | Pred | Strict F1 (%) | IoU ≥ 0.50 F1 (%) |
| :-: | :---: | :---: | :---: | :---: |
| `1-2` | 373 | 188 | 31.02 | 43.17 |
| `3-4` | 299 | 229 | 21.97 | 40.71 |
| `5-7` | 232 | 241 | 20.72 | 46.93 |
| `8+` | 55 | 311 | 5.46 | 21.35 |

## Bảng 8a · Kết quả theo dấu phẩy, nguồn đăng và tiền tố
| Slice | Sentences | Strict F1 (%) | IoU ≥ 0.50 F1 (%) | NEG F1 | NEU F1 | POS F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `sentence_no_comma` | 142 | 32.06 | 52.26 | 36.05 | 15.38 | 13.33 |
| `sentence_has_comma` | 546 | 19.26 | 36.08 | 22.73 | 3.35 | 3.45 |
| `news` | 316 | 18.44 | 35.71 | 20.90 | 3.28 | 3.39 |
| `social` | 372 | 23.34 | 40.71 | 28.03 | 6.37 | 5.56 |
| `prefix_doc_fallback` | 203 | 14.62 | 29.25 | 16.33 | 4.76 | 6.45 |
| `non_prefix_organic` | 485 | 23.24 | 41.42 | 27.46 | 5.68 | 4.00 |

Mỗi cách chia (dấu phẩy, nguồn đăng, tiền tố) xét lại cùng tập câu. Không cộng số câu giữa các cách chia. Tiền tố là phần văn bản được thêm vào đầu câu.

## Bảng 8b · Ma trận cảm xúc (đúng đối tượng, IoU cụm mô tả ≥ 0,5)
| Gold \ Pred | NEG | NEU | POS |
| :--- | :---: | :---: | :---: |
| **`NEG`** | 293 | 6 | 0 |
| **`NEU`** | 16 | 12 | 4 |
| **`POS`** | 2 | 3 | 4 |

Tổng cộng 340 cặp. Hàng là nhãn chuẩn, cột là nhãn dự đoán. Mỗi cặp chỉ được tính một lần.

## Bảng 8c · Ví dụ theo từng nhóm lỗi

### `E1` — Aspect Boundary / Missing / Spurious
- **Dòng `1`** (`missed_aspect_or_triplet_fn`): `Chiều 12 / 9 , ghi nhận của phóng viên Dân trí , nước từ kênh Tẻ dâng nhanh , tràn qua hệ thống cống , gây ngập nhiều đoạn trên đường Trần Xuân Soạn .`
  - Gold: `(kênh Tẻ | dâng nhanh | NEG)` | Pred: `None`
- **Dòng `6`** (`aspect_boundary_drift`): `Cứ đến đợt triều cường ở TPHCM , nước lại dâng lên , nhất là vào lúc triều đạt đỉnh .`
  - Gold: `(triều cường ở TPHCM | đạt đỉnh | NEU)` | Pred: `(TPHCM | nước lại dâng lên | NEG)`

### `E2` — Opinion Boundary Drift (Near-Miss IoU>=0.5)
- **Dòng `2`** (`opinion_boundary_near_miss`): `Tại TP. Hồ Chí Minh , Có thời điểm , nước dâng ngập mặt đường khoảng 20 - 30cm , khiến việc chạy xe gặp nhiều khó khăn .`
  - Gold: `(TP. Hồ Chí Minh | nước dâng ngập mặt đường khoảng 20 - 30cm | NEG)` | Pred: `(TP. Hồ Chí Minh | nước dâng ngập mặt đường khoảng 20 - 30cm , khiến việc chạy xe gặp nhiều khó khăn | NEG)`
- **Dòng `28`** (`opinion_boundary_near_miss`): `Tại TP. Hồ Chí Minh , Một số người khác tìm cách len lỏi trên vỉa hè để tìm đường thoát nhưng đành bất lực vì cảnh ngập nước .`
  - Gold: `(TP. Hồ Chí Minh | bất lực vì cảnh ngập nước | NEG)` | Pred: `(TP. Hồ Chí Minh | đành bất lực vì cảnh ngập nước | NEG)`

### `E3` — Multi-Clause / Comma Truncation (IoU<0.5)
- **Dòng `1`** (`comma_clause_severe_drift`): `Chiều 12 / 9 , ghi nhận của phóng viên Dân trí , nước từ kênh Tẻ dâng nhanh , tràn qua hệ thống cống , gây ngập nhiều đoạn trên đường Trần Xuân Soạn .`
  - Gold: `(đường Trần Xuân Soạn | ngập | NEG)` | Pred: `(đường Trần Xuân Soạn | gây ngập nhiều đoạn | NEG)`
- **Dòng `5`** (`comma_clause_severe_drift`): `Ông Trần Văn Hoàng ( ngụ phường Tân Thuận ) cho biết , đường Trần Xuân Soạn thường xuyên xảy ra tình trạng ngập khi triều cường dâng cao .`
  - Gold: `(Trần Xuân Soạn | ngập | NEG)` | Pred: `(Trần Xuân Soạn | thường xuyên xảy ra tình trạng ngập khi triều cường dâng cao | NEG)`

### `E4` — Multi-Triplet Pairing Mismatch
- *(0 errors in this bucket)*

### `E5` — Polarity Confusion (NEG/NEU/POS)
- **Dòng `14`** (`near_o_wrong_pol`): `Tại TPHCM , Hồi chiều trời mưa , có ai đi ngang khu vực trung tâm dính ngập không anh em 🥲`
  - Gold: `(TPHCM | dính ngập không | NEU)` | Pred: `(TPHCM | dính ngập không anh em 🥲 | NEG)`
- **Dòng `15`** (`near_o_wrong_pol`): `Tại TP. Hồ Chí Minh , Nhìn phát bik ngay ở đâu ngập mưa liền`
  - Gold: `(TP. Hồ Chí Minh | ngập mưa | NEU)` | Pred: `(TP. Hồ Chí Minh | ngập mưa liền | NEG)`

### `E6` — Empty-Sentence Hallucination / Missed
- **Dòng `11`** (`empty_missed_fn`): `Mục tiêu lớn nhất của dự án là tiêu thoát nước và giảm ngập trực tiếp cho lưu vực rộng khoảng 470ha .`
  - Gold: `(dự án | tiêu thoát nước và giảm ngập trực tiếp | POS)` | Pred: `None`
- **Dòng `18`** (`empty_hallucination_fp`): `Tại TP. Hồ Chí Minh , Mưa gió mất điện trọ không có nước để tắm và cái kết , ngập lụt chill chill , Shop ngập rồi bà con ôiiii khổ lắm`
  - Gold: `None` | Pred: `(TP. Hồ Chí Minh | Mưa gió mất điện trọ không có nước để tắm | NEG)`
