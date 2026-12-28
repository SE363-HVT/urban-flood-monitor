# RadiNet · Duyệt M1–M5 và bàn giao bằng GitHub

**Bản chính thức trên main · 29/12/2026.** Thuận đã chấm đủ 500 mẫu. Hưng và agent đọc [hướng dẫn Bước 2.2](BAN_GIAO_B1_B2.md#hung-b22) để dựng release_v1, huấn luyện và trả kết quả. Phần dưới mô tả cách tính và bước Thuận làm sau khi Hưng trả dữ liệu.

## Cách tính

Tỷ lệ chấp nhận có hỗ trợ bằng số câu Thuận đánh dấu Đạt chia 100 cho từng phương pháp. Mỗi mẫu có gợi ý và có chức năng duyệt theo nhóm, nên đây là một người chấm có hỗ trợ. Không phải đánh giá mù, không tính hệ số đồng thuận giữa hai người. Chỉ tính tỷ lệ khi có đủ 500 quyết định. Tỷ lệ gộp 500 câu có trọng số ngang nhau giữa năm phương pháp, không đại diện cho tỷ lệ theo tổng số câu sinh.

Giữ riêng kết quả từng người chấm và kiểm tra tự động. Mẫu khảo sát được rút trước lượt lọc chất lượng bổ sung. Tỷ lệ của Thuận vẫn tính trên 100 câu mỗi bộ kể cả câu bị loại bằng luật sau đó. Bộ huấn luyện loại hợp của hai danh sách, mỗi câu bị loại một lần. Câu ngoài mẫu không được tính là đã chấm tay. Chạy lại kiểm tra chỉ số, KS và bất biến dev/test sau khi lọc.

## M5

Tên dùng cho bản hiện tại là “Sinh câu bằng mô hình ngôn ngữ và kiểm tra bằng quy tắc, có đối chiếu BARTpho”. Mục tiêu là sinh cả câu nhiều địa danh với sắc thái khác nhau và câu không có bộ ba. Giữ 126 câu đầu vào trong scripts/dataset/phase_b_m5.txt, gồm nhãn được đánh dấu sẵn. Bộ quy tắc kiểm tra độ dài, giao nhau và tín hiệu ngôn ngữ, giữ 124 câu gồm 10 câu rỗng. Không có thí nghiệm tách riêng hiệu quả của bước tự phản biện. Không mô tả đây là hai LLM độc lập gán nhãn hay tự phản biện nhiều vòng.

BARTpho đọc văn bản trần của 126 câu, không nhận nhãn hay quyết định của Thuận. So sánh tập bộ ba theo chuỗi, chuẩn hóa Unicode, khoảng trắng và hoa thường. Đây là phép đối chiếu riêng, không phải Strict F1 theo chỉ số từ. BARTpho là một kiến trúc cũng dùng trong thí nghiệm sau. Không dùng dự đoán của nó để xóa mẫu, sửa nhãn hoặc chọn tỷ lệ M6. Không dùng điểm khớp để suy ra độ chính xác nhãn. Xem m5_second_read.json và m5_disagreements.json. Không công bố trọng số mô hình. Tệp trọng số cục bộ không nằm trong Git, có mã băm để đối chiếu.

## Thuận chuẩn bị M6 sau khi Hưng trả đủ dự đoán

Lấy kết quả đã hợp nhất từ main. Đối chiếu mã commit và cấu hình huấn luyện với [bản dữ liệu đã duyệt](release_v1/manifest.json). Khôi phục 10 tệp dự đoán dev đúng tên và thứ tự trong `results/v2_experiments/phase_b/dev_from_hung/`. Giữ test riêng cho Bảng 6 và phân tích lỗi. Không chạy lại lệnh tạo phiếu hay phát hành M1–M5.

Dùng lệnh dưới đây để tạo các cấu hình thử M6 từ dữ liệu đã duyệt. Thư mục đầu ra phải chưa tồn tại.

```
python -B -m scripts.dataset.phase_b_human --restore results/v2_experiments/phase_b/release_v1 --dev-dir results/v2_experiments/phase_b/dev_from_hung --output results/v2_experiments/phase_b/m6_reviewed
```

Chỉ chọn bằng dev. Nếu thiếu câu không trùng hoặc KS không đạt, ghi nhận cấu hình bị chặn. Sinh thêm theo nguồn thắng trước khi chạy tỷ lệ còn thiếu. Duyệt mẫu M6 riêng.
