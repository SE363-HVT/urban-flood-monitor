# Phân tích lỗi trích xuất bộ ba ASTE — `mt5_base_real_only_test_pred.txt`

Trong **688 câu**, có **959 bộ ba chuẩn** và **850 bộ ba dự đoán**. Mỗi bộ ba gồm đối tượng, cụm từ mô tả và nhãn cảm xúc.

Khớp chính xác yêu cầu cả ba thành phần đều đúng (407 bộ). Khi chấp nhận mức giao trên hợp (IoU) từ 0,5 cho từng cụm và vẫn yêu cầu đúng nhãn, có 551 bộ khớp.

## Kết quả chung (khoảng tin cậy 95%, 10,000 lần lấy mẫu Bootstrap, seed 42)
| Metric | Precision (%) | Recall (%) | **F1 (%)** | 95% Bootstrap CI |
| :--- | :---: | :---: | :---: | :---: |
| **Triplet Strict** | 47.88 | 42.44 | **45.00** | [41.07, 48.81] |
| **Triplet IoU ≥ 0.50** | 64.82 | 57.46 | **60.92** | [57.16, 64.47] |
| Aspect Strict | 80.75 | 77.64 | 79.16 | [75.80, 82.50] |
| Opinion Strict | 55.19 | 49.50 | 52.19 | [48.59, 55.61] |
| Empty-Sentence (`[]`) | 65.45 | 59.02 | 62.07 | — |
| Polarity `NEG` (Strict) | 50.81 | 45.20 | 47.84 | [43.56, 52.13] |
| Polarity `NEU` (Strict) | 37.40 | 34.85 | 36.08 | [25.98, 46.47] |
| Polarity `POS` (Strict) | 34.00 | 25.76 | 29.31 | [18.02, 41.10] |
| **Macro Polarity F1** | — | — | **37.74** | — |

## Bảng 7 · Phân nhóm lỗi `E1–E6` (Tổng số sự kiện = `663`, `FN=552`, `FP=443`)
| Code | Error Category | Events | Share (%) | FN | FP |
| :-: | :--- | :---: | :---: | :---: | :---: |
| **`E1`** | Aspect Boundary / Missing / Spurious | 337 | **50.83%** | 262 | 143 |
| **`E2`** | Opinion Boundary Drift (Near-Miss IoU>=0.5) | 102 | **15.38%** | 102 | 102 |
| **`E3`** | Multi-Clause / Comma Truncation (IoU<0.5) | 126 | **19.00%** | 126 | 126 |
| **`E4`** | Multi-Triplet Pairing Mismatch | 7 | **1.06%** | 7 | 7 |
| **`E5`** | Polarity Confusion (NEG/NEU/POS) | 29 | **4.37%** | 29 | 29 |
| **`E6`** | Empty-Sentence Hallucination / Missed | 62 | **9.35%** | 26 | 36 |

Một sự kiện có thể gồm cả bộ ba bị bỏ sót (FN) và bộ ba dự đoán sai (FP). Tỷ lệ tính theo tổng số sự kiện, không cộng FN với FP.

## Hình 2 · F1 theo độ dài cụm từ mô tả và dấu phẩy
![Hình 2](<mt5_base.fig2.png>)

| Độ dài (token) | Gold | Pred | Strict F1 (%) | IoU ≥ 0.50 F1 (%) |
| :-: | :---: | :---: | :---: | :---: |
| `1-2` | 373 | 375 | 50.80 | 63.63 |
| `3-4` | 299 | 302 | 47.59 | 65.55 |
| `5-7` | 232 | 136 | 34.78 | 52.88 |
| `8+` | 55 | 37 | 21.74 | 42.58 |

## Bảng 8a · Kết quả theo dấu phẩy, nguồn đăng và tiền tố
| Slice | Sentences | Strict F1 (%) | IoU ≥ 0.50 F1 (%) | NEG F1 | NEU F1 | POS F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `sentence_no_comma` | 142 | 47.10 | 64.49 | 53.08 | 28.00 | 26.67 |
| `sentence_has_comma` | 546 | 44.62 | 60.27 | 46.94 | 38.05 | 29.70 |
| `news` | 316 | 46.84 | 61.71 | 49.85 | 25.00 | 42.11 |
| `social` | 372 | 43.51 | 60.28 | 46.09 | 41.14 | 16.95 |
| `prefix_doc_fallback` | 203 | 39.17 | 56.68 | 41.74 | 27.59 | 32.26 |
| `non_prefix_organic` | 485 | 46.84 | 62.25 | 49.77 | 38.58 | 28.24 |

Mỗi cách chia (dấu phẩy, nguồn đăng, tiền tố) xét lại cùng tập câu. Không cộng số câu giữa các cách chia. Tiền tố là phần văn bản được thêm vào đầu câu.

## Bảng 8b · Ma trận cảm xúc (đúng đối tượng, IoU cụm mô tả ≥ 0,5)
| Gold \ Pred | NEG | NEU | POS |
| :--- | :---: | :---: | :---: |
| **`NEG`** | 433 | 6 | 3 |
| **`NEU`** | 4 | 58 | 7 |
| **`POS`** | 6 | 3 | 18 |

Tổng cộng 538 cặp. Hàng là nhãn chuẩn, cột là nhãn dự đoán. Mỗi cặp chỉ được tính một lần.

## Bảng 8c · Ví dụ theo từng nhóm lỗi

### `E1` — Aspect Boundary / Missing / Spurious
- **Dòng `1`** (`missed_aspect_or_triplet_fn`): `Chiều 12 / 9 , ghi nhận của phóng viên Dân trí , nước từ kênh Tẻ dâng nhanh , tràn qua hệ thống cống , gây ngập nhiều đoạn trên đường Trần Xuân Soạn .`
  - Gold: `(đường Trần Xuân Soạn | ngập | NEG)` | Pred: `None`
- **Dòng `5`** (`aspect_boundary_drift`): `Ông Trần Văn Hoàng ( ngụ phường Tân Thuận ) cho biết , đường Trần Xuân Soạn thường xuyên xảy ra tình trạng ngập khi triều cường dâng cao .`
  - Gold: `(Trần Xuân Soạn | ngập | NEG)` | Pred: `(đường Trần Xuân Soạn | ngập | NEG)`

### `E2` — Opinion Boundary Drift (Near-Miss IoU>=0.5)
- **Dòng `14`** (`opinion_boundary_near_miss`): `Tại TPHCM , Hồi chiều trời mưa , có ai đi ngang khu vực trung tâm dính ngập không anh em 🥲`
  - Gold: `(TPHCM | dính ngập không | NEU)` | Pred: `(TPHCM | dính ngập | NEU)`
- **Dòng `26`** (`opinion_boundary_near_miss`): `Tại TP. Hồ Chí Minh , Ngay sau đó , các phương tiện khi đến đây không dám di chuyển vì nước ngập và bắt đầu ùn ứ kéo dài .`
  - Gold: `(TP. Hồ Chí Minh | ngập | NEG)` | Pred: `(TP. Hồ Chí Minh | nước ngập | NEG)`

### `E3` — Multi-Clause / Comma Truncation (IoU<0.5)
- **Dòng `2`** (`comma_clause_severe_drift`): `Tại TP. Hồ Chí Minh , Có thời điểm , nước dâng ngập mặt đường khoảng 20 - 30cm , khiến việc chạy xe gặp nhiều khó khăn .`
  - Gold: `(TP. Hồ Chí Minh | nước dâng ngập mặt đường khoảng 20 - 30cm | NEG)` | Pred: `(TP. Hồ Chí Minh | ngập | NEG)`
- **Dòng `6`** (`comma_clause_wrong_opinion`): `Cứ đến đợt triều cường ở TPHCM , nước lại dâng lên , nhất là vào lúc triều đạt đỉnh .`
  - Gold: `(triều cường ở TPHCM | đạt đỉnh | NEU)` | Pred: `(triều cường ở TPHCM | nước lại dâng lên | NEG)`

### `E4` — Multi-Triplet Pairing Mismatch
- **Dòng `475`** (`wrong_ao_pairing`): `Thủ Đức : Mưa lớn đường lại ngập , cống lại bung Cơn mưa trắng trời vào chiều 20 / 5 làm nhiều khu vực TP HCM bị ngập sâu , người dân như xé mưa để lưu thông trên đường .`
  - Gold: `(Thủ Đức | lại ngập | NEG)` | Pred: `(Thủ Đức | ngập sâu | NEG)`
- **Dòng `656`** (`wrong_ao_pairing`): `Cụ thể các tuyến đường bị ảnh hưởng bởi triều cường tối nay gồm Phạm Hữu Lầu , Huỳnh Tấn Phát , Phú Thuận , Trần Xuân Soạn , Nguyễn Lương Bằng , Lê Văn Lương , Nguyễn Thị Thập … Lúc 18 giờ , đoạn đường Phạm Hữu Lầu ( phư`
  - Gold: `(Huỳnh Tấn Phát | bị ảnh hưởng bởi triều cường | NEG)` | Pred: `(Huỳnh Tấn Phát | ngập nặng | NEG)`

### `E5` — Polarity Confusion (NEG/NEU/POS)
- **Dòng `15`** (`near_o_wrong_pol`): `Tại TP. Hồ Chí Minh , Nhìn phát bik ngay ở đâu ngập mưa liền`
  - Gold: `(TP. Hồ Chí Minh | ngập mưa | NEU)` | Pred: `(TP. Hồ Chí Minh | ngập | NEG)`
- **Dòng `29`** (`near_o_wrong_pol`): `Tại TP. Hồ Chí Minh , Đến hơn 18 giờ 30 , tình trạng ngập đã giảm đáng kể nên việc lưu thông của các phương tiện mới được cải thiện phần nào .`
  - Gold: `(TP. Hồ Chí Minh | tình trạng ngập đã giảm đáng kể | POS)` | Pred: `(TP. Hồ Chí Minh | ngập đã giảm đáng kể | NEG)`

### `E6` — Empty-Sentence Hallucination / Missed
- **Dòng `10`** (`empty_missed_fn`): `Công trình có tổng mức đầu tư gần 7_800 tỷ đồng từ nguồn vốn ngân sách thành phố , giúp giải quyết tình trạng ô nhiễm , sạt lở và chống ngập triệt để cho khu vực phía Nam .`
  - Gold: `(Công trình | chống ngập triệt để | POS)` | Pred: `None`
- **Dòng `16`** (`empty_missed_fn`): `Tại TP. Hồ Chí Minh , NGẬP CỠ NÀY THÌ KHACH KHỨA GÌ NỮA CHỊ EM ƠI 🥲 🥲 🥲 thôi off sớm đóng cửa ngủ bớt đau lòng`
  - Gold: `(TP. Hồ Chí Minh | NGẬP CỠ NÀY THÌ KHACH KHỨA GÌ NỮA | NEG)` | Pred: `None`
