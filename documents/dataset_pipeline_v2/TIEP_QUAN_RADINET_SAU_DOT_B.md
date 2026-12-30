# Tiếp quản RadiNet sau Đợt B · Thuận và Hưng

Lượt đầu chỉ đọc và đối chiếu tại D:\SE363_RAWDATA. Giữ nguyên Git, Docker, mã nguồn và dữ liệu. Đợi Thuận giao việc trước khi triển khai Đợt C.

## Trình tự đọc

1. Đọc `AGENTS.md` ở gốc dự án và mục cuối [nhật ký bàn giao](NHAT_KY_BAN_GIAO_RADINET.md). Sau đó đọc từ đầu theo trình tự Đợt A đến hết B, đặc biệt các mục 29–30/12/2026. Đối chiếu với phiên Bigdata2 nếu có quyền truy cập. Nêu rõ phần nào chưa đọc được.
2. Đọc [lộ trình](HUONG_DAN_LO_TRINH_GAN_NHAN_VA_SUA_DO_AN_THEO_GOP_Y_THAY.md) và [kế hoạch](KE_HOACH_THUC_HIEN_GIAI_DOAN_8_10_THUC_NGHIEM_VA_CHAY_MODEL.md), gồm cả các phụ lục cuối file. Đối chiếu góp ý của thầy, phân công, báo cáo chốt và các thay đổi đã được Thuận duyệt. Khi ô tiến độ cũ chưa cập nhật, xem biên bản nghiệm thu theo ngày.
3. Xem `git status -sb`, `git log --oneline --all`, `git show --stat` theo các mốc bên dưới và `git diff --name-status 50d857b..e6208e5`. Đọc cả phần bổ sung tại máy sau e6208e5. Giữ nguyên các tệp trạng thái crawler.
4. Đọc [sổ số liệu Paper](../../results/v2_experiments/phase_b/SO_LIEU_PAPER_B1_B2.md) và [quy trình GitHub](../../results/v2_experiments/phase_b/QUY_TRINH_GITHUB.md). Theo các liên kết đến JSON, CSV, mã nguồn và báo cáo. Phân biệt train, dev và test.

## Hồ sơ trong results/v2_experiments/phase_b/

| Phạm vi | Tệp cần đọc | Nội dung đối chiếu |
|---|---|---|
| Đợt A | Nhật ký, báo cáo chốt và mã nguồn liên kết, `HA1.md`, `ha_inventory.json`, `ha_scores.json`, `ha1_e2e.json` | T-A1–A3, H-A1–A3, nâng cấp hệ thống, checkpoint đã tích hợp, Docker và kết quả vận hành |
| 2.1 và 2.2 | `step21/`, `BAN_GIAO_B1_B2.md`, `release_v1/`, `benchmark_m1_m5/`, `verified_m1_m5_40e7ae7.json`, `BAN_GIAO_M6.md`, `m6_review_v1/`, `m6_release_v1/`, `benchmark_m6/`, `closure_step22_406668a.json` | Tập 688 câu, đối chứng, M1–M6, thay đổi M2 và M5, mẫu số tỷ lệ M6, tách đánh giá tự động với mẫu người chấm 500 và 100 câu, Bảng 6 |
| 2.3 | `sanity_check_semeval/`, `step23_thuan/audit.json`, `step23_thuan/Bao_cao_2_3.pdf`, CSV và hình cùng thư mục | Phần Hưng kiểm tra SemEval, phần Thuận phân tích lỗi, Bảng 7–8 và Hình 2. Mốc 50d857b chốt 2.2–2.3 |
| 2.4 | `h24_v1/README.md`, `h24_v1/KET_QUA_THUAN.md`, `h24_v1/BAN_GIAO_H1_H6.md`, các JSON tại `h24_v1/`, `benchmark_h1_h6/summary.json` và 36 tệp đi kèm | Truy nguồn, gán nhãn H5, kiểm chứng H6, tài nguyên, huấn luyện, chấm độc lập, Bảng 5, Bootstrap và Holm |

## Công việc ngày 30/12

- **Thuận · bd1093e, 473f62a, edf056b.** Đọc `scripts/dataset/step24_*.py`, `scripts/eval/check_step24.py`, `scripts/eval/audit_step24_run.py`, `tests/test_step24.py`. Trong 2.500 ID nguồn có 1.960 train, 265 dev, 275 test. Thuận đã duyệt 1.960/3.544 thay cho 2.027/3.477. Giữ 688 dev và 688 test. Phân biệt dòng và văn bản duy nhất, lưu ý 79 văn bản giao với H2. Đối chiếu 1.960 yêu cầu đầu, 496 lượt đọc lại, 61 lượt ràng buộc, ba phản hồi đạt giới hạn, dòng rỗng, token, thời gian và phí API. Strict F1 17,44% và 19,44% đo độ khớp nhãn H5 và H6 với H4 trên train.
- **Hưng · 370dbd8.** Đọc script worker, stamp và tổng hợp H1–H6. Chỉ đọc `scripts/eval/stamp_phase_b_h24.py` vì có thao tác xóa trọng số. Hai mô hình × sáu nhánh, seed 42, ba lần thử Optuna mỗi lượt. Theo biên bản, Hưng đã ghi mã băm rồi xóa trọng số H1–H6. Chưa xác nhận bản sao riêng. Phân biệt với checkpoint vận hành Đợt A.
- **Hậu kiểm · e6208e5.** Đọc `scripts/eval/audit_table5.py` và `results/v2_experiments/phase_b/h24_v1/audit_table5.json`. Đã khớp 37 tệp, 16.512 dòng dự đoán, 120 giá trị và 70 phép so sánh. H1 trên test đạt Strict F1 47,42% với PhoBERT và 43,17% với BARTpho. Phân tích bổ sung tính 161 bộ ba chưa ánh xạ thành dự đoán sai giữ nguyên thứ hạng sáu nhánh. Bootstrap và Holm áp dụng cho cách chấm chính. Đối chiếu tác động của nhãn người và Verifier cho từng mô hình.

## Phản hồi đầu tiên cho Thuận

Tóm tắt bằng tiếng Việt, kèm bảng theo bước. Nêu người phụ trách, đầu vào, phương pháp, thay đổi đã duyệt, số đo kèm mẫu số, tệp minh chứng và trạng thái. Phân biệt phần đã đọc, phần tự xác minh và phần chưa truy cập được. Nếu gặp khác biệt, nêu đường dẫn và phiên bản. Chỉ ra nguồn dùng cho đồ án và Paper. Đọc mục 4 của kế hoạch rồi trình bày thứ tự công việc Đợt C cho Thuận và Hưng. Dừng tại đây.

Đợt B đã chốt phần thực nghiệm. Khi được giao triển khai, làm trọn phạm vi đến bước kiểm thử và bàn giao. Ghi nối tiếp nhật ký và hai tài liệu theo AGENTS.md, giữ cả lượt không đạt. Tôn trọng nội dung Antigravity đã viết và số liệu khóa. Chỉ sửa khi Thuận đồng ý.
