#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/figures/build_se363_report_figures.py
--------------------------------------------------------------------------------
Generates 5 publication-grade, understated IEEE/ACM academic figures (restrained
2-tone steel-navy & neutral slate palette, flat crisp hairlines, zero flashy
neon/plastic gradients or shadows) using 100% verified metrics from D:\\SE363_RAWDATA.

Outputs in documents/se363_final_report/figures/:
  - fig_se363_01_architecture.png       (End-to-End 5-Tier Big Data + AI Architecture)
  - fig_se363_02_ai_dual_path.png       (Dual-Path AI Microservice + 3-Layer Veracity Engine)
  - fig_se363_03_system_benchmarks.png  (Measured System Latency, Burst Load & OSM Geolocation)
  - fig_se363_04_dataset_overview.png   (12,749-Record ASTE Corpus & Stage-0 Zero-Leakage Splits)
  - fig_se363_05_ai_benchmark.png       (10-Model Strict F1 Matrix & SemEval-V2 Evaluations)
"""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT_DIR / "documents" / "se363_final_report" / "figures"

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


def find_browser() -> str:
    for p in CHROME_CANDIDATES:
        if os.path.exists(p):
            return p
    for name in ("chrome", "msedge", "chromium"):
        found = shutil.which(name)
        if found:
            return found
    raise RuntimeError("No Chrome/Edge found for figure rendering.")


# Restrained IEEE / Springer Academic Print Palette:
#   Primary Navy-Slate : #1E3A5F
#   Secondary Slate    : #475569 / #64748B
#   Neutral Ink        : #0F172A / #1E293B
#   Subtle Fill        : #F8FAFC / #F1F5F9 / #EEF2F6
#   Hairline Border    : #CBD5E1 / #94A3B8
#   Muted Semantic     : #2F5D50 (sage), #8C6226 (ochre), #8E2C2C (muted brick)
BASE_CSS = """
  * { box-sizing: border-box; -webkit-print-color-adjust: exact !important; }
  html, body {
    margin: 0; padding: 0; background: #ffffff; color: #0f172a;
    font-family: "Segoe UI", Arial, Helvetica, sans-serif;
    overflow: hidden;
  }
  .hdr {
    display: flex; justify-content: space-between; align-items: baseline; gap: 20px;
    border-bottom: 1.5px solid #1e3a5f; padding-bottom: 6px; margin-bottom: 12px;
  }
  .hdr h1 { margin: 0; font-size: 14px; font-weight: 700; color: #0f172a; letter-spacing: 0.1px; flex-shrink: 1; }
  .hdr span { font-size: 10px; font-weight: 500; color: #475569; text-align: right; flex-shrink: 0; }
"""


# ==============================================================================
# FIGURE 1: END-TO-END 5-TIER ARCHITECTURE — IEEE FLAT VECTOR STYLE
# ==============================================================================
def html_fig1_architecture() -> tuple[str, int, int]:
    w, h = 1120, 565
    html = f"""<!DOCTYPE html><html lang="vi"><head><meta charset="UTF-8"/>
<style>{BASE_CSS}
  .wrap {{ width: {w}px; min-height: {h}px; padding: 14px 18px 16px 18px; background: #ffffff; }}
</style></head><body><div class="wrap">
  <div class="hdr">
    <h1>KIẾN TRÚC TỔNG THỂ 5 TẦNG HỆ THỐNG RADINET — BIG DATA STREAMING &amp; MULTIMODAL AI</h1>
    <span>TP. Hồ Chí Minh &amp; Vùng Đô thị Mở rộng (168 phường/xã — NQ 1685)</span>
  </div>
  <svg viewBox="0 0 1084 498" width="1084" height="498" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif">
    <defs>
      <marker id="arr-k" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto">
        <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="#1e3a5f"/>
      </marker>
      <marker id="arr-g" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">
        <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="#475569"/>
      </marker>
    </defs>

    <!-- Section labels -->
    <rect x="4" y="2" width="760" height="22" rx="2" fill="#f1f5f9" stroke="#cbd5e1" stroke-width="1"/>
    <text x="384" y="16.5" text-anchor="middle" font-size="10" font-weight="700" fill="#1e3a5f" letter-spacing="0.6">LUỒNG XỬ LÝ DỮ LIỆU LỚN THỜI GIAN THỰC (REAL-TIME PIPELINE)</text>
    <rect x="778" y="2" width="302" height="22" rx="2" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1"/>
    <text x="929" y="16.5" text-anchor="middle" font-size="10" font-weight="700" fill="#334155" letter-spacing="0.6">PHÂN HỆ PHỤ TRỢ, LAKEHOUSE &amp; DỰ PHÒNG</text>

    <!-- ===== TIER 1 ===== -->
    <rect x="4" y="34" width="760" height="74" rx="3" fill="#ffffff" stroke="#475569" stroke-width="1.2"/>
    <rect x="4" y="34" width="84" height="74" rx="2" fill="#eef2f6" stroke="#475569" stroke-width="1.2"/>
    <text x="46" y="65" text-anchor="middle" font-size="9.5" font-weight="700" fill="#475569">TẦNG 1</text>
    <text x="46" y="82" text-anchor="middle" font-size="11.5" font-weight="700" fill="#1e3a5f">THU NẠP</text>

    <text x="102" y="54" font-size="11.5" font-weight="700" fill="#0f172a">Thu nạp Đa nguồn Song song (16 Workers) &amp; Chuẩn hóa Hợp đồng Dữ liệu</text>
    <rect x="102" y="63" width="138" height="33" rx="2" fill="#f8fafc" stroke="#94a3b8" stroke-width="0.9"/>
    <text x="171" y="77" text-anchor="middle" font-size="9.3" font-weight="700" fill="#0f172a">Cổng 1022 &amp; VOV</text>
    <text x="171" y="89" text-anchor="middle" font-size="8.2" fill="#475569">Keycloak API + Ticker</text>

    <rect x="248" y="63" width="146" height="33" rx="2" fill="#f8fafc" stroke="#94a3b8" stroke-width="0.9"/>
    <text x="321" y="77" text-anchor="middle" font-size="9.3" font-weight="700" fill="#0f172a">Báo chí RSS &amp; YouTube</text>
    <text x="321" y="89" text-anchor="middle" font-size="8.2" fill="#475569">5 RSS + yt-dlp/API &lt;24h</text>

    <rect x="402" y="63" width="154" height="33" rx="2" fill="#f8fafc" stroke="#94a3b8" stroke-width="0.9"/>
    <text x="479" y="77" text-anchor="middle" font-size="9.3" font-weight="700" fill="#0f172a">MXH TikTok / Facebook</text>
    <text x="479" y="89" text-anchor="middle" font-size="8.2" fill="#475569">Google RSS + Apify (9 keys)</text>

    <rect x="564" y="63" width="188" height="33" rx="2" fill="#eef2f6" stroke="#1e3a5f" stroke-width="1"/>
    <text x="658" y="77" text-anchor="middle" font-size="9.3" font-weight="700" fill="#1e3a5f">Producer + Spam Filter</text>
    <text x="658" y="89" text-anchor="middle" font-size="8.2" fill="#334155">canonical_id • Circuit Breaker</text>

    <!-- Side 1 -->
    <path d="M 778,71 L 766,71" stroke="#475569" stroke-width="1.2" stroke-dasharray="3,2" marker-end="url(#arr-g)"/>
    <rect x="778" y="34" width="302" height="74" rx="3" fill="#f8fafc" stroke="#94a3b8" stroke-width="1"/>
    <text x="792" y="53" font-size="10.8" font-weight="700" fill="#0f172a">Chế độ Mô phỏng &amp; Spool Cục bộ</text>
    <text x="792" y="70" font-size="9.2" fill="#334155">&bull; Simulation Replayer: 3,818 sự kiện lịch sử sạch</text>
    <text x="792" y="85" font-size="9.2" fill="#334155">&bull; Atomic Local Spool (os.replace+fsync) khi mất Kafka</text>
    <text x="792" y="99" font-size="9.2" fill="#334155">&bull; DLQ (social.flood.dlq) cách ly bản tin sai schema</text>

    <line x1="384" y1="108" x2="384" y2="128" stroke="#1e3a5f" stroke-width="1.5" marker-end="url(#arr-k)"/>

    <!-- ===== TIER 2 ===== -->
    <rect x="4" y="130" width="760" height="68" rx="3" fill="#ffffff" stroke="#475569" stroke-width="1.2"/>
    <rect x="4" y="130" width="84" height="68" rx="2" fill="#eef2f6" stroke="#475569" stroke-width="1.2"/>
    <text x="46" y="159" text-anchor="middle" font-size="9.5" font-weight="700" fill="#475569">TẦNG 2</text>
    <text x="46" y="176" text-anchor="middle" font-size="11.5" font-weight="700" fill="#1e3a5f">HÀNG ĐỢI</text>

    <text x="102" y="151" font-size="11.5" font-weight="700" fill="#0f172a">Apache Kafka 4.3.1 (Pure KRaft Mode — Docker, Port 9092)</text>
    <text x="102" y="168" font-size="9.5" fill="#334155">&bull; Loại bỏ ZooKeeper (JVM 1 GB, container 1.5 GB) &bull; Lưu giữ 24 giờ &bull; Khóa phân vùng canonical_id chống trùng tầng 1.</text>
    <text x="102" y="184" font-size="9.5" fill="#334155">&bull; 3 Topics: social.live.raw (trực tiếp) | social.sim.raw (mô phỏng) | social.flood.dlq (lỗi) &bull; Giám sát Kafka-UI (:8080).</text>

    <!-- Side 2: AI Microservice -->
    <rect x="778" y="130" width="302" height="114" rx="3" fill="#ffffff" stroke="#1e3a5f" stroke-width="1.3"/>
    <rect x="778" y="130" width="302" height="24" rx="2" fill="#eef2f6" stroke="#1e3a5f" stroke-width="1.2"/>
    <text x="792" y="146" font-size="10.6" font-weight="700" fill="#1e3a5f">AI Microservice 2 Nhánh (FastAPI :8001)</text>
    <text x="792" y="170" font-size="9.3" font-weight="700" fill="#0f172a">1. Fast Path (Text — 29–39 ms CPU):</text>
    <text x="802" y="184" font-size="8.9" fill="#334155">PhoBERT-base-v2 ASTE (best_phobert_aste.pt)</text>
    <text x="792" y="201" font-size="9.3" font-weight="700" fill="#0f172a">2. Slow Path (Video/Image Đa phương thức):</text>
    <text x="802" y="215" font-size="8.9" fill="#334155">CLIP ViT-B/32 + PhoWhisper + BARTpho-syllable</text>
    <text x="792" y="233" font-size="8.7" font-style="italic" fill="#475569">Timeout thích ứng (0.5s / 3.5s) + Heuristic Fallback</text>

    <line x1="384" y1="198" x2="384" y2="218" stroke="#1e3a5f" stroke-width="1.5" marker-end="url(#arr-k)"/>

    <!-- ===== TIER 3 ===== -->
    <rect x="4" y="220" width="760" height="104" rx="3" fill="#f8fafc" stroke="#1e3a5f" stroke-width="1.6"/>
    <rect x="4" y="220" width="84" height="104" rx="2" fill="#1e3a5f"/>
    <text x="46" y="263" text-anchor="middle" font-size="9.5" font-weight="600" fill="#cbd5e1">TẦNG 3</text>
    <text x="46" y="280" text-anchor="middle" font-size="11" font-weight="700" fill="#ffffff">XỬ LÝ LUỒNG</text>
    <text x="46" y="295" text-anchor="middle" font-size="9.2" font-weight="600" fill="#e2e8f0">&amp; GIS / AI</text>

    <text x="102" y="241" font-size="11.8" font-weight="700" fill="#1e3a5f">PySpark 4.2.0 Structured Streaming (Checkpointed foreachBatch + Watermark 24h)</text>

    <rect x="102" y="251" width="208" height="62" rx="2" fill="#ffffff" stroke="#94a3b8" stroke-width="1"/>
    <text x="206" y="267" text-anchor="middle" font-size="9.6" font-weight="700" fill="#0f172a">Định vị OSM SQLite Offline</text>
    <text x="206" y="281" text-anchor="middle" font-size="8.6" fill="#334155">88,012 đoạn đường (18.63 ms)</text>
    <text x="206" y="294" text-anchor="middle" font-size="8.6" fill="#334155">168 Phường/Xã (NQ 1685)</text>
    <text x="206" y="306" text-anchor="middle" font-size="8.6" fill="#334155">122 Điểm ngập CSGT PC08</text>

    <rect x="318" y="251" width="218" height="62" rx="2" fill="#ffffff" stroke="#94a3b8" stroke-width="1"/>
    <text x="427" y="267" text-anchor="middle" font-size="9.6" font-weight="700" fill="#0f172a">Veracity Engine (3 Tầng)</text>
    <text x="427" y="281" text-anchor="middle" font-size="8.6" fill="#334155">0.40 Nội dung AI + 0.35 Mưa</text>
    <text x="427" y="294" text-anchor="middle" font-size="8.6" fill="#334155">Open-Meteo (Cache + In-flight)</text>
    <text x="427" y="306" text-anchor="middle" font-size="8.6" fill="#334155">+ 0.25 Đồng thuận (500m / 60p)</text>

    <rect x="544" y="251" width="208" height="62" rx="2" fill="#ffffff" stroke="#94a3b8" stroke-width="1"/>
    <text x="648" y="267" text-anchor="middle" font-size="9.6" font-weight="700" fill="#0f172a">Gom cụm &amp; Chống trùng lặp</text>
    <text x="648" y="281" text-anchor="middle" font-size="8.6" fill="#334155">Gom cụm tất định 400m / 45p</text>
    <text x="648" y="294" text-anchor="middle" font-size="8.6" fill="#334155">SHA-256 report_version hash</text>
    <text x="648" y="306" text-anchor="middle" font-size="8.6" fill="#334155">Tách trạng thái (Ngập / Rút / DB)</text>

    <path d="M 764,233 L 776,233" stroke="#1e3a5f" stroke-width="1.4" marker-end="url(#arr-k)"/>

    <!-- Side 3: Delta Lakehouse -->
    <path d="M 764,296 L 776,296" stroke="#1e3a5f" stroke-width="1.4" marker-end="url(#arr-k)"/>
    <rect x="778" y="254" width="302" height="96" rx="3" fill="#ffffff" stroke="#475569" stroke-width="1.2"/>
    <rect x="778" y="254" width="302" height="24" rx="2" fill="#f1f5f9" stroke="#475569" stroke-width="1.1"/>
    <text x="792" y="270" font-size="10.6" font-weight="700" fill="#0f172a">Delta Lake 4.4.1 &amp; Parquet Lakehouse</text>
    <text x="792" y="293" font-size="9.2" fill="#334155">&bull; ACID MERGE theo report_version (0 bản ghi trùng)</text>
    <text x="792" y="309" font-size="9.2" fill="#334155">&bull; Tổng hợp cửa sổ 1 giờ (Watermark 24h, UTC)</text>
    <text x="792" y="325" font-size="9.2" fill="#334155">&bull; Compaction nén Snappy Parquet (64 MB/partition)</text>
    <text x="792" y="341" font-size="9.2" fill="#334155">&bull; Cách ly dòng lỗi (Quarantine) &amp; Truy vấn DuckDB</text>

    <line x1="384" y1="324" x2="384" y2="346" stroke="#1e3a5f" stroke-width="1.5" marker-end="url(#arr-k)"/>

    <!-- ===== TIER 4 ===== -->
    <rect x="4" y="348" width="760" height="62" rx="3" fill="#ffffff" stroke="#475569" stroke-width="1.2"/>
    <rect x="4" y="348" width="84" height="62" rx="2" fill="#eef2f6" stroke="#475569" stroke-width="1.2"/>
    <text x="46" y="374" text-anchor="middle" font-size="9.5" font-weight="700" fill="#475569">TẦNG 4</text>
    <text x="46" y="391" text-anchor="middle" font-size="11.2" font-weight="700" fill="#1e3a5f">KHO NÓNG</text>

    <text x="102" y="369" font-size="11.5" font-weight="700" fill="#0f172a">Redis 7.2 In-Memory Serving Store (CQRS Read Path — Port 6379)</text>
    <text x="102" y="386" font-size="9.5" fill="#334155">&bull; Chỉ mục flood:geo:index (GEO) + flood:timeline:zset (ZSET) + flood:event:{{id}} (TTL 24h, 256MB allkeys-lru).</text>
    <text x="102" y="401" font-size="9.5" fill="#334155">&bull; Đọc 7.25 ms (uncached) / 2.77 ms (snapshot cache 2s) &bull; Dò socket TCP 80 ms chống nghẽn kết nối.</text>

    <!-- Side 4: Failover -->
    <path d="M 764,379 L 776,379" stroke="#475569" stroke-width="1.2" stroke-dasharray="3,2" marker-end="url(#arr-g)"/>
    <rect x="778" y="360" width="302" height="50" rx="3" fill="#f8fafc" stroke="#94a3b8" stroke-width="1"/>
    <text x="792" y="379" font-size="10.4" font-weight="700" fill="#0f172a">Cơ chế Failover Tự động (Zero Downtime)</text>
    <text x="792" y="397" font-size="9.1" fill="#334155">&bull; Tự chuyển đọc JSON cục bộ (98.65 ms) khi mất Redis</text>

    <line x1="384" y1="410" x2="384" y2="430" stroke="#1e3a5f" stroke-width="1.5" marker-end="url(#arr-k)"/>

    <!-- ===== TIER 5 ===== -->
    <rect x="4" y="432" width="1076" height="62" rx="3" fill="#1e3a5f"/>
    <text x="20" y="453" font-size="11.8" font-weight="700" fill="#ffffff">TẦNG 5 — GIAO DIỆN ĐIỀU HÀNH GIS 7 PHÂN HỆ (DASHBOARD :8050 • LEAFLET 1.9.4 + APACHE ECHARTS 5.5.0)</text>
    <text x="20" y="471" font-size="9.4" fill="#e2e8f0">[1] Bản đồ Nhiệt GIS + Pin Jitter &amp; 122 Điểm CSGT   |   [2] Xếp hạng 168 Phường/Xã (NQ 1685)   |   [3] Diễn biến 6h (NEG/NEU/POS)   |   [4] Tốc độ Thu thập</text>
    <text x="20" y="486" font-size="9.4" fill="#e2e8f0">[5] Dòng Tin Hiện trường Live Feed   |   [6] Sức khỏe Hệ thống (AI / Kafka / Redis / OSM SHA-256)   |   [7] Quản trị Pool 9 Tài khoản Apify</text>
  </svg>
</div></body></html>"""
    return html, w, h


# ==============================================================================
# FIGURE 2: DUAL-PATH MULTIMODAL AI + VERACITY — FLAT ACADEMIC FLOWCHART
# ==============================================================================
def html_fig2_ai_dual_path() -> tuple[str, int, int]:
    w, h = 1060, 464
    html = f"""<!DOCTYPE html><html lang="vi"><head><meta charset="UTF-8"/>
<style>{BASE_CSS}
  .wrap {{ width: {w}px; min-height: {h}px; padding: 14px 18px 16px 18px; background: #ffffff; }}
</style></head><body><div class="wrap">
  <div class="hdr">
    <h1>KIẾN TRÚC AI ĐA PHƯƠNG THỨC 2 NHÁNH (:8001) &amp; ĐỘNG CƠ VERACITY 3 TẦNG</h1>
    <span>Fast Path (PhoBERT) • Slow Path (CLIP + PhoWhisper + BARTpho)</span>
  </div>
  <svg viewBox="0 0 1024 388" width="1024" height="388" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif">
    <defs>
      <marker id="ak" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto">
        <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="#1e3a5f"/>
      </marker>
      <marker id="as" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto">
        <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="#475569"/>
      </marker>
    </defs>

    <!-- Input Box -->
    <rect x="6" y="132" width="142" height="104" rx="3" fill="#f8fafc" stroke="#1e3a5f" stroke-width="1.3"/>
    <text x="77" y="156" text-anchor="middle" font-size="10.8" font-weight="700" fill="#1e3a5f">Đầu vào từ PySpark</text>
    <text x="77" y="175" text-anchor="middle" font-size="9.1" fill="#334155">POST /api/v1/</text>
    <text x="77" y="188" text-anchor="middle" font-size="9.1" font-weight="700" fill="#0f172a">predict-multimodal</text>
    <text x="77" y="207" text-anchor="middle" font-size="8.6" fill="#475569">Text + Media URLs</text>
    <text x="77" y="221" text-anchor="middle" font-size="8.6" fill="#475569">+ Tọa độ &amp; Thời gian</text>

    <!-- Router Diamond -->
    <line x1="148" y1="184" x2="176" y2="184" stroke="#1e3a5f" stroke-width="1.4" marker-end="url(#ak)"/>
    <polygon points="228,139 280,184 228,229 176,184" fill="#ffffff" stroke="#1e3a5f" stroke-width="1.4"/>
    <text x="228" y="180" text-anchor="middle" font-size="9.8" font-weight="700" fill="#0f172a">Có Video /</text>
    <text x="228" y="194" text-anchor="middle" font-size="9.8" font-weight="700" fill="#0f172a">Hình ảnh?</text>

    <!-- Branch 1: Fast Path -->
    <path d="M 228,139 L 228,72 L 308,72" fill="none" stroke="#1e3a5f" stroke-width="1.4" marker-end="url(#ak)"/>
    <text x="234" y="102" font-size="9.1" font-weight="700" fill="#1e3a5f">Không (Text)</text>

    <rect x="310" y="14" width="356" height="114" rx="3" fill="#ffffff" stroke="#1e3a5f" stroke-width="1.3"/>
    <rect x="310" y="14" width="356" height="25" rx="2" fill="#1e3a5f"/>
    <text x="488" y="30.5" text-anchor="middle" font-size="10.4" font-weight="700" fill="#ffffff">NHÁNH 1 — FAST PATH: REAL-TIME TEXT ASTE (29–39 ms)</text>
    <text x="324" y="59" font-size="9.8" font-weight="700" fill="#0f172a">&bull; Mô hình: vinai/phobert-base-v2 (135M, Joint BIO + Span-Pair)</text>
    <text x="324" y="76" font-size="9.2" fill="#334155">&bull; Checkpoint: best_phobert_aste.pt (551.9 MB) / semeval_v2 adapter</text>
    <text x="324" y="93" font-size="9.2" fill="#334155">&bull; Đầu ra: Bộ ba (Aspect Địa danh, Opinion Mức ngập, Polarity NEG/NEU/POS)</text>
    <text x="324" y="110" font-size="9.1" font-style="italic" fill="#1e3a5f">&bull; Timeout 0.5s &rarr; Fallback tự động về Heuristic nếu quá tải</text>

    <!-- Branch 2: Slow Path -->
    <path d="M 228,229 L 228,266 L 308,266" fill="none" stroke="#475569" stroke-width="1.4" marker-end="url(#as)"/>
    <text x="234" y="254" font-size="9.1" font-weight="700" fill="#334155">Có Media</text>

    <rect x="310" y="146" width="356" height="228" rx="3" fill="#f8fafc" stroke="#475569" stroke-width="1.3"/>
    <rect x="310" y="146" width="356" height="25" rx="2" fill="#334155"/>
    <text x="488" y="162.5" text-anchor="middle" font-size="10.4" font-weight="700" fill="#ffffff">NHÁNH 2 — SLOW PATH: MULTIMODAL VERIFICATION (ZERO-DISK)</text>

    <rect x="322" y="184" width="160" height="72" rx="2" fill="#ffffff" stroke="#94a3b8" stroke-width="1"/>
    <text x="402" y="201" text-anchor="middle" font-size="9.6" font-weight="700" fill="#1e3a5f">Vision: CLIP ViT-B/32</text>
    <text x="402" y="216" text-anchor="middle" font-size="8.6" fill="#334155">Stream thumbnail trong RAM</text>
    <text x="402" y="230" text-anchor="middle" font-size="8.6" fill="#334155">3 prompt: Ngập / Khô / Khác</text>
    <text x="402" y="244" text-anchor="middle" font-size="8.6" font-weight="700" fill="#0f172a">Ngưỡng ngập &ge; 0.50 / 0.85</text>

    <rect x="494" y="184" width="160" height="72" rx="2" fill="#ffffff" stroke="#94a3b8" stroke-width="1"/>
    <text x="574" y="201" text-anchor="middle" font-size="9.6" font-weight="700" fill="#1e3a5f">Audio: PhoWhisper-base</text>
    <text x="574" y="216" text-anchor="middle" font-size="8.6" fill="#334155">Pipe yt-dlp | ffmpeg 16kHz</text>
    <text x="574" y="230" text-anchor="middle" font-size="8.6" fill="#334155">Xử lý hoàn toàn trên RAM</text>
    <text x="574" y="244" text-anchor="middle" font-size="8.6" font-weight="700" fill="#0f172a">Gỡ băng tiếng Việt (&le;30s)</text>

    <line x1="402" y1="256" x2="402" y2="275" stroke="#475569" stroke-width="1.3" marker-end="url(#as)"/>
    <line x1="574" y1="256" x2="574" y2="275" stroke="#475569" stroke-width="1.3" marker-end="url(#as)"/>

    <rect x="322" y="277" width="332" height="56" rx="2" fill="#ffffff" stroke="#1e3a5f" stroke-width="1.1"/>
    <text x="488" y="294" text-anchor="middle" font-size="9.8" font-weight="700" fill="#0f172a">Hợp nhất Đa phương thức: BARTpho-syllable (139M Seq2Seq)</text>
    <text x="488" y="309" text-anchor="middle" font-size="8.8" fill="#334155">Checkpoint: model.safetensors (526.4 MB) • Kết hợp Caption + ASR Transcript</text>
    <text x="488" y="324" text-anchor="middle" font-size="8.6" font-style="italic" fill="#475569">BoundedSemaphore(2) + Timeout 3.5s &rarr; Bảo vệ luồng Streaming</text>

    <text x="488" y="358" text-anchor="middle" font-size="8.7" font-style="italic" fill="#475569">Hỗ trợ FP16 trên CUDA GPU &amp; FP32 trên CPU • Khóa luồng _MODEL_LOCK</text>

    <!-- Arrows to Veracity -->
    <path d="M 666,72 L 692,72 L 692,164 L 710,164" fill="none" stroke="#1e3a5f" stroke-width="1.4" marker-end="url(#ak)"/>
    <path d="M 666,266 L 692,266 L 692,198 L 710,198" fill="none" stroke="#475569" stroke-width="1.4" marker-end="url(#as)"/>

    <!-- Veracity Engine Box -->
    <rect x="712" y="14" width="306" height="360" rx="3" fill="#ffffff" stroke="#1e3a5f" stroke-width="1.4"/>
    <rect x="712" y="14" width="306" height="28" rx="2" fill="#1e3a5f"/>
    <text x="865" y="32" text-anchor="middle" font-size="10.6" font-weight="700" fill="#ffffff">ĐỘNG CƠ VERACITY (CHỐNG TIN GIẢ)</text>

    <rect x="726" y="54" width="278" height="62" rx="2" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1"/>
    <text x="738" y="71" font-size="9.8" font-weight="700" fill="#1e3a5f">1. Điểm Nội dung AI (Trọng số 0.40)</text>
    <text x="738" y="87" font-size="8.7" fill="#334155">&bull; Bộ ba (A, O, P) từ PhoBERT / BARTpho</text>
    <text x="738" y="102" font-size="8.7" fill="#334155">&bull; Thẩm định ảnh CLIP + lọc rao vặt BĐS</text>

    <rect x="726" y="126" width="278" height="72" rx="2" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1"/>
    <text x="738" y="143" font-size="9.8" font-weight="700" fill="#1e3a5f">2. Đối soát Mưa Open-Meteo (Trọng số 0.35)</text>
    <text x="738" y="159" font-size="8.7" fill="#334155">&bull; Mưa &ge; 5 mm/h &rarr; 1.00 | &gt;0 mm/h &rarr; 0.85</text>
    <text x="738" y="173" font-size="8.7" fill="#334155">&bull; 0 mm + điểm triều cường (&le;800m) &rarr; 0.90</text>
    <text x="738" y="187" font-size="8.7" fill="#334155">&bull; 0 mm ngoài vùng triều &rarr; 0.50 (nghi clip cũ)</text>

    <rect x="726" y="208" width="278" height="58" rx="2" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1"/>
    <text x="738" y="225" font-size="9.8" font-weight="700" fill="#1e3a5f">3. Đồng thuận Không-Thời gian (Trọng số 0.25)</text>
    <text x="738" y="241" font-size="8.7" fill="#334155">&bull; Quét bán kính 500 m / cửa sổ 60 phút</text>
    <text x="738" y="255" font-size="8.7" fill="#334155">&bull; &ge;3 tin &rarr; 1.0 | 2 tin &rarr; 0.8 | 1 tin &rarr; 0.5</text>

    <rect x="726" y="278" width="278" height="82" rx="2" fill="#eef2f6" stroke="#1e3a5f" stroke-width="1.1"/>
    <text x="865" y="296" text-anchor="middle" font-size="9.6" font-weight="700" fill="#0f172a">ĐIỂM TIN CẬY TỔNG HỢP &amp; PHÂN HẠNG</text>
    <text x="865" y="313" text-anchor="middle" font-size="9.2" font-family="Consolas, monospace" font-weight="700" fill="#1e3a5f">S = 0.40·C + 0.35·W + 0.25·K</text>
    <line x1="738" y1="322" x2="992" y2="322" stroke="#cbd5e1" stroke-width="0.9"/>
    <text x="738" y="337" font-size="8.6" fill="#1e3a5f" font-weight="700">&ge; 0.75 (hoặc &ge;3 tin): CONFIRMED</text>
    <text x="900" y="337" font-size="8.6" fill="#475569" font-weight="700">0.50–0.74: SUSPECT</text>
    <text x="738" y="352" font-size="8.6" fill="#64748b" font-weight="700">0.35–0.49: UNVERIFIED</text>
    <text x="900" y="352" font-size="8.6" fill="#8e2c2c" font-weight="700">&lt; 0.35: REJECTED</text>
  </svg>
</div></body></html>"""
    return html, w, h


# ==============================================================================
# FIGURE 3: SYSTEM ENGINEERING BENCHMARKS — IEEE CLEAN ANALYTICAL CHARTS
# ==============================================================================
def html_fig3_system_benchmarks() -> tuple[str, int, int]:
    w, h = 1060, 472
    html = f"""<!DOCTYPE html><html lang="vi"><head><meta charset="UTF-8"/>
<style>{BASE_CSS}
  .wrap {{ width: {w}px; min-height: {h}px; padding: 14px 18px 18px 18px; background: #ffffff; }}
  .grid {{ display: grid; grid-template-columns: 1.25fr 1fr 0.95fr; gap: 14px; align-items: stretch; }}
  .panel {{ border: 1px solid #cbd5e1; border-radius: 3px; padding: 11px 13px; background: #ffffff; display: flex; flex-direction: column; }}
  .ptitle {{ font-size: 11px; font-weight: 700; color: #0f172a; border-bottom: 1px solid #cbd5e1; padding-bottom: 5px; margin: 0 0 10px 0; }}
  .bar-row {{ margin-bottom: 10.5px; }}
  .bar-lbl {{ display: flex; justify-content: space-between; font-size: 9.8px; font-weight: 500; color: #1e293b; margin-bottom: 3px; }}
  .bar-lbl strong {{ color: #0f172a; font-weight: 700; }}
  .track {{ height: 13px; background: #f1f5f9; border: 1px solid #e2e8f0; border-radius: 2px; overflow: hidden; }}
  .fill {{ height: 100%; }}
  .f-navy {{ background: #1e3a5f; }}
  .f-mid  {{ background: #4b6a8e; }}
  .f-gray {{ background: #94a3b8; }}
  .f-warn {{ background: #8e2c2c; }}
  .kpi-stack {{ display: flex; flex-direction: column; gap: 9px; flex: 1; }}
  .kpi {{ border: 1px solid #cbd5e1; border-left: 3px solid #1e3a5f; border-radius: 2px; padding: 7px 10px; background: #f8fafc; }}
  .kpi-v {{ font-size: 15px; font-weight: 700; color: #1e3a5f; line-height: 1.15; }}
  .kpi-t {{ font-size: 9.8px; font-weight: 700; color: #0f172a; margin-top: 2px; }}
  .kpi-s {{ font-size: 8.9px; color: #475569; margin-top: 2px; line-height: 1.32; }}
  .note {{ font-size: 8.9px; color: #334155; margin-top: auto; padding-top: 7px; border-top: 1px solid #e2e8f0; line-height: 1.35; }}
</style></head><body><div class="wrap">
  <div class="hdr">
    <h1>KẾT QUẢ ĐO KIỂM HIỆU NĂNG &amp; ĐỘ TIN CẬY HỆ THỐNG BIG DATA RADINET (DOCKER STACK)</h1>
    <span>Kafka 4.3.1 KRaft • PySpark 4.2.0 • Delta Lake 4.4.1 • Redis 7.2 • SQLite OSM</span>
  </div>
  <div class="grid">
    <!-- Panel A -->
    <div class="panel">
      <div class="ptitle">(a) Độ trễ Phục vụ API &amp; Định vị Offline (ms, thang tương đối)</div>
      <div class="bar-row">
        <div class="bar-lbl"><span>API Bản đồ (Snapshot Cache 2s)</span><strong>2.77 ms (P95: 13.42)</strong></div>
        <div class="track"><div class="fill f-navy" style="width: 4%;"></div></div>
      </div>
      <div class="bar-row">
        <div class="bar-lbl"><span>API Bản đồ (Đọc trực tiếp Redis 7.2)</span><strong>7.25 ms</strong></div>
        <div class="track"><div class="fill f-navy" style="width: 9%;"></div></div>
      </div>
      <div class="bar-row">
        <div class="bar-lbl"><span>Định vị OSM SQLite Offline (88,012 đoạn)</span><strong>18.63 ms (P95: 39.11)</strong></div>
        <div class="track"><div class="fill f-mid" style="width: 20%;"></div></div>
      </div>
      <div class="bar-row">
        <div class="bar-lbl"><span>Fast Path AI PhoBERT (Warm CPU)</span><strong>29–39 ms</strong></div>
        <div class="track"><div class="fill f-mid" style="width: 34%;"></div></div>
      </div>
      <div class="bar-row">
        <div class="bar-lbl"><span>Failover JSON khi Redis ngừng (Sau tối ưu)</span><strong>98.65 ms (Max: 126.8)</strong></div>
        <div class="track"><div class="fill f-gray" style="width: 70%;"></div></div>
      </div>
      <div class="bar-row" style="margin-bottom: 4px;">
        <div class="bar-lbl"><span>Redis treo trước khi sửa socket timeout</span><strong style="color:#8e2c2c;">6,900 ms (chậm 70&times;)</strong></div>
        <div class="track"><div class="fill f-warn" style="width: 100%;"></div></div>
      </div>
      <div class="note"><strong>Kết luận:</strong> Cơ chế dò socket 80 ms + cache 2s giữ API ổn định &lt; 3 ms và giảm độ trễ chuyển đổi sự cố Redis tới <strong>70 lần</strong>.</div>
    </div>

    <!-- Panel B -->
    <div class="panel">
      <div class="ptitle">(b) Kiểm thử Chịu tải Streaming &amp; Crash-Replay</div>
      <div class="kpi-stack">
        <div class="kpi">
          <div class="kpi-v">1,230 / 1,230 (0 trùng)</div>
          <div class="kpi-t">Tải Burst cao (10 ev/s &times; 120s + 30 burst)</div>
          <div class="kpi-s">Merge vào bảng Delta ~10K dòng: lô trung vị <strong>10.87 s</strong>, P95 sink <strong>16.99 s</strong>, P95 checkpoint <strong>21.67 s</strong>.</div>
        </div>
        <div class="kpi">
          <div class="kpi-v">1,530 / 1,530 (0 trùng)</div>
          <div class="kpi-t">Tải bền bỉ 5 phút (5 ev/s &times; 300s + 30 burst)</div>
          <div class="kpi-s">20 micro-batches; trung vị <strong>15.87 s</strong>; giải phóng hàng đợi sau sự kiện cuối trong <strong>25.69 s</strong>.</div>
        </div>
        <div class="kpi">
          <div class="kpi-v">PASS 100% — 0 mất / 0 lặp</div>
          <div class="kpi-t">Tiêm lỗi sập tiến trình (os._exit 71 &amp; 72)</div>
          <div class="kpi-s">Khởi động lại từ checkpoint, replay 2 phân vùng Kafka &amp; dừng/bật Redis: dữ liệu Raw, Delta và Redis khớp tuyệt đối.</div>
        </div>
      </div>
    </div>

    <!-- Panel C -->
    <div class="panel">
      <div class="ptitle">(c) Định vị OSM Offline &amp; Bộ Kiểm thử</div>
      <div class="bar-row">
        <div class="bar-lbl"><span>Cấp định vị — Trước (Baseline)</span><strong>81.3% (13/16)</strong></div>
        <div class="track"><div class="fill f-gray" style="width: 81.3%;"></div></div>
      </div>
      <div class="bar-row">
        <div class="bar-lbl"><span>Cấp định vị — Sau (OSM SQLite)</span><strong style="color:#1e3a5f;">100.0% (16/16)</strong></div>
        <div class="track"><div class="fill f-navy" style="width: 100%;"></div></div>
      </div>
      <div class="bar-row">
        <div class="bar-lbl"><span>Khớp đường — Trước (Baseline)</span><strong>63.6% (7/11)</strong></div>
        <div class="track"><div class="fill f-gray" style="width: 63.6%;"></div></div>
      </div>
      <div class="bar-row">
        <div class="bar-lbl"><span>Khớp đường — Sau (OSM SQLite)</span><strong style="color:#1e3a5f;">100.0% (11/11)</strong></div>
        <div class="track"><div class="fill f-navy" style="width: 100%;"></div></div>
      </div>
      <div class="kpi" style="margin-top: 4px; margin-bottom: 6px;">
        <div class="kpi-v">0.0 m &bull; 8/8 mở rộng</div>
        <div class="kpi-t">Sai số chiếu tim đường OSM = 0.0 m</div>
        <div class="kpi-s">100% offline (47.4 MB SQLite), không giới hạn 1 req/s như Nominatim.</div>
      </div>
      <div class="kpi">
        <div class="kpi-v">70/70 PASS (89 tests)</div>
        <div class="kpi-t">Kiểm thử tự động Unit + Spark Watermark</div>
        <div class="kpi-s">47 pipeline/Spark + 23 ASTE audit (tổng 89 ca kiểm thử hiện hành).</div>
      </div>
    </div>
  </div>
</div></body></html>"""
    return html, w, h


# ==============================================================================
# FIGURE 4: DATASET 12,749 OVERVIEW — RESTRAINED BOOKTABS STYLE
# ==============================================================================
def html_fig4_dataset_overview() -> tuple[str, int, int]:
    w, h = 1060, 424
    html = f"""<!DOCTYPE html><html lang="vi"><head><meta charset="UTF-8"/>
<style>{BASE_CSS}
  .wrap {{ width: {w}px; min-height: {h}px; padding: 14px 18px 18px 18px; background: #ffffff; }}
  .grid {{ display: grid; grid-template-columns: 1.15fr 1fr 1fr; gap: 14px; align-items: stretch; }}
  .panel {{ border: 1px solid #cbd5e1; border-radius: 3px; padding: 11px 13px; background: #ffffff; display: flex; flex-direction: column; }}
  .ptitle {{ font-size: 11px; font-weight: 700; color: #0f172a; border-bottom: 1px solid #cbd5e1; padding-bottom: 5px; margin: 0 0 9px 0; }}
  .bar-row {{ margin-bottom: 8.5px; }}
  .bar-lbl {{ display: flex; justify-content: space-between; font-size: 9.6px; font-weight: 500; color: #1e293b; margin-bottom: 2.5px; }}
  .track {{ height: 12px; background: #f1f5f9; border: 1px solid #e2e8f0; border-radius: 2px; overflow: hidden; }}
  .fill {{ height: 100%; }}
  .stacked {{ display: flex; height: 21px; border-radius: 2px; overflow: hidden; border: 1px solid #94a3b8; margin-bottom: 6px; }}
  .seg {{ display: flex; align-items: center; justify-content: center; font-size: 8.8px; font-weight: 700; color: #ffffff; }}
  .tbl {{ width: 100%; border-collapse: collapse; font-size: 9.1px; margin-top: 4px; }}
  .tbl th {{ background: #f1f5f9; color: #0f172a; border-top: 1.5px solid #1e3a5f; border-bottom: 1px solid #475569; padding: 4px 5px; text-align: left; font-weight: 700; }}
  .tbl td {{ padding: 4px 5px; border-bottom: 1px solid #e2e8f0; color: #1e293b; }}
  .tbl tbody tr:last-child td {{ border-bottom: 1.5px solid #1e3a5f; }}
  .tc {{ text-align: center !important; }}
  .badge-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 7px; margin-top: auto; }}
  .badge {{ background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 2px; padding: 5px 7px; text-align: center; }}
  .badge b {{ display: block; font-size: 12.5px; color: #1e3a5f; }}
  .badge span {{ font-size: 8.4px; color: #475569; }}
  .legend {{ display: flex; gap: 12px; font-size: 8.5px; color: #475569; margin-bottom: 7px; }}
  .sw {{ display: inline-block; width: 9px; height: 9px; vertical-align: -1px; margin-right: 4px; }}
</style></head><body><div class="wrap">
  <div class="hdr">
    <h1>THỐNG KÊ KHO NGỮ LIỆU RADINET ASTE (12,749 CÂU / 15,618 TRIPLETS — BẢN ĐÓNG BĂNG SẠCH)</h1>
    <span>6,880 Câu thật (8,500 triplets) + 5,869 Synthetic Train-Only • 0 rò rỉ train&harr;test</span>
  </div>
  <div class="grid">
    <!-- Panel A -->
    <div class="panel">
      <div class="ptitle">(a) Thành phần Nguồn Dữ liệu (12,749 câu)</div>
      <div class="legend">
        <span><i class="sw" style="background:#1e3a5f;"></i>Dữ liệu thực tế (6,880)</span>
        <span><i class="sw" style="background:#94a3b8;"></i>Tăng cường Train-Only (5,869)</span>
      </div>
      <div class="bar-row">
        <div class="bar-lbl"><span>Facebook (Thật — Social)</span><strong>2,777 (21.8%)</strong></div>
        <div class="track"><div class="fill" style="width:100%;background:#1e3a5f;"></div></div>
      </div>
      <div class="bar-row">
        <div class="bar-lbl"><span>Báo chí Chính thống (Thật — News)</span><strong>2,713 (21.3%)</strong></div>
        <div class="track"><div class="fill" style="width:97.7%;background:#1e3a5f;"></div></div>
      </div>
      <div class="bar-row">
        <div class="bar-lbl"><span>TikTok + YouTube (Thật — Video)</span><strong>1,390 (10.9%)</strong></div>
        <div class="track"><div class="fill" style="width:50.1%;background:#4b6a8e;"></div></div>
      </div>
      <div class="bar-row">
        <div class="bar-lbl"><span>LLM Tạo sinh — Train-Only (Phase 4)</span><strong>2,500 (19.6%)</strong></div>
        <div class="track"><div class="fill" style="width:90.0%;background:#94a3b8;"></div></div>
      </div>
      <div class="bar-row">
        <div class="bar-lbl"><span>Expert Curation — Train-Only</span><strong>2,483 (19.5%)</strong></div>
        <div class="track"><div class="fill" style="width:89.4%;background:#94a3b8;"></div></div>
      </div>
      <div class="bar-row">
        <div class="bar-lbl"><span>Controlled CDA (POS) — Train-Only</span><strong>886 (6.9%)</strong></div>
        <div class="track"><div class="fill" style="width:31.9%;background:#cbd5e1;"></div></div>
      </div>
      <div style="font-size:8.6px;color:#475569;margin-top:auto;">Tổng dữ liệu thật: <strong>6,880 câu</strong> (60.6% Social / 39.4% News) &bull; Đã bóc sạch <strong>5,457 hashtag</strong> nguồn.</div>
    </div>

    <!-- Panel B -->
    <div class="panel">
      <div class="ptitle">(b) Phân bố Cực tính &amp; Đặc trưng Ngôn ngữ</div>
      <div style="font-size:9.1px;font-weight:700;color:#0f172a;margin-bottom:3px;">Tập Thật (8,500 triplets — Phân bố tự nhiên):</div>
      <div class="stacked">
        <div class="seg" style="width:75.2%;background:#8e2c2c;">NEG 75.2%</div>
        <div class="seg" style="width:16.9%;background:#8c6226;">NEU 16.9%</div>
        <div class="seg" style="width:7.9%;background:#2f5d50;">7.9%</div>
      </div>
      <div style="font-size:9.1px;font-weight:700;color:#0f172a;margin:8px 0 3px 0;">Toàn Kho 12.7k (15,618 triplets — Kèm Syn Train):</div>
      <div class="stacked">
        <div class="seg" style="width:55.7%;background:#8e2c2c;">NEG 55.7%</div>
        <div class="seg" style="width:18.0%;background:#8c6226;">NEU 18.0%</div>
        <div class="seg" style="width:26.3%;background:#2f5d50;">POS 26.3%</div>
      </div>
      <table class="tbl" style="margin-top:8px;">
        <thead><tr><th>Đặc trưng cấu trúc (Tập Thật)</th><th class="tc">Giá trị</th></tr></thead>
        <tbody>
          <tr><td>Tỷ lệ câu rỗng <code>[]</code> (lọc ngoài phạm vi)</td><td class="tc"><strong>9.59%</strong> (660)</td></tr>
          <tr><td>Aspect đa token / Độ dài TB</td><td class="tc"><strong>83.3%</strong> / 2.84 tok</td></tr>
          <tr><td>Opinion đa token / Độ dài TB</td><td class="tc"><strong>92.6%</strong> / 5.32 tok</td></tr>
          <tr><td>Câu chứa đa bộ ba (&ge; 2 triplets)</td><td class="tc"><strong>21.37%</strong> (1,470)</td></tr>
          <tr><td>Quan hệ 1-nhiều / nhiều-1</td><td class="tc"><strong>677 / 583</strong></td></tr>
        </tbody>
      </table>
    </div>

    <!-- Panel C -->
    <div class="panel">
      <div class="ptitle">(c) Phân vùng Đóng băng (80/10/10) &amp; Kiểm toán</div>
      <table class="tbl">
        <thead><tr><th>Phân vùng</th><th class="tc">Số câu</th><th class="tc">Triplets</th><th class="tc">Nguồn</th></tr></thead>
        <tbody>
          <tr><td><strong>Real Train</strong></td><td class="tc">5,504</td><td class="tc">6,767</td><td class="tc">100% thật</td></tr>
          <tr><td><strong>Syn Train</strong></td><td class="tc">5,869</td><td class="tc">7,118</td><td class="tc">Train-only</td></tr>
          <tr><td><strong>Frozen Dev</strong></td><td class="tc"><strong>688</strong></td><td class="tc">853</td><td class="tc"><strong>100% thật</strong></td></tr>
          <tr><td><strong>Frozen Test</strong></td><td class="tc"><strong>688</strong></td><td class="tc">880</td><td class="tc"><strong>100% thật</strong></td></tr>
        </tbody>
      </table>
      <div class="badge-row" style="margin-top:10px;">
        <div class="badge"><b>0 cặp</b><span>Near-dup (&ge;0.90)</span></div>
        <div class="badge"><b>2.50%</b><span>Schema Drift (&le;10%)</span></div>
        <div class="badge"><b>&kappa; = 0.905</b><span>Polarity IAA (Stage-0)</span></div>
        <div class="badge"><b>0 lỗi</b><span>Index Integrity Audit</span></div>
      </div>
    </div>
  </div>
</div></body></html>"""
    return html, w, h


# ==============================================================================
# FIGURE 5: AI BENCHMARK COMPARISON — ACL / EMNLP DISCIPLINED 2-TONE STYLE
# ==============================================================================
def html_fig5_ai_benchmark() -> tuple[str, int, int]:
    w, h = 1060, 488
    # Disciplined 3-level hierarchy: #1e3a5f (Best / Deployed), #64748b (Other fine-tuned), #cbd5e1 (Zero-shot & Floor)
    m10 = [
        ("mT5-base (580M • Multi Seq2Seq)", 42.65, "#1e3a5f", True),
        ("XLM-V-base (778M • Multi Extr.)", 39.58, "#4b6a8e", False),
        ("XLM-R-base (278M • Multi Extr.)", 36.67, "#4b6a8e", False),
        ("BARTpho-word (139M • VN Seq2Seq)", 36.32, "#64748b", False),
        ("BARTpho-syllable (139M • Slow Path)", 36.09, "#1e3a5f", True),
        ("PhoBERT-base-v2 (135M • Fast Path)", 31.99, "#1e3a5f", True),
        ("PhoBERT-large (370M • VN Extr.)", 31.38, "#64748b", False),
        ("Gemma-4-26B (27B • LLM 0-Shot)", 18.32, "#94a3b8", False),
        ("Qwen3.8-27B (27B • LLM 0-Shot)", 15.58, "#94a3b8", False),
        ("Heuristic Baseline (Từ điển tĩnh)", 15.15, "#cbd5e1", False),
    ]
    rows_left = []
    for name, f1, col, bold in m10:
        pct = f1 / 46.0 * 100.0
        w_style = "font-weight:700;color:#0f172a;" if bold else "font-weight:500;color:#334155;"
        val_col = "#1e3a5f" if bold else "#475569"
        rows_left.append(
            f'<div class="brow"><div class="blbl"><span style="{w_style}">{name}</span>'
            f'<strong style="color:{val_col};">{f1:.2f}%</strong></div>'
            f'<div class="btrk"><div class="bfil" style="width:{pct:.1f}%;background:{col};"></div></div></div>'
        )

    semeval_rows = [
        ("XLM-R-base (ASTE v4 • 12,749 câu)", 70.12, 90.49, "#1e3a5f"),
        ("XLM-R-base (ASTE v3 • 10,249 câu)", 64.44, 90.79, "#4b6a8e"),
        ("PhoBERT-large (ASTE v3 • 10,249 câu)", 63.68, 89.77, "#4b6a8e"),
        ("PhoBERT-base-v2 (ASTE v3 • 10,249 câu)", 63.15, 88.37, "#4b6a8e"),
        ("XLM-V-base (ASTE v3 • 10,249 câu)", 62.90, 90.93, "#4b6a8e"),
        ("BARTpho-word (ASTE v3 • 10,249 câu)", 49.80, 79.33, "#64748b"),
        ("PhoBERT-base (100% Real Test N=688)", 48.98, 85.12, "#1e3a5f"),
        ("Stage-0 Clean Frozen (0 rò rỉ • N=688)", 44.27, 85.05, "#1e3a5f"),
    ]
    rows_right = []
    for name, sf1, af1, col in semeval_rows:
        rows_right.append(
            f'<div class="rrow">'
            f'<div class="rlbl"><span>{name}</span><span>Strict: <b style="color:#0f172a;">{sf1:.2f}%</b> | Aspect: <b>{af1:.2f}%</b></span></div>'
            f'<div class="dual-trk">'
            f'  <div class="dbar" style="width:{sf1:.1f}%;background:{col};"></div>'
            f'  <div class="dbar-asp" style="width:{af1:.1f}%;"></div>'
            f'</div></div>'
        )

    html = f"""<!DOCTYPE html><html lang="vi"><head><meta charset="UTF-8"/>
<style>{BASE_CSS}
  .wrap {{ width: {w}px; min-height: {h}px; padding: 14px 18px 18px 18px; background: #ffffff; }}
  .grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 15px; align-items: stretch; }}
  .panel {{ border: 1px solid #cbd5e1; border-radius: 3px; padding: 10px 13px; background: #ffffff; display: flex; flex-direction: column; }}
  .ptitle {{ font-size: 11px; font-weight: 700; color: #0f172a; border-bottom: 1px solid #cbd5e1; padding-bottom: 5px; margin: 0 0 8px 0; }}
  .brow {{ margin-bottom: 6.5px; }}
  .blbl {{ display: flex; justify-content: space-between; font-size: 9.3px; margin-bottom: 2px; }}
  .btrk {{ height: 11px; background: #f1f5f9; border: 1px solid #e2e8f0; border-radius: 1.5px; overflow: hidden; }}
  .bfil {{ height: 100%; }}
  .rrow {{ margin-bottom: 8.5px; }}
  .rlbl {{ display: flex; justify-content: space-between; font-size: 9.1px; color: #1e293b; margin-bottom: 2.5px; font-weight: 500; }}
  .dual-trk {{ position: relative; height: 13px; background: #f1f5f9; border: 1px solid #e2e8f0; border-radius: 1.5px; overflow: hidden; }}
  .dbar-asp {{ position: absolute; top: 0; left: 0; height: 100%; background: rgba(148, 163, 184, 0.28); border-right: 2px solid #334155; }}
  .dbar {{ position: absolute; top: 0; left: 0; height: 100%; z-index: 2; }}
  .foot {{ font-size: 8.7px; color: #334155; margin-top: auto; padding-top: 6px; border-top: 1px solid #e2e8f0; line-height: 1.35; }}
</style></head><body><div class="wrap">
  <div class="hdr">
    <h1>ĐÁNH GIÁ HIỆU NĂNG MÔ HÌNH AI ASTE — 10 MÔ HÌNH V3 &amp; SEMEVAL-V2</h1>
    <span>Màu đậm: Mô hình dẫn đầu / Checkpoint triển khai (:8001)</span>
  </div>
  <div class="grid">
    <div class="panel">
      <div class="ptitle">(a) Ma trận 10 Mô hình trên HCMC Flood V3 (Strict Triplet F1 %, N = 462)</div>
      {''.join(rows_left)}
      <div class="foot"><strong>Nhận xét:</strong> Mô hình fine-tuned (mT5 <strong>42.65%</strong>) vượt <strong>2.8&times;</strong> Heuristic (15.15%) và <strong>2.3–2.7&times;</strong> LLM 27B Zero-shot (15.58–18.32%); p &lt; 0.0001 (paired bootstrap Koehn).</div>
    </div>
    <div class="panel">
      <div class="ptitle">(b) Mở rộng SemEval-V2 (10.2k–12.7k) &amp; Đối chứng 100% Test Thật</div>
      {''.join(rows_right)}
      <div class="foot">
        <strong>Chú thích:</strong> Thanh đậm = <strong>Strict Triplet F1</strong>; vạch dọc xám = <strong>Aspect Span F1</strong> (đạt <strong>85.05–90.93%</strong>). Trên tập sạch Stage-0 (100% thật, 0 rò rỉ), đạt <strong>44.27% Strict / 60.24% IoU&ge;0.50 / 85.05% Aspect</strong> (ngang Polish-ASTE 45.4%, vượt EmoGRACE Aspect +14.95%).
      </div>
    </div>
  </div>
</div></body></html>"""
    return html, w, h


def render_all() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    browser = find_browser()
    figs = [
        ("fig_se363_01_architecture.png", html_fig1_architecture()),
        ("fig_se363_02_ai_dual_path.png", html_fig2_ai_dual_path()),
        ("fig_se363_03_system_benchmarks.png", html_fig3_system_benchmarks()),
        ("fig_se363_04_dataset_overview.png", html_fig4_dataset_overview()),
        ("fig_se363_05_ai_benchmark.png", html_fig5_ai_benchmark()),
    ]
    with tempfile.TemporaryDirectory(prefix="se363_figs_") as tmp:
        tmp_dir = Path(tmp)
        for fname, (html, w, h) in figs:
            html_file = tmp_dir / f"{fname}.html"
            html_file.write_text(html, encoding="utf-8")
            png_path = OUT_DIR / fname
            cmd = [
                browser,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--hide-scrollbars",
                "--force-device-scale-factor=2.5",
                f"--window-size={w},{h}",
                f"--screenshot={str(png_path)}",
                html_file.as_uri(),
            ]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            if res.returncode != 0 or not png_path.exists():
                raise RuntimeError(f"Failed rendering {fname}: {res.stderr}")
            print(f"[OK] {png_path.name} ({png_path.stat().st_size:,} B)")


if __name__ == "__main__":
    render_all()
