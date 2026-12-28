# RadiNet · Số liệu dùng viết đồ án và bài báo · Bước 2.1–2.2

**Bản dữ liệu đã duyệt** là [release_v1](release_v1/manifest.json), commit `6405f78`. [Hướng dẫn dựng lại dữ liệu](BAN_GIAO_B1_B2.md) dành cho người chạy mô hình. Các báo cáo pilot và phiếu trắng chỉ mô tả thời điểm trước khi chấm.

## 1. Vì sao cần làm giàu dữ liệu?

Bước 2.1 đối chiếu [16 tệp dự đoán](source_audit.json) trên cùng 688 câu test thật với 959 bộ ba. Mỗi bộ ba gồm địa điểm, cụm từ mô tả và sắc thái. Phải khớp cả ba thành phần và vị trí trong câu mới được tính đúng. Có 761 bộ ba mô tả tình trạng bất lợi (NEG), 132 trung tính (NEU) và 66 tích cực như nước đã rút (POS).

Bảng dưới lấy 8 hệ thống trước khi làm giàu dữ liệu. Nhóm câu dài có 168 câu từ 40 token trở lên, nhóm ngắn có 520 câu còn lại. Token ở đây là đơn vị tách bằng khoảng trắng của bộ dữ liệu. F1 tính trên các bộ ba trong từng nhóm. Không lấy trung bình cộng hai cột để suy ra F1 chung.

| Hệ thống | F1 chung (%) | F1 POS (%) | F1 câu ngắn (%) | F1 câu dài (%) | Tỷ trọng lỗi E1 (%) |
|:---|---:|---:|---:|---:|---:|
| bilstm_crf | 42,66 | 24,24 | 45,64 | 37,15 | 47,93 |
| ensemble_phobert_bartpho | 46,21 | 29,47 | 49,39 | 40,12 | 47,91 |
| bartpho_syllable | 39,64 | 18,54 | 42,45 | 33,97 | 54,70 |
| heuristic | 18,56 | 18,27 | 19,91 | 16,20 | 68,81 |
| mt5_base | 45,00 | 29,31 | 46,46 | 42,02 | 50,83 |
| phobert_base_v2 | 45,87 | 30,00 | 49,59 | 38,93 | 50,72 |
| vit5_base | 45,21 | 25,42 | 48,25 | 38,71 | 52,23 |
| xlmr_base | 46,50 | 26,45 | 48,53 | 42,69 | 47,06 |

E1 là nhóm lỗi bỏ sót địa điểm, nhận thừa địa điểm hoặc xác định sai phạm vi tên địa điểm. E1 chiếm tỷ trọng cao nhất ở cả 8 hệ thống. Mẫu số cột cuối là tổng lượt lỗi E1–E6 của từng hệ thống. Một câu có thể chứa nhiều lỗi. Xem [cách chia nhóm độ dài](step21/length.json), [phân tích PhoBERT](step21/phobert_base_v2.md), [phân tích BARTpho](step21/bartpho_syllable.md) và [kết quả bổ sung](supplement/).

## 2. Dữ liệu dùng cho thí nghiệm Đợt B

Tập M0 gồm 5.504 câu huấn luyện thật. Mỗi phương pháp thêm câu vào M0 riêng, giữ nguyên 688 câu dev để chọn mô hình và 688 câu test để báo cáo. [Bảng chi tiết 5 phương pháp](BAN_GIAO_B1_B2.md) ghi số câu, mức chấp nhận và độ lệch phân phối độ dài cụm mô tả (KS).

| Bộ | Câu thêm | Tổng train | KS | Thuận chấp nhận trên 100 câu |
|:---|---:|---:|---:|---:|
| m1 | 1933 | 7437 | 0,2368 | 100 |
| m2_short | 93 | 5597 | 0,1959 | 100 |
| m3 | 121 | 5625 | 0,1799 | 95 |
| m4 | 126 | 5630 | 0,1214 | 99 |
| m5 | 123 | 5627 | 0,1904 | 99 |

Phiếu có gợi ý, một người quyết định trên 100 câu mỗi phương pháp. Có 493/500 câu được chấp nhận (98,6%). Trong số này 468 câu cũng vượt kiểm tra tự động. Ngoài mẫu có 1.928 câu qua kiểm tra tự động. Tổng số câu bổ sung phân biệt là 2.396. Quy mô các phương pháp khác nhau nên chênh lệch hiệu quả có thể liên quan cả số lượng lẫn cách sinh câu.

- **M1** lọc từ 2.483 câu Expert Đợt A với KS 0,2764. Kết quả mô hình của Expert Đợt A không đại diện cho M1 đã lọc.
- **M2** dùng biến thể cụm mô tả 2–6 token. Có 29/93 câu dùng cụm 2 token. Phương án 3–6 token ban đầu có KS 0,3786, vượt ngưỡng 0,25.
- **M3** thay địa danh cùng độ dài, giữ vị trí các nhãn. PhoBERT che 296/1.957 token ngoài nhãn (15,13%). Chỉ thay khi có từ phù hợp trong danh sách cho phép. Có 60/121 câu thay thêm từ ngữ cảnh.
- **M4** tạo câu từ bộ ba POS hoặc NEU có thật trong train. Kiểm tra lại cặp cụm từ và nhãn trong câu gốc.
- **M5** bổ sung các trường hợp nhiều địa điểm có trạng thái ngập khác nhau và các câu có danh sách nhãn rỗng. [Xem phương pháp và ví dụ](#m5).
- **M6** cần 10 đầu ra dev của hai mô hình trên M1–M5. Xếp hạng theo F1 bộ ba trung bình, dùng F1 POS khi bằng điểm. Với 5.504 câu thật, tỷ lệ 0,3 / 0,5 / 1,0 cần 1.651 / 2.752 / 5.504 câu thêm. Ba bộ lớn nhất hiện chỉ có 2.182 câu. Phải kiểm số câu phân biệt, KS và duyệt riêng 100 mẫu M6. Không nhân bản câu cho đủ tỷ lệ.

<a id="m5"></a>

**M5 · Sinh câu có kiểm soát và kiểm tra tính nhất quán của nhãn**

M5 tạo các tình huống trong đó nhiều địa điểm có thể có trạng thái ngập khác nhau ngay trong cùng một câu. Ví dụ, trong câu “Đường Nguyễn Văn Linh ngập sâu còn đường số 9 nước rút”, nhãn ghép “Đường Nguyễn Văn Linh” với “ngập sâu” (NEG) và “đường số 9” với “nước rút” (POS). Bộ dữ liệu cũng có những câu như “Chiều nay đội công ích thay nắp hố ga trước cổng trường”, với danh sách nhãn rỗng để mô hình học khi nào cần bỏ qua một thông tin không mô tả tình trạng ngập.

Mô hình ngôn ngữ sinh 126 câu kèm nhãn. Bộ quy tắc kiểm tra độ dài cụm mô tả, vị trí của địa điểm và mô tả, cùng sự phù hợp giữa từ ngữ và sắc thái. Có 2/126 câu bị loại (1,59%). Trong 124 câu còn lại, người duyệt chấp nhận 99/100 câu được lấy mẫu. Bộ cuối gồm 123 câu, trong đó 10 câu có danh sách nhãn rỗng (8,13%).

Ở bước đối chiếu, BARTpho nhận văn bản gốc và tự dự đoán các bộ ba. So sánh dự đoán với nhãn đã gán giúp phân loại các trường hợp khác nhau về phạm vi cụm từ, cách ghép địa điểm với mô tả và số bộ ba. Quy tắc và kết quả duyệt quyết định tập huấn luyện. [Kết quả đối chiếu BARTpho](m5_ha1_surface.json) được lưu riêng để phân tích.

**Bảng 6 của bài báo** cần kết quả mô hình do Hưng huấn luyện trên các bộ đã duyệt. Các số liệu phần 3 dưới đây thuộc Đợt A.

## 3. Đối chiếu checkpoint Đợt A

Xếp theo F1 dev giảm dần từ [36 tệp dự đoán](ha_scores.json), hai tệp cho mỗi bản trong [danh mục trọng số](ha_inventory.json). Chỉ hai dòng có dấu ✓ được nạp và chạy lại trực tiếp trên máy Thuận. Đối chiếu đúng 688/688 dự đoán dev cho từng dòng này. Các dòng khác tính từ kết quả đã lưu của Hưng.

| Mô hình | Bộ huấn luyện | F1 dev (%) | F1 test (%) | F1 POS test (%) | Dịch vụ |
|:---|:---|---:|---:|---:|:---:|
| phobert_base_v2 | ablation_expert | 52,01 | 49,95 | 39,10 |  |
| xlmr_base | allsyn | 51,64 | 47,41 | 27,69 |  |
| phobert_base_v2 | real_plus_v3syn | 51,22 | 47,14 | 29,85 |  |
| phobert_base_v2 | allsyn | 50,64 | 49,67 | 33,33 | ✓ |
| phobert_base_v2 | ablation_cda | 50,63 | 47,76 | 28,79 |  |
| phobert_base_v2 | real_only | 50,62 | 45,87 | 30,00 |  |
| phobert_base_v2 | ablation_phase4 | 50,12 | 46,41 | 34,38 |  |
| vit5_base | allsyn | 49,15 | 48,79 | 29,01 |  |
| xlmr_base | real_only | 47,87 | 46,50 | 26,45 |  |
| vit5_base | real_only | 46,93 | 45,21 | 25,42 |  |
| bartpho_syllable | ablation_phase4 | 45,93 | 41,89 | 21,19 |  |
| bartpho_syllable | allsyn | 45,18 | 42,80 | 17,69 | ✓ |
| bartpho_syllable | ablation_expert | 44,32 | 41,48 | 18,06 |  |
| bartpho_syllable | ablation_cda | 43,92 | 40,88 | 24,69 |  |
| bilstm_crf | real_only | 42,42 | 42,66 | 24,24 |  |
| bartpho_syllable | real_plus_v3syn | 42,29 | 37,99 | 22,54 |  |
| bartpho_syllable | real_only | 40,96 | 39,64 | 18,54 |  |
| bilstm_crf | allsyn | 39,19 | 44,04 | 22,06 |  |

### Mức thay đổi F1

[So sánh theo cặp](ha_paired.json) lấy mẫu lại 10.000 lần theo câu, seed 42. Mỗi lần hai mô hình dùng cùng chỉ số câu. Khoảng 95% biểu diễn độ dao động của mức chênh lệch khi thay đổi mẫu câu. Giá trị âm có nghĩa phương án đứng trước có thể thấp hơn. Nếu khoảng đi qua 0, dữ liệu còn phù hợp với khả năng hai phương án ngang nhau. Khoảng này không đo biến động do huấn luyện lại với seed khác. Các phép so sánh mang tính thăm dò.

| So sánh | Tập | Chênh lệch F1 (điểm %) | Khoảng 95% |
|:---|:---:|---:|---:|
| PhoBERT AllSyn so với Real-only | test | +3,80 | +0,66 đến +7,10 |
| BARTpho AllSyn so với Real-only | test | +3,16 | −0,05 đến +6,45 |
| PhoBERT Expert so với AllSyn | dev | +1,37 | −1,38 đến +4,10 |
| BARTpho Phase4 so với AllSyn | dev | +0,75 | −1,87 đến +3,24 |

F1 chung của hai bản AllSyn tăng trên test so với chỉ huấn luyện bằng câu thật. Riêng F1 POS của PhoBERT tăng từ 30,00% lên 33,33%, còn BARTpho giảm từ 18,54% xuống 17,69%. Duy trì cặp đã kiểm tra trong dịch vụ. Đánh giá hiệu quả của toàn hệ thống bằng phép đo riêng ở phần 4.

Tái lập bảng so sánh từ gốc dự án bằng `python -B -m scripts.eval.phase_b_compare_ha`. [Hướng dẫn cài và kiểm tra phiên bản AI](HA1.md).

## 4. Kiểm tra toàn hệ thống khi bật HA1

Phát lại 400 bài văn bản của Đợt A qua Kafka → Spark → AI → Delta → Redis → API Dashboard. Trong 200 bài định vị có 187 bài lưu được. Trong 200 bài xác nhận ngập có 168 bài lưu được. Tổng 355 bài qua AI, 45 bài thiếu vị trí không lên bản đồ. Tất cả 400 bài vẫn được tính trong hai phép kiểm định tương ứng.

| Phép kiểm tra | Mốc Đợt A | HA1 ngày 29/12/2026 |
|:---|---:|---:|
| Đúng cấp định vị | 194/200 | 194/200 |
| Xác nhận đúng bài có ngập | 97/100 | 97/100 |
| Không báo nhầm trên bài không cần cảnh báo | 100/100 | 100/100 |
| F1 xác nhận ngập | 98,48% | 98,48% |
| Nhóm cảnh báo / nhóm chờ | 193 / 10 | 193 / 9 |

Có 3 bài ngập bị bỏ sót. Tập chấm xác nhận ngập không đổi quyết định ở cả 200 bài. Bốn thay đổi trạng thái thuộc tập chấm định vị. Không quy riêng thay đổi này cho checkpoint vì dữ liệu thời tiết chỉ khớp được 353/355 bài lưu. F1 trích xuất thông tin ở phần 3 và F1 xác nhận sự kiện ở phần 4 đo hai việc khác nhau.

[Minh chứng chạy toàn luồng](ha1_e2e.json) gồm kết quả đối chiếu API và trạng thái lưu. Một mẫu riêng dùng ảnh giao diện và âm thanh có sẵn để kiểm tra truyền dữ liệu, nhận dạng lời nói và cập nhật bất đồng bộ. Bản ghi đầu xuất hiện sau 0,106 giây, hoàn tất bổ sung sau 4,949 giây. Phép thử này kiểm tra luồng xử lý, không đo độ chính xác nhận diện ngập trong video.
