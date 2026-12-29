# Đợt B · Bước 2.4 · Phiên bản h24_v1

- [Hướng dẫn Hưng dựng bộ dữ liệu](BAN_GIAO_H1_H6.md)
- [Kết quả kiểm định nhãn của Thuận](KET_QUA_THUAN.md)
- [Nguồn và chỉ số dòng](lineage.json) · [Nhãn chỉ số](index_labels.json) · [Danh sách mã băm](manifest.json) · [Kết quả máy đọc](scores.json)
- [Cấu hình máy và phiên bản](environment.json) · [Lượt gán nhãn](protocol.json) · [Lượt đọc lại](review_protocol.json) · [Ràng buộc lượt cuối](ground_protocol.json) · [Nhật ký thời gian và token theo mã dòng](timing.json) · [Quyết định kiểm chứng](verifier_actions.json)

## Quy trình tái lập cho người phụ trách dữ liệu

Bản đã phát hành chỉ cần lệnh dựng lại trong hướng dẫn Hưng. Quy trình sau dành cho lần lặp thí nghiệm trong bản sao riêng với thư mục đầu ra mới, tránh ghi đè kết quả và tránh dùng lại nhật ký cũ.

1. Từ gốc dự án chạy `python -B -m scripts.dataset.step24_trace` để tái lập danh sách ID. Mỗi mục trong `private/blind.json` chỉ có mã và câu. Lấy đầu vào từ train thực sau chuẩn hóa. Tách nhãn người khỏi bước suy luận.
2. Kiểm tra SHA-256 của trọng số và các gói chạy trong environment.json và protocol.json. Máy gốc dùng Windows, llama-server.exe cùng DLL trong `~/.cache/radinet-h24/bin/`, GGUF trong thư mục cha. Lệnh `python -B -m scripts.dataset.step24_local` chạy trên 127.0.0.1 bằng GPU, 8 luồng yêu cầu, cache tiền tố, seed 42, nhiệt độ 0. Trọng số và văn bản thô giữ cục bộ. Thời gian có thể khác nhau giữa các máy.
3. Chạy `python -B -m scripts.dataset.step24_verifier`, `python -B -m scripts.dataset.step24_local --review`, rồi `python -B -m scripts.dataset.step24_verifier --final`. Nếu báo need_ground thì chạy `python -B -m scripts.dataset.step24_local --ground` rồi `python -B -m scripts.dataset.step24_verifier --final --ground`. Lần cuối giới hạn từ sinh ra theo chuỗi con liên tiếp của từng câu bằng ngữ pháp GBNF. Biên bản ghi nhận kết quả rỗng do không còn đề xuất hợp lệ tách khỏi kết quả rỗng tường minh.
4. Sau khi đã cố định nhãn máy, chạy `python -B -m scripts.dataset.step24_release --prepare` một lần, `python -B -m scripts.dataset.step24_score` rồi `python -B -m unittest tests.test_step24`. Bộ dựng từ nhãn đã chốt có thể kiểm tra lại trên máy khác mà không cần mô hình sinh. Để phục vụ tái lập, các bước chấm dùng nguyên bản đầu ra trong private, không đưa chúng lên kho công khai.
