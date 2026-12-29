# 30/12/2026 · Bước 2.4 · Phần dữ liệu và đo nhãn của Thuận

**Phiên bản h24_v1.** Thuận phê duyệt dùng nguồn gốc theo ID của tập đóng băng và suy luận cục bộ. Trong bản master có 500 dòng Phase 1 và 2.000 dòng Phase 2 ở 2.500 vị trí đầu, khớp từng dòng cả văn bản và nhãn của hai tệp nguồn. Sau khi xử lý hashtag theo quy trình gốc, văn bản của 2.500 ID đều khớp bản đóng băng. H4 sử dụng nhãn đã cập nhật theo hướng dẫn v2.3-final.

| Nguồn | Train | Dev | Test | Tổng |
|:---|---:|---:|---:|---:|
| Phase 1 | 388 | 55 | 57 | 500 |
| Phase 2 | 1.572 | 210 | 218 | 2.000 |
| Tổng | 1.960 | 265 | 275 | 2.500 |

Mục 3.1 của kế hoạch chuẩn hóa nêu 405 + 1.622 = 2.027 dòng. Đối chiếu hai bản aste_frozen_real_only và aste_frozen_v2_real_only cho thấy toàn bộ ID và văn bản cùng thứ tự trên cả ba tập. Theo mã nguồn gốc trong master, chỉ có 388 + 1.572 = 1.960 dòng Phase 1–2 thuộc train, ít hơn dự kiến 17 + 50 = 67 dòng.

Con số dự kiến 2.027 trong kế hoạch được thay bằng **1.960 bản ghi train** cho lần chạy này. Giữ nguyên toàn bộ 688 câu dev và 688 câu test. Trong 1.960 dòng có 1.955 văn bản phân biệt. Có 79 văn bản xuất hiện cả ở phần train còn lại với ID khác. H2 đo việc bỏ nhóm ID gán tay ban đầu. Không diễn giải H2 là mô hình chưa gặp những văn bản đó. Không có văn bản H4 trùng nguyên văn với dev hoặc test.

| Nhánh | Dòng train | Bộ ba | Dòng không có bộ ba khi xuất | Ý nghĩa |
|:---|---:|---:|---:|:---|
| H1 | 5.504 | 7.596 | 544 | Tập thật, giống M0 từng byte |
| H2 | 3.544 | 4.891 | 442 | Phần train còn lại |
| H3 | 5.504 | 8.493 | 492 | H2 kết hợp nhãn H6 theo thứ tự H1 |
| H4 | 1.960 | 2.705 | 102 | Nhãn tham chiếu của người |
| H5 | 1.960 | 3.109 | 206 | Nhãn máy lần đầu sau ánh xạ chỉ số |
| H6 | 1.960 | 3.602 | 50 | Nhãn máy qua kiểm chứng và đọc lại |

## Độ khớp với H4 trên cùng 1.960 bản ghi

Precision là tỷ lệ đúng trong số dự đoán. Recall là tỷ lệ tìm được trong số bộ ba chuẩn. F1 là trung bình điều hòa của hai tỷ lệ này. POS F1 tính riêng cho lớp tích cực. Đơn vị là % trừ số đếm và hệ số κ. Có 2.705 bộ ba chuẩn. Khớp nghiêm ngặt đòi hỏi đúng cả vị trí địa điểm, cụm mô tả và nhãn. IoU-50 yêu cầu hai cụm đều có tỷ số giao trên hợp từ 0,5 và đúng loại nhãn. κ đo đồng thuận về loại nhãn trên những cặp trùng chính xác cả hai vùng từ. Số cặp được ghi trong ngoặc vì mỗi nhánh có độ bao phủ khác nhau.

| Bộ | Dự đoán | Đúng | Precision | Recall | Strict F1 | IoU-50 F1 | POS F1 | κ (cặp) |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| H5 | 3.109 | 507 | 16,31 | 18,74 | 17,44 | 33,40 | 12,08 | 0,6958 (541) |
| H6 | 3.602 | 613 | 17,02 | 22,66 | 19,44 | 33,11 | 12,15 | 0,7640 (643) |

H6 khớp chính xác thêm 106 bộ ba. Theo tiêu chí cho phép khớp một phần, H6 tìm đúng thêm 73 bộ ba nhưng cũng sinh nhiều dự đoán hơn, khiến Precision giảm từ 31,23% xuống 28,98% và IoU-50 F1 giảm 0,29 điểm.

Chênh lệch Strict F1 của H6 so với H5 là 2,00 điểm phần trăm. Bootstrap 10.000 lần theo cặp bản ghi, seed 42, khoảng tin cậy 95% từ 0,82 đến 3,27 điểm, p hai phía 0,0002. Phân tích phụ giữ lần xuất hiện đầu của mỗi văn bản và loại 79 văn bản giao với H2. Trên 1.876 văn bản còn lại, Strict F1 lần lượt là 17,13% và 19,33%.

Đây là phép đo độ khớp nhãn trên train. Điểm test của các mô hình huấn luyện theo H1–H6 và phần đối chứng của Bảng 5 sẽ do Hưng chạy riêng.

## Cách tạo nhãn và kiểm soát lỗi

Dùng Qwen3-4B-Instruct-2507, lượng tử hóa Q4_K_M, qua llama.cpp b7600 trên RTX 3050 6 GB. Mỗi yêu cầu chỉ nhận một câu và hướng dẫn rút gọn từ cẩm nang. Không đưa nhãn H4 vào yêu cầu sinh nhãn. Lưu riêng phản hồi gốc và khóa nhãn máy trước khi tính độ khớp.

- **H5.** Có 3.838 dòng đề xuất, trong đó 3 dòng sai định dạng. Trong 3.835 dòng đúng định dạng, 1.255 dòng chứa ít nhất một cụm không trùng nguyên văn (32,72%). Bộ chuyển đổi của dự án cho phép đối chiếu không phân biệt hoa thường và chuẩn hóa ký tự. Còn 716 dòng không ánh xạ được thành hai vùng từ hợp lệ (18,67%). Ba dòng sai định dạng, 716 dòng không ánh xạ được và 10 dòng lặp bị loại khi xuất H5, còn 3.109 bộ ba. Lỗi nguyên văn có thể đồng thời là lỗi ánh xạ nên không cộng hai tỷ lệ. Khi tính cả mọi đề xuất lỗi hoặc lặp vào mẫu số dự đoán, Strict F1 bổ sung của H5 là 15,50%.
- **Câu rỗng.** H5 có 25 đầu ra rỗng tường minh và 181 dòng không còn bộ ba xuất được. Trong tập huấn luyện cả hai đều có biểu diễn [] để giữ đủ ID. Hồ sơ đo phân biệt nguyên nhân. Không xem toàn bộ dòng rỗng là nhãn phủ định do mô hình chủ động đưa ra.
- **H6.** Kiểm tra vùng từ liên tục, độ trùng, ngữ cảnh phủ định, cảnh báo và địa điểm hợp lệ. Lượt lọc đầu từ chối 521/3.838 đề xuất (13,57%). Có 326 câu có ít nhất một đề xuất bị loại. Các câu lỗi định dạng, thiếu căn cứ trong văn bản hoặc không xuất được nhãn được đọc lại có điều kiện. Tổng cộng 496 câu được đọc lại, trong đó 61 câu cần thêm lượt cuối. Lượt cuối giới hạn đầu ra theo các cụm liên tiếp của câu nguồn. Kết quả gồm 30 câu rỗng tường minh và 20 câu không còn đề xuất hợp lệ. Nhãn xuất của 716 bản ghi thay đổi giữa H5 và H6. Phép so sánh bao gồm tác động của cả quy tắc và đọc lại.
- **Kiểm tra đầu ra.** Không có chỉ số vượt phạm vi, không liên tục hoặc chồng nhau trong cùng một bộ ba. H5 giữ 77 vi phạm quy tắc nội dung hoặc ranh giới để bảo toàn đối chứng thô. H6 còn 0 vi phạm do bộ kiểm tra phát hiện. Trong 77 lỗi có 22 trường hợp dính dấu câu, 12 dính giới từ, 18 lấy người và 8 lấy phương tiện làm đối tượng, 8 đối tượng chung chung, 6 danh từ đứng riêng làm mô tả và 3 trường hợp lấy riêng từ chỉ triều làm đối tượng. Tỷ lệ lỗi vị trí sau xuất là 0/3.109 ở H5 và 0/3.602 ở H6.

## Tài nguyên và chi phí đo thực tế

| Lượt | Yêu cầu | Token vào | Token ra | Tổng token | Giây |
|:---|---:|---:|---:|---:|---:|
| Gán nhãn H5 | 1.960 | 1.019.587 | 65.778 | 1.085.365 | 577,737 |
| Đọc lại H6 | 496 | 328.775 | 24.718 | 353.493 | 213,935 |
| Ràng buộc theo câu gốc | 61 | 40.516 | 3.651 | 44.167 | 43,003 |
| Tổng | 2.517 | 1.388.878 | 94.147 | 1.483.025 | 834,675 |

Trong 61 yêu cầu ràng buộc, 58 kết thúc tự nhiên và 3 đạt giới hạn 512 token khi lặp nội dung. Hai phản hồi kết thúc bằng dòng lặp hoàn chỉnh, một phản hồi kết thúc ở phần đầu của dòng lặp. Sau khi bỏ phần cuối và các dòng trùng, bộ kiểm chứng vẫn cho cùng 4 bộ ba ở 3 bản ghi. Cả ba đã có nhãn trong H6. Nhóm này tách biệt với 20 dòng không xuất được bộ ba hợp lệ. [Biên bản đối chiếu từng phiên](audit_run.json).

Thời gian suy luận tính từ khi gửi yêu cầu đầu tiên đến khi nhận phản hồi cuối trong từng lượt, cộng các lượt và loại thời gian chờ giữa phiên. Tổng thời gian các phiên máy chủ có khởi động và đóng mô hình là 848,88 giây. Các lần chạy quy tắc kiểm chứng ghi nhận thêm 2,78 giây theo đồng hồ. Token theo trường usage của máy chủ, có tính cả tiền tố dùng lại. Ba câu thử kỹ thuật trước thí nghiệm được ghi riêng, không tính trong bảng.

**Chi phí dịch vụ.** Toàn bộ yêu cầu được xử lý trên GPU cục bộ, với chi phí API phát sinh là 0 USD (0 đồng). Phạm vi đo gồm thời gian chạy và lượng token thực tế. Chi phí thuê bao cố định, điện năng, khấu hao và nhân công nằm ngoài phạm vi tính phí API. Thời gian gán nhãn của con người được hạch toán riêng khi có nhật ký lao động.

[Hướng dẫn bàn giao](BAN_GIAO_H1_H6.md) · [Điểm chi tiết](scores.json) · [Mã băm dữ liệu](manifest.json) · [Nhật ký từng lượt](timing.json) · [Các quyết định kiểm chứng](verifier_actions.json)
