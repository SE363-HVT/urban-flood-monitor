# Kết quả Thực nghiệm Dời Toàn bộ Dữ liệu Synthetic về Tập Train (`aste_real_eval_syn_train`)

| Mô hình | Cấu hình Tập dữ liệu | Tập Train (Thật + Syn) | Tập Test (Thật / Syn) | Strict F1 (%) | Strict F1 trên Thật (%) | Aspect F1 (%) | Opinion F1 (%) | NEG / NEU / POS F1 (%) | Macro-Pol F1 (%) | Empty Rej F1 (%) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **PhoBERT-base-v2** *(mới nhất)* | `aste_real_eval_syn_train` *(dời toàn bộ syn về train)* | 11,373 (5,504 + 5,869) | **688 / 0 (100% thật)** | **48.98** | **48.98** | 85.12 | 53.74 | 51.29 / 45.67 / 28.07 | 41.68 | 53.66 |
| **PhoBERT-base-v2** | `aste_v3_format` *(trước khi tách syn)* | 8,199 (có syn v3) | 708 / 317 | 63.15 | 45.35 | 88.37 | 67.02 | 55.01 / 55.86 / 86.07 | 65.65 | 50.25 |
| **XLM-RoBERTa-base** *(top 1 v3)* | `aste_v3_format` *(trước khi tách syn)* | 8,199 (có syn v3) | 708 / 317 | 64.44 | 48.21 | 90.79 | 67.61 | 56.33 / 60.41 / 86.11 | 67.62 | 53.50 |
| **XLM-RoBERTa-base** | `aste_v4_train_only_syn` *(chỉ dời phase4 syn)* | 10,699 (+2,500 phase4) | 708 / 317 *(test v3 cũ)* | 60.77 | 41.73 | 85.73 | 64.81 | 52.85 / 48.63 / 84.92 | 62.13 | 41.00 |
| **XLM-RoBERTa-base** | `aste_real_eval_syn_train` *(dời toàn bộ syn về train)* | 11,373 (5,504 + 5,869) | **688 / 0 (100% thật)** | *Chưa chạy* | *Chưa chạy* | — | — | — | — | — |

Sau khi dời toàn bộ `5,869` mẫu synthetic (`2,483` expert curation + `886` CDA + `2,500` phase4) sang riêng tập `train` và đánh giá trên tập `dev`/`test` 100% dữ liệu thực tế (`688` câu, 0 rò rỉ), **PhoBERT-base-v2** đạt **48.98% Strict F1** (tăng `+3.63` điểm so với mức `45.35%` trên phần dữ liệu thật của v3, đồng thời lộ rõ điểm nghẽn ở `Opinion F1 = 53.74%` và `POS F1 = 28.07%` khi không còn điểm ảo từ mẫu synthetic trong tập test). Hiện mới chỉ có **PhoBERT-base-v2** hoàn tất trên split sạch này, còn **XLM-RoBERTa-base** (mô hình cao nhất ở v3) và thí nghiệm đối chứng **Real-only Train** vẫn chưa chạy trên `aste_real_eval_syn_train`.
