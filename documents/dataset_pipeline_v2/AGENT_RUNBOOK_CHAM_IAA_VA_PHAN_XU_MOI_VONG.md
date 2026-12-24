# AGENT RUNBOOK — GÁN NHÁP MÙ, CHẤM IAA & PHÂN XỬ MỖI VÒNG (`4 × N = 100 = 400`)

> **Mục đích:** Hướng dẫn thực thi chuẩn dành riêng cho **AI Agent** trong dự án **RadiNet (Nhóm 09 — SE363)**.  
> Mỗi khi **Thuận** hoặc **Hưng** gõ:
> - *"Gán nháp mù vòng K giúp tôi (tôi là thuan / hung)"*, hoặc
> - *"Xong vòng K rồi, tính chỉ số IAA giúp tôi"*, hoặc
> - *"Họp phân xử xong vòng K rồi, chốt file gold giúp tôi"*,  
> Agent **bắt buộc đọc và thực thi chính xác từng bước trong file này**, không đoán đường dẫn, không bỏ sót chỉ số, và **KHÔNG bao giờ xóa hay ghi đè kết quả vòng trước**.

---

## 0. MÔI TRƯỜNG PYTHON, ĐƯỜNG DẪN BẤT BIẾN & PHIÊN BẢN GUIDELINE

- **Python venv bắt buộc:** `D:\SE363_RAWDATA\.venv\Scripts\python.exe` *(không dùng bare `python` / `python3`)*.
- **Quy ước người gán cố định:** Người A = **`thuan`** (Thuận) | Người B = **`hung`** (Hưng).
- **Quy ước phiên bản Guideline theo vòng (để ghi vào `r{k}_metrics.json` & `.csv`):**

| Vòng | `N` | `--guideline-version` | Split hygiene | Ghi chú |
| :---: | :---: | :---: | :--- | :--- |
| **`R1`** | `100` | `v2.1` | `train/dev` only (`0 test`) | Chẩn đoán lệch biên đầu tiên → sau phân xử cập nhật `v2.2` |
| **`R2`** | `100` | `v2.2` | `train/dev` only (`0 test`) | Siết cắt rìa & Cổng 4-Check → sau phân xử cập nhật `v2.3` |
| **`R3`** | `100` | `v2.3` | `train/dev` only (`0 test`) | Xử lý ngoại lệ cuối → sau phân xử **ĐÓNG BĂNG `v2.3-final`** |
| **`R4`** | `100` | `v2.3-final` | `60 train / 15 dev / 25 test` | **Kiểm định khóa chuẩn trên guideline đã đóng băng** |
| **`R5+`** *(nếu cần)* | `100` | `v2.4+` | Ghi rõ trong manifest | Chỉ thêm nếu `R4` chưa đạt cổng; **giữ nguyên R1–R4** |

- **Bản đồ đường dẫn bất biến:**

```text
data/audit/iaa_4rounds/
├── pilot_manifest.json                     # Metadata 400 câu (KHÔNG chứa nhãn gold)
└── round_{k}/                              # k = 1, 2, 3, 4
    ├── r{k}_blind_input.jsonl              # ĐẦU VÀO MÙ (100 dòng, chỉ pilot_id/record_id/text)
    ├── thuan/
    │   ├── r{k}_thuan.txt                  # Thuận nộp (SemEval-V2, 100 dòng)
    │   └── r{k}_thuan.csv                  # Tự sinh bởi compute_iaa_round.py (UTF-8-BOM)
    ├── hung/
    │   ├── r{k}_hung.txt                   # Hưng nộp (SemEval-V2, 100 dòng)
    │   └── r{k}_hung.csv                   # Tự sinh bởi compute_iaa_round.py (UTF-8-BOM)
    ├── r{k}_metrics.json                   # Tự sinh (SHA-256, timestamp, mọi chỉ số IAA)
    ├── r{k}_disagreements.csv              # Tự sinh để 2 bạn mở Excel họp phân xử
    ├── r{k}_adjudication.csv               # Bản đã điền đủ nhãn cuối & lý do (sau họp)
    ├── r{k}_gold.txt                       # Đáp án vàng 100 dòng (khớp 1-1 blind input)
    └── r{k}_adjudication_notes.md          # Top 3 nguyên nhân lệch & quyết định cập nhật luật

data/audit/v2_reannotation/                 # Bước 2 (GĐ [6]-[7]) sau khi khóa R4
├── queues/                                 # test_118.jsonl, dev_146.jsonl, train_part1_thuan_584.jsonl, train_part2_hung_584.jsonl, queue_manifest.json
├── thuan/                                  # test_118_thuan.jsonl, dev_146_thuan.jsonl, train_part1_thuan_done.jsonl
├── hung/                                   # test_118_hung.jsonl, dev_146_hung.jsonl, train_part2_hung_done.jsonl
└── adjudicated/                            # test_118_gold.jsonl, dev_146_gold.jsonl, qc_200_metrics.json
```

---

## 1. KỊCH BẢN 1 — GÁN NHÁP MÙ CHO VÒNG `K` (`100` CÂU)

**Kích hoạt khi người dùng nói:** *"Gán nháp mù vòng K giúp tôi, tôi là `thuan` (hoặc `hung`)"*.

### Quy tắc cách ly bắt buộc (vi phạm = hủy kết quả vòng đó!)
1. **CẤM ĐỌC** thư mục của người còn lại (`round_{k}/hung/` nếu đang làm cho `thuan`, và ngược lại).
2. **CẤM ĐỌC** `data/processed/aste_frozen_*` hoặc `master_frozen_12k7.jsonl` để dò nhãn cũ.
3. **CHỈ ĐƯỢC ĐỌC** 2 tệp:
   - `data/audit/iaa_4rounds/round_{k}/r{k}_blind_input.jsonl` (`100` dòng văn bản trắng)
   - `documents/dataset_pipeline_v2/CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md` (luật gán nhãn hiện hành)

### Quy trình 6 bước thực hiện (Prompt #1 chuẩn `N = 100`)
```text
Bước 1 — TÁCH TOKEN 0-BASED:
  - Tách câu đầu vào theo khoảng trắng (`tokens = text.split()`). Dấu câu đã tách sẵn.
  - TUYỆT ĐỐI KHÔNG sửa, thêm, bớt hay gộp bất kỳ ký tự/token nào của `text`.

Bước 2 — KIỂM TRA PHẠM VI (EMPTY GATE):
  - Nếu câu là quảng cáo, spam, meme không nói ngập/thoát nước, hoặc ngập ở tỉnh ngoài
    TP.HCM không liên quan → xuất `text####[]` và dừng.

Bước 3 — BÓC TÁCH ASPECT (LOCATION-ANCHORED):
  - Lấy đúng thực thể địa danh/hạ tầng/thủy văn (`đường`, `cầu`, `chợ`, `hầm chui`,
    `phường`, `sông/rạch`, `hệ thống thoát nước`, `cống`, `dự án chống ngập`,
    `TPHCM`/`TP. Hồ Chí Minh`/`Sài Gòn`).
  - Bảo toàn tiền tố hạ tầng (`cầu Bình Triệu`, `chợ Thủ Đức`, ...).
  - Cắt sạch giới từ & từ thừa đầu/đuôi. Liệt kê nhiều đường → tách thành các triplet riêng.
  - Tiền tố `Tại TP. Hồ Chí Minh , ...` khi không có địa danh con → Aspect `[1, 2, 3, 4]`.
  - CẤM gán `ùn tắc`, `nước dâng`, `trời mưa`, `tình trạng` làm Aspect.

Bước 4 — BÓC TÁCH OPINION (ANTI-GREEDY v2.1):
  - Giữ trọn 1 ý chính liền mạch bảo toàn cường độ/chiều sâu ngập. KHÔNG ép trần cứng
    <= 7 token nếu là 1 cụm vị từ liền mạch tự nhiên.
  - CẤM: (a) cắt cụt chỉ lấy chữ `ngập` khi có định lượng; (b) kéo lấn qua dấu `,` / `;`
    để ôm vế phụ/cảm thán.
  - Cắt rìa trái: mốc thời gian, liên từ (`khiến`, `làm`, `do`, `nên`, `nhưng`),
    cụm vỏ rỗng (`xảy ra tình trạng`), chủ ngữ lặp, trợ từ thừa (`phải`, `bị`, `được` khi sau đã rõ).
  - Chữ `nước` ở rìa trái: CẮT trước `ngập` (`nước ngập sâu` → `ngập sâu`);
    GIỮ khi thiếu sẽ tối nghĩa (`nước rút nhanh`, `nước tràn vào nhà`, `nước lênh láng`, `nước vẫn chưa rút`).
  - Cắt rìa phải: dấu câu, tiểu từ khẩu ngữ (`nha`, `nhé`, `luôn á`, `mọi người ơi`), vế bình luận phụ.
  - Câu dài đa vế: lặp nghĩa/cảm thán → giữ 1 ý chính mạnh nhất; khác trục thông tin
    (Mức độ ngập / Hậu quả giao thông / Phục hồi / Cảnh báo kỹ thuật) HOẶC đối lập cực tính
    (`NEG` + `POS`) → tách 2–3 triplet (Cổng 4-Check: độc lập trục, không chồng lấn,
    không chứa `,`/`;`, tối đa <= 3 Opinion/Aspect).

Bước 5 — GÁN POLARITY:
  - `POS`: nước rút, khô ráo, hết ngập, giảm ngập, khen thoát nước tốt, dự án hiệu quả.
  - `NEU`: dự báo, cảnh báo nguy cơ, mức báo động, quan trắc, câu hỏi thăm tình hình.
  - `NEG`: ngập thực tế, nước tràn vào nhà, xe chết máy, dắt bộ, ùn tắc do ngập, cống quá tải.

Bước 6 — REVERSE ASSERTION & XUẤT FILE:
  - Xuất đúng 100 dòng vào `data/audit/iaa_4rounds/round_{k}/{thuan|hung}/r{k}_{thuan|hung}.txt`
    đúng định dạng `<text_nguyên_văn>####[([a_start, ..., a_end], [o_start, ..., o_end], 'POL'), ...]`.
  - Dùng `scripts/span_helper.py` để kiểm tra chỉ số 0-based liên tục, trong `[0, len(tokens)-1]`,
    không chồng lấn, khớp nguyên văn, không có dấu `,`/`;` ở rìa/cắt ngang mệnh đề.
```

### Kiểm định & Bàn giao cho người dùng recheck (bắt buộc)
1. Chạy lệnh kiểm lỗi kỹ thuật (bắt buộc **`ERROR = 0`**):
   ```powershell
   D:\SE363_RAWDATA\.venv\Scripts\python.exe scripts/audit_index_integrity.py data/audit/iaa_4rounds/round_K/<who>/rK_<who>.txt
   ```
2. Xuất ngắn gọn **danh sách câu cần người dùng recheck kỹ** (đánh số dòng `R{k}_xxx`), gom 4 nhóm:
   - Mọi câu rỗng `[]`
   - Mọi câu có dấu `,` / `;` trong câu hoặc Opinion dài `>= 8` token
   - Mọi câu tách `>= 2` triplet
   - Mọi câu có nhãn `POS` (lớp hiếm)
3. **Nhắc người dùng ghi lại `Human Override Rate`** (số câu/triplet tự tay sửa sau khi recheck ÷ 100) để minh bạch với Thầy và phản biện Paper!

---

## 2. KỊCH BẢN 2 — TÍNH CHỈ SỐ IAA SAU KHI CẢ 2 NỘP XONG VÒNG `K`

**Kích hoạt khi người dùng nói:** *"Xong vòng K rồi, tính chỉ số IAA giúp tôi"*.

### Bước 1 — Tiền kiểm file & lỗi kỹ thuật
1. Kiểm tra tồn tại cả 2 tệp:
   - `data/audit/iaa_4rounds/round_{k}/thuan/r{k}_thuan.txt`
   - `data/audit/iaa_4rounds/round_{k}/hung/r{k}_hung.txt`
2. Xác nhận mỗi tệp đúng **`100` dòng** (khớp `r{k}_blind_input.jsonl`).
3. Chạy kiểm lỗi cho cả 2 tệp:
   ```powershell
   D:\SE363_RAWDATA\.venv\Scripts\python.exe scripts/audit_index_integrity.py data/audit/iaa_4rounds/round_K/thuan/rK_thuan.txt
   D:\SE363_RAWDATA\.venv\Scripts\python.exe scripts/audit_index_integrity.py data/audit/iaa_4rounds/round_K/hung/rK_hung.txt
   ```
   > **Nếu bất kỳ file nào có `ERROR > 0`:** DỪNG ngay, liệt kê chính xác số dòng + lý do lỗi để 2 bạn sửa trước — **KHÔNG** tự ý sửa nhãn của người gán!

### Bước 2 — Chạy script tính IAA & xuất đủ 3 loại minh chứng Thầy
```powershell
# Thay K (1..4) và <ver> (v2.1 | v2.2 | v2.3 | v2.3-final):
D:\SE363_RAWDATA\.venv\Scripts\python.exe scripts/dataset/compute_iaa_round.py --round K --guideline-version <ver>
```
*(Nếu người dùng cung cấp ngày gán riêng, thêm `--date-a YYYY-MM-DD --date-b YYYY-MM-DD`. Mặc định script tự lấy ngày sửa file.)*

Lệnh này tự tạo đủ **4 tệp** mà **KHÔNG xóa vòng trước**:
- `round_{k}/r{k}_metrics.json` (kèm SHA-256, `guideline_version`, `annotated_date`, `teacher_kappa_thresholds`, `certification_gate`)
- `round_{k}/r{k}_disagreements.csv` (UTF-8-BOM mở Excel phân xử)
- `round_{k}/thuan/r{k}_thuan.csv` (8 cột minh chứng: `ma_mau`, `record_id`, `nguoi_gan`, `text`, `nhan_doc_duoc`, `nhan_semeval_v2`, `ngay_gan`, `phien_ban_guideline`)
- `round_{k}/hung/r{k}_hung.csv` (tương tự cho Hưng)

### Bước 3 — Định dạng báo cáo Agent BẮT BUỘC trả lời cho người dùng
Đọc `round_{k}/r{k}_metrics.json` (cùng các file `round_1..{k-1}/r*_metrics.json` nếu đã có và mốc `data/audit/iaa_200_metrics.json`), sau đó trả lời đúng 5 mục:

1. **Bảng IAA đầy đủ — NÊU `Triplet Strict F1` TRƯỚC TIÊN** (đúng góp ý §3.1 của Thầy):
   - Các cột theo thứ tự: `Vòng` | `Guideline` | `N` | **`Triplet Strict F1`** | **`Triplet IoU≥0.5 F1`** | `Opinion Strict F1` | `Opinion IoU≥0.5 F1` | `Aspect Strict F1` | `Empty κ` | `Polarity κ (IoU≥0.5)` | `Mean Op Len (Thuận / Hưng)` | `Comma % (Thuận / Hưng)`.
   - Luôn có dòng mốc **Stage-0 (`v1.0`, `N=200`, `Triplet Strict = 31.16%`)** và mọi vòng trước (`R1..R{k-1}`) để thấy rõ đường cong học.
2. **Đánh giá 2 thang mốc song song:**
   - **Mốc Thầy (Mục 5):** `Empty κ` và `Polarity κ` (`HIGH_GE_0.8` = cao; `ACCEPTABLE_0.6_TO_0.8` = chấp nhận được; `BELOW_0.6_REVISE_GUIDELINE` = dưới 0,6, bắt buộc sửa guideline và gán vòng mới, giữ vòng cũ).
   - **Cổng Dừng Mục Tiêu R4:** Báo từng mục PASS/FAIL trong `certification_gate.checks` (`Triplet Strict ≥ 65%`, `Triplet IoU≥0.5 ≥ 75%`, `Aspect Strict ≥ 85%`, `Opinion Strict ≥ 70%`, `Opinion IoU≥0.5 ≥ 80%`, `Polarity κ ≥ 0.85`, `Empty κ ≥ 0.80`).
3. **Phân tích nhanh `r{k}_disagreements.csv`:**
   - Bảng đếm theo `diff_category` (`EMPTY_VS_NONEMPTY`, `TRIPLET_COUNT_DIFF`, `POLARITY_DIFF`, `OPINION_BOUNDARY_NEAR_MISS`, `OPINION_DIFF`, `ASPECT_DIFF`, `MIXED_DIFF`).
   - Trích **Top 3 nguyên nhân lệch biên phổ biến nhất** kèm **3–5 ví dụ cụ thể** (`pilot_id`, bản đọc được của Thuận vs. Hưng).
4. **Đề xuất hành động cho vòng kế tiếp:**
   - Nếu `K = 1` hoặc `K = 2`: đề xuất các quy ước cần bổ sung vào FAQ của Cẩm nang (`v2.1 → v2.2` hoặc `v2.2 → v2.3`).
   - Nếu `K = 3`: đề xuất bản sửa cuối cùng và **nhắc ĐÓNG BĂNG Guideline thành `v2.3-final` trước khi chạy `R4`**.
   - Nếu `K = 4` và PASS toàn bộ Gate: thông báo sẵn sàng sang **Giai đoạn `[6]` (`data/audit/v2_reannotation/queues/`)**. Nếu chưa PASS hoặc có `κ < 0.6`: giữ nguyên `R1–R4`, sửa guideline và chuẩn bị `R5`.
5. **Dòng Markdown sẵn copy** từ stdout của `compute_iaa_round.py` để dán vào bảng tổng hợp báo cáo.

---

## 3. KỊCH BẢN 3 — CHỐT FILE GOLD SAU KHI 2 BẠN HỌP PHÂN XỬ VÒNG `K`

**Kích hoạt khi người dùng nói:** *"Họp phân xử xong vòng K rồi, chốt file gold giúp tôi"*.

1. Xác định file phân xử đã điền (`round_{k}/r{k}_adjudication.csv`, hoặc `round_{k}/r{k}_disagreements.csv` nếu 2 bạn điền trực tiếp vào đó — nếu vậy sao chép sang `r{k}_adjudication.csv` để giữ nguyên bản gốc script xuất).
2. Kiểm tra **đủ 100% các dòng lệch** đều đã điền:
   - `gold_decision` (ai thắng / hợp nhất / sửa mới)
   - `gold_triplets_semeval_v2` (cú pháp tuple SemEval-V2 hợp lệ)
   - `adjudication_note` (**lý do phân xử** — bắt buộc theo Mục 5 của Thầy)
   Nếu còn dòng trống → dừng, liệt kê đúng các `pilot_id` còn thiếu để 2 bạn bổ sung.
3. Ghép toàn bộ dòng đồng thuận từ `round_{k}/thuan/r{k}_thuan.txt` + dòng đã phân xử từ `r{k}_adjudication.csv` theo đúng thứ tự `1..100` của `r{k}_blind_input.jsonl`, xuất ra **`data/audit/iaa_4rounds/round_{k}/r{k}_gold.txt`**.
4. Chạy kiểm lỗi xác nhận **`ERROR = 0`**:
   ```powershell
   D:\SE363_RAWDATA\.venv\Scripts\python.exe scripts/audit_index_integrity.py data/audit/iaa_4rounds/round_K/rK_gold.txt
   ```
5. Nhắc 2 bạn ghi ngắn **Top 3 nguyên nhân lệch** vào `round_{k}/r{k}_adjudication_notes.md`, cập nhật phiên bản Cẩm nang (nếu `K ≤ 3`) và chuyển sang vòng `K + 1` (hoặc sang Giai đoạn `[6]` nếu vừa hoàn tất `R4` đạt Gate).

---

## 4. QUY TẮC AN TOÀN CHUNG
- **Không bao giờ** xóa hoặc ghi đè `r{1..k-1}_metrics.json`, `r{1..k-1}_*.csv`, `r{1..k-1}_*.txt` của vòng trước.
- **Không bao giờ** tự ý sửa nhãn trong `thuan/r{k}_thuan.txt` hoặc `hung/r{k}_hung.txt` sau khi đã chạy `compute_iaa_round.py` khóa SHA-256 (nếu cần sửa lỗi kỹ thuật, báo rõ và chạy lại kèm ghi chú).
- **Không đụng** tới `data/audit/audit_200_*` và `data/processed/aste_frozen_*` (dữ liệu Stage-0 đóng băng).
