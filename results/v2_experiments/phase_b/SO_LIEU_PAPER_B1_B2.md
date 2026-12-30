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

[Chỉ số và kiểm định từng lượt](verified_m1_m5_40e7ae7.json) · [Metadata](benchmark_m1_m5/training_metadata_m1_m5.json) · [Khảo sát 120 câu](m6_capacity_40e7ae7.json).


### 29/12/2026 · T-B2 · M6 bản duyệt 01

**Thuận đã duyệt lô. Quy trình chấm mẫu được cập nhật ở cuối mục.** Mở [bảng duyệt ngoại tuyến](../../../MO_DUYET_M6.html) hoặc [CSV toàn bộ câu](m6_review_v1/tat_ca_cau.csv). Đây là phép kiểm tra dữ liệu trước huấn luyện. Kết quả M1–M5 và phiếu 500 mẫu cũ giữ nguyên.

Xếp hạng từ 10 tệp dự đoán dev của Hưng, lấy trung bình Triplet Strict F1 của PhoBERT và BARTpho, dùng POS F1 khi bằng điểm. Ba nguồn đứng đầu là M5, M4, M3. Bản cũ có 370 câu. Lần này tạo lô mới riêng, loại trùng với vòng trước. Kế hoạch tỷ lệ được giữ nguyên. Phần mở rộng M4 và M5 sử dụng chương trình phối hợp các khung câu soạn trước với bộ nhãn và địa danh.

| Nguồn | Đưa vào kiểm tra | Loại | Đạt tự động | Dùng trong ít nhất một cấu hình | Dự phòng |
|:---|---:|---:|---:|---:|---:|
| M3 | 2.435 | 270 | 2.165 | 1.834 | 331 |
| M4 | 3.696 | 15 | 3.681 | 2.752 | 929 |
| M5 | 3.200 | 18 | 3.182 | 2.752 | 430 |
| **Tổng** | **9.331** | **303** | **9.028** | **7.338** | **1.690** |

Tỷ lệ qua bộ lọc tự động là **9.028/9.331 = 96,75%**. Đạt bằng số dùng cộng dự phòng. Có 215 câu lặp trong lô, 71 câu đã có ở vòng trước và 17 biến thể cùng một câu nguồn sai ngữ pháp. Bộ lọc so trùng sau chuẩn hóa với toàn bộ dữ liệu thật, kiểm tra thêm độ tương đồng Jaccard trên cụm 5 ký tự với dev/test ở ngưỡng 0,80. Đây là số biến thể văn bản, nhiều câu dùng chung nguồn và khung.

- M3 thay tên đường cùng số từ và dùng PhoBERT gợi ý ở 15,03% vị trí ngoài nhãn trên phần đã chọn, từ 82 câu gốc. M4 giữ bộ nhãn từ train, dùng 54 câu nguồn chính, có 1.387 câu ghép hai bộ nhãn. M5 dùng từ điển địa điểm và quy tắc kiểm tra nhãn, gồm 222 câu ngoài chủ đề và 553 câu nhiều bộ nhãn trong phần được chọn.
- [Đối chiếu BARTpho HA1](m6_review_v1/diagnostic.json) trên mẫu ngẫu nhiên 100/2.752 câu M5, seed 42. Khớp toàn bộ ở 55 câu. Có 33 câu trùng tập cặp địa điểm và loại nhãn nhưng khác cụm mô tả, 12 câu khác ở các thành phần còn lại. Kết quả đối chiếu dùng để đọc lỗi, không dùng chọn dữ liệu hay suy ra độ chính xác.
- Phiếu duyệt lô ghi quyết định chung. **Human Accept-Rate trên mẫu 100 câu** chỉ tính khi có đủ quyết định từng câu trên 100 ứng viên ngẫu nhiên trước lọc, seed 42. Mẫu này tách khỏi phép đối chiếu BARTpho. Chưa ghi nhận phiếu người chấm cho M6.

| Cấu hình | M5 | M4 | M3 | Câu thêm | Tổng train | KS |
|:---|---:|---:|---:|---:|---:|---:|
| Top 2 · 30% | 826 | 825 | 0 | 1.651 | 7.155 | 0,1414 |
| Top 2 · 50% | 1.376 | 1.376 | 0 | 2.752 | 8.256 | 0,1432 |
| Top 2 · 100% | 2.752 | 2.752 | 0 | 5.504 | 11.008 | 0,1441 |
| Top 3 · 30% | 551 | 550 | 550 | 1.651 | 7.155 | 0,1411 |
| Top 3 · 50% | 918 | 917 | 917 | 2.752 | 8.256 | 0,1393 |
| Top 3 · 100% | 1.835 | 1.835 | 1.834 | 5.504 | 11.008 | 0,1409 |

Mỗi dòng cộng thêm vào cùng 5.504 câu thật. Trộn luân phiên sau khi xáo với seed 42, không lặp trong một cấu hình. Các cấu hình dùng lại một phần câu nên không cộng sáu dòng để đếm câu riêng biệt. KS đo chênh lệch phân bố độ dài cụm mô tả so với train thật. Cả 6/6 bản đóng gói thử đều có KS dưới 0,25, 0 lỗi chỉ số nhãn, giữ nguyên train thật và dev/test. [Danh sách ID, kết quả kiểm tra và SHA-256](m6_review_v1/review.json) · [Nội dung và nguồn câu](m6_review_v1/rows.json). Chưa phát hành cho Hưng hoặc đo F1 M6.


### 29/12/2026 · M6 · Quy trình đánh giá và quyết định của người phụ trách dữ liệu

Thuận đã xem bản tổng hợp, xem xét các câu ví dụ và [phê duyệt phương pháp cùng danh sách 7.338 câu](m6_review_v1/lot_decision.json) dùng cho sáu cấu hình. Quyết định này áp dụng cho toàn lô. Việc đánh giá chất lượng từng câu được thực hiện riêng trên [phiếu 100 câu](../../../CHAM_100_M6.html).

**Thiết kế nghiên cứu.** Thuận chọn giữ ba tỷ lệ tăng cường bằng 30%, 50% và 100% so với 5.504 câu huấn luyện thật. Nhóm xếp hạng phương pháp theo kết quả trên tập phát triển, sau đó xây dựng hai tổ hợp M5 + M4 và M5 + M4 + M3. Ở quy mô mở rộng, M3 thay tên đường và sử dụng PhoBERT để đề xuất từ ngoài vùng nhãn. M4 giữ nguyên bộ ba địa điểm, mô tả và loại nhãn từ dữ liệu huấn luyện rồi đặt vào ngữ cảnh mới. M5 phối hợp khung câu, địa danh và cụm mô tả theo quy tắc, đồng thời bổ sung câu ngoài chủ đề. Các biến thể có thể dùng chung khung hoặc câu nguồn.

**Kiểm tra tự động.** Trong 9.331 ứng viên, 9.028 câu qua kiểm tra cấu trúc, trùng lặp và các điều kiện của từng phương pháp, tương ứng 96,75%. Trong số đó, 7.338 câu được chọn và 1.690 câu được giữ dự phòng. Tỷ lệ này đo mức đáp ứng các điều kiện của bộ lọc.

**Đánh giá của người chấm.** Mẫu gồm 100 mã câu khác nhau được rút ngẫu nhiên không hoàn lại từ 9.331 ứng viên trước khi giới hạn theo kết quả lọc, với hạt giống 42. Mẫu đã cố định trong [hồ sơ M6](m6_review_v1/review.json) trước khi Thuận duyệt lô. Mẫu gồm 26 câu M3, 46 câu M4 và 28 câu M5. Trong đó có 75 câu được chọn, 20 câu dự phòng và 5 câu bị lọc. Đây là mẫu riêng với 100 câu M5 dùng đối chiếu BARTpho.

Phiếu chỉ hiển thị văn bản và nhãn đề xuất, ẩn kết quả lọc và dự đoán của BARTpho. Thuận đánh giá từng câu theo độ tự nhiên, tính dễ hiểu, sự chính xác và đầy đủ của địa điểm, phạm vi mô tả và loại nhãn. Câu ngoài chủ đề được chấp nhận khi không gắn nhãn sự kiện. Việc phát hiện trùng lặp giữa các câu được xử lý riêng.

**Human Accept-Rate** bằng số câu Thuận chọn Đạt chia cho 100, biểu diễn theo phần trăm sau khi đủ phiếu. Chỉ số ước lượng tỷ lệ chấp nhận nội dung và nhãn trên tập ứng viên ban đầu. Hai phép đo có tiêu chí khác nhau nên không dùng chênh lệch giữa hai tỷ lệ để tính mức đồng thuận. Câu thuộc danh sách huấn luyện bị người chấm loại phải được rà soát trước khi phát hành.


### 29/12/2026 · Bước 2.2 · Thuận chốt dữ liệu M6 sau chấm mẫu

Đã nhận đủ 100 quyết định đúng phiên bản. **Human Accept-Rate đạt 98/100 = 98%** trên mẫu ứng viên M6 trước lọc. Thuận đã hoàn thành phần tạo dữ liệu, đo KS và duyệt mẫu. [Bản dùng huấn luyện](m6_release_v1/manifest.json) thay cho danh sách chờ duyệt. [Hướng dẫn Hưng chạy M6](BAN_GIAO_M6.md) áp dụng sau khi đồng bộ GitHub. Bản hiện được xác minh cục bộ, chưa đo F1 M6.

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


### 29/12/2026 · Bàn giao M6 qua main · Bước 2.2

Bản dùng cho Hưng là `m6_release_v1` trên main, thay cho hướng dẫn chờ đồng bộ phía trên. [Hướng dẫn 12 lượt](BAN_GIAO_M6.md) · [Tin nhắn gửi Hưng](TIN_NHAN_GUI_HUNG_M6.md). Đã thử dựng từ các tệp đầu vào lấy trực tiếp từ Git trong thư mục trống. Cả 6/6 bộ đạt, khớp mã băm và có 0 lỗi chỉ số. Hưng trả 37 tệp. Thuận kiểm tra lại điểm và chốt Bảng 6 trước Bước 2.3.


### 29/12/2026 · Chốt Bước 2.2 và kiểm tra phần Hưng ở Bước 2.3

Đã đối chiếu 37 tệp M6 ở `dbc4062` và 13 tệp SemEval ở `406668a`. Cả 32 tệp dự đoán, tổng cộng 19.188 dòng dev và test, khớp số lượng và thứ tự câu. Điểm tính lại khớp báo cáo cả 16 lượt. Đã kiểm tra SHA-256 của train/dev/test, tham số trial thắng, epoch, seed 42 và lựa chọn cấu hình trên dev. [Kết quả kiểm tra chi tiết](verified_hung_406668a.json).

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

**Cách chọn và diễn giải.** Với mỗi mô hình, chọn một trong sáu cấu hình M6 bằng Strict F1 cao nhất trên dev, dùng POS F1 nếu bằng điểm. Giữ nguyên lựa chọn này khi đọc test. Điểm test cao nhất trong các hàng của PhoBERT thuộc M4 (48,92%), của BARTpho thuộc M5 (42,21%). Đây là quan sát sau đánh giá. [Đủ 12 lượt M6](benchmark_m6/training_metadata_m6.json).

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

Đã đối chiếu [dữ liệu ASTE-Data-V2 gốc](https://github.com/xuuuluuu/SemEval-Triplet-data/tree/master/ASTE-Data-V2-EMNLP2020) và [metadata của Hưng](sanity_check_semeval/training_metadata_sanity_check.json). Dòng 558 của train 14res chứa một bộ ba lặp, bộ đọc chuẩn của dự án chỉ giữ một bản. Không sửa tập gốc. Để tham chiếu trên đúng phiên bản dữ liệu, [Bảng 1 và 2 của Dual Encoder, LREC-COLING 2024](https://aclanthology.org/2024.lrec-main.480.pdf) ghi nhận Span-ASTE lần lượt 71,85% và 70,26% trên 14res và 16res. Các kiến trúc và quy trình huấn luyện khác nhau. Phép kiểm tra xác nhận khả năng tái tính điểm từ đầu ra đã nộp, không chứng minh toàn bộ mã huấn luyện không có lỗi.

**Tiến độ.** Đã chốt Bảng 6 và phần SemEval của Hưng. Phần Thuận ở Bước 2.3 là đối chiếu lỗi E1–E6 giữa M0 và M6 đã chọn trên dev cho từng mô hình, lập Bảng 7, Bảng 8 và Hình 2.


### 29/12/2026 · Biên bản chốt riêng Bước 2.2 sau khi nhận kết quả M6

- [x] **Bước 2.2 đã hoàn thành cho cả Thuận và Hưng.** Mục này cập nhật trạng thái của danh sách công việc ban đầu. Số liệu chốt nằm ở [Bảng 6 trong sổ Paper](SO_LIEU_PAPER_B1_B2.md#bảng-6--so-sánh-phương-pháp-tăng-cường-dữ-liệu-tiếng-việt) và [tệp đối chiếu Bước 2.2](closure_step22_406668a.json).

| Nội dung | Kết quả kiểm tra |
|:---|:---|
| Chấm 100 câu mỗi phương pháp | M1 đạt 100, M2 đạt 100, M3 đạt 95, M4 đạt 99, M5 đạt 99, M6 đạt 98. Tổng cộng 600 quyết định. |
| Độ lệch phân bố độ dài cụm mô tả | Cả 5 bộ M1–M5 và 6 cấu hình M6 đều có KS dưới 0,25. Hai câu bị loại đã được thay trong dữ liệu M6. |
| Kết quả huấn luyện | Đủ 10 lượt M1–M5, 12 lượt M6 và 2 mốc M0 có sẵn. Hưng đã giao đủ 37 tệp M6 ở commit dbc4062. |
| Kiểm tra Bảng 6 | Đã tính lại từ 48 tệp dự đoán, mỗi tệp 688 câu. Cả 14 hàng × 5 chỉ số đều khớp ở sổ Paper, kế hoạch, lộ trình và nhật ký. |

**Kết quả M6 dùng trong Bảng 6.** PhoBERT chọn Top 3 ở tỷ lệ 30% với Strict F1 trên dev 51,99%, trên test 47,94% và POS F1 trên test 25,00%. BARTpho chọn Top 2 ở tỷ lệ 50% với ba chỉ số tương ứng 46,61%, 42,07% và 18,57%. Việc chọn chỉ dựa trên dev. Không còn đầu ra nào cần Hưng nộp bổ sung cho Bước 2.2.


### 29/12/2026 · Chốt Bước 2.3 · Phân tích lỗi trước và sau tăng cường

- [x] **Thuận đã hoàn thành Bảng 7, Bảng 8 và Hình 2.** Hưng đã hoàn thành kiểm tra SemEval ở commit `406668a`. Hai phần của Bước 2.3 đã đủ.
- [Báo cáo 3 trang](step23_thuan/Bao_cao_2_3.pdf) · [Bản HTML](step23_thuan/Bao_cao_2_3.html) · [Hình 2 dạng vector](step23_thuan/Hinh_2.svg) · [Kết quả đối chiếu](step23_thuan/audit.json).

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

- [Bảng 7 chi tiết](step23_thuan/bang7.csv) · [Bảng 8a theo nhóm câu](step23_thuan/bang8a.csv) · [Bảng 8b ma trận nhãn](step23_thuan/bang8b.csv) · [Bảng 8c gồm 48 lượt minh họa](step23_thuan/bang8c.csv) · [Đối chiếu từng câu](step23_thuan/kiem_tra_tung_cau.csv).
- Dấu phẩy chia 688 câu thành 546 câu có và 142 câu không có. Nguồn đăng chia thành 316 câu báo chí và 372 câu mạng xã hội. Tiền tố chia thành 203 câu được thêm phần đầu và 485 câu giữ nguyên. Mỗi cách chia xét lại cùng tập. Trên báo chí, Strict F1 của PhoBERT tăng từ 42,72% lên 46,98%, BARTpho từ 41,27% lên 46,14%. Trên mạng xã hội, hai mức tương ứng là 48,44% → 48,71% và 38,33% → 38,80%.
- Ma trận nhãn chỉ đếm các cặp khớp chính xác hoặc thuộc E2, E5. PhoBERT có 607 → 578 cặp và BARTpho 509 → 533. Tổng ngoài đường chéo bằng E5. POS F1 của PhoBERT giảm từ 30,00% xuống 25,00% khi số bộ ba POS đúng giảm từ 21 xuống 15 trên 66 bộ chuẩn.
- Cả hai mô hình tăng Strict F1 ở cả bốn nhóm độ dài. Cụm từ 8 token trở lên vẫn khó nhất (55/959 bộ chuẩn), M6 đạt 25,00% ở PhoBERT và 18,18% ở BARTpho. Chỉ 4/959 cụm chuẩn chứa dấu phẩy bên trong.
- Strict F1 tăng 2,06 điểm phần trăm với PhoBERT và 2,42 điểm với BARTpho. Bootstrap ghép cặp trên câu, 10.000 lần, seed 42 cho khoảng tin cậy 95% lần lượt [−0,94, +5,06] và [−0,63, +5,52]. Cả hai bao gồm 0. Mức giảm sự kiện lỗi là thống kê mô tả, không phải kết quả kiểm định F1.

**Đối chiếu bổ sung trên test.** PhoBERT M4 đúng 488/1.036 dự đoán so với 453/931 ở M6. M4 tìm đúng thêm 35 bộ ba nhưng cũng sai thêm 70. Recall cao hơn giúp F1 đạt 48,92% so với 47,94%. BARTpho M5 đúng 390/889 so với 391/900 ở M6. M5 đúng ít hơn một bộ nhưng giảm được 10 dự đoán sai, đạt 42,21% so với 42,07%. Đây là cách giải thích chênh lệch điểm đã quan sát. Giữ nguyên lựa chọn trên dev, không suy ra quan hệ nhân quả từ một lần huấn luyện.


### 29/12/2026 · Xác nhận hoàn thành Bước 2.3 trước bàn giao

- [x] **Thuận** · Đã dựng lại phân tích M0 và M6 từ bốn tệp dự đoán. Đối chiếu 2.752 lượt câu, 24 dòng Bảng 7, 40 dòng Bảng 8a, 36 ô ma trận, 48 ví dụ và bốn hình theo từng mô hình. Cả bốn bản Bảng 7 trong tài liệu khớp số đo. [Báo cáo ba trang](step23_thuan/Bao_cao_2_3.pdf) · [Hình 2](step23_thuan/Hinh_2.svg).
- [x] **Hưng** · Đã kiểm lại đủ 13 tệp SemEval. Tính lại Strict F1 từ tám tệp dự đoán dev và test trên đúng dữ liệu 14res và 16res. Điểm test theo thứ tự 14res rồi 16res là 72,50% và 70,02% với XLM-R, 72,05% và 68,03% với mT5. [Hồ sơ đối chiếu](verified_hung_406668a.json).
- **Chuẩn bị 2.4** · Mục 5.3 đặt mục tiêu 2.027 câu thuộc Phase 1 và 2 trong 5.504 câu train. Điều kiện master_idx < 2500 chỉ trả về 1.960 câu train, 265 câu dev và 275 câu test. Điều kiện này chưa xác định được nguồn gán nhãn. Cần truy vết record_id và văn bản qua các lần chuẩn hóa trước khi chốt danh sách. Chưa tách dữ liệu hay gọi dịch vụ gán nhãn.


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

[Phương pháp và kết quả](h24_v1/KET_QUA_THUAN.md) · [Số đo gốc](h24_v1/scores.json) · [Bàn giao Hưng](h24_v1/BAN_GIAO_H1_H6.md)


### 30/12/2026 · Đối chiếu Bước 2.4 trước khi huấn luyện

**Quy mô theo nguồn.** Mục 3.1 của kế hoạch chuẩn hóa nêu 405 + 1.622 = 2.027 dòng. Đối chiếu hai bản aste_frozen_real_only và aste_frozen_v2_real_only cho thấy toàn bộ ID và văn bản cùng thứ tự trên cả ba tập. Theo mã nguồn gốc trong master, chỉ có 388 + 1.572 = 1.960 dòng Phase 1–2 thuộc train, ít hơn dự kiến 17 + 50 = 67 dòng. Toàn bộ 2.500 dòng được xác định vị trí, gồm 1.960 train, 265 dev và 275 test. Thí nghiệm dùng số thực tế đã được Thuận duyệt.

**Độ đầy đủ.** Ngày 29/12 theo giờ Việt Nam, phản hồi H5 thứ 1.700 hoàn tất lúc 23:18:25 và thứ 1.960 lúc 23:19:43. Cả 1.960 yêu cầu ban đầu, 496 yêu cầu đọc lại và 61 yêu cầu ràng buộc đều khớp với danh sách đầu vào tương ứng. Không thiếu, thừa hoặc lặp ID trong từng phiên. Phát lại quy trình kiểm chứng từ phản hồi gốc tái tạo đúng nhãn của 1.960 dòng.

**Độ dài phản hồi.** Trong 61 yêu cầu ràng buộc, 58 kết thúc tự nhiên và 3 đạt giới hạn 512 token khi lặp nội dung. Hai phản hồi kết thúc bằng dòng lặp hoàn chỉnh, một phản hồi kết thúc ở phần đầu của dòng lặp. Sau khi bỏ phần cuối và các dòng trùng, bộ kiểm chứng vẫn cho cùng 4 bộ ba ở 3 bản ghi. Cả ba đã có nhãn trong H6. Nhóm này tách biệt với 20 dòng không xuất được bộ ba hợp lệ.

[Biên bản đối chiếu](h24_v1/audit_run.json) · [Kết quả và tài nguyên](h24_v1/KET_QUA_THUAN.md) · [Hướng dẫn huấn luyện](h24_v1/BAN_GIAO_H1_H6.md)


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

[Biên bản chấm lại](h24_v1/audit_table5.json) · [Bảng 5 gốc](h24_v1/benchmark_h1_h6/summary.json)

### 30/12/2026 · Bước 2.4 · Phạm vi nghiệm thu Bảng 5

Đã kiểm tra lại 37 tệp của commit 370dbd8. Bảng 5 tái lập được từ dự đoán đã xuất. Với BARTpho, tính thêm từng bộ ba chưa ánh xạ như một dự đoán sai làm Strict F1 giảm 0,22–0,55 điểm phần trăm tùy nhánh theo các điểm đã làm tròn. Thứ tự sáu nhánh giữ nguyên. Các giá trị p và khoảng tin cậy đã công bố chỉ áp dụng cho cách chấm chính.


### 30/12/2026 · Bảng 5 · Cách đếm dự đoán của BARTpho

Mỗi nhánh H1–H6 xử lý đủ 688 câu test. Một câu có thể tạo nhiều bộ ba, mỗi bộ gồm đối tượng, cụm mô tả và nhãn. Bộ chuyển đổi tìm vị trí của cả hai cụm từ trong câu gốc. Ví dụ minh họa, với câu “Đường A ngập rất sâu”, mô tả “ngập sâu” thiếu từ “rất” nên không khớp một đoạn liên tiếp.

Qua sáu lượt, BARTpho xuất 5.147 bộ ba theo vị trí từ và ghi nhận thêm 161 lượt dự đoán thiếu vị trí của ít nhất một cụm. Số này gồm 17 + 24 + 23 + 28 + 44 + 25 theo thứ tự H1–H6. Đây là số lượt dự đoán trên cùng tập test. Một câu có thể được tính nhiều lần. Bảng 5 chấm kết quả sau chuyển đổi. Phép kiểm tra bổ sung tính mỗi lượt chưa ánh xạ là một dự đoán sai. Cả hai cách đều xếp H1 cao nhất và giữ nguyên thứ tự sáu nhánh.
