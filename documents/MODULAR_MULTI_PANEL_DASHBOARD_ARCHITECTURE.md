# Kiến trúc & Đặc tả Vận hành Giao diện Điều hành 7 Phân hệ — RadiNet v2.0

- **Phiên bản tài liệu:** `v2.0` (As-Built Production Documentation — cập nhật chốt 30/12/2026)
- **Phạm vi mã nguồn:** `dashboard/index.html` & `dashboard/server.py` (cổng phục vụ `:8050`)
- **Trạng thái triển khai:** **Đã hoàn thành 100% và kiểm thử Live E2E trên cụm Docker thật** (`6/6` API trả `200 OK`, `335` cụm `confirmed` hiển thị bản đồ, `0` tin `rejected` lọt bản đồ).

---

## 1. Kiến trúc Phục vụ Chỉ Đọc (CQRS) & Cơ chế Chịu lỗi

Máy chủ Dashboard (`dashboard/server.py`) được tách hoàn toàn khỏi đường ghi dữ liệu (Kafka / PySpark / Delta Lake / AI Microservice):

1. **Cô lập tiến trình & cổng mạng:**
   - **Dashboard Server (`:8050`):** Chỉ đọc dữ liệu đã xác thực từ **Redis 7.2 (`:6379`)** hoặc tệp nguyên tử dự phòng **`data/live_stream_state.json`**. Nếu giao diện tắt hoặc tải lại liên tục, luồng thu nạp Kafka, PySpark, Delta Lake và AI `:8001` hoàn toàn không bị ảnh hưởng.
   - **AI Microservice (`:8001`):** Chạy độc lập với 4/4 mô hình `HA1 AllSyn` (`ha1_revision = a602095b…`).
   - **Kafka KRaft (`:9092`) & Kafka-UI (`:8080`):** Vận hành trong cụm Docker riêng.
2. **Snapshot Cache 2 giây & Redis Failover nhanh hơn 70 lần:**
   - Máy chủ duy trì bộ đệm snapshot trong RAM (TTL `2 giây`) giúp phục vụ đồng thời nhiều người xem ở độ trễ trung vị **`2,77 ms`** (`7,25 ms` khi đọc Redis không cache).
   - Khi Redis gặp sự cố, phép dò socket TCP giới hạn **`80 ms`** tự động chuyển sang đọc tệp nguyên tử `data/live_stream_state.json` trong **`98,65 ms`** (**nhanh hơn 70 lần** so với độ trễ treo `6,9 giây` trước khi tối ưu).
3. **Chính sách Bản đồ Nghiêm ngặt (`confirmed`-only):**
   - `GET /api/realtime-heatmap` chỉ trả các cụm sự kiện đã vượt qua mô hình xác thực **Veracity Hồi quy Logistic** (`status = confirmed`), bảo đảm **`0` điểm `rejected` lọt lên bản đồ**. Các tin đang chờ rà soát được tách riêng sang `GET /api/review-events`.
4. **Luồng giám sát sức khỏe chạy nền (Background Heartbeat Worker):**
   - Kiểm tra định kỳ các cổng `:8001` (AI), `:6379` (Redis), `:9092` (Kafka), trạng thái crawler và siêu dữ liệu **SHA-256 chỉ mục đường phố OSM (`vietnam-261121.osm.pbf`)** trên luồng riêng rồi lưu vào RAM, triệt tiêu hoàn toàn hiện tượng treo HTTP request hay báo offline ảo.
5. **Chống vỡ gạch bản đồ Leaflet (`ResizeObserver` + Dual-Tick):**
   - Tự động gọi `map.invalidateSize()` khi chuyển đổi giữa các phân hệ và thay đổi kích thước khung nhìn, đồng thời áp dụng thuật toán **Radial Jitter Offset** (~35 m) chống đè ghim khi nhiều bản tin trùng tọa độ.

---

## 2. Chi tiết 7 Phân hệ Điều hành Đã Triển khai (`dashboard/index.html`)

Giao diện sử dụng bảng màu tối chuẩn trung tâm điều hành (NOC Dark Slate), định tuyến SPA bằng `window.location.hash`, hỗ trợ đầy đủ phím tắt **`1`–`7`** và **`Esc`**:

| Phím tắt | Hash Route | Panel ID | Chức năng đã triển khai thực tế |
| :---: | :--- | :--- | :--- |
| **`1` / `Esc`** | `#/heatmap` | `#panel-heatmap` | **Bản đồ Nhiệt GIS 4 Lớp màu:** Phân biệt rõ tuyến đường ngập từ MXH/Báo chí (đỏ), ngập cấp phường/xã (tím), phản ánh Cổng 1022 (xanh lam) và **122 điểm đen cảnh báo CSGT PC08** (vàng, 83 mưa + 39 triều). Hỗ trợ lọc thời gian, nút bật/tắt Heatmap & CSGT, quét bán kính "Quanh tôi" (`1,5 km`), kích hoạt cào tức thời và chuyển đổi `Live` / `Simulation` tách biệt. |
| **`2`** | `#/wards` | `#panel-wards` | **Xếp hạng 168 Phường/Xã Mới (Nghị quyết 1685):** Thống kê tức thời mật độ ngập theo 4 phân vùng đại đô thị (TP.HCM vùng lõi, TP. Thủ Đức, khu vực Bình Dương, khu vực Bà Rịa–Vũng Tàu) và biểu đồ xếp hạng Top phường/xã mới chuẩn hóa qua `core/admin_resolver.py`. |
| **`3`** | `#/trends` | `#panel-trends` | **Diễn biến 6 Khung giờ Gần nhất (Apache ECharts):** Biểu đồ chuỗi thời gian phân tách 3 sắc thái: ngập bất lợi (`NEG`), thông tin/thủy văn (`NEU`) và tín hiệu nước rút (`POS`). |
| **`4`** | `#/throughput` | `#panel-throughput` | **Tốc độ Thu nạp & Kiểm định Dữ liệu:** Theo dõi lưu lượng thu thập theo từng nguồn (Cổng 1022, VOV, Báo chí RSS, YouTube, TikTok, Facebook) và tỷ lệ tin đạt xác thực Veracity. |
| **`5`** | `#/feed` | `#panel-feed` | **Dòng tin Hiện trường Thời gian thực:** Hiển thị nguyên văn tin đăng, liên kết gốc, **bộ ba ASTE (`[Aspect] → [Opinion]`) do `PhoBERT HA1 AllSyn` trích xuất**, xác suất tin cậy từ mô hình Hồi quy Logistic hiệu chuẩn và mức độ tươi (`<2h`, `2–4h`, `4–24h`). |
| **`6`** | `#/system-health` | `#panel-health` | **Trạng thái Hệ thống & Vi dịch vụ:** Giám sát trực tiếp độ trễ HTTP/TCP của **AI Microservice `:8001`** (`4/4` mô hình `HA1 AllSyn`), **Redis `:6379`**, **Kafka KRaft `:9092`**, nhịp tim Crawler và trạng thái sẵn sàng + mã băm SHA-256 của **chỉ mục đường phố OSM ngoại tuyến** (`88.012` đoạn đường). |
| **`7`** | `#/apify-pool` | `#panel-apify-pool` | **Quản trị Pool 9 Tài khoản Apify Miễn phí:** Hiển thị hạn mức sử dụng (ẩn token dạng `masked_token`), hỗ trợ chế độ tự xoay vòng (`Auto-Rotate`) hoặc ghim thủ công (`Manual Pin`) khi cào sâu TikTok/Facebook. |

---

## 3. Danh mục REST API Đã Triển khai (`dashboard/server.py`, Cổng `:8050`)

| Phương thức | Endpoint API | Chức năng phục vụ thực tế |
| :---: | :--- | :--- |
| `GET` | `/`, `/index.html` | Phục vụ giao diện SPA 7 phân hệ. |
| `GET` | `/api/realtime-heatmap` | Trả danh sách cụm cảnh báo đã xác nhận (`confirmed`, `0` tin `rejected`), cache RAM `2 giây`, tự failover JSON `98,65 ms`. |
| `GET` | `/api/review-events` | Tách riêng danh sách sự kiện đang chờ rà soát để không trộn lẫn lên bản đồ cảnh báo chính. |
| `GET` | `/api/csgt-hotspots` | Cung cấp 122 điểm cảnh báo ngập chính thức của Phòng CSGT PC08 TP.HCM. |
| `GET` | `/api/admin-units` | Trả danh mục chuẩn hóa 168 phường/xã theo Nghị quyết 1685/NQ-UBTVQH15. |
| `GET` | `/api/live-feed` | Trả dòng tin hiện trường kèm bộ ba ASTE và điểm xác thực Veracity. |
| `GET` | `/api/metrics/dashboard-summary` | Endpoint tổng hợp toàn bộ số liệu cho các phân hệ trong 1 gói JSON duy nhất. |
| `GET` | `/api/metrics/admin-wards` | Thống kê điểm ngập theo 168 phường/xã và 4 vùng đại đô thị TP.HCM mở rộng. |
| `GET` | `/api/metrics/time-series` | Chuỗi thời gian 6 khung giờ phân theo sắc thái `NEG / NEU / POS`. |
| `GET` | `/api/metrics/throughput` | Lưu lượng thu nạp theo nền tảng và tỷ lệ kiểm định Veracity. |
| `GET` | `/api/metrics/system-health` | Trạng thái thời gian thực Kafka, Redis, AI `:8001` (`HA1 AllSyn`), Crawler và chỉ mục OSM SHA-256. |
| `GET` | `/api/apify-pool/status` | Trạng thái hạn mức 9 tài khoản trong Pool Apify (chỉ trả token đã che). |
| `POST` | `/api/trigger-poll` & `/api/trigger-apify` | Kích hoạt một chu kỳ quét 16 luồng miễn phí hoặc quét sâu Apify ngay từ giao diện. |
| `POST` | `/api/toggle-mode` & `/api/reset-state` | Chuyển đổi chế độ `Live` / `Simulation` hoặc làm mới sạch trạng thái bản đồ. |
| `POST` | `/api/apify-pool/{action}` | Chuyển chế độ `Auto-Rotate` / `Manual Pin`, thêm hoặc gỡ tài khoản trong Pool. |

---

## 4. Kết quả Nghiệm thu Vận hành Thực tế (30/12/2026)

- **Kiểm thử Live E2E trên cụm Docker (`live_e2e_demo_verification_30122026.json`):** `6/6` nhóm API cốt lõi (`/api/realtime-heatmap`, `/api/csgt-hotspots`, `/api/metrics/admin-wards`, `/api/metrics/time-series`, `/api/metrics/throughput`, `/api/metrics/system-health`) trả `200 OK`; nạp thực tế `335` cụm `confirmed` (`1.047` khóa Redis), **`0` tin `rejected` lọt bản đồ**.
- **Video trình diễn trực tiếp:** Toàn bộ 6 phân hệ công khai (Panels `1–6`, tách bạch minh bạch **Live Mode** và **Simulation Mode**, không lộ email/token của Panel 7) đã được ghi hình trực tiếp trên hệ thống đang chạy tại `SE363.R11_Nhom9_Demo_HeThong_RadiNet_v2.mp4` (`3 phút 50 giây`).
