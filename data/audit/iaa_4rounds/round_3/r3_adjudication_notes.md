# BIÊN BẢN PHÂN XỬ ROUND 3 (`R3`) & ĐÓNG BĂNG GUIDELINE `v2.3 → v2.3-final`

- **Ngày chốt phân xử & đóng băng:** `2026-12-26`
- **Phiên bản Guideline áp dụng khi chấm mù R3:** `v2.3`
- **Phiên bản Guideline ĐÓNG BĂNG CỨNG sau phân xử R3:** **`v2.3-final`** *(KHÔNG chỉnh sửa luật trong suốt quá trình chạy kiểm định độc lập **Round 4** và chuẩn hóa GĐ `[6]`!)*
- **Quy mô mẫu (`N`):** `100` câu thật (`train/dev` only, `0 test` — từ `r3_blind_input.jsonl`, SHA-256: `513aabb8192a01a33e08518c67ad2189c16628c964011dba5c36a0bd995cd5b6`)
- **Người gán độc lập (AI Agent hỗ trợ + Human Recheck):**
  - Annotator A (`thuan`, ngày `2026-12-26`): `round_3/thuan/r3_thuan.txt` (SHA-256: `cec724271518d7c5e808d1c778e4e1d60a57da95cfb28397a0e3c47a4b28c5c4`) + `r3_thuan.csv`
  - Annotator B (`hung`, ngày `2026-12-26`): `round_3/hung/r3_hung.txt` (SHA-256: `17a9203dc05e2bf5a8d2c88a8d75c2531955a925e2178bfaa404ca251de2fd55`) + `r3_hung.csv`
- **Tệp đầu ra chốt vòng R3:**
  - Biên bản phân xử chi tiết 23/23 câu: `round_3/r3_adjudication.csv` (SHA-256: `cbc622e1bddd5792d8d904b907fb759d9cc387733b037884a486afc861ad95d0`)
  - Đáp án vàng 100/100 câu: `round_3/r3_gold.txt` (SHA-256: `3e6bcf23c655e8a99e09ef119e40eed98b79650f978b4cbb1d5339c0e8e25000`, `167` triplets: `122 NEG / 22 NEU / 23 POS`, `9` câu rỗng `[]`, Mean Op Len = `3.71` tok, max `10` tok, `audit_index_integrity.py` **`ERROR = 0`**)

---

## 1. Tiến Hóa Kết Quả IAA Qua 3 Vòng Hiệu Chuẩn (`Stage-0 → R1 → R2 → R3`, nêu `Triplet Strict F1` trước tiên)

| Vòng | Guideline | `N` | **`Triplet Strict F1`** | **`Triplet IoU≥0.5 F1`** | `Opinion Strict F1` | `Opinion IoU≥0.5 F1` | `Aspect Strict F1` | **`Empty κ`** | **`Polarity κ`** *(IoU≥0.5)* | Mean Op Len (Thuận / Hưng) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Stage-0 (Cũ) | `v1.0` | `200` | **`31.16%`** | `49.32%` | `39.91%` | *(chưa tách)* | `70.52%` | `0.7436` | `0.9048` *(relaxed)* | — |
| `R1` | `v2.1` | `100` | **`84.29%`** | `90.58%` | `89.36%` | `92.91%` | `93.10%` | `0.9357` | `0.9668` *(Strict `0.9596`)* | `4.36 / 4.29` |
| `R2` | `v2.2` | `100` | **`85.71%`** | `91.69%` | `86.19%` | `93.72%` | `99.12%` | `0.9572` | `1.0000` *(Strict `1.0000`)* | `4.03 / 4.17` |
| **`R3`** | **`v2.3`** | **`100`** | **`83.04%`** | **`91.81%`** | **`87.59%`** | **`92.70%`** | **`95.02%`** | **`1.0000`** | **`0.9851`** *(Strict `0.9812`)* | **`3.75 / 3.67`** |

- **Điểm nổi bật về hội tụ chất lượng sau 3 vòng hiệu chuẩn:**
  - **`Empty Rejection κ` đạt tuyệt đối `1.0000`** (`p_o = 100.0%`, `F1 = 100.0%`, `9/9` câu rỗng khớp 100%, **`0` câu `EMPTY_VS_NONEMPTY`** — xác nhận luật *Context-First Empty Gate* `v2.3` đã triệt tiêu hoàn toàn lệch lọc câu rỗng).
  - **`Triplet IoU≥0.5 F1` tăng đều 3 vòng liên tiếp và lập đỉnh `91.81%`** (`90.58% → 91.69% → 91.81%`); **`Opinion Strict F1` tăng lên `87.59%`** (`+1.40%` so với R2); **`Polarity κ = 0.9851`** (chỉ duy nhất `1` câu lệch cực tính `R3_019`).
  - **Giải thích dao động `Triplet Strict F1` (`85.71% → 83.04%`):** Biến động nằm trong sai số lấy mẫu tự nhiên ở vùng trần cao (`83%–86%`, vượt cổng `65%` tới `+18.04` điểm %, **PASS `7/7` cổng**); riêng 1 câu `R3_027` lệch đúng 1 chữ `có` (*`có khả năng bị ngập`* vs *`khả năng bị ngập`*) nhân trên `7` tuyến đường đã chiếm `7/25` triplet lệch Strict (`−4.09%` điểm Strict F1, trong khi `IoU = 0.80` vẫn đạt `IoU≥0.5`).
  - **Kết quả phân xử `23/23` câu lệch (`77/100` khớp tuyệt đối):** **17 câu chọn phương án Thuận / 6 câu chọn phương án Hưng** (`R3_014, R3_027, R3_040, R3_053, R3_076, R3_089`).

---

## 2. Phân Rã Nguyên Nhân Lệch Biên Trong Round 3 (`23` ca)

| Hạng | Nhóm nguyên nhân | Số câu | Tỷ lệ | Các mã mẫu |
| :---: | :--- | :---: | :---: | :--- |
| **#1** | **Chọn số lượng Triplet & Ý chính trọng tâm** (tách vế phụ, bóc lẻ `ngập` trong danh ngữ, vỏ hành động dài, chi tiết nghề nghiệp rời ngữ cảnh) | **`11`** | `47.8%` | `R3_010, 013, 014, 018, 035, 037, 039, 040, 046, 070, 074` |
| **#2** | **Cắt tỉa rìa trái / rìa phải Opinion** (`có` trước `khả năng`, `hầu như`, `chỉ`, `hàng chục hộ dân`, `hơn mọi năm`, `ĐI` trước `NHƯ KIẾN`, `xếp`) | **`7`** | `30.4%` | `R3_027, 034, 053, 061, 076, 081, 089` |
| **#3** | **Biên Aspect vùng phương hướng / hệ thống sông, Polarity mốc dự án & Câu hỗn hợp** | **`5`** | `21.7%` | `R3_019, 033, 064, 073, 075` |

---

## 3. Tóm Tắt 4 Vi-Quy Tắc Chốt Cuối Đóng Băng Thành `v2.3-final`

1. **Chốt `v2.3-final` #1 — Khóa rìa trái/phải Opinion (`R3_027, 034, 053, 061, 076, 089`):**
   - **Rìa trái cắt thêm:** mở rộng cắt động từ đệm **`có`** trước cả **`nguy cơ` và `khả năng`** (`có khả năng bị ngập` → `khả năng bị ngập`, đồng bộ `R3_027` với `R3_054` `khả năng ngập nặng` & `R1_019/070`; vẫn giữ `có thể`); cắt phó từ ước lượng mềm (`hầu như` trước `chết máy` — `R3_089`).
   - **Rìa trái giữ:** phó từ hạn chế đổi sắc thái bất cập (`chỉ được làm dở dang`, `chỉ ngập nhẹ` — `R3_061, 070`) và định lượng quy mô hộ dân/nhà cửa gắn trạng thái (`hàng chục hộ dân ngập sâu` — `R3_053`, nhất quán `R2_062`).
   - **Rìa phải cắt thêm:** cụm so sánh thời điểm (`hơn mọi năm`, đồng bộ `so với trước` — `R3_076`) và động từ dư gắn đuôi ví von (`ĐI` trước `NHƯ KIẾN` — `R3_034`).
2. **Chốt `v2.3-final` #2 — Biên Aspect vùng phương hướng & hệ thống sông (`R3_018, 073, 075`):**
   - Cắt cụm phương hướng chung không phải địa danh hành chính GIS (`khu nam`, `Tây Bắc thành phố` — `R3_018, 075`), giữ địa danh định vị chuẩn (`TP. HCM`, `Tân Sơn Nhất`).
   - Bảo toàn tên hệ thống lưu vực sông liên hợp viết bằng gạch nối (`sông Sài Gòn - Đồng Nai` — `R3_073`, đã cắt `vùng hạ lưu sông hệ thống`).
3. **Chốt `v2.3-final` #3 — Tiết chế tách & Xử lý mệnh đề chỉ đạo dài theo ngữ nghĩa (KHÔNG bỏ câu / KHÔNG cắt cụt theo số token) (`R3_010, 013, 014, 039, 040, 074`):**
   - Không bóc lẻ 1 chữ `ngập` nằm bên trong cụm danh từ (`điểm ngập`, `CANH NƯỚC NGẬP` — `R3_013, 040`); không tách vế nhận định chung chung bị ngắt dấu phẩy (`ảnh hưởng đến đời sống , sinh hoạt` — `R3_039`) hay chi tiết nghề nghiệp đời thường rời ngữ cảnh (`shipper phải tắt app` — `R3_074`).
   - **Làm rõ quy tắc chọn vế mục tiêu gọn cho câu chỉ đạo/giải pháp dài (`R3_014`):** **TUYỆT ĐỐI KHÔNG bao giờ gán rỗng `[]` hay cắt cụt máy móc một câu/span chỉ vì độ dài `≥ 10` hoặc `≥ 12` token.** Chỉ khi một mệnh đề dài gồm *phần vỏ hành động chung mở đầu* (`đảm bảo an toàn nhằm...`) nối với *vế mục tiêu trực diện đã trọn vẹn ngữ nghĩa ngập lụt* (`tránh xảy ra tai nạn khi ngập úng` — `8` tok), ưu tiên lấy trọn vế mục tiêu trực diện đó thay vì kéo dính phần vỏ hành động chung ở rìa trái; ngược lại, nếu toàn bộ cụm dài là 1 ý chính liền mạch bất khả phân (cắt đi sẽ mất nghĩa cốt lõi hoặc đảo cực tính), **BẮT BUỘC giữ nguyên**.
4. **Chốt `v2.3-final` #4 — Cực tính `POS / NEU` mốc tiến độ dự án & động từ phân loại quy chuẩn (`R3_019, 064, 081`):**
   - Mốc tiến độ hoàn thành / vận hành công trình chống ngập cụ thể (`chốt thời điểm hoàn thành`, `SẼ VẬN HÀNH`) → **`POS`** (`R1_007, R3_019`); không gán `POS` cho tên tiêu đề bài báo nêu vấn đề (`Lời giải căn cơ cho bài toán chống ngập` — `R3_064`).
   - Giữ động từ phân loại kỹ thuật ở rìa trái (`xếp mức ngập vừa` — `R3_081`) làm tín hiệu tường minh cho nhãn **`NEU`**.

---

## 4. Bước Tiếp Theo — Đóng Băng & Chạy Vòng Kiểm Định Cuối `Round 4`
- Cẩm nang đã được **ĐÓNG BĂNG CỨNG thành `v2.3-final`** tại `documents/dataset_pipeline_v2/CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md`.
- **Cấm sửa đổi bất kỳ quy tắc nào trong `v2.3-final`** trong suốt quá trình 2 thành viên chấm mù độc lập **Round 4 (`R4`, `100` câu trong `round_4/r4_blind_input.jsonl`: `60 train / 15 dev / 25 test`)** để đo chỉ số IAA khóa chuẩn khách quan công bố trong Báo cáo & Bài báo.
