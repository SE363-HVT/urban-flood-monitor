# HƯỚNG DẪN THỰC HIỆN GIAI ĐOẠN `[6]` — CHUẨN HÓA ANTI-GREEDY `1,432` CÂU THẬT (`v2.3-final 🔒`)

> **Dành cho:** **Thuận (`thuan` + Agent A)** và **Hưng (`hung` + Agent B)** — Nhóm 09 RadiNet (SE363).  
> **Tiền đề đã khóa xong:** Giai đoạn `[5]` Pilot IAA 4 vòng (`4 × 100 = 400` câu thật) đã hoàn tất 100% (`R4` PASS `7/7` cổng, **`Triplet Strict F1 = 85.80%`**, `IoU≥0.5 = 92.61%`, `test Strict = 85.39%`, `ERROR = 0`).  
> **Luật duy nhất áp dụng (ĐÓNG BĂNG CỨNG — CẤM SỬA):** [`CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md`](CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md) (**`v2.3-final 🔒`**).  
> **Công cụ kiểm lỗi & tính IAA tự động:** [`scripts/dataset/validate_and_score_stage6.py`](../../scripts/dataset/validate_and_score_stage6.py).

---

## 1. TỔNG QUAN PHÂN VIỆC 3 ĐỢT (NHANH, CHUẨN KHOA HỌC, 0 XUNG ĐỘT GIT)

Mục tiêu GĐ `[6]` là chuẩn hóa đúng **`1,432 / 6,880` câu thật** bị gắn cờ `needs_anti_greedy_review` (có Opinion chứa dấu `,`/`;` hoặc dài `≥ 10` token) trong `data/audit/v2_reannotation/queues/` *(giữ nguyên `5,448` câu thật đã gọn sạch sẵn)*, sau đó **vá dứt điểm 5 ca drift Stage-0** và đo **Expert QC `< 5.0%`** ở GĐ `[7]` để đóng băng `master_v2_clean_12k7.jsonl`.

| Đợt | Tập dữ liệu (Đầu vào `queues/`) | Số câu | Người thực hiện | Đường dẫn lưu đầu ra (TUYỆT ĐỐI đúng tên!) | Hình thức nghiệm thu |
| :-: | :--- | :-: | :--- | :--- | :--- |
| **ĐỢT 1A**<br>*(LÀM NGAY)* | `queues/test_118.jsonl` | **`118`** | **Thuận + Agent A** *(độc lập)*<br>**Hưng + Agent B** *(độc lập)* | • Thuận: `thuan/test_118_thuan.jsonl`<br>• Hưng: `hung/test_118_hung.jsonl` | `--validate` (`ERROR=0`) → `--score-iaa --split test` → phân xử chốt **`adjudicated/test_118_gold.jsonl`** |
| **ĐỢT 1B**<br>*(LÀM NGAY)* | `queues/dev_146.jsonl` | **`146`** | **Thuận + Agent A** *(độc lập)*<br>**Hưng + Agent B** *(độc lập)* | • Thuận: `thuan/dev_146_thuan.jsonl`<br>• Hưng: `hung/dev_146_hung.jsonl` | `--validate` (`ERROR=0`) → `--score-iaa --split dev` → phân xử chốt **`adjudicated/dev_146_gold.jsonl`** |
| **ĐỢT 2A** | `queues/train_part1_thuan_584.jsonl` | **`584`** | **Thuận + Agent A** *(1 lượt)* | • Thuận: `thuan/train_part1_thuan_done.jsonl` | Chia từng lô ~100 câu + recheck kỹ + `--validate` (`ERROR=0`) |
| **ĐỢT 2B** | `queues/train_part2_hung_584.jsonl` | **`584`** | **Thuận + Agent A** *(1 lượt)* | • Thuận: `thuan/train_part2_thuan_done.jsonl` | Chia từng lô ~100 câu + recheck kỹ + `--validate` (`ERROR=0`) + **vá 5 ca drift Stage-0** |
| **ĐỢT 3**<br>*(GĐ `[7]`)* | Rút ngẫu nhiên `200` câu từ `train` Thuận đã làm | **`200`** | **Hưng + Agent B** *(hậu kiểm độc lập)* | • Hưng: `hung/qc_200_hung_review.jsonl`<br>• Chốt: `adjudicated/qc_200_metrics.json` | **`Expert QC Correction Rate < 5.0%`** → khóa **`master_v2_clean_12k7.jsonl`** & `aste_frozen_v2_*` |

> **Vì sao làm Đợt 1 (`test_118` → `dev_146`) trước?**
> 1. Cả hai bạn làm **song song ngay lập tức** (`264` câu, rất gọn) để khóa sạch tuyệt đối tập đánh giá (`test` & `dev`) kèm chỉ số IAA đối chứng đưa vào Paper!
> 2. Xong `test_118` & `dev_146`, **Hưng tạm rảnh tay** trong lúc Thuận chạy `train` (`1,168` câu), rồi Hưng nhảy vào làm **Expert QC độc lập `200` câu** ở Đợt 3 — cực kỳ khách quan (người QC khác hoàn toàn người gán `train`)!
> 3. **Lưu ý về 160 câu trùng với `R1–R4`:** Giữ nguyên toàn bộ `118` dòng của `test_118` và `146` dòng của `dev_146` (không bỏ sót dòng nào để khớp 1-1 `queue_id`). Khi chạy `--score-iaa`, script sẽ tự gắn cột `r4_gold_ref` ở bước phân xử để bảo đảm `100%` nhất quán với đáp án vàng `R4` (`v2.3-final`).

---

## 2. ĐỊNH DẠNG JSONL ĐẦU RA BẮT BUỘC (CHUẨN HÓA 100% CHO CẢ 2 AGENT)

Mỗi dòng trong file đầu ra (`*.jsonl`) là **1 JSON object trên 1 dòng duy nhất** (UTF-8, không thêm markdown/comment), theo **đúng thứ tự `1..N`** của file `queues/*.jsonl` tương ứng:

```json
{"queue_id": "Q_TEST_0001", "record_id": "master_00176", "master_line_idx": 176, "split": "test", "action": "SPLIT", "reason": "Tách 2 trục độc lập (Trục 1 ngập sâu + Trục 2 chật vật di chuyển), cắt dấu phẩy và chủ ngữ lặp 'người dân'.", "text": "Mưa lớn kéo dài những ngày qua khiến nhiều tuyến đường TP. HCM ngập sâu , người dân chật vật di chuyển Theo Phụ nữ mới Ảnh & Clip : Di Anh", "new_triplets_semeval_v2": [[[11, 12], [13, 14], "NEG"], [[11, 12], [18, 19, 20, 21], "NEG"]], "new_triplets_readable": [{"aspect": "TP. HCM", "aspect_indices": [11, 12], "opinion": "ngập sâu", "opinion_indices": [13, 14], "polarity": "NEG"}, {"aspect": "TP. HCM", "aspect_indices": [11, 12], "opinion": "chật vật di chuyển", "opinion_indices": [18, 19, 20, 21], "polarity": "NEG"}]}
```

### Quy ước 4 giá trị `action` (script sẽ tự kiểm tra tính nhất quán — sai sẽ báo lỗi ngay!):
| `action` | Khi nào chọn? | Điều kiện kiểm tra tự động |
| :---: | :--- | :--- |
| **`KEEP`** | Nhãn `v1` cũ **đã chuẩn 100% theo `v2.3-final 🔒`** (ví dụ Opinion dài `10` tok nhưng là 1 ý chính liền mạch tự nhiên, **không** chứa `,`/`;`, không thừa rìa, đúng Aspect & Polarity). | `new_triplets_semeval_v2` **phải giống hệt** `triplets_semeval_v2` cũ. |
| **`TRIM`** | Giữ cấu trúc đơn/cũ nhưng **cắt tỉa rìa thừa**, cắt bỏ vế phụ lặp nghĩa/cảm thán sau dấu `,`/`;`, hoặc chỉnh lại biên Aspect / nhãn Polarity theo `v2.3-final 🔒`. | `new_triplets_semeval_v2` **phải khác** `v1` và **không rỗng `[]`**. |
| **`SPLIT`** | Tách `1` Opinion `v1` tham lam gộp đa vế (ngăn cách bằng `,` / `;` / liên từ) thành **`2–3` triplet độc lập** đạt đủ **Cổng 4-Check `v2.3-final 🔒`** (khác trục thông tin hoặc đối lập cực tính). | `new_triplets_semeval_v2` **phải khác** `v1` và **không rỗng `[]`**. |
| **`REJECT`** | Đọc trọn ngữ cảnh (*Empty Gate Context-First `v2.3-final`*) xác định câu ngoài TP.HCM, spam/quảng cáo, hoặc không chứa tình trạng ngập/thoát nước/triều cường. | `new_triplets_semeval_v2` **bắt buộc bằng `[]`** và `new_triplets_readable` bằng `[]`. |

---

## 3. NGUYÊN TẮC KỶ LUẬT CHỐNG SAI SÓT (ĐỌC KỸ TRƯỚC KHI CHẠY AGENT!)

1. **Cách ly tuyệt đối ở Đợt 1 (`test_118` & `dev_146`):**
   - **CẤM** Agent của Hưng đọc thư mục `data/audit/v2_reannotation/thuan/` (và ngược lại!).
   - **CẤM** đọc `data/audit/iaa_4rounds/round_*/r*_gold.txt` khi đang làm `test_118` hoặc `dev_146` để bảo toàn tính độc lập 100%!
2. **KHÔNG mù quáng tin nhãn `v1` cũ:**
   - File `queues/*.jsonl` có sẵn `triplets_readable` (nhãn `v1`) để đối chiếu `KEEP/TRIM/SPLIT`, nhưng Agent **BẮT BUỘC đọc từng chữ của `text` từ đầu đến cuối** theo đúng **`CAM_NANG v2.3-final 🔒`** (kiểm tra cả Aspect: thiếu tiền tố `cầu/chợ/hầm chui/dự án`, sót tuyến đường liệt kê, Mẫu 4 phường trong ngoặc; kiểm tra Opinion: không dấu `,`/`;`, cắt rìa trái `có` trước `nguy cơ/khả năng`, `việc`, `xuất hiện`, `vượt`, `hầu như`, cắt rìa phải `trong nước`, `hơn mọi năm`; kiểm tra Polarity: `NEU` dự báo/chỉ đạo/thông số kỹ thuật vs `NEG` ngập thật vs `POS` tiến độ/vận hành/giải pháp hiệu quả).
3. **KHÔNG cắt cụt máy móc hay bỏ câu vì độ dài `≥ 10/12` token:**
   - Tuân thủ tuyệt đối chốt `v2.3-final` #3: chỉ ưu tiên chọn vế mục tiêu gọn khi câu chỉ đạo có vỏ hành động chung mở đầu; nếu toàn bộ cụm dài là 1 ý chính liền mạch bất khả phân thì **GIỮ NGUYÊN (`KEEP` hoặc `TRIM` sạch rìa)**.
4. **TUYỆT ĐỐI KHÔNG sửa ký tự nào của `text`** — mọi chỉ số phải tính bằng `tokens = text.split()` (`0`-based) và chạy Reverse Assertion bằng Python trước khi ghi file!
5. **BẮT BUỘC chạy lệnh tự kiểm lỗi đạt `ERROR = 0` + Human Recheck trước khi push:**
   - Recheck kỹ 4 nhóm: mọi câu `REJECT` (`[]`), mọi câu `KEEP` còn `≥ 10` token, mọi câu có nhãn `POS`/`NEU`, và mọi câu `SPLIT ≥ 3` triplet.
   - Chỉ `git add` file nằm trong thư mục của mình (`thuan/` hoặc `hung/`), **0 xung đột Git**!

---

## 4. LỆNH CHẠY CHUẨN CHO THUẬN, HƯNG & AGENT (COPY-PASTE CHẠY NGAY)

### 4.1. Prompt chuẩn giao cho Agent (áp dụng cho cả Thuận & Hưng)

> **Thay `<TÊN_BẠN>` = `thuan` hoặc `hung`; thay `<INPUT_QUEUE>` & `<OUTPUT_FILE>` theo bảng Mục 1**  
> *(Ví dụ Hưng làm `test_118`: `<TÊN_BẠN> = hung`, `<INPUT_QUEUE> = data/audit/v2_reannotation/queues/test_118.jsonl`, `<OUTPUT_FILE> = data/audit/v2_reannotation/hung/test_118_hung.jsonl`.)*

```text
VAI TRÒ: Bạn là Chuyên gia Kiểm định & Chuẩn hóa ASTE Ngập lụt Đô thị TP.HCM (RadiNet — GĐ [6]).
NGƯỜI GÁN: <TÊN_BẠN> (cách ly độc lập 100%, TUYỆT ĐỐI KHÔNG đọc thư mục của người còn lại và KHÔNG đọc r1..r4_gold.txt).

TỆP ĐƯỢC PHÉP ĐỌC:
1) Guideline ĐÓNG BĂNG DUY NHẤT: documents/dataset_pipeline_v2/CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md (v2.3-final)
2) Hướng dẫn GĐ [6]: documents/dataset_pipeline_v2/HUONG_DAN_THUC_HIEN_GIAI_DOAN_6_CHUAN_HOA_1432_CAU.md
3) Hàng đợi đầu vào: <INPUT_QUEUE>

NHIỆM VỤ:
- Đọc từng chữ và hiểu rõ ngữ cảnh của TỪNG CÂU trong <INPUT_QUEUE> (không tin mù quáng nhãn v1 cũ; kiểm tra đầy đủ Empty Gate Context-First, Aspect Location-Anchored & Mẫu 4, Opinion Anti-Greedy không dấu phẩy, Cổng 4-Check tách đa triplet, và Polarity NEG/NEU/POS theo đúng v2.3-final).
- Gán đúng 1 trong 4 hành động: KEEP | TRIM | SPLIT | REJECT kèm lý do ngắn gọn (<= 25 từ).
- TUYỆT ĐỐI KHÔNG sửa 1 ký tự nào của `text`. Tính chỉ số 0-based bằng Python (`tokens = text.split()`) và kiểm tra Reverse Assertion 100% khớp nguyên văn giữa `new_triplets_semeval_v2` và `new_triplets_readable`.
- Xuất đúng định dạng JSONL (đủ 100% số dòng theo đúng thứ tự queue_id) vào: <OUTPUT_FILE>
- Sau khi xuất, BẮT BUỘC chạy lệnh kiểm định tự động đạt ERROR = 0:
  D:\SE363_RAWDATA\.venv\Scripts\python.exe scripts/dataset/validate_and_score_stage6.py --validate <OUTPUT_FILE>
- Cuối cùng, tóm tắt thống kê (KEEP/TRIM/SPLIT/REJECT, Mean Op Len, Comma %, NEG/NEU/POS) và liệt kê các nhóm câu khó (REJECT, KEEP >= 10 tok, POS/NEU, SPLIT phức tạp) để tôi tự recheck trước khi chốt và push lên GitHub!
```

### 4.2. Lệnh PowerShell kiểm lỗi & chấm IAA tự động

```powershell
# 1) Tự kiểm tra 0 lỗi cho file vừa làm (bắt buộc chạy trước khi push!):
D:\SE363_RAWDATA\.venv\Scripts\python.exe scripts/dataset/validate_and_score_stage6.py --validate data/audit/v2_reannotation/thuan/test_118_thuan.jsonl
D:\SE363_RAWDATA\.venv\Scripts\python.exe scripts/dataset/validate_and_score_stage6.py --validate data/audit/v2_reannotation/hung/test_118_hung.jsonl

# 2) Khi CẢ 2 ĐÃ NỘP XONG test_118 (hoặc dev_146) -> Chạy 1 lệnh tính IAA & xuất bảng phân xử:
D:\SE363_RAWDATA\.venv\Scripts\python.exe scripts/dataset/validate_and_score_stage6.py --score-iaa --split test
D:\SE363_RAWDATA\.venv\Scripts\python.exe scripts/dataset/validate_and_score_stage6.py --score-iaa --split dev
```

---

## 5. MẪU TIN NHẮN COPY-PASTE GỬI THẲNG CHO HƯNG (ĐỂ BẮT ĐẦU NGAY!)

> *"Hưng ơi, Round 4 và cả GĐ `[5]` (400 câu IAA + Hình 1 đường cong học) đã chốt xong 100% và push lên GitHub rồi nha (`Triplet Strict R4 = 85.80%`, `test = 85.39%`, PASS `7/7` cổng)!*  
> *Giờ tụi mình sang luôn **GĐ `[6]`** nhé — mình đã push hướng dẫn chi tiết + script kiểm lỗi tự động lên repo rồi. Hưng `git pull origin main` về và chỉ cần mở đúng 2 file:*  
> *1. `documents/dataset_pipeline_v2/HUONG_DAN_THUC_HIEN_GIAI_DOAN_6_CHUAN_HOA_1432_CAU.md`*  
> *2. `documents/dataset_pipeline_v2/CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md` (`v2.3-final 🔒`, không sửa gì nữa!)*  
> *Phần việc của Hưng ở GĐ `[6]` cực gọn: làm **độc lập** 2 file đánh giá trước là **`test_118.jsonl` (118 câu)** → lưu `data/audit/v2_reannotation/hung/test_118_hung.jsonl` và **`dev_146.jsonl` (146 câu)** → lưu `data/audit/v2_reannotation/hung/dev_146_hung.jsonl` (mình cũng làm độc lập 2 file đó bên thư mục `thuan/`, tuyệt đối không nhìn bài nhau nhé!). Trong file hướng dẫn mục 4.1 có sẵn Prompt copy-paste cho Agent của Hưng + lệnh `validate_and_score_stage6.py --validate` tự bắt lỗi 0 sai sót. Hưng làm xong `test_118` thì push lên trước để tụi mình chấm IAA + chốt vàng `test` luôn, rồi nối tiếp `dev_146` nha! Toàn bộ `train` 1,168 câu mình sẽ lo, xong Hưng sẽ làm bước cuối là hậu kiểm Expert QC 200 câu để đóng băng Master v2!"*
