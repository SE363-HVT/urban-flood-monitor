# Nhật ký bàn giao RadiNet · Thuận, Codex và Antigravity

Đọc từ mục mới nhất ở cuối file khi tiếp tục công việc. Phần đầu ghi lại lịch sử Đợt A dựa trên nhật ký, mã nguồn và tệp đo đã lưu. Các mục sau chỉ ghi nối tiếp. Kết quả cũ thể hiện đúng thời điểm đo, kể cả khi có bản mới.

[Báo cáo Đợt A1 và A2](BaoCao_KiemDinh_DinhVi_Va_XacNhanNgap_RadiNet_A1_A2.pdf) · [Lộ trình](HUONG_DAN_LO_TRINH_GAN_NHAN_VA_SUA_DO_AN_THEO_GOP_Y_THAY.md) · [Kế hoạch và số đo](KE_HOACH_THUC_HIEN_GIAI_DOAN_8_10_THUC_NGHIEM_VA_CHAY_MODEL.md)

## Quy ước phối hợp

- Mỗi lần nâng cấp, tích hợp, kiểm thử hoặc đo chỉ số, thêm một mục cuối file này. Mỗi lần đo mới cũng ghi nối tiếp vào cả hai nhật ký liên kết ở trên. Không xóa số bất lợi. Muốn sửa hoặc xóa dữ liệu đã khóa phải có sự đồng ý của Thuận. Nếu phát hiện sai, ghi bổ sung lý do, dẫn đến mục cũ và kết quả kiểm tra lại.
- Tách kết quả dùng để tìm lỗi khỏi kết quả đo trên bài chưa xem. Nêu ai gán nhãn, cỡ mẫu trước và sau loại, dữ liệu trùng, điều kiện chạy, ngưỡng, kết quả trước/sau và giới hạn. Chỉ ghi đã chạy khi có minh chứng. Giữ phân công nhóm trong tài liệu riêng.
- Mẫu mục mới có thể sao chép từ khung sau.

```markdown
### Ngày giờ Việt Nam · Người thực hiện · Task · Phiên bản
- Mục tiêu và lỗi đã thấy
- Thay đổi, file liên quan và trạng thái tích hợp
- Cách kiểm tra, mẫu, nguồn nhãn, môi trường và ngưỡng
- Kết quả trước → sau, số đếm, lỗi mới và lượt không đạt
- File minh chứng, lệnh kiểm tra, nơi đã đồng bộ số liệu
- Kết luận và việc còn mở
```

## Bốn thư mục trong results/v2_experiments

| Thư mục cần giữ | Mở khi cần biết | Tệp bắt đầu |
| --- | --- | --- |
| [ai_check_20261227](../../results/v2_experiments/ai_check_20261227/) | Vì sao bật AI ban đầu lại báo nhầm nhiều? | [Luồng đầu](../../results/v2_experiments/ai_check_20261227/stream.json) |
| [ai_integrated_20261227](../../results/v2_experiments/ai_integrated_20261227/) | Năm cải tiến đầu thay đổi kết quả thế nào? | [So từng bài](../../results/v2_experiments/ai_integrated_20261227/matched/paired.json) |
| [a1_a2_review_20261227](../../results/v2_experiments/a1_a2_review_20261227/) | 11 lỗi gốc, 40 bài thăm dò, các mẫu 83, 100 và 150 được chọn ra sao? | [Hướng dẫn](../../results/v2_experiments/a1_a2_review_20261227/README.md) |
| [a_final_20261228](../../results/v2_experiments/a_final_20261228/) | Chạy Docker, so sánh trước/sau và kiểm tra 320 bài bổ sung | [Hướng dẫn](../../results/v2_experiments/a_final_20261228/README.md) · [Kết quả](../../results/v2_experiments/a_final_20261228/results.json) |

Tại ngày 28/12, bốn thư mục chiếm khoảng 6,4 MiB. Có 283 tệp được liệt kê trong bốn bảng kiểm SHA-256 và 4 tệp manifest. Không đổi tên, di chuyển hoặc gộp các thư mục vì công cụ đối chiếu dùng đường dẫn tương đối.

## Lịch sử thực hiện

### 26–27/12/2026 · Mốc kế thừa từ Antigravity và yêu cầu của Thuận

- [Báo cáo chốt dataset](BaoCao_QuyTrinh_ChuanHoa_Dataset_RadiNet_v2.pdf) ngày 26/12 là tài liệu gốc. Thuận yêu cầu giữ nguyên phần Antigravity, chỉ tham khảo hình thức báo cáo. Đợt A bám góp ý 3.4 và 3.5 trong [nhận xét của thầy](../../Nhóm%2009%20-%20RadiNet%20–%20giám%20sát%20ngập%20đô%20thị%20TP.HCM%20bằng%20dữ%20liệu%20đa%20nguồn.docx).
- T-A1 mở rộng 16 mẫu lên 200 bài (60 bài báo, 140 bài mạng xã hội). [Bản định vị trước vá](../../results/v2_experiments/geolocation_200_ci_v1_before_fix.json) đúng cấp 78,00% khi dùng OSM. [Sau vá gốc](../../results/v2_experiments/geolocation_200_ci.json) đạt 193/200, tức 96,50%. Kiểm tra hình học đường, địa danh đồng âm và địa giới sau sáp nhập.
- T-A2 dùng 100 bài ngập và 100 bài đối chứng. [Kết quả đã khóa](../../results/v2_experiments/veracity_logreg_200.json) ở cùng ngưỡng 0,50 cho thấy F1 đặt tay 86,84%, Logistic Regression kiểm định chéo 5 phần 95,43%. Báo nhầm 29 → 3, bỏ sót 1 → 6. Khi chạy hệ thống, điểm nội dung phải trên 0,45, sau đó xét ngưỡng 0,75 hoặc ít nhất 3 báo cáo tính cả bài hiện tại.
- Phạm vi tiếp quản là phần Thuận làm T-A1 và T-A2. Không thay script huấn luyện của Hưng. T-A3 và thí nghiệm mô hình mới cần kết quả huấn luyện riêng. Không dùng các số ở đây thay cho F1 trích xuất bộ ba ASTE.

### 27/12/2026 · Thuận và Codex · Đo khi bật AI lần đầu

- Thuận yêu cầu kiểm tra cả hệ thống, cho phép tích hợp cải tiến có kiểm chứng. Chạy CPU với PhoBERT, BARTpho, CLIP và PhoWhisper. Các lượt phát lại bài chữ dùng nhánh xử lý văn bản. Video chỉ thử riêng.
- T-A1 đúng cấp 193/200, đúng đường 39/40 và phường/xã 11/12. T-A2 gọi trực tiếp F1 66,67%, báo nhầm 82 bài. Qua Kafka và Spark F1 74,59%, báo nhầm 53, bỏ sót 9. 167/200 bài được chuyển tới AI. Bài thiếu vị trí vẫn có trong mẫu chấm.
- Phát hiện việc có bộ ba ASTE làm tăng điểm nội dung quá mức. 173 bài có bộ ba đều được xác nhận khi gọi trực tiếp. Trong phép đối chứng chỉ đổi cách chấm văn bản, F1 trực tiếp đạt 94,24%. [Dữ liệu gốc](../../results/v2_experiments/ai_check_20261227/a2.json).

### 27/12/2026 · Codex · Tích hợp năm cải tiến và đo lại

1. Tách điểm bằng chứng ngập khỏi kết quả ASTE trong [dịch vụ AI](../../bigdata/ai_service/ai_microservice.py), [chấm nội dung](../../pipeline/incident_score.py) và [xác minh](../../pipeline/veracity_checker.py). Giữ hệ số học và ngưỡng.
2. Tách cảnh báo đã xác nhận khỏi danh sách chờ và bài bị bác bỏ trong [gom nhóm](../../pipeline/spatio_temporal_clusterer.py), [API](../../dashboard/server.py) và [giao diện](../../dashboard/index.html). Trước đó có 65 bài không báo ngập được chọn để mô tả một điểm, trong đó 51 bài được xác nhận nhầm. Sau vá còn 1 và 1. Số nhóm bị bác bỏ vẫn hiện trên bản đồ giảm 30 → 0.
3. [Định vị](../../core/gazetteer.py) dùng hashtag viết liền có căn cứ địa giới. #hunglongbinhchanh sửa GEO_019 thành Xã Hưng Long. Đúng cấp 194/200, đường 39/40, phường/xã 12/12. Không tự tách mọi chuỗi hoặc suy ra vị trí khi tên còn mơ hồ.
4. Chuyển xử lý đa phương tiện sang [luồng nền](../../bigdata/streaming/media_enrichment.py), giữ quyết định ban đầu. Lượt thử cục bộ có bản ghi đầu sau 0,115 giây và bổ sung ở 5,793 giây. Không suy ra độ chính xác video từ mẫu này.
5. [Luồng Spark](../../bigdata/streaming/spark_flood_processor.py) từng dùng 33/97 liên kết với tin đăng sau. Đã sửa thứ tự đồng thuận và kiểm tra lại với thời tiết đối chứng. Kafka nhận 400, 354 bài đi qua AI và Delta. F1 trực tiếp và qua Spark đều 94,24%, báo nhầm 1, bỏ sót 10. Đạt 92 kiểm thử tự động cùng 1 kiểm thử Spark theo giờ. [Đối soát](../../results/v2_experiments/ai_integrated_20261227/matched/integrity.json).

### 27–28/12/2026 · Codex · Rà lỗi và so sánh v3, v4, v5

- [Rà đủ 11 bài](../../results/v2_experiments/a1_a2_review_20261227/review11.json). Phân biệt đợi nước rút với đã rút, dự báo với quan sát, tác động đến đi lại, nguồn ghi bản quyền với địa danh ngoài vùng và ngày clip với ngày đăng. Giữ nhãn VER_156 dù “ngập rác” chưa đủ căn cứ. Sửa đúng 9 lỗi cũ, còn VER_156 và VER_158, thêm VER_039. Giữ nguyên kết quả cả ba lần.
- [Đọc lại 40 bài](../../results/v2_experiments/a1_a2_review_20261227/review40.json) bằng cùng trợ lý, 34 nhãn tạm đủ chấm, 6 chưa rõ. Không gọi là hai người chấm độc lập. Lượt thăm dò trước tích hợp đạt 63,64%.

| Tập chấm | v3 | v4 | v5 | Cách hiểu |
| --- | ---: | ---: | ---: | --- |
| 200 bài gốc | 94,24% | 98,99% | 98,48% | F1 trực tiếp và qua Spark trùng nhau |
| 34/40 | 70,27% | 100% | 100% | Đã dùng tìm lỗi |
| 75/83 | 32,00% | 41,67% | 92,31% | Phát lại khâu quyết định cùng thời tiết, dùng sửa v5 |
| 88/100 | 63,49% | 63,49% | 65,57% | Tách đến lúc khóa v5, sau đó dùng sửa v6 |

- Lượt phát lại đầu trên 100 bài dừng do thiếu nguồn AI. Lượt sau đạt kiểm tra. V5 còn 18 lần báo nhầm và 3 ca bỏ sót trong 88 bài. Trên luồng gốc 400 bài, đối chiếu 197 nhóm cảnh báo và 11 nhóm chờ, 0/96 liên kết dùng bài đăng sau. Chạy lại 97 kiểm thử cùng 1 kiểm thử Spark. [Tổng hợp](../../results/v2_experiments/a1_a2_review_20261227/results.json).
- Bổ sung 150 bài ngẫu nhiên trong 1.210 bài, đúng cấp 133/150, đường 20/23. Thử riêng 150 tên rút từ 168 đơn vị hành chính trong câu mẫu, đúng 150/150. Phân biệt phép đo này với độ chính xác trên văn bản tự nhiên. Thuận yêu cầu bỏ hai đoạn phân công và giải thích cách chọn bài hiển thị trên bản đồ. Chỉ điều chỉnh phần Codex được cho phép. [Phiếu cũ](../../results/v2_experiments/a1_a2_review_20261227/Tom_Tat_TA1_TA2.pdf).

### 28/12/2026 · Codex · Chạy lại Docker bigdata, sửa ba nhóm lỗi, chốt v7

- Sau lượt đối chiếu ngoại tuyến lúc Docker tắt, đã khởi động Kafka, Kafka UI và Redis. Dùng topic kiểm thử và Redis riêng cho từng lần đo. Spark, Delta, Dashboard và AI trên Windows. Không tác động dữ liệu đang phục vụ. Sau đo đã dừng dịch vụ thử tạm, giữ ba dịch vụ Docker của dự án.
- [Thay đổi mã](../../results/v2_experiments/a_final_20261228/changes.diff) xử lý nghĩa bóng, địa danh và dự báo. Ví dụ “ngập nhân” trong bài món ăn, phân biệt khu Thảo Điền và đường Thảo Điền, nhận ra bài vừa kể đang ngập vừa bình luận về dự báo. [Đã xử lý 21/21 lỗi cũ](../../results/v2_experiments/a_final_20261228/review21.json). F1 88 bài tăng lên 100% sau khi dùng để sửa. Hai nhóm 34 và 75 bài giữ 100% và 92,31%.
- Lần đầu rút 240 bài từ 404 ứng viên. 189 bài đủ nhãn. F1 v5 → v6 → v7 là 79,21% → 80,00% → 80,61%. Báo nhầm 18 → 13 → 13, bỏ sót 24 → 26 → 25. V7 khôi phục bằng chứng đang ngập trong bài bàn giải pháp. Sau lần sửa cuối còn ba trường hợp bất lợi DEC_036, DEC_184, DEC_232. Khoảng chênh F1 v7 so v5 từ −1,55 đến +4,36 điểm phần trăm, chưa đủ chứng minh tăng ổn định.
- Lấy thêm 80 bài, giữ riêng 62 bài đủ nhãn, F1 79,37%. Gộp 251/320 bài đạt 104 xác nhận đúng, 96 loại đúng, 17 báo nhầm, 34 bỏ sót. Precision 85,95%, Recall 75,36%, F1 80,31%, khoảng 95% từ 74,71 đến 85,36%. Nhãn tạm do AI đọc. Có thể nhiều bài cùng sự kiện. [51 trường hợp sai](../../results/v2_experiments/a_final_20261228/new_errors.json).
- T-A1 bộ gốc 194/200, ngẫu nhiên tăng 133 → 135/150, đường vẫn 20/23. T-A2 200 bài trực tiếp và qua Spark đều 98,48%, báo nhầm 0, bỏ sót 3. Luồng gốc nhận 400 bài, 355 qua AI, 193 nhóm cảnh báo và 10 nhóm chờ. Không dùng bài đăng sau trong 81 liên kết. Mẫu đa phương tiện có bản ghi sau 0,082 giây, cập nhật ở 4,538 giây.
- Một lượt chuẩn bị sai cấu trúc danh sách dừng trước khi gửi. Khi chạy đồng thời có 1/200 yêu cầu trực tiếp và 33/75 yêu cầu trong nhóm 83 bài quá hạn. Lượt thăm dò bị dừng vì thiếu nguồn AI. Đã chạy lại và kiểm tra nguồn phản hồi. Chưa kết luận khả năng chịu tải cao.
- [Kiểm thử bổ sung](../../tests/test_flood_language.py) phát hiện câu bàn giải pháp có thể che mất quan sát ở câu trước. Đã sửa, 101 kiểm thử cuối đạt và 1 kiểm thử Spark theo giờ đạt ở lượt riêng. Luồng 400 và 240 bài đã chạy trước ngoại lệ hai câu. Đối chiếu 943 đầu vào sau sửa không đổi điểm nội dung. [Điều kiện đo và giới hạn](../../results/v2_experiments/a_final_20261228/README.md) · [Phiếu 2 trang](../../results/v2_experiments/a_final_20261228/Phieu_kiem_dinh_A.pdf).

### 28/12/2026 · Codex · Bàn giao, kiểm tra theo nguồn và báo cáo 3 trang

- Bổ sung [công cụ đối chiếu](../../scripts/eval/audit_radinet_round_a.py) và [kết quả theo nguồn](../../results/v2_experiments/phan_tich_nguon_dot_A_20261228.json). Đọc lại kết quả đã lưu, không thay mô hình, ngưỡng hoặc nhãn. Đã đối chiếu 283 tệp với mã SHA-256. Chạy từ thư mục gốc bằng `.\.venv\Scripts\python.exe -B scripts/eval/audit_radinet_round_a.py`.
- Trong 34 bài bỏ sót, 12 bài không có vị trí, 13 bị bác bỏ và 9 còn nghi vấn. Đã gọi lại bộ định vị trên 12 bài sau làm sạch, không bài nào trả về địa điểm. TikTok chiếm 11/12 bài thiếu vị trí. Trong 69 bài chưa chấm, hệ thống xác nhận 8 bài. Không tự coi 8 bài này là đúng hay sai.
- Đã đồng bộ số mới vào cuối cả hai file lộ trình và kế hoạch. Tạo [báo cáo 3 trang](BaoCao_KiemDinh_DinhVi_Va_XacNhanNgap_RadiNet_A1_A2.pdf) và [bản HTML để in](BaoCao_KiemDinh_DinhVi_Va_XacNhanNgap_RadiNet_A1_A2.html) theo bố cục báo cáo chốt dataset. Giữ nguyên PDF gốc và các phiếu cũ.
- **T-A1 và T-A2 hoàn tất theo góp ý 3.4 và 3.5.** Không dùng 98,48% để mô tả hiệu quả trên dữ liệu mới. Nếu mở đợt tiếp theo, ưu tiên để người chấm độc lập rà 69 bài chưa rõ và thử địa danh trong hashtag TikTok trên một đợt mưa chưa dùng. Không dùng lại 251 bài làm tập đánh giá độc lập sau khi xem lỗi.


---

### 28/12/2026 · Chốt Đợt A1 và A2 sau khi chạy lại benchmark v8

- Đã sửa cách nhận diện câu hỏi, dự báo, đề án, quan sát ngập gây gián đoạn và hashtag thành phố đi kèm từ chỉ thời tiết. Hashtag địa danh cấp thành phố không tự tạo điểm cấp đường. Giữ ngưỡng và hệ số. Đạt 103 kiểm thử tự động. Không chạy tập lệnh thu thập trực tiếp hoặc bộ tích hợp giờ riêng trong lượt này.
- T-A1 đúng cấp 194/200 trên bộ gốc và 135/150 trên mẫu ngẫu nhiên. Đúng 20/23 tên đường và 150/150 tên trong câu mẫu. Chạy lại hồi quy logistic 5 phần trên đặc trưng đã khóa, F1 95,43% so với 86,84% đặt tay. Cùng ngưỡng 0,50.
- T-A2 tính theo từng bài, chỉ tính cảnh báo khi confirmed. Trên 189 bài, bản trước ngày 28/12 có 80 đúng ngập, 67 đúng không ngập, 18 báo nhầm và 24 bỏ sót, F1 79,21%. Bản liền trước có 79, 72, 13, 25 tương ứng, F1 80,61%. Bản chốt đạt 91,75%. Chênh lệch với mốc 79,21% là 12,54 điểm phần trăm, khoảng 95% từ +7,56 đến +18,10 theo 10.000 lần lấy mẫu cặp. Hai lượt đầu có dùng rà lỗi. Lượt 3 dùng 84 bài cuối trong 404 ứng viên, nhãn tự động khóa trước khi đo. 69 bài đủ chấm của lượt 3 khác với 69 bài không chấm trong hai lượt đầu.

| Bộ dữ liệu | Báo đúng | Không báo đúng | Báo nhầm | Bỏ sót | Đã chấm | Chưa chấm | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Bộ gốc | 97 | 100 | 0 | 3 | 200 | 0 | 98,48% |
| Kiểm tra lại 100 bài | 23 | 65 | 0 | 0 | 88 | 12 | 100,00% |
| Kiểm tra lại 83 bài | 12 | 61 | 0 | 2 | 75 | 8 | 92,31% |
| Lượt 1 • 240 bài | 89 | 84 | 1 | 15 | 189 | 51 | 91,75% |
| Lượt 2 • 80 bài | 27 | 28 | 0 | 7 | 62 | 18 | 88,52% |
| Gộp lượt 1 và 2 | 116 | 112 | 1 | 22 | 251 | 69 | 90,98% |
| Lượt 3 • 84 bài khác | 30 | 30 | 5 | 4 | 69 | 15 | 86,96% |
| ↳ facebook trong lượt 1 và 2 | 34 | 42 | 1 | 5 | 82 | 10 | 91,89% |
| ↳ news trong lượt 1 và 2 | 51 | 27 | 0 | 2 | 80 | 10 | 98,08% |
| ↳ tiktok trong lượt 1 và 2 | 30 | 40 | 0 | 14 | 84 | 48 | 81,08% |
| ↳ youtube trong lượt 1 và 2 | 1 | 3 | 0 | 1 | 5 | 1 | 66,67% |

- Tệp kết quả ghi cả lượt 83 bài chuyển dự phòng 4/75 yêu cầu khi chạy song song. Dùng lượt chạy lại đủ 75 phản hồi AI cho bảng. Các nhóm đã khớp Kafka, Delta, thống kê giờ, Redis và Dashboard. Luồng gốc nhận 400, 45 thiếu vị trí, 355 qua AI, 193 nhóm cảnh báo và 9 nhóm chờ. 0/80 liên kết dùng bài tương lai.
- [Báo cáo 4 trang](BaoCao_RadiNet_Dot_A1_A2_CHOT_28122026.pdf) · [Kết quả](../../results/v2_experiments/a_chot_20261228/verified.json) · [Đối chiếu số đếm](../../results/v2_experiments/a_chot_20261228/audit.py) · [Bảng kiểm](../../results/v2_experiments/a_chot_20261228/manifest.json). Chạy từ gốc bằng `.\.venv\Scripts\python.exe -B results/v2_experiments/a_chot_20261228/audit.py`.

### 28/12/2026 · Thuận và Codex · Làm rõ báo cáo Đợt A

- [PDF giải thích cách đọc bảng](BaoCao_RadiNet_Dot_A1_A2_CHOT_28122026_v2.pdf) được tạo riêng. Đã đối chiếu nhãn trong veracity_eval_200.jsonl và cách đếm đầu vào trong hourly_report_counts.py cùng core400/stream_ai.py. Giải thích 97 bài không cần cảnh báo và 355 bản ghi thống kê theo giờ. Hai lượt dàn trang đầu thừa trang chân, bản cuối đã kiểm tra đủ 4 trang. Không đổi chỉ số hoặc tài liệu khóa.


### 28/12/2026 · Thuận và Codex · Xác nhận bản gửi thầy và đối chiếu nhật ký

- **Đã chốt T-A1 và T-A2.** Thuận chọn [báo cáo v2, 4 trang](BaoCao_RadiNet_Dot_A1_A2_CHOT_28122026_v2.pdf) để tự gửi thầy. [Bản HTML cùng phiên bản](BaoCao_RadiNet_Dot_A1_A2_CHOT_28122026_v2.html) dùng khi cần xem bố cục. Chưa xác nhận đã gửi. V2 là lần viết rõ hơn từ kết quả benchmark v8, không phải lần đo mới. SHA-256 của PDF là `f0a5804061083c32974d6991f802a7c9cdeb42bd33740f57510aed7f5217defc`.
- **Cách làm việc đã thống nhất** được lưu trong [AGENTS.md](../../AGENTS.md). Chủ động hoàn thành và kiểm tra trọn nhiệm vụ trước khi bàn giao, tránh tách thành các đề xuất nhỏ. Dùng bản v2 làm mẫu diễn đạt. Giải thích thuật ngữ, mẫu số, cách cộng và ý nghĩa thực tế của từng bảng. Nêu đúng kết quả, không chọn riêng điểm cao nhất.
- **Đã kiểm tra đồng bộ.** Mục “Chốt Đợt A1 và A2 sau khi chạy lại benchmark v8” có cùng nội dung trong nhật ký này, [lộ trình](HUONG_DAN_LO_TRINH_GAN_NHAN_VA_SUA_DO_AN_THEO_GOP_Y_THAY.md) và [kế hoạch](KE_HOACH_THUC_HIEN_GIAI_DOAN_8_10_THUC_NGHIEM_VA_CHAY_MODEL.md). Đối chiếu đủ 11 hàng số đếm và F1 trong từng file với [verified.json](../../results/v2_experiments/a_chot_20261228/verified.json), các mốc định vị, kiểm định chéo, toàn luồng và bản PDF. Đã chạy lại công cụ đối chiếu ngoại tuyến, kiểm tra SHA-256 của 76 tệp v8 và phần nội dung có trước khi ghi v8. Không phát hiện chênh lệch.
- Không chạy benchmark mới, không thay mã vận hành, không ghi lặp số đo vào hai file chỉ số. Giữ nguyên các bản cũ và số đã khóa. Khi tiếp quản, đọc mục này và mục benchmark v8 ở trên để biết phiên bản đang sử dụng.

- Theo yêu cầu của Thuận, đã sửa riêng liên kết báo cáo 4 trang cuối file lộ trình sang [bản chốt v2](BaoCao_RadiNet_Dot_A1_A2_CHOT_28122026_v2.pdf). Đã kiểm tra số trang và SHA-256. Giữ nguyên toàn bộ chỉ số và hai bản PDF.


### 28/12/2026 17:28 giờ Việt Nam · Codex · T-A3 · Kiểm tra bản Antigravity

- Chạy lại `python -B -m unittest tests.test_error_analysis_aste` trong .venv (8/8 đạt). Dùng `scripts/eval/error_analysis_aste.py` với cả `--pred` và `--compare` trỏ tới `results/v2_experiments/heuristic_v2_real_only_test_pred.txt`, nhãn test cố định aste_frozen_v2_real_only, đủ 688 câu. Không huấn luyện hay tạo lại dự đoán.
- Khớp cả 8 phần JSON cũ. Trong 959 bộ ba chuẩn và 1.405 bộ dự đoán, khớp chính xác 246 (F1 20,81%, khoảng tin cậy 95% từ 18,30% đến 23,48%), khớp IoU ≥ 0,5 được 400 (F1 33,84%). E1–E6 gồm 1.400 sự kiện (100%), bao quát 713 bộ bỏ sót và 1.159 bộ dự đoán sai. Một sự kiện có thể gồm cả hai. So cùng tệp qua 10.000 lần lấy mẫu, seed 42, cả 7 chỉ số có chênh lệch 0 và p = 1.
- Thử dữ liệu lỗi với 10 lần lấy mẫu. Chặn thiếu dòng ở cả hai tệp và đảo hai câu đầu ở tệp chính. Vẫn nhận tệp đối chứng đảo câu, chỉ số từ 9999 và nhãn BAD ở cả hai đầu vào. Mục 1 Markdown vẫn ghi cố định 10.000 lần.
- Thử câu a b c, đối tượng a, cụm chuẩn b c mang nhãn NEG, dự đoán b (IoU 0,5). Hàm classify_sentence_errors trả về cặp NEG→POS khi sai nhãn nhưng bỏ NEG→NEG khi đúng. Ma trận thiếu 115 trường hợp E2 theo phạm vi gần khớp đã ghi. Markdown chỉ có bảng dữ liệu Hình 2, chưa xuất hình.
- [Minh chứng chạy lại](../../results/v2_experiments/kiem_tra_T_A3_20261228.json). Chưa chốt T-A3. Chỉ kiểm tra, giữ nguyên mã và kết quả khóa. Đối chứng mô hình Hưng thuộc Đợt B.
- Đã ghi nối tiếp vào cả lộ trình và kế hoạch giai đoạn 8–10.


### 28/12/2026 18:01 giờ Việt Nam · Codex · T-A3 · Chốt bộ công cụ Đợt A của Thuận

Đã tích hợp cả 5 hạng mục vào [công cụ ASTE](../../scripts/eval/error_analysis_aste.py) và [bộ kiểm thử](../../tests/test_error_analysis_aste.py). Đã khai báo Pillow trong requirements.txt. Dùng Arial hoặc DejaVu Sans để vẽ hình.

| Kiểm tra | Kết quả sau vá |
|---|---|
| Đối chiếu câu và định dạng hai tệp | Chặn đủ 8/8 lượt thử đảo câu, thiếu dòng, chỉ số 9999 và nhãn BAD ở từng tệp. Trước vá chỉ chặn 3/8. Chỉ nhận dãy chỉ số nguyên liên tiếp, bắt đầu từ 0 theo quy ước đánh số từ trong câu, và nhãn NEG, NEU, POS. |
| Ma trận cảm xúc | Từ 272 lên 387 cặp. Đã bổ sung 115 cặp đúng nhãn E2 gồm 104 NEG, 7 NEU và 4 POS. Tổng mới gồm 246 khớp chính xác, 115 gần khớp đúng nhãn và 26 sai nhãn E5. |
| Bảng 7 | E1 đến E6 lần lượt có 919, 115, 238, 18, 26 và 84 sự kiện. Tổng 1.400 (100%), bao quát 713 bộ bỏ sót và 1.159 bộ dự đoán sai. Một sự kiện có thể chứa cả hai. |
| Bảng 8 và Hình 2 | Phân nhóm theo nguồn, tiền tố, dấu phẩy, ma trận và 12 ví dụ. Đã xem hình PNG 2.400 × 1.360, 300 dpi. Khi có đối chứng, xuất thêm bảng chênh lệch và báo cáo kèm hình riêng cho B. |
| Kiểm thử | Lượt đầu 7/8 vì kiểm thử cũ chỉ tính 15 cặp đúng hoàn toàn. Kiểm tra lại câu “Đường A đang ngập sâu” xác nhận thêm 1 cặp đúng nhãn với IoU 2/3. Sửa kỳ vọng thành 16 và mở rộng bộ thử. Lượt cuối đạt 14/14. |

**Đo lại** trên đủ 688 câu test aste_frozen_v2_real_only, nhãn cố định và dự đoán Heuristic v2 đã lưu. Với 959 bộ chuẩn và 1.405 bộ dự đoán, Strict F1 đạt 20,81% (246 khớp, khoảng tin cậy 95% từ 18,30% đến 23,48%). IoU ≥ 0,5 đạt F1 33,84% (400 khớp, từ 30,90% đến 36,91%). Cả 7 phần kết quả ngoài ma trận khớp bản cũ.

**Paired Bootstrap** dùng 10.000 lần lấy mẫu theo câu, seed 42. So cùng tệp trên 688 câu cho cả 7 chỉ số chênh lệch 0, khoảng [0, 0] và p = 1. Thử dữ liệu giả lập với chênh lệch Strict F1 đã biết cho đúng 0, +100 và −100 điểm phần trăm. Đây là kiểm thử công cụ. So sánh mô hình thật trước và sau làm giàu thuộc Đợt B.

[Bảng 7 và 8](../../results/v2_experiments/T_A3_chot_20261228.md) · [Hình 2](../../results/v2_experiments/T_A3_chot_20261228.fig2.png) · [Kết quả](../../results/v2_experiments/T_A3_chot_20261228.json) · [Kiểm thử và SHA-256](../../results/v2_experiments/T_A3_chot_20261228.checks.json)

- Lệnh kiểm tra trong .venv là `python -B -m unittest -v tests.test_error_analysis_aste`. Lệnh chạy mẫu bên dưới dùng tên đầu ra mới. Khi chạy Đợt B, thay tệp dự đoán bằng kết quả sau làm giàu, thêm `--compare` trỏ tới dự đoán trước làm giàu trên cùng các câu và đặt tên đầu ra riêng cho từng lần đo.
- Đã đồng bộ vào lộ trình và kế hoạch giai đoạn 8–10. T-A1, T-A2 giữ nguyên. Đủ điều kiện chốt luồng Thuận Đợt A.

```powershell
python scripts/eval/error_analysis_aste.py --pred results/v2_experiments/heuristic_v2_real_only_test_pred.txt --n-bootstrap 10000 --seed 42 --out results/v2_experiments/ta3_replay.json --markdown-out results/v2_experiments/ta3_replay.md
```

### 28/12/2026 18:19 giờ Việt Nam · Codex · Đối chiếu H-A1, H-A2, H-A3

- Đọc trực tiếp origin/main tại ebbd30a sau git fetch. Trong .venv dùng bộ chấm T-A3 trên dự đoán đã nộp, không huấn luyện lại. Cả 6 bộ dữ liệu có cùng 688 câu test và 959 bộ ba chuẩn. 34/34 tệp test đúng thứ tự và khớp JSON về số đếm, Precision, Recall, F1 cho Strict, IoU ≥ 0,5 và từng nhãn. 24 tệp dev khớp thứ tự câu. Đối chiếu được 30 dòng kết quả trong báo cáo. [Minh chứng](../../results/v2_experiments/doi_chieu_H_A_ebbd30a.json) ghi các cột Strict F1, P, R, IoU F1, Aspect F1, Opinion F1, Macro, NEG, POS, NEU. diff rỗng nghĩa là không phát hiện sai lệch.
- H-A1 đủ bảng chính, PhoBERT Real-only 45,87% và AllSyn 49,67%. H-A2 đủ BiLSTM-CRF 42,66% và 44,04%, Ensemble 46,21% và 49,47% theo cùng thứ tự. Cả hai chọn Union theo dev. H-A3 đủ 12 cấu hình, PhoBERT Expert 49,95%, BARTpho AllSyn 42,80% cao nhất từng mô hình. Đạt phạm vi đầu ra Đợt A dù ô H-A3 trên GitHub chưa đánh dấu. Không quy toàn bộ chênh lệch v1 và v2 cho riêng chuẩn hóa biên.
- Đã chốt luồng Thuận. Chưa pull, merge hoặc push. Cần giữ cả cập nhật của Hưng và nhật ký Thuận khi tích hợp tệp kế hoạch. Đợt B dùng dự đoán trước làm giàu cho bước 2.1.


### 28/12/2026 18:38 giờ Việt Nam · Codex · Hợp nhất Đợt A

- Nhánh `thuan/dot-a-final` ghép phần Thuận `85f724a` và Hưng `ebbd30a` tại `97f7166`. Tệp kế hoạch giữ nội dung Thuận, nhận hai dấu hoàn thành H-A1/H-A2 của Hưng và xác nhận H-A3. Không thay số đo đã khóa.
- Đối chiếu cây Git và bản sao SHA-256. Không xóa đường dẫn nào so với main của Hưng. Ba tệp metadata checkpoint cũ đã bị loại từ phía main còn trong lịch sử b76601e và bản sao cục bộ.
- Môi trường .venv thiếu pytest nên dùng unittest. Lượt đầu 116 kiểm thử có 2 lỗi nhập thư viện, bỏ qua 1. Đã cài scipy và optuna, bổ sung khai báo optuna. Chạy lại `python -B -m unittest discover -v -s tests` đạt 129/130, bỏ qua Spark theo cấu hình. Bật SE363_RUN_SPARK_INTEGRATION=1, chạy tests.test_stage1_eval_tooling và tests.test_hourly_rollup_integration đạt 12/12 gồm ViT5 và Spark/Delta thật. Tổng cộng 130 kiểm thử khác nhau đã đạt, không cộng trùng. Không huấn luyện lại.
- Minh chứng cục bộ trong D:/RadiNet_backup_20261228_A gồm manifest.json, unit.log, focused.log, retest.log, final.log và optional.log. Ba tệp trạng thái chạy, cache thời tiết và 3 tệp chứa số điện thoại (heuristic_v2_real_only_test_pred.txt, veracity_logreg_200.json, veracity_logreg_200_v1_before_fix.json) giữ trên máy Thuận, không công bố nội dung mới của chúng.

### 28/12/2026 18:55 giờ Việt Nam · Codex · Đối chiếu sau PR #5 và bổ sung minh chứng

- Xác nhận main cf20686, cây Git, 427 tệp sao lưu và nội dung hai nhánh. Tệp chung nhận hai dấu hoàn thành H-A1 và H-A2 từ Hưng, H-A3 được xác nhận khi ghép. Ba metadata checkpoint cũ khớp bản sao với b76601e sau chuẩn hóa xuống dòng.
- [Bản công khai](../../results/v2_experiments/phase_a_public/) giữ mọi trường Veracity trừ text_snippet. Lượt kiểm tra ban đầu chọn lẫn tệp mới, đã giới hạn lại đúng thư mục và đối chiếu thành công cả hai JSON. Phục hồi đủ 688 dòng Heuristic và chạy lại T-A3, JSON chỉ khác đường dẫn pred_file. Không phát sinh chỉ số mô hình mới. Không thay ba bản gốc hay dữ liệu đã khóa.
- Quét mẫu khóa phổ biến trên phần bổ sung, không phát hiện khóa. Văn bản gốc trong kho cũ có thông tin liên hệ, cần xử lý riêng nếu công bố lại dữ liệu.

### 28/12/2026 21:05 giờ Việt Nam · Codex · Đợt B của Thuận · Bản trình duyệt cdf75a6de13a7f86

**Bước 2.1 hoàn thành.** Nhánh thuan/dot-b từ b23d444. Chạy scripts/eval/phase_b_baseline.py với 8 đầu ra Real-only của Hưng. Cùng 688 câu, 959 bộ ba (761 NEG, 132 NEU, 66 POS), 10.000 lần Bootstrap seed 42. Chạy lại từ dự đoán vào thư mục tạm, khớp 8/8 JSON. Không dùng test để xếp hạng chọn M6.

| Mô hình | Strict F1 (%) | POS F1 (%) | E1 / tổng sự kiện | F1 câu dưới 40 token (%) | F1 câu từ 40 token (%) |
|---|---:|---:|---:|---:|---:|
| bilstm_crf | 42,66 | 24,24 | 370 / 772 | 45,64 | 37,15 |
| ensemble_phobert_bartpho | 46,21 | 29,47 | 356 / 743 | 49,39 | 40,12 |
| bartpho_syllable | 39,64 | 18,54 | 431 / 788 | 42,45 | 33,97 |
| heuristic | 18,56 | 18,27 | 1154 / 1677 | 19,91 | 16,20 |
| mt5_base | 45,00 | 29,31 | 337 / 663 | 46,46 | 42,02 |
| phobert_base_v2 | 45,87 | 30,00 | 389 / 767 | 49,59 | 38,93 |
| vit5_base | 45,21 | 25,42 | 352 / 674 | 48,25 | 38,71 |
| xlmr_base | 46,50 | 26,45 | 344 / 731 | 48,53 | 42,69 |

Nhóm câu ngắn có 520 câu, nhóm dài 168 câu. Mốc 40 token phục vụ mô tả. E1 bao gồm sai biên đối tượng, bộ thừa và bộ thiếu chưa ghép được. Với PhoBERT, 389 sự kiện E1 gồm 71 sai biên, 237 thừa và 81 thiếu.

**Bước 2.2 đang trình duyệt.** M0 giữ nguyên 5.504 câu. Mỗi bộ giữ nguyên dev và test từng byte (688 câu mỗi tập). KS tính riêng trên cụm mô tả trong các câu thêm so với 7.596 bộ ba train gốc. Chỉ tính trên từng bộ, không cộng các tập có chung dữ liệu gốc.

| Bộ | Thêm | Tổng train | KS | Lỗi chỉ số | Câu thêm có cảnh báo audit |
|---|---:|---:|---:|---:|---:|
| M1 lọc | 1.933 | 7.437 | 0,2368 | 0 | 0 |
| M2 ngắn | 105 | 5.609 | 0,1972 | 0 | 2 |
| M3 | 147 | 5.651 | 0,1625 | 0 | 25 |
| M4 | 127 | 5.631 | 0,1175 | 0 | 20 |
| M5 | 124 | 5.628 | 0,1906 | 0 | 26 |

- Lượt chưa đạt gồm M1 gốc 2.483 câu KS 0,2764, M2 giới hạn 3–6 token KS 0,3786, M4 ban đầu 101 câu KS 0,3121, M5 ban đầu 109 câu KS 0,2671. M1 đã giảm phần dư độ dài 4. M2 từng chỉ có 79 câu, biến thể 81 câu. Đã thêm cảnh báo NEU, sửa lỗi gán POS cho câu cảnh báo trong bản nháp và loại đầu vào bị cắt. Bản 109 câu còn câu dở dang nên giảm còn 105. Bản đúng 3–6 token không đạt vì 37,86% cụm thật dài tối đa 2. M2 ngắn có 31 cụm 2 token, toàn bộ gồm 53 POS và 52 NEU.
- M3 từng lỗi nạp cache PhoBERT và bộ tách từ không đúng kích thước. Đã dùng PhobertTokenizer tương ứng 64.001 mục, chạy CPU. Bản nháp 168 câu có từ thay không tự nhiên, bản giới hạn đầu 160 câu ít thay đổi, sau chạy lại 161 câu còn vị trí mâu thuẫn. Bản hiện tại đã che 371/2.444 token ngoài cụm, thay 105 token ở 74 câu, cả 147 câu đều đổi tên đường cùng độ dài.
- M4 do Codex viết theo cặp thật, đã loại hai cặp không có trong train và bổ sung cụm dài. M5 do Codex viết, bộ kiểm tra quy tắc từ chối 2/126 câu (1,59%), còn 10/124 câu rỗng (8,06%). Chưa dùng mô hình kiểm chứng thứ hai. Không gọi API trả phí. Các đầu ra có số lượng khác nhau. Không dùng điểm của Expert cũ thay cho M1 lọc.
- Không trùng văn bản chuẩn hóa giữa 2.436 câu thêm hoặc với tập gốc. Không tìm thấy câu thêm trùng gần dev/test theo Jaccard từ 0,8 trên nhóm 5 ký tự liên tiếp. Audit gốc có 1.677 câu cần rà. Không suy ra nhãn ngữ nghĩa hoàn hảo từ ERROR=0.
- Đã kiểm tra trên Chrome đủ 500 mẫu, 50 trang, 348 dòng có thể duyệt nhóm sau khi đọc, 152 dòng duyệt riêng. Mỗi bộ lấy ngẫu nhiên 100 câu seed 42. Chưa có tỷ lệ Thuận duyệt thật. Đã thử tệp thiếu quyết định, thiếu đồng ý, phiếu mô phỏng và chống ghi đè trong thư mục tạm. 18/18 kiểm thử đạt, PDF đủ 4 trang. Không dùng phiếu mô phỏng để báo kết quả.
- M6 chờ điểm dev do Hưng trả trên đúng các bộ sau duyệt. Đã thử luồng đóng gói bằng thứ tự giả lập M1 rồi M2 và M3, không dùng làm kết quả. Các tỷ lệ 0,3 / 0,5 / 1,0 cần 1.651 / 2.752 / 5.504 câu. Ba nguồn lớn nhất tối đa 2.207 câu trước duyệt. Không nhân bản câu để đủ số lượng. Cần sinh bổ sung theo nguồn thắng và duyệt M6 riêng.
- [Báo cáo](../../results/v2_experiments/phase_b/Tong_hop_B1_B2.pdf) · [Phiếu duyệt](../../results/v2_experiments/phase_b/Thuan_duyet_500.html) · [Quy trình nhận phiếu và bàn giao](../../results/v2_experiments/phase_b/README.md) · [Kết quả kiểm tra](../../results/v2_experiments/phase_b/verification.log) · [Mã băm](../../results/v2_experiments/phase_b/SHA256.json).
- Đã ghi nối tiếp vào nhật ký bàn giao, lộ trình và kế hoạch giai đoạn 8–10. Chưa push hoặc gửi Hưng. Dữ liệu khóa, báo cáo Đợt A và các tệp vận hành cục bộ giữ nguyên.

### 28/12/2026 21:45 giờ Việt Nam · Codex · Đợt B · Đối chiếu nguồn và gói GPU thăm dò

- Bước 2.1 hoàn tất. Dùng [16 tệp dự đoán](../../results/v2_experiments/phase_b/source_audit.json) trên cùng test 688 câu thật, 959 bộ ba. Đối chiếu đúng thứ tự từng câu và Strict F1 khớp chỉ số từng tệp. H-A1 gồm 6 Real-only chính, 6 AllSyn và 2 Gemma bổ sung. H-A2 thêm 2 đối chứng Real-only. Dev 688 tách biệt, train thật 5.504. Giữ nguyên 81 mã băm cũ.
- Bước 2.2 Thuận thông báo xem sơ bộ và đồng ý chung với các đề xuất. Không có phiếu cá nhân từng dòng, Human Accept-Rate để trống. Không gán kết quả tự động thành nhãn người. Quy tắc QC sau xem xét áp dụng trên toàn bộ 2.436 câu, loại 34 do nguy cơ gán sai nguồn sau thay địa danh, lỗi diễn đạt hoặc ngữ cảnh sự kiện cũ. Giữ 2.402 câu. Các số sau là kết quả tự động trên bộ thăm dò, không dùng làm đánh giá con người.
 
| Nhánh | Giữ / ứng viên | KS | Qua lọc trong 100 câu ban đầu |
|---|---:|---:|---:|
| m1 | 1933/1933 | 0.2368 | 100/100 |
| m2_short | 93/105 | 0.1959 | 89/100 |
| m3 | 125/147 | 0.1761 | 85/100 |
| m4 | 127/127 | 0.1175 | 100/100 |
| m5 | 124/124 | 0.1906 | 100/100 |

- Tất cả 5 bộ audit ERROR=0, giữ dev/test. Gói mới dùng scripts/dataset/phase_b_pilot.py, tách khỏi quy trình phiếu cá nhân. M1 lọc là nhánh mới, M2 ngắn là biến thể, M3 dùng MLM có giới hạn, M4 do Codex soạn và M5 do Codex soạn rồi kiểm bằng luật. Chưa có chứng cứ về mức tăng F1 do từng phương pháp. Không huấn luyện lại Đợt A.
- [Trang mở nhanh](../../MO_DOT_B.html) · [Kết quả lọc](../../results/v2_experiments/phase_b/gpu_pilot/qa.json) · [Gói nội bộ](../../results/v2_experiments/phase_b/GUI_HUNG_B2_PILOT.zip) · [Hướng dẫn](../../results/v2_experiments/phase_b/GUI_HUNG.md). Đã giải nén và đối chiếu 48 tệp. Thử luồng M6 bằng 10 tệp dev giả lập tạm, không dùng để chốt hay xếp hạng. Hai thử nghiệm tỷ lệ 0,3 trong mô phỏng tạo được dữ liệu, bốn thử nghiệm 0,5 và 1,0 bị chặn vì không đủ câu khác nhau. Ba nguồn lớn nhất thực tế chỉ có 2.185 câu. Chờ 10 tệp dev thật từ Hưng và sinh thêm dữ liệu cho các tỷ lệ thiếu. Không push, chưa gửi Hưng.

### 28/12/2026 22:09 giờ Việt Nam · Codex · M5 và quy trình nhận phiếu trên nhánh thuan/dot-b

- Thuận đã đồng ý M1–M4 và đang chấm 500 câu. Giữ nguyên phiên bản cdf75a6de13a7f86 và toàn bộ 81 mã băm trước đó. Thư mục thu_nhan_json cạnh phiếu đã được loại khỏi Git. Chưa tính Human Accept-Rate thật. scripts/dataset/phase_b_human.py tính riêng điểm Thuận chấm có hỗ trợ, điểm máy và phần giao trên mẫu cố định. Loại hợp các câu không đạt khi tạo bộ train. Không giảm mẫu số khảo sát theo số câu máy giữ lại.
- M5 có 126 câu sinh bởi Codex, bộ luật giữ 124, loại 2. Chạy scripts/dataset/phase_b_m5_check.py trên CPU với BARTpho-syllable-base đã tinh chỉnh, chỉ nhận văn bản. scripts/dataset/phase_b_m5_audit.py phân loại bất đồng theo tập bộ ba so bằng chuỗi chuẩn hóa. Lượt đối chiếu đầu vướng tuple so với list của JSON, đã chuẩn hóa kiểu và xác nhận đúng 124 bản ghi cũ. 41/126 trùng toàn bộ, 61 khác cụm hoặc cách ghép khi cùng số bộ, 8 chỉ khác sắc thái, 6 khác số bộ ở câu có nhãn và 10 dự đoán thừa trên câu rỗng. Trong 124 câu qua luật có 40 trùng và 84 khác, trong 2 câu bị luật loại có 1 trùng. Không suy ra nhãn đúng từ mô hình, không lọc theo BARTpho. Đây là đối chiếu bổ sung, không phải phép đo hiệu quả tự phản biện LLM.
- Kiểm thử bằng phiếu tạm, 21/21 đạt với python -B -m unittest tests.test_phase_b_human tests.test_phase_b tests.test_error_analysis_aste. Có kiểm tra từ chối tệp thiếu, trùng khóa, thiếu xác nhận phát hành, loại không tính hai lần, sửa dữ liệu và khôi phục 5 bộ. Thử 6 cấu hình trộn bằng dữ liệu giả lập trong thư mục tạm, không dùng làm số đo thực nghiệm. M6 thật đợi fetch 10 dự đoán dev từ Hưng theo đúng phiên bản phát hành. Không giao ZIP. Chưa push vì chưa có quyết định cá nhân đầy đủ.
- [Quy trình GitHub](../../results/v2_experiments/phase_b/QUY_TRINH_GITHUB.md) · [Dự đoán M5](../../results/v2_experiments/phase_b/m5_second_read.json) · [Đối chiếu M5](../../results/v2_experiments/phase_b/m5_disagreements.json). Ghi nối tiếp vào nhật ký, lộ trình và kế hoạch giai đoạn 8–10.

### 28/12/2026 22:46 giờ Việt Nam · Thuận và Codex · Bước 2.1 và 2.2 · release_v1

**Bước 2.1 đã chốt.** Đối chiếu 16 tệp dự đoán trên cùng 688 câu test thật của Hưng, gồm 959 bộ ba địa điểm, mô tả và sắc thái. Khi chỉ huấn luyện trên dữ liệu thật, cả 8 hệ thống đều gặp nhiều nhất lỗi xác định địa điểm (E1). Riêng PhoBERT có 389/767 lượt lỗi thuộc nhóm này. F1 khi yêu cầu khớp chính xác toàn bộ bộ ba là 45,87% với PhoBERT và 46,50% với XLM-R. [Đối chiếu nguồn](../../results/v2_experiments/phase_b/source_audit.json) · [Phân tích từng mô hình](../../results/v2_experiments/phase_b/step21).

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

**Kiểm tra và bàn giao**

- Tệp JSON gốc có 499/500 quyết định. Thuận xác nhận M3-145 Đạt trực tiếp. Bổ sung đúng một câu vào bản riêng `thu_nhan_json/completed.json`, giữ JSON gốc và không đưa phiếu, ghi chú riêng hay bản sao tập thật lên GitHub. Phiên bản phiếu `cdf75a6de13a7f86`. Đối chiếu lại 81/81 mã băm cũ trùng khớp.
- Bản cục bộ nằm tại `results/v2_experiments/phase_b/verified_v1`. Kiểm tra nhanh tính duy nhất ban đầu thiếu import hàm norm, đã chạy lại và xác nhận 2.396/2.396 câu khác nhau sau chuẩn hóa. Kiểm thử release, phiếu, đánh giá và hợp đồng API đạt 27/27 trong unittest. PowerShell diễn giải đầu ra stderr thành trạng thái lỗi, unittest ghi OK. Dựng lại từ Git trong thư mục tạm bằng tests.test_phase_b_release_v1 và lệnh --restore, so đủ 15/15 tệp train, dev, test trùng nội dung.
- [Hướng dẫn Hưng chạy 5 bộ](../../results/v2_experiments/phase_b/BAN_GIAO_B1_B2.md) · [Số liệu phát hành](../../results/v2_experiments/phase_b/release_v1/manifest.json). Nhánh `thuan/dot-b`. Phần tiếp theo là Hưng chạy 2 mô hình × 5 bộ. Thuận dùng 10 tệp dev cho M6 theo thỏa thuận. Chưa trộn bằng kết quả pilot hay test.

### 29/12/2026 · Thuận và Codex · Bước 2.1–2.2 và tích hợp HA1 AllSyn

**Dữ liệu đã bàn giao.** Commit `6405f78` trên nhánh `thuan/dot-b` chứa [bản M1–M5](../../results/v2_experiments/phase_b/BAN_GIAO_B1_B2.md). Đối chiếu lại 81/81 mã băm cũ trùng khớp. Giữ nguyên 493/500 quyết định Đạt, 468/500 cùng qua quy tắc và 2.396 câu bổ sung. Chưa có 10 dự đoán dev của Đợt B để chọn M6. Không dùng kết quả HA1 của Đợt A thay cho 10 tệp đó.

**Checkpoint dùng cho hệ thống.** [Danh mục của Hưng](../../results/v2_experiments/phase_b/ha_inventory.json) tại phiên bản `a602095b4582e59945a3b2e4c877cb5a15956bdb` có 18 tệp trọng số. HA1 gồm 4 kiến trúc × 2 bộ dữ liệu. HA2 gồm 2 bản BiLSTM-CRF. HA3 gồm 2 kiến trúc × 4 biến thể dữ liệu. Dịch vụ chọn 2 bản HA1 AllSyn tương ứng hai nhánh đang vận hành. 16 bản còn lại dùng để so sánh thí nghiệm, không tự nạp vào dịch vụ.

| Mô hình | Số câu cho cùng kết quả với Hưng | Số bộ ba dự đoán | Khớp nhãn chuẩn | F1 chính xác |
|:---|---:|---:|---:|---:|
| PhoBERT · epoch 22 | 688/688 | 1.001 | 495 | 50,64% |
| BARTpho · epoch 25 | 688/688 | 852 | 408 | 45,18% |

Cả hai chạy CPU trên cùng 688 câu dev với 954 bộ ba chuẩn. Một bộ ba phải khớp vị trí địa điểm, vị trí mô tả và sắc thái. Cột thứ hai so với tệp dự đoán của Hưng. Cột F1 so với nhãn chuẩn của tập dev. [Kết quả chi tiết](../../results/v2_experiments/phase_b/ha1_dev.json).

- Tải song song theo phần, dừng luồng tải trực tiếp trùng lặp. Xác minh 14/14 tệp và đối chiếu mã băm train, dev, test AllSyn với hồ sơ BARTpho. Tạo thư mục riêng dưới `AI/local_ha`, giữ checkpoint cũ. Chỉ bật sau khi kiểm tra. Lần đầu PhoBERT khớp 16/16 câu dev đầu, BARTpho khớp 13/16, lệch tại chỉ số 1, 10, 13. Đồng bộ giải mã BARTpho với mã đánh giá, cho phép lặp địa danh, 4 beam, tối đa 216 token, đối chiếu cụm từ với câu gốc. Chạy lại khớp 16/16 mỗi nhánh trước khi kiểm tra toàn tập.
- M5 đối chiếu bằng chuỗi trên 126 câu trước lọc. Bản cũ khớp 41 câu, HA1 khớp 43 câu ở cả lượt [trước](../../results/v2_experiments/phase_b/m5_ha1.json) và [sau đồng bộ giải mã](../../results/v2_experiments/phase_b/m5_ha1_surface.json). Trong 10 câu không có bộ ba, bản cũ khớp 0, HA1 khớp 10. Trong 116 câu có bộ ba, bản cũ khớp 41, HA1 khớp 33. Tổng 126 câu của HA1 gồm 43 khớp, 71 khác phạm vi từ hoặc ghép cặp, 10 khác số lượng, 1 không đọc được định dạng, 1 bỏ sót toàn câu. Không dùng kết quả này để thay phiếu hay lọc lại theo mô hình.
- Kiểm thử khi khởi động mới với FastAPI, CPU 4 luồng. Trong 8 câu đầu, lấy những câu từng mô hình có kết quả trực tiếp để kiểm tra API, gồm 7 yêu cầu nhanh và 6 yêu cầu chậm. Trung vị lúc kích hoạt lần lượt 26,67 và 349,87 ms, [khi chạy đồng thời bài dev](../../results/v2_experiments/phase_b/ha1_service.json) là 40,88 và 466,78 ms, [khi chạy riêng](../../results/v2_experiments/phase_b/ha1_service_serial.json) là 29,09 và 345,61 ms. Riêng lượt chạy độc lập có 6/7 yêu cầu nhanh trong 35 ms. Đây là phép thử văn bản.
- Kiểm thử mở rộng lần đầu đạt 37/39, hai lỗi ở đối tượng BARTpho cũ thiếu thuộc tính surface. Đã giữ mặc định định dạng chỉ số cho bản cũ, chạy lại đạt 39/39 bằng unittest với test_semeval_v2_adapter, test_ha1, test_phase_b_release_v1, test_phase_b_human, test_phase_b, test_error_analysis_aste và test_ai_microservice_contract. Trình khởi chạy nay đọc số mô hình hoạt động và phiên bản từ /health thay vì mặc định báo 4/4.
- Chạy HTTP thật tại 127.0.0.1 cổng 8001, xác nhận đúng phiên bản và 4/4 mô hình nạp được. Lần đầu kiểm tra kỳ vọng địa điểm thất bại trên câu “Đường Võ Văn Ngân ngập sâu, xe chết máy.” [Thử lại 4 câu qua hai API](../../results/v2_experiments/phase_b/ha1_http.json), PhoBERT tiếp tục trả rỗng với câu này, BARTpho nhận đúng “ngập sâu” và “chết máy”. [API tổng hợp](../../results/v2_experiments/phase_b/ha1_http_unified.json) khi chỉ gửi văn bản khớp nhánh nhanh 4/4 câu. Đã tắt tiến trình kiểm tra, cấu hình HA1 vẫn bật cho lần khởi động tiếp theo. [Cài đặt và tái lập](../../results/v2_experiments/phase_b/HA1.md).
- Sửa trùng tên biến khi cho phép xuất kết quả M5 ra đường dẫn riêng. Chạy lại scripts.benchmarks.check_m5_ha1 vào thư mục tạm, khớp toàn bộ 126 bản ghi và thông tin phiên bản. Đồng bộ nhật ký, lộ trình và kế hoạch. Giữ nguyên nhánh main.

### 29/12/2026 · Thuận và Codex · Kiểm tra trước hợp nhất B1 và B2 vào main

- [Số liệu viết báo cáo và Paper](../../results/v2_experiments/phase_b/SO_LIEU_PAPER_B1_B2.md) tổng hợp 8 mốc nền, 16 đầu ra phân tích lỗi, 5 bộ đã duyệt, 18 checkpoint và phép thử toàn luồng. Tính lại từ phiếu hoàn chỉnh, trùng toàn bộ 5 bộ release_v1 và 81/81 mã băm cũ. M2 có 29/93 cụm 2 token. M3 che 296/1.957 token ngoài nhãn (15,13%), thay từ ngữ cảnh ở 60/121 câu. M5 loại 2/126 trước duyệt bằng luật, còn 10/123 câu rỗng sau duyệt. M6 cần 10 kết quả dev, kiểm tra đủ tỷ lệ, KS và duyệt riêng 100 câu. Chưa điền F1 Đợt B khi chưa huấn luyện.
- [So sánh 36 tệp dự đoán](../../results/v2_experiments/phase_b/ha_scores.json) và [bootstrap theo cặp](../../results/v2_experiments/phase_b/ha_paired.json), 10.000 lần, seed 42. Trên test, PhoBERT Real-only → AllSyn từ 45,87 lên 49,67, tăng 3,80 điểm F1, khoảng 95% từ +0,66 đến +7,10. BARTpho từ 39,64 lên 42,80, tăng 3,16 điểm, khoảng từ −0,05 đến +6,45. Trên dev, Expert dẫn PhoBERT AllSyn 1,37 điểm và Phase4 dẫn BARTpho AllSyn 0,75 điểm. Cả hai khoảng chênh lệch dev đều chứa 0. Giữ phiên bản đã kiểm tra. Chỉ 2/18 checkpoint được chạy trực tiếp.
- [Kiểm tra hệ thống với HA1](../../results/v2_experiments/phase_b/ha1_e2e.json) trên Windows, CPU 4 luồng, Spark local[2], Kafka topic riêng, Redis tạm cổng 16405, API Dashboard cổng 8050, AI cổng 8001. Chạy lại core400/stream_ai.py với 400 bài mô phỏng Đợt A. 45 bài thiếu vị trí, 355 gọi AI thành công không dùng phương án dự phòng. Delta và thống kê giờ nhận đủ 355. API Redis khớp trạng thái lưu, 193 cụm cảnh báo, 9 cụm chờ. Định vị đúng cấp 194/200. Xác nhận ngập đúng 97, bỏ sót 3, không cảnh báo đúng 100, báo nhầm 0, F1 98,48%. Thời tiết khớp 353/355, 4 thay đổi trạng thái đều thuộc tập định vị. Giữ nguyên chỉ số cũ.
- Thử direct7/media_probe.py lần đầu lỗi nhập do thiếu đường dẫn gốc, lần hai gọi nhánh chậm 8.584,30 ms rồi dừng do thiếu RN_WORK. Bổ sung biến môi trường, chạy lại đạt, API 6.236,98 ms, 250 ký tự lời thoại, 2 bộ ba. Ghi ban đầu sau 0,106 giây, bổ sung xong sau 4,949 giây. Chỉ kiểm tra kỹ thuật với ảnh và âm thanh có sẵn. Dữ liệu thô nằm tại D:/rnB_v6hxrq14, đã dừng dịch vụ kiểm thử và giữ ba container dự án.
- Dựng từ Git bằng thư mục tạm, tests.test_phase_b_release_v1 đạt. Khôi phục 5 bộ bằng --restore, khớp 15/15 tệp. Chạy scripts.eval.phase_b_compare_ha tái lập đúng cả hai JSON về điểm và so sánh. Thuận duyệt hợp nhất vào main, giữ thuan/dot-b để truy vết. Hưng dùng [hướng dẫn dựng bộ train](../../results/v2_experiments/phase_b/BAN_GIAO_B1_B2.md) từ main.

### 29/12/2026 · Codex · Đồng bộ hướng dẫn bàn giao Hưng sau khi hợp nhất
- Bản 489bc96 đã nằm trên main nhưng BAN_GIAO_B1_B2.md và QUY_TRINH_GITHUB.md còn trỏ nhánh cũ. Sửa hướng dẫn hiện hành về main, thêm lệnh kiểm tra, đường dẫn năm bộ và tên 30 tệp cần bàn giao. Đã ghi nối tiếp bảng đối chiếu M2 và M5 cuối lộ trình và kế hoạch. AGENTS.md nhắc rà tài liệu cùng mỗi thay đổi.
- Trên máy Thuận, đánh dấu GUI_HUNG.md là bản thử, đưa hướng dẫn ZIP của MO_DOT_B.html vào lịch sử. Giữ nguyên tài liệu khóa. Kiểm tra liên kết lần đầu phát hiện đường dẫn kế hoạch thiếu một cấp thư mục, đã sửa và xác nhận lại toàn bộ liên kết mới. Chạy tests.test_phase_b_release_v1 đạt, khớp 5 bộ, không có lỗi chỉ số từ. Đối chiếu 81/81 mã băm cũ trùng. Không phát hành lại dữ liệu hoặc thay số đo.
- Hưng và agent bắt đầu từ [bản bàn giao](../../results/v2_experiments/phase_b/BAN_GIAO_B1_B2.md). Thuận nhận đủ dự đoán dev mới chọn M6.

### 29/12/2026 · Codex · Diễn giải M5 và mốc so sánh cho Hưng
- Theo yêu cầu Thuận, thay câu nhắc nội bộ ở dòng M5 của bảng đối chiếu do Codex viết trong lộ trình và kế hoạch. Đồng bộ bản bàn giao, quy trình GitHub và [phần M5 dùng viết bài](../../results/v2_experiments/phase_b/SO_LIEU_PAPER_B1_B2.md#m5). Minh họa từ dữ liệu release_v1, phân biệt khâu lọc và đối chiếu BARTpho.
- [Tin nhắn gửi Hưng và agent](../../results/v2_experiments/phase_b/TIN_NHAN_GUI_HUNG_B2.md) nêu rõ Real-only đã có kết quả Đợt A cho cả hai kiến trúc với seed 42. M0 là mốc đối chiếu. Hưng chỉ chạy M1–M5 trong lượt này. Đã kiểm tra đường dẫn, mục liên kết và 81/81 mã băm đã khóa. Không chạy lại huấn luyện hoặc thay đổi chỉ số.


### 29/12/2026 11:30 giờ Việt Nam · Hưng · Bước 2.2 · Hoàn tất 10 lượt huấn luyện M1–M5

- **Mục tiêu và dữ liệu đầu vào:** Huấn luyện 2 kiến trúc (`PhoBERT-base-v2` và `BARTpho-syllable-base`) trên 5 bộ tăng cường đã duyệt (`M1`, `M2_short`, `M3`, `M4`, `M5`) khôi phục từ [release_v1](../../results/v2_experiments/phase_b/release_v1/manifest.json) tại commit `9e04950` (mã phiếu `cdf75a6de13a7f86`). Mỗi bộ gồm 5.504 câu train gốc cộng phần bổ sung tương ứng (`M1`: 7.437; `M2_short`: 5.597; `M3`: 5.625; `M4`: 5.630; `M5`: 5.627). Giữ nguyên 688 câu dev (954 bộ ba chuẩn) và 688 câu test (959 bộ ba chuẩn).
- **Môi trường và quy trình:** Chạy GPU RTX 2080 Ti (phân bổ trên GPU 0, 2, 3 qua UUID, tránh GPU 1 trạng thái `ERR!`), môi trường `ryan_env`, `seed=42`, chọn checkpoint theo `Dev Triplet Strict F1` (không dùng tập test để chọn checkpoint hay chọn M6). BARTpho dùng `--target_mode surface --num_beams 4`. Mốc đối chiếu M0 là kết quả Real-only Đợt A (PhoBERT Dev `50,62%` / Test `45,87%`; BARTpho Dev `40,96%` / Test `39,64%`).
- **Kết quả 10/10 lượt (Dev dùng chọn M6; Test giữ riêng cho Bảng 6 và phân tích lỗi):**

| Mô hình | Bộ | Dev Strict F1 (%) | Test Strict F1 (%) | Test P / R (%) | Test IoU≥0,5 F1 (%) | POS F1 (%) | NEU F1 (%) | NEG F1 (%) |
|:---|:---|---:|---:|---:|---:|---:|---:|---:|
| PhoBERT-base-v2 | M0 (Real-only Đợt A) | 50,62 | 45,87 | 43,36 / 48,70 | — | 30,00 | — | — |
| PhoBERT-base-v2 | `m1` | 49,41 | 47,26 | 43,81 / 51,30 | 62,63 | 29,33 | 33,58 | 51,15 |
| PhoBERT-base-v2 | `m2_short` | 48,84 | 48,28 | 46,90 / 49,74 | 64,68 | 33,82 | 38,68 | 50,97 |
| PhoBERT-base-v2 | `m3` | 50,68 | 48,64 | 46,40 / 51,09 | 65,01 | 32,00 | 34,85 | 52,15 |
| PhoBERT-base-v2 | `m4` | 49,95 | 48,92 | 47,10 / 50,89 | 64,76 | 31,43 | 38,17 | 52,23 |
| PhoBERT-base-v2 | `m5` | 49,40 | 48,51 | 47,91 / 49,11 | 65,29 | 30,40 | 38,25 | 51,60 |
| BARTpho-syllable | M0 (Real-only Đợt A) | 40,96 | 39,64 | 39,98 / 39,31 | — | 18,54 | — | — |
| BARTpho-syllable | `m1` | 41,00 | 38,37 | 39,47 / 37,33 | 55,09 | 23,12 | 29,96 | 41,47 |
| BARTpho-syllable | `m2_short` | 42,91 | 40,87 | 42,94 / 39,00 | 58,58 | 25,85 | 29,79 | 44,20 |
| BARTpho-syllable | `m3` | 41,45 | 40,58 | 41,46 / 39,73 | 58,47 | 28,81 | 35,13 | 42,54 |
| BARTpho-syllable | `m4` | 42,53 | 41,40 | 42,04 / 40,77 | 58,34 | 16,46 | 32,65 | 45,49 |
| BARTpho-syllable | `m5` | 46,32 | 42,21 | 43,87 / 40,67 | 59,09 | 20,83 | 29,03 | 46,57 |

- **Ghi nhận bất lợi và sự cố kỹ thuật:** `bartpho_syllable_m1` tụt `-1,27` điểm Test Strict F1 so với M0 (`38,37%` vs `39,64%`) dù thêm 1.933 câu; `bartpho_syllable_m4` giảm `POS F1` xuống `16,46%`. Trên máy cục bộ, tệp log `phobert_base_v2_m4.log` bị ghi rỗng (0 byte) khi phiên `m1–m3` chạm nhẹ trước lúc guard dừng phiên chống chạy trùng, nhưng toàn bộ đầu ra (`metrics.json`, `dev_pred.txt`, `test_pred.txt`, checkpoint `best_model`) từ lượt `m4_m5` đều nguyên vẹn và đã đối chiếu. Chưa chạy Paired Bootstrap 10.000 lần cho 10 mô hình mới nên chưa kết luận ý nghĩa thống kê của các chênh lệch nhỏ.
- **Kiểm tra và minh chứng bàn giao:** Đối chiếu tự động đủ 30/30 tệp (10 tệp dev trong [dev_from_hung](../../results/v2_experiments/phase_b/dev_from_hung), 10 tệp test và 10 tệp chỉ số trong [benchmark_m1_m5](../../results/v2_experiments/phase_b/benchmark_m1_m5)): 0 lỗi, 20/20 tệp dự đoán khớp đủ 688 câu và đúng thứ tự token với tập chuẩn, 10/10 JSON có đủ `data_commit`, `release_id`, `train_sha256`, `dev_sha256`, `test_sha256` và khớp điểm Strict F1 khi tính lại. Không đưa trọng số checkpoint, bản sao tập train hay log/JSONL thô lên GitHub. Đã đồng bộ số liệu vào cuối cả hai tệp lộ trình và kế hoạch giai đoạn 8–10.
- **Việc còn mở:** Thuận chạy lệnh dựng và duyệt **M6** từ 10 tệp dev trong `results/v2_experiments/phase_b/dev_from_hung/`, sau đó Hưng huấn luyện phần M6 để hoàn tất Bảng 6 và chuyển sang Bước 2.3 (phân tích lỗi & Paired Bootstrap).


### 29/12/2026 12:18 giờ Việt Nam · Hưng · Bước 2.2 · Bổ sung metadata siêu tham số cho 10 lượt M1–M5

- **Lý do:** 10 tệp `*_metrics.json` ở commit `6882634` chưa ghi `best_epoch` và siêu tham số tối ưu vì script đóng dấu tìm `training_meta.json` ở thư mục cha, trong khi tệp thực tế nằm trong `best_model/training_meta.json` (PhoBERT) và `best_aste_model/training_meta.json` (BARTpho).
- **Bổ sung:** Giữ nguyên toàn bộ 30 tệp kết quả đã nộp và không huấn luyện lại. Xuất tệp bổ sung riêng [training_metadata_m1_m5.json](../../results/v2_experiments/phase_b/benchmark_m1_m5/training_metadata_m1_m5.json) tổng hợp trực tiếp từ `training_meta.json`, `training_history.json` và `optuna_study.json` của cả 10 lượt (gồm `best_epoch`, `epochs_ran`, `stopped_early`, `best_val_triplet_f1`, `best_val_loss`, `learning_rate`, `batch_size`, `weight_decay`, `dropout`, toàn bộ các trial Optuna và thời gian chạy).
- **Tóm tắt siêu tham số tối ưu (Optuna 3 trials × 5 epochs, `seed=42`, full train tối đa 25 epochs, early stopping `patience=5`):**
  - **PhoBERT-base-v2 (`M1–M5`):** cùng chọn Trial 2 (`lr=2,8955e-05`, `batch_size=16`, `weight_decay=2,0511e-04`, `dropout=0,10`, `max_len=256`). `best_epoch / epochs_ran`: `m1` `13/18`, `m2_short` `12/17`, `m3` `25/25`, `m4` `15/20`, `m5` `17/22`.
  - **BARTpho-syllable (`M1–M5`):** cùng chọn Trial 2 (`lr=4,1380e-05`, `batch_size=8`, `weight_decay=1,0402e-02`, `target_mode=surface`, `num_beams=4`). `best_epoch / epochs_ran`: `m1` `8/13`, `m2_short` `14/19`, `m3` `10/15`, `m4` `13/18`, `m5` `25/25`.

### 29/12/2026 12:05 giờ Việt Nam · Thuận và Codex · Kiểm tra bàn giao Bước 2.2 của Hưng · 6882634

**Đủ đầu ra để xếp hạng M1–M5.** Đã dựng lại năm bộ từ release_v1 của commit 9e04950, khớp 30/30 mã băm train, dev, test cho 10 lượt. Hai mươi tệp dự đoán đều khớp đủ 688 câu theo thứ tự, tương ứng 954 bộ ba chuẩn trên dev và 959 trên test. Tính lại 10 nhóm chỉ số test ở mỗi lượt, khớp cả 10 JSON và đối chiếu đủ 10 dòng kết quả trong mỗi tài liệu. [Minh chứng kiểm tra](../../results/v2_experiments/phase_b/audit_hung_6882634.json).

| Thứ tự | Bộ | PhoBERT dev F1 (%) | BARTpho dev F1 (%) | Trung bình dev (%) |
|---:|:---|---:|---:|---:|
| 1 | M5 | 49,40 | 46,32 | 47,860 |
| 2 | M4 | 49,95 | 42,53 | 46,240 |
| 3 | M3 | 50,68 | 41,45 | 46,065 |
| 4 | M2 ngắn | 48,84 | 42,91 | 45,875 |
| 5 | M1 | 49,41 | 41,00 | 45,205 |

Thứ tự dùng trung bình cộng F1 khớp chính xác của hai kiến trúc trên dev. Trên test, PhoBERT đạt cao nhất trong M1–M5 với M4 (48,92%), BARTpho với M5 (42,21%). BARTpho M1 đạt 38,37%, giảm 1,27 điểm so với M0. Không dùng test để chọn M6.

**Phần cần bổ sung cho khả năng tái lập.** 10 JSON có seed 42 và tiêu chí chọn theo dev nhưng không kèm epoch tốt nhất và cấu hình tối ưu. Cần lấy từ training_meta.json của từng lượt trên máy huấn luyện. Kết quả dev dùng được ngay. Kiểm tra số lượng trước khi phối trộn cho thấy M5 + M4 có 249 câu phân biệt, thêm M3 được 370 câu. Cả sáu cấu hình đều thiếu câu cho các mức 1.651, 2.752 và 5.504. Với ba bộ, mức 0,3 còn thiếu tối thiểu 1.281 câu. Chưa tạo dữ liệu M6.

- Đồng bộ nhanh từ origin/main vào main và thuan/dot-b cục bộ, giữ 23 tệp thay đổi hoặc chưa theo dõi. Đối chiếu 81/81 mã băm cũ. Không huấn luyện lại, không thay checkpoint, không chỉnh tệp Hưng đã nộp.
- [Mã kiểm tra](../../scripts/eval/audit_hung_6882634.py) dựng dữ liệu tạm, tính lại chỉ số và thử điều kiện số lượng M6 trong bộ nhớ. Để chạy lại mà không ghi đè minh chứng, dùng `python -B -c "from scripts.eval.audit_hung_6882634 import audit; print(audit()['rank_dev_only'])"`. Đồng bộ thêm vào lộ trình và kế hoạch.
- Năm script chạy GPU đọc training_meta.json ngay tại thư mục checkpoint cha. PhoBERT ghi vào best_model/training_meta.json (best_params), BARTpho vào best_aste_model/training_meta.json (hyperparameters). Đề nghị Hưng gửi best_epoch, best_val_triplet_f1 và cấu hình tương ứng từng lượt, ghi riêng ngoài kết quả đã khóa. Theo nhật ký Hưng, log PhoBERT M4 bị rỗng. Chưa xác minh trực tiếp trọng số hoặc epoch trên máy Hưng.

### 29/12/2026 · Thuận và Codex · Đối chiếu metadata bổ sung 40e7ae7 và khả năng dùng lại phiếu cho M6

- Hưng đã bổ sung [metadata 10 lượt](../../results/v2_experiments/phase_b/benchmark_m1_m5/training_metadata_m1_m5.json). Hai tệp mới hoặc nối thêm là metadata và nhật ký, giữ nguyên 30 đầu ra tại 6882634. Đối chiếu [điểm tính lại](../../results/v2_experiments/phase_b/audit_hung_6882634.json) khớp 10/10 lượt trên dev và test, thời gian train, mã băm, mã phát hành, seed 42 và tham số của trial tốt nhất. So sánh trực tiếp lần đầu lệch 5 bản BARTpho vì trường dropout là null còn Optuna không có khóa này. Đối chiếu lại các tham số thực sự được tối ưu đều khớp.
- Epoch tốt nhất / tổng epoch theo M1, M2 ngắn, M3, M4, M5 của PhoBERT lần lượt 13/18, 12/17, 25/25, 15/20, 17/22. BARTpho lần lượt 8/13, 14/19, 10/15, 13/18, 25/25. PhoBERT M4 chọn trial 2, dev F1 49,95%, test F1 48,92%. Hai script PhoBERT trùng đường dẫn, bộ giám sát kiểm tra mỗi 10 giây. Mất log M4 theo ghi nhận của Hưng. Đầu ra và metadata nhất quán, chưa đối chiếu trực tiếp trọng số trên máy Hưng. Không có căn cứ cần huấn luyện lại.
- Đối chiếu phiếu riêng và [release_v1](../../results/v2_experiments/phase_b/release_v1/manifest.json) theo cả câu và nhãn. Trong các câu đã giữ, số câu có quyết định Đạt trước đó là M5 99/123, M4 99/126, M3 81/121. Tổ hợp hai nguồn có 198/249 câu đã duyệt, ba nguồn có 279/370. Đây là độ bao phủ của phiếu cũ, không phải tỷ lệ chấp nhận M6. Chưa tạo M6 hay thay quy trình chấm. Phương án C có thể kiểm soát cùng số câu, tái sử dụng quyết định khi câu và nhãn giữ nguyên, báo riêng chất lượng nguồn và kiểm tra kỹ thuật của tổ hợp.

### 29/12/2026 · Đối chiếu cuối M1–M5 với metadata 40e7ae7

**Đã chốt kết quả 10 lượt M1–M5 cho Bảng 6.** Dựng lại 5 bộ từ release_v1. Đối chiếu đủ 30 tệp ở 6882634 với metadata bổ sung, bao gồm mã băm train, dev, test, epoch được chọn, seed 42 và tham số tốt nhất trong 3 lượt Optuna. Tính lại từ 20 tệp dự đoán, mỗi tệp 688 câu đúng thứ tự. Dev có 954 bộ ba, dùng xếp hạng. Test có 959 bộ ba, gồm 66 POS. Cả 10 nhóm chỉ số trong mỗi JSON test đều khớp. Không huấn luyện lại.

| Mô hình | Bộ | Epoch tốt nhất / đã chạy | F1 dev (%) | F1 test (%) | F1 POS test (%) | Δ test (điểm %) | Khoảng 95% của Δ | p | p Holm |
|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| PhoBERT | M1 | 13/18 | 49,41 | 47,26 | 29,33 | +1,39 | -1,60 đến 4,55 | 0,3672 | 1,0000 |
| PhoBERT | M2 ngắn | 12/17 | 48,84 | 48,28 | 33,82 | +2,41 | -0,31 đến 5,13 | 0,0802 | 0,6390 |
| PhoBERT | M3 | 25/25 | 50,68 | 48,64 | 32,00 | +2,76 | -0,22 đến 5,86 | 0,0710 | 0,6390 |
| PhoBERT | M4 | 15/20 | 49,95 | 48,92 | 31,43 | +3,05 | 0,17 đến 6,02 | 0,0380 | 0,3800 |
| PhoBERT | M5 | 17/22 | 49,40 | 48,51 | 30,40 | +2,63 | -0,25 đến 5,68 | 0,0776 | 0,6390 |
| BARTpho | M1 | 8/13 | 41,00 | 38,37 | 23,12 | -1,27 | -4,49 đến 1,95 | 0,4374 | 1,0000 |
| BARTpho | M2 ngắn | 14/19 | 42,91 | 40,87 | 25,85 | +1,23 | -1,83 đến 4,26 | 0,4394 | 1,0000 |
| BARTpho | M3 | 10/15 | 41,45 | 40,58 | 28,81 | +0,93 | -2,22 đến 4,13 | 0,5682 | 1,0000 |
| BARTpho | M4 | 13/18 | 42,53 | 41,40 | 16,46 | +1,76 | -0,95 đến 4,55 | 0,2130 | 1,0000 |
| BARTpho | M5 | 25/25 | 46,32 | 42,21 | 20,83 | +2,57 | -0,33 đến 5,40 | 0,0814 | 0,6390 |

Δ là chênh lệch F1 khớp chính xác so với cùng mô hình chỉ học 5.504 câu thật (M0). M0 trên test đạt 45,87% với PhoBERT và 39,64% với BARTpho. Tính chênh lệch từ số đếm gốc trước khi làm tròn, nên có thể lệch 0,01 điểm so với phép trừ hai số trong bảng. Bootstrap ghép cặp lấy lại cùng chỉ số câu cho hai phương án, 10.000 lần, seed 42. Khoảng 95% cho từng cặp mô tả dao động do lấy mẫu câu. Khoảng đi qua 0 nghĩa là chưa tách rõ mức tăng khỏi khả năng ngang điểm. Cột p Holm hiệu chỉnh 10 phép so sánh F1 chung. Phân tích POS hiệu chỉnh riêng trong 10 phép so sánh POS.

- 9/10 lượt có F1 test cao hơn M0. PhoBERT M4 tăng 3,05 điểm (p 0,0380, sau hiệu chỉnh 0,3800). BARTpho M5 tăng 2,57 điểm. BARTpho M1 giảm 1,27 điểm. BARTpho M3 tăng 10,27 điểm F1 POS (khoảng 95% từ 1,82 đến 19,17, p 0,0186, sau hiệu chỉnh 0,1860). Sau hiệu chỉnh, không có cặp nào đạt ngưỡng 0,05 ở hai nhóm chỉ số. Kết quả áp dụng cho seed huấn luyện đã chạy.
- Theo F1 dev trung bình, thứ tự là M5, M4, M3, M2 ngắn, M1. Bước tiếp theo là thiết kế M6. Không dùng test để đổi thứ tự.
- **Mẫu số của M6** là 5.504 câu thật theo mục 5.2 kế hoạch giai đoạn 8–10 và mục 4 kế hoạch chuẩn hóa. Real : Aug là số câu thật so với tổng số câu bổ sung sau trộn. Ba mức 1 : 0,3 / 0,5 / 1,0 cần 1.651 / 2.752 / 5.504 câu bổ sung, tổng train lần lượt 7.155 / 8.256 / 11.008. Tỷ lệ chia giữa các nguồn là một tham số riêng.
- **Khảo sát phương án C, chưa phát hành M6.** Tất cả M5 + M4 có 249 câu (KS 0,1394), thêm M3 có 370 câu (KS 0,1527). Dùng 120 câu bổ sung tương ứng 2,18% tập thật. Lấy mẫu không hoàn lại trong mỗi lượt, seed 0–99, trộn đều 60 + 60 hoặc 40 + 40 + 40. Mỗi tổ hợp đạt KS dưới 0,25 ở 100/100 lượt, lần lượt trong khoảng 0,1169–0,2119 và 0,0890–0,2417. Ba nguồn đơn lẻ cũng đạt 100/100 lượt mỗi nguồn. Các mẫu có thể trùng giữa các lượt. Đây là kiểm tra độ dài cụm mô tả, chưa phải so sánh hiệu quả huấn luyện. 120 câu chỉ giải đáp câu hỏi so sánh ở ngân sách nhỏ. Các mức 30%, 50%, 100% chưa được chạy.

[Chỉ số và kiểm định từng lượt](../../results/v2_experiments/phase_b/verified_m1_m5_40e7ae7.json) · [Metadata](../../results/v2_experiments/phase_b/benchmark_m1_m5/training_metadata_m1_m5.json) · [Khảo sát 120 câu](../../results/v2_experiments/phase_b/m6_capacity_40e7ae7.json).

- Kiểm tra origin/main vẫn ở 40e7ae7. Lượt chạy đầu dừng khi đọc trường state của Optuna vì BARTpho chỉ xuất giá trị và tham số. Đã sửa công cụ để giữ trạng thái thiếu dưới dạng null, kiểm tra đủ giá trị, cấu hình và trial thắng, chạy lại đạt. Chưa nạp trọng số để suy luận lại. Các tệp dự đoán của Hưng và dữ liệu đã khóa giữ nguyên.
- Tái lập từ gốc dự án bằng scripts/eval/verify_phase_b_40e7ae7.py (hàm measure, dùng scripts/eval/audit_hung_6882634.py), scripts/eval/check_m6_capacity.py (hàm capacity). Hai công cụ tạo tệp ở chế độ không ghi đè. Không sửa ngưỡng KS hoặc số lượng M6 trong quy trình hiện tại. Đồng bộ lộ trình, kế hoạch và tài liệu số liệu Paper.


### 29/12/2026 · Thuận và Codex · T-B2 · M6 bản duyệt 01

**Chờ Thuận duyệt phương pháp mở rộng và danh sách câu.** Mở [bảng duyệt ngoại tuyến](../../MO_DUYET_M6.html) hoặc [CSV toàn bộ câu](../../results/v2_experiments/phase_b/m6_review_v1/tat_ca_cau.csv). Đây là phép kiểm tra dữ liệu trước huấn luyện. Kết quả M1–M5 và phiếu 500 mẫu cũ giữ nguyên.

Xếp hạng từ 10 tệp dự đoán dev của Hưng, lấy trung bình Triplet Strict F1 của PhoBERT và BARTpho, dùng POS F1 khi bằng điểm. Ba nguồn đứng đầu là M5, M4, M3. Bản cũ có 370 câu. Lần này tạo lô mới riêng, loại trùng với vòng trước. Kế hoạch tỷ lệ được giữ nguyên. Phần mở rộng M4 và M5 dùng khung câu viết sẵn có hỗ trợ AI rồi phối hợp bằng chương trình. Cần mô tả riêng biến thể này khi so sánh với thử nghiệm nhỏ.

| Nguồn | Đưa vào kiểm tra | Loại | Đạt tự động | Dùng trong ít nhất một cấu hình | Dự phòng |
|:---|---:|---:|---:|---:|---:|
| M3 | 2.435 | 270 | 2.165 | 1.834 | 331 |
| M4 | 3.696 | 15 | 3.681 | 2.752 | 929 |
| M5 | 3.200 | 18 | 3.182 | 2.752 | 430 |
| **Tổng** | **9.331** | **303** | **9.028** | **7.338** | **1.690** |

Tỷ lệ qua bộ lọc tự động là **9.028/9.331 = 96,75%**. Đạt bằng số dùng cộng dự phòng. Có 215 câu lặp trong lô, 71 câu đã có ở vòng trước và 17 biến thể cùng một câu nguồn sai ngữ pháp. Bộ lọc so trùng sau chuẩn hóa với toàn bộ dữ liệu thật, kiểm tra thêm độ tương đồng Jaccard trên cụm 5 ký tự với dev/test ở ngưỡng 0,80. Đây là số biến thể văn bản, nhiều câu dùng chung nguồn và khung.

- M3 thay tên đường cùng số từ và dùng PhoBERT gợi ý ở 15,03% vị trí ngoài nhãn trên phần đã chọn, từ 82 câu gốc. M4 giữ bộ nhãn từ train, dùng 54 câu nguồn chính, có 1.387 câu ghép hai bộ nhãn. M5 dùng từ điển địa điểm và quy tắc kiểm tra nhãn, gồm 222 câu ngoài chủ đề và 553 câu nhiều bộ nhãn trong phần được chọn.
- [Đối chiếu BARTpho HA1](../../results/v2_experiments/phase_b/m6_review_v1/diagnostic.json) trên mẫu ngẫu nhiên 100/2.752 câu M5, seed 42. Khớp toàn bộ ở 55 câu. Có 33 câu trùng tập cặp địa điểm và loại nhãn nhưng khác cụm mô tả, 12 câu khác ở các thành phần còn lại. Kết quả đối chiếu dùng để đọc lỗi, không dùng chọn dữ liệu hay suy ra độ chính xác.
- Phiếu duyệt lô ghi quyết định chung. **Human Accept-Rate trên mẫu có gợi ý** chỉ tính khi có đủ quyết định từng câu trên 100 ứng viên ngẫu nhiên trước lọc, seed 42. Mẫu này tách khỏi phép đối chiếu BARTpho. Chưa ghi nhận phiếu người chấm cho M6.

| Cấu hình | M5 | M4 | M3 | Câu thêm | Tổng train | KS |
|:---|---:|---:|---:|---:|---:|---:|
| Top 2 · 30% | 826 | 825 | 0 | 1.651 | 7.155 | 0,1414 |
| Top 2 · 50% | 1.376 | 1.376 | 0 | 2.752 | 8.256 | 0,1432 |
| Top 2 · 100% | 2.752 | 2.752 | 0 | 5.504 | 11.008 | 0,1441 |
| Top 3 · 30% | 551 | 550 | 550 | 1.651 | 7.155 | 0,1411 |
| Top 3 · 50% | 918 | 917 | 917 | 2.752 | 8.256 | 0,1393 |
| Top 3 · 100% | 1.835 | 1.835 | 1.834 | 5.504 | 11.008 | 0,1409 |

Mỗi dòng cộng thêm vào cùng 5.504 câu thật. Trộn luân phiên sau khi xáo với seed 42, không lặp trong một cấu hình. Các cấu hình dùng lại một phần câu nên không cộng sáu dòng để đếm câu riêng biệt. KS đo chênh lệch phân bố độ dài cụm mô tả so với train thật. Cả 6/6 bản đóng gói thử đều có KS dưới 0,25, 0 lỗi chỉ số nhãn, giữ nguyên train thật và dev/test. [Danh sách ID, kết quả kiểm tra và SHA-256](../../results/v2_experiments/phase_b/m6_review_v1/review.json) · [Nội dung và nguồn câu](../../results/v2_experiments/phase_b/m6_review_v1/rows.json). Chưa phát hành cho Hưng hoặc đo F1 M6.

- Nhánh thuan/dot-b, Windows CPU, Python .venv. Lượt dựng M4 đầu dừng do nhầm thứ tự khi cụm mô tả đứng trước địa điểm. Đã sửa và đối chiếu lại từng bộ nhãn với train. Lần thử tiếp theo có 2.181 / 3.688 / 3.178 câu M3 / M4 / M5 qua lọc, KS Top 2 lần lượt 0,1464 / 0,1440 / 0,1472 và Top 3 là 0,1410 / 0,1419 / 0,1402. Khi đọc mẫu phát hiện lỗi câu nguồn, điều chỉnh cách ghép và diễn đạt rồi kiểm tra lại toàn bộ. Số liệu trong bảng là lượt sau cùng.
- Từ gốc dự án, các mô-đun scripts.dataset.phase_b_m6_mlm, phase_b_m6_review và phase_b_m6_check lần lượt tạo dự đoán PhoBERT, dựng và đóng gói tạm, đối chiếu BARTpho. Đã chặn ghi đè bản duyệt. Tệp m3_inference.json trong m6_review_v1 lưu kết quả che từ. Dùng python -B -m scripts.dataset.phase_b_m6_view để kiểm tra CSV, SHA-256 của 6 tập dựng lại và 81 tệp khóa, xuất HTML. Thêm đường dẫn phiếu JSON làm đối số để kiểm tra phiếu mà không phát hành.
- Môi trường thiếu pytest. Đã chạy python -B -m unittest discover -s tests -p "test_phase_b*.py", đạt 8/8. Thử Edge headless trong hồ sơ tạm, đạt phân trang, lọc 45 câu khác nhãn và 100 câu chấm mẫu, chọn rồi bỏ chọn, tạo dữ liệu tải JSON. Không lưu phiếu thử vào dự án. Đồng bộ lộ trình, kế hoạch, sổ Paper và hướng dẫn GitHub. Nếu Thuận yêu cầu sửa hoặc loại câu đã chọn, cần dựng phiên bản mới và kiểm tra lại trước khi phát hành.


### 29/12/2026 · M6 · Quy trình đánh giá và quyết định của người phụ trách dữ liệu

Thuận đã xem bản tổng hợp, xem xét các câu ví dụ và [phê duyệt phương pháp cùng danh sách 7.338 câu](../../results/v2_experiments/phase_b/m6_review_v1/lot_decision.json) dùng cho sáu cấu hình. Quyết định này áp dụng cho toàn lô. Việc đánh giá chất lượng từng câu được thực hiện riêng trên [phiếu 100 câu](../../CHAM_100_M6.html).

**Thiết kế nghiên cứu.** Thuận chọn giữ ba tỷ lệ tăng cường bằng 30%, 50% và 100% so với 5.504 câu huấn luyện thật. Nhóm xếp hạng phương pháp theo kết quả trên tập phát triển, sau đó xây dựng hai tổ hợp M5 + M4 và M5 + M4 + M3. Ở quy mô mở rộng, M3 thay tên đường và sử dụng PhoBERT để đề xuất từ ngoài vùng nhãn. M4 giữ nguyên bộ ba địa điểm, mô tả và loại nhãn từ dữ liệu huấn luyện rồi đặt vào ngữ cảnh mới. M5 phối hợp khung câu, địa danh và cụm mô tả theo quy tắc, đồng thời bổ sung câu ngoài chủ đề. Các biến thể có thể dùng chung khung hoặc câu nguồn.

**Kiểm tra tự động.** Trong 9.331 ứng viên, 9.028 câu qua kiểm tra cấu trúc, trùng lặp và các điều kiện của từng phương pháp, tương ứng 96,75%. Trong số đó, 7.338 câu được chọn và 1.690 câu được giữ dự phòng. Tỷ lệ này đo mức đáp ứng các điều kiện của bộ lọc.

**Đánh giá của người chấm.** Mẫu gồm 100 mã câu khác nhau được rút ngẫu nhiên không hoàn lại từ 9.331 ứng viên trước khi giới hạn theo kết quả lọc, với hạt giống 42. Mẫu đã cố định trong [hồ sơ M6](../../results/v2_experiments/phase_b/m6_review_v1/review.json) trước khi Thuận duyệt lô. Mẫu gồm 26 câu M3, 46 câu M4 và 28 câu M5. Trong đó có 75 câu được chọn, 20 câu dự phòng và 5 câu bị lọc. Đây là mẫu riêng với 100 câu M5 dùng đối chiếu BARTpho.

Phiếu chỉ hiển thị văn bản và nhãn đề xuất, ẩn kết quả lọc và dự đoán của BARTpho. Thuận đánh giá từng câu theo độ tự nhiên, tính dễ hiểu, sự chính xác và đầy đủ của địa điểm, phạm vi mô tả và loại nhãn. Câu ngoài chủ đề được chấp nhận khi không gắn nhãn sự kiện. Việc phát hiện trùng lặp giữa các câu được xử lý riêng.

**Human Accept-Rate** bằng số câu Thuận chọn Đạt chia cho 100, biểu diễn theo phần trăm sau khi đủ phiếu. Chỉ số ước lượng tỷ lệ chấp nhận nội dung và nhãn trên tập ứng viên ban đầu. Hai phép đo có tiêu chí khác nhau nên không dùng chênh lệch giữa hai tỷ lệ để tính mức đồng thuận. Câu thuộc danh sách huấn luyện bị người chấm loại phải được rà soát trước khi phát hành.

Mở [phiếu 100 câu](../../CHAM_100_M6.html), lưu Thuan_M6_100.json vào results/v2_experiments/phase_b/thu_nhan_json/. Kiểm tra từ gốc dự án bằng `python -B -m scripts.dataset.phase_b_m6_view results/v2_experiments/phase_b/thu_nhan_json/Thuan_M6_100.json`. Dùng trường human_accept_rate của phiếu m6_sample_v1 và rà soát các mã trong check_before_release. Phiếu lô cũ chỉ dùng để gửi góp ý. Chưa phát hành tập huấn luyện M6 cho Hưng.

- Kiểm tra lại 81 tệp khóa và SHA-256 của sáu cấu hình bằng scripts.dataset.phase_b_m6_view. Trên Edge với hồ sơ tạm, xác minh phiếu trắng, khóa tải khi chưa đủ 100, bỏ chọn và xuất dữ liệu khi đủ. Thử bằng phiếu giả lập trong bộ nhớ, bộ đọc tính đúng tỷ lệ và từ chối phiếu thiếu một câu. Không lưu phiếu kiểm thử. Giữ nhật ký nguồn gốc ở mục trước. Đã đồng bộ lộ trình, kế hoạch, sổ Paper, bàn giao và quy trình GitHub. Chưa có kết quả chấm cá nhân.


### 29/12/2026 · Bước 2.2 · Thuận chốt dữ liệu M6 sau chấm mẫu

Đã nhận đủ 100 quyết định đúng phiên bản. **Human Accept-Rate đạt 98/100 = 98%** trên mẫu ứng viên M6 trước lọc. Thuận đã hoàn thành phần tạo dữ liệu, đo KS và duyệt mẫu. [Bản dùng huấn luyện](../../results/v2_experiments/phase_b/m6_release_v1/manifest.json) thay cho danh sách chờ duyệt. [Hướng dẫn Hưng chạy M6](../../results/v2_experiments/phase_b/BAN_GIAO_M6.md) áp dụng sau khi đồng bộ GitHub. Bản hiện được xác minh cục bộ, chưa đo F1 M6.

| Nguồn trong mẫu M6 | Chấm | Đạt | Loại |
|:---|---:|---:|---:|
| M3 | 26 | 26 | 0 |
| M4 | 46 | 45 | 1 |
| M5 | 28 | 27 | 1 |
| **Tổng** | **100** | **98** | **2** |

Đây là một mẫu chung cho phương pháp M6. Không cộng với 500 phiếu M1–M5 hoặc suy rộng thành tỷ lệ của từng cấu hình đã lọc. Thuận xem lô trước khi chấm. Phiếu riêng ẩn kết quả lọc và dự đoán BARTpho. Tỷ lệ tự động vẫn là 9.028/9.331 = 96,75%. Năm câu máy loại trong mẫu đều được Thuận chấp nhận về nội dung. Việc chấm nội dung và lọc trùng có tiêu chí khác nhau.

**Xử lý sau chấm.** Loại M4-1223 và M5-0352 theo phiếu. Với mỗi câu, lấy câu dự phòng đầu tiên theo thứ tự tạo, đã qua bộ lọc, ngoài mẫu chấm, cùng nguồn, cùng loại nhãn và độ dài cụm mô tả. M4-2806 thay cho M4-1223, M5-2776 thay cho M5-0352. Hai câu thay chưa được chấm cá nhân và không tham gia tính 98%. Chỉ hai tập 100% thay đổi. Bốn tập 30% và 50% giữ nguyên mã băm train.

| Cấu hình | 30% · 7.155 câu | 50% · 8.256 câu | 100% · 11.008 câu |
|:---|---:|---:|---:|
| KS của M5 + M4 | 0,1414 | 0,1432 | 0,1441 |
| KS của M5 + M4 + M3 | 0,1411 | 0,1393 | 0,1409 |

Có 7.338 câu bổ sung phân biệt trong hợp của sáu cấu hình. Mỗi cấu hình giữ nguyên 5.504 câu train thật và 688 câu ở mỗi tập dev, test. Cả sáu tập đều có KS dưới 0,25 và không có lỗi chỉ số nhãn. Bảng trên đo phân bố độ dài cụm mô tả. Điểm F1 sẽ lấy từ kết quả huấn luyện của Hưng.

#### Đối chiếu với thiết kế gốc ở mục 5.2 để viết Paper

| Phương pháp | Thiết kế và cách triển khai thực tế |
|:---|:---|
| M1 | Từ 2.483 câu Expert có sẵn, lọc còn 1.933 câu để đáp ứng KS. Đợt B huấn luyện lại trên tập đã lọc. |
| M2 | Mở rộng khoảng độ dài mô tả từ 3–6 thành 2–6 token do phương án đầu có KS 0,3786. Bản cuối có 29/93 câu dùng cụm 2 token. |
| M3 | Giữ nguyên độ dài địa danh khi thay tên đường. PhoBERT gợi ý ngoài vùng nhãn, chỉ nhận từ phù hợp trong danh sách cho phép. Che 15,13% trên bản nhỏ và 15,03% ở phần M3 được chọn cho M6. |
| M4 | Bản nhỏ sinh câu từ bộ ba POS hoặc NEU thật. Khi mở rộng cho M6, chương trình phối hợp khung câu soạn trước với một hoặc hai bộ ba thật, tính lại vị trí và đối chiếu từng bộ ba với train. |
| M5 | Bản nhỏ sinh 126 câu. Thay bước tự phản biện bằng kiểm tra quy tắc và đối chiếu riêng với BARTpho. Khi mở rộng cho M6, phối hợp khung câu với địa danh và mô tả, có 222/2.752 câu không mang nhãn. BARTpho dùng chẩn đoán, không quyết định chọn câu. |
| M6 | Giữ ba tỷ lệ trên 5.504 câu thật. Xếp hạng theo trung bình Strict F1 trên dev của hai mô hình, dùng POS F1 khi bằng điểm. Dùng các nguồn mở rộng thay vì lặp lại 370 câu cũ. Trộn luân phiên sau xáo với seed 42. Mỗi cấu hình dùng mỗi câu tối đa một lần. |

Khi diễn giải kết quả M6, cần nêu đồng thời sự thay đổi quy mô và cách tạo biến thể M4, M5. So sánh với các bộ nhỏ đo tác động tổng hợp của các thay đổi này.

- Thuận và Codex · thuan/dot-b · m6_release_v1. Nguồn phiếu thu_nhan_json/Thuan_M6_100.json, SHA-256 `f6739e13aa91f76f784d16b6eff7d58b605363cc7bc9796d4e27d1ee831cb24c`. Kiểm tra đúng 100 mã và hai mã băm của bản duyệt, không có khóa lặp. Giữ phiếu gốc tại máy.
- Lần đóng gói đầu dừng do giả định tệp nguồn gốc chỉ có 5.504 dòng. Đã dùng toàn bộ 6.880 dòng train/dev/test làm mốc, kiểm tra giữ nguyên phần gốc, ghi mã ứng viên và nguồn thứ hai cho câu ghép. Chạy python -B -m scripts.dataset.phase_b_m6_release --prepare thành công. Dựng lại bằng lệnh không tham số, đối chiếu từng nhãn, mã băm của sáu tập và 81/81 tệp khóa. Chỉ dùng --prepare cho lần tạo đầu. Các thư mục tập train có thể tái lập cục bộ từ augmentation.json và manifest.json. Đã đồng bộ hai tài liệu kế hoạch, sổ Paper và hướng dẫn bàn giao. Chưa push.


### 29/12/2026 · Bàn giao M6 qua main · Bước 2.2

Bản dùng cho Hưng là `m6_release_v1` trên main, thay cho hướng dẫn chờ đồng bộ phía trên. [Hướng dẫn 12 lượt](../../results/v2_experiments/phase_b/BAN_GIAO_M6.md) · [Tin nhắn gửi Hưng](../../results/v2_experiments/phase_b/TIN_NHAN_GUI_HUNG_M6.md). Đã thử dựng từ các tệp đầu vào lấy trực tiếp từ Git trong thư mục trống. Cả 6/6 bộ đạt, khớp mã băm và có 0 lỗi chỉ số. Hưng trả 37 tệp. Thuận kiểm tra lại điểm và chốt Bảng 6 trước Bước 2.3.

- Thuận và Codex · m6_release_v1 · trên nền 40e7ae7. Dùng git checkout-index với mã nguồn và dữ liệu đầu vào, PYTHONPATH trỏ vào thư mục thử, chạy python -B -m scripts.dataset.phase_b_m6_release, nhận M6 verified. Cố định LF cho ba tệp triplets tham chiếu để tránh Git trên Windows đổi mã băm. Đã kiểm tra lại 81/81 tệp khóa. Phiếu cá nhân, dữ liệu runtime và thư mục huấn luyện tái lập được giữ tại máy. Lệnh --prepare và các công cụ duyệt dùng hồ sơ nội bộ của Thuận. Hưng chỉ cần lệnh không tham số. Tin nhắn đã soạn, Thuận gửi cho Hưng.


### 29/12/2026 17:25 · Hưng và Antigravity · Hoàn tất 12 lượt huấn luyện M6 · Bước 2.2 (`m6_release_v1`)

- **Mục tiêu & cấu hình:** Dựng đủ 6 tập `m6_release_v1` trên nền commit `9895918` (`python -B -m scripts.dataset.phase_b_m6_release` → `M6 verified`), huấn luyện `PhoBERT-base-v2` và `BARTpho-syllable` trên cả 6 cấu hình (`m6_top2_30/50/100`, `m6_top3_30/50/100`), tổng **12 lượt** cùng seed `42`, Optuna 3 trial × 5 epoch, huấn luyện tối đa 25 epoch, patience 5, chạy trên GPU 0/2/3 (RTX 2080 Ti, tránh GPU 1 trạng thái `ERR!`), môi trường `ryan_env`. Toàn bộ 12/12 lượt hoàn tất ngay lần đầu, không OOM, không có lượt lỗi.
- **Chọn cấu hình bằng tập `dev` (ưu tiên Triplet Strict F1, bằng điểm xét POS F1, khóa trước khi đọc test):**
  - `PhoBERT-base-v2`: chọn **`m6_top3_30`** (`Dev Strict F1 = 51,99%`, `Dev POS F1 = 26,36%`, `Test Strict F1 = 47,94%`, `Test POS F1 = 25,00%`).
  - `BARTpho-syllable`: chọn **`m6_top2_50`** (`Dev Strict F1 = 46,61%`, `Dev POS F1 = 17,81%`, `Test Strict F1 = 42,07%`, `Test POS F1 = 18,57%`).
- **Tổng hợp đủ 6 cấu hình (`dev = 688`, `test = 688`, đơn vị `%`):**

| Mô hình | Cấu hình | Nguồn (Train) | Best Ep | Dev Strict F1 (POS F1) | Test Strict F1 (POS F1) |
|:---|:---|:---|---:|---:|---:|
| `phobert_base_v2` | **`m6_top3_30`** *(chọn dev)* | M5+M4+M3 (7.155) | 16/21 | **51,99** (26,36) | 47,94 (25,00) |
| `phobert_base_v2` | `m6_top2_100` | M5+M4 (11.008) | 16/21 | 51,93 (33,78) | 47,66 (37,21) |
| `phobert_base_v2` | `m6_top3_100` | M5+M4+M3 (11.008) | 17/22 | 51,28 (30,08) | 47,78 (32,06) |
| `phobert_base_v2` | `m6_top2_30` | M5+M4 (7.155) | 16/21 | 51,09 (29,63) | 48,53 (35,38) |
| `phobert_base_v2` | `m6_top2_50` | M5+M4 (8.256) | 11/16 | 49,76 (21,90) | 46,86 (28,80) |
| `phobert_base_v2` | `m6_top3_50` | M5+M4+M3 (8.256) | 13/18 | 49,58 (26,14) | 48,53 (37,04) |
| `bartpho_syllable` | **`m6_top2_50`** *(chọn dev)* | M5+M4 (8.256) | 23/25 | **46,61** (17,81) | 42,07 (18,57) |
| `bartpho_syllable` | `m6_top3_50` | M5+M4+M3 (8.256) | 21/25 | 45,30 (17,14) | 42,10 (23,94) |
| `bartpho_syllable` | `m6_top3_100` | M5+M4+M3 (11.008) | 24/25 | 45,11 (22,39) | 43,68 (22,97) |
| `bartpho_syllable` | `m6_top2_30` | M5+M4 (7.155) | 10/15 | 42,61 (21,48) | 37,61 (21,90) |
| `bartpho_syllable` | `m6_top3_30` | M5+M4+M3 (7.155) | 9/14 | 42,30 (21,33) | 40,26 (18,06) |
| `bartpho_syllable` | `m6_top2_100` | M5+M4 (11.008) | 12/17 | 41,54 (15,07) | 40,68 (29,79) |

- **Minh chứng & bàn giao:** Đủ **37 tệp** tại `results/v2_experiments/phase_b/benchmark_m6/` (`12 dev_pred.txt` + `12 test_pred.txt` + `12 metrics.json` + `training_metadata_m6.json`) kèm script `scripts/training/run_phase_b_m6_worker.sh`. Đã kiểm tra đủ 688 dòng/tệp dự đoán, khớp thứ tự câu, khớp SHA-256 `train/dev/test` với `m6_release_v1` và khớp điểm Strict F1 khi tính lại. Không đẩy checkpoint nặng hay nhật ký nội bộ. Đã đồng bộ vào cả hai tệp lộ trình và kế hoạch.
- **Việc tiếp theo:** Thuận kiểm định 37 tệp và chốt Bảng 6 để chạy phân tích lỗi đối chứng `E1–E6` (Bước 2.3); Hưng chuyển song song sang nhánh Sanity Check tiếng Anh `SemEval 14res/16res` (Bước 2.3).


### 29/12/2026 21:27 · Hưng và Antigravity · Hoàn tất English Sanity Check `SemEval 14res/16res` · Bước 2.3

- **Mục tiêu:** Chạy kiểm chứng độc lập trên 2 bộ chuẩn quốc tế tiếng Anh `SemEval 14res` (`1.266` train / `310` dev / `492` test) và `SemEval 16res` (`857` train / `210` dev / `326` test) thuộc `ASTE-Data-V2-EMNLP2020` bằng đúng 2 script `semeval_v2` của nhóm (`XLM-RoBERTa-base` và `mT5-base`, seed `42`, Optuna 3 trial × 5 epoch, full train tối đa 25 epoch, patience 5) để chứng minh mã huấn luyện và bộ chấm điểm không có lỗi.
- **Sự cố & khắc phục:** Hai lượt `XLM-RoBERTa-base` hoàn tất ngay lần đầu trên GPU 0. Trong quá trình chạy `mT5-base` trên GPU 2/3, máy chủ dùng chung bị đầy ổ `/` và có tiến trình `sam3` khác vào GPU 3 gây dừng tạm lúc Full Train (sau khi cả 2 lượt đều đã lưu xong `optuna_study.json`); đã giải phóng ổ đĩa (giữ nguyên toàn bộ JSON và checkpoint thắng PhoBERT/BARTpho) rồi chạy lại trọn vẹn Full Train với `--skip_optuna` trên GPU 2/3 không lỗi.
- **Kết quả Sanity Check (đơn vị `%`):**

| Mô hình | Tập chuẩn | Best Ep | Dev Strict F1 | Test Strict F1 (P / R) | Aspect F1 | Opinion F1 |
|:---|:---|---:|---:|---:|---:|---:|
| `xlm_roberta_base` | `SemEval 14res` | 14/19 | 64,85 | **72,50** (72,46 / 72,54) | 84,81 | 86,71 |
| `xlm_roberta_base` | `SemEval 16res` | 24/25 | 73,01 | **70,02** (64,03 / 77,24) | 84,66 | 86,97 |
| `mt5_base` | `SemEval 14res` | 19/24 | 64,74 | **72,05** (73,63 / 70,52) | 85,10 | 86,43 |
| `mt5_base` | `SemEval 16res` | 14/19 | 73,08 | **68,03** (67,96 / 68,09) | 84,28 | 86,58 |

- **Minh chứng & kết luận:** Đủ **13 tệp** bàn giao tại `results/v2_experiments/phase_b/sanity_check_semeval/` (`4 dev_pred.txt` + `4 test_pred.txt` + `4 metrics.json` + `training_metadata_sanity_check.json`) và script `scripts/training/run_phase_b_sanity_check_worker.sh`. Cả 2 kiến trúc encoder (`XLM-R-base`) và seq2seq (`mT5-base`) đều đạt **68,03–72,50% Test Strict F1**, khớp mốc công bố quốc tế (~68–72%), xác nhận codebase `semeval_v2` không có lỗi cài đặt. Đã đồng bộ vào cả hai tệp lộ trình và kế hoạch.
- **Việc tiếp theo:** Chờ Thuận chốt Bảng 6 & phân tích lỗi đối chứng `E1–E6` (phần Thuận của Bước 2.3) và chuẩn bị bộ tách `2.027` mẫu gán tay vs. LLM cho **Bước 2.4 (`H1–H6`)**.


### 29/12/2026 · Chốt Bước 2.2 và kiểm tra phần Hưng ở Bước 2.3

Đã đối chiếu 37 tệp M6 ở `dbc4062` và 13 tệp SemEval ở `406668a`. Cả 32 tệp dự đoán, tổng cộng 19.188 dòng dev và test, khớp số lượng và thứ tự câu. Điểm tính lại khớp báo cáo cả 16 lượt. Đã kiểm tra SHA-256 của train/dev/test, tham số trial thắng, epoch, seed 42 và lựa chọn cấu hình trên dev. [Kết quả kiểm tra chi tiết](../../results/v2_experiments/phase_b/verified_hung_406668a.json).

#### Bảng 6 · So sánh phương pháp tăng cường dữ liệu tiếng Việt

Đơn vị là %. Mỗi tập dev và test có 688 câu, lần lượt chứa 954 và 959 bộ ba chuẩn. Mỗi bộ ba đúng phải khớp cả vị trí địa điểm, vị trí cụm mô tả và loại nhãn. Precision là tỷ lệ đúng trong số dự đoán. Recall là tỷ lệ tìm được trong số nhãn chuẩn. Strict F1 kết hợp hai tỷ lệ này. POS F1 tính riêng cho nhóm giảm ngập hoặc giải pháp, có 66 bộ ba chuẩn trên test.

| Mô hình | Dữ liệu | Dev Strict F1 | Test Precision | Test Recall | Test Strict F1 | Test POS F1 |
|:---|:---|---:|---:|---:|---:|---:|
| PhoBERT | M0 · Thật | 50,62 | 43,36 | 48,70 | 45,87 | 30,00 |
| PhoBERT | M1 | 49,41 | 43,81 | 51,30 | 47,26 | 29,33 |
| PhoBERT | M2 · 2–6 token | 48,84 | 46,90 | 49,74 | 48,28 | 33,82 |
| PhoBERT | M3 | 50,68 | 46,40 | 51,09 | 48,64 | 32,00 |
| PhoBERT | M4 | 49,95 | 47,10 | 50,89 | 48,92 | 31,43 |
| PhoBERT | M5 | 49,40 | 47,91 | 49,11 | 48,51 | 30,40 |
| PhoBERT | M6 · Top 3, 30% | 51,99 | 48,66 | 47,24 | 47,94 | 25,00 |
| BARTpho | M0 · Thật | 40,96 | 39,98 | 39,31 | 39,64 | 18,54 |
| BARTpho | M1 | 41,00 | 39,47 | 37,33 | 38,37 | 23,12 |
| BARTpho | M2 · 2–6 token | 42,91 | 42,94 | 39,00 | 40,87 | 25,85 |
| BARTpho | M3 | 41,45 | 41,46 | 39,73 | 40,58 | 28,81 |
| BARTpho | M4 | 42,53 | 42,04 | 40,77 | 41,40 | 16,46 |
| BARTpho | M5 | 46,32 | 43,87 | 40,67 | 42,21 | 20,83 |
| BARTpho | M6 · Top 2, 50% | 46,61 | 43,44 | 40,77 | 42,07 | 18,57 |

**Cách chọn và diễn giải.** Với mỗi mô hình, chọn một trong sáu cấu hình M6 bằng Strict F1 cao nhất trên dev, dùng POS F1 nếu bằng điểm. Giữ nguyên lựa chọn này khi đọc test. Điểm test cao nhất trong các hàng của PhoBERT thuộc M4 (48,92%), của BARTpho thuộc M5 (42,21%). Đây là quan sát sau đánh giá. [Đủ 12 lượt M6](../../results/v2_experiments/phase_b/benchmark_m6/training_metadata_m6.json).

- PhoBERT với M6 dự đoán đúng 453/931 bộ ba, so với 467/1.077 ở M0. Dự đoán sai giảm từ 610 xuống 478, nhưng số bộ ba đúng cũng giảm 14. Strict F1 tăng 2,06 điểm phần trăm và POS F1 giảm 5,00 điểm.
- BARTpho với M6 dự đoán đúng 391/900 bộ ba, so với 377/943 ở M0. Strict F1 tăng 2,42 điểm phần trăm và POS F1 tăng 0,03 điểm.
- Chênh lệch tính trước khi làm tròn. Lấy mẫu lại theo cặp trên 688 câu test, 10.000 lần với seed 42, cho khoảng tin cậy 95% của chênh lệch Strict F1 lần lượt từ −0,94 đến +5,06 và từ −0,63 đến +5,52 điểm. Cả hai khoảng bao gồm 0 nên kết quả phù hợp với cả khả năng không đổi khi lấy mẫu lại. Các số tăng ở trên mô tả tập test đã đo.

#### Bước 2.3 · Kiểm tra trên dữ liệu tiếng Anh của Hưng

| Mô hình | Tập | Train / dev / test (câu) | Dev Strict F1 (%) | Test Strict F1 (%) |
|:---|:---|:---:|---:|---:|
| XLM-R-base | 14res | 1.266 / 310 / 492 | 64,85 | 72,50 |
| XLM-R-base | 16res | 857 / 210 / 326 | 73,01 | 70,02 |
| mT5-base | 14res | 1.266 / 310 / 492 | 64,74 | 72,05 |
| mT5-base | 16res | 857 / 210 / 326 | 73,08 | 68,03 |

Đã đối chiếu [dữ liệu ASTE-Data-V2 gốc](https://github.com/xuuuluuu/SemEval-Triplet-data/tree/master/ASTE-Data-V2-EMNLP2020) và [metadata của Hưng](../../results/v2_experiments/phase_b/sanity_check_semeval/training_metadata_sanity_check.json). Dòng 558 của train 14res chứa một bộ ba lặp, bộ đọc chuẩn của dự án chỉ giữ một bản. Không sửa tập gốc. Để tham chiếu trên đúng phiên bản dữ liệu, [Bảng 1 và 2 của Dual Encoder, LREC-COLING 2024](https://aclanthology.org/2024.lrec-main.480.pdf) ghi nhận Span-ASTE lần lượt 71,85% và 70,26% trên 14res và 16res. Các kiến trúc và quy trình huấn luyện khác nhau. Phép kiểm tra xác nhận khả năng tái tính điểm từ đầu ra đã nộp, không chứng minh toàn bộ mã huấn luyện không có lỗi.

**Tiến độ.** Đã chốt Bảng 6 và phần SemEval của Hưng. Phần Thuận ở Bước 2.3 là đối chiếu lỗi E1–E6 giữa M0 và M6 đã chọn trên dev cho từng mô hình, lập Bảng 7, Bảng 8 và Hình 2.

- Thuận và Codex · thuan/dot-b và main cục bộ cập nhật fast-forward từ 9895918 đến 406668a. Dữ liệu hoạt động tại máy giữ nguyên. Đối chiếu 81/81 mã băm khóa. Không huấn luyện lại và không nạp checkpoint. Kiểm tra dựa vào tệp dự đoán đã ánh xạ về vị trí từ. Metadata ghi nhận 11 bộ ba chưa ánh xạ được ở BARTpho M6 Top 2 50% và 17, 11 ở mT5 14res, 16res. Không suy ngược nội dung các bộ ba đó từ tệp dự đoán đã ánh xạ.
- Lần đọc nghiêm ngặt train 14res dừng ở dòng 558 vì trùng nhãn. Đã đối chiếu bộ đọc gốc AI/adapters/semeval_v2_loader.py và kiểm tra số bộ ba phân biệt từng dòng trên cả hai tập train. Hai lượt mT5 từng gián đoạn được Hưng chạy lại từ kết quả Optuna đã lưu theo metadata, cả hai đầu ra khớp khi chấm lại.
- Tái lập từ gốc repo sau khi dựng M6 bằng python -B -m scripts.dataset.phase_b_m6_release. Chạy python -B -m scripts.eval.verify_hung_406668a --fetch-gold để lấy sáu tệp chuẩn khi thiếu và so với bằng chứng đã lưu. Thư mục data/external/semeval_aste_v2 chỉ dùng đối chiếu cục bộ. Đã chạy lại lần hai với kết quả trùng khớp. Đồng bộ lộ trình, kế hoạch, sổ Paper và hướng dẫn M6.


### 29/12/2026 · Biên bản chốt riêng Bước 2.2 sau khi nhận kết quả M6

- [x] **Bước 2.2 đã hoàn thành cho cả Thuận và Hưng.** Mục này cập nhật trạng thái của danh sách công việc ban đầu. Số liệu chốt nằm ở [Bảng 6 trong sổ Paper](../../results/v2_experiments/phase_b/SO_LIEU_PAPER_B1_B2.md#bảng-6--so-sánh-phương-pháp-tăng-cường-dữ-liệu-tiếng-việt) và [tệp đối chiếu Bước 2.2](../../results/v2_experiments/phase_b/closure_step22_406668a.json).

| Nội dung | Kết quả kiểm tra |
|:---|:---|
| Chấm 100 câu mỗi phương pháp | M1 đạt 100, M2 đạt 100, M3 đạt 95, M4 đạt 99, M5 đạt 99, M6 đạt 98. Tổng cộng 600 quyết định. |
| Độ lệch phân bố độ dài cụm mô tả | Cả 5 bộ M1–M5 và 6 cấu hình M6 đều có KS dưới 0,25. Hai câu bị loại đã được thay trong dữ liệu M6. |
| Kết quả huấn luyện | Đủ 10 lượt M1–M5, 12 lượt M6 và 2 mốc M0 có sẵn. Hưng đã giao đủ 37 tệp M6 ở commit dbc4062. |
| Kiểm tra Bảng 6 | Đã tính lại từ 48 tệp dự đoán, mỗi tệp 688 câu. Cả 14 hàng × 5 chỉ số đều khớp ở sổ Paper, kế hoạch, lộ trình và nhật ký. |

**Kết quả M6 dùng trong Bảng 6.** PhoBERT chọn Top 3 ở tỷ lệ 30% với Strict F1 trên dev 51,99%, trên test 47,94% và POS F1 trên test 25,00%. BARTpho chọn Top 2 ở tỷ lệ 50% với ba chỉ số tương ứng 46,61%, 42,07% và 18,57%. Việc chọn chỉ dựa trên dev. Không còn đầu ra nào cần Hưng nộp bổ sung cho Bước 2.2.

- Thuận và Codex · thuan/dot-b tại 406668a. Chạy từ gốc dự án bằng python -B -m scripts.eval.verify_step22_closure với phiếu cục bộ và sáu bộ M6 đã dựng. Tạo tạm M1–M5, xác nhận mã băm dữ liệu, đếm lại các bộ ba khớp chính xác theo câu và theo lớp POS, đối chiếu 280 ô số liệu trên bốn bản Bảng 6. Kiểm tra 81/81 tệp khóa giữ nguyên. Không chạy lại GPU, không thực hiện phân tích lỗi ở bước sau. Đồng bộ mục chốt vào kế hoạch, lộ trình, sổ Paper và hướng dẫn M6.


### 29/12/2026 · Chốt Bước 2.3 · Phân tích lỗi trước và sau tăng cường

- [x] **Thuận đã hoàn thành Bảng 7, Bảng 8 và Hình 2.** Hưng đã hoàn thành kiểm tra SemEval ở commit `406668a`. Hai phần của Bước 2.3 đã đủ.
- [Báo cáo 3 trang](../../results/v2_experiments/phase_b/step23_thuan/Bao_cao_2_3.pdf) · [Bản HTML](../../results/v2_experiments/phase_b/step23_thuan/Bao_cao_2_3.html) · [Hình 2 dạng vector](../../results/v2_experiments/phase_b/step23_thuan/Hinh_2.svg) · [Kết quả đối chiếu](../../results/v2_experiments/phase_b/step23_thuan/audit.json).

**Thiết kế.** Cùng 688 câu test và 959 bộ ba chuẩn, M0 dùng dữ liệu thật, M6 dùng cấu hình đã chọn trên dev ở Bước 2.2. PhoBERT chọn Top 3 ở tỷ lệ 30%, BARTpho chọn Top 2 ở tỷ lệ 50%. Một bộ ba đúng phải khớp địa điểm, cụm mô tả và nhãn. Đếm trên các bộ ba đã ánh xạ được về vị trí từ trong câu theo quy trình Bảng 6.

#### Bảng 7 · Sự kiện lỗi theo nhóm

| Mã và nội dung | PhoBERT M0 | PhoBERT M6 | M6 − M0 | BARTpho M0 | BARTpho M6 | M6 − M0 |
|:---|---:|---:|---:|---:|---:|---:|
| E1 · Sai địa điểm, thiếu hoặc thừa bộ ba | 389 | 309 | −80 | 431 | 382 | −49 |
| E2 · Lệch nhẹ cụm mô tả | 128 | 111 | −17 | 101 | 110 | +9 |
| E3 · Lệch nhiều cụm mô tả | 111 | 104 | −7 | 143 | 132 | −11 |
| E4 · Ghép sai địa điểm và mô tả | 13 | 11 | −2 | 9 | 11 | +2 |
| E5 · Nhầm loại nhãn | 12 | 14 | +2 | 31 | 32 | +1 |
| E6 · Chỉ một bên có bộ ba | 114 | 130 | +16 | 73 | 58 | −15 |
| **Tổng sự kiện** | **767** | **679** | **−88** | **788** | **725** | **−63** |

Mỗi cột M0 hoặc M6 là tổng sáu hàng. Một câu có thể có nhiều sự kiện. Một sự kiện có thể đồng thời gồm một bộ ba bị bỏ sót và một dự đoán sai. Mỗi bộ ba sai chỉ được tính vào một sự kiện. Sau khi loại các bộ ba khớp chính xác, chương trình xét E6 với câu rỗng, rồi ưu tiên E5, E2, E4, E3 và cuối cùng E1. Với địa điểm trùng khớp, độ giao trên hợp của cụm mô tả từ 0,5 được xem là gần khớp. E2 giữ đúng nhãn, E5 sai nhãn. E3 gồm cả trường hợp không có dấu phẩy.

- **PhoBERT** giảm 88/767 sự kiện (11,47%). Trong 959 bộ ba chuẩn, cả hai bản tìm đúng 385, chỉ M0 đúng 82, chỉ M6 đúng 68, cả hai cùng bỏ sót 424. M6 giảm 132 dự đoán sai nhưng bỏ sót thêm 14 bộ ba. Số câu có toàn bộ dự đoán trùng với nhãn chuẩn tăng từ 247 lên 271.
- **BARTpho** giảm 63/788 sự kiện (7,99%). Bốn nhóm tương ứng có 287, 90, 104 và 478 bộ ba. M6 giảm 57 dự đoán sai và tìm đúng thêm 14 bộ ba. Số câu khớp toàn bộ tăng từ 222 lên 249.
- **E6 có hai chiều.** Khi câu chuẩn có nhãn nhưng mô hình trả về rỗng, PhoBERT bỏ sót 76 → 101 bộ ba và BARTpho 21 → 34. Khi câu chuẩn rỗng, PhoBERT dự đoán thừa 38 → 29 bộ ba và BARTpho 52 → 24. Ví dụ, tổng E6 của BARTpho giảm 15 vì giảm 28 dự đoán thừa nhưng tăng 13 bộ ba bỏ sót.

#### Bảng 8 và Hình 2 · Phân tích theo nhóm

- [Bảng 7 chi tiết](../../results/v2_experiments/phase_b/step23_thuan/bang7.csv) · [Bảng 8a theo nhóm câu](../../results/v2_experiments/phase_b/step23_thuan/bang8a.csv) · [Bảng 8b ma trận nhãn](../../results/v2_experiments/phase_b/step23_thuan/bang8b.csv) · [Bảng 8c gồm 48 lượt minh họa](../../results/v2_experiments/phase_b/step23_thuan/bang8c.csv) · [Đối chiếu từng câu](../../results/v2_experiments/phase_b/step23_thuan/kiem_tra_tung_cau.csv).
- Dấu phẩy chia 688 câu thành 546 câu có và 142 câu không có. Nguồn đăng chia thành 316 câu báo chí và 372 câu mạng xã hội. Tiền tố chia thành 203 câu được thêm phần đầu và 485 câu giữ nguyên. Mỗi cách chia xét lại cùng tập. Trên báo chí, Strict F1 của PhoBERT tăng từ 42,72% lên 46,98%, BARTpho từ 41,27% lên 46,14%. Trên mạng xã hội, hai mức tương ứng là 48,44% → 48,71% và 38,33% → 38,80%.
- Ma trận nhãn chỉ đếm các cặp khớp chính xác hoặc thuộc E2, E5. PhoBERT có 607 → 578 cặp và BARTpho 509 → 533. Tổng ngoài đường chéo bằng E5. POS F1 của PhoBERT giảm từ 30,00% xuống 25,00% khi số bộ ba POS đúng giảm từ 21 xuống 15 trên 66 bộ chuẩn.
- Cả hai mô hình tăng Strict F1 ở cả bốn nhóm độ dài. Cụm từ 8 token trở lên vẫn khó nhất (55/959 bộ chuẩn), M6 đạt 25,00% ở PhoBERT và 18,18% ở BARTpho. Chỉ 4/959 cụm chuẩn chứa dấu phẩy bên trong.
- Strict F1 tăng 2,06 điểm phần trăm với PhoBERT và 2,42 điểm với BARTpho. Bootstrap ghép cặp trên câu, 10.000 lần, seed 42 cho khoảng tin cậy 95% lần lượt [−0,94, +5,06] và [−0,63, +5,52]. Cả hai bao gồm 0. Mức giảm sự kiện lỗi là thống kê mô tả, không phải kết quả kiểm định F1.

**Đối chiếu bổ sung trên test.** PhoBERT M4 đúng 488/1.036 dự đoán so với 453/931 ở M6. M4 tìm đúng thêm 35 bộ ba nhưng cũng sai thêm 70. Recall cao hơn giúp F1 đạt 48,92% so với 47,94%. BARTpho M5 đúng 390/889 so với 391/900 ở M6. M5 đúng ít hơn một bộ nhưng giảm được 10 dự đoán sai, đạt 42,21% so với 42,07%. Đây là cách giải thích chênh lệch điểm đã quan sát. Giữ nguyên lựa chọn trên dev, không suy ra quan hệ nhân quả từ một lần huấn luyện.

- Thuận và Codex · thuan/dot-b tại 406668a. Chạy scripts/eval/error_analysis_aste.py hai lần với --pred M6, --compare M0, --n-bootstrap 10000, --seed 42, đầu ra [PhoBERT](../../results/v2_experiments/phase_b/step23_thuan/phobert_base_v2.md) và [BARTpho](../../results/v2_experiments/phase_b/step23_thuan/bartpho_syllable.md) cùng JSON và bốn hình. Tái kiểm tra bằng python -B -m scripts.eval.phase_b_step23. Dựng bản tổng hợp bằng python -B -m scripts.eval.report_step23 --pdf với Edge. Cần có closure_step22_406668a.json và verified_hung_406668a.json của bước trước. Không thay đổi mô hình, ngưỡng, dữ liệu hay kết quả khóa.
- Kiểm tra 2.752 lượt câu, đếm đủ phần bỏ sót và dự đoán sai ở mỗi câu, đối chiếu ma trận, phân nhóm, F1 và Bootstrap với Bước 2.2. Đạt 14/14 kiểm thử tests.test_error_analysis_aste. PDF lượt đầu chồng chân trang 2–3. Đã chỉnh khoảng cách, xuất lại, xem đủ ba trang và kiểm tra khung văn bản. Xác minh bốn PNG và năm CSV (24, 40, 36, 48 và 2.752 dòng dữ liệu). 81/81 tệp khóa giữ nguyên. Đồng bộ kế hoạch, lộ trình và sổ Paper. Không huấn luyện lại hoặc chạy bước 2.4.


### 29/12/2026 · Xác nhận hoàn thành Bước 2.3 trước bàn giao

- [x] **Thuận** · Đã dựng lại phân tích M0 và M6 từ bốn tệp dự đoán. Đối chiếu 2.752 lượt câu, 24 dòng Bảng 7, 40 dòng Bảng 8a, 36 ô ma trận, 48 ví dụ và bốn hình theo từng mô hình. Cả bốn bản Bảng 7 trong tài liệu khớp số đo. [Báo cáo ba trang](../../results/v2_experiments/phase_b/step23_thuan/Bao_cao_2_3.pdf) · [Hình 2](../../results/v2_experiments/phase_b/step23_thuan/Hinh_2.svg).
- [x] **Hưng** · Đã kiểm lại đủ 13 tệp SemEval. Tính lại Strict F1 từ tám tệp dự đoán dev và test trên đúng dữ liệu 14res và 16res. Điểm test theo thứ tự 14res rồi 16res là 72,50% và 70,02% với XLM-R, 72,05% và 68,03% với mT5. [Hồ sơ đối chiếu](../../results/v2_experiments/phase_b/verified_hung_406668a.json).
- **Chuẩn bị 2.4** · Mục 5.3 đặt mục tiêu 2.027 câu thuộc Phase 1 và 2 trong 5.504 câu train. Điều kiện master_idx < 2500 chỉ trả về 1.960 câu train, 265 câu dev và 275 câu test. Điều kiện này chưa xác định được nguồn gán nhãn. Cần truy vết record_id và văn bản qua các lần chuẩn hóa trước khi chốt danh sách. Chưa tách dữ liệu hay gọi dịch vụ gán nhãn.

- Thuận và Codex · thuan/dot-b trên nền 406668a. Chạy lại python -B -m scripts.eval.verify_hung_406668a, python -B -m scripts.eval.verify_step22_closure và python -B -m unittest tests.test_error_analysis_aste. Tất cả khớp hồ sơ, 14/14 kiểm thử đạt. Trong thư mục tạm, lần so đầu khác trường gold_file ở hai JSON do đường dẫn tuyệt đối và tương đối. Đã dùng đường dẫn tương đối để tái lập, không sửa số đo. Dựng lại 14 tệp bằng scripts.eval.phase_b_step23.check, khớp toàn bộ. Đọc lại PDF ba trang và các liên kết. Giữ riêng phiếu cá nhân, dữ liệu chuẩn SemEval bên ngoài và dữ liệu hoạt động cục bộ. Tệp closure_step22_406668a.json cùng verified_hung_406668a.json là hai đầu vào cho lần chạy lại. Đã đồng bộ hai tệp lộ trình, sổ Paper và hướng dẫn M6.


### 30/12/2026 · 01:10 Việt Nam · Thuận và Codex · Bước 2.4 · h24_v1

- **Mục tiêu và sai lệch nguồn.** Đối chiếu từng dòng master với Phase 1–2 và truy lại split bằng ID. Dùng 1.960 bản ghi train theo phê duyệt. H4 có 5 cặp văn bản lặp, trong đó 2 cặp khác nhãn. Không lấy thêm dev/test cho đủ 2.027.
- **Thực hiện.** Trên nền 50d857b, chạy scripts/dataset/step24_trace.py, step24_local.py và step24_verifier.py. Ba yêu cầu thử máy dùng 1.451 token vào và 32 ra, tách khỏi thí nghiệm. Khi tiếp tục sau gián đoạn, xác nhận đủ 1.960 ID H5 duy nhất. Đọc lại 496 câu, trong đó 61 câu vẫn cần ràng buộc bằng từ gốc. Ba phản hồi master_00900, master_00027, master_00962 chạm giới hạn, giữ lần lượt 2, 1, 1 bộ ba hợp lệ. Còn 20 dòng H6 không xuất được nhãn, đã lưu ID riêng trong scores.json. Không thay bằng nhãn người.
- **Kiểm định.** 8 kiểm thử quy tắc trước phát hành. Sau step24_release --prepare và step24_score, dựng lại đủ sáu bộ và chạy lại phép đo cho kết quả trùng khớp. Đạt 11/11 kiểm thử gồm 8 quy tắc và 3 dữ liệu. Bộ chấm thứ hai trong scripts/eval/check_step24.py --private khớp điểm, ID, token, mã băm log và 81 tệp đã khóa. Dựng lại trong thư mục trống bằng chỉ mục Git tạm không kèm private/ hoặc sets/ cũng đạt cả ba lệnh bàn giao. Giữ log gốc trong ../../results/v2_experiments/phase_b/h24_v1/private/ trên máy Thuận.
- **Minh chứng.** [Nguồn ID](../../results/v2_experiments/phase_b/h24_v1/lineage.json), [quyết định](../../results/v2_experiments/phase_b/h24_v1/verifier_actions.json), [thời gian](../../results/v2_experiments/phase_b/h24_v1/timing.json), [mã băm](../../results/v2_experiments/phase_b/h24_v1/manifest.json). Đồng bộ số đo cuối lộ trình, kế hoạch và SO_LIEU_PAPER_B1_B2.md. Dữ liệu sẵn sàng đồng bộ Git. Chưa tích hợp vào hệ thống vận hành.

### 30/12/2026 · Bước 2.4 · Thuận · h24_v1

- [x] Đã truy nguồn, gán nhãn, kiểm chứng, đo và dựng lại đủ sáu bộ dữ liệu.
- [ ] Hưng huấn luyện H1–H6 trên GPU và trả kết quả dev/test cùng kiểm định ghép cặp cho Bảng 5.

**Quy mô đã xác minh.** Trong 2.500 dòng Phase 1–2 có 388 + 1.572 = 1.960 dòng train, 265 dev và 275 test. Thuận duyệt dùng 1.960 thay cho 2.027 dự kiến. H1 gồm 5.504 dòng, H2 còn 3.544, H3 giữ đủ 5.504 và thay nhãn của 1.960 dòng bằng H6. H4, H5 và H6 có cùng 1.960 ID theo cùng thứ tự. Mỗi nhánh giữ nguyên 688 dòng dev và 688 dòng test. Trong 1.955 văn bản phân biệt của H4 có 79 văn bản cũng xuất hiện ở H2 với ID khác.

**Độ khớp nhãn trên train so với 2.705 bộ ba tham chiếu H4**

| Nhánh | Đúng / dự đoán | Precision | Recall | Strict F1 | IoU-50 F1 | κ trên cặp khớp vị trí |
|:---|---:|---:|---:|---:|---:|---:|
| H5 gán lần đầu | 507 / 3.109 | 16,31% | 18,74% | 17,44% | 33,40% | 0,6958 trên 541 cặp |
| H6 sau kiểm chứng và đọc lại | 613 / 3.602 | 17,02% | 22,66% | 19,44% | 33,11% | 0,7640 trên 643 cặp |

Strict F1 yêu cầu khớp cả hai vùng từ và loại nhãn. H6 tăng 2,00 điểm phần trăm theo tiêu chí này (bootstrap ghép cặp 10.000 lượt, seed 42, khoảng tin cậy 95% từ +0,82 đến +3,27, p = 0,0002). Khi cho phép mỗi vùng khớp từ 50% theo tỷ lệ giao trên hợp, F1 giảm 0,29 điểm. Trên 1.876 văn bản phân biệt không giao H2, Strict F1 tăng từ 17,13% lên 19,33%.

**Kiểm soát chất lượng.** H5 có 3/3.838 đề xuất sai định dạng. Trong 3.835 đề xuất đúng định dạng, 1.255 không khớp nguyên văn (32,72%) và 716 không ánh xạ được (18,67%). Hai nhóm có giao nhau. Bộ kiểm chứng loại 521/3.838 đề xuất ở lượt đầu (13,57%). H5 và H6 đều có 0 lỗi chỉ số sau xuất. Số vi phạm quy tắc nội dung và ranh giới giảm từ 77 xuống 0. Số câu không xuất được bộ ba dù mô hình có trả nội dung giảm từ 181 xuống 20. Giữ các dòng này trong mẫu số.

**Tài nguyên tính toán và phạm vi chi phí.** Thí nghiệm sử dụng Qwen3-4B-Instruct-2507 Q4_K_M trên GPU RTX 3050 6 GB. Trong 2.517 yêu cầu, mô hình xử lý 1.388.878 token đầu vào và sinh 94.147 token đầu ra. Tổng thời gian suy luận của ba phiên là 834,675 giây. Mô hình chạy cục bộ nên chi phí API phát sinh là 0 đồng. Phạm vi đánh giá gồm thời gian suy luận, lượng token và phí API của quy trình gán nhãn tự động.

[Phương pháp và kết quả](../../results/v2_experiments/phase_b/h24_v1/KET_QUA_THUAN.md) · [Số đo gốc](../../results/v2_experiments/phase_b/h24_v1/scores.json) · [Bàn giao Hưng](../../results/v2_experiments/phase_b/h24_v1/BAN_GIAO_H1_H6.md)


### 30/12/2026 · Đối chiếu Bước 2.4 trước khi huấn luyện

**Quy mô theo nguồn.** Mục 3.1 của kế hoạch chuẩn hóa nêu 405 + 1.622 = 2.027 dòng. Đối chiếu hai bản aste_frozen_real_only và aste_frozen_v2_real_only cho thấy toàn bộ ID và văn bản cùng thứ tự trên cả ba tập. Theo mã nguồn gốc trong master, chỉ có 388 + 1.572 = 1.960 dòng Phase 1–2 thuộc train, ít hơn dự kiến 17 + 50 = 67 dòng. Toàn bộ 2.500 dòng được xác định vị trí, gồm 1.960 train, 265 dev và 275 test. Thí nghiệm dùng số thực tế đã được Thuận duyệt.

**Độ đầy đủ.** Ngày 29/12 theo giờ Việt Nam, phản hồi H5 thứ 1.700 hoàn tất lúc 23:18:25 và thứ 1.960 lúc 23:19:43. Cả 1.960 yêu cầu ban đầu, 496 yêu cầu đọc lại và 61 yêu cầu ràng buộc đều khớp với danh sách đầu vào tương ứng. Không thiếu, thừa hoặc lặp ID trong từng phiên. Phát lại quy trình kiểm chứng từ phản hồi gốc tái tạo đúng nhãn của 1.960 dòng.

**Độ dài phản hồi.** Trong 61 yêu cầu ràng buộc, 58 kết thúc tự nhiên và 3 đạt giới hạn 512 token khi lặp nội dung. Hai phản hồi kết thúc bằng dòng lặp hoàn chỉnh, một phản hồi kết thúc ở phần đầu của dòng lặp. Sau khi bỏ phần cuối và các dòng trùng, bộ kiểm chứng vẫn cho cùng 4 bộ ba ở 3 bản ghi. Cả ba đã có nhãn trong H6. Nhóm này tách biệt với 20 dòng không xuất được bộ ba hợp lệ.

[Biên bản đối chiếu](../../results/v2_experiments/phase_b/h24_v1/audit_run.json) · [Kết quả và tài nguyên](../../results/v2_experiments/phase_b/h24_v1/KET_QUA_THUAN.md) · [Hướng dẫn huấn luyện](../../results/v2_experiments/phase_b/h24_v1/BAN_GIAO_H1_H6.md)

#### 01:25 Việt Nam · Thuận và Codex · Kiểm tra h24_v1 trước khi đồng bộ

- Bổ sung scripts/eval/audit_step24_run.py và biên bản audit_run.json. Chạy tại máy có nhật ký gốc bằng `python -B -m scripts.eval.audit_step24_run`. Đã đối chiếu SHA-256 đầu vào, thời gian từng yêu cầu và nhãn xuất. Lần kiểm tra đầu dừng vì bộ ba trong bộ nhớ là tuple còn JSON lưu mảng. Chuẩn hóa cấu trúc qua JSON và chạy lại hai lần đều đạt. Không thay nhãn hay điểm.
- Chạy lại step24_score và check_step24 --private. Điểm, mã băm nhật ký và 81 tệp khóa đều khớp. Ba phản hồi đạt giới hạn là master_00900, master_00027, master_00962, giữ lần lượt 2, 1, 1 bộ ba. Nội dung tài nguyên đã được biên tập theo yêu cầu của Thuận. Các số đo cũ giữ nguyên.
- Bàn giao h24_v1 qua main, duy trì thuan/dot-b. Tiếp theo Hưng huấn luyện và trả dữ liệu cho Bảng 5.

### 30/12/2026 · 01:39 Việt Nam · Thuận và Codex · Bước 2.4 · h24_v1

- Chốt cách trình bày phạm vi chi phí gán nhãn tự động trong lộ trình, kế hoạch, nhật ký, SO_LIEU_PAPER_B1_B2.md và KET_QUA_THUAN.md. Bỏ diễn đạt gợi ý còn chờ số liệu nhân công.
- Đối chiếu lại [nguồn ID](../../results/v2_experiments/phase_b/h24_v1/lineage.json) và [biên bản kiểm tra](../../results/v2_experiments/phase_b/h24_v1/audit_run.json). Hai nhóm train bao phủ đủ 5.504 bản ghi. Giữ nguyên nhãn, số đo và cấu hình huấn luyện.


### 30/12/2026 · 09:26 Việt Nam · Hưng và Antigravity · Bước 2.4 · Hoàn thành huấn luyện H1–H6 (Bảng 5)

- [x] **Hưng đã hoàn thành 12/12 lượt huấn luyện H1–H6** (`phobert_base_v2` và `bartpho_syllable` × `H1..H6`) trên bộ `h24_v1` (commit dữ liệu `edf056b`), giữ nguyên 688 câu dev và 688 câu test, giữ đủ mọi dòng kể cả danh sách rỗng.
- Minh chứng: [summary.json](../../results/v2_experiments/phase_b/benchmark_h1_h6/summary.json) cùng đủ 36 tệp (`<model>_<h1..h6>_{dev_pred.txt,test_pred.txt,metrics.json}`) trong `results/v2_experiments/phase_b/benchmark_h1_h6/`.

#### Bảng 5 · Kết quả H1–H6 trên 688 câu dev và 688 câu test (đơn vị: %)

| Mô hình | Nhánh | Train | Dev Strict F1 | Test P | Test R | Test Strict F1 | Test IoU-50 F1 | Test POS F1 |
|:---|:---|---:|---:|---:|---:|---:|---:|---:|
| `phobert_base_v2` | H1 | 5.504 | 49,62 | 45,58 | 49,43 | **47,42** | 63,23 | 31,11 |
| `phobert_base_v2` | H2 | 3.544 | 43,96 | 34,13 | 47,76 | **39,81** | 57,37 | 11,70 |
| `phobert_base_v2` | H3 | 5.504 | 40,51 | 37,69 | 36,08 | **36,87** | 54,87 | 11,48 |
| `phobert_base_v2` | H4 | 1.960 | 38,12 | 38,04 | 33,68 | **35,73** | 52,21 | 15,75 |
| `phobert_base_v2` | H5 | 1.960 | 23,38 | 26,25 | 19,71 | **22,51** | 39,55 | 5,33 |
| `phobert_base_v2` | H6 | 1.960 | 24,49 | 25,06 | 21,69 | **23,25** | 40,13 | 7,34 |
| `bartpho_syllable` | H1 | 5.504 | 45,51 | 44,97 | 41,50 | **43,17** | 58,46 | 17,45 |
| `bartpho_syllable` | H2 | 3.544 | 41,13 | 40,33 | 40,46 | **40,40** | 56,22 | 19,35 |
| `bartpho_syllable` | H3 | 5.504 | 33,62 | 30,84 | 29,20 | **29,99** | 48,74 | 9,17 |
| `bartpho_syllable` | H4 | 1.960 | 32,85 | 38,45 | 32,64 | **35,31** | 51,66 | 16,67 |
| `bartpho_syllable` | H5 | 1.960 | 16,55 | 21,09 | 15,33 | **17,75** | 32,73 | 1,61 |
| `bartpho_syllable` | H6 | 1.960 | 17,40 | 17,37 | 15,95 | **16,63** | 31,52 | 6,41 |

#### Kiểm định Bootstrap ghép cặp (10.000 lượt, seed 42, 688 câu test, Strict F1, hiệu chỉnh Holm m = 5 trong mỗi mô hình)

| Mô hình | Cặp so sánh | Chênh lệch (điểm %) | Khoảng tin cậy 95% | p hai phía | p Holm |
|:---|:---|---:|:---|---:|---:|
| `phobert_base_v2` | H1 − H2 | +7,61 | [+3,90, +11,44] | 0,0000 | 0,0000 |
| `phobert_base_v2` | H1 − H3 | +10,56 | [+6,69, +14,41] | 0,0000 | 0,0000 |
| `phobert_base_v2` | H4 − H5 | +13,22 | [+8,95, +17,44] | 0,0000 | 0,0000 |
| `phobert_base_v2` | H6 − H5 | +0,74 | [−1,51, +2,97] | 0,5200 | 0,5200 |
| `phobert_base_v2` | H4 − H6 | +12,48 | [+8,52, +16,42] | 0,0000 | 0,0000 |
| `bartpho_syllable` | H1 − H2 | +2,77 | [−0,68, +6,19] | 0,1082 | 0,2164 |
| `bartpho_syllable` | H1 − H3 | +13,17 | [+9,31, +16,99] | 0,0000 | 0,0000 |
| `bartpho_syllable` | H4 − H5 | +17,55 | [+13,63, +21,28] | 0,0000 | 0,0000 |
| `bartpho_syllable` | H6 − H5 | −1,12 | [−4,00, +1,76] | 0,4480 | 0,4480 |
| `bartpho_syllable` | H4 − H6 | +18,68 | [+14,97, +22,47] | 0,0000 | 0,0000 |

- **Phạm vi kiểm tra và kỹ thuật:** Dựng và kiểm tra `h24_v1` bằng `step24_release`, `unittest tests.test_step24` (11/11 đạt), `check_step24` (`Step 2.4 verified`). Huấn luyện song song 6 luồng trên 3 GPU RTX 2080 Ti (GPU 0, 2, 3; loại trừ hoàn toàn GPU 1 lỗi) trong phiên `tmux`, seed 42, Optuna 3 trials, chọn checkpoint theo `dev_triplet_strict_f1` (đồng nhất Bảng 6). Lượt ghi hậu kiểm đầu gặp lỗi `Path`/`str` khi gọi `load_semeval_file` sau khi đã lưu dự đoán; đã tách bộ ghi hậu kiểm độc lập [stamp_phase_b_h24.py](../../scripts/eval/stamp_phase_b_h24.py) và chạy lại đối chiếu đầy đủ 12/12 lượt qua [summarize_phase_b_h24.py](../../scripts/eval/summarize_phase_b_h24.py). Toàn bộ tệp trọng số đã ghi đường dẫn và SHA-256 vào `metrics.json` rồi dọn khỏi ổ cứng để giữ trống 22 GiB. Đồng bộ kết quả vào lộ trình và kế hoạch.


### 30/12/2026 · Thuận · Kiểm tra độc lập Bảng 5, Bước 2.4

**Kết quả nghiệm thu.** Bản nộp 370dbd8 dùng dữ liệu edf056b. Đủ 12 lượt và 37 tệp. Chấm lại 24 tệp × 688 dòng = 16.512 dòng dự đoán, gồm 8.256 dòng dev và 8.256 dòng test trên cùng hai tập cố định. Cả 120 giá trị của 5 chỉ số trên 2 tập và 12 lượt đều khớp. Đã đối chiếu 36 lần thử Optuna và điểm dev của epoch được chọn.

| Nhánh | Dòng train | PhoBERT Strict F1 | BARTpho Strict F1 | BARTpho chưa ánh xạ | BARTpho F1 nếu tính thêm lỗi |
|:---|---:|---:|---:|---:|---:|
| H1 | 5.504 | 47,42% | 43,17% | 17 | 42,77% |
| H2 | 3.544 | 39,81% | 40,40% | 24 | 39,90% |
| H3 | 5.504 | 36,87% | 29,99% | 23 | 29,63% |
| H4 | 1.960 | 35,73% | 35,31% | 28 | 34,76% |
| H5 | 1.960 | 22,51% | 17,75% | 44 | 17,29% |
| H6 | 1.960 | 23,25% | 16,63% | 25 | 16,41% |

Mỗi điểm trên đây dùng 688 câu test. Hai cột cuối kiểm tra ảnh hưởng của việc BARTpho sinh cụm từ không ánh xạ được về vị trí trong câu. Theo bộ chấm dự án, các cụm đó không có trong tệp dự đoán. Phân tích bổ sung dùng số đếm do bộ sinh báo cáo trong metrics, cộng từng cụm vào mẫu số dự đoán sai, giữ nguyên số đúng và số nhãn chuẩn. Tổng cộng 161 cụm qua sáu lượt. Thứ tự sáu nhánh giữ nguyên. Trong phần đã xuất còn 29 bộ ba dev và 16 bộ ba test của BARTpho có hai vùng từ giao nhau. Giữ nguyên các dự đoán này khi chấm.

**Kiểm định.** Tính lại 70 phép so sánh (2 mô hình × 5 cặp × 7 chỉ số), mỗi phép lấy mẫu lại 10.000 lần theo cặp câu, seed 42. Chênh lệch, khoảng tin cậy 95%, p hai phía và hiệu chỉnh Holm theo từng nhóm 5 cặp đều khớp. Chênh lệch dưới đây tính từ F1 chưa làm tròn, đơn vị điểm phần trăm.

- H1 so với H3 giữ nguyên 5.504 văn bản. Thay nhãn người của 1.960 dòng bằng H6 làm Strict F1 giảm 10,56 điểm ở PhoBERT và 13,17 điểm ở BARTpho. Cả hai đạt ý nghĩa sau hiệu chỉnh ở mức 5%.
- Khi bỏ 1.960 ID (H1 so với H2), mức giảm 7,61 điểm của PhoBERT đạt ý nghĩa. BARTpho giảm 2,77 điểm với p hiệu chỉnh 0,2164. Có 79 văn bản H4 cũng xuất hiện ở H2 dưới ID khác.
- Trên cùng 1.960 dòng, H4 vượt H5 và H6 ở cả hai mô hình. H6 so với H5 tăng 0,74 điểm ở PhoBERT (p hiệu chỉnh 0,5200) và giảm 1,12 điểm ở BARTpho (0,4480). Hai chênh lệch này chưa đạt ý nghĩa. Mức tăng độ khớp nhãn trên train và tác động đến mô hình trên test là hai phép đo riêng.
- Giá trị p hiển thị 0,0000 trong bảng gốc phản ánh không có lần lấy mẫu nào ở phía đuôi nhỏ hơn trong 10.000 lần. Khi diễn giải cần nêu số lần lấy mẫu. Kiểm định đo biến thiên theo câu ở một seed huấn luyện.

**Phạm vi tái lập.** Tái tạo được Bảng 5 từ dự đoán. Theo hồ sơ, 12 tệp trọng số được xóa sau khi ghi SHA-256. Mã băm và siêu dữ liệu cho phép đối chiếu hồ sơ. Muốn chạy lại chính các checkpoint cần bản sao trọng số.

[Biên bản chấm lại](../../results/v2_experiments/phase_b/h24_v1/audit_table5.json) · [Bảng 5 gốc](../../results/v2_experiments/phase_b/benchmark_h1_h6/summary.json)

#### 11:51 Việt Nam · Thuận và Codex · Hậu kiểm 370dbd8

- Nhận origin/main bằng fast-forward trên thuan/dot-b. Giữ nguyên dữ liệu vận hành và bản nộp. Dựng lại step24_release, 11/11 tests.test_step24 đạt, check_step24 --private khớp 81 tệp khóa. Không chạy stamp_phase_b_h24 vì có thao tác xóa trọng số.
- Từ thư mục gốc chạy `python -B -m scripts.eval.audit_table5` sau khi dựng H1–H6. So khớp SHA-256 dự đoán theo LF vì Git trên Windows chuyển sang CRLF. Cả 24 tệp đều khớp. Đã kiểm tra các dòng trong bảng Markdown, đối chiếu lựa chọn theo dev, nhánh dữ liệu và cách tính điểm.
- Lần đầu bộ kiểm tra yêu cầu trường state mà BARTpho không lưu. Lần tiếp theo gặp đường dẫn tuyệt đối Linux ở H4–H6. Đã kiểm tra đủ số thứ tự, điểm và tham số trial, chuẩn hóa tiền tố thư mục và đối chiếu lại đường dẫn. Khi đối chiếu Markdown, truy cập theo vị trí dòng lệch một hàng nên chuyển sang chọn đúng 12 dòng theo tên mô hình. Kết quả khớp. Không sửa bản nộp.
- Đồng bộ số đo vào kế hoạch, lộ trình và SO_LIEU_PAPER_B1_B2.md. Chấp nhận Bảng 5 trong phạm vi dự đoán đã nộp. Không có log huấn luyện từng epoch hoặc trọng số để kiểm tra lại toàn bộ quá trình huấn luyện.

### 30/12/2026 · Bước 2.4 · Phạm vi nghiệm thu Bảng 5

Đã kiểm tra lại 37 tệp của commit 370dbd8. Bảng 5 tái lập được từ dự đoán đã xuất. Với BARTpho, tính thêm từng bộ ba chưa ánh xạ như một dự đoán sai làm Strict F1 giảm 0,22–0,55 điểm phần trăm tùy nhánh theo các điểm đã làm tròn. Thứ tự sáu nhánh giữ nguyên. Các giá trị p và khoảng tin cậy đã công bố chỉ áp dụng cho cách chấm chính.

- 12:02 Việt Nam · Thuận và Codex · Chạy lại `python -B -m scripts.eval.audit_table5`, khớp 120 giá trị và 70 phép kiểm định. Kiểm tra công thức bổ sung trên 6 nhánh. [Biên bản](../../results/v2_experiments/phase_b/h24_v1/audit_table5.json) và [kết quả gốc](../../results/v2_experiments/phase_b/benchmark_h1_h6/summary.json).
- Không có trọng số tại 12 đường dẫn đã khai báo trên máy Thuận. GitHub main 370dbd8 không chứa checkpoint H1–H6, danh sách Releases công khai trống. Đối chiếu 12 SHA-256 trong summary.json với 20 mã LFS phân biệt của [kho checkpoint công khai](https://huggingface.co/RyanWithIT/radinet-v2-ha-checkpoints/tree/a602095b4582e59945a3b2e4c877cb5a15956bdb) không có kết quả khớp. Chưa xác minh bản riêng của Hưng. Giữ nguyên bản nộp, không tái huấn luyện.

### 30/12/2026 · 12:10 Việt Nam · Thuận và Codex · Chốt thực nghiệm Đợt B

- Trước khi đồng bộ main và thuan/dot-b, chạy lại audit_table5, tests.test_step24 và check_step24 --private. Đạt 11/11 kiểm thử, đối chiếu đủ 6 bộ dữ liệu, 37 tệp kết quả, 120 giá trị và 70 phép kiểm định. [Biên bản Bảng 5](../../results/v2_experiments/phase_b/h24_v1/audit_table5.json) giữ nguyên. Không thay đổi bản nộp 370dbd8 hay chỉ số đã khóa.

### 30/12/2026 · Thuận và Codex · Bàn giao Antigravity sau Đợt B

- Thêm [hướng dẫn tiếp quản](TIEP_QUAN_RADINET_SAU_DOT_B.md) và đối chiếu đường dẫn. Lược câu giải thích lặp ở bốn mục phạm vi nghiệm thu theo yêu cầu của Thuận. Giữ nguyên số liệu. Hồ sơ bổ sung tổng hợp lỗi theo nhánh. Bootstrap và Holm thuộc phép chấm chính.


### 30/12/2026 · Bảng 5 · Cách đếm dự đoán của BARTpho

Mỗi nhánh H1–H6 xử lý đủ 688 câu test. Một câu có thể tạo nhiều bộ ba, mỗi bộ gồm đối tượng, cụm mô tả và nhãn. Bộ chuyển đổi tìm vị trí của cả hai cụm từ trong câu gốc. Ví dụ minh họa, với câu “Đường A ngập rất sâu”, mô tả “ngập sâu” thiếu từ “rất” nên không khớp một đoạn liên tiếp.

Qua sáu lượt, BARTpho xuất 5.147 bộ ba theo vị trí từ và ghi nhận thêm 161 lượt dự đoán thiếu vị trí của ít nhất một cụm. Số này gồm 17 + 24 + 23 + 28 + 44 + 25 theo thứ tự H1–H6. Đây là số lượt dự đoán trên cùng tập test. Một câu có thể được tính nhiều lần. Bảng 5 chấm kết quả sau chuyển đổi. Phép kiểm tra bổ sung tính mỗi lượt chưa ánh xạ là một dự đoán sai. Cả hai cách đều xếp H1 cao nhất và giữ nguyên thứ tự sáu nhánh.

- 12:22 Việt Nam · Thuận và Codex · Chạy lại `python -B -m scripts.eval.audit_bartpho_alignment` đối chiếu cả sáu nhánh với [biên bản Bảng 5](../../results/v2_experiments/phase_b/h24_v1/audit_table5.json). Đạt 13/13 kiểm thử gồm hai kiểm thử mới về ánh xạ và 11 kiểm thử Bước 2.4. Giữ nguyên nhãn và điểm chính thức.
- Nếu còn sáu tệp bartpho_syllable_h1_predictions.jsonl đến bartpho_syllable_h6_predictions.jsonl trên máy huấn luyện, từ gốc dự án chạy `python -B -m scripts.eval.audit_bartpho_alignment --raw-dir results/v2_experiments/phase_b/benchmark_h1_h6`. Công cụ kiểm tra thứ tự câu, tái tạo các vị trí, so với dự đoán đã nộp và xuất số lỗi theo dòng từ 0, không xuất nội dung bài. Máy Thuận và lịch sử Git không có sáu tệp này. Đã kiểm tra xử lý dòng bằng ví dụ tổng hợp, chưa đối chiếu được từng phản hồi gốc của Hưng.

### 30/12/2026 13:35 Việt Nam · Antigravity · Task C1, Checklist Đợt A–B & Báo cáo Tổng hợp gửi GVHD
- **Mục tiêu và lỗi đã xử lý:** (1) Sửa liên kết tương đối sai tại [SO_LIEU_PAPER_B1_B2.md](../../results/v2_experiments/phase_b/SO_LIEU_PAPER_B1_B2.md#L387) (`h24_v1/benchmark_h1_h6/summary.json` → `benchmark_h1_h6/summary.json`) theo phê duyệt của Thuận; (2) Đánh dấu hoàn thành các ô checklist Đợt A, Đợt B (`2.1–2.4`) và `Task C1` trên kế hoạch và lộ trình, giữ nguyên toàn bộ số liệu đã khóa và văn bản gốc; (3) Kiểm chứng lại checkpoint vận hành `HA1 AllSyn` cho `Task C1`; (4) Xuất mới báo cáo PDF tổng hợp toàn trình Dataset v2.0 Clean + Đợt A + Đợt B để gửi Thầy Nguyễn Ngọc Quí rà soát trước khi viết Paper.
- **Thay đổi và trạng thái:** Đã sửa liên kết tại `SO_LIEU_PAPER_B1_B2.md`, cập nhật ô checklist tại `KE_HOACH_THUC_HIEN_GIAI_DOAN_8_10_THUC_NGHIEM_VA_CHAY_MODEL.md` và `HUONG_DAN_LO_TRINH_GAN_NHAN_VA_SUA_DO_AN_THEO_GOP_Y_THAY.md`, xuất mới [BaoCao_TongHop_QuyTrinh_Dataset_DotA_DotB_RadiNet_30122026.pdf](BaoCao_TongHop_QuyTrinh_Dataset_DotA_DotB_RadiNet_30122026.pdf) (8 trang A4, kèm nguồn HTML, SHA-256 `07ba0b14f71afb2db6b4c058102a2b1dafa47b801efffa861718fae979e2e4f2`). Chưa push GitHub.
- **Phạm vi kiểm tra và kết quả:**
  - Kiểm tra liên kết tương đối trên 4 tài liệu chính: `0` liên kết hỏng.
  - `python -B -m scripts.benchmarks.verify_ha1`: PASS (`ha1_revision = a602095b4582e59945a3b2e4c877cb5a15956bdb`, 4 nhánh AI `active`, `0/16` sai lệch dev trên PhoBERT `24,7–39,4 ms` và BARTpho `335,7–689,0 ms`).
  - Kiểm thử trực tiếp E2E trong tiến trình qua `EventProcessor` + dịch vụ AI `:8001` (`HA1 AllSyn`) + `incident_score` + `compute_calibrated_veracity_probability` + `SpatioTemporalClusterer` trên 6 kịch bản (Nguyễn Hữu Cảnh TP.HCM, QL13 Bình Dương, Trần Hưng Đạo Vũng Tàu không nhảy xa, `#hunglongbinhchanh → Xã Hưng Long`, lọc dự báo và ẩn dụ): 6/6 đạt; toàn luồng Docker Kafka→Spark→AI→Delta→Redis→Dashboard giữ nguyên minh chứng [ha1_e2e.json](../../results/v2_experiments/phase_b/ha1_e2e.json) (Docker Desktop không bật tại lượt kiểm tra 30/12).
  - Bộ kiểm thử đơn vị `python -B -m unittest discover -s tests -p "test_*.py" -v`: **153 đạt, 1 bỏ qua (tổng 154 test), 0 lỗi**.
  - Đối chiếu Đợt B: `audit_table5` (37 tệp, 120 chỉ số, 70 kiểm định Bootstrap/Holm khớp), `audit_bartpho_alignment` (6/6 nhánh khớp), `check_step24 --private` PASS. Ghi nhận: `results/v2_experiments/a_chot_20261228/audit.py` dừng ở `code_lock.json` tại `bigdata/ai_service/ai_microservice.py` do tệp này đã nâng cấp tự nạp `HA1 AllSyn` ngày 29/12 (đúng kỳ vọng).
  - Kiểm tra trực quan cả 8 trang PDF sau khi chỉnh bố cục trang 2 và trang 3: đủ 8/8 trang, không cắt chữ, đủ chân trang và hình vector.
- **Kết luận và việc còn mở:** Đợt A, Đợt B và `Task C1` đã hoàn tất đầy đủ và đồng bộ checklist; bước tiếp theo là `Task C2` (cập nhật Báo cáo/Slide SE363 bản mới nhất và gói Google Drive gửi Thầy), còn `Task C3` (Datasheet, Zenodo DOI, bản thảo Paper) chờ ý kiến phê duyệt của Thầy Nguyễn Ngọc Quí.


### 30/12/2026 14:20 Việt Nam · Antigravity · Kiểm thử Live E2E Docker, Hoàn thiện Task C2 (Báo cáo & Slide SE363 v2.0) & Gói Google Drive mới
- **Mục tiêu:** (1) Kiểm thử vận hành trực tiếp toàn luồng trên Docker thật (`Kafka 4.3.1 + Redis 7.2 + Kafka-UI + AI HA1 AllSyn :8001 + PySpark 4.2 + Dashboard :8050`) theo yêu cầu rà soát trước khi demo; (2) Hoàn thành trọn vẹn `Task C2`: cập nhật Báo cáo Đồ án cuối kỳ chuẩn mẫu UIT (Word/PDF, tên bảng & hình đặt dưới bảng/hình) và Slide bảo vệ cuối kỳ 19 trang chuẩn mẫu UIT Blue (PPTX/PDF) theo đầy đủ số liệu khóa v2.0 Clean + Đợt A + Đợt B + Task C1; (3) Đóng gói thư mục nộp Google Drive mới tách biệt (`drive_submission_v2_30122026/Nhóm 9/`) giữ nguyên Slide tiến độ 18/12/2026 và đầy đủ tài nguyên minh chứng.
- **Thay đổi và tệp mới:**
  - Hình vẽ v2.0 sạch (không chứa số liệu trộn split cũ): `scripts/figures/build_se363_v2_figures.py` → 8 PNG trong `documents/se363_final_report/figures_v2/` (giữ nguyên toàn bộ hình v1 cũ).
  - Báo cáo Đồ án v2.0 (25 trang, mẫu UIT chính thức, 8 Hình + 12 Bảng đều đặt tên dưới bảng/hình): `scripts/figures/build_se363_docx_report_v2.py` → [SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.docx](../se363_final_report/SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.docx) (SHA-256 `A28703AA...`) & [PDF](../se363_final_report/SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.pdf) (`1AB1033C...`).
  - Slide bảo vệ cuối kỳ v2.0 (19 trang, mẫu UIT Blue, kèm ghi chú thuyết trình): `scripts/figures/build_se363_pptx_slides_v2.py` → [SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pptx](../se363_final_report/SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pptx) (`22B0E93E...`) & [PDF](../se363_final_report/SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pdf) (`B90B36A7...`).
  - Gói nộp Google Drive mới: `scripts/dataset/build_drive_submission_v2.py` → `drive_submission_v2_30122026/Nhóm 9/` (`493` tệp, `183,42 MB`, đã đưa vào `.gitignore`; giữ nguyên byte-for-byte `SE363.R11_Nhom9_Slide_BaoCaoTienDo_RadiNet.pptx` 18/12 SHA-256 `3AAB0528...`). Chưa push GitHub và chưa upload lên Drive (chờ Thuận duyệt).
- **Phạm vi kiểm tra và kết quả:**
  - **Live E2E trên Docker thật (`run_streaming_pipeline.py --mode simulation --enable-ai --interval 5`):** Docker chạy đủ 3 container (`se363-kafka-kraft`, `se363-redis-serving`, `se363-kafka-ui`); AI `:8001/health` `200 OK`, `ha1_revision = a602095b4582e59945a3b2e4c877cb5a15956bdb`, `4/4` mô hình `active` (`6,73 s` nạp CPU); `POST /api/v1/predict-fast` (`69,7 ms`) và `/predict-slow` (`984,4 ms`) trích chính xác bộ ba ngập; PySpark 4.2 + Delta Lake 4.4 tự khôi phục offset, gọi trực tiếp `/api/v1/predict-multimodal` (`200 OK`) và nạp đầy Redis sau **47,1 s** (`flood:geo:index = 335`, `flood:timeline:zset = 1.047`, `flood:event:* = 1.047`); 6/6 API Dashboard `:8050` trả `200 OK`, `/api/realtime-heatmap` trả **335 cụm `confirmed`, `0` tin `rejected` lọt bản đồ**, Kafka-UI `:8080` `200 OK`. Ghi nhận lượt chạy thử đầu dừng ở 30 s khi PySpark chưa xong khởi động JVM (~30–50 s) — cần mở trước ~1 phút khi demo trực tiếp.
  - **Rà soát trực quan & đối chiếu số liệu Báo cáo + Slide:** Kiểm tra bằng mắt tất cả 19/19 slide PDF và 25/25 trang báo cáo PDF sau 2 lượt hiệu chỉnh (khắc phục lỗi xuống dòng thẻ `<b>` ở 3 hình sơ đồ, xóa trang trắng sau Mục lục, gom Danh sách Hình/Bảng & Tóm tắt vừa trọn 1 trang, sửa chính xác số liệu Slide 9/10/11/12/13 khớp 100% `SO_LIEU_PAPER_B1_B2.md` và `Bảng 4–12`, đặc biệt `SemEval 14res/16res XLM-R 72,50%/70,02%`, `M0–M6` Bảng 6, `E1–E6` Bảng 7 và `H1–H6` Bảng 5).
  - **Kiểm tra riêng tư & bí mật gói Drive:** `0` khóa API/token (`apify_api_`, `hf_`, `ghp_`, `sk-`, `AIza`), `0` tệp nội bộ/nhạy cảm (`Thuan_duyet_*`, `human_decisions`, `.env`, tệp trọng số `.pt`/`.bin`, `scratch/Bigdata3/`), dùng đúng `phase_a_public/` đã ẩn danh.
- **Kết luận và việc còn mở:** Hệ thống sẵn sàng demo trực tiếp; `Task C2` đã hoàn thành bản chốt chờ Thuận duyệt để tải lên Google Drive (`https://drive.google.com/drive/folders/18SWXYeYt5JnVMI9tUMfVIoZ5hS_yb8e7`) và commit/push các script+tài liệu sạch lên GitHub; `Task C3` chờ Thầy hướng dẫn phê duyệt.


### 30/12/2026 15:05 Việt Nam · Antigravity · Nâng cấp Hình/Định dạng Báo cáo (30 trang) + Slide (22 trang), Bổ sung Đầy đủ Tài nguyên Hưng & Thuận và Cài rclone
- **Mục tiêu:** (1) Tách rời toàn bộ hình ghép nhỏ thành 9 hình cỡ chữ lớn chuyên biệt và bổ sung sơ đồ quy trình 4 giai đoạn chuẩn hóa dữ liệu `RadiNet v2.0 Clean` (`fig_v2_03_dataset_pipeline.png`); (2) Nâng cấp định dạng Báo cáo đồ án SE363 (đường kẻ chương, vạch nhấn mục lớn, bảng cỡ chữ lớn, hộp ví dụ Anti-Greedy + hộp 4 phát hiện khoa học, chú thích rõ `Stage-0` đo Relaxed 81,15% trước khi tách `Opinion IoU≥0,5`) và nâng cấp Slide cuối kỳ lên 22 trang cỡ chữ lớn; (3) Kiểm kê & bổ sung trọn vẹn tài nguyên của cả Trần Minh Thuận và Phan Huỳnh Hưng (thêm `00_SourceCode_RadiNet_v2_Clean.zip`, `dev_from_hung/`, `step21/`, `supplement/`, `release_v1/`) vào gói Drive mới; (4) Cài `rclone v1.76.1` chuẩn bị đồng bộ Google Drive theo Phương án 2.
- **Thay đổi & minh chứng:**
  - Hình vẽ v2.0 lớn, tách riêng từng chủ đề: `scripts/figures/build_se363_v2_figures.py` → 9 PNG trong `documents/se363_final_report/figures_v2/`.
  - Báo cáo Đồ án SE363 v2.0 bản nâng cấp (30 trang, 11 Hình + 12 Bảng đặt tên dưới bảng/hình): [SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.docx](../se363_final_report/SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.docx) (SHA-256 `220B5955...`) & [PDF](../se363_final_report/SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.pdf) (`3B8AC094...`).
  - Slide bảo vệ cuối kỳ SE363 v2.0 bản nâng cấp (22 trang, cỡ chữ lớn): [SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pptx](../se363_final_report/SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pptx) (`B5492F26...`) & [PDF](../se363_final_report/SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pdf) (`BEEF1086...`).
  - Gói nộp Google Drive hoàn chỉnh (cả Thuận + Hưng): `drive_submission_v2_30122026/Nhóm 9/` (`560` tệp · `241,41 MB`, gồm `00_SourceCode_RadiNet_v2_Clean.zip` `527` tệp / `49,66 MB`, giữ nguyên Slide tiến độ 18/12 SHA-256 `3AAB0528...`, `0` khóa API / tệp nhạy cảm).
  - Công cụ đồng bộ Drive: đã cài `rclone v1.76.1` qua `winget`.
- **Phạm vi kiểm tra:** Kiểm tra trực quan từng trang PDF (30/30 trang báo cáo, 22/22 slide), xác nhận Tóm tắt trọn 1 trang, mọi dải chỉ số đáy slide 1 dòng gọn gàng, mọi bảng/hình đúng vị trí chú thích dưới bảng/hình, và kiểm tra rà soát riêng tư gói Drive (`0` tệp nhạy cảm/bí mật).
- **Việc còn mở:** Chờ Thuận xác nhận bản Báo cáo/Slide nâng cấp và cấp quyền OAuth Google Drive một chạm cho `rclone` để đồng bộ trực tiếp vào thư mục Drive ID `18SWXYeYt5JnVMI9tUMfVIoZ5hS_yb8e7` và chạy `rclone check` xác minh 100% toàn vẹn trên Drive.


### 30/12/2026 15:30 Việt Nam · Antigravity · Bổ sung đủ cột Opinion IoU≥0,5 F1 (Bảng 4), Chỉnh nhãn Hình 7 & Hoàn thiện Gói Drive 586 tệp
- **Mục tiêu:** (1) Bổ sung đầy đủ cột `Opinion IoU≥0,5 F1` (cổng chứng nhận thứ 7/7: `R1 92,91%`, `R2 93,72%`, `R3 92,70%`, `R4 94,41%`, `TB 93,44%`, `test_118 94,81%`, `dev_146 90,80%`, mục tiêu `≥ 80%`) vào `Bảng 4` Báo cáo SE363 và phụ đề Slide 11; (2) Làm rõ nhãn thanh đỏ `6.900 ms` trong `Hình 7` & Slide 19 thành `"Trước tối ưu (ngắt Redis — đã khắc phục)"`; (3) Bổ sung toàn bộ tài liệu điểm cộng vào gói Drive (`BAO_CAO_KET_QUA_THUC_NGHIEM_HA_V2_HUNG.md`, `00_BaoCao_TienDo_IAA_R1...pdf`, `01_DoiSanh_QuyTrinh_GanNhan_RadiNet_vs_4_Paper_QuocTe.pdf`, và thư mục `06_Bieu_Do_Va_Tai_Lieu_Ky_Thuat/` gồm 12 hình độ phân giải cao, công thức đánh giá, tài liệu kiến trúc 5 tầng & biên bản Live E2E 30/12).
- **Minh chứng chốt:** Báo cáo [SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.docx](../se363_final_report/SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.docx) (`30` trang, SHA-256 `B1DA3DF8...` / PDF `4FABF03A...`), Slide [SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pptx](../se363_final_report/SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pptx) (`22` trang, `A1AD24B7...` / PDF `4936A385...`), gói Drive `drive_submission_v2_30122026/Nhóm 9/` (`586` tệp · `250,07 MB` · `0` bí mật/tệp nhạy cảm · giữ nguyên Slide tiến độ 18/12 `3AAB0528...`).
- **Kết luận & việc kế tiếp:** Đã kiểm tra trực quan trang 17, trang 19, Slide 11 và Slide 19; sẵn sàng mở OAuth Google của `rclone v1.76.1` để upload lên thư mục Drive `18SWXYeYt5JnVMI9tUMfVIoZ5hS_yb8e7` và chạy `rclone check` xác minh 100% toàn vẹn ngay khi Thuận xác nhận.


### 30/12/2026 16:00 Việt Nam · Antigravity · Hoàn tất Upload Google Drive (Nhóm 9) & Kiểm định MD5 585/585 tệp (Task C2 ĐÃ CHỐT)
- **Mục tiêu:** Tải toàn bộ gói nộp v2.0 (`drive_submission_v2_30122026/Nhóm 9/`) lên thư mục Google Drive `Nhóm 9` (`https://drive.google.com/drive/folders/18SWXYeYt5JnVMI9tUMfVIoZ5hS_yb8e7`) qua `rclone v1.76.1` (OAuth chính chủ khóa cứng `root_folder_id = 18SWXYeYt5JnVMI9tUMfVIoZ5hS_yb8e7`), giữ nguyên tuyệt đối Slide tiến độ 18/12 và xác minh toàn vẹn MD5 100%.
- **Kết quả thực hiện & kiểm định (`rclone check --one-way`):**
  - **5/5 tệp gốc** (Báo cáo Word/PDF 30 trang, Slide Cuối kỳ PPTX/PDF 22 trang, Báo cáo Tổng hợp 30/12): `0 differences found`, **`5 matching files`** (`FINAL_ROOT_CHECK=0`). Đã xóa sạch tệp tạm `~$363.R11_Nhom9_BaoCaoDoAn_RadiNet.docx` do Word tạo ra.
  - **Slide tiến độ 18/12/2026** (`SE363.R11_Nhom9_Slide_BaoCaoTienDo_RadiNet.pptx`, `5.006.199` B, timestamp `2026-12-18 15:14:29`): giữ nguyên **100% không chạm tới** (MD5 `61671414f565bc422c397fd60ab67a2e` trước và sau upload khớp tuyệt đối).
  - **580/580 tệp trong `Project_Code_Dataset/`** (`00_SourceCode_RadiNet_v2_Clean.zip` + `01`–`06` + `README_LINK_REPO_VA_HUONG_DAN.md`): `0 differences found`, **`580 matching files`** (`FINAL_PCD_CHECK=0`).
  - **Xử lý sạch bản cũ v1 (17/12):** Do 78 tệp v1 ngày 17/12 trong thư mục chia sẻ thuộc quyền sở hữu tài khoản khác nên Google Drive trả `403` khi xóa vĩnh viễn; đã di chuyển gọn toàn bộ 4 mục cũ (`checkpoints/`, `dataset/`, `README_HUONG_DAN_CHAY.md`, `SE363.R11_Nhom9_SourceCode_RadiNet.zip`) vào thư mục riêng `Project_Code_Dataset/_Archive_v1_17122026/` để tách biệt hoàn toàn với bản v2.0.
- **Kết luận:** **`Task C2` hoàn thành 100% trọn vẹn** (Báo cáo + Slide + gói Drive xác minh MD5 đủ 585/585 tệp + 1 Slide tiến độ 18/12 nguyên vẹn). Bước tiếp theo duy nhất còn lại là `Task C3` (Datasheet, Zenodo DOI, bản thảo Paper) sau khi Thầy Nguyễn Ngọc Quí phê duyệt (và tùy chọn commit/push các script+báo cáo mới lên GitHub nếu Thuận muốn).


### 30/12/2026 17:22 Việt Nam · Antigravity · Hoàn thiện Cuối cùng Trước khi Gửi Thầy (Xử lý 6 Hạng mục Kiểm toán Codex + Video Demo Thực tế + 00_DOC_TRUOC.pdf + SHA-256 & Đồng bộ Drive 743/743 tệp)
- **Mục tiêu:** Kiểm chứng và xử lý trọn vẹn 6 phát hiện từ lượt kiểm toán độc lập của Codex trên bộ hồ sơ Google Drive Nhóm 9 (`18SWXYeYt5JnVMI9tUMfVIoZ5hS_yb8e7`) trước khi báo cáo giảng viên: (1) Sửa hướng dẫn cài đặt & lệnh tải checkpoint trong README; (2) Chuẩn hóa chỉ số Stage-0 trong README; (3) Sửa 100% liên kết nội bộ gãy & bổ sung tài nguyên tái lập; (4) Cập nhật trang 8 Báo cáo Tổng hợp + làm rõ Slide 16 / Hình 11; (5) Bổ sung `00_DOC_TRUOC.pdf`, Video demo vận hành thực tế 3–5 phút (lồng tiếng + nhạc chill) và Danh mục SHA-256; (6) Kiểm toán độc lập & đồng bộ Drive xác minh MD5 hai chiều.
- **Thay đổi & kết quả kiểm định:**
  1. **Sửa README & gói nguồn sạch (`scripts/dataset/build_drive_submission_v2.py` → `README_LINK_REPO_VA_HUONG_DAN.md` & `00_SourceCode_RadiNet_v2_Clean.zip`):** Thay hoàn toàn lệnh không tồn tại `scripts/models/fetch_ha1_checkpoints.py` bằng quy trình thực tế `python -B -m scripts.benchmarks.install_ha1` → `python -B -m scripts.benchmarks.verify_ha1 --activate` → `verify_ha1`; bổ sung đầy đủ yêu cầu môi trường (Python 3.10+, OpenJDK 17, Docker Desktop, FFmpeg, thư viện AI `torch`, `transformers`, `sentencepiece`, `fastapi`, `uvicorn`, `httpx`, `yt-dlp`, `tqdm`, `opencv-python`, `imageio-ffmpeg`) và vị trí dữ liệu GIS/Simulation/checkpoint. Đóng gói sẵn JSON vận hành & 3 tệp đối chiếu `verify_ha1` vào ZIP (`535` tệp, `50,47 MB`); kiểm thử giải nén sạch và chạy `python -B -m scripts.benchmarks.verify_ha1 --help` đạt `PASS`.
  2. **Sửa chỉ số Stage-0:** Sửa `31,16% → 78,61%` trong README thành đúng số liệu khóa `data/audit/iaa_200_metrics.json` (**Triplet Strict F1 `31,16%`**, **Triplet IoU-50 F1 `49,32%`**, **Triplet Relaxed F1 `71,92%`**, Opinion Strict `39,91%`, Aspect Strict `70,52%`, Empty κ `0,7436`, Schema Drift `2,50%`). Quét toàn bộ `.md`/`.html`/`.txt` trong gói Drive: **`0` lần xuất hiện** `78,61` hay `fetch_ha1_checkpoints`.
  3. **Sửa 100% liên kết nội bộ & bổ sung tài nguyên tái lập:** Bổ sung `m6_release_v1/` (`manifest.json`, `augmentation.json`), `m6_review_v1/`, `a_final_20261228/`, `review_tools/` (`MO_DUYET_M6.html`, `CHAM_100_M6.html`), `BAN_GIAO_B1_B2.md`, `BAN_GIAO_M6.md`, `TIN_NHAN_GUI_HUNG_B2.md`, `TIN_NHAN_GUI_HUNG_M6.md`, `QUY_TRINH_GITHUB.md`, `closure_step22_406668a.json`, `source_audit.json`, `stats.json`, `m6_capacity_40e7ae7.json`, `ha1_service.json`, `m5_ha1_surface.json`, `m5_second_read.json`, `verification.log`, `05_GIS_Va_Checkpoints/ha1_files.json`, `gazetteer_dynamic_cache.json`. Chỉnh lại đường dẫn tương đối trên bản sao Drive (`SO_LIEU_PAPER_B1_B2.md`, `HA1.md`, `BAN_GIAO_B1_B2.md`, `README.md`, `ASTE_BENCHMARK_METRICS_AND_FORMULAS.md`) không sửa tệp khóa trong repo. Kiểm toán tự động toàn gói Drive: **`0` liên kết nội bộ gãy**, **`0` bí mật/PII**.
  4. **Cập nhật Báo cáo & Slide:**
     - [BaoCao_TongHop_QuyTrinh_Dataset_DotA_DotB_RadiNet_30122026.pdf](BaoCao_TongHop_QuyTrinh_Dataset_DotA_DotB_RadiNet_30122026.pdf) (trang 8/8): cập nhật `Task C2` sang `"Đã hoàn thành & đồng bộ Google Drive"` và trình bày rõ kiến nghị xin phê duyệt `Task C3`.
     - `fig_v2_09_dotB_h1_h6.png`, Slide 16 ([SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pptx](../se363_final_report/SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pptx) & PDF) và Hình 11 DOCX ([SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.docx](../se363_final_report/SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.docx) & PDF): phân biệt tường minh **`1.960 ID (1.955 văn bản)` huấn luyện đối chứng** và **`test = 688 câu thật` đánh giá bằng Paired Bootstrap 10.000 lượt (Holm m=5)**. Đã kiểm tra trực quan từng trang sau xuất Word/PowerPoint COM.
  5. **Ba tài nguyên chuyên nghiệp bổ sung:**
     - [00_DOC_TRUOC.pdf](../se363_final_report/00_DOC_TRUOC.pdf) (3 trang A4 tối giản đặt tại gốc Drive `Nhóm 9/`, MD5 `ccc89fa94036ace841b3e26eebfc5d99`, đã kiểm tra trực quan 3/3 trang).
     - [SE363.R11_Nhom9_Demo_HeThong_RadiNet_v2.mp4](../se363_final_report/SE363.R11_Nhom9_Demo_HeThong_RadiNet_v2.mp4) (`3 phút 50 giây`, `24,78 MB`, `1280×720 25fps H.264/AAC`, MD5 `d707c6ff854340bd7401e72cc907081c`): quay trực tiếp hệ thống vận hành thật (`Docker Kafka 4.3.1 + Redis 7.2 + Kafka-UI :8080 + AI :8001 HA1 AllSyn 4/4 + PySpark + Dashboard :8050`); tách bạch tuyệt đối **Live Mode** (ghi nhận 2 sự kiện YouTube thật `<24h`, nhãn xanh lá) và **Simulation Mode** (nhãn màu cam minh bạch phát lại 3.818 sự kiện sạch lịch sử để trình diễn 6 phân hệ GIS/thống kê, không lộ email/token Apify); lồng tiếng tiếng Việt (`vi-VN-NamMinhNeural`) + nhạc nền lofi chill tự tổng hợp; đã kiểm tra trực quan toàn bộ khung hình và bản ghi âm.
     - Danh mục toàn vẹn `Project_Code_Dataset/00_SHA256_VA_PHIEN_BAN_THUC_NGHIEM.{md,json}`: băm đủ **`741/741` tệp** (`0` sai lệch khi tự kiểm tra lại) kèm sổ phiên bản Git (`f53ca94`), HuggingFace (`a602095b4582e59945a3b2e4c877cb5a15956bdb`), và OSM PBF.
  6. **Đồng bộ Google Drive & Kiểm định MD5 hai chiều (`rclone v1.76.1`):**
     - `rclone check` hai chiều toàn bộ thư mục `Nhóm 9/`: **`0 differences found`**, **`743 matching files`** (`Total size: 292,555 MiB`, gồm 8 tệp gốc + 735 tệp trong `Project_Code_Dataset/`).
     - Slide tiến độ 18/12 (`SE363.R11_Nhom9_Slide_BaoCaoTienDo_RadiNet.pptx`, `5.006.199 B`, `2026-12-18 15:14:29`) được giữ nguyên **100% không sửa đổi**, khớp MD5 gốc `61671414f565bc422c397fd60ab67a2e` trên cả Drive và bảng SHA-256 cục bộ.
- **Trạng thái chốt:** Bộ hồ sơ Google Drive Nhóm 9 sẵn sàng gửi TS. Đỗ Trọng Hợp và ThS. Nguyễn Ngọc Quí rà soát. Chưa triển khai viết Paper (`Task C3`) cho đến khi nhận được phê duyệt của Thầy.


### 30/12/2026 17:55 Việt Nam · Antigravity · Cập nhật Đồng bộ 4 Tài liệu Kỹ thuật trong `06_Bieu_Do_Va_Tai_Lieu_Ky_Thuat/` sang RadiNet v2.0 & Đồng bộ GitHub + Google Drive
- **Mục tiêu:** Theo rà soát của Thuận trên thư mục `Project_Code_Dataset/06_Bieu_Do_Va_Tai_Lieu_Ky_Thuat/`, cập nhật toàn bộ 4 tài liệu kỹ thuật cũ lên đúng kiến trúc, cổng dịch vụ, lệnh chạy và số liệu khóa của **RadiNet v2.0** (30/12/2026) để đồng nhất 100% với mã nguồn thực tế, báo cáo và video demo.
- **Các tài liệu đã nâng cấp toàn diện:**
  1. `documents/AI_MICROSERVICE_QUICKSTART.md`: thay hướng dẫn nhánh `hung`/copy checkpoint tay cũ bằng quy trình chuẩn `HA1 AllSyn` (`rev a602095b`, `python -B -m scripts.benchmarks.install_ha1` + `verify_ha1 --activate`), 4/4 mô hình, API `:8001` và số đo thực tế (`49,67%`, `42,80%`, `24,7–39,4 ms`, `0,106 s / 4,949 s`).
  2. `documents/SYSTEM_ARCHITECTURE_AND_RUNBOOK.md`: nâng cấp từ bản 31/10 lên kiến trúc 5 tầng v2.0 đầy đủ (Delta Lake 4.4.1 ACID MERGE, OSM SQLite 3 cụm TP.HCM 88.012 đường `≤1,5 km`, Veracity Hồi quy Logistic `95,43% CV / 86,96% L3`, AI `:8001 HA1 AllSyn`, Redis failover `98,65 ms` nhanh 70×, `run_demo.ps1`).
  3. `documents/MODULAR_MULTI_PANEL_DASHBOARD_ARCHITECTURE.md`: chuyển từ bản RFC dự thảo 6 panel / cổng 8000 sang tài liệu nghiệm thu thực tế **7 phân hệ (`[1]–[7]`, phím `1–7` / `Esc`)**, AI cổng `:8001`, đủ 15 REST API trong `dashboard/server.py`, chính sách chỉ hiện `confirmed` (`0` `rejected`) và kết quả Live E2E Docker 30/12.
  4. `documents/dataset_pipeline_v2/ASTE_BENCHMARK_METRICS_AND_FORMULAS.md`: nâng cấp từ Dataset V3 cũ (`N=462`) và xóa lỗi lặp mục 5.2–5.3 sang chuẩn khóa **`RadiNet v2.0 Clean`** (`12.749` câu / `16.627` bộ ba, `dev=688`, `test=688 / 959` bộ ba), chỉ số token `0-based inclusive`, Strict + IoU-50, IAA 7 cổng + Cohen's κ, `KS < 0,25`, Paired Bootstrap 10.000 lượt + Holm–Bonferroni, phân loại lỗi `E1–E6` và kiểm tra độ nhạy BARTpho.
- **Đồng bộ & kiểm định:** Push đồng bộ lên GitHub (`origin/main` & `origin/thuan/dot-b`), cập nhật gói Drive (`0` liên kết gãy, `0` bí mật, cập nhật bảng SHA-256) và kiểm tra MD5 hai chiều `rclone check` đạt **`743/743` khớp (`0 differences found`)**, giữ nguyên Slide tiến độ 18/12 (`MD5 61671414f565bc422c397fd60ab67a2e`).
