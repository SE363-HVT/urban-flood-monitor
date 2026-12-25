# BIÊN BẢN PHÂN XỬ ROUND 1 (`R1`) & NÂNG CẤP GUIDELINE `v2.1 → v2.2`

- **Ngày chốt phân xử:** `2026-12-25`
- **Phiên bản Guideline áp dụng khi chấm mù R1:** `v2.1`
- **Phiên bản Guideline nâng cấp cho R2:** **`v2.2`**
- **Quy mô mẫu (`N`):** `100` câu thật (`train/dev` only, `0 test` — từ `r1_blind_input.jsonl`, SHA-256: `3ff88bae8f451424d0cb422d42c0485d2241d46bc84720cc8ac38030973269f3`)
- **Người gán độc lập (AI Agent hỗ trợ + Human Recheck):**
  - Annotator A (`thuan`, ngày `2026-12-24`): `round_1/thuan/r1_thuan.txt` (SHA-256: `b03cf26ef943114eb8d4edbb9059a9c9f19f78343a32ca97637f063d1f984944`) + `r1_thuan.csv`
  - Annotator B (`hung`, ngày `2026-12-25`): `round_1/hung/r1_hung.txt` (SHA-256: `07a903f796ba193e2e397c5f8654cc468f57f81cc7060337859810533bef7198`) + `r1_hung.csv`
- **Tệp đầu ra chốt vòng R1:**
  - Biên bản phân xử chi tiết 33/33 câu: `round_1/r1_adjudication.csv` (SHA-256: `a490950b16fee1a9cdf9e7f5be5b67e2ca8dc21a5c3102b51d01645015b57aab`)
  - Đáp án vàng 100/100 câu: `round_1/r1_gold.txt` (SHA-256: `b87269848de93c8f9e372aad37045a5556edeeeb6dd7f63b3b889a744452fd4f`, `186` triplets: `148 NEG / 19 NEU / 19 POS`, `9` câu rỗng `[]`, Mean Op Len = `4.28` tok, `audit_index_integrity.py` **`ERROR = 0`**)

---

## 1. Kết Quả IAA Round 1 (`v2.1`, nêu `Triplet Strict F1` trước tiên)

| Vòng | Guideline | `N` | **`Triplet Strict F1`** | **`Triplet IoU≥0.5 F1`** | `Opinion Strict F1` | `Opinion IoU≥0.5 F1` | `Aspect Strict F1` | `Empty κ` | `Polarity κ` *(IoU≥0.5)* | Mean Op Len (Thuận / Hưng) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Stage-0 (Cũ) | `v1.0` | `200` | **`31.16%`** | `49.32%` | `39.91%` | *(chưa tách)* | `70.52%` | `0.7436` | `0.9048` *(relaxed)* | — |
| **`R1`** | `v2.1` | `100` | **`84.29%`** | `90.58%` | `89.36%` | `92.91%` | `93.10%` | `0.9357` | `0.9668` *(Strict `0.9596`)* | `4.36 / 4.29` |

- **Đánh giá Mốc Thầy:** Cả `Empty κ = 0.9357` và `Polarity κ = 0.9668` đều đạt mức **Cao (`≥ 0.80`)**.
- **Đánh giá Cổng Mục tiêu (`7/7` chỉ số PASS):** Đã vượt ngưỡng ngay vòng `R1`, tuy nhiên nhóm vẫn hoàn tất đủ 4 vòng (`R1→R4`) theo quy trình khóa Guideline và kiểm định trên `R4` có `25` câu `test`.
- **Mức đồng thuận cấp câu:** `67/100` (`67.0%`) khớp tuyệt đối từng chỉ số token; **`33/100`** câu lệch đã được 2 thành viên rà soát và phân xử dứt điểm (**21 câu chọn phương án Thuận / 12 câu chọn phương án Hưng**).

---

## 2. Top 3 Nguyên Nhân Lệch Biên Chính Trong Round 1 (`33` ca)

| Hạng | Nhóm nguyên nhân | Số câu | Tỷ lệ | Các mã mẫu tiêu biểu |
| :---: | :--- | :---: | :---: | :--- |
| **#1** | **Tách đa triplet phụ** (bổ ngữ thời lượng/so sánh mơ hồ, thông số triều, ẩn dụ `"thất thủ"`, chi tiết sinh hoạt nhẹ, thực thể hạ tầng phụ) | **`13`** | `39.4%` | `R1_002, 006, 009, 019, 022, 024, 033, 035, 046, 047, 052, 062, 091` |
| **#2** | **Biên Aspect & Nhân bản địa danh trong ngoặc** (tiền tố `TP/thành phố`, `hạ lưu`, tách giao lộ, phường trong ngoặc có nhân bản trục giao thông phụ hay không) | **`10`** *(6+4)* | `30.3%` | `R1_034, 041, 043, 045, 065, 075, 083, 085, 095, 099` |
| **#3** | **Cắt tỉa rìa trái/phải Opinion** (`có`, `giúp`, `MƯA LỚN`, `giờ tan làm`, `vượt qua biển nước`, vế liệt kê/khuyến cáo) | **`7`** | `21.2%` | `R1_059, 068, 070, 073, 081, 097, 100` |
| — | **Khác — Polarity & Empty Gate ngữ nghĩa** | **`3`** | `9.1%` | `R1_039, 040, 049` |

---

## 3. Tóm Tắt 5 Quy Ước Bổ Sung Nâng Cấp Guideline `v2.1 → v2.2`

1. **Luật `v2.2` #1 — Chuẩn hóa biên Aspect (6 ca: `R1_034, 043, 045, 075, 085, 095`):**
   - Cắt bỏ tiền tố hành chính (`phường / xã / quận / TP / thành phố`) trước tên địa danh (`TP Thủ Đức` → `Thủ Đức`) và định ngữ hướng dòng (`hạ lưu / thượng lưu`) trước sông (`hạ lưu sông Sài Gòn` → `sông Sài Gòn`).
   - Ưu tiên địa bàn cụ thể trong TP.HCM mới (NQ 1685, gồm `Bình Dương`, `BR-VT` cũ) thay vì lấy fallback `TP. Hồ Chí Minh`; không gán quận cũ đã giải thể (`quận 7`) khi đã có tên đường/phường.
   - Tách riêng 2 tuyến đường trong cụm giao lộ (`Giao lộ Tô Ngọc Vân - Linh Đông` → `Tô Ngọc Vân` và `Linh Đông`) phục vụ định vị GIS.
2. **Luật `v2.2` #2 — Địa danh hành chính trong ngoặc `( phường X )` / `( TP X )` (4 ca: `R1_041, 065, 083, 099`):**
   - Thống nhất áp dụng chặt **Mẫu 4 Cẩm nang**: tuyến đường nhận đủ các trục (ngập + giao thông + rút nước); phường/TP trong ngoặc chỉ nhận trục **ngập/rút vật lý chính**, không nhân bản trục giao thông phụ (`di chuyển khó khăn`, `xe chết máy`, `giao thông bị chia cắt`).
3. **Luật `v2.2` #3 — Tiết chế tách Triplet phụ & Chuẩn hóa Cổng 4-Check (13 ca):**
   - **KHÔNG tách lẻ:** bổ ngữ thời lượng/so sánh đứng riêng mơ hồ (`kéo dài nhiều ngày`, `kéo dài hơn`, `nặng hơn nhiều`), thông số đỉnh triều dính dấu `,` thập phân (`đạt đỉnh xấp xỉ 1 , 8m`) khi đã có cảnh báo lõi, nguyên nhân khí tượng thuần túy (`triều cường dâng cao`) gắn lên địa bàn, ẩn dụ báo chí trong ngoặc kép (`thất thủ`), chi tiết sinh hoạt/giao thông nhẹ rời ngữ cảnh (`ngủ trên võng`, `hơi đông xe`), cụm cuối câu bị cắt cụt lỗi crawl (`khó khăn h`).
   - **ĐƯỢC tách hợp lệ:** thực thể hạ tầng riêng gặp sự cố (`nắp cống | bung | NEG`), hậu quả sinh hoạt nghiêm trọng tự đứng vững thuộc Trục 2 (`sơ tán 113 người`), các mục tiêu chống ngập định lượng độc lập mang nhãn `POS` (`giảm 50 % thiệt hại do ngập lụt`), và câu hỏi thăm tình hình `NEU` độc lập ở đầu bài (`Tphcm | khu vực nào ko ngập | NEU`).
4. **Luật `v2.2` #4 — Mở rộng Bảng cắt tỉa rìa Opinion (7 ca: `R1_059, 068, 070, 073, 081, 097, 100`):**
   - Rìa trái cắt thêm: động từ đệm (`có` trước `nguy cơ`, `giúp` trước `giảm thiểu`), tác nhân thời tiết rìa trái (`MƯA LỚN`).
   - Rìa phải cắt thêm: mốc thời gian (`giờ tan làm`, `sau giờ làm`) và hình ảnh ví von dài ở đuôi (`vượt qua biển nước`).
   - Cụm liệt kê chủ thể ngắt bởi dấu `,` (`2 xe buýt , 2 ô tô con chết máy`) chọn vị từ lõi bao quát (`chết máy`); câu khuyến cáo 2 vế ngăn bởi `;` cùng trục `NEU` (`R1_081`) ưu tiên mệnh đề chính đầu tiên trước `;`.
5. **Luật `v2.2` #5 — Empty Gate theo Ngữ nghĩa – Ngữ cảnh (KHÔNG lọc cứng từ khóa) & Cực tính ca biên (3 ca: `R1_039, 040, 049`):**
   - **Empty Gate (Context-First):** Bắt buộc đọc trọn vẹn ngữ cảnh câu; **CẤM** lọc cơ học theo danh sách từ khóa cố định (`ngập/nước/triều/cống`) để tránh lọc oan câu có giá trị (như `"biến thành sông"`, `"lênh láng"`, `"rút sạch, khô ráo trở lại"`, `"khai thông hố ga"`, `"vận hành máy bơm"`). Chỉ gán `[]` khi cả nghĩa đen lẫn ngữ cảnh đều không có tín hiệu úng ngập/thoát nước/chống ngập/triều cường (như `R1_040`: kẹt xe giờ tan tầm + `thời tiết bất lợi` chung chung).
   - **Cực tính biên:** Hạ tầng dưới chuẩn an toàn tối thiểu (`thấp hơn mức tối thiểu 2m`) → **`NEG`**; bài báo tiêu đề phản biện/nghi vấn hiệu quả công trình kèm bất cập thực tế (`"CHỐNG NGẬP HAY 'ĐUỔI' NGẬP ?"`) → **`NEU`**.

---

## 4. Bước Tiếp Theo
- Cẩm nang đã được cập nhật lên **`v2.2`** tại `documents/dataset_pipeline_v2/CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md`.
- Sau khi đồng bộ GitHub (`origin/main`), cả 2 thành viên bắt đầu chấm mù độc lập **Round 2 (`R2`, `100` câu trong `round_2/r2_blind_input.jsonl`)** theo chuẩn **`v2.2`**.
