# KẾ HOẠCH XỬ LÝ PHẢN BIỆN REVIEW & HOÀN THIỆN THỰC NGHIỆM – BÀI BÁO RADINET (ASTE NGẬP LỤT TP.HCM)

> **Dự án:** RadiNet — Khai phá Bộ ba Khía cạnh – Ý kiến – Cảm xúc (ASTE) cho Giám sát Ngập lụt Đô thị TP.HCM  
> **Ngày lập kế hoạch:** 09/12/2026  
> **Hạ tầng tính toán:** 4× NVIDIA GeForce RTX 2080 Ti (11 GB VRAM) | Môi trường Python: `/home/counting/anaconda3/envs/ryan_env/bin/python` (`torch 2.13`, `transformers 5.14`, `scipy 1.15`, `optuna 4.9`)  
> **Tài liệu đối chiếu:**  
> - [SYNTHETIC_TRAIN_RESULT.md](../AI/results/SYNTHETIC_TRAIN_RESULT.md)  
> - [BENCHMARK_TABLE.md](../AI/results/BENCHMARK_TABLE.md)  
> - [BAO_CAO_THAM_DINH_TINH_HOP_LE_BAI_BAO_VA_DE_XUAT_BASELINE.md](BAO_CAO_THAM_DINH_TINH_HOP_LE_BAI_BAO_VA_DE_XUAT_BASELINE.md)  
> - [CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md](CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md)  
> - [QUY_TRINH_CHUAN_BAO_CAO_BAI_BAO_ASTE.md](QUY_TRINH_CHUAN_BAO_CAO_BAI_BAO_ASTE.md) *(Quy trình chuẩn 12 giai đoạn, Polish-ASTE Table 1 & ngân hàng trích dẫn)*  
> - [split_metadata.json](../data/processed/aste_real_eval_syn_train/split_metadata.json)

---

## Quyết Định Đã Chốt Cho Bản Kế Hoạch Này

1. **Chiến lược Aspect (Phương án 1A):** Định nghĩa lại tác vụ chính thức trong **§3** là **Location-Anchored Flood Impact Triplet Extraction** (so chiếu với Geo-ABSA và EmoGRACE thay vì SemEval nhà hàng truyền thống); tiến hành **audit ngẫu nhiên 200 mẫu** để đo chính xác tỷ lệ *annotation drift* (câu có danh từ hạ tầng cụ thể như `Hầm chui`, `cầu`, `cống` nhưng lại gán sang địa danh thành phố `TP HCM`). Chỉ chỉnh sửa quy tắc và gán lại nếu tỷ lệ drift thật vượt ngưỡng **10%**.
2. **Chiến lược Opinion đa mệnh đề (Phương án 2A):** Giữ nguyên quy tắc **Maximal-Evidence Impact Spans** (cho phép cụm Opinion mô tả trọn chuỗi tác động ngập lụt); văn bản hóa tường minh quy tắc này trong **§3** và báo cáo song song **Strict Triplet F1 (chính)** cùng **Boundary-Relaxed / Overlap (IoU) F1 (phụ)**.
3. **Xử lý Provenance Hashtag:** Tách toàn bộ hashtag nguồn (`# vnexpress # vnego`, `# tiktoknews`, `# saigon`...) sang tệp metadata đi kèm (đã xác minh `0` hashtag nằm trong Aspect/Opinion span ở cả 3 tập).
4. **Đóng băng 1 tập kiểm thử 100% dữ liệu thật duy nhất (`N = 688`)** và thay thế đề xuất *re-score checkpoint v3 cũ* bằng nhánh **huấn luyện lại đối chứng sạch không rò rỉ** (do kiểm tra thực tế phát hiện `537 / 688` câu trùng vào `aste_v3_format/train`).

---

## Phần 1: Bối Cảnh Phản Biện & Hiện Trạng Thực Tế Từ Mã Nguồn `RadiNet`

### 1.1. Định vị mốc điểm hiện tại (`48.98` Strict Triplet F1)

Kết quả **48.98 Strict Triplet F1** của `PhoBERT-base-v2` trên tập test 100% thật (`N = 688`, không rò rỉ synthetic) **không phải là điểm yếu**, mà nằm đúng vùng chuẩn của bài toán trích xuất bộ ba/đa thành phần trên văn bản thực tế nhiễu, ít tài nguyên:

| Hệ thống tham chiếu | Tác vụ & Miền dữ liệu | F1 báo cáo (%) |
| :--- | :--- | :---: |
| **EmoGRACE** (Tweet thiên tai tiếng Anh, 2,621 mẫu) | Joint Aspect + Emotion | **46.9** |
| **ACOS Extract-Classify BERT** (Nhà hàng / Laptop tiếng Anh) | Quadruple | 44.61 / 35.80 |
| **ASQP T5-paraphrase** (Rest15 / Rest16) | Quadruple | 46.93 / 57.93 |
| **ViTASD** (Tiếng Việt: Nhà hàng / Khách sạn / Điện thoại) | Targeted Aspect Sentiment | 41.12 / 52.64 / 61.77 |
| **Vi-AbSQA** (Tiếng Việt, **nhà hàng được chuẩn hóa**, ViT5-large) | ASTE | 69.44 |
| **RadiNet (hiện tại — PhoBERT-base-v2)** (Ngập lụt TP.HCM, 688 câu thật) | Location-Anchored Flood ASTE | **48.98** |

> **Luận điểm trung tâm của bài báo:** Khoảng cách ~20 điểm so với Vi-AbSQA (`69.44`) là **khoảng cách miền dữ liệu & độ phức tạp diễn ngôn thực tế** (span ý kiến dài đa mệnh đề, thực thể gắn địa lý, mất cân bằng cực tính tự nhiên), không phải lỗi mô hình. Đóng góp chính của bài báo là **bộ ngữ liệu & chuẩn đánh giá khó, sát thực tế ứng phó thiên tai**.

### 1.2. Các số liệu kiểm tra trực tiếp trên `aste_real_eval_syn_train`

Khảo sát định lượng trực tiếp trên mã nguồn và tập dữ liệu [aste_real_eval_syn_train](../data/processed/aste_real_eval_syn_train/split_metadata.json) cho ra các bằng chứng cốt lõi:

| Hạng mục kiểm tra | Số liệu đo thực tế | Hệ quả đối với kế hoạch thực thi |
| :--- | :--- | :--- |
| **Thành phần nguồn dữ liệu thật (`N = 6,880`)** | Facebook `2,777` (**40.4%**), News `2,713` (**39.4%**), TikTok `1,344` (**19.5%**), YouTube `46` (**0.7%**) | Mô tả chính xác trong §1 & §4 là **ngữ liệu đô thị đa nguồn (báo chí + mạng xã hội)**, tuyệt đối không gọi chung là *social media*. |
| **Phân bố nhãn trên tập Test thật (`N = 688`, `870` triplet)** | `NEG`: `669` (**76.9%**), `NEU`: `136` (**15.6%**), `POS`: `65` (**7.5%**), câu rỗng `[]`: `68` (**9.88%**) | Giải thích định lượng vì sao `POS F1 = 28.07%` khi không còn điểm ảo từ mẫu synthetic trong test. |
| **Cảnh báo rò rỉ `v3_train ∩ clean_test`** | **537 / 688 câu (78.1%)** của `clean_test` nằm trong `aste_v3_format/train`; 71 trong `v3_dev`; chỉ **90 câu** trong `v3_test` | **CẤM** lấy checkpoint v3 cũ chấm thẳng lên 688 câu test để báo cáo bảng chính. Phải huấn luyện lại đối chứng sạch (`Real + v3_syn`) trên cùng tập test 688 đóng băng. |
| **Hashtag provenance (`#vnexpress`, `#saigon`...)** | Train `1,731` (**15.22%**), Dev `85` (**12.35%**), Test `84` (**12.21%**). Số hashtag nằm trong span Aspect/Opinion = **`0` ở cả 3 tập** | Tách hashtag cuối câu sang metadata **an toàn 100%**, không làm gãy nhãn hiện có. |
| **Opinion đa mệnh đề & độ dài** | Test thật: `avg_op = 5.06` (max `34`), `41.61%` dài $\ge 5$ token, `12.53%` chứa dấu `,` hoặc `;` | Trực tiếp giải thích điểm nghẽn `Opinion F1 = 53.74%` và khẳng định sự cần thiết của **Relaxed/IoU F1** (Phương án 2A). |
| **Aspect cấp thành phố & tiền tố chèn sẵn** | Test thật: **39.0%** triplet có Aspect cấp thành phố (`TP HCM`/`Sài Gòn`); **15.4%** xuất hiện trong câu có từ khóa hạ tầng/đường; **28.2%** câu test (**18.4%** triplet) có tiền tố `"Tại TP. Hồ Chí Minh , "` | Cần phân tách rõ 3 nhóm này trong đợt **audit 200 mẫu** (Phương án 1A) và báo cáo minh bạch tỷ lệ fallback/tiền tố trong §4 & §6. |

### 1.3. Chênh lệch phân phối giữa dữ liệu Thật và 3 nguồn Synthetic

Phân rã 4 nguồn tạo nên `aste_real_eval_syn_train` cho thấy nguyên nhân sâu xa của sụt giảm `POS F1` và làm rõ giá trị của **P2 Synthetic Ablation**:

| Nguồn dữ liệu | Số câu ($N$) | Câu rỗng `[]` | Số triplet | Độ dài Aspect TB | Độ dài Opinion TB | Opinion chứa `,`/`;` | Phân bố Polarity (`NEG / NEU / POS`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`real` (dữ liệu thật)** | `6,880` | `660` (`9.6%`) | `8,500` | `2.84` | **`5.32`** | `14.4%` | `6,392` (75.2%) / `1,440` (16.9%) / `668` (**7.9%**) |
| **`expert_curation`** | `2,483` | `0` (`0.0%`) | `3,415` | `3.30` | `4.41` | `0.0%` | `1,160` (34.0%) / `503` (14.7%) / `1,752` (51.3%) |
| **`cda_synthetic_inversion`** | `886` | `27` (`3.0%`) | `859` | `3.26` | **`13.51`** | **`89.9%`** | `0` (0.0%) / `71` (8.3%) / `788` (**91.7%**) |
| **`phase4` (Thuận)** | `2,500` | `165` (`6.6%`) | `2,844` | `3.47` | **`9.66`** | `17.8%` | `1,143` (40.2%) / `801` (28.2%) / `900` (31.6%) |

> **Phát hiện quan trọng:** `86.4%` tổng số triplet `POS` trong tập train (`3,440 / 3,982`) đến từ synthetic, đặc biệt `cda_synthetic_inversion` có độ dài Opinion trung bình **`13.51` token** với **`89.9%` chứa dấu phẩy** — lệch cực mạnh so với câu `POS` tự nhiên ngoài thực tế (`avg_op ≈ 5.1`). Thí nghiệm tách từng nguồn ở P2 sẽ kiểm chứng trực tiếp nguồn synthetic nào có lợi và nguồn nào gây nhiễu phân phối.

---

## Phần 2: Sơ Đồ Lộ Trình Thực Thi Tổng Thể

```mermaid
flowchart TD
    G0["Giai đoạn 0: Audit 200 mẫu (1A) + Tách hashtag provenance + Đóng băng 688 test"] --> Check{"Drift hạ tầng > 10%?"}
    Check -- "Có" --> Reann["Sửa quy tắc & gán lại các mẫu drift trước khi đóng băng"]
    Check -- "Không (≤ 10%)" --> Freeze["Đóng băng 1 tập dev/test 688 thật + 6 cấu hình train (P0 & P2)"]
    Reann --> Freeze

    Freeze --> G1["Giai đoạn 1: Thêm Relaxed F1 (2A), Bootstrap 95% CI, --seed, sửa Seq2Seq surface-text"]
    G1 --> G2["Giai đoạn 2 (P0): Real-only, XLM-R, v3-clean control, Heuristic + Bootstrap CI"]
    G2 --> G3["Giai đoạn 3 (P1): ViT5/mT5 Seq2Seq + LLM 0/5-shot + 3-5 Seeds (mean ± std)"]
    G3 --> G4["Giai đoạn 4 (P2): Ablation 3 nguồn synthetic + Error Analysis + IAA người thật"]

    G0 --> W3["Song song - Viết §3: Task Definition & Guidelines (1A + 2A + Index Convention)"]
    W3 --> WBody["Song song - Viết §1, §2, §4, §7 & khung bảng §5/§6"]
    G4 --> W6["Giai đoạn 5: Điền số liệu §6, biểu đồ, rà soát đồng nhất & nộp bài"]
    WBody --> W6
```

---

## Phần 3: Kế Hoạch Chi Tiết Từng Giai Đoạn

### Giai Đoạn 0: Kiểm Định Schema (1A & 2A), Làm Sạch Provenance & Đóng Băng Dữ Liệu (1–2 ngày)

#### 0.1. Audit ngẫu nhiên 200 mẫu cho Cờ đỏ #1 (Phương án 1A) & Đo IAA người thật độc lập
- **Tạo script mới:** `scripts/dataset/audit_200_schema_drift.py`
  - Lấy mẫu phân tầng cố định (`seed=42`) gồm **200 câu thực tế** (100 câu từ `clean_dev`/`clean_test`, 100 câu từ `real_train`).
  - Xuất 2 tệp phục vụ 2 mục tiêu cùng lúc:
    1. `data/audit/audit_200_schema_review.csv`: hiển thị câu, token đánh số `0:tok 1:tok ...`, Aspect/Opinion hiện tại, cờ tự động (`has_city_aspect`, `has_infra_keyword`, `has_artificial_prefix`, `op_has_comma`).
    2. `data/audit/iaa_200_blind_raw.txt`: bản văn bản trắng **không pre-label** của 200 câu để **2 người gán nhãn thật** chấm độc lập hoàn toàn (khắc phục lỗ hổng daemon AI ở Phase 2 được chỉ ra trong [BAO_CAO_THAM_DINH...md](BAO_CAO_THAM_DINH_TINH_HOP_LE_BAI_BAO_VA_DE_XUAT_BASELINE.md#L60-L68)).
- **Phân loại kết quả Audit 200 mẫu thành 3 nhóm rạch ròi:**
  1. *Hợp lệ theo schema Location-Anchored Flood Impact*: Aspect là thực thể đường/hạ tầng cụ thể hoặc địa danh cấp thành phố khi câu thực sự nói chung về TP.HCM.
  2. *Tiền tố/fallback có chủ đích*: câu chứa tiền tố `"Tại TP. Hồ Chí Minh , "` (ghi nhận tỷ lệ để báo cáo trung thực trong §4 & §7, và đo riêng điểm F1 trên tập con có/không tiền tố trong §6).
  3. *Annotation drift thực sự*: câu có thực thể hạ tầng/đường cụ thể ở cùng mệnh đề (ví dụ `Hầm chui ở cửa ngõ TP HCM ngập nửa mét`) nhưng lại gán Aspect là `TP HCM` thay vì `Hầm chui`.
- **Cổng quyết định (Gate):**
  - Nếu tỷ lệ **drift thực sự $\le 10\%$**: giữ nguyên bộ nhãn theo Phương án **1A**, mô tả rõ tỷ lệ lỗi quan sát được trong §4 & §7.
  - Nếu tỷ lệ **drift thực sự $> 10\%$**: cập nhật cẩm nang [CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md](CAM_NANG_BI_QUYET_GAN_NHAN_ASTE_CHUAN_EXPERT.md), rà soát/sửa nhóm câu chứa danh từ hạ tầng bị gán về `TP HCM` (~130–160 câu trên `dev`/`test` và nhóm tương ứng trên `train`) trong vòng 3–5 ngày trước khi chốt bản đóng băng.

#### 0.2. Tách hashtag provenance & đóng băng toàn bộ bộ phân vùng phục vụ P0 + P2
- **Tạo script mới:** `scripts/dataset/strip_provenance_and_freeze_splits.py`
  - Gỡ sạch hậu tố provenance `# vnexpress # vnego`, `# tiktoknews`, `# saigon`, ... (vốn xuất hiện ở `10.8%–14.8%` câu và có `0` hashtag nằm trong span vàng) và lưu riêng vào `provenance_metadata.jsonl` theo từng bản ghi.
  - Khóa cứng **đúng 1 tệp `dev_triplets.txt` (688 câu thật)** và **đúng 1 tệp `test_triplets.txt` (688 câu thật)** với cùng mã kiểm tra `SHA-256` cho toàn bộ 6 thư mục thực nghiệm sau:

| Thư mục dữ liệu đóng băng | Thành phần tập `train` | Tập `dev` / `test` | Phục vụ hạng mục |
| :--- | :--- | :---: | :--- |
| `data/processed/aste_frozen_real_only/` | `5,504` real | `688` / `688` (100% thật, khóa SHA-256) | **P0** Control gốc |
| `data/processed/aste_frozen_real_plus_v3syn/` | `5,504` real + `2,483` expert + `886` CDA = **`8,873`** | Như trên | **P0** Đối chứng tương đương v3 (0% rò rỉ) |
| `data/processed/aste_frozen_real_plus_allsyn/` | `5,504` real + `5,869` syn = **`11,373`** | Như trên | **P0/P1** Clean Split đầy đủ |
| `data/processed/aste_frozen_ablation_expert/` | `5,504` real + `2,483` expert = **`7,987`** | Như trên | **P2** Ablation nguồn Expert |
| `data/processed/aste_frozen_ablation_cda/` | `5,504` real + `886` CDA = **`6,390`** | Như trên | **P2** Ablation nguồn CDA |
| `data/processed/aste_frozen_ablation_phase4/` | `5,504` real + `2,500` phase4 = **`8,004`** | Như trên | **P2** Ablation nguồn Phase 4 |

- **Ghi rõ quy ước chỉ số (Cờ đỏ #4)** trong `split_metadata.json` và §3:
  > *Chỉ số token tính ở mức âm tiết/khoảng trắng (whitespace/syllable-level), đánh số từ `0` (`0-based`), **đóng ở cả hai đầu (inclusive endpoints)**, dấu câu được tách thành token độc lập — phân biệt rõ với Vi-AbSQA (tách từ ghép bằng `_`) và UIT-ViSD4SA (chỉ số ký tự character offsets).*

---

### Giai Đoạn 1: Chuẩn Hóa Công Cụ Đánh Giá, Đa Hạt Giống (`--seed`) & Sửa Lỗi Seq2Seq (1 ngày)

1. **Cập nhật [AI/adapters/semeval_v2_loader.py](../AI/adapters/semeval_v2_loader.py) (phục vụ Phương án 2A):**
   - Bổ sung vào `compute_semeval_v2_metrics()`:
     - `Triplet_Relaxed_Overlap`: khớp khi $|A_{\text{gold}} \cap A_{\text{pred}}| > 0$, $|O_{\text{gold}} \cap O_{\text{pred}}| > 0$, và đúng `Polarity` (khớp 1-1 tối ưu giữa tập vàng và dự đoán trong từng câu).
     - `Triplet_IoU_50`: khớp khi $\text{IoU}(A) \ge 0.5$, $\text{IoU}(O) \ge 0.5$, và đúng `Polarity`.
   - Giữ nguyên **Strict Exact Match F1** làm chỉ số chính (primary) và đảm bảo tương thích ngược JSON.

2. **Tạo mới `scripts/benchmarks/bootstrap_significance.py`:**
   - Đầu vào: các tệp dự đoán từng câu `predictions.jsonl` (cùng 688 câu test theo đúng thứ tự ID).
   - Xuất:
     - **95% Bootstrap CI** ($B = 10,000$ lần lấy mẫu lại, hỗ trợ cả sentence-level và cluster-level theo `parent_id`).
     - **Paired Bootstrap Significance Test** có hiệu chỉnh Koehn (2004): $p = (1 + \#\{\Delta_b \le 0\}) / (B + 1)$ cho mọi cặp đối sánh chính (`Real+AllSyn` vs. `Real-only`, `XLM-R` vs. `PhoBERT`, `ViT5/mT5` vs. `Encoder`, `Fine-tuned` vs. `LLM`).
     - Tổng hợp `mean ± std` trên 3–5 seeds thành bảng Markdown/LaTeX.

3. **Cập nhật bộ Encoder Extractive:**
   - [train_phobert_semeval_v2.py](../AI/phobert/base_v2/semeval_v2/finetune/train_phobert_semeval_v2.py), [evaluate_phobert_semeval_v2.py](../AI/phobert/base_v2/semeval_v2/test/evaluate_phobert_semeval_v2.py)
   - [train_xlm_roberta_semeval_v2.py](../AI/xlm_roberta/base/semeval_v2/finetune/train_xlm_roberta_semeval_v2.py), [evaluate_xlm_roberta_semeval_v2.py](../AI/xlm_roberta/base/semeval_v2/test/evaluate_xlm_roberta_semeval_v2.py)
   - Thay đổi bắt buộc:
     - Thêm tham số CLI `--seed` (truyền vào `seed_everything(args.seed)` và lưu vào `training_meta.json`).
     - Đồng nhất `--max_len 256` trên cả PhoBERT và XLM-R.
     - Sửa `semeval_collate_fn`: dùng `tokenizer.pad_token_id` thay vì `torch.zeros(...)`.
     - Thêm cờ `--save_predictions` vào script evaluate để lưu dự đoán từng câu phục vụ bootstrap và phân tích lỗi.

4. **Sửa lỗi định dạng Seq2Seq & bổ sung `ViT5-base`:**
   - Cập nhật [AI/adapters/seq2seq_semeval_v2.py](../AI/adapters/seq2seq_semeval_v2.py):
     - Thêm `--seed` và `--save_predictions`.
     - Thêm chế độ `--target_mode surface`: tuyến tính hóa mục tiêu dạng chuỗi văn bản bề mặt `( aspect_text | opinion_text | POL ) ; ...` hoặc `None`, sau đó ánh xạ về chỉ số token 0-based bằng exact/nearest-occurrence alignment (khắc phục lỗi bắt Seq2Seq đếm chỉ số số nguyên mù từng làm BARTpho tụt xuống 33.56% F1).
     - Đồng nhất `num_beams` giữa Validation và Test (`--num_beams 4` hoặc `1` giống nhau hoàn toàn).
   - Tạo mới `AI/vit5/base/semeval_v2/finetune/train_vit5_semeval_v2.py` và `evaluate_vit5_semeval_v2.py` dùng `VietAI/vit5-base` để đặt trực tiếp cạnh chuẩn **Vi-AbSQA (ViT5)**.

5. **Mở rộng [scripts/benchmarks/benchmark_llm_eval.py](../scripts/benchmarks/benchmark_llm_eval.py):**
   - Thêm cờ `--few_shot K` (với `K=5`, chọn cố định 5 ví dụ đại diện **chỉ từ `aste_frozen_real_only/train_triplets.txt`** phủ đủ `NEG`, `NEU`, `POS`, đa triplet, và mẫu rỗng `[]`).
   - Xuất kèm `predictions.jsonl` và tính đầy đủ Strict + Relaxed F1.

---

### Giai Đoạn 2 (🔴 P0 — Bắt Buộc Tuyệt Đối): Gỡ Confound & Khóa Bảng Đối Chứng Sạch

Mọi thí nghiệm P0 chạy trên **cùng 1 tập test 688 câu thật đóng băng** (`seed=42` trước để chốt xu hướng nhanh, sau đó mở rộng đa hạt giống ở P1). Trên **4× RTX 2080 Ti** chạy song song 4 GPU, tổng thời gian P0 chỉ mất **~1.5 – 2 giờ**:

| Mã | Mô hình | Tập Train | GPU phân bổ | Thời gian ước tính | Câu hỏi khoa học giải đáp |
| :---: | :--- | :--- | :---: | :---: | :--- |
| **P0.1** | `PhoBERT-base-v2` | `aste_frozen_real_only` (`5,504`) | GPU 0 | ~15 phút | Mốc gốc 100% thật (control không synthetic) |
| **P0.2** | `XLM-RoBERTa-base` | `aste_frozen_real_only` (`5,504`) | GPU 1 | ~25 phút | Mốc gốc 100% thật của mô hình đa ngữ |
| **P0.3** | `XLM-RoBERTa-base` | `aste_frozen_real_plus_allsyn` (`11,373`) | GPU 2 | ~45 phút | Lấp ô còn thiếu của mô hình top-1 v3 trên split sạch |
| **P0.4** | `PhoBERT-base-v2` | `aste_frozen_real_plus_allsyn` (`11,373`) | GPU 3 | ~30 phút | Tái lập mốc `48.98` trên tập đóng băng đã tách hashtag (`max_len=256`, có `predictions.jsonl`) |
| **P0.5** | `PhoBERT-base-v2` | `aste_frozen_real_plus_v3syn` (`8,873`) | GPU 0 | ~22 phút | Đối chứng sạch không rò rỉ tương đương v3 (thay cho re-score checkpoint v3 cũ) |
| **P0.6** | `XLM-RoBERTa-base` | `aste_frozen_real_plus_v3syn` (`8,873`) | GPU 1 | ~35 phút | Đối chứng sạch tương đương v3 cho XLM-R |
| **P0.7** | `Heuristic Baseline` | Từ điển rút từ `aste_frozen_real_only/train` | CPU | ~2 phút | Ngưỡng sàn thực nghiệm trên tập test 688 |
| **P0.8** | `bootstrap_significance.py` | Toàn bộ `predictions.jsonl` của P0.1–P0.7 | CPU | ~2 phút | Tính **95% CI** và **paired bootstrap $p$-value** cho mọi $\Delta F_1$ |

*(Lưu ý phụ lục: có thể chạy thêm một lệnh chẩn đoán riêng của checkpoint v3 cũ trên đúng **90 câu giao** `v3_test ∩ clean_test` để lưu vào nhật ký kiểm toán nội bộ, tuyệt đối không đưa làm con số chính trong bảng bài báo.)*

---

### Giai Đoạn 3 (🟠 P1 — Bắt Buộc Cho Phản Biện Quốc Tế): Seq2Seq + LLM + Đa Hạt Giống

Tổng thời gian ước tính trên **4× RTX 2080 Ti** chạy song song: **~8 – 12 giờ** (chạy gọn trong 1 đêm).

#### 3.1. Họ mô hình sinh chuỗi (Generative Seq2Seq — `--target_mode surface`)
- **`ViT5-base` (`VietAI/vit5-base`)**: chạy trên cả `aste_frozen_real_only` và `aste_frozen_real_plus_allsyn`.
- **`mT5-base` (`google/mt5-base`)**: chạy trên cả `aste_frozen_real_only` và `aste_frozen_real_plus_allsyn` (`Adafactor`, `gradient_checkpointing`, `batch_size=2`, `accum=8`).
- *(Tùy chọn bổ trợ nếu dư thời gian GPU)*: **`BARTpho-syllable-base`** để khép kín ma trận 2×2 (Tiếng Việt / Đa ngữ × Extractive / Seq2Seq).

#### 3.2. Họ mô hình ngôn ngữ lớn (LLM Zero-Shot & Few-Shot $k=5$)
Chạy trực tiếp trên tệp `test_triplets.txt` (688 câu thật đóng băng) qua UIT LLM Gateway hiện có trong [benchmark_llm_eval.py](../scripts/benchmarks/benchmark_llm_eval.py):
- `Gemma-4-26B` — Zero-shot (`--few_shot 0`) và Few-shot (`--few_shot 5`)
- `Qwen3.8-27B` — Zero-shot (`--few_shot 0`) và Few-shot (`--few_shot 5`)
- *(Tùy chọn bổ trợ)*: nếu cần thêm 1 mô hình mở quốc tế phổ biến hơn trên giấy tờ (như `Qwen2.5-7B-Instruct`), có thể đánh giá cục bộ 4-bit trên 1 GPU RTX 2080 Ti.

#### 3.3. Chạy Đa Hạt Giống (`3–5 seeds`, báo cáo `mean ± std`)
- **Tối thiểu 3 seeds (`42, 100, 2026`)** cho tất cả mô hình trong Bảng kết quả chính trên cấu hình `Real-only` và `Real + All Syn`:
  - `PhoBERT-base-v2` (khuyến nghị mở rộng **5 seeds**: `42, 100, 2024, 2025, 2026`)
  - `XLM-RoBERTa-base` (khuyến nghị mở rộng **5 seeds**: `42, 100, 2024, 2025, 2026`)
  - `ViT5-base` (3 seeds: `42, 100, 2026`)
  - `mT5-base` (3 seeds: `42, 100, 2026`)
- Mọi chỉ số trong Bảng chính §6 đều báo cáo ở dạng `mean ± std` kèm `95% CI` của cặp so sánh trọng tâm.

---

### Giai Đoạn 4 (🟡 P2 — Nâng Tầm Thành Đóng Góp Khoa Học): Synthetic Ablation Theo Nguồn & Phân Tích Lỗi

#### 4.1. Synthetic Ablation theo từng nguồn dữ liệu (3 seeds trên `XLM-R-base` và/hoặc `PhoBERT-base-v2`)
Trên cùng tập test 688 đóng băng, so sánh 5 cấu hình:
1. `Real-only` (`5,504`)
2. `Real + expert_curation` (`+2,483`, tổng `7,987`)
3. `Real + CDA` (`+886`, tổng `6,390`)
4. `Real + phase4` (`+2,500`, tổng `8,004`)
5. `Real + All Syn` (`+5,869`, tổng `11,373`)

-> Báo cáo đầy đủ: **Strict F1**, **Relaxed F1**, **Aspect F1**, **Opinion F1**, **NEG / NEU / POS F1**, **Empty Rejection F1**, và **$\Delta$ so với `Real-only` (kèm $p$-value)**.

#### 4.2. Phân tích lỗi định lượng & định tính (`scripts/benchmarks/error_analysis_report.py`)
Xuất báo cáo tự động phục vụ §4 và §6:
- **Phân rã 6 nhóm lỗi** trên mô hình mạnh nhất:
  1. Sai ranh giới Opinion (khớp Relaxed nhưng trượt Strict)
  2. Sai ranh giới Aspect
  3. Bỏ sót hoàn toàn Aspect
  4. Bỏ sót hoàn toàn Opinion
  5. Đúng cả 2 span nhưng sai Polarity (`NEG ↔ NEU ↔ POS`)
  6. Sinh ảo giác trên câu rỗng `[]` (trong 68 câu rỗng của test)
- **Đường cong hiệu năng theo độ dài Opinion** (`1–2`, `3–4`, `5–8`, `9+` tokens) và **có/không chứa dấu phẩy `,`** (so sánh trực quan Strict F1 vs. Relaxed F1).
- **Giải trình trực diện điểm `POS F1` thấp:** kết hợp số liệu mất cân bằng cực tính tự nhiên (`7.5% POS` trong test) + lệch độ dài/cú pháp của POS tổng hợp trong train (`CDA avg_op = 13.51`).
- **Tách hiệu năng tập con có/không tiền tố `"Tại TP. Hồ Chí Minh , "`**: chứng minh minh bạch mô hình không chỉ ăn điểm nhờ đường tắt đầu câu.
- **Tổng hợp thống kê §4 đầy đủ:** phân bố nguồn (`40.4% FB / 39.4% News / 19.5% TikTok / 0.7% YT`), phân bố splits, độ dài span (`mean / median / p95 / max`), tỷ lệ đa triplet, tỷ lệ câu rỗng (`9.88%`), tỷ lệ fallback địa danh, và **bảng IAA độc lập bằng người thật trên 200 câu** (Strict Triplet F1, Relaxed Triplet F1, Aspect/Opinion Token $\kappa$, Polarity $\kappa$).

---

## Phần 4: Lộ Trình Viết Bài Báo Song Song (Bắt Đầu Ngay Hôm Nay)

Chỉ duy nhất **§6 (điền số liệu thực nghiệm cuối)** phải chờ GPU; 6 phần còn lại triển khai song song ngay theo thứ tự phụ thuộc:

| Thứ tự | Mục bài báo | Nội dung bắt buộc phải có | Điều kiện hoàn tất |
| :---: | :--- | :--- | :--- |
| **1** | **§3 Task Definition & Annotation Guidelines** *(Ưu tiên số 1)* | - Định nghĩa chính thức **Location-Anchored Flood Impact Triplet Extraction** (Phương án **1A**), giải thích lý do gắn thực thể địa lý/hạ tầng cho bài toán cảnh báo ngập GIS.<br>- Khóa quy tắc **Maximal-Evidence Impact Span** cho Opinion đa mệnh đề (Phương án **2A**) + lý giải báo cáo song song Strict F1 và Relaxed/IoU F1.<br>- Quy tắc loại bỏ mẫu ngoài phạm vi (`[]`).<br>- Ghi rõ **Index Convention**: 0-based whitespace/syllable-level, inclusive endpoints, punctuation-as-token (so với Vi-AbSQA & UIT-ViSD4SA).<br>- Quy tắc tách `#hashtag` provenance ra metadata. | Chốt cùng Giai đoạn 0 |
| **2** | **§1 Introduction** | - Bối cảnh ngập lụt đô thị tại TP.HCM và nhu cầu trích xuất có cấu trúc `(Target/Location, Impact Opinion, Polarity)`.<br>- Vì sao thiếu tài nguyên ASTE thiên tai tiếng Việt (khoảng trống giữa SemEval/Vi-AbSQA sạch và diễn ngôn khủng hoảng thực tế).<br>- Tóm tắt 3 đóng góp cốt lõi: (1) Corpus đa nguồn sạch không rò rỉ, (2) Benchmark toàn diện đa họ mô hình + kiểm chứng thống kê, (3) Phân tích định lượng tác động của từng nguồn synthetic và điểm nghẽn ranh giới Opinion dài. | Có thể viết ngay |
| **3** | **§2 Related Work** | Chia 3 nhánh dẫn thẳng tới Gap Statement:<br>1. ASTE / ACOS / ASQP tổng quát.<br>2. ABSA / ASTE tiếng Việt (`UIT-ViSD4SA`, `ViTASD`, `Vi-AbSQA`, `M-ABSA`).<br>3. Disaster & Geo-located ABSA (`EmoGRACE`, khai phá thông tin khủng hoảng). | Có thể viết ngay |
| **4** | **§4 Corpus Construction & Statistics** | - Bảng tỷ lệ nguồn chính xác (**40.4% Facebook / 39.4% News / 19.5% TikTok / 0.7% YouTube**).<br>- Quy trình thu thập, lọc trùng connected-component `parent_id` + văn bản chuẩn hóa (0% rò rỉ), tách hashtag provenance.<br>- Bảng thống kê `train / dev / test` (số câu, số triplet, tỷ lệ rỗng `9.88%`, phân bố `NEG/NEU/POS`, độ dài span, tỷ lệ đa triplet, tỷ lệ fallback).<br>- Kết quả **Audit 200 mẫu (1A)** và **IAA độc lập bằng người thật** (Strict F1, Relaxed F1, $\kappa$). | Điền nốt ô Audit & IAA sau Giai đoạn 0 |
| **5** | **§5 Setup & §6 Skeleton** | - Công thức toán học cho Strict F1 (chính), Boundary-Relaxed / IoU F1 (phụ), Per-element F1, Macro-Polarity F1, Empty-Rejection F1, Paired Bootstrap 95% CI (Koehn correction).<br>- Dựng sẵn khung **Bảng 1 (Main Benchmark `mean ± std`)**, **Bảng 2 (Synthetic Ablation theo nguồn)**, **Bảng 3 (Error Breakdown & Opinion Length)** và cấu hình siêu tham số/phần cứng. | Có thể viết ngay |
| **6** | **§7 Limitations, Ethics & Licensing** | - Bản quyền báo chí (VnExpress, Dân Trí, Tuổi Trẻ...): tuân thủ chính sách chia sẻ nghiên cứu (ID/URL + trích đoạn ngắn/nhãn hoặc thỏa thuận phi thương mại).<br>- ToS Facebook/TikTok & ẩn danh hóa PII (xóa tên tài khoản, số điện thoại, biển số xe).<br>- Thẳng thắn nêu hạn chế: tỷ lệ fallback địa danh cấp thành phố, mất cân bằng lớp `POS` tự nhiên, và định vị đúng dữ liệu đa phương thức chỉ ở mức metadata bổ trợ chứ không phóng đại thành mô hình multimodal. | Có thể viết ngay |
| **7** | **§6 Results & Analysis** | Điền số liệu cuối sau P0–P2, vẽ biểu đồ Strict vs. Relaxed theo độ dài Opinion, phân tích định tính các trường hợp điển hình. | Sau khi hoàn tất Giai đoạn 2–4 |

### Đoạn Lập Luận Khung Chuẩn Cho §1 / §6 (Framing Paragraph)

> *"On a fully held-out, real-only test set of 688 sentences, PhoBERT-base-v2 reaches 48.98 strict triplet F1, with aspect extraction near-solved (85.12) but opinion span detection (53.74) and positive-polarity recognition (28.07) remaining the dominant bottlenecks. This is consistent with joint aspect-level extraction on English disaster social media (46.9 F1; Zorenböhmer et al., 2026) and roughly 20 points below curated Vietnamese restaurant ASTE (69.44; Dang et al., 2024), indicating that flood-domain Vietnamese discourse — long multi-clause opinion spans, location-anchored targets, and severe polarity imbalance — constitutes a genuinely harder benchmark rather than a solved one."*

*(Lưu ý: khi hoàn tất P0–P1 trên bộ test 688 đóng băng sạch hashtag với `mean ± std` qua 3–5 seeds, thay thế các con số trong đoạn trên bằng giá trị `mean ± std` chính thức của mô hình tốt nhất và/hoặc PhoBERT-base-v2.)*

---

## Phần 5: Tiêu Chí Kiểm Chứng & Checklist Tiến Độ Thực Thi

### 5.1. Cổng kiểm chứng kỹ thuật trước khi đưa số liệu vào bài báo
- [ ] **0% Rò rỉ & Toàn vẹn chỉ số:** Chạy `scripts/audit_index_integrity.py` trên cả 6 thư mục `aste_frozen_*` đạt 100% chỉ số hợp lệ, `0` hashtag còn trong văn bản, `0` giao nhau `train ∩ dev ∩ test`, và **cùng 1 mã `SHA-256`** cho `dev_triplets.txt` và `test_triplets.txt`.
- [ ] **Tương thích ngược mã nguồn:** Chạy `pytest tests/test_semeval_v2_adapter.py tests/test_ai_microservice_contract.py` xanh 100% sau khi nâng cấp `semeval_v2_loader.py`.
- [ ] **Khớp 1:1 tệp dự đoán:** Mọi tệp `predictions.jsonl` có đúng `N = 688` dòng, tái tạo trùng khớp tuyệt đối điểm Strict F1 trong báo cáo JSON.
- [ ] **Đồng nhất số liệu xuyên suốt bài báo:** Mọi con số trong Abstract, §1, §4, §6 và bảng kết quả `AI/results/` khớp đến từng chữ số thập phân.

### 5.2. Checklist thực thi từng bước

#### Giai đoạn 0 — Schema, Audit & Đóng băng dữ liệu
- [ ] Viết & chạy `scripts/dataset/audit_200_schema_drift.py` (xuất 200 mẫu audit 1A + 200 mẫu trắng đo IAA người thật).
- [ ] Hoàn tất chấm tay 200 mẫu (2 người độc lập) -> tính tỷ lệ drift hạ tầng và IAA (Strict F1, Relaxed F1, $\kappa$).
- [ ] Nếu drift $> 10\%$: cập nhật guideline và sửa nhóm mẫu drift; nếu $\le 10\%$: chốt nguyên trạng theo Phương án 1A.
- [ ] Viết & chạy `scripts/dataset/strip_provenance_and_freeze_splits.py` để tách hashtag ra metadata và tạo 6 thư mục `aste_frozen_*` đóng băng.
- [ ] Kiểm tra `audit_index_integrity.py` và khóa mã `SHA-256` của `dev`/`test`.

#### Giai đoạn 1 — Chuẩn hóa công cụ & mã nguồn
- [ ] Thêm `Triplet_Relaxed_Overlap` và `Triplet_IoU_50` vào `AI/adapters/semeval_v2_loader.py` (Phương án 2A).
- [ ] Viết `scripts/benchmarks/bootstrap_significance.py` (95% CI + Paired Bootstrap Koehn + tổng hợp `mean ± std`).
- [ ] Thêm `--seed`, đồng nhất `--max_len 256`, sửa `pad_token_id`, thêm `--save_predictions` cho `PhoBERT-base-v2` và `XLM-RoBERTa-base`.
- [ ] Nâng cấp `AI/adapters/seq2seq_semeval_v2.py` sang `--target_mode surface`, đồng nhất `num_beams` val/test, thêm `AI/vit5/base/semeval_v2/`.
- [ ] Thêm `--few_shot 5` vào `scripts/benchmarks/benchmark_llm_eval.py`.

#### Giai đoạn 2 — Thực nghiệm P0 (Bắt buộc)
- [ ] Chạy `PhoBERT-base-v2` trên `aste_frozen_real_only` (`5,504`).
- [ ] Chạy `XLM-RoBERTa-base` trên `aste_frozen_real_only` (`5,504`).
- [ ] Chạy `XLM-RoBERTa-base` trên `aste_frozen_real_plus_allsyn` (`11,373`).
- [ ] Chạy lại `PhoBERT-base-v2` trên `aste_frozen_real_plus_allsyn` (`11,373`, `max_len=256`).
- [ ] Chạy đối chứng sạch tương đương v3 (`aste_frozen_real_plus_v3syn`, `8,873`) cho `PhoBERT-base-v2` và `XLM-RoBERTa-base`.
- [ ] Chạy `Heuristic Baseline` sạch và chạy `bootstrap_significance.py` cho toàn bộ P0.

#### Giai đoạn 3 — Thực nghiệm P1
- [ ] Chạy `ViT5-base` (`VietAI/vit5-base`, surface-text) trên `Real-only` và `Real + All Syn`.
- [ ] Chạy `mT5-base` (`google/mt5-base`, surface-text) trên `Real-only` và `Real + All Syn`.
- [ ] Chạy `Gemma-4-26B` và `Qwen3.8-27B` ở chế độ Zero-shot và Few-shot ($k=5$) trên 688 câu test đóng băng.
- [ ] Chạy đa hạt giống (`3–5 seeds`) cho các mô hình trụ cột (`PhoBERT`, `XLM-R`, `ViT5`, `mT5`) và tổng hợp bảng `mean ± std`.

#### Giai đoạn 4 — Thực nghiệm P2 & Phân tích lỗi
- [ ] Chạy Synthetic Ablation theo 3 nguồn (`+expert_curation`, `+CDA`, `+phase4`) với 3 seeds.
- [ ] Viết & chạy `scripts/benchmarks/error_analysis_report.py` (6 nhóm lỗi, Strict vs. Relaxed theo độ dài Opinion, phân tích `POS`, phân tích tập con có/không tiền tố).

#### Song song — Viết bài báo & Chuẩn báo cáo tài nguyên (Xem chi tiết tại [QUY_TRINH_CHUAN_BAO_CAO_BAI_BAO_ASTE.md](QUY_TRINH_CHUAN_BAO_CAO_BAI_BAO_ASTE.md))
- [ ] Hoàn thành bản nháp **§3.1–§3.9** (khóa 1A + 2A + Index Convention + Provenance + Protocol Changelog v3→v4 + Bảng 1 kiểu Polish-ASTE).
- [ ] Chạy **English ASTE-Data-V2 Sanity Check** (tái lập điểm SemEval `14res`/`16res` bằng code của RadiNet để chứng minh không có lỗi mã nguồn).
- [ ] Chạy **Near-Duplicate Audit** (TF-IDF / MinHash $\ge 0.90$ giữa `5,504` train thật và `688` dev/test) + xuất `split_ids.json` kèm SHA-256.
- [ ] Gắn cờ phân tập **`news` (`39.4%`) vs. `social` (`60.6%`)** và báo cáo F1 tách riêng hai nhánh trên tập test 688.
- [ ] Hoàn thành bản nháp **§1**, **§2** (trích dẫn đủ nhóm A–F), **§4** (source mix chính xác + IAA người thật + tỷ lệ sửa QC + tỷ lệ chấp nhận synthetic), **§5/§6 skeleton**, **§7**.
- [ ] Soạn Phụ lục **Datasheet for Datasets** + **Data Statement for NLP (v2)** và chuẩn bị phát hành **GitHub + Zenodo DOI + tuyên bố bản quyền**.
- [ ] Điền số liệu cuối vào **§6**, cập nhật bảng tổng hợp `AI/results/BENCHMARK_TABLE.md`, rà soát đồng nhất toàn bài trước khi nộp.
