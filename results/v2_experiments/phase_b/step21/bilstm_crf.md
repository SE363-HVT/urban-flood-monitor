# Phân tích lỗi trích xuất bộ ba ASTE — `bilstm_crf_real_only_test_pred.txt`

Trong **688 câu**, có **959 bộ ba chuẩn** và **963 bộ ba dự đoán**. Mỗi bộ ba gồm đối tượng, cụm từ mô tả và nhãn cảm xúc.

Khớp chính xác yêu cầu cả ba thành phần đều đúng (410 bộ). Khi chấp nhận mức giao trên hợp (IoU) từ 0,5 cho từng cụm và vẫn yêu cầu đúng nhãn, có 584 bộ khớp.

## Kết quả chung (khoảng tin cậy 95%, 10,000 lần lấy mẫu Bootstrap, seed 42)
| Metric | Precision (%) | Recall (%) | **F1 (%)** | 95% Bootstrap CI |
| :--- | :---: | :---: | :---: | :---: |
| **Triplet Strict** | 42.58 | 42.75 | **42.66** | [38.90, 46.45] |
| **Triplet IoU ≥ 0.50** | 60.64 | 60.90 | **60.77** | [56.85, 64.54] |
| Aspect Strict | 77.47 | 72.17 | 74.73 | [71.39, 77.95] |
| Opinion Strict | 54.84 | 49.88 | 52.24 | [48.77, 55.59] |
| Empty-Sentence (`[]`) | 33.33 | 72.13 | 45.60 | — |
| Polarity `NEG` (Strict) | 44.36 | 47.04 | 45.66 | [41.33, 49.93] |
| Polarity `NEU` (Strict) | 40.00 | 27.27 | 32.43 | [23.11, 41.78] |
| Polarity `POS` (Strict) | 24.24 | 24.24 | 24.24 | [13.33, 35.85] |
| **Macro Polarity F1** | — | — | **34.11** | — |

## Bảng 7 · Phân nhóm lỗi `E1–E6` (Tổng số sự kiện = `772`, `FN=549`, `FP=553`)
| Code | Error Category | Events | Share (%) | FN | FP |
| :-: | :--- | :---: | :---: | :---: | :---: |
| **`E1`** | Aspect Boundary / Missing / Spurious | 370 | **47.93%** | 180 | 261 |
| **`E2`** | Opinion Boundary Drift (Near-Miss IoU>=0.5) | 126 | **16.32%** | 126 | 126 |
| **`E3`** | Multi-Clause / Comma Truncation (IoU<0.5) | 97 | **12.56%** | 97 | 97 |
| **`E4`** | Multi-Triplet Pairing Mismatch | 15 | **1.94%** | 15 | 15 |
| **`E5`** | Polarity Confusion (NEG/NEU/POS) | 21 | **2.72%** | 21 | 21 |
| **`E6`** | Empty-Sentence Hallucination / Missed | 143 | **18.52%** | 110 | 33 |

Một sự kiện có thể gồm cả bộ ba bị bỏ sót (FN) và bộ ba dự đoán sai (FP). Tỷ lệ tính theo tổng số sự kiện, không cộng FN với FP.

## Hình 2 · F1 theo độ dài cụm từ mô tả và dấu phẩy
![Hình 2](<bilstm_crf.fig2.png>)

| Độ dài (token) | Gold | Pred | Strict F1 (%) | IoU ≥ 0.50 F1 (%) |
| :-: | :---: | :---: | :---: | :---: |
| `1-2` | 373 | 399 | 46.37 | 59.53 |
| `3-4` | 299 | 315 | 48.86 | 71.67 |
| `5-7` | 232 | 191 | 34.04 | 53.45 |
| `8+` | 55 | 58 | 15.93 | 36.02 |

## Bảng 8a · Kết quả theo dấu phẩy, nguồn đăng và tiền tố
| Slice | Sentences | Strict F1 (%) | IoU ≥ 0.50 F1 (%) | NEG F1 | NEU F1 | POS F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `sentence_no_comma` | 142 | 38.24 | 55.88 | 40.95 | 28.57 | 30.00 |
| `sentence_has_comma` | 546 | 43.39 | 61.58 | 46.39 | 33.33 | 23.21 |
| `news` | 316 | 44.39 | 62.38 | 47.16 | 29.85 | 29.41 |
| `social` | 372 | 41.28 | 59.47 | 44.39 | 33.55 | 18.75 |
| `prefix_doc_fallback` | 203 | 39.46 | 61.68 | 43.21 | 20.83 | 25.00 |
| `non_prefix_organic` | 485 | 43.62 | 60.50 | 46.40 | 35.63 | 24.00 |

Mỗi cách chia (dấu phẩy, nguồn đăng, tiền tố) xét lại cùng tập câu. Không cộng số câu giữa các cách chia. Tiền tố là phần văn bản được thêm vào đầu câu.

## Bảng 8b · Ma trận cảm xúc (đúng đối tượng, IoU cụm mô tả ≥ 0,5)
| Gold \ Pred | NEG | NEU | POS |
| :--- | :---: | :---: | :---: |
| **`NEG`** | 467 | 4 | 1 |
| **`NEU`** | 8 | 49 | 5 |
| **`POS`** | 2 | 1 | 20 |

Tổng cộng 557 cặp. Hàng là nhãn chuẩn, cột là nhãn dự đoán. Mỗi cặp chỉ được tính một lần.

## Bảng 8c · Ví dụ theo từng nhóm lỗi

### `E1` — Aspect Boundary / Missing / Spurious
- **Dòng `1`** (`missed_aspect_or_triplet_fn`): `Chiều 12 / 9 , ghi nhận của phóng viên Dân trí , nước từ kênh Tẻ dâng nhanh , tràn qua hệ thống cống , gây ngập nhiều đoạn trên đường Trần Xuân Soạn .`
  - Gold: `(kênh Tẻ | dâng nhanh | NEG)` | Pred: `None`
- **Dòng `5`** (`aspect_boundary_drift`): `Ông Trần Văn Hoàng ( ngụ phường Tân Thuận ) cho biết , đường Trần Xuân Soạn thường xuyên xảy ra tình trạng ngập khi triều cường dâng cao .`
  - Gold: `(Trần Xuân Soạn | ngập | NEG)` | Pred: `(đường Trần Xuân Soạn | ngập | NEG)`

### `E2` — Opinion Boundary Drift (Near-Miss IoU>=0.5)
- **Dòng `17`** (`opinion_boundary_near_miss`): `Mưa lớn kéo dài những ngày qua khiến nhiều tuyến đường TP. HCM ngập sâu , người dân chật vật di chuyển Theo Phụ nữ mới Ảnh & Clip : Di Anh`
  - Gold: `(TP. HCM | chật vật di chuyển | NEG)` | Pred: `(TP. HCM | chật vật di chuyển Theo Phụ nữ | NEG)`
- **Dòng `26`** (`opinion_boundary_near_miss`): `Tại TP. Hồ Chí Minh , Ngay sau đó , các phương tiện khi đến đây không dám di chuyển vì nước ngập và bắt đầu ùn ứ kéo dài .`
  - Gold: `(TP. Hồ Chí Minh | ngập | NEG)` | Pred: `(TP. Hồ Chí Minh | nước ngập | NEG)`

### `E3` — Multi-Clause / Comma Truncation (IoU<0.5)
- **Dòng `6`** (`comma_clause_wrong_opinion`): `Cứ đến đợt triều cường ở TPHCM , nước lại dâng lên , nhất là vào lúc triều đạt đỉnh .`
  - Gold: `(triều cường ở TPHCM | đạt đỉnh | NEU)` | Pred: `(triều cường ở TPHCM | nước lại dâng lên | NEG)`
- **Dòng `22`** (`comma_clause_severe_drift`): `Quốc lộ 50 , đường số 1 , đường số 10 , đường số 13 ( xã Bình Hưng ) , một số tuyến đường ở phường Bình Đông . . . ngập trong và sau cơn mưa .`
  - Gold: `(Quốc lộ 50 | ngập trong và sau cơn mưa | NEG)` | Pred: `(Quốc lộ 50 | ngập | NEG)`

### `E4` — Multi-Triplet Pairing Mismatch
- **Dòng `64`** (`wrong_ao_pairing`): `Mưa lớn cộng triều cường , Khu Nam ngập triền miên . Vậy có cách nào chống ngập không ? 🌧 ️ Dự án chống ngập 10 . 000 tỷ đồng với 6 cống ngăn triều : Bến Nghé , Tân Thuận , Phú Xuân , Mương Chuối , Cây Khô , Phú Định , v`
  - Gold: `(Bến Nghé | chống ngập | POS)` | Pred: `(Bến Nghé | ngập triền miên | NEG)`
- **Dòng `82`** (`wrong_ao_pairing`): `Tại khu vực Thanh Đa , phường Bình Quới , nước từ sông Sài Gòn tràn qua đê chắn , ồ ạt đổ vào khu dân cư , biến toàn tuyến đường thành sông .`
  - Gold: `(sông Sài Gòn | tràn qua đê chắn | NEG)` | Pred: `(Thanh Đa | tràn qua đê chắn | NEG)`

### `E5` — Polarity Confusion (NEG/NEU/POS)
- **Dòng `15`** (`near_o_wrong_pol`): `Tại TP. Hồ Chí Minh , Nhìn phát bik ngay ở đâu ngập mưa liền`
  - Gold: `(TP. Hồ Chí Minh | ngập mưa | NEU)` | Pred: `(TP. Hồ Chí Minh | ngập mưa liền | NEG)`
- **Dòng `111`** (`near_o_wrong_pol`): `Tại TPHCM , Người dân dùng bao cát ngăn nước tràn vào nhà .`
  - Gold: `(TPHCM | ngăn nước tràn vào nhà | POS)` | Pred: `(TPHCM | dùng bao cát ngăn nước tràn vào nhà | NEG)`

### `E6` — Empty-Sentence Hallucination / Missed
- **Dòng `10`** (`empty_missed_fn`): `Công trình có tổng mức đầu tư gần 7_800 tỷ đồng từ nguồn vốn ngân sách thành phố , giúp giải quyết tình trạng ô nhiễm , sạt lở và chống ngập triệt để cho khu vực phía Nam .`
  - Gold: `(Công trình | chống ngập triệt để | POS)` | Pred: `None`
- **Dòng `11`** (`empty_missed_fn`): `Mục tiêu lớn nhất của dự án là tiêu thoát nước và giảm ngập trực tiếp cho lưu vực rộng khoảng 470ha .`
  - Gold: `(dự án | tiêu thoát nước và giảm ngập trực tiếp | POS)` | Pred: `None`
