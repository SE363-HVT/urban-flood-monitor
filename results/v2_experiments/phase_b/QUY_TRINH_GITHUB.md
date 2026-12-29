# RadiNet · Duyệt M1–M5 và bàn giao bằng GitHub

**Bản chính thức trên main · 29/12/2026.** Thuận đã chấm đủ 500 mẫu. Hưng và agent đọc [hướng dẫn Bước 2.2](BAN_GIAO_B1_B2.md#hung-b22) để dựng release_v1, huấn luyện và trả kết quả. Phần dưới mô tả cách tính và bước Thuận làm sau khi Hưng trả dữ liệu.

## Cách tính

Tỷ lệ chấp nhận có hỗ trợ bằng số câu Thuận đánh dấu Đạt chia 100 cho từng phương pháp. Mỗi mẫu có gợi ý và có chức năng duyệt theo nhóm, nên đây là một người chấm có hỗ trợ. Không phải đánh giá mù, không tính hệ số đồng thuận giữa hai người. Chỉ tính tỷ lệ khi có đủ 500 quyết định. Tỷ lệ gộp 500 câu có trọng số ngang nhau giữa năm phương pháp, không đại diện cho tỷ lệ theo tổng số câu sinh.

Giữ riêng kết quả từng người chấm và kiểm tra tự động. Mẫu khảo sát được rút trước lượt lọc chất lượng bổ sung. Tỷ lệ của Thuận vẫn tính trên 100 câu mỗi bộ kể cả câu bị loại bằng luật sau đó. Bộ huấn luyện loại hợp của hai danh sách, mỗi câu bị loại một lần. Câu ngoài mẫu không được tính là đã chấm tay. Chạy lại kiểm tra chỉ số, KS và bất biến dev/test sau khi lọc.

## M5 · Sinh câu có kiểm soát và kiểm tra tính nhất quán của nhãn

Dữ liệu nguồn gồm 126 câu kèm nhãn trong `scripts/dataset/phase_b_m5.txt`. Bộ quy tắc giữ 124 câu trước khi lấy mẫu. Kết quả duyệt giữ 123 câu cho huấn luyện. BARTpho nhận văn bản và dự đoán để phân tích sự khác biệt so với nhãn gốc. Xem [phương pháp và ví dụ](SO_LIEU_PAPER_B1_B2.md#m5), [lượt đối chiếu ban đầu](m5_second_read.json) và [lượt HA1](m5_ha1_surface.json).

## Thuận chuẩn bị M6 sau khi Hưng trả đủ dự đoán

Lấy kết quả đã hợp nhất từ main. Đối chiếu mã commit và cấu hình huấn luyện với [bản dữ liệu đã duyệt](release_v1/manifest.json). Khôi phục 10 tệp dự đoán dev đúng tên và thứ tự trong `results/v2_experiments/phase_b/dev_from_hung/`. Giữ test riêng cho Bảng 6 và phân tích lỗi. Không chạy lại lệnh tạo phiếu hay phát hành M1–M5.

Dùng lệnh dưới đây để tạo các cấu hình thử M6 từ dữ liệu đã duyệt. Thư mục đầu ra phải chưa tồn tại.

```
python -B -m scripts.dataset.phase_b_human --restore results/v2_experiments/phase_b/release_v1 --dev-dir results/v2_experiments/phase_b/dev_from_hung --output results/v2_experiments/phase_b/m6_reviewed
```

Chỉ chọn bằng dev. Nếu thiếu câu không trùng hoặc KS không đạt, ghi nhận cấu hình bị chặn. Sinh thêm theo nguồn thắng trước khi chạy tỷ lệ còn thiếu. Duyệt mẫu M6 riêng.



### 29/12/2026 · M6 trên thuan/dot-b · Thuận đã duyệt lô

Đã ghi [quyết định của Thuận](m6_review_v1/lot_decision.json). Xem [quy trình nghiên cứu và số liệu](SO_LIEU_PAPER_B1_B2.md). Dữ liệu release_v1 chỉ chứa lô cũ. Dùng [hồ sơ bản mở rộng](m6_review_v1/review.json) để tra cứu sáu cấu hình.

Mở [phiếu 100 câu](../../../CHAM_100_M6.html), lưu Thuan_M6_100.json vào results/v2_experiments/phase_b/thu_nhan_json/. Kiểm tra từ gốc dự án bằng `python -B -m scripts.dataset.phase_b_m6_view results/v2_experiments/phase_b/thu_nhan_json/Thuan_M6_100.json`. Dùng trường human_accept_rate của phiếu m6_sample_v1 và rà soát các mã trong check_before_release. Phiếu lô cũ chỉ dùng để gửi góp ý. Chưa phát hành tập huấn luyện M6 cho Hưng.


### 29/12/2026 · Bước 2.2 · Thuận chốt dữ liệu M6 sau chấm mẫu

Đã nhận đủ 100 quyết định đúng phiên bản. **Human Accept-Rate đạt 98/100 = 98%** trên mẫu ứng viên M6 trước lọc. Thuận đã hoàn thành phần tạo dữ liệu, đo KS và duyệt mẫu. [Bản dùng huấn luyện](m6_release_v1/manifest.json) thay cho danh sách chờ duyệt. [Hướng dẫn Hưng chạy M6](BAN_GIAO_M6.md) áp dụng sau khi đồng bộ GitHub. Bản hiện được xác minh cục bộ, chưa đo F1 M6.


### 29/12/2026 · Bàn giao M6 qua main · Bước 2.2

Bản dùng cho Hưng là `m6_release_v1` trên main, thay cho hướng dẫn chờ đồng bộ phía trên. [Hướng dẫn 12 lượt](BAN_GIAO_M6.md) · [Tin nhắn gửi Hưng](TIN_NHAN_GUI_HUNG_M6.md). Đã thử dựng từ các tệp đầu vào lấy trực tiếp từ Git trong thư mục trống. Cả 6/6 bộ đạt, khớp mã băm và có 0 lỗi chỉ số. Hưng trả 37 tệp. Thuận kiểm tra lại điểm và chốt Bảng 6 trước Bước 2.3.


### 30/12/2026 · Bước 2.4 · H1–H6

Sau khi đồng bộ commit chứa [h24_v1](h24_v1/README.md) lên main, Hưng lấy bản main mới, ghi commit và làm theo [ba lệnh kiểm tra](h24_v1/BAN_GIAO_H1_H6.md). Dùng nhánh dữ liệu 1.960/3.544 đã xác minh. Thư mục sets/ được dựng tại máy nhận. Giữ private/ trên máy gốc. Kết quả GPU trả trong benchmark_h1_h6/ để lập Bảng 5.


### 30/12/2026 · Bàn giao Bước 2.4 qua main

Hưng dùng main có [biên bản đối chiếu](h24_v1/audit_run.json), thực hiện [hướng dẫn H1–H6](h24_v1/BAN_GIAO_H1_H6.md) và trả kết quả tại benchmark_h1_h6/. Script audit_step24_run dùng nhật ký cục bộ của Thuận. Trên máy huấn luyện chỉ cần ba lệnh trong hướng dẫn.
