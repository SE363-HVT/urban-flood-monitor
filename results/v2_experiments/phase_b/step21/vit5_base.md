# Phân tích lỗi trích xuất bộ ba ASTE — `vit5_base_real_only_test_pred.txt`

Trong **688 câu**, có **959 bộ ba chuẩn** và **890 bộ ba dự đoán**. Mỗi bộ ba gồm đối tượng, cụm từ mô tả và nhãn cảm xúc.

Khớp chính xác yêu cầu cả ba thành phần đều đúng (418 bộ). Khi chấp nhận mức giao trên hợp (IoU) từ 0,5 cho từng cụm và vẫn yêu cầu đúng nhãn, có 582 bộ khớp.

## Kết quả chung (khoảng tin cậy 95%, 10,000 lần lấy mẫu Bootstrap, seed 42)
| Metric | Precision (%) | Recall (%) | **F1 (%)** | 95% Bootstrap CI |
| :--- | :---: | :---: | :---: | :---: |
| **Triplet Strict** | 46.97 | 43.59 | **45.21** | [41.55, 48.78] |
| **Triplet IoU ≥ 0.50** | 65.39 | 60.69 | **62.95** | [59.58, 66.27] |
| Aspect Strict | 79.52 | 74.29 | 76.81 | [73.32, 80.08] |
| Opinion Strict | 56.89 | 55.33 | 56.10 | [52.77, 59.43] |
| Empty-Sentence (`[]`) | 66.67 | 65.57 | 66.12 | — |
| Polarity `NEG` (Strict) | 50.00 | 46.78 | 48.34 | [44.07, 52.38] |
| Polarity `NEU` (Strict) | 37.30 | 35.61 | 36.43 | [27.61, 45.39] |
| Polarity `POS` (Strict) | 28.85 | 22.73 | 25.42 | [14.81, 36.36] |
| **Macro Polarity F1** | — | — | **36.73** | — |

## Bảng 7 · Phân nhóm lỗi `E1–E6` (Tổng số sự kiện = `674`, `FN=541`, `FP=472`)
| Code | Error Category | Events | Share (%) | FN | FP |
| :-: | :--- | :---: | :---: | :---: | :---: |
| **`E1`** | Aspect Boundary / Missing / Spurious | 352 | **52.23%** | 252 | 185 |
| **`E2`** | Opinion Boundary Drift (Near-Miss IoU>=0.5) | 104 | **15.43%** | 104 | 104 |
| **`E3`** | Multi-Clause / Comma Truncation (IoU<0.5) | 115 | **17.06%** | 115 | 115 |
| **`E4`** | Multi-Triplet Pairing Mismatch | 9 | **1.34%** | 9 | 9 |
| **`E5`** | Polarity Confusion (NEG/NEU/POS) | 26 | **3.86%** | 26 | 26 |
| **`E6`** | Empty-Sentence Hallucination / Missed | 68 | **10.09%** | 35 | 33 |

Một sự kiện có thể gồm cả bộ ba bị bỏ sót (FN) và bộ ba dự đoán sai (FP). Tỷ lệ tính theo tổng số sự kiện, không cộng FN với FP.

## Hình 2 · F1 theo độ dài cụm từ mô tả và dấu phẩy
![Hình 2](<vit5_base.fig2.png>)

| Độ dài (token) | Gold | Pred | Strict F1 (%) | IoU ≥ 0.50 F1 (%) |
| :-: | :---: | :---: | :---: | :---: |
| `1-2` | 373 | 374 | 50.33 | 65.31 |
| `3-4` | 299 | 290 | 44.82 | 65.88 |
| `5-7` | 232 | 176 | 42.16 | 59.65 |
| `8+` | 55 | 50 | 22.86 | 42.88 |

## Bảng 8a · Kết quả theo dấu phẩy, nguồn đăng và tiền tố
| Slice | Sentences | Strict F1 (%) | IoU ≥ 0.50 F1 (%) | NEG F1 | NEU F1 | POS F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `sentence_no_comma` | 142 | 49.64 | 63.31 | 54.11 | 32.14 | 53.33 |
| `sentence_has_comma` | 546 | 44.43 | 62.89 | 47.39 | 37.62 | 21.36 |
| `news` | 316 | 43.48 | 64.01 | 46.49 | 29.27 | 29.03 |
| `social` | 372 | 46.62 | 62.10 | 49.94 | 39.77 | 21.43 |
| `prefix_doc_fallback` | 203 | 47.58 | 66.08 | 50.41 | 39.29 | 30.30 |
| `non_prefix_organic` | 485 | 44.44 | 61.94 | 47.65 | 35.64 | 23.53 |

Mỗi cách chia (dấu phẩy, nguồn đăng, tiền tố) xét lại cùng tập câu. Không cộng số câu giữa các cách chia. Tiền tố là phần văn bản được thêm vào đầu câu.

## Bảng 8b · Ma trận cảm xúc (đúng đối tượng, IoU cụm mô tả ≥ 0,5)
| Gold \ Pred | NEG | NEU | POS |
| :--- | :---: | :---: | :---: |
| **`NEG`** | 444 | 15 | 1 |
| **`NEU`** | 5 | 57 | 2 |
| **`POS`** | 1 | 2 | 21 |

Tổng cộng 548 cặp. Hàng là nhãn chuẩn, cột là nhãn dự đoán. Mỗi cặp chỉ được tính một lần.

## Bảng 8c · Ví dụ theo từng nhóm lỗi

### `E1` — Aspect Boundary / Missing / Spurious
- **Dòng `5`** (`aspect_boundary_drift`): `Ông Trần Văn Hoàng ( ngụ phường Tân Thuận ) cho biết , đường Trần Xuân Soạn thường xuyên xảy ra tình trạng ngập khi triều cường dâng cao .`
  - Gold: `(Trần Xuân Soạn | ngập | NEG)` | Pred: `(đường Trần Xuân Soạn | ngập | NEG)`
- **Dòng `12`** (`missed_aspect_or_triplet_fn`): `Đặc biệt , dự án đóng vai trò chiến lược ' chia lửa ' cùng Dự án Giải quyết ngập do triều giai đoạn 1 , giúp tăng năng lực thoát nước cho khu vực 570km² với 6 , 5 triệu dân thuộc bờ hữu sông Sài Gòn và trung tâm TPHCM .`
  - Gold: `(sông Sài Gòn | tăng năng lực thoát nước | POS)` | Pred: `None`

### `E2` — Opinion Boundary Drift (Near-Miss IoU>=0.5)
- **Dòng `27`** (`opinion_boundary_near_miss`): `Tại TP. Hồ Chí Minh , Nhiều người đành dừng xe lại không dám di chuyển do nước ngập làm tình trạng giao thông tại giao lộ này gần như tê liệt hoàn toàn .`
  - Gold: `(TP. Hồ Chí Minh | gần như tê liệt hoàn toàn | NEG)` | Pred: `(TP. Hồ Chí Minh | tê liệt hoàn toàn | NEG)`
- **Dòng `29`** (`opinion_boundary_near_miss`): `Tại TP. Hồ Chí Minh , Đến hơn 18 giờ 30 , tình trạng ngập đã giảm đáng kể nên việc lưu thông của các phương tiện mới được cải thiện phần nào .`
  - Gold: `(TP. Hồ Chí Minh | tình trạng ngập đã giảm đáng kể | POS)` | Pred: `(TP. Hồ Chí Minh | ngập đã giảm đáng kể | POS)`

### `E3` — Multi-Clause / Comma Truncation (IoU<0.5)
- **Dòng `2`** (`comma_clause_severe_drift`): `Tại TP. Hồ Chí Minh , Có thời điểm , nước dâng ngập mặt đường khoảng 20 - 30cm , khiến việc chạy xe gặp nhiều khó khăn .`
  - Gold: `(TP. Hồ Chí Minh | nước dâng ngập mặt đường khoảng 20 - 30cm | NEG)` | Pred: `(TP. Hồ Chí Minh | ngập mặt đường | NEG)`
- **Dòng `4`** (`comma_clause_severe_drift`): `Tại TP. Hồ Chí Minh , Chiều cuối tuần , nhiều người đi chơi , mua sắm hoặc ghé các hàng quán ven đường cũng phải chật vật qua những đoạn ngập nước .`
  - Gold: `(TP. Hồ Chí Minh | chật vật qua những đoạn ngập nước | NEG)` | Pred: `(TP. Hồ Chí Minh | ngập nước | NEG)`

### `E4` — Multi-Triplet Pairing Mismatch
- **Dòng `61`** (`wrong_ao_pairing`): `Sài Gòn mùng 1 tháng 10 thất thủ : Mưa ngập , kẹt xe và cái kết bất ngờ khi chọn phương tiện giao thông văn minh là tàu Metro . Mưa lớn kết hợp triều cường TPHCM . Giữa lúc đường bộ chôn chân chịu trận ngập lụt khốc liệt`
  - Gold: `(Sài Gòn | thất thủ | NEG)` | Pred: `(Sài Gòn | ngập sâu cả tuần | NEG)`
- **Dòng `320`** (`wrong_ao_pairing`): `⚠ ️ TP. HCM : Từ 10 - 13 / 10 , đỉnh triều ở TP. HCM vượt báo động III ( > 1 . 6m ) . Chủ động đề phòng ngập khu vực trũng thấp và ven sông . Chi tiết 👇 👇`
  - Gold: `(TP. HCM | đề phòng ngập | NEU)` | Pred: `(TP. HCM | đề phòng ngập | NEU)`

### `E5` — Polarity Confusion (NEG/NEU/POS)
- **Dòng `15`** (`near_o_wrong_pol`): `Tại TP. Hồ Chí Minh , Nhìn phát bik ngay ở đâu ngập mưa liền`
  - Gold: `(TP. Hồ Chí Minh | ngập mưa | NEU)` | Pred: `(TP. Hồ Chí Minh | ngập mưa liền | NEG)`
- **Dòng `58`** (`exact_ao_wrong_pol`): `Đường Phan Huy Ích Gò Vấp . Anh em nhớ né lúc trời mưa to tránh ngập nha AE 👌 👌`
  - Gold: `(Đường Phan Huy Ích | tránh ngập | NEG)` | Pred: `(Đường Phan Huy Ích | tránh ngập | NEU)`

### `E6` — Empty-Sentence Hallucination / Missed
- **Dòng `9`** (`empty_missed_fn`): `Từ 11 – 13 / 9 , TP. HCM và nhiều tỉnh Nam Bộ tiếp tục có mưa to đến rất to , tập trung chủ yếu vào chiều tối . Đáng chú ý , đợt mưa trùng kỳ triều cường , làm tăng nguy cơ ngập tại các khu vực trũng thấp . Người dân nên`
  - Gold: `(TP. HCM | tăng nguy cơ ngập | NEU)` | Pred: `None`
- **Dòng `10`** (`empty_missed_fn`): `Công trình có tổng mức đầu tư gần 7_800 tỷ đồng từ nguồn vốn ngân sách thành phố , giúp giải quyết tình trạng ô nhiễm , sạt lở và chống ngập triệt để cho khu vực phía Nam .`
  - Gold: `(Công trình | chống ngập triệt để | POS)` | Pred: `None`
