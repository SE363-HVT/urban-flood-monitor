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


### 29/12/2026 · Đã nhận đủ kết quả

Đã kiểm tra 37/37 tệp M6 và 13/13 tệp SemEval. [Bảng 6 và kết quả kiểm tra](SO_LIEU_PAPER_B1_B2.md) · [Số liệu chi tiết](verified_hung_406668a.json). Phần tiếp theo của Thuận là phân tích lỗi E1–E6.


### 29/12/2026 · Biên bản chốt riêng Bước 2.2 sau khi nhận kết quả M6

- [x] **Bước 2.2 đã hoàn thành cho cả Thuận và Hưng.** Mục này cập nhật trạng thái của danh sách công việc ban đầu. Số liệu chốt nằm ở [Bảng 6 trong sổ Paper](SO_LIEU_PAPER_B1_B2.md#bảng-6--so-sánh-phương-pháp-tăng-cường-dữ-liệu-tiếng-việt) và [tệp đối chiếu Bước 2.2](closure_step22_406668a.json).

| Nội dung | Kết quả kiểm tra |
|:---|:---|
| Chấm 100 câu mỗi phương pháp | M1 đạt 100, M2 đạt 100, M3 đạt 95, M4 đạt 99, M5 đạt 99, M6 đạt 98. Tổng cộng 600 quyết định. |
| Độ lệch phân bố độ dài cụm mô tả | Cả 5 bộ M1–M5 và 6 cấu hình M6 đều có KS dưới 0,25. Hai câu bị loại đã được thay trong dữ liệu M6. |
| Kết quả huấn luyện | Đủ 10 lượt M1–M5, 12 lượt M6 và 2 mốc M0 có sẵn. Hưng đã giao đủ 37 tệp M6 ở commit dbc4062. |
| Kiểm tra Bảng 6 | Đã tính lại từ 48 tệp dự đoán, mỗi tệp 688 câu. Cả 14 hàng × 5 chỉ số đều khớp ở sổ Paper, kế hoạch, lộ trình và nhật ký. |

**Kết quả M6 dùng trong Bảng 6.** PhoBERT chọn Top 3 ở tỷ lệ 30% với Strict F1 trên dev 51,99%, trên test 47,94% và POS F1 trên test 25,00%. BARTpho chọn Top 2 ở tỷ lệ 50% với ba chỉ số tương ứng 46,61%, 42,07% và 18,57%. Việc chọn chỉ dựa trên dev. Không còn đầu ra nào cần Hưng nộp bổ sung cho Bước 2.2.


### 29/12/2026 · Chốt Bước 2.3 · Phân tích lỗi trước và sau tăng cường

- [x] **Thuận đã hoàn thành Bảng 7, Bảng 8 và Hình 2.** Hưng đã hoàn thành kiểm tra SemEval ở commit `406668a`. Hai phần của Bước 2.3 đã đủ.
- [Báo cáo 3 trang](step23_thuan/Bao_cao_2_3.pdf) · [Bản HTML](step23_thuan/Bao_cao_2_3.html) · [Hình 2 dạng vector](step23_thuan/Hinh_2.svg) · [Kết quả đối chiếu](step23_thuan/audit.json).


### 29/12/2026 · Xác nhận hoàn thành Bước 2.3 trước bàn giao

- [x] **Thuận** · Đã dựng lại phân tích M0 và M6 từ bốn tệp dự đoán. Đối chiếu 2.752 lượt câu, 24 dòng Bảng 7, 40 dòng Bảng 8a, 36 ô ma trận, 48 ví dụ và bốn hình theo từng mô hình. Cả bốn bản Bảng 7 trong tài liệu khớp số đo. [Báo cáo ba trang](step23_thuan/Bao_cao_2_3.pdf) · [Hình 2](step23_thuan/Hinh_2.svg).
- [x] **Hưng** · Đã kiểm lại đủ 13 tệp SemEval. Tính lại Strict F1 từ tám tệp dự đoán dev và test trên đúng dữ liệu 14res và 16res. Điểm test theo thứ tự 14res rồi 16res là 72,50% và 70,02% với XLM-R, 72,05% và 68,03% với mT5. [Hồ sơ đối chiếu](verified_hung_406668a.json).
- **Chuẩn bị 2.4** · Mục 5.3 đặt mục tiêu 2.027 câu thuộc Phase 1 và 2 trong 5.504 câu train. Điều kiện master_idx < 2500 chỉ trả về 1.960 câu train, 265 câu dev và 275 câu test. Điều kiện này chưa xác định được nguồn gán nhãn. Cần truy vết record_id và văn bản qua các lần chuẩn hóa trước khi chốt danh sách. Chưa tách dữ liệu hay gọi dịch vụ gán nhãn.
