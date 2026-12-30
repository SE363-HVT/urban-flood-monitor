# Kiến trúc Hệ thống 5 Tầng & Cẩm nang Vận hành Toàn trình — RadiNet v2.0

- **Đề tài:** Hệ thống Giám sát và Cảnh báo Ngập lụt Đô thị Thời gian thực cho TP.HCM Mở rộng trên nền tảng Dữ liệu lớn và AI Đa phương thức (**RadiNet v2.0**)
- **Môn học & Nhóm thực hiện:** SE363.R11 — Nhóm 09 (**Trần Minh Thuận — 24521746**, **Phan Huỳnh Hưng — 24520623**)
- **Giảng viên hướng dẫn:** TS. Đỗ Trọng Hợp, ThS. Nguyễn Ngọc Quí
- **Phiên bản tài liệu:** `v2.0` (Cập nhật đồng bộ hoàn chỉnh theo mã nguồn chốt ngày 30/12/2026)

---

## 1. Tổng quan Kiến trúc Hệ thống 5 Tầng (CQRS + Lakehouse + Dual-Path AI)

RadiNet v2.0 tách biệt hoàn toàn **đường xử lý – lưu trữ ACID** (Kafka → PySpark → Delta Lake) khỏi **đường phục vụ bản đồ thời gian thực** (Redis → Dashboard 7 phân hệ), đồng thời tích hợp ngoại tuyến cơ sở dữ liệu đường phố OpenStreetMap 3 cụm TP.HCM, mô hình xác thực hồi quy Logistic hiệu chuẩn và dịch vụ AI 2 nhánh `HA1 AllSyn`:

```mermaid
flowchart TD
    subgraph T1["TẦNG 1: THU NẠP ĐA NGUỒN (16 WORKERS SONG SONG)"]
        E1["Live Free Crawler (<24h, 0đ): Cổng 1022 OAuth2 · VOV · 5 Báo RSS · YouTube · Google/Bing RSS"]
        E2["Apify Deep Poller (tùy chọn --enable-apify): Pool xoay vòng 9 key miễn phí (TikTok · Facebook)"]
        E3["Simulation Replayer (--mode simulation): 3.818 sự kiện lịch sử sạch (tách biệt 100% Live)"]
    end

    subgraph T2["TẦNG 2: HÀNG ĐỢI PHÂN TÁN APACHE KAFKA 4.3.1 (PURE KRAFT · :9092)"]
        K1["Topics: social.live.raw | social.sim.raw | social.flood.dlq (DLQ cách ly lỗi schema)"]
        K2["Khóa canonical_id + Atomic Local Spool dự phòng khi broker tạm gián đoạn"]
    end

    subgraph T3["TẦNG 3: XỬ LÝ LUỒNG PYSPARK 4.2 + DELTA LAKE 4.4 + GIS + AI"]
        SP1["Structured Streaming (foreachBatch checkpoint + Watermark 24h + Rollup 1 giờ)"]
        SP2["Delta Lake ACID MERGE theo khóa băm SHA-256 report_version (0 bản ghi trùng) + Compaction Snappy"]
        SP3["Định vị OSM 3 cụm TP.HCM (88.012 đường · ≤1,5 km · 168 phường/xã NQ 1685 · 122 CSGT PC08)"]
        SP4["AI Microservice :8001 (HA1 AllSyn): Fast Path PhoBERT + Slow Path bất đồng bộ CLIP/PhoWhisper/BARTpho"]
        SP5["Veracity LogReg Hiệu chuẩn (Open-Meteo mưa + Triều cường + Đồng thuận 500m/60m, 0 rò rỉ tương lai)"]
    end

    subgraph T4["TẦNG 4: KHO ĐỌC NHANH REDIS 7.2 (:6379) & FAILOVER 70×"]
        R1["Redis GEO + ZSET + Hash (TTL 24h) · Phản hồi 2,77 ms (Cache 2s) / 7,25 ms (trực tiếp)"]
        R2["Dò socket TCP 80 ms → Tự chuyển Atomic Local JSON (live_stream_state.json) trong 98,65 ms"]
    end

    subgraph T5["TẦNG 5: GIAO DIỆN ĐIỀU HÀNH GIS 7 PHÂN HỆ (:8050)"]
        UI["Leaflet Heatmap 4 lớp màu (chỉ hiện confirmed, 0 rejected) · 168 Phường/Xã · 6h ECharts · Lưu lượng · Dòng tin · Sức khỏe HT · Pool Apify"]
    end

    T1 --> T2 --> T3
    SP1 --> SP2
    SP1 --> SP3 --> SP4 --> SP5 --> T4 --> T5
```

---

## 2. Chi tiết Các Động cơ & Thành phần Cốt lõi (Phiên bản v2.0)

### 2.1. Tầng 1 — Thu nạp Đa nguồn Song song (`pipeline/`)
1. **Live Free Crawler (`pipeline/live_free_crawler.py`, 16 ThreadPool Workers, 0 đồng chi phí):**
   - **Cổng Thông tin 1022 TP.HCM:** Xác thực public token Keycloak SSO, gọi API `/pe/petition/--search-public`, bóc tách địa chỉ đường chi tiết từ `takePlaceAt.fullAddress`, loại bỏ đơn khiếu nại hành chính/hóa đơn nước.
   - **VOV Giao thông Live Ticker:** Quét tin kẹt xe/đường ngập/chết máy giờ cao điểm.
   - **YouTube Videos & Shorts `<24h`:** Dùng bộ lọc 24h kết hợp `yt-dlp`, phân tầng độ tươi (`<2h`, `2–4h`, `4–24h`), bỏ video công chiếu (`is_upcoming`).
   - **5 Báo chí chính thống (RSS trực tiếp) + Google/Bing RSS:** VnExpress, Tuổi Trẻ, Thanh Niên, Dân Trí, Pháp Luật TP.HCM; tích hợp **Circuit Breaker** tự ngắt tạm 5 phút khi gặp giới hạn HTTP 429/503.
2. **Apify Deep Social Poller (`pipeline/multi_poller.py`, tùy chọn `--enable-apify`):**
   - Hỗ trợ xoay vòng tự động **9 tài khoản miễn phí** (`data/apify_token_pool.json` — gitignored, quản trị tại Panel 7) cho TikTok (`clockworks~free-tiktok-scraper`) và Facebook (`danek~facebook-search-ppr`).
3. **Simulation Replayer (`pipeline/simulation_replayer.py`, `--mode simulation`):**
   - Phát lại **3.818 sự kiện lịch sử sạch** từ `data/processed/hcmc_flood_annotated_v1.json` kết hợp tham chiếu `data/gazetteer_dynamic_cache.json`. Khi chuyển đổi chế độ (`live` ↔ `simulation`), hệ thống dọn sạch khóa Redis cũ để **chống nhiễm chéo tuyệt đối** giữa dữ liệu trực tiếp và dữ liệu mô phỏng.

### 2.2. Tầng 2 & 3 — Kafka 4.3.1 KRaft, PySpark 4.2 & Delta Lake 4.4.1 (`bigdata/`)
- **Apache Kafka 4.3.1 Pure KRaft (`bigdata/docker-compose.yml`):** Không cần ZooKeeper, chạy gọn 3 container (`se363-kafka-kraft :9092`, `se363-kafka-ui :8080`, `se363-redis-serving :6379`). Phân tách 3 topic (`social.live.raw`, `social.sim.raw`, `social.flood.dlq`) và cơ chế **Atomic Local Spool** (`os.replace + fsync`) không mất bản tin khi mất broker.
- **PySpark Structured Streaming (`bigdata/streaming/structured_flood_stream.py`, `spark_flood_processor.py`):**
  - Xử lý vi lô có checkpoint khôi phục sau sự cố (`Crash-Replay` đạt **`0` bản ghi trùng**), gom cụm không–thời gian tất định bán kính **400 m / 45 phút**, và bảng tổng hợp theo giờ (`hourly_report_counts.py`) với **Watermark 24 giờ**.
  - Lưu trữ lịch sử trên **Delta Lake 4.4.1 (`bigdata/lakehouse/delta_reports.py`)** bằng thao tác **ACID `MERGE`** theo khóa băm SHA-256 `report_version` kèm tác vụ nén **Snappy Parquet (`compaction_job.py`)**.

### 2.3. Định vị Ngoại tuyến OSM 3 Cụm TP.HCM (`core/road_geometry.py`, `core/gazetteer.py`)
- Sử dụng chỉ mục SQLite chỉ đọc cục bộ `data/osm_named_roads.sqlite3` xây dựng từ **`vietnam-261121.osm.pbf`** (`88.012` đoạn đường có tên / `35.349` tên đường duy nhất) phủ đủ **3 cụm TP.HCM mở rộng** (TP.HCM cũ, Bình Dương cũ, Bà Rịa–Vũng Tàu cũ & Côn Đảo), kết hợp **168 phường/xã Nghị quyết 1685** (`data/hcmc_168_administrative_units.json`) và **122 điểm ngập CSGT PC08** (`data/csgt_122_flood_hotspots.json`, gồm 83 điểm mưa + 39 điểm triều).
- **4 nâng cấp cốt lõi bản v2.0 (T-A1):**
  1. Khóa chiếu tim đường trong bán kính **≤ 1,5 km** so với điểm neo để chặn tuyệt đối lỗi nhảy tọa độ xa do trùng tên đường giữa các khu vực (**`28 → 0` ca nhảy xa > 1,5 km**).
  2. Khóa ranh giới **54 tên phường/xã trùng lặp** giữa 3 cụm hành chính và hỗ trợ đa vùng không loại trừ Bình Dương / BR-VT.
  3. Bộ tách từ giải mã **hashtag không dấu dính liền** (ví dụ `#hunglongbinhchanh` → Xã Hưng Long).
  4. Kiểm định minh bạch: bộ phát triển `194/200` (**`97,00%`**), mẫu ngẫu nhiên độc lập `N = 150` đạt **`135/150` (`90,00%`, Wilson 95% CI `[84,16%; 93,85%]`)**, tốc độ tra cứu trung vị **`18,63 ms`**.

### 2.4. Dịch vụ AI 2 Nhánh `HA1 AllSyn` (`:8001`) & Xác thực Hồi quy Logistic (`pipeline/veracity_checker.py`)
- **Dịch vụ AI (`:8001`):** Vận hành cặp trọng số khóa `HA1 AllSyn` (`a602095b4582e59945a3b2e4c877cb5a15956bdb`): Fast Path `PhoBERT-base-v2` (24,7–39,4 ms CPU; 49,67% Strict F1) và Slow Path bất đồng bộ `CLIP ViT-B/32` + `PhoWhisper-base` + `BARTpho-syllable` (ghi bản ghi văn bản đầu sau `0,106 s`, cập nhật media nền sau `4,949 s`). Xem chi tiết tại `AI_MICROSERVICE_QUICKSTART.md`.
- **Mô hình Veracity Hồi quy Logistic hiệu chuẩn (T-A2 / v8):**
  $$P(\text{ngập thật}) = \sigma(10,6235 \cdot C_{\text{content}} + 2,4999 \cdot W_{\text{weather}} + 2,1210 \cdot K_{\text{consensus}} - 8,2233)$$
  - Tách độc lập bằng chứng ngữ nghĩa $C_{\text{content}}$ (trọng số chuẩn hóa 83,7%) khỏi bộ ba ASTE; khóa cứng `rejected` khi $C_{\text{content}} \le 0,20$; chỉ xét đồng thuận $K_{\text{consensus}}$ từ các báo cáo đến trước (`0/80` rò rỉ tương lai); kết hợp lượng mưa Open-Meteo có cache chống gọi trùng & 39 điểm triều CSGT.
  - Kết quả kiểm định: 5-fold Stratified CV đạt **`95,43%` F1** (giảm báo nhầm `29 → 3` FP, ROC-AUC `0,9826`, Brier `0,0347`); tập mới độc lập Lượt 3 (v8) đạt **`86,96%` F1** (`69/84` mẫu chấm được: TP 30, TN 30, FP 5, FN 4); bản đồ chỉ hiển thị trạng thái `confirmed` (**`0` tin `rejected` lọt lên bản đồ**).

### 2.5. Tầng 4 & 5 — Redis Hot Store, Failover 70× & Dashboard 7 Phân hệ (`dashboard/`)
- **Redis 7.2 (`:6379`, 256 MB LRU, TTL 24h):** Phản hồi `GET /api/realtime-heatmap` ở mức **`2,77 ms`** (nhờ snapshot cache 2s) và **`7,25 ms`** (đọc Redis trực tiếp). Khi Redis ngừng hoạt động, cơ chế dò socket TCP **80 ms** tự động chuyển sang đọc tệp nguyên tử `data/live_stream_state.json` trong **`98,65 ms`** (**nhanh hơn 70 lần** so với độ trễ treo 6,9 giây trước tối ưu).
- **Dashboard 7 phân hệ (`:8050`):** Xem chi tiết tại `MODULAR_MULTI_PANEL_DASHBOARD_ARCHITECTURE.md`.

---

## 3. Kết quả Kiểm định Hiệu năng & Tin cậy Đã Khóa

| Hạng mục kiểm thử | Kịch bản đo thực tế | Kết quả đo được | Lệnh tái lập |
| :--- | :--- | :--- | :--- |
| **Tải đột biến & bền bỉ** | `1.230` sự kiện burst (10 ev/s + 30 burst) & `1.530` sự kiện bền bỉ vào bảng Delta ~10K dòng | **`0` bản ghi trùng**, vi lô trung vị `10,87 s`, P95 sink `16,99 s` | `python scripts/pipeline/benchmark_structured_stream.py --seconds 120 --rate 10 --burst 30 --with-history` |
| **Phục hồi Crash-Replay & Failover** | Tiêm lỗi ngắt trước khi ghi Delta + tắt/bật lại Redis | **ĐẠT (`0` trùng trên Raw/Delta/Redis)**; Failover **`98,65 ms`** | `python scripts/pipeline/verify_stream_recovery.py` |
| **Kiểm thử tự động toàn dự án** | Unit tests, contract AI, GIS, Veracity, Spark Watermark | **`153` đạt / `1` bỏ qua (`154` tests)** | `.\run_demo.ps1 test` |
| **Đối chiếu toàn luồng HA1 (400 bài)** | Phát lại 400 bài Đợt A qua Kafka → Spark → AI → Delta → Redis → API | `355/355` bài có vị trí qua AI; định vị `194/200`, xác nhận `97/100` & `0` FP | `results/v2_experiments/phase_b/ha1_e2e.json` |
| **Live E2E Docker thực tế (30/12)** | `run_streaming_pipeline.py --mode simulation --enable-ai --interval 5` | AI `4/4 active` (`6,73 s`); PySpark nạp `335` cụm `confirmed` sau `47,1 s`; `6/6` API `:8050` trả `200 OK` | `live_e2e_demo_verification_30122026.json` |

---

## 4. Cẩm nang Khởi chạy Hệ thống (Windows PowerShell)

### Yêu cầu môi trường
- **Python 3.10+**, **OpenJDK 17** (`JAVA_HOME` cho PySpark 4.2), **Docker Desktop**, **FFmpeg** (hoặc `imageio-ffmpeg`), tệp `data/osm_named_roads.sqlite3` (chép từ `05_GIS_Va_Checkpoints/osm_named_roads.sqlite3` nếu chạy từ GitHub/ZIP) và cặp trọng số `HA1 AllSyn` (`install_ha1` + `verify_ha1 --activate`).

### Phương án A: Khởi chạy 1 lệnh qua `run_demo.ps1` (Khuyến nghị)
```powershell
# 1. Khởi động cụm Docker (Kafka 4.3.1 KRaft :9092, Kafka-UI :8080, Redis 7.2 :6379)
docker compose -f bigdata/docker-compose.yml up -d

# 2. Khởi chạy toàn hệ thống (AI :8001 + PySpark + Dashboard :8050)
.\run_demo.ps1 live-ai      # Chế độ Trực tiếp (<24h, 5 nguồn miễn phí) + AI 4/4 HA1 AllSyn
.\run_demo.ps1 sim-ai       # Chế độ Mô phỏng lịch sử (3.818 sự kiện sạch) + AI 4/4 HA1 AllSyn
.\run_demo.ps1 live-full    # Chế độ Trực tiếp + AI 4/4 + Apify MXH (khi demo)

# Các lệnh vận hành tiện ích tích hợp sẵn trong run_demo.ps1:
.\run_demo.ps1 status       # Kiểm tra nhanh Docker + AI :8001 + Dashboard :8050
.\run_demo.ps1 failover     # Tắt / bật lại container Redis để kiểm chứng trực tiếp Failover JSON
.\run_demo.ps1 test         # Chạy toàn bộ bộ kiểm thử tự động & đánh giá OSM
```
*(Lưu ý: PySpark cần khoảng 30–50 giây để khởi động JVM và đẩy vi lô đầu tiên vào Redis.)*

- **Dashboard Điều hành 7 Phân hệ:** `http://127.0.0.1:8050`
- **AI Microservice Health (`HA1 AllSyn`):** `http://127.0.0.1:8001/health`
- **Kafka UI Giám sát Topic:** `http://127.0.0.1:8080`

### Phương án B: Kiểm tra & Dọn sạch Trạng thái Thủ công
```powershell
# Xem các topic Kafka và số sự kiện nóng trong Redis
docker exec -it se363-kafka-kraft /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --list
docker exec -it se363-redis-serving redis-cli ZCARD flood:timeline:zset

# Tắt cụm Docker an toàn sau khi dừng pipeline (Ctrl + C)
docker compose -f bigdata/docker-compose.yml down
```

---

## 5. Ghi nhận Trung thực Các Hạn chế Thu nạp Dữ liệu Thực tế

1. **Nền tảng Threads (Meta):** Google News RSS không lập chỉ mục bài đăng mạng xã hội `threads.net`, DuckDuckGo chặn bot (HTTP 202) và Threads yêu cầu phiên đăng nhập GraphQL riêng; hiện hệ thống tập trung ổn định vào 5 kênh miễn phí (1022, VOV, 5 báo RSS, YouTube, Google/Bing) và Apify cho TikTok/Facebook.
2. **Bài đăng Facebook chỉ gồm ảnh không có văn bản & nhóm kín:** Các bài trong nhóm kín hoặc hoàn toàn không có caption chữ không thể tự đối chiếu tên đường bằng văn bản (luồng Slow Path CLIP chỉ chấm xác suất cảnh ngập khi có URL media công khai).
3. **Độ tươi của tìm kiếm TikTok khi thời tiết khô ráo:** Khi TP.HCM không có mưa lớn trong 24 giờ gần nhất, kết quả tìm kiếm TikTok ưu tiên video có lượng tương tác cao từ đợt mưa cũ và bị bộ lọc độ tươi `≤ 24 giờ` chủ động loại bỏ để tránh báo ngập giả.
