# Kiểm tra checkpoint HA1 AllSyn

Bản cài dùng [hai thư mục best của Hưng tại phiên bản cố định](https://huggingface.co/RyanWithIT/radinet-v2-ha-checkpoints/tree/a602095b4582e59945a3b2e4c877cb5a15956bdb). Đối chiếu 14 tệp với [danh mục](../../../scripts/benchmarks/ha1_files.json). PhoBERT dùng epoch 22. BARTpho dùng epoch 25, 4 beam, tối đa 216 token đầu ra và cho phép lặp lại địa danh. Hai mô hình đã huấn luyện trên AllSyn ở Đợt A. Hưng huấn luyện M1–M5 độc lập theo [bản bàn giao](BAN_GIAO_B1_B2.md).

## Cài đặt trên máy khác

Chạy từ gốc dự án trong môi trường AI của RadiNet. Cần khoảng 1,1 GB cho cặp checkpoint. Lệnh đầu chỉ tải và kiểm tra. Lệnh thứ hai chỉ bật sau khi đối chiếu đúng 16 câu dev đầu và gọi thành công cả hai API văn bản. Lệnh cuối kiểm tra lại trong tiến trình mới.

```bash
python -B -m scripts.benchmarks.install_ha1
python -B -m scripts.benchmarks.verify_ha1 --activate
python -B -m scripts.benchmarks.verify_ha1
```

Dịch vụ đọc cấu hình khi khởi động. Khi có biến môi trường `AI_PHOBERT_CHECKPOINT_DIR` hoặc `AI_BARTPHO_CHECKPOINT_DIR`, cấu hình thủ công được ưu tiên và tính năng tự chọn cặp HA1 tắt. Khi dùng mặc định, kiểm tra trường `ha1_revision` của `/health` sau khi khởi động. Có thể tắt bằng cách đổi tên tệp `active.json` trong thư mục phiên bản dưới `AI/local_ha/` rồi khởi động lại. Các checkpoint cũ vẫn ở vị trí ban đầu.

## Tái lập phép đối chiếu

[Kiểm tra dịch vụ](ha1_service.json) ghi các yêu cầu văn bản có đầu ra trực tiếp khác rỗng trong 8 câu dev đầu. [Đối chiếu 688 câu dev](ha1_dev.json) so từng bộ ba theo vị trí từ với dự đoán AllSyn của Hưng và tính F1 theo nhãn dev. [Đối chiếu 126 câu M5](m5_ha1_surface.json) so toàn bộ bộ ba theo văn bản đã chuẩn hóa. Phép so trên M5 phục vụ phân tích, không dùng để chọn hoặc sửa nhãn.

Hai lệnh sau ghi bằng chế độ tạo mới. Để tái lập khi đã có tệp kết quả, chọn đường dẫn đầu ra chưa tồn tại. Giữ nguyên bản đã công bố.

```bash
python -B -m scripts.benchmarks.replay_ha1_dev --output dev_replay_local.json
python -B -m scripts.benchmarks.check_m5_ha1 --output m5_replay_local.json
```
