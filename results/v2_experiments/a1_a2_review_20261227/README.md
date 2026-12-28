# RadiNet · Kiểm định Đợt A

[Hai trang trình bày](Tom_Tat_TA1_TA2.pdf) · [Bảng kết quả](results.json) · [Lỗi còn lại](error_review.json)

Thực nghiệm ngày 27/12/2026. Ngày 28/12 đối chiếu lại từng bài, chạy lại kiểm thử và bổ sung phép thử 150 tên hành chính. Thư mục dùng ngày bắt đầu thực nghiệm.

## Đọc kết quả

| Thư mục hoặc tệp | Ý nghĩa |
| --- | --- |
| [geo150.json](geo150.json) và [places150.json](places150.json) | Hai phép thử riêng. Một bên rút bài đăng, bên kia rút tên hành chính rồi đặt vào câu mẫu. |
| [review11.json](review11.json) và [review40.json](review40.json) | Rà lỗi và nhãn tạm. Cùng một trợ lý đọc lại. |
| [v3](../ai_integrated_20261227/final/) và [đối chứng thời tiết](../ai_integrated_20261227/matched/) | Bản đã tích hợp trước khi rà 11 bài. |
| [v4](v4/) và [v5](v5/) | Bản sửa lần đầu và bản cuối. Tên v3–v5 chỉ các lần sửa quy tắc xử lý. Hệ số học và ngưỡng vận hành giữ nguyên. |
| [later](later/) | 83 bài từ kho dự án trong khoảng 01/11–26/12/2026. Đã dùng kết quả lần đầu để phát triển v5. |
| [independent](independent/) | 100 bài lưu trữ tách riêng trước khi đọc và chấm cho v5. Chưa có người gán nhãn độc lập. |
| [regression.json](regression.json) | 97 kiểm thử tự động và 1 kiểm thử Spark theo giờ. Loại kịch bản thu thập mạng xã hội trực tiếp. |

Trong hai tập ngoài bộ cũ, `stream.json` lưu lượt qua Kafka và Spark. `features.json` lưu đầu vào đã định vị và thời tiết. `decision_v*.json` lưu kết quả đối chiếu khâu quyết định trên cùng đầu vào từng tập. Cả ba bản đều tính bài thiếu vị trí là chưa xác nhận. Chỉ loại khỏi phép tính nhị phân các bài có nhãn trống. Lượt phát lại đầu ở tập lưu trữ bị dừng do thiếu xác nhận nguồn AI. Chỉ lượt đủ nguồn và khớp đầu ra v5 mới được dùng.

Không sử dụng các con số này để ước lượng độ chính xác của video, sai số GPS, tải trực tuyến hay số trận ngập thực sự. Bài đăng có thể nói về cùng một sự kiện. Tập 100 bài là dữ liệu lưu trữ có lọc từ khóa. Các bài đã được xem trong quá trình phân tích lỗi sau đo, do đó cần tập khác để kiểm tra phiên bản tiếp theo.

## Kiểm tra không ghi dữ liệu

Chạy từ thư mục gốc dự án trong PowerShell.

```powershell
.\.venv\Scripts\python.exe -B results/v2_experiments/a1_a2_review_20261227/verify_review.py
```

Lệnh đối chiếu mã SHA-256, nhãn, ma trận nhầm lẫn, F1 và số lượng bài qua từng tầng từ dữ liệu đã lưu. Không cần Docker cho bước này. Mã nguồn thay đổi sau mốc khóa sẽ được phát hiện.

Các tệp tạo kết quả dùng chế độ tạo mới để bảo vệ số cũ. Nếu làm thực nghiệm khác, dùng thư mục mới và môi trường tách biệt. Các tệp `v5_to_v*.diff` ghi khác biệt theo chiều từ bản cuối về bản cũ để tra cứu. Không áp dụng lên dự án đang dùng.
