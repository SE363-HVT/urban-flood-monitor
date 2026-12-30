# Hướng dẫn Cài đặt & Vận hành AI Microservice RadiNet v2.0 (Cổng 8001 — `HA1 AllSyn`)

- **Phiên bản tài liệu:** `v2.0` (Cập nhật chốt: 30/12/2026)
- **Phạm vi:** Dịch vụ suy luận AI đa phương thức 2 nhánh (`bigdata/ai_service/ai_microservice.py`, cổng `:8001`) tích hợp cặp trọng số vận hành chính thức **`HA1 AllSyn`**.
- **Kho trọng số HuggingFace:** `https://huggingface.co/RyanWithIT/radinet-v2-ha-checkpoints`
- **Phiên bản khóa (revision):** `a602095b4582e59945a3b2e4c877cb5a15956bdb` (14 tệp, ~1,1 GB, đối chiếu SHA-256/SHA-1 qua `scripts/benchmarks/ha1_files.json`)

---

## 1. Kiến trúc AI 2 Nhánh (Dual-Path Multimodal Architecture)

Dịch vụ AI (`:8001`, FastAPI + Uvicorn) tách biệt rõ luồng văn bản thời gian thực và luồng đa phương tiện bất đồng bộ nhằm bảo đảm tốc độ xử lý streaming mà không chặn PySpark:

| Nhánh suy luận | Mô hình vận hành (`HA1 AllSyn`) | Vai trò & Cấu hình chốt | Độ trễ / Hiệu năng đã đo |
| :--- | :--- | :--- | :--- |
| **Branch 1 — Fast Path** | `PhoBERT-base-v2` (Span-ASTE, epoch 22) | Trích xuất bộ ba `[Aspect \| Opinion \| Polarity]` trực tiếp từ tiêu đề/văn bản tin; giữ nguyên văn vị trí từ, không sinh ảo giác. | **24,7–39,4 ms/câu** trên CPU (`verify_ha1`); đạt **49,67% Strict F1 / 66,73% IoU-50 F1** trên tập test khóa 688 câu (`+3,80` vs. Real-only, `p = 0,0158`). |
| **Branch 2 — Slow Path (Vision)** | `openai/clip-vit-base-patch32` | Chấm điểm xác nhận cảnh đường ngập từ ảnh/thumbnail trích trực tiếp trong RAM (`pipeline/multimodal_streamer.py`). | Tự tải từ HuggingFace lần đầu; chạy nền không chặn luồng tin văn bản. |
| **Branch 2 — Slow Path (Audio ASR)** | `vinai/phowhisper-base` | Tách âm thanh WAV PCM 16 kHz trực tiếp qua pipe `yt-dlp` → `FFmpeg` (0 MB file tạm đĩa) và phiên âm lời nói tiếng Việt. | Ghi bản ghi văn bản đầu sau **0,106 s**, hoàn tất bổ sung đa phương tiện bất đồng bộ sau **4,949 s** (mẫu kiểm thử đường ống). |
| **Branch 2 — Slow Path (ASTE Fusion)** | `BARTpho-syllable` (epoch 25, `num_beams=4`, `max_length=216`, `no_repeat_ngram_size=0`) | Hợp nhất văn bản + phụ đề âm thanh để trích xuất bộ ba đa phương tiện. | **335,7–689,0 ms/câu** trên CPU (`verify_ha1`); đạt **42,80% Strict F1 / 58,99% IoU-50 F1** (cao nhất họ BARTpho trên test 688 câu). |

> **Tách biệt trách nhiệm với Veracity:** Bộ ba ASTE từ `:8001` phục vụ trích xuất địa điểm–mức độ–sắc thái và hiển thị trên Dashboard. Quyết định xác nhận sự kiện ngập (`confirmed` / `rejected`) được xử lý độc lập bằng mô hình **Hồi quy Logistic hiệu chuẩn** (`pipeline/veracity_checker.py`, `pipeline/incident_score.py`), tránh vòng lặp tự khuếch đại lỗi.

---

## 2. Yêu cầu Môi trường & Cài đặt (Windows PowerShell)

```powershell
# Bước 1: Nhân bản kho mã nguồn chính thức (nhánh main) & tạo môi trường ảo .venv
git clone https://github.com/SE363-HVT/urban-flood-monitor.git
cd urban-flood-monitor
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Bước 2: Cài đặt thư viện Big Data (requirements.txt) + thư viện AI & Đa phương tiện
pip install -r requirements.txt
pip install torch transformers sentencepiece fastapi uvicorn httpx yt-dlp tqdm opencv-python imageio-ffmpeg

# (Tùy chọn cài FFmpeg cấp hệ thống ngoài imageio-ffmpeg):
# winget install Gyan.FFmpeg
```

---

## 3. Tải, Đối chiếu Toàn vẹn & Kích hoạt Cặp Trọng số `HA1 AllSyn`

Không cần sao chép tay trọng số. Hệ thống cung cấp quy trình cài đặt và kiểm chứng tự động (`scripts/benchmarks/install_ha1.py` & `verify_ha1.py`):

```powershell
# 1. Tải đủ 14 tệp (~1,1 GB) vào AI/local_ha/a602095b4582e59945a3b2e4c877cb5a15956bdb/ và đối chiếu SHA-256/SHA-1
python -B -m scripts.benchmarks.install_ha1

# 2. Kiểm tra đối chiếu 16 câu dev đầu + 2 API văn bản (/predict-fast, /predict-slow);
#    chỉ khi đạt 0 sai lệch mới ghi tệp kích hoạt active.json
python -B -m scripts.benchmarks.verify_ha1 --activate

# 3. Xác minh lại cấu hình mặc định trong tiến trình mới
python -B -m scripts.benchmarks.verify_ha1
```

**Cơ chế ưu tiên & an toàn cấu hình:**
- Khi khởi động, `ai_microservice.py` tự động nạp cặp `HA1 AllSyn` đã kích hoạt (`active.json`) và công bố trường `ha1_revision = "a602095b4582e59945a3b2e4c877cb5a15956bdb"` tại `/health`.
- Nếu cần chỉ định checkpoint thử nghiệm khác, đặt biến môi trường `AI_PHOBERT_CHECKPOINT_DIR` hoặc `AI_BARTPHO_CHECKPOINT_DIR` (sẽ ưu tiên cấu hình thủ công và tắt tự chọn `HA1`).
- Hai mô hình bổ trợ `openai/clip-vit-base-patch32` và `vinai/phowhisper-base` tự động tải từ HuggingFace trong lần khởi động đầu tiên và ưu tiên đọc cache cục bộ (`local_files_only=True`) ở các lần chạy sau.

---

## 4. Khởi chạy & Kiểm tra Endpoint Thực tế

### 4.1. Khởi chạy độc lập dịch vụ AI (:8001)
```powershell
.\.venv\Scripts\python.exe bigdata\ai_service\ai_microservice.py --port 8001
```

### 4.2. Khởi chạy đồng bộ cùng toàn hệ thống 5 tầng (Khuyến nghị)
```powershell
docker compose -f bigdata/docker-compose.yml up -d
.\run_demo.ps1 live-ai      # Chế độ Trực tiếp (<24h, 5 nguồn miễn phí) + AI 4/4 mô hình
.\run_demo.ps1 sim-ai       # Chế độ Mô phỏng lịch sử (3.818 sự kiện sạch) + AI 4/4 mô hình
```

### 4.3. Danh sách API & Lệnh kiểm tra nhanh

| Phương thức & Đường dẫn | Chức năng |
| :--- | :--- |
| `GET /` và `GET /health` | Trả trạng thái sẵn sàng của 4/4 mô hình (`phobert_fast`, `clip_vision`, `phowhisper_asr`, `bartpho_fusion`), `device`, `ha1_revision`. |
| `POST /api/v1/predict-fast` | Chạy Fast Path `PhoBERT-base-v2` trên trường `{"text": "..."}`, trả danh sách `triplets`, `content_confidence_score` và `latency_ms`. |
| `POST /api/v1/predict-slow` | Chạy Slow Path (`CLIP` + `PhoWhisper` + `BARTpho`) trên văn bản + media URL/ảnh/âm thanh. |
| `POST /api/v1/predict-multimodal` | Cổng hợp nhất tự động định tuyến Fast Path hoặc Slow Path theo dữ liệu đính kèm (tương thích hoàn toàn với PySpark & Veracity). |

```powershell
# 1. Kiểm tra sức khỏe dịch vụ (kỳ vọng: status=healthy, 4/4 active, ha1_revision=a602095b...)
Invoke-RestMethod http://127.0.0.1:8001/health | ConvertTo-Json -Depth 4

# 2. Gọi thử trích xuất Fast Path trực tiếp trên câu hiện trường
$body = @{ text = "Đường Nguyễn Hữu Cảnh ngập sâu lút nửa bánh xe, nhiều xe chết máy hàng loạt." } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8001/api/v1/predict-fast -ContentType "application/json; charset=utf-8" -Body $body | ConvertTo-Json -Depth 5
```

> **Minh chứng kiểm định vận hành:** Xem chi tiết kết quả đối chiếu 688 câu dev (`ha1_dev.json`), kiểm tra dịch vụ (`ha1_service.json`), phát lại toàn luồng 400 bài Kafka→Spark→AI→Delta→Redis (`ha1_e2e.json`) và đối chiếu Live Docker ngày 30/12/2026 tại `results/v2_experiments/phase_b/HA1.md` và `live_e2e_demo_verification_30122026.json`.
