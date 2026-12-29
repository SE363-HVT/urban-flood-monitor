# Bàn giao Hưng và agent · Bước 2.2 · M1–M5

Hưng ơi, Thuận đã hoàn thành Bước 2.1 và bàn giao năm bộ dữ liệu đầu tiên của Bước 2.2 trên `main`. Nhờ Hưng và agent phụ trách **10 lượt huấn luyện cho Bảng 6**, gồm PhoBERT-base-v2 và BARTpho-syllable trên từng bộ M1, M2, M3, M4, M5.

**1. Lấy mã nguồn và đọc hướng dẫn**

Từ bản làm việc sạch, chạy `git switch main`, `git pull --ff-only origin main` rồi `git rev-parse HEAD`. Ghi lại mã commit đã lấy. Đọc mục 3 của [kế hoạch Đợt B](../../../documents/dataset_pipeline_v2/KE_HOACH_THUC_HIEN_GIAI_DOAN_8_10_THUC_NGHIEM_VA_CHAY_MODEL.md) để nắm phân công. Dùng [hướng dẫn Bước 2.2](BAN_GIAO_B1_B2.md#hung-b22) để dựng dữ liệu và đặt tên kết quả.

**2. Dựng năm bộ dữ liệu đã duyệt**

Chạy từ thư mục gốc dự án trong môi trường Python có SciPy.

```bash
python -B -m unittest tests.test_phase_b_release_v1
python -B -m scripts.dataset.phase_b_human --restore results/v2_experiments/phase_b/release_v1 --output data/processed/thu_nhan_b_v1
```

Mỗi thư mục dưới `data/processed/thu_nhan_b_v1/` đã có đủ 5.504 câu thật và phần bổ sung của riêng phương pháp đó. Dùng trực tiếp từng thư mục một lần cho mỗi mô hình. Không cộng thêm 5.504 câu lần nữa. Giữ nguyên thứ tự 688 câu dev và 688 câu test trong mỗi bộ.

| Thư mục | Mã dùng trong tên tệp | Số câu train |
|:---|:---|---:|
| `aste_v2_aug_m1` | `m1` | 7.437 |
| `aste_v2_aug_m2_short` | `m2_short` | 5.597 |
| `aste_v2_aug_m3` | `m3` | 5.625 |
| `aste_v2_aug_m4` | `m4` | 5.630 |
| `aste_v2_aug_m5` | `m5` | 5.627 |

M1 đã lọc nên cần huấn luyện mới cho Đợt B. M2 dùng bản `m2_short`. M5 đã hoàn tất kiểm tra và duyệt mẫu. Nếu số câu lệch bảng, kiểm tra bản `release_v1` và đường dẫn trước khi chạy GPU. Giữ nguyên dữ liệu, nhãn và kết quả Đợt A.

**3. Giữ điều kiện so sánh với Đợt A**

Hai mô hình đã có kết quả Đợt A trên 5.504 câu thật. Trong kế hoạch, nhóm gọi bộ dữ liệu gốc đó là M0 hoặc Real-only. **Không cần chạy thêm M0.** Mục đích là so sánh từng mô hình trước và sau khi bổ sung dữ liệu. Giữ seed 42, quy trình huấn luyện, cách chọn checkpoint trên dev và cách tính điểm của từng kiến trúc. Ghi lại cấu hình, mã băm tập train, epoch được chọn và mã commit. Lưu checkpoint và kết quả Đợt B riêng.

**4. Gửi kết quả để Thuận làm M6**

Mỗi lượt xuất ba tệp có cùng tiền tố `{model}_{method}`. Dùng `phobert_base_v2` hoặc `bartpho_syllable` cho model và mã ở bảng trên cho method. Ba tệp của PhoBERT trên M2 sẽ có tên như sau.

- `phobert_base_v2_m2_short_dev_pred.txt` để Thuận chọn phương pháp cho M6.
- `phobert_base_v2_m2_short_test_pred.txt` để so sánh lỗi ở Bước 2.3.
- `phobert_base_v2_m2_short_metrics.json` để tổng hợp Bảng 6.

Kiểm tra đủ **10 dev, 10 test và 10 metrics**. Mỗi tệp dự đoán có 688 dòng đúng thứ tự, kể cả câu có danh sách dự đoán rỗng. Theo hướng dẫn bàn giao, đặt dev trong `results/v2_experiments/phase_b/dev_from_hung/`, test và metrics trong `results/v2_experiments/phase_b/benchmark_m1_m5/`. Nếu có thông tin liên hệ, dùng mã dòng hoặc mã băm kèm cách khôi phục cục bộ trước khi chia sẻ công khai.

Khi hoàn tất, đồng bộ kết quả qua GitHub và báo Thuận nhánh, mã commit cùng đường dẫn. Thuận dùng 10 tệp dev để chọn và phối trộn M6 rồi bàn giao lại cho Hưng. Lượt này Hưng chỉ cần chạy M1–M5. Cảm ơn Hưng!


### 29/12/2026 · Bước 2.2 · Thuận chốt dữ liệu M6 sau chấm mẫu

Đã nhận đủ 100 quyết định đúng phiên bản. **Human Accept-Rate đạt 98/100 = 98%** trên mẫu ứng viên M6 trước lọc. Thuận đã hoàn thành phần tạo dữ liệu, đo KS và duyệt mẫu. [Bản dùng huấn luyện](m6_release_v1/manifest.json) thay cho danh sách chờ duyệt. [Hướng dẫn Hưng chạy M6](BAN_GIAO_M6.md) áp dụng sau khi đồng bộ GitHub. Bản hiện được xác minh cục bộ, chưa đo F1 M6.


### 29/12/2026 · Bàn giao M6 qua main · Bước 2.2

Bản dùng cho Hưng là `m6_release_v1` trên main, thay cho hướng dẫn chờ đồng bộ phía trên. [Hướng dẫn 12 lượt](BAN_GIAO_M6.md) · [Tin nhắn gửi Hưng](TIN_NHAN_GUI_HUNG_M6.md). Đã thử dựng từ các tệp đầu vào lấy trực tiếp từ Git trong thư mục trống. Cả 6/6 bộ đạt, khớp mã băm và có 0 lỗi chỉ số. Hưng trả 37 tệp. Thuận kiểm tra lại điểm và chốt Bảng 6 trước Bước 2.3.
