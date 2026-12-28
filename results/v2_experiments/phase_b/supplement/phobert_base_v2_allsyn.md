# Phân tích lỗi trích xuất bộ ba ASTE — `phobert_base_v2_allsyn_test_pred.txt`

Trong **688 câu**, có **959 bộ ba chuẩn** và **1034 bộ ba dự đoán**. Mỗi bộ ba gồm đối tượng, cụm từ mô tả và nhãn cảm xúc.

Khớp chính xác yêu cầu cả ba thành phần đều đúng (495 bộ). Khi chấp nhận mức giao trên hợp (IoU) từ 0,5 cho từng cụm và vẫn yêu cầu đúng nhãn, có 665 bộ khớp.

## Kết quả chung (khoảng tin cậy 95%, 10,000 lần lấy mẫu Bootstrap, seed 42)
| Metric | Precision (%) | Recall (%) | **F1 (%)** | 95% Bootstrap CI |
| :--- | :---: | :---: | :---: | :---: |
| **Triplet Strict** | 47.87 | 51.62 | **49.67** | [45.79, 53.44] |
| **Triplet IoU ≥ 0.50** | 64.31 | 69.34 | **66.73** | [63.33, 70.01] |
| Aspect Strict | 80.07 | 79.88 | 79.98 | [76.39, 83.25] |
| Opinion Strict | 56.43 | 57.69 | 57.06 | [53.74, 60.29] |
| Empty-Sentence (`[]`) | 53.66 | 72.13 | 61.54 | — |
| Polarity `NEG` (Strict) | 50.36 | 54.93 | 52.55 | [48.00, 56.90] |
| Polarity `NEU` (Strict) | 39.86 | 41.67 | 40.74 | [31.08, 50.53] |
| Polarity `POS` (Strict) | 33.33 | 33.33 | 33.33 | [22.05, 44.29] |
| **Macro Polarity F1** | — | — | **42.21** | — |

## Bảng 7 · Phân nhóm lỗi `E1–E6` (Tổng số sự kiện = `692`, `FN=464`, `FP=539`)
| Code | Error Category | Events | Share (%) | FN | FP |
| :-: | :--- | :---: | :---: | :---: | :---: |
| **`E1`** | Aspect Boundary / Missing / Spurious | 385 | **55.64%** | 183 | 278 |
| **`E2`** | Opinion Boundary Drift (Near-Miss IoU>=0.5) | 117 | **16.91%** | 117 | 117 |
| **`E3`** | Multi-Clause / Comma Truncation (IoU<0.5) | 87 | **12.57%** | 87 | 87 |
| **`E4`** | Multi-Triplet Pairing Mismatch | 9 | **1.30%** | 9 | 9 |
| **`E5`** | Polarity Confusion (NEG/NEU/POS) | 22 | **3.18%** | 22 | 22 |
| **`E6`** | Empty-Sentence Hallucination / Missed | 72 | **10.40%** | 46 | 26 |

Một sự kiện có thể gồm cả bộ ba bị bỏ sót (FN) và bộ ba dự đoán sai (FP). Tỷ lệ tính theo tổng số sự kiện, không cộng FN với FP.

## Hình 2 · F1 theo độ dài cụm từ mô tả và dấu phẩy
![Hình 2](<phobert_base_v2_allsyn.fig2.png>)

| Độ dài (token) | Gold | Pred | Strict F1 (%) | IoU ≥ 0.50 F1 (%) |
| :-: | :---: | :---: | :---: | :---: |
| `1-2` | 373 | 428 | 52.68 | 66.49 |
| `3-4` | 299 | 358 | 55.10 | 72.87 |
| `5-7` | 232 | 208 | 40.00 | 60.27 |
| `8+` | 55 | 40 | 31.58 | 57.10 |

## Bảng 8a · Kết quả theo dấu phẩy, nguồn đăng và tiền tố
| Slice | Sentences | Strict F1 (%) | IoU ≥ 0.50 F1 (%) | NEG F1 | NEU F1 | POS F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `sentence_no_comma` | 142 | 54.74 | 65.96 | 57.14 | 46.15 | 50.00 |
| `sentence_has_comma` | 546 | 48.83 | 66.86 | 51.82 | 39.45 | 31.03 |
| `news` | 316 | 48.41 | 68.41 | 51.02 | 36.11 | 33.80 |
| `social` | 372 | 50.67 | 65.41 | 53.86 | 42.42 | 32.79 |
| `prefix_doc_fallback` | 203 | 48.42 | 68.63 | 50.39 | 43.64 | 35.90 |
| `non_prefix_organic` | 485 | 50.07 | 66.14 | 53.22 | 40.00 | 32.26 |

Mỗi cách chia (dấu phẩy, nguồn đăng, tiền tố) xét lại cùng tập câu. Không cộng số câu giữa các cách chia. Tiền tố là phần văn bản được thêm vào đầu câu.

## Bảng 8b · Ma trận cảm xúc (đúng đối tượng, IoU cụm mô tả ≥ 0,5)
| Gold \ Pred | NEG | NEU | POS |
| :--- | :---: | :---: | :---: |
| **`NEG`** | 516 | 6 | 0 |
| **`NEU`** | 5 | 69 | 8 |
| **`POS`** | 2 | 1 | 27 |

Tổng cộng 634 cặp. Hàng là nhãn chuẩn, cột là nhãn dự đoán. Mỗi cặp chỉ được tính một lần.

## Bảng 8c · Ví dụ theo từng nhóm lỗi

### `E1` — Aspect Boundary / Missing / Spurious
- **Dòng `1`** (`spurious_aspect_or_triplet_fp`): `Chiều 12 / 9 , ghi nhận của phóng viên Dân trí , nước từ kênh Tẻ dâng nhanh , tràn qua hệ thống cống , gây ngập nhiều đoạn trên đường Trần Xuân Soạn .`
  - Gold: `None` | Pred: `(kênh Tẻ | tràn qua hệ thống cống | NEG)`
- **Dòng `5`** (`aspect_boundary_drift`): `Ông Trần Văn Hoàng ( ngụ phường Tân Thuận ) cho biết , đường Trần Xuân Soạn thường xuyên xảy ra tình trạng ngập khi triều cường dâng cao .`
  - Gold: `(Trần Xuân Soạn | ngập | NEG)` | Pred: `(đường Trần Xuân Soạn | thường xuyên xảy ra tình trạng ngập | NEG)`

### `E2` — Opinion Boundary Drift (Near-Miss IoU>=0.5)
- **Dòng `27`** (`opinion_boundary_near_miss`): `Tại TP. Hồ Chí Minh , Nhiều người đành dừng xe lại không dám di chuyển do nước ngập làm tình trạng giao thông tại giao lộ này gần như tê liệt hoàn toàn .`
  - Gold: `(TP. Hồ Chí Minh | gần như tê liệt hoàn toàn | NEG)` | Pred: `(TP. Hồ Chí Minh | tê liệt hoàn toàn | NEG)`
- **Dòng `29`** (`opinion_boundary_near_miss`): `Tại TP. Hồ Chí Minh , Đến hơn 18 giờ 30 , tình trạng ngập đã giảm đáng kể nên việc lưu thông của các phương tiện mới được cải thiện phần nào .`
  - Gold: `(TP. Hồ Chí Minh | tình trạng ngập đã giảm đáng kể | POS)` | Pred: `(TP. Hồ Chí Minh | ngập đã giảm đáng kể | POS)`

### `E3` — Multi-Clause / Comma Truncation (IoU<0.5)
- **Dòng `4`** (`comma_clause_severe_drift`): `Tại TP. Hồ Chí Minh , Chiều cuối tuần , nhiều người đi chơi , mua sắm hoặc ghé các hàng quán ven đường cũng phải chật vật qua những đoạn ngập nước .`
  - Gold: `(TP. Hồ Chí Minh | chật vật qua những đoạn ngập nước | NEG)` | Pred: `(TP. Hồ Chí Minh | ngập nước | NEG)`
- **Dòng `6`** (`comma_clause_wrong_opinion`): `Cứ đến đợt triều cường ở TPHCM , nước lại dâng lên , nhất là vào lúc triều đạt đỉnh .`
  - Gold: `(triều cường ở TPHCM | đạt đỉnh | NEU)` | Pred: `(triều cường ở TPHCM | nước lại dâng lên | NEG)`

### `E4` — Multi-Triplet Pairing Mismatch
- **Dòng `309`** (`wrong_ao_pairing`): `⚠ ️ CẢNH BÁO TRIỀU CƯỜNG , MƯA LỚN – CHỦ ĐỘNG PHÒNG TRÁNH ! 🌧 ️ 📢 Từ ngày 09 đến 12 / 10 / 2026 , triều cường tại TPHCM dự báo dâng cao , kết hợp mưa lớn có thể gây ngập úng . 📍 Các khu vực cần cảnh giác : Ven sông , kên`
  - Gold: `(triều cường tại TPHCM | dự báo dâng cao | NEU)` | Pred: `(TPHCM | dự báo dâng cao | NEU)`
- **Dòng `656`** (`wrong_ao_pairing`): `Cụ thể các tuyến đường bị ảnh hưởng bởi triều cường tối nay gồm Phạm Hữu Lầu , Huỳnh Tấn Phát , Phú Thuận , Trần Xuân Soạn , Nguyễn Lương Bằng , Lê Văn Lương , Nguyễn Thị Thập … Lúc 18 giờ , đoạn đường Phạm Hữu Lầu ( phư`
  - Gold: `(Phạm Hữu Lầu | bị ảnh hưởng bởi triều cường | NEG)` | Pred: `(Phạm Hữu Lầu | ngập nặng | NEG)`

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
