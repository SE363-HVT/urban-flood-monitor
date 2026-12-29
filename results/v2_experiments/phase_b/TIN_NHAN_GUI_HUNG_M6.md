# Bàn giao M6 · Bước 2.2

Hưng ơi, Thuận đã chốt dữ liệu M6 của Bước 2.2. Nhờ Hưng và agent lấy main mới nhất từ cây làm việc sạch bằng `git switch main` rồi `git pull --ff-only origin main`. Ghi lại `git rev-parse HEAD`. Đọc `results/v2_experiments/phase_b/BAN_GIAO_M6.md` trước khi chạy. M1–M5 đã xong, giữ nguyên các kết quả cũ.

Từ gốc dự án chạy `python -B -m scripts.dataset.phase_b_m6_release`. Chờ đủ sáu bộ và dòng `M6 verified` rồi mới chạy GPU. Dữ liệu nằm ở `results/v2_experiments/phase_b/m6_release_v1/aste_v2_aug_<mã>`. Nếu kiểm tra lỗi, báo Thuận kèm log, không bỏ qua kiểm tra hoặc sửa dữ liệu gốc.

Chạy PhoBERT-base-v2 và BARTpho-syllable trên Top 2 và Top 3, mỗi tổ hợp có ba tỷ lệ 30%, 50%, 100%. Tổng 12 lượt. Giữ seed 42 và quy trình M1–M5, tách checkpoint từng lượt. Chọn cấu hình cho từng mô hình bằng Triplet Strict F1 trên dev, dùng POS F1 khi bằng điểm. Chốt lựa chọn trước khi xem test, lưu kết quả tất cả các lượt.

Gửi lại trong `results/v2_experiments/phase_b/benchmark_m6/` đủ 12 dev_pred.txt, 12 test_pred.txt, 12 metrics.json và training_metadata_m6.json theo đúng tên trong hướng dẫn. Mỗi tệp dự đoán đủ 688 dòng đúng thứ tự, kể cả nhãn rỗng. Nhớ ghi cấu hình, mã băm train, trial, epoch và cấu hình thắng trên dev. Push kết quả lên GitHub rồi báo Thuận nhánh, mã commit và đường dẫn để Thuận kiểm tra lại và chốt Bảng 6. Cảm ơn Hưng!
