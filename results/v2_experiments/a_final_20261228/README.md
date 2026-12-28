# RadiNet • Đợt A ngày 28/12/2026

[Phiếu trình bày](Phieu_kiem_dinh_A.pdf) · [Số liệu và mã bài](results.json) · [Kiểm thử](regression.json)

## Mẫu và cách chấm

- Bộ gốc gồm 200 bài định vị và 200 bài xác nhận ngập. Hai nhóm kiểm tra khác gồm 150 bài địa lý và 150 tên đơn vị hành chính viết trong câu mẫu. Phần định vị chạy bằng GIS. Việc nhận đúng tên không chứng minh độ chính xác GPS.
- 40 bài thăm dò có 34 nhãn tạm. Hai nhóm 83 và 100 bài từ lần trước có lần lượt 75 và 88 nhãn đủ chấm. Đây là các tập đã dùng tìm lỗi.
- [Mã rút mẫu](draw.py) tạo danh sách ứng viên từ kho dự án. Giữ văn bản 25–115 ký tự có dấu thời gian và từ khóa ngập, triều cường, lội nước hoặc thất thủ. Lọc trùng với các bộ cũ qua văn bản chuẩn hóa, đường dẫn khi có, chuỗi con và một số cụm ba từ. Loại trùng chính xác với bộ master đã chuẩn hóa. Mã thực thi tạo biến pool và rows trong bộ nhớ.
- Hạt giống 28122026. Lấy 240 bài đầu trong 404 ứng viên, sau đó 80 bài kế tiếp. Danh sách và nhãn tạm được ghi riêng trước khi phát lại từng nhóm. [Nhóm 240](draw_labels.json) có 104 bài mô tả ngập, 85 bài còn lại đủ chấm và 51 bài chưa rõ hoặc nghi trùng. [Nhóm 80](extended_labels.json) có 34, 28 và 18 bài tương ứng. Chưa bảo đảm tách hoàn toàn theo đợt mưa hay nguồn huấn luyện. Một số bài chỉ có tiêu đề. Trợ lý AI đọc văn bản và hashtag, chưa có người chấm độc lập.
- Mục tiêu là bài mô tả ngập nước thực tế vừa xảy ra trong vùng phục vụ. Dự báo đơn thuần, công trình, nghĩa bóng, tin ngoài vùng hay thông tin đã hết ngập không đủ điều kiện cảnh báo. Chỉ trạng thái confirmed được tính là cảnh báo. Bài thiếu vị trí vẫn tham gia phép tính, bài chưa rõ nhãn bị loại khỏi phép tính nhưng có chạy qua luồng.
- Dùng 10.000 lần lấy mẫu lại theo cặp mã bài, hạt giống 28122026. Khoảng 95% là phân vị 2,5 và 97,5. Không hiệu chỉnh theo cụm sự kiện. Hai lần phát lại có thể khác thứ tự vi lô. Thời tiết dùng lại khi trùng tọa độ, thời gian và điều kiện triều. Các điểm mới được tra theo thời gian gốc.

## Đọc các thư mục

| Thư mục | Phạm vi |
| --- | --- |
| before, after | So sánh trước vá và bản sửa đầu trên cùng 240 bài. Đây là phép đo trước khi xem lỗi trên nhóm 240. |
| after7 | Chạy lại 240 bài sau khi sửa quy tắc nhận biết quan sát và đề xuất chống ngập cùng xuất hiện. Nhóm này đã dùng để phân tích lỗi. |
| extended, extended7 | 80 bài bổ sung không dùng để chọn quy tắc sửa. |
| core400, direct7 | 400 bài gốc qua Spark và kiểm tra trực tiếp, gồm cả kiểm tra 40 bài và mẫu đa phương tiện cục bộ. Tệp core400/a1.json chỉ là mốc tham chiếu cũ, dự đoán mới nằm ở core400/stream.json và direct7/a1.json. |
| archive7, later7 | Chạy lại 100 và 83 bài cũ. Kết quả đối chứng 83 bài trước vá là lần tính lại khâu quyết định của v5 trên dữ liệu Spark đã lưu. |
| archive, later, direct | Giữ lượt trung gian, kể cả lần quá hạn AI. Không thay đổi số cũ. |

Bản đầu v6 và bản cuối v7 đều giữ mô hình và ngưỡng hiện có. V7 thay đổi cách xử lý bằng chứng đang ngập trong bài có nội dung chống ngập. [Đối chiếu văn bản](rule_changes.json) cho thấy chỉ DEC_002 đổi điểm trong 320 bài mới. Trong nhóm 200 bài gốc, VER_081 là ví dụ người dân lội nước đồng thời tìm cách chống ngập.

## Môi trường và giới hạn

Docker Compose bigdata chạy Kafka, Kafka UI và Redis. Dùng Kafka tại 9092 với topic riêng, Redis Docker tách cổng từng lượt để không ghi đè dữ liệu ứng dụng. Spark, Delta, máy chủ Dashboard và AI chạy trên máy Windows. Đối chiếu API với Redis và tệp trạng thái. Phát lại văn bản cách nhau 60 giây mô phỏng, giữ ngày gốc cho thời tiết. Không đo tải liên tục hay xác minh ngoài thực địa. Thử đa phương tiện chỉ kiểm tra truyền dữ liệu và suy luận.

Một lượt khởi tạo bộ 240 dừng do định dạng danh sách, trước khi gửi dữ liệu. Khi chạy đồng thời, lần đo trực tiếp v6 có 1/200 yêu cầu quá 3 giây và lượt thăm dò bị dừng vì thiếu nguồn AI. Lượt 83 bài v6 có 33/75 yêu cầu phải chuyển sang quy tắc dự phòng. Kết quả cuối dùng các lượt đủ nguồn AI. Việc chạy lại thành công chưa chứng minh khả năng chịu tải cao.

## Kiểm tra lại

Từ thư mục gốc, chạy `.\.venv\Scripts\python.exe -B results/v2_experiments/a_final_20261228/check.py`. Lệnh đọc các kết quả đã lưu, kiểm tra tệp đã khóa và tính lại các chỉ số. Cần dùng đúng phiên bản mã khi đo. Các tệp tạo kết quả dùng chế độ tạo mới, không chạy đè lên nhật ký.

## Lần kiểm tra cuối

[Thay đổi trong mã nguồn](changes.diff) và [21 mã bài đã rà](review21.json) giúp tra từng lỗi. [Danh sách lỗi trên bài mới](new_errors.json) liệt kê cả bài chưa định vị được. Lượt sửa cuối tách trường hợp câu sau bàn về giải pháp chống ngập khỏi câu trước đang báo ngập. Một kiểm thử bổ sung phát hiện lỗi này sau khi chạy 400 bài. Đã chạy lại 101 kiểm thử sau sửa và đối chiếu điểm nội dung trước/sau sửa trên 943 đầu vào gồm văn bản gốc và bản làm sạch, không có bài nào thay đổi điểm. [Kết quả đối chiếu](prevention_check.json). Kiểm thử Spark theo giờ đã chạy riêng trước đó.

Các lượt phát lại trong thư mục là nhật ký theo phiên. Đợt đo có sử dụng ảnh chụp mã tại các thời điểm khác nhau. Lượt 400 bài cùng lượt 240 bài sau chỉnh ngữ cảnh dùng phiên bản ngay trước khi thêm ngoại lệ hai câu. Dịch vụ AI đã khởi động ở mốc đó. Bộ xác nhận trong tiến trình xử lý tính điểm nội dung riêng. Kiểm tra mã nguồn dùng tệp final_lock.json. Tệp v7_lock.json ghi mốc ngay trước khi thêm ngoại lệ. Tệp core400/stream_ai.py chờ dấu sẵn sàng của dịch vụ trong thư mục tạm của phiên đo. Dùng check.py để đối chiếu ngoại tuyến, không chạy các kịch bản ghi dữ liệu đè vào thư mục này.
