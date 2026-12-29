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
