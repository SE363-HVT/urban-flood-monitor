# RadiNet · Bàn giao Bước 2.1 và 2.2 · 28/12/2026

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

## Hưng chạy từ GitHub

Dùng **release_v1** trên nhánh `thuan/dot-b`. Các tệp m1.json đến m5.json nằm ngoài release_v1 là dữ liệu trước khi duyệt. Không dùng bản pilot hoặc ZIP để huấn luyện. Từ thư mục gốc của bản mã có commit này, chạy trong môi trường Python của dự án với SciPy.

```bash
python -B -m unittest tests.test_phase_b_release_v1
python -B -m scripts.dataset.phase_b_human --restore results/v2_experiments/phase_b/release_v1 --output data/processed/thu_nhan_b_v1
```

Lệnh thứ hai tạo 5 thư mục có tiền tố `aste_v2_aug_` và hậu tố `m1`, `m2_short`, `m3`, `m4`, `m5`. Lệnh từ chối ghi đè nếu thư mục đích đã tồn tại. [Bảng số liệu và mã băm](release_v1/manifest.json) dùng để kiểm tra phiên bản.

Huấn luyện riêng PhoBERT và BARTpho trên mỗi bộ theo cùng quy trình so sánh. Giữ kết quả Expert của Đợt A làm mốc lịch sử. Đưa 10 dự đoán **dev** về nhánh `hung/dot-b`, ghi rõ commit dữ liệu, seed và cấu hình. Đặt tên theo mẫu `{phobert_base_v2|bartpho_syllable}_{m1|m2_short|m3|m4|m5}_dev_pred.txt`. Ví dụ `phobert_base_v2_m2_short_dev_pred.txt`. Giữ thứ tự 688 câu. Khi chia sẻ công khai, dùng mã dòng thay cho văn bản có thông tin liên hệ và khôi phục trên máy trước khi tính điểm.

Thuận dùng 10 kết quả dev để chọn thành phần M6 theo [quy trình GitHub](QUY_TRINH_GITHUB.md). Không dùng kết quả test để chọn. Ba bộ lớn nhất hiện chỉ có 2.182 câu khác nhau, thấp hơn mức 50% cần 2.752 câu. Giữ nguyên điều kiện số lượng và kiểm tra KS khi trộn.
