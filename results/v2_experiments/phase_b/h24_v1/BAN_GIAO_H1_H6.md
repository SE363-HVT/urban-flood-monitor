# RadiNet · Bước 2.4 · Dữ liệu H1–H6 cho Hưng

## Phiên bản dùng huấn luyện

Dùng `h24_v1` trên `main` có [biên bản kiểm tra](audit_run.json). Thuận đã xác nhận dùng số bản ghi theo nguồn gốc thực tế. Kế hoạch cũ ghi 2.027 và 3.477. Bản phát hành dùng **1.960 và 3.544**. Không thay đổi tập phát triển (dev) và tập kiểm tra (test), mỗi tập 688 câu.

Từ thư mục gốc của bản sao sạch, ghi lại `git rev-parse HEAD`. Dùng môi trường Python có NumPy và SciPy của Đợt B.

```bash
python -B -m scripts.dataset.step24_release
python -B -m unittest tests.test_step24
python -B -m scripts.eval.check_step24
```

Chờ dòng **H1-H6 verified** và kiểm tra cả ba bài kiểm thử dữ liệu trong lớp Release đã chạy. Dùng thư mục `results/v2_experiments/phase_b/h24_v1/sets/H1` đến `sets/H6`. Lệnh dựng lại dùng bản chỉ số nhãn đã khóa và tập thật. Không cần tải Qwen hay gọi dịch vụ ngoài. Nếu mã băm không khớp, giữ nguyên dữ liệu và lưu log lỗi. Không sửa nhãn H5 để tăng điểm.

| Nhánh | Số dòng train | Nội dung |
|:---|---:|:---|
| H1 | 5.504 | Toàn bộ train thật, trùng M0 từng byte |
| H2 | 3.544 | Phần còn lại sau khi loại các ID Phase 1–2 |
| H3 | 5.504 | Cùng thứ tự H1. Giữ H2, thay nhãn đúng 1.960 ID bằng H6 |
| H4 | 1.960 | Nhãn tham chiếu của Phase 1–2 trong bản thật đã khóa |
| H5 | 1.960 | Dự đoán đầu tiên chuyển về chỉ số từ theo bộ đọc của dự án |
| H6 | 1.960 | Dự đoán qua kiểm chứng, đọc lại có điều kiện và kiểm tra ranh giới |

## Điều kiện đối chứng

- H1 so với H2 đo tác động khi bỏ các bản ghi nguồn Phase 1–2. Tồn tại 79 dòng H2 có văn bản giống một dòng H4. Kiểm soát theo ID. Không diễn giải H2 là tập hoàn toàn chưa gặp các văn bản đó.
- H1 so với H3 giữ nguyên toàn bộ văn bản. H4, H5, H6 giữ nguyên cả ID và thứ tự. H4 so với H5 đo ảnh hưởng của nhãn thô. H5 so với H6 đo toàn bộ quy trình kiểm chứng có đọc lại. H4 so với H6 đo khoảng cách sau kiểm chứng.
- Dùng đúng cùng kiến trúc và quy trình giữa sáu nhánh. Để đối chiếu với Bảng 6, phương án bàn giao dùng PhoBERT-base-v2 và BARTpho-syllable, mỗi mô hình chạy đủ H1–H6, tổng cộng 12 lượt. Với mỗi kiến trúc giữ seed 42, cùng ngân sách Optuna, tiêu chí chọn checkpoint và cách tính điểm. Ghi lại cấu hình và từng lần chạy lỗi. Tách riêng checkpoint theo nhánh. Chọn bằng dev, giữ test cho đánh giá cuối.
- H5 là đối chứng thô. Chỉ số vị trí hợp lệ sau ánh xạ không đồng nghĩa tất cả nhãn đúng. Giữ mọi dòng kể cả danh sách rỗng. Không gọi bộ lọc gán nhãn lần nữa trong bộ nạp train. Ghi số dòng thực tế nạp và dừng kiểm tra nếu khác bảng.

## Đầu ra phục vụ Bảng 5

Đề xuất lưu trong `results/v2_experiments/phase_b/benchmark_h1_h6/`. Với từng mô hình và nhánh, lưu `<model>_<h1…h6>_dev_pred.txt`, `<model>_<h1…h6>_test_pred.txt` và `<model>_<h1…h6>_metrics.json`. Tên mô hình theo Bảng 6. Mỗi tệp dự đoán có 688 dòng đúng thứ tự. Ghi Precision, Recall, Strict F1, IoU-50 F1 và POS F1. Lưu thêm metadata gồm commit, SHA-256 train/dev/test, GPU, seed, tham số, các trial, epoch được chọn, thời gian và vị trí checkpoint.

Thực hiện Bootstrap ghép cặp 10.000 lần, seed 42 trên cùng 688 câu test cho các cặp H1−H2, H1−H3, H4−H5, H6−H5 và H4−H6. Báo chênh lệch theo thứ tự ghi, khoảng tin cậy 95%, p hai phía và hiệu chỉnh Holm cho các phép so sánh cùng chỉ số trong mỗi mô hình. Trả kết quả và commit để Thuận đối chiếu. Số đo H5/H6 so với H4 trong hồ sơ này đánh giá độ khớp nhãn trên train. Điểm test của mô hình sau huấn luyện do Hưng đo riêng.

## Kiểm tra trước khi trả kết quả

1. Đặt tên mô hình `phobert_base_v2` và `bartpho_syllable`. Mỗi tổ hợp mô hình và nhánh có 3 tệp. Ví dụ `phobert_base_v2_h1_dev_pred.txt`, `phobert_base_v2_h1_test_pred.txt`, `phobert_base_v2_h1_metrics.json`.
2. Trả đủ 12 × 3 = 36 tệp cùng `summary.json` chứa cấu hình chung, trạng thái 12 lượt, bảng điểm và kiểm định. Dùng định dạng SemEval của Bảng 6, giữ cả dòng có nhãn rỗng, không xáo thứ tự dự đoán. Đối chiếu số dòng thực tế nạp với bảng train và mã băm với manifest.json.
3. Tính lại điểm từ dự đoán trước khi push. Ghi rõ lượt lỗi, giữ kết quả từng nhánh và gửi mã commit. Trọng số lưu riêng, chỉ ghi đường dẫn và mã băm trong metadata.

## Tin nhắn để Thuận gửi sau khi đồng bộ main

Hưng ơi, phần dữ liệu Bước 2.4 đã sẵn sàng. Bạn pull main, kiểm tra có thư mục `results/v2_experiments/phase_b/h24_v1/` và cho agent đọc `BAN_GIAO_H1_H6.md` trong đó. Chạy đủ ba lệnh đầu file trước khi train. Số dòng đúng theo ID train là 1.960 của Phase 1–2 và 3.544 dòng còn lại. Dùng nguyên các bộ H1–H6 vừa dựng, giữ cả dòng rỗng ở H5 và H6. Đừng tự lấy thêm mẫu để bù lên 2.027.

Bạn chạy cả PhoBERT-base-v2 và BARTpho-syllable trên sáu nhánh (12 lượt), dùng chung dev/test mỗi tập 688 câu và làm Bảng 5. Nhớ trả cả dự đoán từng câu theo thứ tự gốc, cấu hình, kết quả và kiểm định ghép cặp theo mục đầu ra phía trên. Push kết quả vào `results/v2_experiments/phase_b/benchmark_h1_h6/` rồi gửi mình mã commit để đối chiếu. Điểm trong `h24_v1/scores.json` đo độ khớp nhãn ở train, tách riêng với Bảng 5 nhé.
