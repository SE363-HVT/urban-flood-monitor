# Minh chứng công khai Đợt A của Thuận

Hai tệp Veracity giữ toàn bộ số liệu trước và sau vá, gồm đặc trưng và dự đoán của 200 mẫu mỗi tệp. Bản công khai chỉ bỏ trường trích văn bản `text_snippet`.

`heuristic_predictions.json` giữ 688 cặp gồm SHA-256 của câu và dự đoán theo đúng thứ tự. Đây là Heuristic dùng kiểm tra T-A3, khác mô hình nền trong bảng chính của Hưng. Để chạy lại từ thư mục gốc, chọn đường dẫn đầu ra cục bộ chưa tồn tại ngoài kho.

```powershell
$pred = Join-Path $env:TEMP "radinet_heuristic_local.txt"
python results/v2_experiments/phase_a_public/restore_heuristic.py data/processed/aste_frozen_v2_real_only/test_triplets.txt $pred
if ($LASTEXITCODE -eq 0) { python scripts/eval/error_analysis_aste.py --pred $pred }
```

Công cụ kiểm tra thứ tự câu trước khi ghi và chỉ dùng phần văn bản của tập chuẩn. Tệp phục hồi có chứa văn bản gốc, chỉ sử dụng cục bộ.
