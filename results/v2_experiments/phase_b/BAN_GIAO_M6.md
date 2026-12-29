# Bước 2.2 · Bàn giao M6 cho Hưng

Nhánh nhận là **main**. Từ cây làm việc sạch, chạy `git switch main`, `git pull --ff-only origin main`, rồi kiểm tra commit có [manifest](m6_release_v1/manifest.json), augmentation.json, scripts/dataset/phase_b_m6_release.py và các tệp dữ liệu thật đã dùng cho M1–M5. Ghi lại mã commit bằng `git rev-parse HEAD`. Mốc M1–M5 đã hoàn thành, giữ nguyên kết quả cũ.

## Dựng lại dữ liệu

Từ gốc dự án, trong môi trường đã dùng cho M1–M5, chạy

```bash
python -B -m scripts.dataset.phase_b_m6_release
```

Chờ dòng `M6 verified`. Lệnh kiểm tra mã băm, KS và chỉ số nhãn. Không cần phiếu cá nhân hay chạy lại khâu tạo câu. Mỗi tập nằm trong `results/v2_experiments/phase_b/m6_release_v1/aste_v2_aug_<mã>`. Trỏ đường dẫn dữ liệu của từng lượt vào đúng thư mục này. Không dùng thư mục m6_review_v1 để train.

| Mã | Nguồn | Số câu train |
|:---|:---|---:|
| m6_top2_30 | M5 + M4 | 7.155 |
| m6_top2_50 | M5 + M4 | 8.256 |
| m6_top2_100 | M5 + M4 | 11.008 |
| m6_top3_30 | M5 + M4 + M3 | 7.155 |
| m6_top3_50 | M5 + M4 + M3 | 8.256 |
| m6_top3_100 | M5 + M4 + M3 | 11.008 |

## Huấn luyện và trả kết quả

Chạy PhoBERT-base-v2 và BARTpho-syllable trên cả sáu tập, tổng 12 lượt. Theo [cấu hình M1–M5](benchmark_m1_m5/training_metadata_m1_m5.json), giữ seed 42, ngân sách tìm tham số và cách chọn checkpoint từng kiến trúc. Ghi lại mọi khác biệt nếu có. Chọn cấu hình bằng dev theo Triplet Strict F1, khi bằng điểm ưu tiên POS F1, báo cáo cả hai chỉ số. Chốt lựa chọn trước khi xem test. Giữ kết quả cả sáu cấu hình.

Trong `results/v2_experiments/phase_b/benchmark_m6/`, mỗi lượt lưu `<model>_<mã>_dev_pred.txt`, `<model>_<mã>_test_pred.txt`, `<model>_<mã>_metrics.json`. Model dùng `phobert_base_v2` hoặc `bartpho_syllable`. Giữ đúng thứ tự 688 dòng mỗi tập kể cả nhãn rỗng. Gửi thêm `training_metadata_m6.json` ghi commit, SHA-256 tập train, tham số, trial, epoch được chọn, môi trường và đường dẫn checkpoint. Không công khai thông tin liên hệ hay khóa truy cập. Thuận đối chiếu dự đoán, tính lại điểm và tổng hợp Bảng 6 trước khi phân tích lỗi ở Bước 2.3.

## Kiểm tra trước khi gửi Thuận

- Mỗi cặp mô hình và cấu hình có thư mục checkpoint, tệp Optuna và báo cáo riêng. Không ghi vào thư mục mặc định đang chứa mô hình cũ. Dùng đúng hai script trong trường `shared_training_settings` của metadata M1–M5. Mỗi lượt dùng 3 trial, 5 epoch mỗi trial, tối đa 25 epoch huấn luyện cuối, patience 5. PhoBERT dùng max_len 256. BARTpho dùng surface, dấu phân cách `|` và 4 beam.
- Ghi điểm dev của cả sáu cấu hình cho từng mô hình, tên cấu hình chọn và lý do vào metadata. Nếu mã huấn luyện tự xuất test, giữ tệp riêng và chỉ đọc điểm test sau khi khóa lựa chọn trên dev. Lưu cả lượt lỗi hoặc chạy lại trong lịch sử thí nghiệm.
- Ví dụ cho cặp đầu tiên là `phobert_base_v2_m6_top2_30_dev_pred.txt`, `phobert_base_v2_m6_top2_30_test_pred.txt` và `phobert_base_v2_m6_top2_30_metrics.json`. Giữ định dạng dự đoán như M1–M5 để Thuận tính lại điểm. Báo cáo Precision, Recall, F1 của Triplet Strict và từng loại nhãn, gồm POS.
- Kiểm đủ **12 dev + 12 test + 12 metrics + 1 metadata = 37 tệp**. Đẩy kết quả lên GitHub, báo Thuận nhánh, mã commit và đường dẫn. Giữ nguyên các mốc cũ, không đẩy checkpoint lớn, khóa truy cập hay dữ liệu liên hệ.
- Nếu bản sao Windows đã có từ trước báo lệch mã băm, kiểm tra xuống dòng của các tệp triplets bằng `git ls-files --eol data/processed/aste_frozen_v2_real_only`. Dùng bản sao sạch từ main nếu cần. Giữ nguyên kiểm tra SHA-256, không sửa dữ liệu tham chiếu.
