# BIÊN BẢN PHÂN XỬ ROUND 2 (`R2`) & NÂNG CẤP GUIDELINE `v2.2 → v2.3`

- **Ngày chốt phân xử:** `2026-12-26`
- **Phiên bản Guideline áp dụng khi chấm mù R2:** `v2.2`
- **Phiên bản Guideline nâng cấp cho R3:** **`v2.3`** *(sau phân xử R3 sẽ ĐÓNG BĂNG thành `v2.3-final` cho R4)*
- **Quy mô mẫu (`N`):** `100` câu thật (`train/dev` only, `0 test` — từ `r2_blind_input.jsonl`, SHA-256: `a9b2c93707e284331d0d6e6079ef9eb7f0edc9c02d3fd660c5be1e9d7677ab26`)
- **Người gán độc lập (AI Agent hỗ trợ + Human Recheck):**
  - Annotator A (`thuan`, ngày `2026-12-25`): `round_2/thuan/r2_thuan.txt` (SHA-256: `9f1831c465071c05c2e71f600fd94dbf4dff43f238c387ed0f2ec6f25ecfc2b1`) + `r2_thuan.csv`
  - Annotator B (`hung`, ngày `2026-12-26`): `round_2/hung/r2_hung.txt` (SHA-256: `ecccbf7b45714f0153b8866bd0c07cc539b802b0b06051fc8be9b3ba28989245`) + `r2_hung.csv`
- **Tệp đầu ra chốt vòng R2:**
  - Biên bản phân xử chi tiết 21/21 câu: `round_2/r2_adjudication.csv` (SHA-256: `d631127aeeaae106c2b50d34e29b4438af2e9ba8bc14115b8eed8f6e0d784783`)
  - Đáp án vàng 100/100 câu: `round_2/r2_gold.txt` (SHA-256: `3e96e00fb5b9173e4ead659c422f91ad42b5d8b3ad1b71d5f6c48aba91845454`, `145` triplets: `112 NEG / 23 NEU / 10 POS`, `14` câu rỗng `[]`, Mean Op Len = `4.04` tok, `audit_index_integrity.py` **`ERROR = 0`**)

---

## 1. Tiến Hóa Kết Quả IAA Qua Các Vòng (`Stage-0 → R1 → R2`, nêu `Triplet Strict F1` trước tiên)

| Vòng | Guideline | `N` | **`Triplet Strict F1`** | **`Triplet IoU≥0.5 F1`** | `Opinion Strict F1` | `Opinion IoU≥0.5 F1` | `Aspect Strict F1` | `Empty κ` | `Polarity κ` *(IoU≥0.5)* | Mean Op Len (Thuận / Hưng) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Stage-0 (Cũ) | `v1.0` | `200` | **`31.16%`** | `49.32%` | `39.91%` | *(chưa tách)* | `70.52%` | `0.7436` | `0.9048` *(relaxed)* | — |
| `R1` | `v2.1` | `100` | **`84.29%`** | `90.58%` | `89.36%` | `92.91%` | `93.10%` | `0.9357` | `0.9668` *(Strict `0.9596`)* | `4.36 / 4.29` |
| **`R2`** | `v2.2` | `100` | **`85.71%`** | **`91.69%`** | `86.19%` | **`93.72%`** | **`99.12%`** | **`0.9572`** | **`1.0000`** *(Strict `1.0000`)* | `4.03 / 4.17` |

- **Hiệu quả rõ rệt của Guideline `v2.2`:**
  - Số câu khớp tuyệt đối cả câu tăng từ **`67/100` (`67.0%`) → `79/100` (`79.0%`)** (giảm `36.4%` số câu lệch, từ `33` xuống còn **`21`** câu).
  - **`Aspect Strict F1` vọt từ `93.10%` → `99.12%`** (`0` câu `ASPECT_DIFF`); **`Polarity κ` đạt tuyệt đối `1.0000`** (`0` câu `POLARITY_DIFF`); **`Empty κ` tăng lên `0.9572`**.
  - Tỷ lệ Opinion chứa dấu `,`/`;` giảm xuống dưới `0.7%` ở cả 2 người (`0.67% / 0.66%` — chỉ duy nhất dấu `,` thập phân hợp lệ ở `R2_095`).
- **Kết quả phân xử `21/21` câu lệch:** **16 câu chọn phương án Thuận / 5 câu chọn phương án Hưng** (`R2_046, R2_047, R2_061, R2_062, R2_096`).

---

## 2. Top 3 Nguyên Nhân Lệch Biên Còn Lại Trong Round 2 (`21` ca)

| Hạng | Nhóm nguyên nhân | Số câu | Tỷ lệ | Các mã mẫu |
| :---: | :--- | :---: | :---: | :--- |
| **#1** | **Cắt tỉa rìa trái / rìa phải Opinion** (`đã`, `đang`, `tập trung`, `thường xuyên`, `có thể làm`, `bốn ngày`, `trong dòng nước`) | **`10`** | `47.6%` | `R2_036, 037, 038, 048, 051, 061, 063, 066, 090, 091` |
| **#2** | **Hạ tầng định danh rõ, phân tầng đa địa danh & Empty Gate ngữ nghĩa** | **`6`** | `28.6%` | `R2_072, 076, 080, 086, 092, 096` |
| **#3** | **Chọn lõi Opinion tối ưu cho mô hình & tránh cụm danh từ chỉ vị trí** | **`5`** | `23.8%` | `R2_046, 047, 050, 062, 070` |

---

## 3. Tóm Tắt 3 Nhóm Quy Ước Nâng Cấp Guideline `v2.2 → v2.3`

1. **Luật `v2.3` #1 — Khóa chặt rìa trái/phải Opinion (10 ca):**
   - **Rìa trái cắt thêm:** trợ từ thời thể không đổi cực tính (`đã`, `đang` — `R2_036, 048, 063`), động từ dẫn nhẹ (`tập trung` trước `xử lý` — `R2_037, 051`), trạng từ tần suất trước khuyến cáo (`thường xuyên` — `R2_038`), cụm gây khiến thừa (`có thể làm` khi sau đã có `nguy cơ` — `R2_066`).
   - **Rìa trái GIỮ:** định lượng thời lượng ngập kéo dài (`bốn ngày ngập liên tiếp` — `R2_061`, khác với mốc giờ thời điểm như `sáng nay`) và cụm giải pháp + mục tiêu liền mạch không dấu phẩy (`nạo vét để giảm ngập` — `R2_090`).
   - **Rìa phải cắt thêm:** cụm bối cảnh lặp sau hành động đã trọn nghĩa (`trong dòng nước` sau `chật vật di chuyển` — `R2_091`).
2. **Luật `v2.3` #2 — Chọn lõi Opinion tối ưu cho mô hình & chống danh từ chỉ vị trí (5 ca):**
   - Không tách thêm chữ `ngập` nằm trong cụm danh từ vị trí (`vào khu vực ngập`) nếu câu đã có hậu quả lõi (`thủy kích` — `R2_046`); tuyệt đối không gán cụm danh từ chỉ vị trí (`hàng loạt điểm ngập`) làm Opinion (`R2_070`, giữ `ngập | NEG`).
   - Ưu tiên mô tả cường độ ngập cụ thể (`Nhiều căn nhà chìm sâu` > `ngập` trơn — `R2_062`) và ưu tiên hậu quả vật lý trực tiếp tại hiện trường (`sóng đánh lật hết rào chắn` + `nước tràn vào hàng quán` — `R2_047`).
   - Trong tin dự báo `NEU`, ưu tiên cụm mang tín hiệu dự báo tường minh (`dự báo đạt đỉnh` + `vượt báo động 3 từ 10 - 29 cm` — `R2_050`), **không** tách rời cụm định lượng chiều sâu ngập mất chữ `nguy cơ` (`ngập sâu 40 - 60 cm`) gán `NEU` vì dễ gây nhiễu ranh giới `NEG/NEU` khi huấn luyện mô hình.
3. **Luật `v2.3` #3 — Thực thể hạ tầng định danh rõ, mở rộng phân tầng Mẫu 4 & diễn giải sâu Empty Gate Context-First (6 ca):**
   - **Hạ tầng `INFRASTRUCTURE_DRAINAGE`:** Chỉ gán thực thể có định danh cụ thể (`nắp hố ga`, `nắp cống`, `hệ thống thoát nước`, `hệ thống cống`, `trạm bơm`, `dự án chống ngập`); **không** gán danh từ chung trơ trọi (`hệ thống` — `R2_092`).
   - **Mở rộng quy tắc phân tầng Mẫu 4:** Không chỉ địa danh trong ngoặc, mà cả địa danh hành chính (`LOCATION_ADMIN`: `Bình Hưng, Bình Chánh, Quận 8` — `R2_096`) khi liệt kê cùng tuyến đường (`Quốc lộ 50`), hoặc hai tuyến đường định vị nút giao của công trình (`Nguyễn Văn Linh, Nguyễn Hữu Thọ` của `hầm chui HC1` — `R2_080`) **chỉ nhận trục ngập vật lý chính**, không nhân bản trục giao thông phụ; câu liệt kê nhiều tuyến đường giữ 2 trục chính (`ngập` + `chết máy`, tránh phình 12 triplets — `R2_086`).
   - **Context-First Empty Gate (mô tả kỹ tránh lọc oan theo từ khóa):** Làm rõ vì sao `R2_072` (*xe bị chết máy đơn lẻ trên đường Nguyễn Bình*) là `[]` — **không phải vì thiếu 4 từ khóa** `ngập/nước/mưa/triều`, mà vì **toàn bộ ngữ cảnh câu không hề hàm chứa bất kỳ dấu hiệu úng ngập/thoát nước nào** (xe chết máy đơn lẻ có thể do hỏng máy/hết xăng bình thường); đặt ngay bên cạnh các ví dụ **BẮT BUỘC GIỮ NHÃN** dù không có 4 từ khóa đó (như *"biến thành sông, xe chết máy hàng loạt"*, *"lênh láng, lội bì bõm"*, *"khô ráo trở lại"*, *"khai thông các hố ga"*).

---

## 4. Bước Tiếp Theo
- Cẩm nang đã được cập nhật lên **`v2.3`** tại `documents/dataset_pipeline_v2/CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md`.
- Sau khi đồng bộ GitHub (`origin/main`), cả 2 thành viên bắt đầu chấm mù độc lập **Round 3 (`R3`, `100` câu trong `round_3/r3_blind_input.jsonl`)** theo chuẩn **`v2.3`** → phân xử ngoại lệ cuối và **ĐÓNG BĂNG `v2.3-final`** cho **Round 4**!
