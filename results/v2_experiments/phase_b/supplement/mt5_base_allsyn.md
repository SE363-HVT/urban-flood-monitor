# Phân tích lỗi trích xuất bộ ba ASTE — `mt5_base_allsyn_test_pred.txt`

Trong **688 câu**, có **959 bộ ba chuẩn** và **907 bộ ba dự đoán**. Mỗi bộ ba gồm đối tượng, cụm từ mô tả và nhãn cảm xúc.

Khớp chính xác yêu cầu cả ba thành phần đều đúng (450 bộ). Khi chấp nhận mức giao trên hợp (IoU) từ 0,5 cho từng cụm và vẫn yêu cầu đúng nhãn, có 587 bộ khớp.

## Kết quả chung (khoảng tin cậy 95%, 10,000 lần lấy mẫu Bootstrap, seed 42)
| Metric | Precision (%) | Recall (%) | **F1 (%)** | 95% Bootstrap CI |
| :--- | :---: | :---: | :---: | :---: |
| **Triplet Strict** | 49.61 | 46.92 | **48.23** | [44.50, 51.97] |
| **Triplet IoU ≥ 0.50** | 64.72 | 61.21 | **62.92** | [59.38, 66.41] |
| Aspect Strict | 80.45 | 79.75 | 80.10 | [76.86, 83.19] |
| Opinion Strict | 57.96 | 55.58 | 56.74 | [53.31, 60.10] |
| Empty-Sentence (`[]`) | 63.83 | 49.18 | 55.56 | — |
| Polarity `NEG` (Strict) | 52.72 | 49.67 | 51.15 | [46.84, 55.39] |
| Polarity `NEU` (Strict) | 49.54 | 40.91 | 44.81 | [35.78, 53.62] |
| Polarity `POS` (Strict) | 22.22 | 27.27 | 24.49 | [13.53, 35.90] |
| **Macro Polarity F1** | — | — | **40.15** | — |

## Bảng 7 · Phân nhóm lỗi `E1–E6` (Tổng số sự kiện = `648`, `FN=509`, `FP=457`)
| Code | Error Category | Events | Share (%) | FN | FP |
| :-: | :--- | :---: | :---: | :---: | :---: |
| **`E1`** | Aspect Boundary / Missing / Spurious | 326 | **50.31%** | 235 | 156 |
| **`E2`** | Opinion Boundary Drift (Near-Miss IoU>=0.5) | 96 | **14.81%** | 96 | 96 |
| **`E3`** | Multi-Clause / Comma Truncation (IoU<0.5) | 123 | **18.98%** | 123 | 123 |
| **`E4`** | Multi-Triplet Pairing Mismatch | 10 | **1.54%** | 10 | 10 |
| **`E5`** | Polarity Confusion (NEG/NEU/POS) | 24 | **3.70%** | 24 | 24 |
| **`E6`** | Empty-Sentence Hallucination / Missed | 69 | **10.65%** | 21 | 48 |

Một sự kiện có thể gồm cả bộ ba bị bỏ sót (FN) và bộ ba dự đoán sai (FP). Tỷ lệ tính theo tổng số sự kiện, không cộng FN với FP.

## Hình 2 · F1 theo độ dài cụm từ mô tả và dấu phẩy
![Hình 2](<mt5_base_allsyn.fig2.png>)

| Độ dài (token) | Gold | Pred | Strict F1 (%) | IoU ≥ 0.50 F1 (%) |
| :-: | :---: | :---: | :---: | :---: |
| `1-2` | 373 | 380 | 52.32 | 64.27 |
| `3-4` | 299 | 319 | 49.51 | 66.20 |
| `5-7` | 232 | 162 | 43.15 | 58.61 |
| `8+` | 55 | 46 | 29.70 | 50.06 |

## Bảng 8a · Kết quả theo dấu phẩy, nguồn đăng và tiền tố
| Slice | Sentences | Strict F1 (%) | IoU ≥ 0.50 F1 (%) | NEG F1 | NEU F1 | POS F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `sentence_no_comma` | 142 | 49.46 | 60.93 | 53.08 | 37.50 | 40.00 |
| `sentence_has_comma` | 546 | 48.02 | 63.26 | 50.83 | 46.63 | 22.05 |
| `news` | 316 | 47.85 | 65.55 | 51.67 | 30.38 | 29.41 |
| `social` | 372 | 48.54 | 60.78 | 50.70 | 51.85 | 20.25 |
| `prefix_doc_fallback` | 203 | 44.40 | 63.74 | 45.18 | 48.15 | 31.58 |
| `non_prefix_organic` | 485 | 49.47 | 62.65 | 53.09 | 43.85 | 22.02 |

Mỗi cách chia (dấu phẩy, nguồn đăng, tiền tố) xét lại cùng tập câu. Không cộng số câu giữa các cách chia. Tiền tố là phần văn bản được thêm vào đầu câu.

## Bảng 8b · Ma trận cảm xúc (đúng đối tượng, IoU cụm mô tả ≥ 0,5)
| Gold \ Pred | NEG | NEU | POS |
| :--- | :---: | :---: | :---: |
| **`NEG`** | 460 | 4 | 1 |
| **`NEU`** | 4 | 63 | 10 |
| **`POS`** | 4 | 1 | 23 |

Tổng cộng 570 cặp. Hàng là nhãn chuẩn, cột là nhãn dự đoán. Mỗi cặp chỉ được tính một lần.

## Bảng 8c · Ví dụ theo từng nhóm lỗi

### `E1` — Aspect Boundary / Missing / Spurious
- **Dòng `5`** (`aspect_boundary_drift`): `Ông Trần Văn Hoàng ( ngụ phường Tân Thuận ) cho biết , đường Trần Xuân Soạn thường xuyên xảy ra tình trạng ngập khi triều cường dâng cao .`
  - Gold: `(Trần Xuân Soạn | ngập | NEG)` | Pred: `(đường Trần Xuân Soạn | thường xuyên xảy ra tình trạng ngập | NEG)`
- **Dòng `12`** (`missed_aspect_or_triplet_fn`): `Đặc biệt , dự án đóng vai trò chiến lược ' chia lửa ' cùng Dự án Giải quyết ngập do triều giai đoạn 1 , giúp tăng năng lực thoát nước cho khu vực 570km² với 6 , 5 triệu dân thuộc bờ hữu sông Sài Gòn và trung tâm TPHCM .`
  - Gold: `(sông Sài Gòn | tăng năng lực thoát nước | POS)` | Pred: `None`

### `E2` — Opinion Boundary Drift (Near-Miss IoU>=0.5)
- **Dòng `2`** (`opinion_boundary_near_miss`): `Tại TP. Hồ Chí Minh , Có thời điểm , nước dâng ngập mặt đường khoảng 20 - 30cm , khiến việc chạy xe gặp nhiều khó khăn .`
  - Gold: `(TP. Hồ Chí Minh | nước dâng ngập mặt đường khoảng 20 - 30cm | NEG)` | Pred: `(TP. Hồ Chí Minh | ngập mặt đường khoảng 20 - 30cm | NEG)`
- **Dòng `11`** (`opinion_boundary_near_miss`): `Mục tiêu lớn nhất của dự án là tiêu thoát nước và giảm ngập trực tiếp cho lưu vực rộng khoảng 470ha .`
  - Gold: `(dự án | tiêu thoát nước và giảm ngập trực tiếp | POS)` | Pred: `(dự án | giảm ngập trực tiếp | POS)`

### `E3` — Multi-Clause / Comma Truncation (IoU<0.5)
- **Dòng `3`** (`comma_clause_severe_drift`): `Tại TP. Hồ Chí Minh , Một số người khi đến đoạn ngập sâu đã quay đầu , tìm lộ trình khác .`
  - Gold: `(TP. Hồ Chí Minh | ngập sâu | NEG)` | Pred: `(TP. Hồ Chí Minh | ngập sâu đã quay đầu | NEG)`
- **Dòng `6`** (`comma_clause_wrong_opinion`): `Cứ đến đợt triều cường ở TPHCM , nước lại dâng lên , nhất là vào lúc triều đạt đỉnh .`
  - Gold: `(triều cường ở TPHCM | đạt đỉnh | NEU)` | Pred: `(triều cường ở TPHCM | nước lại dâng lên | NEG)`

### `E4` — Multi-Triplet Pairing Mismatch
- **Dòng `61`** (`wrong_ao_pairing`): `Sài Gòn mùng 1 tháng 10 thất thủ : Mưa ngập , kẹt xe và cái kết bất ngờ khi chọn phương tiện giao thông văn minh là tàu Metro . Mưa lớn kết hợp triều cường TPHCM . Giữa lúc đường bộ chôn chân chịu trận ngập lụt khốc liệt`
  - Gold: `(Sài Gòn | thất thủ | NEG)` | Pred: `(Sài Gòn | ngập sâu cả tuần | NEG)`
- **Dòng `309`** (`wrong_ao_pairing`): `⚠ ️ CẢNH BÁO TRIỀU CƯỜNG , MƯA LỚN – CHỦ ĐỘNG PHÒNG TRÁNH ! 🌧 ️ 📢 Từ ngày 09 đến 12 / 10 / 2026 , triều cường tại TPHCM dự báo dâng cao , kết hợp mưa lớn có thể gây ngập úng . 📍 Các khu vực cần cảnh giác : Ven sông , kên`
  - Gold: `(triều cường tại TPHCM | dự báo dâng cao | NEU)` | Pred: `(TPHCM | dự báo dâng cao | NEU)`

### `E5` — Polarity Confusion (NEG/NEU/POS)
- **Dòng `15`** (`near_o_wrong_pol`): `Tại TP. Hồ Chí Minh , Nhìn phát bik ngay ở đâu ngập mưa liền`
  - Gold: `(TP. Hồ Chí Minh | ngập mưa | NEU)` | Pred: `(TP. Hồ Chí Minh | ngập | NEG)`
- **Dòng `37`** (`near_o_wrong_pol`): `Chị Ngô Na , người dân sống trên đường Nguyễn Văn Quá , cho biết , từ khi tuyến đường được đầu tư hệ thống cống chống ngập , tình trạng ngập nước giảm đáng kể .`
  - Gold: `(đường Nguyễn Văn Quá | tình trạng ngập nước giảm đáng kể | POS)` | Pred: `(đường Nguyễn Văn Quá | ngập nước giảm đáng kể | NEG)`

### `E6` — Empty-Sentence Hallucination / Missed
- **Dòng `16`** (`empty_missed_fn`): `Tại TP. Hồ Chí Minh , NGẬP CỠ NÀY THÌ KHACH KHỨA GÌ NỮA CHỊ EM ƠI 🥲 🥲 🥲 thôi off sớm đóng cửa ngủ bớt đau lòng`
  - Gold: `(TP. Hồ Chí Minh | NGẬP CỠ NÀY THÌ KHACH KHỨA GÌ NỮA | NEG)` | Pred: `None`
- **Dòng `57`** (`empty_hallucination_fp`): `Tại TP. Hồ Chí Minh , Nước ngập như biển luôn , có thuyền bơi cho mát`
  - Gold: `None` | Pred: `(TP. Hồ Chí Minh | Nước ngập như biển luôn | NEG)`
