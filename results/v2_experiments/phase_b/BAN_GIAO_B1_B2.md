# RadiNet · Bàn giao Bước 2.1 và 2.2 · 29/12/2026

> **Cập nhật 29/12/2026 · Hưng và agent bắt đầu ở đây**
>
> Lấy bản mới nhất từ `origin/main`. Bước 2.1 đã xong. Việc cần làm ngay ở Bước 2.2 là huấn luyện **PhoBERT-base-v2 và BARTpho-syllable trên từng bộ M1–M5**. Tổng cộng 10 lượt theo cấu hình chuẩn. Thuận sẽ chuẩn bị M6 khi nhận đủ 10 dự đoán dev. Sau đó Hưng mới huấn luyện M6 để hoàn tất Bảng 6.
>
> [Tin nhắn gửi Hưng và agent](TIN_NHAN_GUI_HUNG_B2.md) · [Đi thẳng đến lệnh dựng dữ liệu và danh sách tệp cần trả](#hung-b22) · [Kế hoạch Đợt B, mục 3](../../../documents/dataset_pipeline_v2/KE_HOACH_THUC_HIEN_GIAI_DOAN_8_10_THUC_NGHIEM_VA_CHAY_MODEL.md) · [Số liệu cho bài báo](SO_LIEU_PAPER_B1_B2.md)

**Bước 2.1 đã chốt.** Đối chiếu 16 tệp dự đoán trên cùng 688 câu test thật của Hưng, gồm 959 bộ ba địa điểm, mô tả và sắc thái. Khi chỉ huấn luyện trên dữ liệu thật, cả 8 hệ thống đều gặp nhiều nhất lỗi xác định địa điểm (E1). Riêng PhoBERT có 389/767 lượt lỗi thuộc nhóm này. F1 khi yêu cầu khớp chính xác toàn bộ bộ ba là 45,87% với PhoBERT và 46,50% với XLM-R. [Đối chiếu nguồn](source_audit.json) · [Phân tích từng mô hình](step21).

**Bước 2.2 đã chốt phần M1–M5 của Thuận.** Thuận quyết định Đạt hoặc Loại trên 100 câu mỗi phương pháp. Phiếu hiển thị gợi ý để tham khảo. Cột “Thuận duyệt” tính theo quyết định cuối của Thuận. Cột “Qua quy tắc” tính riêng theo kiểm tra tự động trên cùng 100 câu. Cột “Cùng đạt” đếm các câu thỏa cả hai điều kiện.

| Phương pháp | Thuận duyệt | Qua quy tắc | Cùng đạt | Số câu ban đầu | Giữ để thêm | Tổng câu train | KS |
|:---|---:|---:|---:|---:|---:|---:|---:|
| M1 · Lọc câu chuyên gia | 100 | 100 | 100 | 1.933 | 1.933 | 7.437 | 0,2368 |
| M2 · Sửa cụm mô tả ngắn | 100 | 89 | 89 | 105 | 93 | 5.597 | 0,1959 |
| M3 · Đổi địa danh, kiểm tra theo ngữ cảnh | 95 | 85 | 81 | 147 | 121 | 5.625 | 0,1799 |
| M4 · Viết câu từ nhãn cho trước | 99 | 100 | 99 | 127 | 126 | 5.630 | 0,1214 |
| M5 · Sinh câu, kiểm tra bằng quy tắc và đối chiếu BARTpho | 99 | 100 | 99 | 124 | 123 | 5.627 | 0,1904 |
| **Tổng** | **493/500** | **474/500** | **468/500** | **2.436** | **2.396** | — | — |

- **Tỷ lệ người chấm chấp nhận là 98,6%.** Trong 500 câu, 468 câu cùng đạt, 25 câu chỉ Thuận duyệt, 6 câu chỉ qua quy tắc và 1 câu bị cả hai loại. Bốn nhóm cộng đủ 500. Tỷ lệ cùng đạt là 93,6%.
- **Trên toàn bộ 2.436 câu**, quy tắc loại 34 câu, Thuận loại 7 câu trong mẫu đã chấm. Có 1 câu trùng giữa hai danh sách nên loại 40 câu khác nhau. Còn 2.396 câu phân biệt, gồm 468 câu cùng đạt và 1.928 câu ngoài mẫu vượt kiểm tra tự động. Riêng M5 có 126 câu sinh ban đầu, 2 câu bị loại trước khi lấy mẫu, 123 câu cuối gồm 10 câu không có bộ ba.
- **Mỗi lần huấn luyện** dùng 5.504 câu thật cộng đúng một dòng ở cột “Giữ để thêm”. Không cộng năm cột train với nhau. Dev và test giữ nguyên 688 câu mỗi tập. KS đo độ lệch lớn nhất giữa hai phân phối tích lũy về số từ trong cụm mô tả của câu thêm và câu train thật. Cả 5 bộ đều dưới ngưỡng 0,25 và không có lỗi chỉ số từ. Đây là kết quả kiểm tra dữ liệu đầu vào. Điểm mô hình sau huấn luyện được đo riêng.

<a id="hung-b22"></a>
## Hưng thực hiện Bước 2.2 từ main

### 1. Lấy đúng dữ liệu

Trong bản làm việc sạch, từ thư mục gốc dự án, chạy các lệnh sau. Nếu đang có thay đổi chưa lưu, giữ chúng ở nhánh riêng trước khi chuyển nhánh. Nếu Git báo hai nhánh đã phân kỳ, dừng để đối chiếu lịch sử, không ép ghi đè.

```bash
git switch main
git pull --ff-only origin main
git rev-parse HEAD
```

Ghi lại mã commit vừa in để đối chiếu khi trả kết quả. Dữ liệu chính thức là [release_v1](release_v1/manifest.json), mã phiếu `cdf75a6de13a7f86`. Mốc `6405f78` ghi nhận dữ liệu ban đầu và `489bc96` ghi nhận lần đưa lên main. Luôn lấy **main mới nhất**. Không cần quay về hai commit cũ, dùng ZIP, chạy pilot, tạo phiếu, sinh lại dữ liệu hoặc thay đổi nhãn.

### 2. Dựng và kiểm tra năm bộ train

Dùng môi trường Python của dự án có SciPy. Hai lệnh dưới kiểm tra dữ liệu và dựng tập huấn luyện. Phần huấn luyện GPU thực hiện ở mục 3.

```bash
python -B -m unittest tests.test_phase_b_release_v1
python -B -m scripts.dataset.phase_b_human --restore results/v2_experiments/phase_b/release_v1 --output data/processed/thu_nhan_b_v1
```

Nếu thư mục đích đã tồn tại, lệnh sẽ từ chối ghi đè. Có thể chọn một thư mục đích mới và dùng đúng đường dẫn đó cho các lượt huấn luyện. Với đường dẫn mặc định, các thư mục sau đều nằm trong `data/processed/thu_nhan_b_v1/`.

| Thư mục | Số câu train | Điểm cần giữ nguyên |
|:---|---:|:---|
| `aste_v2_aug_m1` | 7.437 | Expert đã lọc, huấn luyện mới cho Đợt B |
| `aste_v2_aug_m2_short` | 5.597 | Cụm mô tả dài 2–6 token, giữ tên `m2_short` |
| `aste_v2_aug_m3` | 5.625 | Đổi địa danh và kiểm tra ngữ cảnh |
| `aste_v2_aug_m4` | 5.630 | Sinh câu từ nhãn POS và NEU |
| `aste_v2_aug_m5` | 5.627 | [Sinh câu có kiểm soát và kiểm tra tính nhất quán của nhãn](SO_LIEU_PAPER_B1_B2.md#m5) |

**M0 là bộ dữ liệu gốc của Đợt A.** Bộ này có 5.504 câu huấn luyện thật trong `data/processed/aste_frozen_v2_real_only/`. Hai kết quả Real-only đã có sẵn cho [PhoBERT](../main_table/phobert_base_v2_real_only_metrics.json) và [BARTpho](../main_table/bartpho_syllable_real_only_metrics.json). Hưng chỉ chạy 10 lượt cho M1–M5. Mỗi thư mục đã chứa 5.504 câu gốc và phần bổ sung tương ứng.

Mỗi bộ có 688 câu dev và 688 câu test theo đúng thứ tự của bộ gốc. Nếu số câu khác bảng, kiểm tra lại nguồn trước khi train. Giữ nguyên thư mục Đợt A và dùng đường dẫn đầu ra riêng cho Đợt B.

### 3. Huấn luyện và trả kết quả

1. Chạy riêng hai mô hình trên năm thư mục. Giữ quy trình và cách chấm của từng mô hình ở Đợt A, dùng seed 42. Lưu commit dữ liệu, mã băm tập train, cấu hình, seed, epoch và tiêu chí chọn checkpoint. Chọn bằng dev. Không dùng test để chọn checkpoint hay thành phần M6.
2. Mỗi cặp mô hình và phương pháp cần **ba tệp**. Dùng cùng tiền tố `{model}_{method}` với `model` là `phobert_base_v2` hoặc `bartpho_syllable`, `method` là `m1`, `m2_short`, `m3`, `m4` hoặc `m5`.

| Ví dụ cho PhoBERT trên M2 | Mục đích |
|:---|:---|
| `phobert_base_v2_m2_short_dev_pred.txt` | Thuận xếp hạng M1–M5 để chọn M6 |
| `phobert_base_v2_m2_short_test_pred.txt` | Thuận phân tích lỗi ở Bước 2.3 |
| `phobert_base_v2_m2_short_metrics.json` | Tổng hợp Bảng 6 của bài báo |

3. Trả đủ **10 dev, 10 test và 10 metrics**. Tệp dự đoán theo định dạng Đợt A, mỗi tệp 688 dòng khớp đúng câu và thứ tự của tập tương ứng. Đặt 10 tệp dev sau khi khôi phục trong `results/v2_experiments/phase_b/dev_from_hung/` để công cụ M6 đọc trực tiếp. Có thể lưu các tệp test và metrics trong `results/v2_experiments/phase_b/benchmark_m1_m5/`.
4. Bàn giao qua GitHub. Nếu làm trên nhánh `hung/dot-b`, lấy mốc từ main mới nhất, kiểm tra rồi hợp nhất kết quả vào main và gửi Thuận mã commit cùng đường dẫn. Không đưa khóa truy cập, phiếu riêng, bản sao tập train hay trọng số lên GitHub. Nếu câu gốc có thông tin liên hệ, chia sẻ dự đoán theo mã dòng hoặc mã băm kèm cách khôi phục cục bộ theo quy trình T-A3.

### 4. Khi nào chuyển bước?

Thuận dùng [quy trình M6](QUY_TRINH_GITHUB.md) sau khi có đủ 10 tệp dev. Ba bộ lớn nhất hiện chỉ có 2.182 câu khác nhau, thấp hơn mức 50% cần 2.752 câu. Giữ nguyên điều kiện số lượng và kiểm tra KS khi trộn. Hưng đợi Thuận bàn giao M6 đã duyệt trước khi chạy phần còn lại của Bảng 6. Bước 2.3 và 2.4 giữ nguyên phân công trong mục 3 của kế hoạch, ngoài phạm vi lượt giao M1–M5 này.



### 29/12/2026 · M6 trên thuan/dot-b · Thuận đã duyệt lô

Đã ghi [quyết định của Thuận](m6_review_v1/lot_decision.json). Xem [quy trình nghiên cứu và số liệu](SO_LIEU_PAPER_B1_B2.md). Dữ liệu release_v1 chỉ chứa lô cũ. Dùng [hồ sơ bản mở rộng](m6_review_v1/review.json) để tra cứu sáu cấu hình.

Mở [phiếu 100 câu](../../../CHAM_100_M6.html), lưu Thuan_M6_100.json vào results/v2_experiments/phase_b/thu_nhan_json/. Kiểm tra từ gốc dự án bằng `python -B -m scripts.dataset.phase_b_m6_view results/v2_experiments/phase_b/thu_nhan_json/Thuan_M6_100.json`. Dùng trường human_accept_rate của phiếu m6_sample_v1 và rà soát các mã trong check_before_release. Phiếu lô cũ chỉ dùng để gửi góp ý. Chưa phát hành tập huấn luyện M6 cho Hưng.


### 29/12/2026 · Bước 2.2 · Thuận chốt dữ liệu M6 sau chấm mẫu

Đã nhận đủ 100 quyết định đúng phiên bản. **Human Accept-Rate đạt 98/100 = 98%** trên mẫu ứng viên M6 trước lọc. Thuận đã hoàn thành phần tạo dữ liệu, đo KS và duyệt mẫu. [Bản dùng huấn luyện](m6_release_v1/manifest.json) thay cho danh sách chờ duyệt. [Hướng dẫn Hưng chạy M6](BAN_GIAO_M6.md) áp dụng sau khi đồng bộ GitHub. Bản hiện được xác minh cục bộ, chưa đo F1 M6.


### 29/12/2026 · Bàn giao M6 qua main · Bước 2.2

Bản dùng cho Hưng là `m6_release_v1` trên main, thay cho hướng dẫn chờ đồng bộ phía trên. [Hướng dẫn 12 lượt](BAN_GIAO_M6.md) · [Tin nhắn gửi Hưng](TIN_NHAN_GUI_HUNG_M6.md). Đã thử dựng từ các tệp đầu vào lấy trực tiếp từ Git trong thư mục trống. Cả 6/6 bộ đạt, khớp mã băm và có 0 lỗi chỉ số. Hưng trả 37 tệp. Thuận kiểm tra lại điểm và chốt Bảng 6 trước Bước 2.3.
