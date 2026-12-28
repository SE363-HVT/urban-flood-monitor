# Phân tích lỗi trích xuất bộ ba ASTE — `gemma_26b_fs5_test_pred.txt`

Trong **688 câu**, có **959 bộ ba chuẩn** và **979 bộ ba dự đoán**. Mỗi bộ ba gồm đối tượng, cụm từ mô tả và nhãn cảm xúc.

Khớp chính xác yêu cầu cả ba thành phần đều đúng (227 bộ). Khi chấp nhận mức giao trên hợp (IoU) từ 0,5 cho từng cụm và vẫn yêu cầu đúng nhãn, có 377 bộ khớp.

## Kết quả chung (khoảng tin cậy 95%, 10,000 lần lấy mẫu Bootstrap, seed 42)
| Metric | Precision (%) | Recall (%) | **F1 (%)** | 95% Bootstrap CI |
| :--- | :---: | :---: | :---: | :---: |
| **Triplet Strict** | 23.19 | 23.67 | **23.43** | [20.08, 26.86] |
| **Triplet IoU ≥ 0.50** | 38.51 | 39.31 | **38.91** | [35.13, 42.75] |
| Aspect Strict | 64.89 | 74.16 | 69.22 | [65.43, 72.88] |
| Opinion Strict | 33.55 | 32.38 | 32.95 | [29.62, 36.27] |
| Empty-Sentence (`[]`) | 54.00 | 44.26 | 48.65 | — |
| Polarity `NEG` (Strict) | 26.12 | 27.60 | 26.84 | [22.83, 30.86] |
| Polarity `NEU` (Strict) | 10.31 | 7.58 | 8.73 | [3.81, 14.29] |
| Polarity `POS` (Strict) | 8.97 | 10.61 | 9.72 | [3.33, 17.60] |
| **Macro Polarity F1** | — | — | **15.10** | — |

## Bảng 7 · Phân nhóm lỗi `E1–E6` (Tổng số sự kiện = `973`, `FN=732`, `FP=752`)
| Code | Error Category | Events | Share (%) | FN | FP |
| :-: | :--- | :---: | :---: | :---: | :---: |
| **`E1`** | Aspect Boundary / Missing / Spurious | 492 | **50.57%** | 303 | 308 |
| **`E2`** | Opinion Boundary Drift (Near-Miss IoU>=0.5) | 105 | **10.79%** | 105 | 105 |
| **`E3`** | Multi-Clause / Comma Truncation (IoU<0.5) | 249 | **25.59%** | 249 | 249 |
| **`E4`** | Multi-Triplet Pairing Mismatch | 1 | **0.10%** | 1 | 1 |
| **`E5`** | Polarity Confusion (NEG/NEU/POS) | 37 | **3.80%** | 37 | 37 |
| **`E6`** | Empty-Sentence Hallucination / Missed | 89 | **9.15%** | 37 | 52 |

Một sự kiện có thể gồm cả bộ ba bị bỏ sót (FN) và bộ ba dự đoán sai (FP). Tỷ lệ tính theo tổng số sự kiện, không cộng FN với FP.

## Hình 2 · F1 theo độ dài cụm từ mô tả và dấu phẩy
![Hình 2](<gemma_26b_fs5.fig2.png>)

| Độ dài (token) | Gold | Pred | Strict F1 (%) | IoU ≥ 0.50 F1 (%) |
| :-: | :---: | :---: | :---: | :---: |
| `1-2` | 373 | 182 | 29.55 | 42.91 |
| `3-4` | 299 | 251 | 24.36 | 40.62 |
| `5-7` | 232 | 242 | 29.54 | 49.99 |
| `8+` | 55 | 304 | 4.46 | 19.72 |

## Bảng 8a · Kết quả theo dấu phẩy, nguồn đăng và tiền tố
| Slice | Sentences | Strict F1 (%) | IoU ≥ 0.50 F1 (%) | NEG F1 | NEU F1 | POS F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `sentence_no_comma` | 142 | 40.55 | 53.61 | 45.13 | 22.73 | 28.57 |
| `sentence_has_comma` | 546 | 20.40 | 36.31 | 23.75 | 5.41 | 6.50 |
| `news` | 316 | 21.16 | 36.98 | 22.65 | 11.76 | 13.56 |
| `social` | 372 | 25.23 | 40.45 | 30.53 | 7.45 | 7.06 |
| `prefix_doc_fallback` | 203 | 15.56 | 27.11 | 15.09 | 17.02 | 18.75 |
| `non_prefix_organic` | 485 | 25.81 | 42.47 | 30.49 | 6.59 | 7.14 |

Mỗi cách chia (dấu phẩy, nguồn đăng, tiền tố) xét lại cùng tập câu. Không cộng số câu giữa các cách chia. Tiền tố là phần văn bản được thêm vào đầu câu.

## Bảng 8b · Ma trận cảm xúc (đúng đối tượng, IoU cụm mô tả ≥ 0,5)
| Gold \ Pred | NEG | NEU | POS |
| :--- | :---: | :---: | :---: |
| **`NEG`** | 307 | 9 | 0 |
| **`NEU`** | 15 | 17 | 6 |
| **`POS`** | 3 | 4 | 8 |

Tổng cộng 369 cặp. Hàng là nhãn chuẩn, cột là nhãn dự đoán. Mỗi cặp chỉ được tính một lần.

## Bảng 8c · Ví dụ theo từng nhóm lỗi

### `E1` — Aspect Boundary / Missing / Spurious
- **Dòng `1`** (`missed_aspect_or_triplet_fn`): `Chiều 12 / 9 , ghi nhận của phóng viên Dân trí , nước từ kênh Tẻ dâng nhanh , tràn qua hệ thống cống , gây ngập nhiều đoạn trên đường Trần Xuân Soạn .`
  - Gold: `(kênh Tẻ | dâng nhanh | NEG)` | Pred: `None`
- **Dòng `5`** (`aspect_boundary_drift`): `Ông Trần Văn Hoàng ( ngụ phường Tân Thuận ) cho biết , đường Trần Xuân Soạn thường xuyên xảy ra tình trạng ngập khi triều cường dâng cao .`
  - Gold: `(Trần Xuân Soạn | ngập | NEG)` | Pred: `(đường Trần Xuân Soạn | thường xuyên xảy ra tình trạng ngập | NEG)`

### `E2` — Opinion Boundary Drift (Near-Miss IoU>=0.5)
- **Dòng `2`** (`opinion_boundary_near_miss`): `Tại TP. Hồ Chí Minh , Có thời điểm , nước dâng ngập mặt đường khoảng 20 - 30cm , khiến việc chạy xe gặp nhiều khó khăn .`
  - Gold: `(TP. Hồ Chí Minh | nước dâng ngập mặt đường khoảng 20 - 30cm | NEG)` | Pred: `(TP. Hồ Chí Minh | nước dâng ngập mặt đường khoảng 20 - 30cm , khiến việc chạy xe gặp nhiều khó khăn | NEG)`
- **Dòng `38`** (`opinion_boundary_near_miss`): `Tại TP. Hồ Chí Minh , Tuy nhiên , chiều tối 30 - 9 , trận mưa lớn và kéo dài khiến tuyến đường lại ngập sâu .`
  - Gold: `(TP. Hồ Chí Minh | lại ngập sâu | NEG)` | Pred: `(TP. Hồ Chí Minh | ngập sâu | NEG)`

### `E3` — Multi-Clause / Comma Truncation (IoU<0.5)
- **Dòng `1`** (`comma_clause_severe_drift`): `Chiều 12 / 9 , ghi nhận của phóng viên Dân trí , nước từ kênh Tẻ dâng nhanh , tràn qua hệ thống cống , gây ngập nhiều đoạn trên đường Trần Xuân Soạn .`
  - Gold: `(đường Trần Xuân Soạn | ngập | NEG)` | Pred: `(đường Trần Xuân Soạn | gây ngập nhiều đoạn | NEG)`
- **Dòng `7`** (`comma_clause_severe_drift`): `Tại TP. Hồ Chí Minh , Bà con đã quen cảnh ngập nhưng mỗi lần nước lên cao vẫn gặp nhiều bất tiện ” , ông Hoàng nói .`
  - Gold: `(TP. Hồ Chí Minh | ngập | NEG)` | Pred: `(TP. Hồ Chí Minh | quen cảnh ngập nhưng mỗi lần nước lên cao vẫn gặp nhiều bất tiện | NEG)`

### `E4` — Multi-Triplet Pairing Mismatch
- **Dòng `686`** (`wrong_ao_pairing`): `Tại TP. Hồ Chí Minh , 💦 BẢN TIN DỰ BÁO THỦY TRIỀU VÀ CẢNH BÁO NGẬP KHU VỰC HIỆP PHƯỚC 💧 Bộ môn Thủy văn giới thiệu kết quả dự báo thử nghiệm mực nước thủy triều tại trạm Nhà Bè và cảnh báo một số tuyến đường có nguy cơ n`
  - Gold: `(HIỆP PHƯỚC | CẢNH BÁO NGẬP | NEU)` | Pred: `(Hiệp Phước | CẢNH BÁO NGẬP | NEU)`

### `E5` — Polarity Confusion (NEG/NEU/POS)
- **Dòng `15`** (`near_o_wrong_pol`): `Tại TP. Hồ Chí Minh , Nhìn phát bik ngay ở đâu ngập mưa liền`
  - Gold: `(TP. Hồ Chí Minh | ngập mưa | NEU)` | Pred: `(TP. Hồ Chí Minh | ngập mưa liền | NEG)`
- **Dòng `83`** (`near_o_wrong_pol`): `Tại TP. Hồ Chí Minh , Nhiều hộ gia đình phải bỏ bữa tối để dùng ván và các vật dụng khác ngăn nước tràn vào nhà .`
  - Gold: `(TP. Hồ Chí Minh | ngăn nước tràn vào nhà | POS)` | Pred: `(TP. Hồ Chí Minh | nước tràn vào nhà | NEG)`

### `E6` — Empty-Sentence Hallucination / Missed
- **Dòng `11`** (`empty_missed_fn`): `Mục tiêu lớn nhất của dự án là tiêu thoát nước và giảm ngập trực tiếp cho lưu vực rộng khoảng 470ha .`
  - Gold: `(dự án | tiêu thoát nước và giảm ngập trực tiếp | POS)` | Pred: `None`
- **Dòng `18`** (`empty_hallucination_fp`): `Tại TP. Hồ Chí Minh , Mưa gió mất điện trọ không có nước để tắm và cái kết , ngập lụt chill chill , Shop ngập rồi bà con ôiiii khổ lắm`
  - Gold: `None` | Pred: `(TP. Hồ Chí Minh | ngập lụt chill chill | NEG)`
