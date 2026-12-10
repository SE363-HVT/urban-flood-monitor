# QUY TRÌNH CHUẨN BÁO CÁO BÀI BÁO TÀI NGUYÊN DỮ LIỆU ASTE (THEO CHUẨN POLISH-ASTE & QUY TRÌNH 12 GIAI ĐOẠN)

> **Dự án:** RadiNet — Khai phá Bộ ba Khía cạnh – Ý kiến – Cảm xúc (ASTE) cho Giám sát Ngập lụt Đô thị TP.HCM  
> **Ngày biên soạn:** 09/12/2026  
> **Mục đích:** Chuẩn hóa quy trình xây dựng, kiểm định chất lượng (QA/QC), trích dẫn học thuật và trình bày **§3–§4** trong bài báo đóng góp bộ dữ liệu (*Resource / Dataset Paper*), đối chiếu trực tiếp với chuẩn thực hành quốc tế.  
> **Tài liệu liên kết:** [KE_HOACH_XU_LY_REVIEW_VA_HOAN_THIEN_BAI_BAO_ASTE.md](../KE_HOACH_XU_LY_REVIEW_VA_HOAN_THIEN_BAI_BAO_ASTE.md)

---

## Nhận Định Tổng Quan (Verdict)

- **Điểm đã đạt chuẩn quốc tế:** Định dạng tệp (`sentence####[(aspect_idx, opinion_idx, POL)]`) và tư duy vệ sinh phân vùng (*split hygiene* — dời toàn bộ synthetic khỏi `dev`/`test`) đã tuân thủ đúng chuẩn cộng đồng ASTE.
- **Điểm chưa đạt chuẩn & thiếu bằng chứng QA:** Quy chuẩn schema gán nhãn (Aspect địa danh vs. hạ tầng, độ dài Opinion), cách xử lý nguồn tin (`#vnexpress #vnego`), và **bộ bằng chứng đảm bảo chất lượng (IAA, khử trùng lặp gần giống, bản quyền/cấp phép, tỷ lệ chấp nhận dữ liệu tổng hợp)** hiện còn thiếu — đây mới là thứ phản biện của một *resource paper* soi đầu tiên, không phải con số F1.
- **Bài báo mẫu tốt nhất để học cấu trúc:** **Polish-ASTE (LREC 2024)** — một bài báo công bố bộ dữ liệu ASTE cho ngôn ngữ mới nơi các mô hình cũng chỉ đạt **45–46 F1**, và nhóm tác giả đã bảo vệ thành công mức điểm thấp đó như bằng chứng cho độ khó thực chất của bộ dữ liệu. Bối cảnh của **RadiNet (`48.98` Strict F1)** gần như trùng khớp hoàn toàn với Polish-ASTE.

---

## Phần 1: Thẩm Định Pipeline Hiện Tại So Với Chuẩn Thực Hành Quốc Tế (13 Tiêu Chí)

| # | Giai đoạn | Chuẩn thực hành quốc tế (nguồn tham chiếu) | Hiện trạng của RadiNet & Hành động |
| :-: | :--- | :--- | :--- |
| **1** | **Định dạng tệp (Format)** | `sentence####[(aspect_idx, opinion_idx, POL)]`, tương thích hoàn toàn với `SemEval-Triplet-data` | ✅ **Đã tương thích** — có thể chạy thẳng các mô hình GTS / Span-ASTE / EPISA / BMRC mà không cần sửa parser. |
| **2** | **Định nghĩa Aspect** | Aspect là **thuộc tính/đặc tính của đối tượng được đánh giá**, không phải địa điểm; chỉ gán toàn bộ đối tượng khi không có khía cạnh mịn hơn (*Polish-ASTE*) | 🚩 `[5,6] = "TP HCM"` là **địa danh**, không phải aspect theo SemEval truyền thống. **Đã chốt Phương án 1A:** Đổi tên/định nghĩa rõ là *Location-Anchored Flood Impact Triplets*, trích dẫn Polish-ASTE như điểm điều chỉnh có chủ đích theo miền thiên tai + audit 200 mẫu (nếu drift hạ tầng $> 10\%$ thì gán lại). |
| **3** | **Ranh giới Opinion** | **Span ngắn nhất vẫn bảo toàn đầy đủ cường độ cảm xúc** (*Polish-ASTE*) | 🚩 `[7..13]` dài 7 token vắt qua dấu phẩy và 2 mệnh đề → đây chính là nguyên nhân khiến `Opinion F1 = 53.74%`. **Đã chốt Phương án 2A:** Ghi rõ quy tắc *Maximal-Evidence Impact Span* trong §3 + báo cáo song song **Strict F1 (chính)** và **Boundary-Relaxed/IoU F1 (phụ)** *(cân nhắc thử nghiệm chẩn đoán tách dấu phẩy nếu cần tăng Opinion F1)*. |
| **4** | **Độ sạch văn bản & Nguồn tin** | *Polish-ASTE* **gắn cờ và loại thông cáo báo chí** khỏi tập đánh giá người dùng, phát hành riêng như tập ngoài miền (*out-of-domain*) | 🚩 `# vnexpress # vnego` vẫn nằm trong văn bản (`12.2%–15.2%` câu); chưa tách cờ báo chí (`39.4%`) vs. mạng xã hội (`60.6%`). **Khắc phục:** Tách hashtag sang metadata + gắn cờ phân tập `news` vs. `social`. |
| **5** | **Dữ liệu Synthetic trong Eval** | Tuyệt đối không đưa vào `dev`/`test`; phải kiểm chứng tính bảo toàn nhãn (*label preservation*) trước khi dùng (*LLM-Agent Data Gen 2026*) | ✅ Đã sửa từ v3 → `aste_real_eval_syn_train` (v4). **Cách báo cáo chuẩn:** Ghi rõ như một **nhật ký thay đổi giao thức (*protocol changelog*)**, minh bạch thay vì giấu lịch sử v3. |
| **6** | **Độ ổn định phân vùng (Split Stability)** | Khóa cứng ID phân vùng công khai (`split_ids.json`); kiểm toán trùng lặp gần giống `train ↔ test` (*SplitGuard 2026*) | ⚠️ Tập test đã đổi từ `708` → `688` (và kiểm tra thực tế phát hiện `537/688` câu nằm trong `v3_train`). **Khắc phục:** Khóa cứng 1 tập 688 duy nhất + xuất `split_ids.json` + SHA-256 + kiểm toán near-duplicate. |
| **7** | **Khử trùng lặp (Deduplication)** | Loại trùng khớp tuyệt đối + gần trùng trước khi chia tập (*Lee et al., ACL 2022*; *Vi-AbSQA* dùng TF-IDF similarity) | ❓ Cần công bố rõ thuật toán & ngưỡng dedup (MinHash / TF-IDF $\ge 0.90$) cùng số lượng bản ghi bị loại trước chia tập. |
| **8** | **Độ đồng thuận (IAA)** | Dùng **Pairwise F1 cho ranh giới span**, chỉ dùng **Cohen's $\kappa$ cho nhãn cực tính Polarity** (kèm biến thể hiệu chỉnh ngẫu nhiên cho chuỗi *ACL 2024*) | ❓ Bắt buộc bổ sung đợt chấm độc lập bằng 2 người thật trên 200 câu văn bản trắng (không dùng daemon AI / pre-label). |
| **9** | **Huấn luyện người gán nhãn** | Chạy các vòng thí điểm lặp (*pilot rounds*) tới khi vượt ngưỡng đồng thuận (*UIT-ViSD4SA*: 4 vòng → $>80\%$ F1; *Vi-AbSQA*: 5 vòng) | ❓ Cần báo cáo số vòng huấn luyện, cấu hình đội gán nhãn và đường cong đồng thuận qua các vòng. |
| **10** | **Kiểm định chuyên gia (Expert QC)** | Chuyên gia rà soát đầu ra gán nhãn; *Polish-ASTE* ghi nhận tỷ lệ chỉnh sửa **$<5\%$** số mẫu | ❓ Cần thống kê và báo cáo rõ **tỷ lệ chỉnh sửa (% correction rate)** của chuyên gia sau vòng gán nhãn chính. |
| **11** | **Câu rỗng (`[]`, không có triplet)** | *Polish-ASTE* **loại các câu không có triplet khỏi tập huấn luyện** | ⚠️ RadiNet giữ lại câu rỗng (`9.88%` ở test) và có chỉ số **Empty-Rejection F1**. Cần nêu rõ quyết định giữ câu rỗng để phục vụ lọc nhiễu thực tế ngoài hiện trường (quảng cáo, tin ngoài TP.HCM, meme). |
| **12** | **Cấp phép & Phát hành (Licensing)** | Giấy phép mở + GitHub + **Zenodo DOI**; *Odia-Triplet* công khai tập con và cấp phần còn lại theo yêu cầu nghiên cứu | ❓ Do `39.4%` dữ liệu thật có nguồn từ báo chí (VnExpress, Dân Trí...), bắt buộc có tuyên bố bản quyền và cơ chế phát hành hợp pháp (ví dụ: trích đoạn ngắn / URL + ID + offset nhãn / giấy phép phi thương mại). |
| **13** | **Tài liệu hóa bộ dữ liệu (Documentation)** | Đính kèm **Datasheets for Datasets** + **Data Statements for NLP** (theo hướng dẫn v2) ở Phụ lục | ❓ Chi phí thấp nhưng tạo thiện cảm cực lớn với hội đồng phản biện tài nguyên (LREC-COLING / ACL / TALLIP). |

---

## Phần 2: Ngân Hàng Tài Liệu Tham Khảo Nên Trích Dẫn (Phân Theo Công Dụng Trong Bài Báo)

### Nhóm A — Bài báo mẫu về xây dựng tài nguyên ASTE (học trực tiếp cấu trúc §3)

| Bài báo | Lý do trích dẫn & Cách vận dụng |
| :--- | :--- |
| **Polish-ASTE** (*LREC 2024*) ★ | **Mẫu cấu trúc số 1:** Toàn bộ pipeline (Doccano, guideline chuyên gia, Q&A, tỷ lệ sửa QC $<5\%$, chấm lại 50 mẫu đo IAA 78%, giấy phép CC BY-SA, định dạng tương thích SemEval tiếng Anh, trung bình 10 lần chạy, chia 60/20/20, và mục **FAQ bảo vệ điểm F1 thấp 45–46%**). |
| **Odia-Triplet / Odia-TriGCN** (*TALLIP 25(11), 2026*) ★ | Bộ ngữ liệu bộ ba ngôn ngữ ít tài nguyên, 5 miền, đội sinh viên gán nhãn, tuyên bố đạo đức, lưu ý về dữ liệu tổng hợp, và tiền lệ **phát hành một phần (*partial release*)**. |
| **MuSe-CarASTE** (*ESWA 2025*) | Tham chiếu độ mịn đa khía cạnh / đa ý kiến và cách báo cáo phần trăm đồng thuận. |
| **Domain-Expanded ASTE** (*2024*) | Biện minh cho **mở rộng miền ứng dụng (*domain expansion*)** như một đóng góp khoa học độc lập — khớp chính xác định vị miền ngập lụt đô thị của RadiNet. |
| **OATS** (*2024*) | Mẫu báo cáo quy trình gán nhãn, IAA và bảng thống kê ngữ liệu. |
| **ACOS** (*ACL 2021*) | Quy chuẩn biểu diễn khía cạnh / ý kiến hàm ẩn (`null` / `IMPLICIT`). |
| **Automatic Chinese ASTE Construction** | Dùng khi cần biện minh cho quy trình xây dựng/tiền gán nhãn bán tự động có kiểm duyệt. |

### Nhóm B — Bài báo mẫu tiếng Việt (Bắt buộc trích dẫn trong §2 & §3)
- **Vi-AbSQA** (*TALLIP 2024*): 5 vòng gán nhãn, $\kappa = 0.81$, phân tầng lặp 7/1/2, mốc chuẩn ASTE nhà hàng tiếng Việt (`69.44` F1 bằng ViT5-large).
- **UIT-ViSD4SA** (*PACLIC 2021*): Đường cong huấn luyện F1 của người gán nhãn (4 vòng → $>80\%$ F1), sử dụng chỉ số mức ký tự (*character offsets*).
- **ViTASA** (*CSL 2025*) & **ViTASD**: Chuẩn đối chiếu ABSA/TASD tiếng Việt trên nhiều miền (`41.12 / 52.64 / 61.77` F1).
- **UIT-ViCTSD** & **ViHSD**: Tiền lệ tổ chức nhóm 3 người gán nhãn tiếng Việt trên dữ liệu mạng xã hội.

### Nhóm C — Các bộ dữ liệu ABSA ngôn ngữ ít tài nguyên khác (Khối Related Work sẵn dùng)
- **BAN-ABSA** (Bengali), **Bangla ABSA** (*Data in Brief 2024*), **Telugu ABSA** (*LREC 2020*), **Urdu ABSA** (*AACL SRW 2020*), **MABSA** (Malayalam, *Data in Brief 2023*), **Odia Benchmark** (*COLING 2025*), **Code-Mixed ABSA** (*CSL 2025*).

### Nhóm D — Chuẩn QA, IAA & Tài liệu hóa bộ dữ liệu
- **Data Statements for NLP** (*Bender & Friedman, TACL 2018*) + **Data Statements Writing Guide v2**
- **Datasheets for Datasets** (*Gebru et al.*)
- **Artstein & Poesio** (nền tảng lý thuyết IAA); **Braylan & Lease** (đồng thuận cho nhãn cấu trúc phức tạp); **Chance-Corrected Sequence Agreement** (*ACL 2024*); **IAA Metric Selection** (*LREC 2026*).

### Nhóm E — Khử trùng lặp & Kiểm toán rò rỉ dữ liệu
- **Lee et al.** (*Deduplicating Training Data Makes LMs Better*, ACL 2022)
- **SplitGuard** (*2026* — kiểm toán trùng lặp gần giống giữa tập train và tập eval)

### Nhóm F — Quản trị dữ liệu tổng hợp (Cho 5,869 mẫu synthetic của RadiNet)
- **Label-Consistent Data Generation with LLM Agents** (*2026*): mô hình tác tử sinh + tác tử kiểm chứng (*generator + verifier*), thước đo *label preservation*, đối sánh với prompt tương đương.
- **Hellwig et al.** (tăng cường dữ liệu ABSA bằng LLM); **Reliability-Aware Semantic-Preserved Augmentation**; **Turkish ABSA Augmentation Evaluation**.
- **CDA (Counterfactual Data Augmentation):** **Kaushik et al.** (*ICLR 2020*), **Contrast Sets** (*Gardner et al.*), **Polyjuice**, và nghiên cứu cảnh báo giới hạn tổng quát hóa của CDA (giúp giải thích trực tiếp hành vi của `886` mẫu `cda_synthetic_inversion` trong RadiNet).

---

## Phần 3: Quy Trình Công Nghiệp 12 Giai Đoạn Có Cổng Kiểm Định (QC Gates)

```mermaid
flowchart TD
    S0["[0] TASK SPEC: Chốt schema Aspect/Opinion, bộ nhãn, tình huống ứng dụng + Khung Datasheet"] --> S1
    S1["[1] ACQUIRE: Sổ nguồn, ToS/bản quyền, mốc thời gian, doc_id"] --> S2
    S2["[2] NORMALIZE: NFC, chính sách emoji/URL/hashtag, tách câu & token (giữ cả RAW + NORM)"] --> S3
    S3["[3] DEDUP: Exact hash + MinHash/TF-IDF ≥ 0.90 → cluster_id (GATE: 0 cụm xuyên train-test)"] --> S4
    S4["[4] SAMPLE: Phân tầng theo aspect/polarity/nguồn/thời gian + mẫu rỗng []"] --> S5
    S5["[5] PILOT: 3 người × 100-200 mẫu, 3-5 vòng (GATE: Pairwise Span-F1 ≥ 0.75-0.80)"] --> S6
    S6["[6] ANNOTATE: Doccano/Label Studio, gán nhãn kép 10-20%"] --> S7
    S7["[7] ADJUDICATE: Chuyên gia phân xử, log tỷ lệ sửa < 5% (GATE: Auto-validator đạt 100%)"] --> S8
    S8["[8] SYNTHESIZE: Expert/CDA/LLM + Verifier + Human Accept-Rate (GATE: CÁCH LY chỉ ở train)"] --> S9
    S9["[9] SPLIT: Theo nhóm doc/cluster + giữ theo thời gian, đóng băng split_ids.json + SHA-256"] --> S10
    S10["[10] BASELINE: ≥ 2 họ mô hình × ≥ 5 seeds, Strict + Relaxed + CI + Sanity-check English ASTE-V2"] --> S11
    S11["[11] RELEASE: Tệp chuẩn SemEval, giấy phép, Zenodo DOI, Datasheet/Data Statement"] --> S12
    S12["[12] MAINTAIN: Phiên bản hóa, changelog (v3→v4→v5), đính chính errata, leaderboard"]
```

### Ánh xạ Giai đoạn $\rightarrow$ Bảng/Mục bắt buộc phải in trong bài báo

| Giai đoạn | Hạng mục (Artifact) bắt buộc trình bày trong bài báo |
| :---: | :--- |
| **0 – 2** | Hộp định nghĩa tác vụ (*Task Definition Box*) + đặc tả chuẩn hóa văn bản (nêu rõ **âm tiết vs. từ ghép**, chỉ số đóng 0-based, dấu câu là token, tách hashtag provenance). |
| **3 – 4** | Bảng khử trùng lặp (số lượng exact dup & near-dup bị loại) + bảng phân tầng lấy mẫu theo nguồn (`News` vs. `Social`) và cực tính. |
| **5 – 7** | Hồ sơ người gán nhãn, số vòng pilot, **đường cong học IAA (*IAA learning curve*)**, kết quả cuối **Pairwise Span-F1 + Polarity $\kappa$**, và **tỷ lệ chỉnh sửa chuyên gia (% correction rate)**. |
| **8** | Bảng nguồn gốc synthetic: `2,483` expert / `886` CDA / `2,500` phase4-LLM, tỷ lệ chấp nhận của người kiểm duyệt (*human acceptance rate*), bộ quy tắc kiểm chứng (*verifier rules*) và cam kết **cách ly train-only**. |
| **9** | Bảng phân vùng + **kết quả kiểm toán rò rỉ (*near-duplicate leakage audit*)** + tuyên bố đóng băng `split_ids.json` kèm SHA-256. |
| **10** | Bảng kết quả chính (`mean ± std`, 95% CI, $p$-value) + **1 dòng kiểm chứng tái lập trên English SemEval ASTE-Data-V2** (*sanity check*). |
| **11 – 12** | Giấy phép, Zenodo DOI, Phụ lục **Datasheet + Data Statement**, tuyên bố đạo đức/bản quyền, và **Protocol Changelog** (ghi minh bạch việc sửa rò rỉ từ v3 sang v4/đóng băng). |

---

## Phần 4: 5 Việc Phải Chốt Trước Khi Báo Cáo Pipeline Trong Bài Báo

1. **Khóa chặt định nghĩa Aspect (Đã chốt theo Phương án 1A):**
   - Không được để mập mờ giữa SemEval truyền thống và bài toán ngập lụt.
   - Đổi tên chính thức tác vụ trong §3 thành **Location-Anchored Flood Impact Triplet Extraction**, nêu rõ Aspect bao gồm thực thể địa lý/hạ tầng phục vụ bản đồ ứng phó ngập lụt, và **trích dẫn trực tiếp quy tắc của Polish-ASTE** như điểm khác biệt có chủ đích theo miền bài toán. Đồng thời thực hiện audit 200 mẫu để chứng minh tỷ lệ drift hạ tầng không vượt quá 10%.
2. **Xử lý quy tắc độ dài Opinion & dấu phẩy (Đã chốt Phương án 2A + Ghi chú nhạy cảm):**
   - Văn bản hóa quy tắc *Maximal-Evidence Impact Span* trong §3 và báo cáo song song **Strict Triplet F1 (chính)** + **Boundary-Relaxed / IoU F1 (phụ)**.
   - *(Ghi chú bổ sung từ chuẩn Polish-ASTE)*: Nếu sau vòng phân tích lỗi thấy Opinion F1 vẫn bị kéo quá mạnh do `12.5%` span chứa dấu phẩy (2 mệnh đề khác chủ ngữ như `hầm chui ngập nửa mét , ôtô chết máy`), có thể bổ sung thêm quy tắc tối tiểu hóa (*opinion minimality*) ở phiên bản kế tiếp hoặc chạy một phép phân tích độ nhạy (*sensitivity analysis*) riêng trên tập con có/không dấu phẩy để chứng minh tường minh tác động lên Opinion F1.
3. **Tách `# vnexpress # vnego` sang metadata & gắn cờ phân tập `news` vs. `social`:**
   - Gỡ sạch hashtag nguồn khỏi văn bản (`hash_in_span = 0` trên toàn bộ tập).
   - Gắn cờ phân biệt **`news` (`2,713` câu = `39.4%`)** và **`social` (`4,167` câu = `60.6%`: Facebook + TikTok + YouTube)** — học trực tiếp từ tiền lệ tách thông cáo báo chí của *Polish-ASTE* — đồng thời báo cáo thêm điểm F1 riêng cho hai nhánh `News` vs. `Social` trên tập test 688 câu trong §6.
4. **Đóng băng tập test 688, kiểm toán near-duplicate với 5,504 train thật & công bố `split_ids.json`:**
   - Chạy kiểm toán trùng lặp gần giống (MinHash / TF-IDF cosine $\ge 0.90$, chuẩn *SplitGuard 2026*) giữa `5,504` câu train thật và `688` câu dev / `688` câu test thật.
   - Lưu cố định `split_ids.json` kèm mã băm `SHA-256` để mọi nghiên cứu sau tái lập 100%.
5. **Chạy mã nguồn của RadiNet trên bộ English ASTE-Data-V2 để kiểm chứng tái lập (*Sanity Check*):**
   - **Lá chắn phản biện cực kỳ hiệu quả** (học trực tiếp từ *Polish-ASTE*): chạy chính bộ mã huấn luyện (`XLM-RoBERTa-base` / `ViT5-mT5`) trên tập chuẩn tiếng Anh `SemEval 14res` hoặc `16res` (định dạng `ASTE-Data-V2` giống hệt RadiNet) để tái lập mốc điểm F1 đã công bố trong tài liệu quốc tế (~65–72 F1).
   - Việc này chặn đứng hoàn toàn câu hỏi nghi ngờ *"Phải chăng điểm 48.98 thấp là do code mô hình của bạn bị lỗi?"*.

---

## Phần 5: Khung Mục §3 Sẵn Sàng Điền Số Liệu & Bảng 1 Kiểu Polish-ASTE

### 5.1. Dàn ý §3.1 – §3.9 (Đã điền sẵn số liệu xác thực từ `RadiNet`)

- **3.1. Định nghĩa tác vụ & Schema (*Task & Schema*):** Định nghĩa *Location-Anchored Flood Impact Triplet Extraction* $\mathcal{T} = \{(a, o, s)\}$ (Phương án **1A** + **2A**); nêu rõ sự điều chỉnh có chủ đích so với SemEval/Polish-ASTE để phục vụ cảnh báo ngập GIS; ví dụ minh họa đối chiếu (`Hầm chui ở cửa ngõ TP HCM...`).
- **3.2. Thu thập dữ liệu & Bản quyền (*Collection & Licensing*):** Tổng `6,880` câu thực tế từ 4 nền tảng: **Facebook (`2,777`, 40.4%)**, **Báo chí / News (`2,713`, 39.4% — VnExpress, Dân Trí, Tuổi Trẻ...)**, **TikTok (`1,344`, 19.5%)**, **YouTube (`46`, 0.7%)**; khoảng thời gian thu thập (`2021–2026`), số bài viết gốc (`parent_id`), tách cờ `news` vs. `social`, chính sách ẩn danh PII & bản quyền phát hành.
- **3.3. Chuẩn hóa văn bản & Tách token (*Normalization & Tokenization*):** Chuẩn hóa Unicode NFC, chính sách emoji/URL, tách hashtag provenance (`#vnexpress`, `#vnego`, `#saigon`...) sang metadata; quy ước **âm tiết/khoảng trắng (whitespace/syllable-level), chỉ số 0-based đóng hai đầu (inclusive endpoints), dấu câu tách thành token riêng** (đối chiếu với Vi-AbSQA dùng tách từ `_` và UIT-ViSD4SA dùng character offsets).
- **3.4. Khử trùng lặp & Lấy mẫu (*Dedup & Sampling*):** Khử trùng lặp chính xác (normalized hash) + nhóm liên thông theo `parent_id` + kiểm toán gần trùng TF-IDF/MinHash $\ge 0.90$ (*ghi rõ số mẫu đã loại: `___` exact, `___` near-dup*); giữ lại tỷ lệ tự nhiên của câu rỗng ngoài phạm vi (`9.59%` trên tập thật).
- **3.5. Quy trình gán nhãn & Kiểm định IAA (*Annotation & Quality Control*):** Số lượng người gán nhãn (`N = ___`), số vòng pilot (`R = ___`), công cụ gán nhãn, kết quả **Audit 200 mẫu (drift = `___%`)**, **IAA độc lập bằng người thật** (`Pairwise Aspect F1 = ___%`, `Pairwise Opinion F1 = ___%`, `Strict/Relaxed Triplet F1 = ___% / ___%`, `Polarity Cohen's κ = ___`), và **tỷ lệ chỉnh sửa của chuyên gia (`___%`)**.
- **3.6. Tăng cường dữ liệu tổng hợp & Quản trị (*Synthetic Augmentation & Governance*):** Tổng `5,869` mẫu (`2,483` expert-curated + `886` CDA + `2,500` phase4); mô tả quy tắc kiểm chứng (*verifier rules*), tỷ lệ chấp nhận của người kiểm duyệt (`___%`), **chế độ cách ly chỉ đưa vào tập train (*train-only quarantine*)**, và **Protocol Changelog** giải thích minh bạch việc khắc phục rò rỉ từ bản thử nghiệm v3 sang bản đóng băng sạch.
- **3.7. Phân vùng dữ liệu (*Frozen Splits*):** Phân chia theo nhóm liên thông `parent_id` + văn bản chuẩn hóa (0% rò rỉ), đóng băng `split_ids.json` + SHA-256:
  - Dữ liệu thật (`6,880`): `5,504` train / `688` dev / `688` test (`80 / 10 / 10`).
  - Huấn luyện đầy đủ kèm synthetic: `11,373` train (`5,504` real + `5,869` syn) / `688` dev (100% thật) / `688` test (100% thật).
  - Kết quả kiểm toán near-duplicate `train ↔ test` (`___` cặp vượt ngưỡng 0.90 -> `0` sau xử lý).
- **3.8. Thống kê kho ngữ liệu (*Corpus Statistics*):** Trình bày **Bảng 1 kiểu Polish-ASTE** (ở mục 5.2 bên dưới).
- **3.9. Phát hành & Tài liệu hóa (*Release & Documentation*):** Kho GitHub tương thích SemEval-ASTE-V2, **Zenodo DOI**, giấy phép chia sẻ nghiên cứu, và Phụ lục **Datasheet + Data Statement for NLP (v2)**.

---

### 5.2. Bảng 1 Kiểu Polish-ASTE (Đã tính sẵn số liệu thực tế từ `RadiNet`)

Bảng dưới đây đối chiếu trực diện **RadiNet** với các bộ dữ liệu ASTE chuẩn quốc tế (điền nốt các cột tham chiếu từ bài báo gốc khi chèn vào LaTeX):

| Chỉ số thống kê | **RadiNet (Real-only)** | **RadiNet (Train+Syn / Dev / Test)** | **Vi-AbSQA** *(TALLIP 2024)* | **SemEval 14res** | **SemEval 16res** | **Polish-ASTE** *(LREC 2024)* |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Tổng số câu (#Sentences)** | **6,880** (`6,220` có nhãn / `660` rỗng) | `11,373` / `688` / `688` *(tổng `12,749`)* | *(điền từ bài gốc)* | 2,068 | 1,680 | *(điền từ bài gốc)* |
| **Tỷ lệ câu rỗng `[]` (%)** | **9.59%** | `6.34%` / `9.16%` / `9.88%` | *(điền)* | 0% | 0% | 0% *(bỏ ở train)* |
| **Tổng số bộ ba (#Triplets)** | **8,500** | `13,889` / `859` / `870` *(tổng `15,618`)* | *(điền)* | 3,845 | 2,523 | *(điền)* |
| **Triplet / câu (toàn tập / câu có nhãn)** | **1.24** / **1.37** | `1.22` / `1.25` / `1.26` | *(điền)* | 1.86 | 1.50 | *(điền)* |
| **Số lượng `NEG` (%)** | **6,392 (75.2%)** | `7,375` / `651` / `669` (`76.9%` test) | *(điền)* | *(điền)* | *(điền)* | *(điền)* |
| **Số lượng `NEU` (%)** | **1,440 (16.9%)** | `2,532` / `147` / `136` (`15.6%` test) | *(điền)* | *(điền)* | *(điền)* | *(điền)* |
| **Số lượng `POS` (%)** | **668 (7.9%)** | `3,982` / `61` / `65` (`7.5%` test) | *(điền)* | *(điền)* | *(điền)* | *(điền)* |
| **Aspect đa token (>1 token)** | **7,082 (83.3%)** | `90.6%` / `83.6%` / `84.6%` | *(điền)* | *(điền)* | *(điền)* | *(điền)* |
| **Opinion đa token (>1 token)** | **7,871 (92.6%)** | `96.4%` / `93.5%` / `92.2%` | *(điền)* | *(điền)* | *(điền)* | *(điền)* |
| **Quan hệ 1-nhiều (`1 Aspect → ≥2 Opinions`)** | **677** | `1,577` / `82` / `80` | *(điền)* | *(điền)* | *(điền)* | *(điền)* |
| **Quan hệ nhiều-1 (`≥2 Aspects → 1 Opinion`)** | **583** | `602` / `51` / `60` | *(điền)* | *(điền)* | *(điền)* | *(điền)* |
| **Số câu đa bộ ba ($\ge 2$ triplets)** | **1,470 (21.4%)** | `2,478` / `153` / `151` | *(điền)* | *(điền)* | *(điền)* | *(điền)* |
| **Độ dài câu TB (tokens)** | **33.80** | `30.64` / `33.95` / `33.45` | *(điền)* | *(điền)* | *(điền)* | *(điền)* |
| **Độ dài Aspect TB (tokens)** | **2.84** | `3.11` / `2.80` / `2.82` | *(điền)* | ~1.4 | ~1.4 | *(điền)* |
| **Độ dài Opinion TB (tokens)** | **5.32** | `6.51` / `5.34` / `5.06` | *(điền)* | ~1.3 | ~1.3 | *(điền)* |

> **Giá trị thuyết phục trực quan của Bảng 1:** Chỉ cần nhìn vào 3 dòng **Opinion đa token (`92.6%`)**, **Độ dài Opinion TB (`5.32` token vs. ~`1.3` ở SemEval)** và **tỷ lệ `POS` cực hiếm (`7.9%` thực tế / `7.5%` tập test)**, bất kỳ phản biện nào cũng hiểu ngay vì sao mốc **48.98 Strict F1** là minh chứng cho **độ khó thực chất của miền ngập lụt tiếng Việt**, biến điểm yếu bề nổi thành điểm bán hàng (*selling point*) mạnh nhất của bộ dữ liệu.

---

## Phần 6: Checklist Các Hạng Mục Bổ Sung Vào Lộ Trình Thực Thi

*(Đồng bộ cùng [KE_HOACH_XU_LY_REVIEW_VA_HOAN_THIEN_BAI_BAO_ASTE.md](../KE_HOACH_XU_LY_REVIEW_VA_HOAN_THIEN_BAI_BAO_ASTE.md)):*

- [ ] **Kiểm chứng tái lập tiếng Anh (English ASTE-Data-V2 Sanity Check):** Chạy bộ code hiện tại (`XLM-R-base` / `ViT5-mT5`) trên `SemEval 14res` (hoặc `16res`) để xác nhận không có lỗi mã nguồn và đưa thêm 1 dòng *Sanity Check* vào §6.
- [ ] **Kiểm toán Near-Duplicate (`SplitGuard` style):** Chạy TF-IDF / MinHash $\ge 0.90$ giữa `5,504` train thật và `688` dev / `688` test thật; xuất `split_ids.json` + SHA-256.
- [ ] **Gắn cờ phân tập `news` (`39.4%`) vs. `social` (`60.6%`):** Báo cáo thêm hiệu năng tách biệt 2 nhánh trên tập test 688 câu trong §6 (theo tiền lệ *Polish-ASTE*).
- [ ] **Thống kê QA đầy đủ cho §3.5 – §3.6:** Ghi lại số vòng huấn luyện người gán nhãn, **tỷ lệ chỉnh sửa chuyên gia (% correction rate)**, tỷ lệ chấp nhận mẫu synthetic (*human acceptance rate*), và **Protocol Changelog** v3 → v4 → bản đóng băng.
- [ ] **Hoàn thiện Phụ lục chuẩn tài nguyên:** Soạn **Datasheet for Datasets** + **Data Statement for NLP (v2)** và chuẩn bị gói phát hành **GitHub + Zenodo DOI + tuyên bố bản quyền báo chí / ToS mạng xã hội**.
