# RadiNet · Duyệt M1–M5 và bàn giao bằng GitHub

## Thuận chấm phiếu

Dùng đúng phiên bản cdf75a6de13a7f86. Hoàn thành đủ 100 câu mỗi bộ, không tự đổi những quyết định đã chấm sau khi thấy dự đoán mô hình. Nếu đồng ý với mô tả trên phiếu thì xác nhận phương án. Tải JSON, đặt bản cuối cùng vào thư mục thu_nhan_json cùng cấp với tệp này. Giữ các bản tải dở ở nơi khác. Không đẩy phiếu riêng và ghi chú lên GitHub.

## Cách tính

Tỷ lệ chấp nhận có hỗ trợ bằng số câu Thuận đánh dấu Đạt chia 100 cho từng phương pháp. Mỗi mẫu có gợi ý và có chức năng duyệt theo nhóm, nên đây là một người chấm có hỗ trợ. Không phải đánh giá mù, không tính hệ số đồng thuận giữa hai người. Chỉ tính tỷ lệ khi có đủ 500 quyết định. Tỷ lệ gộp 500 câu có trọng số ngang nhau giữa năm phương pháp, không đại diện cho tỷ lệ theo tổng số câu sinh.

Giữ riêng kết quả từng người chấm và kiểm tra tự động. Mẫu khảo sát được rút trước lượt lọc chất lượng bổ sung. Tỷ lệ của Thuận vẫn tính trên 100 câu mỗi bộ kể cả câu bị loại bằng luật sau đó. Bộ huấn luyện loại hợp của hai danh sách, mỗi câu bị loại một lần. Câu ngoài mẫu không được tính là đã chấm tay. Chạy lại kiểm tra chỉ số, KS và bất biến dev/test sau khi lọc.

## M5

Tên dùng cho bản hiện tại là “Sinh câu bằng mô hình ngôn ngữ và kiểm tra bằng quy tắc, có đối chiếu BARTpho”. Mục tiêu là sinh cả câu nhiều địa danh với sắc thái khác nhau và câu không có bộ ba. Giữ 126 câu đầu vào trong scripts/dataset/phase_b_m5.txt, gồm nhãn được đánh dấu sẵn. Bộ quy tắc kiểm tra độ dài, giao nhau và tín hiệu ngôn ngữ, giữ 124 câu gồm 10 câu rỗng. Không có thí nghiệm tách riêng hiệu quả của bước tự phản biện. Không mô tả đây là hai LLM độc lập gán nhãn hay tự phản biện nhiều vòng.

BARTpho đọc văn bản trần của 126 câu, không nhận nhãn hay quyết định của Thuận. So sánh tập bộ ba theo chuỗi, chuẩn hóa Unicode, khoảng trắng và hoa thường. Đây là phép đối chiếu riêng, không phải Strict F1 theo chỉ số từ. BARTpho là một kiến trúc cũng dùng trong thí nghiệm sau. Không dùng dự đoán của nó để xóa mẫu, sửa nhãn hoặc chọn tỷ lệ M6. Không dùng điểm khớp để suy ra độ chính xác nhãn. Xem m5_second_read.json và m5_disagreements.json. Không công bố trọng số mô hình. Tệp trọng số cục bộ không nằm trong Git, có mã băm để đối chiếu.

## Quy trình kỹ thuật thay cho ZIP

Chạy từ gốc dự án trong .venv ở nhánh thuan/dot-b. Không chạy lại lệnh tạo phiếu khi đang chấm. Đọc điểm từ một tệp duy nhất trong thư mục nhận, sau đó tạo bản phát hành mới khi có xác nhận phương án.

```
python -B -m scripts.dataset.phase_b_human
python -B -m scripts.dataset.phase_b_human --release results/v2_experiments/phase_b/release_v1
```

Kiểm tra dữ liệu liên hệ và bí mật trước push. Dùng danh sách tệp tường minh, không git add toàn bộ. GitHub chỉ cần phần bổ sung đã kiểm tra, manifest, quy trình, mã nguồn liên quan và kết quả tổng hợp. Không push ZIP, bản chép train/dev/test, nội dung riêng tư hay ghi chú. Tránh dùng gói pilot và lệnh phase_b_pilot để chạy chính thức sau khi có phiếu. Hưng lấy đúng commit phát hành trên GitHub, tạo lại các tập từ M0 bằng lệnh sau.

```
python -B -m scripts.dataset.phase_b_human --restore results/v2_experiments/phase_b/release_v1 --output data/processed/thu_nhan_b_v1
```

Hưng chạy PhoBERT và BARTpho cho từng bộ, cùng seed, giao thức và M0. Lưu băm train và commit phát hành. M1 lọc là nhánh mới, không thay điểm Expert Đợt A. M2 ngắn là biến thể. Báo số lượng câu thêm do khác quy mô, không quy toàn bộ chênh lệch cho riêng phương pháp. Hưng đưa 10 tệp dev vào nhánh hung/dot-b, tên {phobert_base_v2|bartpho_syllable}_{m1|m2_short|m3|m4|m5}_dev_pred.txt. Không đẩy nguyên văn câu có thông tin liên hệ lên kho công khai. Có thể trao đổi dự đoán theo mã băm và khôi phục cục bộ từ dev như quy trình T-A3.

Sau khi fetch, đối chiếu commit và khôi phục dev tại máy Thuận mới chạy bước M6. Không chạy trên dữ liệu pilot. Lệnh tạo thử nghiệm từ đúng bản đã duyệt.

```
python -B -m scripts.dataset.phase_b_human --restore results/v2_experiments/phase_b/release_v1 --dev-dir results/v2_experiments/phase_b/dev_from_hung --output results/v2_experiments/phase_b/m6_reviewed
```

Chỉ chọn bằng dev. Nếu thiếu câu không trùng hoặc KS không đạt, ghi nhận cấu hình bị chặn. Sinh thêm theo nguồn thắng trước khi chạy tỷ lệ còn thiếu. Duyệt mẫu M6 riêng.
