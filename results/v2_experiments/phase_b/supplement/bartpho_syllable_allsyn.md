# Phân tích lỗi trích xuất bộ ba ASTE — `bartpho_syllable_allsyn_test_pred.txt`

Trong **688 câu**, có **959 bộ ba chuẩn** và **882 bộ ba dự đoán**. Mỗi bộ ba gồm đối tượng, cụm từ mô tả và nhãn cảm xúc.

Khớp chính xác yêu cầu cả ba thành phần đều đúng (394 bộ). Khi chấp nhận mức giao trên hợp (IoU) từ 0,5 cho từng cụm và vẫn yêu cầu đúng nhãn, có 543 bộ khớp.

## Kết quả chung (khoảng tin cậy 95%, 10,000 lần lấy mẫu Bootstrap, seed 42)
| Metric | Precision (%) | Recall (%) | **F1 (%)** | 95% Bootstrap CI |
| :--- | :---: | :---: | :---: | :---: |
| **Triplet Strict** | 44.67 | 41.08 | **42.80** | [39.18, 46.39] |
| **Triplet IoU ≥ 0.50** | 61.56 | 56.62 | **58.99** | [55.50, 62.42] |
| Aspect Strict | 79.44 | 77.27 | 78.34 | [75.09, 81.42] |
| Opinion Strict | 54.14 | 51.12 | 52.58 | [49.19, 55.87] |
| Empty-Sentence (`[]`) | 62.90 | 63.93 | 63.41 | — |
| Polarity `NEG` (Strict) | 50.00 | 45.34 | 47.55 | [43.36, 51.59] |
| Polarity `NEU` (Strict) | 32.43 | 27.27 | 29.63 | [21.33, 37.92] |
| Polarity `POS` (Strict) | 16.05 | 19.70 | 17.69 | [9.58, 26.28] |
| **Macro Polarity F1** | — | — | **31.62** | — |

## Bảng 7 · Phân nhóm lỗi `E1–E6` (Tổng số sự kiện = `708`, `FN=565`, `FP=488`)
| Code | Error Category | Events | Share (%) | FN | FP |
| :-: | :--- | :---: | :---: | :---: | :---: |
| **`E1`** | Aspect Boundary / Missing / Spurious | 361 | **50.99%** | 250 | 172 |
| **`E2`** | Opinion Boundary Drift (Near-Miss IoU>=0.5) | 104 | **14.69%** | 104 | 104 |
| **`E3`** | Multi-Clause / Comma Truncation (IoU<0.5) | 138 | **19.49%** | 138 | 138 |
| **`E4`** | Multi-Triplet Pairing Mismatch | 11 | **1.55%** | 11 | 11 |
| **`E5`** | Polarity Confusion (NEG/NEU/POS) | 31 | **4.38%** | 31 | 31 |
| **`E6`** | Empty-Sentence Hallucination / Missed | 63 | **8.90%** | 31 | 32 |

Một sự kiện có thể gồm cả bộ ba bị bỏ sót (FN) và bộ ba dự đoán sai (FP). Tỷ lệ tính theo tổng số sự kiện, không cộng FN với FP.

## Hình 2 · F1 theo độ dài cụm từ mô tả và dấu phẩy
![Hình 2](<bartpho_syllable_allsyn.fig2.png>)

| Độ dài (token) | Gold | Pred | Strict F1 (%) | IoU ≥ 0.50 F1 (%) |
| :-: | :---: | :---: | :---: | :---: |
| `1-2` | 373 | 394 | 47.72 | 60.90 |
| `3-4` | 299 | 294 | 45.87 | 63.90 |
| `5-7` | 232 | 152 | 32.81 | 51.17 |
| `8+` | 55 | 42 | 24.74 | 46.23 |

## Bảng 8a · Kết quả theo dấu phẩy, nguồn đăng và tiền tố
| Slice | Sentences | Strict F1 (%) | IoU ≥ 0.50 F1 (%) | NEG F1 | NEU F1 | POS F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `sentence_no_comma` | 142 | 43.07 | 62.04 | 48.04 | 29.63 | 25.00 |
| `sentence_has_comma` | 546 | 42.76 | 58.46 | 47.47 | 29.63 | 16.79 |
| `news` | 316 | 45.78 | 63.65 | 49.78 | 33.33 | 20.59 |
| `social` | 372 | 40.43 | 55.27 | 45.64 | 27.88 | 15.19 |
| `prefix_doc_fallback` | 203 | 41.46 | 57.86 | 45.27 | 23.53 | 30.77 |
| `non_prefix_organic` | 485 | 43.22 | 59.34 | 48.28 | 31.25 | 12.96 |

Mỗi cách chia (dấu phẩy, nguồn đăng, tiền tố) xét lại cùng tập câu. Không cộng số câu giữa các cách chia. Tiền tố là phần văn bản được thêm vào đầu câu.

## Bảng 8b · Ma trận cảm xúc (đúng đối tượng, IoU cụm mô tả ≥ 0,5)
| Gold \ Pred | NEG | NEU | POS |
| :--- | :---: | :---: | :---: |
| **`NEG`** | 430 | 11 | 1 |
| **`NEU`** | 6 | 51 | 8 |
| **`POS`** | 4 | 1 | 17 |

Tổng cộng 529 cặp. Hàng là nhãn chuẩn, cột là nhãn dự đoán. Mỗi cặp chỉ được tính một lần.

## Bảng 8c · Ví dụ theo từng nhóm lỗi

### `E1` — Aspect Boundary / Missing / Spurious
- **Dòng `5`** (`aspect_boundary_drift`): `Ông Trần Văn Hoàng ( ngụ phường Tân Thuận ) cho biết , đường Trần Xuân Soạn thường xuyên xảy ra tình trạng ngập khi triều cường dâng cao .`
  - Gold: `(Trần Xuân Soạn | ngập | NEG)` | Pred: `(đường Trần Xuân Soạn | ngập | NEG)`
- **Dòng `12`** (`missed_aspect_or_triplet_fn`): `Đặc biệt , dự án đóng vai trò chiến lược ' chia lửa ' cùng Dự án Giải quyết ngập do triều giai đoạn 1 , giúp tăng năng lực thoát nước cho khu vực 570km² với 6 , 5 triệu dân thuộc bờ hữu sông Sài Gòn và trung tâm TPHCM .`
  - Gold: `(sông Sài Gòn | tăng năng lực thoát nước | POS)` | Pred: `None`

### `E2` — Opinion Boundary Drift (Near-Miss IoU>=0.5)
- **Dòng `2`** (`opinion_boundary_near_miss`): `Tại TP. Hồ Chí Minh , Có thời điểm , nước dâng ngập mặt đường khoảng 20 - 30cm , khiến việc chạy xe gặp nhiều khó khăn .`
  - Gold: `(TP. Hồ Chí Minh | nước dâng ngập mặt đường khoảng 20 - 30cm | NEG)` | Pred: `(TP. Hồ Chí Minh | ngập mặt đường khoảng 20 - 30cm | NEG)`
- **Dòng `26`** (`opinion_boundary_near_miss`): `Tại TP. Hồ Chí Minh , Ngay sau đó , các phương tiện khi đến đây không dám di chuyển vì nước ngập và bắt đầu ùn ứ kéo dài .`
  - Gold: `(TP. Hồ Chí Minh | ngập | NEG)` | Pred: `(TP. Hồ Chí Minh | nước ngập | NEG)`

### `E3` — Multi-Clause / Comma Truncation (IoU<0.5)
- **Dòng `1`** (`comma_clause_severe_drift`): `Chiều 12 / 9 , ghi nhận của phóng viên Dân trí , nước từ kênh Tẻ dâng nhanh , tràn qua hệ thống cống , gây ngập nhiều đoạn trên đường Trần Xuân Soạn .`
  - Gold: `(đường Trần Xuân Soạn | ngập | NEG)` | Pred: `(đường Trần Xuân Soạn | ngập nhiều đoạn | NEG)`
- **Dòng `4`** (`comma_clause_severe_drift`): `Tại TP. Hồ Chí Minh , Chiều cuối tuần , nhiều người đi chơi , mua sắm hoặc ghé các hàng quán ven đường cũng phải chật vật qua những đoạn ngập nước .`
  - Gold: `(TP. Hồ Chí Minh | chật vật qua những đoạn ngập nước | NEG)` | Pred: `(TP. Hồ Chí Minh | ngập nước | NEG)`

### `E4` — Multi-Triplet Pairing Mismatch
- **Dòng `61`** (`wrong_ao_pairing`): `Sài Gòn mùng 1 tháng 10 thất thủ : Mưa ngập , kẹt xe và cái kết bất ngờ khi chọn phương tiện giao thông văn minh là tàu Metro . Mưa lớn kết hợp triều cường TPHCM . Giữa lúc đường bộ chôn chân chịu trận ngập lụt khốc liệt`
  - Gold: `(Sài Gòn | thất thủ | NEG)` | Pred: `(Sài Gòn | ngập sâu cả tuần | NEG)`
- **Dòng `320`** (`wrong_ao_pairing`): `⚠ ️ TP. HCM : Từ 10 - 13 / 10 , đỉnh triều ở TP. HCM vượt báo động III ( > 1 . 6m ) . Chủ động đề phòng ngập khu vực trũng thấp và ven sông . Chi tiết 👇 👇`
  - Gold: `(TP. HCM | đề phòng ngập | NEU)` | Pred: `(TP. HCM | đề phòng ngập | NEU)`

### `E5` — Polarity Confusion (NEG/NEU/POS)
- **Dòng `15`** (`near_o_wrong_pol`): `Tại TP. Hồ Chí Minh , Nhìn phát bik ngay ở đâu ngập mưa liền`
  - Gold: `(TP. Hồ Chí Minh | ngập mưa | NEU)` | Pred: `(TP. Hồ Chí Minh | ngập | NEG)`
- **Dòng `58`** (`exact_ao_wrong_pol`): `Đường Phan Huy Ích Gò Vấp . Anh em nhớ né lúc trời mưa to tránh ngập nha AE 👌 👌`
  - Gold: `(Đường Phan Huy Ích | tránh ngập | NEG)` | Pred: `(Đường Phan Huy Ích | tránh ngập | NEU)`

### `E6` — Empty-Sentence Hallucination / Missed
- **Dòng `10`** (`empty_missed_fn`): `Công trình có tổng mức đầu tư gần 7_800 tỷ đồng từ nguồn vốn ngân sách thành phố , giúp giải quyết tình trạng ô nhiễm , sạt lở và chống ngập triệt để cho khu vực phía Nam .`
  - Gold: `(Công trình | chống ngập triệt để | POS)` | Pred: `None`
- **Dòng `57`** (`empty_hallucination_fp`): `Tại TP. Hồ Chí Minh , Nước ngập như biển luôn , có thuyền bơi cho mát`
  - Gold: `None` | Pred: `(TP. Hồ Chí Minh | ngập như biển | NEG)`
