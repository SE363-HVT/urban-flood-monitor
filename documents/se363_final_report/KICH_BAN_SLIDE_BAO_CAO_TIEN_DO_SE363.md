# Kịch Bản Thuyết Trình Ngắn Gọn — Slide Báo Cáo Tiến Độ (Nhóm 9)

- **File slide:** `SE363.R11_Nhom9_Slide_BaoCaoTienDo_RadiNet.pptx` (8 slide — **Dataset trước, Hệ thống & Demo sau**)
- **Thời lượng gọn đẹp:** **~3,5 – 4 phút** (ngắn, dễ hiểu, chuyển thẳng sang Demo trực tiếp)
- **Phân công gọn cho 2 người:**
  - **Hưng (Slide 1–5):** Mở đầu + Tiến độ chung + **Phần 1: Chuẩn hóa Dataset & Lộ trình 2 tuần**
  - **Thuận (Slide 6–8 + Demo):** **Phần 2: Kiến trúc Hệ thống 5 tầng + Giao diện thực tế → Demo trực tiếp**
  *(Hoặc Thuận mở Slide 1–2 → Hưng nói Dataset Slide 3–5 → Thuận chốt Hệ thống Slide 6–8 + Demo!)*

---

## Slide 1 — Mở đầu (~15 giây)
> "Dạ kính chào thầy Đỗ Trọng Hợp và thầy Nguyễn Ngọc Quí. Nhóm 9 — gồm Trần Minh Thuận và Phan Huỳnh Hưng — xin báo cáo ngắn gọn **tiến độ đồ án RadiNet**.
>
> Tổng thể nhóm đã đạt **~90%**: phần **hệ thống kỹ thuật đã xong 100%**, hiện nhóm chỉ đang **chuẩn hóa lại bộ dữ liệu AI theo chuẩn bài báo quốc tế**. Nhóm xin báo cáo phần **Dataset đang làm** trước, rồi chốt bằng **kiến trúc hệ thống và demo trực tiếp** ạ."

---

## Slide 2 — Tổng quan Tiến độ 6 Hạng mục (~25 giây)
> "Nhìn nhanh trên bảng tiến độ:
> - **4 hạng mục đầu thuộc khối hệ thống** (Thu thập & Kafka, PySpark & Bản đồ ngoại tuyến, Dịch vụ AI 4/4 mô hình, Giao diện & 70 bài kiểm thử) đều đã **xong 100%**.
> - **2 hạng mục còn lại** là **chuẩn hóa quy trình gán nhãn Dataset (60%)** và **huấn luyện lại AI cắm nóng vào hệ thống trong 2 tuần tới (20%)**."

---

## Slide 3 — Phần 1: Chuẩn hóa Bộ Dữ liệu AI Chuẩn Paper (~35 giây)
> "Vì nhóm định hướng viết **bài báo khoa học**, nhóm đang nâng chuẩn bộ dữ liệu ngập tiếng Việt theo đúng chuẩn quốc tế:
> - Dùng bộ quy tắc **Anti-Greedy v2.1** để không cắt cụm ý kiến quá dài và tách sạch các câu hỏi/tin nhiễu ra nhãn rỗng.
> - Đối chiếu trực tiếp phương pháp với **4 bài báo quốc tế** (*UIT-ViSD4SA, Vi-AbSQA, Polish-ASTE, EmoGRACE*).
> - Thực hiện **gán nhãn mù song song 2 người qua 4 vòng**, mỗi vòng đồng nhất **N = 100 câu** theo góp ý của thầy; đo đồng thuận bằng **Pairwise Span-F1** và **Cohen's κ**, kèm **hậu kiểm 200 câu dưới 5% lỗi**."

---

## Slide 4 — Công cụ Chuẩn hóa & Kiểm toán Đã Sẵn sàng (~30 giây)
> "Để gán nhãn nhanh mà vẫn chặt chẽ, nhóm đã viết sẵn **3 công cụ tự động**:
> 1. **Hàng đợi mù 2 người:** Tự chia thư mục riêng từng vòng và lọc sẵn **1.432 mẫu ưu tiên** cần rà soát.
> 2. **Tự động chấm đồng thuận (IAA):** Tính điểm ngay sau mỗi vòng và xuất riêng các câu bất đồng để 2 bạn họp trọng tài.
> 3. **Kiểm toán chống rò rỉ:** Bảo đảm tập kiểm tra **100% là câu thật**, loại bỏ hoàn toàn câu gần trùng xuyên tập và xuất sẵn đúng định dạng để cắm nóng vào AI."

---

## Slide 5 — Kế hoạch Hoàn thiện Trong 2 Tuần Tới (~25 giây)
> "Lộ trình 2 tuần tới chia gọn 4 mốc:
> - **Ngày 1–5:** Xong 4 vòng gán nhãn mù, chốt bộ **Gold Dataset**.
> - **Ngày 6–9:** Huấn luyện lại **PhoBERT và BARTpho**, so sánh hiệu năng trước/sau.
> - **Ngày 10–12:** Thay trực tiếp tệp trọng số mới vào cổng AI `8001` — **không phải sửa code hệ thống** — rồi chạy lại toàn bộ kiểm thử.
> - **Ngày 13–14:** Cập nhật số liệu vào báo cáo cuối và bản thảo bài báo."

---

## Slide 6 — Phần 2: Kiến trúc Hệ thống 5 Tầng Đã Hoàn thiện 100% (~40 giây)
> "Chuyển sang **phần hệ thống đã hoàn thiện 100%**, dữ liệu đi khép kín qua **5 tầng** trên Docker:
> 1. **Thu thập:** Quét 5 nguồn miễn phí (Cổng 1022, VOV, báo chí, YouTube) hoặc phát lại 3.818 tin mô phỏng.
> 2. **Hàng đợi Kafka KRaft:** Gánh tải cao, không mất tin, tự tách tin lỗi.
> 3. **PySpark Streaming:** Định vị trực tiếp trên bản đồ **OSM ngoại tuyến 88.012 đường**, gom cụm 400m và xác thực chống tin giả 3 tầng.
> 4. **Redis & Dự phòng:** Đọc bản đồ **2,8 ms**; tắt Redis tự chuyển tệp cục bộ trong **98,7 ms**.
> 5. **Giao diện 7 phân hệ:** Cập nhật bản đồ 4 lớp màu và 122 điểm CSGT theo thời gian thực.
>
> Từ Tầng 3 kết nối thẳng xuống **2 khối hỗ trợ**: bên trái là **Dịch vụ AI 2 nhánh 4/4 mô hình chạy thật** (*PhoBERT ~35 ms cho chữ; CLIP + PhoWhisper + BARTpho cho ảnh/video*), bên phải là **Delta Lake** lưu lịch sử đạt **0 bản ghi trùng** qua test tải 1.530 sự kiện và **70/70 bài test đạt**."

---

## Slide 7 — Minh chứng Hệ thống Đang Vận hành Thực tế (~25 giây)
> "Đây là ảnh chụp thực tế giao diện RadiNet hiện tại:
> - Toàn bộ **Kafka, PySpark, Redis và 4/4 mô hình AI** đều xanh ONLINE.
> - Trên từng thẻ tin bên trái, **PhoBERT** bóc trực tiếp cụm địa điểm và mức ngập.
> - Bản đồ hiển thị rõ **4 lớp màu**: điểm tuyến đường (**đỏ**), phường/xã diện rộng (**tím**), Cổng 1022 (**xanh dương**) và 122 điểm CSGT (**vàng**)."

---

## Slide 8 — Kết thúc & Chuyển sang Demo (~10 giây)
> "Phần trình bày tiến độ của Nhóm 9 đến đây là hết. Nhóm rất mong nhận được góp ý của thầy và xin phép **bật demo trực tiếp hệ thống ngay bây giờ** ạ!"

---

## Hỏi – Đáp Nhanh (5 câu gọn 1–2 câu trả lời)

1. **Vì sao Slow Path dùng BARTpho chứ không dùng PhoBERT?**
   > "Dạ **PhoBERT** là Encoder-only nên cực nhanh (~35 ms), giữ cho luồng chữ real-time không bị nghẽn; còn **Slow Path** nhận văn bản ghép từ lời thoại video (PhoWhisper) dài và thiếu dấu câu nên dùng **BARTpho** dạng sinh chuỗi tổng hợp ngữ cảnh tốt hơn, quá tải thì tự rơi về PhoBERT ạ."
2. **Vì sao mỗi vòng chọn đều `N = 100` câu?**
   > "Dạ theo góp ý của thầy hướng dẫn để 4 vòng R1→R4 có cùng cỡ mẫu so sánh độ đồng thuận công bằng, sai số thống kê đủ nhỏ và tương đồng thông lệ các bài báo tham chiếu như UIT-ViSD4SA, Vi-AbSQA ạ."
3. **Train lại AI trên Dataset mới có phải sửa code hệ thống không?**
   > "Dạ không ạ — AI chạy tách riêng dạng Microservice cổng `8001`, chỉ cần thay đúng file trọng số mới là hệ thống tự nhận ngay."
4. **Hệ thống đã gắn AI thật hay đang dùng luật cứng?**
   > "Dạ gắn và chạy thật đủ **4/4 mô hình** (`PhoBERT`, `CLIP`, `PhoWhisper`, `BARTpho`) rồi ạ — em mở `localhost:8001/health` và Dashboard để thầy kiểm chứng luôn."
5. **Nếu tắt Redis hoặc sập mạng thì bản đồ có chết không?**
   > "Dạ không ạ — bản đồ OSM 47,4 MB chạy ngoại tuyến 100%, còn mất Redis thì server tự chuyển sang tệp dự phòng cục bộ trong ~99 ms."

---

## Thứ tự Demo 60 giây ngay sau Slide 8
1. Mở **`http://localhost:8001/health`** → chỉ `4/4 active` (có cả `phobert_fast` và `bartpho_slow`).
2. Mở **`http://localhost:8050`** → chỉ thẻ tin AI PhoBERT + 4 lớp màu bản đồ + bấm xem 1 popup xác thực 3 tầng.
3. Mở **`http://localhost:8080`** (Kafka UI) → chỉ topic đang đổ dữ liệu thật qua 3 partition.
