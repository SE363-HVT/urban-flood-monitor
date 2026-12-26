# BIÊN BẢN PHÂN XỬ ROUND 4 (`R4 — CERTIFICATION`) & ĐÓNG GIAI ĐOẠN `[5]` (`4 × 100 = 400` CÂU)

- **Ngày chốt phân xử & đóng GĐ `[5]`:** `2026-12-26`
- **Phiên bản Guideline áp dụng khi chấm mù R4:** **`v2.3-final 🔒`** *(ĐÃ ĐÓNG BĂNG CỨNG sau Round 3 — **TUYỆT ĐỐI KHÔNG chỉnh sửa bất kỳ quy tắc nào** trong và sau Round 4 để giữ nguyên tính khách quan kiểm định!)*
- **Quy mô mẫu (`N`):** `100` câu thật phân tầng (**`60 train / 15 dev / 25 test`** — từ `r4_blind_input.jsonl`, SHA-256: `e3fbc89b560c9183405c512dccff22f2eeb00a6a65fc366249453a9f1da9d701`)
- **Người gán độc lập (AI Agent hỗ trợ + Human Recheck):**
  - Annotator A (`thuan`, ngày `2026-12-26`): `round_4/thuan/r4_thuan.txt` (SHA-256: `9c4cdf078cf4571420c28535001bc7384af9cfb95e8335fc1336efeb17bfa22d`) + `r4_thuan.csv`
  - Annotator B (`hung`, ngày `2026-12-26`): `round_4/hung/r4_hung.txt` (SHA-256: `fecf1d696e752456b3cf76414d5b89fd5d6e5908b34841bdf4b78c94b06b265c`) + `r4_hung.csv`
- **Tệp đầu ra chốt vòng R4 & tổng hợp GĐ `[5]`:**
  - Biên bản phân xử chi tiết 26/26 câu: `round_4/r4_adjudication.csv` (SHA-256: `2c921ceb3171ee60f58822fd9ed4db43821e96304100019b0f9e2d21c1f1222c`)
  - Đáp án vàng 100/100 câu: `round_4/r4_gold.txt` (SHA-256: `43df9a316ce0c78390e9a9eb0ea79589e10ec205ae89309951c2d97b9aac670c`, `175` triplets: `143 NEG / 17 NEU / 15 POS`, `8` câu rỗng `[]`, Mean Op Len = `3.81` tok, median `4.0`, max `10` tok, **`0.00%` Opinion chứa dấu phẩy**, `audit_index_integrity.py` **`ERROR = 0`**)
  - Tổng hợp số liệu 4 vòng (`400` câu): `iaa_4rounds_summary.json` & Hình 1 `iaa_4rounds_learning_curve.png`

---

## 1. Bảng Tiến Hóa IAA Hoàn Chỉnh (`Stage-0 → R1 → R2 → R3 → R4`, nêu `Triplet Strict F1` trước tiên)

| Vòng | Guideline | `N` | **`Triplet Strict F1`** | **`Triplet IoU≥0.5 F1`** | `Opinion Strict F1` | `Opinion IoU≥0.5 F1` | `Aspect Strict F1` | **`Empty κ`** | **`Polarity κ`** *(IoU≥0.5)* | Mean Op Len (Thuận / Hưng) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Stage-0 (Cũ) | `v1.0` | `200` | **`31.16%`** | `49.32%` | `39.91%` | *(chưa tách)* | `70.52%` | `0.7436` | `0.9048` *(relaxed)* | — |
| `R1` | `v2.1` | `100` | **`84.29%`** | `90.58%` | `89.36%` | `92.91%` | `93.10%` | `0.9357` | `0.9668` *(Strict `0.9596`)* | `4.36 / 4.29` |
| `R2` | `v2.2` | `100` | **`85.71%`** | `91.69%` | `86.19%` | `93.72%` | `99.12%` | `0.9572` | `1.0000` *(Strict `1.0000`)* | `4.03 / 4.17` |
| `R3` | `v2.3` | `100` | **`83.04%`** | `91.81%` | `87.59%` | `92.70%` | `95.02%` | `1.0000` | `0.9851` *(Strict `0.9812`)* | `3.75 / 3.67` |
| **`R4` (Chốt)** | **`v2.3-final 🔒`** | **`100`** | **`85.80%`** | **`92.61%`** | **`88.11%`** | **`94.41%`** | **`96.27%`** | **`0.9280`** | **`0.9578`** *(Strict `0.9528`)* | **`3.84 / 3.89`** |
| **TB 4 vòng (`R1–R4`)** | `v2.1 → v2.3-final` | `400` | **`84.71%`** | **`91.67%`** | **`87.81%`** | **`93.44%`** | **`95.88%`** | **`0.9552`** | **`0.9774`** | `4.00 / 4.01` |
| **Cổng dừng mục tiêu** | — | — | `≥ 65.0%` | `≥ 75.0%` | `≥ 70.0%` | `≥ 80.0%` | `≥ 85.0%` | `≥ 0.80` | `≥ 0.85` | **PASS `7/7` CỔNG!** |

- **Thành tựu nổi bật tại Vòng Khóa Chuẩn `R4` (`v2.3-final 🔒`):**
  - **Vượt tuyệt đối `7/7` Cổng Kiểm Định Khóa Chuẩn** với biên độ an toàn rất lớn (`+11.27` đến `+20.80` điểm % trên toàn bộ chỉ số Span/Triplet F1 và `+0.1078` đến `+0.1280` trên cả 2 chỉ số Cohen's $\kappa$).
  - **Lập kỷ lục cao nhất cả 4 vòng trên 3 chỉ số cốt lõi:** **`Triplet Strict F1 = 85.80%`** (`+54.64` điểm % so với Stage-0 `31.16%`), **`Triplet IoU≥0.5 F1 = 92.61%`** *(tăng đơn điệu liên tục qua cả 4 vòng: `90.58% → 91.69% → 91.81% → 92.61%`!)*, và **`Opinion IoU≥0.5 F1 = 94.41%`**.
  - **Độ dài Opinion ổn định & sạch tuyệt đối:** Mean Op Len hội tụ chặt (`3.84` vs `3.89` tok, chênh lệch chỉ `0.05` token); đáp án vàng `r4_gold.txt` đạt **`0.00%` (`0/175`) Opinion chứa dấu phẩy** (`Mean = 3.81` tok, max `10` tok).
  - **Kết quả phân xử `26/26` câu lệch (`74/100` khớp tuyệt đối):** **21 câu chọn phương án Thuận / 5 câu chọn phương án Hưng** (`R4_032, R4_062, R4_063, R4_082, R4_099`).

---

## 2. Kiểm Chứng Tổng Quát Hóa Trên Tập `test` Chưa Từng Lộ Diện (`pilot_manifest.json`)

Để loại bỏ hoàn toàn nguy cơ quá khớp Guideline vào tập hiệu chuẩn (`train/dev` ở `R1–R3`), phân rã hậu kiểm theo nguồn phân vùng trên `100` câu `R4` cho thấy **KHÔNG có bất kỳ sự sụt giảm đồng thuận nào trên tập `test` hoàn toàn mới (`n=25`)**:

| Phân vùng nguồn trong `R4` | Số câu (`n`) | **`Triplet Strict F1`** | **`Triplet IoU≥0.5 F1`** | `Sentence Exact Agreement` | Nhận xét |
| :---: | :---: | :---: | :---: | :---: | :--- |
| `train` | `60` | **`86.14%`** | `93.07%` | `45 / 60 (75.0%)` | Ổn định ở vùng trần cao |
| `dev` | `15` | **`85.25%`** | `88.52%` | `10 / 15 (66.7%)` | Nhỏ mẫu, vẫn vượt cổng `+20.25%` |
| **`test` (Unseen)** | **`25`** | **`85.39%`** | **`94.38%`** | **`19 / 25 (76.0%)`** | **Tổng quát hóa hoàn hảo (`IoU-50` & `Exact` cao nhất!)** |
| **Toàn bộ `R4`** | **`100`** | **`85.80%`** | **`92.61%`** | **`74 / 100 (74.0%)`** | **PASS tuyệt đối `7/7` cổng** |

---

## 3. Phân Rã Nguyên Nhân Lệch Biên Trong Round 4 (`26` ca)

| Hạng | Nhóm nguyên nhân | Số câu | Tỷ lệ | Các mã mẫu |
| :---: | :--- | :---: | :---: | :--- |
| **#1** | **Cắt tỉa rìa trái / rìa phải Opinion** (`việc`, `vượt`, `xuất hiện`, `trong nước`, `phải dắt/đẩy bộ`, `vẫn có thể tái diễn`, `những nhà bị`, dấu phẩy `,`) | **`11`** | `42.3%` | `R4_026, 036, 039, 040, 046, 058, 062, 071, 082, 099` *(+ `R4_016` biên kỹ thuật)* |
| **#2** | **Chọn số lượng Triplet & Ý chính trọng tâm** (tách trục cứu hộ/tai nạn, bỏ vế sinh hoạt chung chung, không gán sông `sông Sài Gòn`, giữ trục `bì bõm vượt dòng nước`, gom trục thủy văn) | **`8`** | `30.8%` | `R4_008, 032, 033, 037, 052, 057, 063, 065` |
| **#3** | **Biên Aspect tên dự án / địa danh tiền tố, Cực tính `NEU/NEG/POS` & Câu rỗng `[]`** | **`7`** | `26.9%` | `R4_007, 014, 038, 042, 060, 067, 092` |

---

## 4. Xác Nhận Khóa Chuẩn & Tổng Hợp Kho Vàng `400` Câu Giai Đoạn `[5]`

- **Tuyên bố đóng băng Guideline:** Toàn bộ `26` ca lệch trong `R4` đều giải quyết trọn vẹn bằng các quy tắc và tiền lệ đã có sẵn trong **`v2.3-final`**; **KHÔNG phát sinh luật mới, KHÔNG chỉnh sửa `CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md`**.
- **Tổng hợp kho đáp án vàng `400` câu (`r1_gold.txt` + `r2_gold.txt` + `r3_gold.txt` + `r4_gold.txt`):**
  - **Đồng thuận tuyệt đối ngay từ chấm mù:** `297 / 400` câu (`74.25%`); **`103 / 400` câu** đã được phân xử đồng thuận 2 người (`75` Thuận / `28` Hưng).
  - **Tổng số bộ ba vàng:** **`673` triplets** (`525 NEG [78.0%] / 81 NEU [12.0%] / 67 POS [10.0%]`) + **`40` câu rỗng `[]` (`10.0%`)**.
  - **Chất lượng biên:** Mean Opinion Length = **`3.97` token** (median `4.0`, max `12` tok); tỷ lệ Opinion chứa dấu phẩy chỉ **`1.04%` (`7/673`)** và giảm dần về **`0.00%` tại `R4`**; **`audit_index_integrity.py` đạt `ERROR = 0` trên cả 4/4 file vàng**.
- **Trạng thái Giai đoạn `[5]`:** **HOÀN TẤT 100% (`✅`)** — Sẵn sàng chuyển sang **Giai đoạn `[6]–[7]`** (*Chuẩn hóa Anti-Greedy `1,432` câu thật + Vá 5 ca drift Stage-0 + Kiểm định kép `dev_146` & `test_118` + Expert QC độc lập `200` câu `< 5%`*).
