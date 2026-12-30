#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
scripts/figures/build_se363_v2_figures.py
--------------------------------------------------------------------------------
Generates 9 spacious, large-font, single-topic publication-grade PNG figures
for the upgraded SE363 Final Report (.docx) and 21-slide Final Defense Deck (.pptx).
All outputs go into documents/se363_final_report/figures_v2/ (leaving v1 intact).
"""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "documents" / "se363_final_report" / "figures_v2"

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]


def find_browser() -> str:
    for p in CHROME_CANDIDATES:
        if os.path.exists(p):
            return p
    for name in ("chrome", "msedge", "chromium"):
        f = shutil.which(name)
        if f:
            return f
    raise RuntimeError("No Chrome/Edge browser found.")


BASE_CSS = """
  * { box-sizing: border-box; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }
  html, body {
    margin: 0; padding: 0; background: #ffffff; color: #0f172a;
    font-family: "Segoe UI", Arial, Helvetica, sans-serif;
    overflow: hidden;
  }
  .hdr {
    display: flex; justify-content: space-between; align-items: baseline; gap: 12px;
    border-bottom: 2.5px solid #1e3a5f; padding-bottom: 7px; margin-bottom: 14px;
  }
  .hdr h1 { margin: 0; font-size: 15.5px; font-weight: 700; color: #1e3a5f; letter-spacing: .2px; }
  .hdr span { font-size: 11.5px; color: #475569; font-weight: 600; white-space: nowrap; }
  code { font-family: Consolas, "Courier New", monospace; font-size: 0.92em; color: #1e3a5f; }
"""


def fig1_architecture():
    w, h = 1080, 675
    html = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>{BASE_CSS}
    .wrap{{width:{w}px;height:{h}px;padding:16px 20px;background:#fff}}
    .main{{display:grid;grid-template-columns:1.72fr 1fr;gap:14px 16px;height:600px;grid-template-rows:1fr auto}}
    .col{{display:flex;flex-direction:column;gap:8px;min-height:0}}
    .chdr{{background:#eef2f6;border:1.2px solid #cbd5e1;padding:6px 10px;font-size:11.5px;font-weight:700;color:#1e3a5f;text-align:center;letter-spacing:.3px}}
    .tier{{border:1.2px solid #94a3b8;border-radius:4px;display:grid;grid-template-columns:118px 1fr;background:#fff;flex:1}}
    .tbadge{{background:#1e3a5f;color:#fff;display:flex;flex-direction:column;justify-content:center;align-items:center;padding:8px;text-align:center}}
    .tbadge.m{{background:#365b85}}
    .tbadge small{{font-size:9.8px;opacity:.88;letter-spacing:.4px}}
    .tbadge > b{{font-size:12.2px;margin-top:3px}}
    .tbody{{padding:8px 13px;display:flex;flex-direction:column;justify-content:center}}
    .tbody h3{{margin:0 0 4px;font-size:12.2px;color:#0f172a}}
    .tbody p{{margin:2px 0;font-size:10.8px;color:#334155;line-height:1.34}}
    .sub3{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;margin-top:4px}}
    .scard{{background:#f8fafc;border:1px solid #cbd5e1;border-radius:3px;padding:6px 8px}}
    .scard > b{{display:block;font-size:10.6px;color:#1e3a5f;margin-bottom:2px}}
    .scard > span{{font-size:9.8px;color:#334155;line-height:1.28;display:block}}
    .side{{border:1.2px solid #cbd5e1;border-left:4px solid #1e3a5f;border-radius:3px;padding:8px 12px;background:#f8fafc;flex:1;display:flex;flex-direction:column;justify-content:center}}
    .side > b{{font-size:11.6px;color:#1e3a5f;margin-bottom:3px;display:block}}
    .side p{{margin:2px 0;font-size:10.4px;color:#334155;line-height:1.32}}
    .bot{{grid-column:1 / -1;background:#1e3a5f;color:#fff;border-radius:4px;padding:10px 16px}}
    .bot > b{{font-size:12.4px;display:block;margin-bottom:3px}}
    .bot > span{{font-size:10.8px;opacity:.95;display:block}}
    </style></head><body><div class="wrap">
    <div class="hdr"><h1>KIẾN TRÚC TỔNG THỂ 5 TẦNG HỆ THỐNG RADINET v2.0</h1><span>TP.HCM &amp; Vùng mở rộng · 3 cụm địa bàn · 168 ĐVHC (NQ 1685)</span></div>
    <div class="main">
      <div class="col">
        <div class="chdr">LUỒNG XỬ LÝ DỮ LIỆU LỚN THỜI GIAN THỰC (REAL-TIME PIPELINE)</div>
        <div class="tier"><div class="tbadge"><small>TẦNG 1</small><b>THU NẠP</b></div><div class="tbody">
          <h3>Thu nạp Đa nguồn Song song (16 luồng) &amp; Chuẩn hóa Hợp đồng</h3>
          <div class="sub3">
            <div class="scard"><b>Cổng 1022 &amp; VOV</b><span>OAuth2 SSO + Live (&lt;24h)</span></div>
            <div class="scard"><b>5 Báo RSS &amp; YouTube</b><span>VnExpress, Tuổi Trẻ, yt-dlp</span></div>
            <div class="scard"><b>MXH TikTok / FB</b><span>Google News + 9 key Apify</span></div>
          </div>
        </div></div>
        <div class="tier"><div class="tbadge m"><small>TẦNG 2</small><b>HÀNG ĐỢI</b></div><div class="tbody">
          <h3>Apache Kafka 4.3.1 (Pure KRaft Mode — Docker :9092)</h3>
          <p>• Không ZooKeeper (1,5 GB RAM) • Lưu giữ 24h • Phân vùng theo <b>canonical_id</b></p>
          <p>• 3 Topics: <code>social.live.raw</code> · <code>social.sim.raw</code> · <code>social.flood.dlq</code> • Kafka-UI (:8080)</p>
        </div></div>
        <div class="tier" style="flex:1.42"><div class="tbadge"><small>TẦNG 3</small><b>XỬ LÝ LUỒNG<br>&amp; GIS / AI</b></div><div class="tbody">
          <h3>PySpark 4.2.0 Structured Streaming (Checkpoint + Watermark 24h)</h3>
          <div class="sub3">
            <div class="scard"><b>Định vị OSM 3 Vùng</b><span>88.012 đường (18,6 ms)<br>Chiếu ≤1,5 km · 0 nhảy xa</span></div>
            <div class="scard"><b>Veracity LogReg</b><span>Tách ASTE khỏi nội dung<br>5-fold CV F1 95,43%</span></div>
            <div class="scard"><b>Gom cụm 400m/45p</b><span>Chỉ hiện confirmed<br>0/80 liên kết rò tương lai</span></div>
          </div>
        </div></div>
        <div class="tier"><div class="tbadge m"><small>TẦNG 4</small><b>KHO NÓNG</b></div><div class="tbody">
          <h3>Redis 7.2 In-Memory Serving Store (CQRS — Cổng 6379)</h3>
          <p>• <code>flood:geo:index</code> + <code>flood:timeline:zset</code> + <code>flood:event:{id}</code> (TTL 24h)</p>
          <p>• Đọc <b>2,77 ms</b> (cache 2s) / <b>7,25 ms</b> (Redis) • Failover JSON <b>98,65 ms</b> (nhanh 70×)</p>
        </div></div>
      </div>
      <div class="col">
        <div class="chdr">PHÂN HỆ PHỤ TRỢ, LAKEHOUSE &amp; DỰ PHÒNG</div>
        <div class="side"><b>Mô phỏng &amp; Spool Cục bộ</b><p>• Phát lại 3.818 sự kiện lịch sử sạch</p><p>• Atomic Local Spool khi mất Kafka</p><p>• DLQ cách ly tin sai cấu trúc</p></div>
        <div class="side"><b>AI 2 Nhánh — HA1 AllSyn (:8001)</b><p>• <b>Fast Path (25–39 ms):</b> PhoBERT v2.0 Clean</p><p>• <b>Slow Path (Nền):</b> CLIP + PhoWhisper + BARTpho (đầu <b>0,106s</b>, bổ sung <b>4,949s</b>)</p><p>• 355/355 bài qua AI (0 fallback)</p></div>
        <div class="side"><b>Delta Lake 4.4.1 &amp; Parquet</b><p>• ACID <code>MERGE</code> SHA-256 (0 bản ghi trùng)</p><p>• Cửa sổ 1 giờ (Watermark 24h, UTC)</p><p>• Snappy Parquet 64 MB &amp; DuckDB</p></div>
        <div class="side"><b>Kiểm thử &amp; Zero-Downtime</b><p>• Crash-Replay &amp; Redis: <b>0 mất / 0 lặp</b></p><p>• <b>153 đạt / 1 bỏ qua (154 test)</b></p><p>• Live Demo 30/12: 335 cụm, 0 rejected</p></div>
      </div>
      <div class="bot"><b>TẦNG 5 — GIAO DIỆN ĐIỀU HÀNH GIS 7 PHÂN HỆ (DASHBOARD :8050 · LEAFLET + ECHARTS)</b>
      <span>[1] Bản đồ Nhiệt &amp; 122 điểm CSGT · [2] 168 Phường/Xã (NQ 1685) · [3] Diễn biến 6h · [4] Tốc độ Thu thập · [5] Tin Hiện trường · [6] Sức khỏe HT · [7] Pool 9 Key Apify</span></div>
    </div></div></body></html>"""
    return html, w, h


def fig2_ai_dual_path():
    w, h = 1080, 520
    html = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>{BASE_CSS}
    .wrap{{width:{w}px;height:{h}px;padding:16px 20px;background:#fff}}
    .flow{{display:grid;grid-template-columns:205px 28px 1.28fr 28px 1.02fr;gap:0;height:444px;align-items:stretch}}
    .arr{{display:flex;align-items:center;justify-content:center;font-size:26px;font-weight:700;color:#1e3a5f}}
    .col{{display:flex;flex-direction:column;gap:12px}}
    .card{{border:1.4px solid #94a3b8;border-radius:4px;background:#fff;display:flex;flex-direction:column;flex:1;overflow:hidden}}
    .ch{{background:#1e3a5f;color:#fff;padding:8px 12px;font-size:12px;font-weight:700}}
    .ch.m{{background:#365b85}}
    .ch.g{{background:#2f5d50}}
    .cb{{padding:10px 13px;font-size:11px;color:#1e293b;line-height:1.42;flex:1;display:flex;flex-direction:column;justify-content:center}}
    .cb p{{margin:3px 0}}
    .pill{{display:inline-block;background:#e1edf3;color:#1e3a5f;font-weight:700;font-size:10.4px;padding:3px 8px;border-radius:3px;margin-bottom:6px}}
    .sub2{{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin-top:6px}}
    .sbox{{background:#f8fafc;border:1px solid #cbd5e1;border-radius:3px;padding:7px 9px}}
    .sbox > b{{display:block;font-size:10.8px;color:#1e3a5f;margin-bottom:2px}}
    .sbox > span{{display:block;font-size:10px;color:#334155;line-height:1.32}}
    .vrow{{background:#f8fafc;border:1px solid #cbd5e1;border-left:4px solid #1e3a5f;padding:7px 10px;margin-bottom:8px;border-radius:2px}}
    .vrow > b{{display:block;font-size:11px;color:#1e3a5f;margin-bottom:2px}}
    .vrow > span{{display:block;font-size:10.1px;color:#334155;line-height:1.32}}
    .fbox{{background:#e1edf3;border:1.3px solid #1e3a5f;padding:8px 10px;border-radius:3px;text-align:center;margin-top:auto}}
    .fbox > b{{display:block;font-size:11.6px;color:#1e3a5f}}
    .fbox > span{{display:block;font-size:10px;color:#334155;margin-top:3px;line-height:1.32}}
    </style></head><body><div class="wrap">
    <div class="hdr"><h1>KIẾN TRÚC AI ĐA PHƯƠNG THỨC 2 NHÁNH (HA1 ALLSYN) &amp; VERACITY HIỆU CHUẨN</h1><span>Fast Path 25–39 ms · Async Slow Path 0,106s/4,949s · LogReg 5-fold CV</span></div>
    <div class="flow">
      <div class="card"><div class="ch m">1. DÒNG SỰ KIỆN</div><div class="cb">
        <span class="pill">Từ PySpark Stream</span>
        <p><b>Văn bản sạch:</b> tin báo, VOV, 1022, MXH</p>
        <p><b>Media URL:</b> ảnh hiện trường, video ngắn</p>
        <p><b>Tọa độ OSM:</b> 3 cụm Đô thị TP.HCM</p>
        <p style="margin-top:10px;padding-top:8px;border-top:1px dashed #cbd5e1;font-size:10.2px;color:#475569"><b>Tách biệt bằng chứng:</b> điểm tin thật độc lập với số bộ ba ASTE (82 → 1 FP).</p>
      </div></div>
      <div class="arr">→</div>
      <div class="col">
        <div class="card" style="flex:0.95"><div class="ch">2A. FAST PATH — PhoBERT HA1 AllSyn (25–39 ms)</div><div class="cb">
          <p>• Trích xuất bộ ba <b>(Địa điểm, Mức ngập, Cảm xúc)</b> thời gian thực trên CPU.</p>
          <p>• Checkpoint rev <code>a602095b</code>: Strict F1 <b>49,67%</b> · IoU-50 <b>66,73%</b> · Aspect <b>79,98%</b>.</p>
          <p>• Khớp <b>688/688</b> dev (50,64%) và <b>0/16</b> sai lệch qua API <code>:8001</code>.</p>
        </div></div>
        <div class="card" style="flex:1.18"><div class="ch m">2B. SLOW PATH — BỔ SUNG ĐA PHƯƠNG TIỆN BẤT ĐỒNG BỘ</div><div class="cb">
          <div class="sub2">
            <div class="sbox"><b>CLIP ViT-B/32 (RAM)</b><span>Đối chứng ảnh ngập / khô<br>Không lưu ảnh xuống đĩa</span></div>
            <div class="sbox"><b>PhoWhisper-base</b><span><code>yt-dlp | ffmpeg 16kHz</code><br>Gỡ băng tiếng Việt ≤30s</span></div>
          </div>
          <p style="margin-top:8px">• <b>BARTpho HA1 AllSyn</b> (42,80% F1): hợp nhất văn bản + ASR chạy nền; bản ghi đầu lên Redis sau <b>0,106s</b>, cập nhật media sau <b>4,949s</b>.</p>
        </div></div>
      </div>
      <div class="arr">→</div>
      <div class="card"><div class="ch g">3. VERACITY 3 TẦNG</div><div class="cb">
        <div class="vrow"><b>Nội dung (w = 10,6235)</b><span>Chặn rao vặt BĐS, tin 1975, dự báo, câu hỏi, ẩn dụ, clip cũ.</span></div>
        <div class="vrow"><b>Mưa Open-Meteo (w = 2,4999)</b><span>Lượng mưa thực + bảo vệ 39 điểm triều cường CSGT (≤800m).</span></div>
        <div class="vrow"><b>Đồng thuận (w = 2,1210)</b><span>500m / 60p chỉ tính tin đến trước (0/80 rò rỉ tương lai).</span></div>
        <div class="fbox"><b>LogReg 5-fold CV: F1 95,43%</b><span>ROC-AUC 0,9826 · Brier 0,0347<br>Giảm 29 → 3 FP · Bản v8 L3: 86,96%</span></div>
      </div></div>
    </div></div></body></html>"""
    return html, w, h


def fig3_dataset_pipeline():
    """NEW crisp publication flowchart modeled on the user's screenshot, updated with locked v2.0 Clean results."""
    w, h = 1120, 515
    html = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>{BASE_CSS}
    .wrap{{width:{w}px;height:{h}px;padding:14px 18px;background:#fff}}
    svg{{width:100%;height:445px;display:block}}
    </style></head><body><div class="wrap">
    <div class="hdr"><h1>QUY TRÌNH CHUẨN HÓA &amp; KIỂM ĐỊNH CHẤT LƯỢNG BỘ DỮ LIỆU RADINET v2.0 CLEAN</h1><span>4 Giai đoạn · 2 Người gán độc lập (Thuận &amp; Hưng) · Khóa 12.749 câu (0 rò rỉ)</span></div>
    <svg viewBox="0 0 1084 440" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif">
      <defs>
        <marker id="arr" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
          <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="#1e3a5f"/>
        </marker>
        <marker id="arrG" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
          <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="#2f5d50"/>
        </marker>
      </defs>

      <!-- Stage I dashed box -->
      <rect x="6" y="8" width="232" height="422" rx="6" fill="#f8fafc" stroke="#94a3b8" stroke-width="1.4" stroke-dasharray="6,4"/>
      <text x="18" y="30" font-size="12" font-weight="700" fill="#1e3a5f">I. STAGE-0 CHẨN ĐOÁN</text>

      <!-- Stage II dashed box -->
      <rect x="252" y="8" width="420" height="422" rx="6" fill="#f8fafc" stroke="#1e3a5f" stroke-width="1.5" stroke-dasharray="6,4"/>
      <text x="266" y="30" font-size="12" font-weight="700" fill="#1e3a5f">II. VÒNG LẶP ĐỒNG THUẬN MÙ (4 × N = 100)</text>

      <!-- Stage III dashed box -->
      <rect x="686" y="8" width="174" height="422" rx="6" fill="#f8fafc" stroke="#94a3b8" stroke-width="1.4" stroke-dasharray="6,4"/>
      <text x="698" y="30" font-size="12" font-weight="700" fill="#1e3a5f">III. CHUẨN HÓA GĐ [6]</text>

      <!-- Stage IV dashed box -->
      <rect x="874" y="8" width="204" height="422" rx="6" fill="#eef7f4" stroke="#2f5d50" stroke-width="1.5" stroke-dasharray="6,4"/>
      <text x="886" y="30" font-size="12" font-weight="700" fill="#2f5d50">IV. EXPERT QC &amp; KHÓA [7]</text>

      <!-- STAGE I: Cylinder Raw Corpus -->
      <g transform="translate(22,58)">
        <path d="M0,14 C0,4 88,4 88,14 L88,82 C88,92 0,92 0,82 Z" fill="#ffffff" stroke="#1e3a5f" stroke-width="1.6"/>
        <ellipse cx="44" cy="14" rx="44" ry="9" fill="#e1edf3" stroke="#1e3a5f" stroke-width="1.6"/>
        <text x="44" y="45" text-anchor="middle" font-size="11.5" font-weight="700" fill="#1e3a5f">Kho gốc v1</text>
        <text x="44" y="62" text-anchor="middle" font-size="10.2" fill="#334155">6.880 thật</text>
        <text x="44" y="76" text-anchor="middle" font-size="10.2" fill="#334155">+ 5.869 Syn</text>
      </g>

      <!-- Stage-0 Audit box -->
      <rect x="122" y="54" width="106" height="96" rx="5" fill="#ffffff" stroke="#1e3a5f" stroke-width="1.5"/>
      <text x="175" y="75" text-anchor="middle" font-size="11.2" font-weight="700" fill="#1e3a5f">Audit Stage-0</text>
      <text x="175" y="94" text-anchor="middle" font-size="10" fill="#334155">Drift: 2,50%</text>
      <text x="175" y="109" text-anchor="middle" font-size="10" fill="#992b2b" font-weight="700">IAA: 31,16%</text>
      <text x="175" y="124" text-anchor="middle" font-size="9.6" fill="#475569">Bóc 5.457 #</text>
      <text x="175" y="138" text-anchor="middle" font-size="9.6" fill="#475569">0 cặp gần trùng</text>

      <!-- Anti-Greedy Guidelines box -->
      <rect x="22" y="218" width="206" height="104" rx="5" fill="#e1edf3" stroke="#1e3a5f" stroke-width="1.6"/>
      <text x="125" y="242" text-anchor="middle" font-size="11.8" font-weight="700" fill="#1e3a5f">Cẩm nang Anti-Greedy</text>
      <text x="125" y="260" text-anchor="middle" font-size="10.6" font-weight="700" fill="#365b85">(v2.1 → v2.3-final)</text>
      <text x="125" y="280" text-anchor="middle" font-size="10.2" fill="#1e293b">Neo Địa danh (A, O, P) &amp; rỗng []</text>
      <text x="125" y="296" text-anchor="middle" font-size="10.2" fill="#1e293b">Tách mệnh đề · Cắt dấu phẩy</text>
      <text x="125" y="312" text-anchor="middle" font-size="10.2" fill="#1e293b">Ngưỡng rỗng theo ngữ cảnh</text>

      <!-- STAGE II: Sampling box -->
      <rect x="274" y="54" width="186" height="82" rx="5" fill="#ffffff" stroke="#1e3a5f" stroke-width="1.5"/>
      <text x="367" y="75" text-anchor="middle" font-size="11.5" font-weight="700" fill="#1e3a5f">Lấy mẫu &amp; Chia hàng đợi</text>
      <text x="367" y="94" text-anchor="middle" font-size="10.4" fill="#334155">4 Vòng Pilot × N = 100 câu</text>
      <text x="367" y="110" text-anchor="middle" font-size="10.1" fill="#334155">R1–R3: 0 test (chỉ train/dev)</text>
      <text x="367" y="126" text-anchor="middle" font-size="10.1" fill="#334155">R4 khóa: 60 train · 15 dev · 25 test</text>

      <!-- Blind Labeling -->
      <rect x="274" y="176" width="118" height="84" rx="5" fill="#ffffff" stroke="#1e3a5f" stroke-width="1.5"/>
      <text x="333" y="198" text-anchor="middle" font-size="11.2" font-weight="700" fill="#1e3a5f">Gán mù độc lập</text>
      <text x="333" y="217" text-anchor="middle" font-size="10.2" fill="#334155">2 người (Thuận,</text>
      <text x="333" y="233" text-anchor="middle" font-size="10.2" fill="#334155">Hưng) · 0 gợi ý</text>
      <text x="333" y="249" text-anchor="middle" font-size="10" fill="#475569">chỉ có câu trắng</text>

      <!-- IAA Metrics -->
      <rect x="412" y="176" width="122" height="84" rx="5" fill="#ffffff" stroke="#1e3a5f" stroke-width="1.5"/>
      <text x="473" y="198" text-anchor="middle" font-size="11.2" font-weight="700" fill="#1e3a5f">Đo Chỉ số IAA</text>
      <text x="473" y="217" text-anchor="middle" font-size="10.2" fill="#334155">Strict F1 · IoU-50</text>
      <text x="473" y="233" text-anchor="middle" font-size="10.2" fill="#334155">Empty κ · Pol κ</text>
      <text x="473" y="249" text-anchor="middle" font-size="10.2" font-weight="700" fill="#2f5d50">R4: 85,80% / 92,6%</text>

      <!-- R4 Gate Diamond -->
      <polygon points="604,172 658,218 604,264 550,218" fill="#fdf6ec" stroke="#8c6226" stroke-width="1.8"/>
      <text x="604" y="214" text-anchor="middle" font-size="10.8" font-weight="700" fill="#8c6226">Đạt 7/7</text>
      <text x="604" y="229" text-anchor="middle" font-size="10.8" font-weight="700" fill="#8c6226">Cổng R4?</text>

      <!-- Adjudicate box -->
      <rect x="294" y="318" width="240" height="78" rx="5" fill="#ffffff" stroke="#365b85" stroke-width="1.5"/>
      <text x="414" y="340" text-anchor="middle" font-size="11.4" font-weight="700" fill="#1e3a5f">Phân xử 100% câu lệch &amp; Cập nhật</text>
      <text x="414" y="359" text-anchor="middle" font-size="10.2" fill="#334155">Chốt đáp án vàng r1..r4_gold.txt</text>
      <text x="414" y="376" text-anchor="middle" font-size="10.2" fill="#334155">Nâng cấp v2.1 → v2.3-final (Khóa sau R3)</text>

      <!-- STAGE III: Targeted Revision -->
      <rect x="700" y="64" width="146" height="176" rx="5" fill="#ffffff" stroke="#1e3a5f" stroke-width="1.6"/>
      <text x="773" y="88" text-anchor="middle" font-size="11.5" font-weight="700" fill="#1e3a5f">Chuẩn hóa 1.432</text>
      <text x="773" y="104" text-anchor="middle" font-size="11.5" font-weight="700" fill="#1e3a5f">câu gắn cờ thật</text>
      <line x1="712" y1="115" x2="834" y2="115" stroke="#cbd5e1" stroke-width="1"/>
      <text x="773" y="135" text-anchor="middle" font-size="10.2" font-weight="700" fill="#2f5d50">Chấm kép 2× độc lập:</text>
      <text x="773" y="152" text-anchor="middle" font-size="10.2" fill="#334155">test_118: 87,03%</text>
      <text x="773" y="168" text-anchor="middle" font-size="10.2" fill="#334155">dev_146: 85,28%</text>
      <line x1="712" y1="180" x2="834" y2="180" stroke="#cbd5e1" stroke-width="1"/>
      <text x="773" y="199" text-anchor="middle" font-size="10.2" fill="#334155">1.168 train (v2.3-f)</text>
      <text x="773" y="216" text-anchor="middle" font-size="10.2" fill="#334155">+ Vá 5 drift Stage-0</text>
      <text x="773" y="232" text-anchor="middle" font-size="9.8" fill="#475569">1.364 bản ghi đổi nhãn</text>

      <!-- STAGE IV: Expert QC -->
      <rect x="892" y="54" width="168" height="82" rx="5" fill="#ffffff" stroke="#2f5d50" stroke-width="1.6"/>
      <text x="976" y="75" text-anchor="middle" font-size="11.5" font-weight="700" fill="#2f5d50">Hậu kiểm Expert QC</text>
      <text x="976" y="94" text-anchor="middle" font-size="10.2" fill="#334155">Hưng rà mù 200 câu train</text>
      <text x="976" y="110" text-anchor="middle" font-size="10.2" fill="#334155">Đề xuất thô: 6/200 (3,0%)</text>
      <text x="976" y="126" text-anchor="middle" font-size="10.4" font-weight="700" fill="#2f5d50">Lỗi chốt: 5/200 (2,50%)</text>

      <!-- QC Diamond -->
      <polygon points="976,166 1036,210 976,254 916,210" fill="#ffffff" stroke="#2f5d50" stroke-width="1.8"/>
      <text x="976" y="206" text-anchor="middle" font-size="10.8" font-weight="700" fill="#2f5d50">Lỗi QC</text>
      <text x="976" y="222" text-anchor="middle" font-size="10.8" font-weight="700" fill="#2f5d50">&lt; 5%?</text>

      <!-- Master v2.0 Clean Cylinder -->
      <g transform="translate(894,296)">
        <path d="M0,15 C0,4 164,4 164,15 L164,102 C164,113 0,113 0,102 Z" fill="#1e3a5f" stroke="#1e3a5f" stroke-width="1.6"/>
        <ellipse cx="82" cy="15" rx="82" ry="10" fill="#365b85" stroke="#1e3a5f" stroke-width="1.6"/>
        <text x="82" y="45" text-anchor="middle" font-size="12.2" font-weight="700" fill="#ffffff">Master v2.0 Clean</text>
        <text x="82" y="65" text-anchor="middle" font-size="11" fill="#e2e8f0">12.749 câu · 16.627 bộ ba</text>
        <text x="82" y="83" text-anchor="middle" font-size="10.4" fill="#cbd5e1">6 bộ khóa · 688 dev / 688 test</text>
        <text x="82" y="100" text-anchor="middle" font-size="10.2" font-weight="700" fill="#a7f3d0">0 lỗi chỉ số · 0 rò rỉ</text>
      </g>

      <!-- ARROWS -->
      <!-- Raw -> Stage 0 -->
      <line x1="110" y1="102" x2="120" y2="102" stroke="#1e3a5f" stroke-width="1.8" marker-end="url(#arr)"/>
      <!-- Stage 0 -> Sampling -->
      <line x1="228" y1="95" x2="272" y2="95" stroke="#1e3a5f" stroke-width="1.8" marker-end="url(#arr)"/>
      <!-- Stage 0 -> Anti-Greedy -->
      <line x1="175" y1="150" x2="175" y2="216" stroke="#1e3a5f" stroke-width="1.8" marker-end="url(#arr)"/>
      <!-- Anti-Greedy -> Blind -->
      <line x1="228" y1="234" x2="272" y2="234" stroke="#1e3a5f" stroke-width="1.8" marker-end="url(#arr)"/>
      <!-- Sampling -> Blind -->
      <line x1="333" y1="136" x2="333" y2="174" stroke="#1e3a5f" stroke-width="1.8" marker-end="url(#arr)"/>
      <text x="342" y="160" font-size="10" font-weight="700" fill="#475569">N = 100</text>
      <!-- Blind -> IAA -->
      <line x1="392" y1="218" x2="410" y2="218" stroke="#1e3a5f" stroke-width="1.8" marker-end="url(#arr)"/>
      <!-- IAA -> R4 Gate -->
      <line x1="534" y1="218" x2="548" y2="218" stroke="#1e3a5f" stroke-width="1.8" marker-end="url(#arr)"/>
      <!-- R4 Gate -> Adjudicate (No/R1-R3) -->
      <path d="M 604 264 L 604 357 L 536 357" fill="none" stroke="#1e3a5f" stroke-width="1.8" marker-end="url(#arr)"/>
      <text x="610" y="316" font-size="10" font-weight="700" fill="#8c6226">R1–R3</text>
      <!-- Adjudicate -> Anti-Greedy (Next round) -->
      <path d="M 294 357 L 125 357 L 125 324" fill="none" stroke="#1e3a5f" stroke-width="1.8" marker-end="url(#arr)"/>
      <rect x="133" y="337" width="118" height="16" rx="2" fill="#f8fafc"/>
      <text x="192" y="349" text-anchor="middle" font-size="10" font-weight="700" fill="#365b85">Vòng kế tiếp (r + 1)</text>
      <!-- Sampling -> Stage III (1,432 flagged) -->
      <path d="M 460 95 L 698 95" fill="none" stroke="#1e3a5f" stroke-width="1.8" marker-end="url(#arr)"/>
      <rect x="498" y="75" width="164" height="16" rx="2" fill="#f8fafc"/>
      <text x="580" y="87" text-anchor="middle" font-size="10.2" font-weight="700" fill="#1e3a5f">1.432 câu thật cần chuẩn hóa</text>
      <!-- R4 Gate -> Stage III (Yes Frozen) -->
      <path d="M 658 218 L 698 218" fill="none" stroke="#2f5d50" stroke-width="2" marker-end="url(#arrG)"/>
      <rect x="663" y="198" width="28" height="15" rx="2" fill="#ffffff"/>
      <text x="677" y="209" text-anchor="middle" font-size="10" font-weight="700" fill="#2f5d50">Đạt</text>
      <!-- Stage III -> Stage IV Expert QC -->
      <path d="M 846 95 L 890 95" fill="none" stroke="#2f5d50" stroke-width="2" marker-end="url(#arrG)"/>
      <!-- Expert QC -> QC Diamond -->
      <line x1="976" y1="136" x2="976" y2="164" stroke="#2f5d50" stroke-width="2" marker-end="url(#arrG)"/>
      <!-- QC Diamond -> Master v2 (Yes) -->
      <line x1="976" y1="254" x2="976" y2="294" stroke="#2f5d50" stroke-width="2.2" marker-end="url(#arrG)"/>
      <text x="986" y="280" font-size="10.5" font-weight="700" fill="#2f5d50">Đạt (2,50%)</text>
      <!-- QC Diamond -> Stage III (No loop) -->
      <path d="M 916 210 L 848 210" fill="none" stroke="#992b2b" stroke-width="1.5" stroke-dasharray="4,3" marker-end="url(#arr)"/>
      <rect x="857" y="191" width="50" height="15" rx="2" fill="#ffffff"/>
      <text x="882" y="202" text-anchor="middle" font-size="9.6" font-weight="700" fill="#992b2b">Nếu ≥5%</text>
    </svg></div></body></html>"""
    return html, w, h


def fig4_dataset_stats():
    """UN-MERGED spacious 2-panel corpus composition & v1 -> v2.0 Clean quality comparison."""
    w, h = 1060, 495
    html = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>{BASE_CSS}
    .wrap{{width:{w}px;height:{h}px;padding:16px 20px;background:#fff}}
    .grid{{display:grid;grid-template-columns:1fr 1.08fr;gap:18px;height:418px}}
    .panel{{border:1.2px solid #cbd5e1;border-radius:4px;padding:13px 15px;background:#fff;display:flex;flex-direction:column}}
    .ptitle{{font-size:12.6px;font-weight:700;color:#1e3a5f;border-bottom:1.5px solid #cbd5e1;padding-bottom:6px;margin:0 0 11px}}
    .brow{{margin-bottom:9px}}
    .blbl{{display:flex;justify-content:space-between;font-size:11.2px;margin-bottom:3px;color:#1e293b}}
    .btrk{{height:13px;background:#f1f5f9;border:1px solid #e2e8f0;border-radius:2px;overflow:hidden}}
    .bfil{{height:100%;background:#1e3a5f}}
    .bfil.s{{background:#7b93ad}}
    .stack{{display:flex;height:22px;border-radius:3px;overflow:hidden;margin:4px 0 10px;font-size:10.5px;font-weight:700;color:#fff;text-align:center;line-height:22px}}
    table{{width:100%;border-collapse:collapse;font-size:11px;margin:4px 0}}
    td,th{{border:1px solid #cbd5e1;padding:6px 8px;text-align:center}}
    td:first-child,th:first-child{{text-align:left}}
    th{{background:#1e3a5f;color:#fff;font-size:11px}}
    tr:nth-child(even){{background:#f8fafc}}
    .kpi4{{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin-top:auto}}
    .kbox{{background:#eef2f6;border:1px solid #94a3b8;border-radius:3px;padding:7px 10px;text-align:center}}
    .kbox > b{{display:block;font-size:14.5px;color:#1e3a5f}}
    .kbox > span{{font-size:10px;color:#475569;display:block;margin-top:1px}}
    </style></head><body><div class="wrap">
    <div class="hdr"><h1>CƠ CẤU KHO NGỮ LIỆU RADINET v2.0 CLEAN &amp; CẢI THIỆN CHẤT LƯỢNG v1 → v2.0</h1><span>12.749 câu · 16.627 bộ ba · 6 bộ khóa đối xứng (688 dev / 688 test thật)</span></div>
    <div class="grid">
      <div class="panel">
        <div class="ptitle">(a) Thành phần Nguồn dữ liệu (12.749 câu) &amp; Phân bố Cực tính</div>
        <div class="brow"><div class="blbl"><span><b>Mạng xã hội thật (FB / TikTok / YT)</b></span><b>4.167 (32,7%)</b></div><div class="btrk"><div class="bfil" style="width:96%"></div></div></div>
        <div class="brow"><div class="blbl"><span><b>Báo chí chính thống thật (News)</b></span><b>2.713 (21,3%)</b></div><div class="btrk"><div class="bfil" style="width:63%"></div></div></div>
        <div class="brow"><div class="blbl"><span>Phase 4 LLM (Tăng cường Train-Only)</span><span>2.500 (19,6%)</span></div><div class="btrk"><div class="bfil s" style="width:58%"></div></div></div>
        <div class="brow"><div class="blbl"><span>Expert Curation (Tăng cường Train-Only)</span><span>2.483 (19,5%)</span></div><div class="btrk"><div class="bfil s" style="width:57%"></div></div></div>
        <div class="brow"><div class="blbl"><span>Controlled CDA POS (Train-Only)</span><span>886 (6,9%)</span></div><div class="btrk"><div class="bfil s" style="width:20%"></div></div></div>
        <div style="margin-top:auto">
          <div style="font-size:10.8px;font-weight:700;color:#1e3a5f">Tập Thật v2.0 Clean (9.509 bộ ba trên 6.880 câu):</div>
          <div class="stack"><div style="width:78.3%;background:#1e3a5f">NEG 78,3% (7.449)</div><div style="width:14.7%;background:#64748b">NEU 14,7%</div><div style="width:7%;background:#2f5d50">POS 7%</div></div>
          <div style="font-size:10.8px;font-weight:700;color:#1e3a5f">Toàn kho 12.749 câu (16.627 bộ ba — gồm Syn chỉ ở Train):</div>
          <div class="stack" style="margin-bottom:0"><div style="width:58.7%;background:#1e3a5f">NEG 58,7%</div><div style="width:16.7%;background:#64748b">NEU 16,7%</div><div style="width:24.6%;background:#2f5d50">POS 24,6%</div></div>
        </div>
      </div>
      <div class="panel">
        <div class="ptitle">(b) Cải thiện Chất lượng Nhãn trên 6.880 câu thật (v1 → v2.0)</div>
        <table><thead><tr><th>Chỉ số kiểm toán chất lượng</th><th>Bản v1 cũ</th><th>v2.0 Clean</th></tr></thead><tbody>
          <tr><td>Tổng số bộ ba (6.880 câu thật)</td><td>8.500</td><td><b>9.509 (+11,9%)</b></td></tr>
          <tr><td>Độ dài cụm mô tả TB / Tối đa</td><td>5,32 / 39 tok</td><td><b>3,79 / 17 tok</b></td></tr>
          <tr style="background:#eef7f4"><td><b>Cụm mô tả dài ≥ 10 token</b></td><td>15,27%</td><td><b style="color:#2f5d50">1,66% (−87,8%)</b></td></tr>
          <tr style="background:#eef7f4"><td><b>Dấu phẩy phi thập phân</b></td><td>13,09%</td><td><b style="color:#2f5d50">0,28% (−97,6%)</b></td></tr>
          <tr><td>Tỷ lệ câu rỗng [] / Hashtag còn lại</td><td>9,59% / 5.457</td><td><b>9,81% / 0</b></td></tr>
        </tbody></table>
        <div class="kpi4">
          <div class="kbox"><b>85,80% / 92,61%</b><span>IAA R4 Strict F1 / IoU-50</span></div>
          <div class="kbox"><b>2,50% (5/200)</b><span>Lỗi Expert QC (ĐẠT &lt;5%)</span></div>
          <div class="kbox"><b>688 Dev / 688 Test</b><span>100% câu thật · 0 cặp rò rỉ</span></div>
          <div class="kbox"><b>0 Lỗi chỉ số</b><span>Kiểm toán toàn kho 12.749 dòng</span></div>
        </div>
      </div>
    </div></div></body></html>"""
    return html, w, h


def fig5_system_latency():
    """UN-MERGED Dedicated System Latency, Failover 70x & Big Data Load chart."""
    w, h = 1060, 445
    html = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>{BASE_CSS}
    .wrap{{width:{w}px;height:{h}px;padding:16px 20px;background:#fff}}
    .grid{{display:grid;grid-template-columns:1.15fr 1fr;gap:18px;height:368px}}
    .panel{{border:1.2px solid #cbd5e1;border-radius:4px;padding:13px 15px;background:#fff;display:flex;flex-direction:column}}
    .ptitle{{font-size:12.6px;font-weight:700;color:#1e3a5f;border-bottom:1.5px solid #cbd5e1;padding-bottom:6px;margin:0 0 11px}}
    .brow{{margin-bottom:10px}}
    .blbl{{display:flex;justify-content:space-between;font-size:11.4px;margin-bottom:3px;color:#1e293b}}
    .btrk{{height:14px;background:#f1f5f9;border:1px solid #e2e8f0;border-radius:2px;overflow:hidden}}
    .bfil{{height:100%;background:#1e3a5f}}
    .bfil.g{{background:#2f5d50}}
    .bfil.r{{background:#992b2b}}
    .card{{background:#f8fafc;border:1px solid #cbd5e1;border-left:4px solid #1e3a5f;padding:9px 12px;margin-bottom:9px;border-radius:3px}}
    .card > b{{display:block;font-size:12.4px;color:#1e3a5f}}
    .card > span{{display:block;font-size:10.6px;color:#334155;line-height:1.34;margin-top:2px}}
    </style></head><body><div class="wrap">
    <div class="hdr"><h1>ĐO HIỆU NĂNG HẠ TẦNG: TỐC ĐỘ PHẢN HỒI, FAILOVER 70× &amp; CHỊU TẢI</h1><span>Docker Kafka · PySpark · Delta · Redis · AI HA1 (:8001)</span></div>
    <div class="grid">
      <div class="panel">
        <div class="ptitle">(a) Thời gian Phản hồi Các tầng (ms — Càng thấp càng nhanh)</div>
        <div class="brow"><div class="blbl"><span>Tải bản đồ (Snapshot Cache 2 giây)</span><b>2,77 ms (P95: 13,4)</b></div><div class="btrk"><div class="bfil" style="width:4%"></div></div></div>
        <div class="brow"><div class="blbl"><span>Tải bản đồ (Đọc trực tiếp Redis 7.2)</span><b>7,25 ms</b></div><div class="btrk"><div class="bfil" style="width:8%"></div></div></div>
        <div class="brow"><div class="blbl"><span>Định vị OSM Ngoại tuyến (88.012 đường)</span><b>18,63 ms (P95: 39,1)</b></div><div class="btrk"><div class="bfil" style="width:16%"></div></div></div>
        <div class="brow"><div class="blbl"><span>AI PhoBERT HA1 AllSyn (Fast Path CPU)</span><b>24,7 – 39,4 ms</b></div><div class="btrk"><div class="bfil" style="width:23%"></div></div></div>
        <div class="brow"><div class="blbl"><span>Chuyển dự phòng JSON khi tắt Redis (Sau vá)</span><b style="color:#2f5d50">98,65 ms</b></div><div class="btrk"><div class="bfil g" style="width:32%"></div></div></div>
        <div class="brow" style="margin-bottom:0"><div class="blbl"><span style="color:#992b2b"><b>Trước tối ưu (ngắt Redis — đã khắc phục)</b></span><b style="color:#992b2b">6.900 ms (chậm 70×)</b></div><div class="btrk"><div class="bfil r" style="width:100%"></div></div></div>
      </div>
      <div class="panel">
        <div class="ptitle">(b) Kịch bản Chịu tải, Phục hồi &amp; Toàn luồng HA1 (30/12)</div>
        <div class="card"><b>1.230 / 1.230 &amp; 1.530 / 1.530 (0 bản ghi trùng)</b><span>Tải Burst (10 ev/s × 120s) và Tải bền bỉ 5 phút (5 ev/s × 300s) vào Delta Lake ~10K dòng; giải phóng hàng đợi sau 25,69s.</span></div>
        <div class="card"><b>Crash-Replay &amp; Ngắt Redis: Phục hồi 100%</b><span>Tiêm lỗi <code>os._exit(71/72)</code> + tắt/bật Redis: <b>0 mất / 0 lặp</b> trên Raw, Silver, Delta Lake và bản đồ Heatmap.</span></div>
        <div class="card" style="border-left-color:#2f5d50"><b>Toàn luồng HA1 (Task C1): 355/355 bài qua AI</b><span>0 fallback · 193 cụm cảnh báo + 9 chờ · 0/80 rò tương lai · Media nền 0,106s / 4,949s · <b>153/154 unittest</b> đạt.</span></div>
        <div class="card" style="border-left-color:#2f5d50;margin-bottom:0"><b>Kiểm thử Demo Docker 30/12: 335 cụm lên bản đồ</b><span>AI 4/4 active (6,73s), PySpark nạp Redis sau 47,1s (1.047 keys), 6/6 API 200 OK, 0 tin rejected lọt bản đồ.</span></div>
      </div>
    </div></div></body></html>"""
    return html, w, h


def fig6_geo_veracity():
    """UN-MERGED Dedicated Geolocation T-A1 & Veracity T-A2/v8 Accuracy chart."""
    w, h = 1060, 440
    html = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>{BASE_CSS}
    .wrap{{width:{w}px;height:{h}px;padding:16px 20px;background:#fff}}
    .grid{{display:grid;grid-template-columns:1fr 1fr;gap:18px;height:362px}}
    .panel{{border:1.2px solid #cbd5e1;border-radius:4px;padding:13px 15px;background:#fff;display:flex;flex-direction:column}}
    .ptitle{{font-size:12.6px;font-weight:700;color:#1e3a5f;border-bottom:1.5px solid #cbd5e1;padding-bottom:6px;margin:0 0 11px}}
    .brow{{margin-bottom:10px}}
    .blbl{{display:flex;justify-content:space-between;font-size:11.3px;margin-bottom:3px;color:#1e293b}}
    .btrk{{height:14px;background:#f1f5f9;border:1px solid #e2e8f0;border-radius:2px;overflow:hidden}}
    .bfil{{height:100%;background:#1e3a5f}}
    .bfil.g{{background:#2f5d50}}
    .bfil.m{{background:#7b93ad}}
    .foot{{margin-top:auto;background:#eef2f6;border:1px solid #94a3b8;border-radius:3px;padding:8px 10px;font-size:10.6px;color:#1e293b;line-height:1.38}}
    </style></head><body><div class="wrap">
    <div class="hdr"><h1>KIỂM ĐỊNH ĐỊNH VỊ 3 VÙNG (T-A1) &amp; XÁC THỰC LOGREG (T-A2 / v8)</h1><span>Kèm khoảng tin cậy Wilson 95% · Phân biệt tập sửa lỗi &amp; tập mới</span></div>
    <div class="grid">
      <div class="panel">
        <div class="ptitle">(a) Độ chính xác Định vị Mở rộng (Task T-A1 · OSM 3 Cụm TP.HCM)</div>
        <div class="brow"><div class="blbl"><span>Bộ phát triển (194/200 · CI 93,6–98,6%)</span><b>97,00%</b></div><div class="btrk"><div class="bfil" style="width:97%"></div></div></div>
        <div class="brow"><div class="blbl"><span><b>Mẫu ngẫu nhiên độc lập (135/150 · CI 84,2–93,9%)</b></span><b style="color:#2f5d50">90,00%</b></div><div class="btrk"><div class="bfil g" style="width:90%"></div></div></div>
        <div class="brow"><div class="blbl"><span>Đúng tên đường trong mẫu 150 bài (20/23)</span><b>86,96%</b></div><div class="btrk"><div class="bfil" style="width:87%"></div></div></div>
        <div class="brow"><div class="blbl"><span>Chiếu tim đường OSM ≤ 1 m (24/24) &amp; 168 ĐVHC (150/150)</span><b>100,00%</b></div><div class="btrk"><div class="bfil" style="width:100%"></div></div></div>
        <div class="foot"><b>Khắc phục nhảy tọa độ xa:</b> Chiếu tim đường giới hạn ≤ 1,5 km + khóa 54 tên phường trùng + giải mã hashtag viết liền → triệt tiêu <b>28 → 0 ca nhảy xa</b> trên toàn CSDL 3 vùng TP.HCM cũ, Bình Dương và BR-VT.</div>
      </div>
      <div class="panel">
        <div class="ptitle">(b) Hiệu năng Veracity (T-A2 5-fold CV &amp; Hệ thống Bản chốt v8)</div>
        <div class="brow"><div class="blbl"><span>Trọng số đặt tay 0,40/0,35/0,25 (N=200 · 29 FP)</span><span>86,84%</span></div><div class="btrk"><div class="bfil m" style="width:86.8%"></div></div></div>
        <div class="brow"><div class="blbl"><span><b>Hồi quy Logistic 5-fold CV (N=200 · 3 FP · AUC 0,983)</b></span><b style="color:#2f5d50">95,43%</b></div><div class="btrk"><div class="bfil g" style="width:95.4%"></div></div></div>
        <div class="brow"><div class="blbl"><span>Bản chốt v8 · Bộ gốc 200 bài qua Kafka &amp; Spark (0 FP)</span><b>98,48%</b></div><div class="btrk"><div class="bfil" style="width:98.5%"></div></div></div>
        <div class="brow"><div class="blbl"><span>Bản chốt v8 · Gộp Lượt 1–2 (251/320 đủ nhãn)</span><b>90,98%</b></div><div class="btrk"><div class="bfil" style="width:91%"></div></div></div>
        <div class="brow"><div class="blbl"><span><b>Bản chốt v8 · Lượt 3 mới độc lập (69/84 · TP30/TN30/FP5/FN4)</b></span><b style="color:#1e3a5f">86,96%</b></div><div class="btrk"><div class="bfil" style="width:87%"></div></div></div>
        <div class="foot"><b>Tách biệt bằng chứng &amp; Chống rò rỉ:</b> Giảm 26 báo nhầm so với đặt tay (Brier 0,0347), bảo vệ 39 điểm triều cường CSGT và xác nhận <b>0/80</b> liên kết dùng tin đến sau.</div>
      </div>
    </div></div></body></html>"""
    return html, w, h


def fig7_dotA_main_aste():
    """UN-MERGED Dedicated Single-Panel Đợt A Main ASTE Benchmark chart (LARGE FONTS!)."""
    w, h = 1060, 485
    bars = [
        ("PhoBERT-base-v2 (AllSyn · Fast Path :8001)", 49.67, 66.73, "#1e3a5f", True),
        ("Ensemble PhoBERT + BARTpho (Union-Rerank)", 49.47, 66.88, "#365b85", False),
        ("ViT5-base (AllSyn · 220M Tiếng Việt Seq2Seq)", 48.79, 63.30, "#4b6a8e", False),
        ("mT5-base (AllSyn · 580M Đa ngữ Seq2Seq)", 48.23, 62.92, "#4b6a8e", False),
        ("XLM-RoBERTa-base (AllSyn · 278M Đa ngữ)", 47.41, 63.42, "#4b6a8e", False),
        ("PhoBERT-base-v2 (Real-only · Chỉ dữ liệu thật)", 45.87, 63.56, "#64748b", False),
        ("BiLSTM-CRF (AllSyn · Mô hình tuần tự cổ điển)", 44.04, 60.14, "#64748b", False),
        ("BARTpho-syllable (AllSyn · Slow Path :8001)", 42.80, 58.99, "#2f5d50", True),
        ("Gemma-26B (5-shot LLM không tinh chỉnh)", 23.43, 38.91, "#94a3b8", False),
        ("Heuristic Baseline (Luật từ điển ngập)", 18.56, 30.48, "#cbd5e1", False),
    ]
    rows_html = []
    for name, sf1, iou, col, bold in bars:
        st = "font-weight:700;color:#0f172a" if bold else "color:#1e293b"
        rows_html.append(
            f'<div class="rrow">'
            f'  <div class="rname" style="{st}">{name}</div>'
            f'  <div class="dtrk">'
            f'    <div class="diou" style="width:{iou*1.28:.1f}%"></div>'
            f'    <div class="dbar" style="width:{sf1*1.28:.1f}%;background:{col}"></div>'
            f'  </div>'
            f'  <div class="rval"><b>{sf1:.2f}%</b> <span style="color:#64748b">/ {iou:.2f}%</span></div>'
            f'</div>'.replace(f"{sf1:.2f}%", f"{sf1:.2f}%".replace(".", ",")).replace(f"{iou:.2f}%", f"{iou:.2f}%".replace(".", ","))
        )
    html = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>{BASE_CSS}
    .wrap{{width:{w}px;height:{h}px;padding:16px 20px;background:#fff}}
    .legend{{display:flex;gap:22px;align-items:center;font-size:11.5px;color:#334155;margin-bottom:10px}}
    .lg{{display:inline-flex;align-items:center;gap:6px}}
    .sw{{width:16px;height:11px;display:inline-block;border-radius:2px}}
    .box{{border:1.2px solid #cbd5e1;border-radius:4px;padding:12px 16px;background:#fff}}
    .rrow{{display:grid;grid-template-columns:345px 1fr 142px;align-items:center;gap:14px;margin-bottom:9.5px}}
    .rname{{font-size:11.8px}}
    .dtrk{{position:relative;height:16px;background:#f1f5f9;border:1px solid #e2e8f0;border-radius:2px;overflow:hidden}}
    .diou{{position:absolute;top:0;left:0;height:100%;background:rgba(148,163,184,.34);border-right:2px solid #475569}}
    .dbar{{position:absolute;top:0;left:0;height:100%;z-index:2}}
    .rval{{font-size:11.8px;text-align:right;white-space:nowrap}}
    .foot{{margin-top:11px;background:#eef2f6;border:1px solid #94a3b8;border-radius:3px;padding:8px 12px;font-size:11px;color:#1e293b;line-height:1.38}}
    </style></head><body><div class="wrap">
    <div class="hdr"><h1>ĐỢT A — SO SÁNH 10 MÔ HÌNH ASTE TRÊN BỘ KHÓA DUY NHẤT RADINET v2.0 CLEAN</h1><span>Test = 688 câu thật (959 bộ ba) · Seed = 42 · Strict F1 / IoU-50 F1</span></div>
    <div class="legend">
      <span class="lg"><span class="sw" style="background:#1e3a5f"></span><b>Thanh đậm:</b> Triplet Strict F1 (%)</span>
      <span class="lg"><span class="sw" style="background:rgba(148,163,184,.38);border-right:2px solid #475569"></span><b>Thanh nhạt:</b> Triplet IoU-50 F1 (%)</span>
      <span class="lg"><span class="sw" style="background:#2f5d50"></span><b>Triển khai thực tế (:8001):</b> PhoBERT (Fast) &amp; BARTpho (Slow)</span>
    </div>
    <div class="box">
      {"".join(rows_html)}
    </div>
    <div class="foot"><b>Nhận xét chính:</b> <b>PhoBERT-base-v2 (AllSyn)</b> đạt <b>49,67% Strict F1</b> (+3,80 điểm so với Real-only, <i>p</i> = 0,0158), vượt BiLSTM-CRF (+5,63), Gemma-26B 5-shot (+26,24) và Heuristic (+31,11). Ensemble nâng Precision (50,38%) nhưng không vượt PhoBERT đơn lẻ về Strict F1 (49,47% vs. 49,67%).</div>
    </div></body></html>"""
    return html, w, h


def fig8_hinh2_svg():
    svg_txt = (ROOT / "results/v2_experiments/phase_b/step23_thuan/Hinh_2.svg").read_text(encoding="utf-8")
    w, h = 1080, 425
    html = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>
    html,body{{margin:0;padding:0;background:#fff;overflow:hidden}}
    .wrap{{width:{w}px;height:{h}px;padding:12px 16px;display:flex;align-items:center;justify-content:center;background:#fff}}
    svg{{width:100%;height:auto}}
    </style></head><body><div class="wrap">{svg_txt}</div></body></html>"""
    return html, w, h


def fig9_dotB_h1_h6():
    """UN-MERGED Dedicated Single-Panel Đợt B Table 5 (H1–H6) Human vs. Local LLM chart (LARGE FONTS!)."""
    w, h = 1060, 470
    items = [
        ("H1 · Toàn bộ dữ liệu thật chuẩn hóa (5.504 câu)", 47.42, 43.17, True),
        ("H2 · Bỏ 1.960 ID gán tay (3.544 câu; 79 lặp)", 39.81, 40.40, False),
        ("H3 · Thay nhãn 1.960 ID bằng LLM+Verifier H6 (5.504)", 36.87, 29.99, False),
        ("H4 · Chỉ 1.960 ID nhãn người chuẩn hóa", 35.73, 35.31, True),
        ("H5 · Chỉ 1.960 ID nhãn LLM thô (Qwen3-4B)", 22.51, 17.75, False),
        ("H6 · Chỉ 1.960 ID nhãn LLM + Bộ lọc Verifier", 23.25, 16.63, False),
    ]
    rows = []
    for lbl, pf1, bf1, bold in items:
        st = "font-weight:700;color:#1e3a5f" if bold else "font-weight:600;color:#334155"
        pf_s = f"{pf1:.2f}%".replace(".", ",")
        bf_s = f"{bf1:.2f}%".replace(".", ",")
        rows.append(
            f'<div class="hgrp"><div class="hlbl" style="{st}">{lbl}</div>'
            f'  <div class="hbar"><span class="mtag">PhoBERT</span><div class="htrk"><div class="hfil p" style="width:{pf1*1.85:.1f}%"></div></div><b class="hv">{pf_s}</b></div>'
            f'  <div class="hbar"><span class="mtag">BARTpho</span><div class="htrk"><div class="hfil b" style="width:{bf1*1.85:.1f}%"></div></div><b class="hv">{bf_s}</b></div>'
            f'</div>'
        )
    html = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>{BASE_CSS}
    .wrap{{width:{w}px;height:{h}px;padding:16px 20px;background:#fff}}
    .grid{{display:grid;grid-template-columns:1.75fr 1fr;gap:18px;height:392px}}
    .panel{{border:1.2px solid #cbd5e1;border-radius:4px;padding:12px 15px;background:#fff;display:flex;flex-direction:column;justify-content:center}}
    .hgrp{{margin-bottom:10px}}
    .hgrp:last-child{{margin-bottom:0}}
    .hlbl{{font-size:11.6px;margin-bottom:3px}}
    .hbar{{display:grid;grid-template-columns:64px 1fr 56px;align-items:center;gap:8px;margin-bottom:3px}}
    .mtag{{font-size:10.6px;color:#475569;font-weight:600}}
    .htrk{{height:12px;background:#f1f5f9;border:1px solid #e2e8f0;border-radius:2px;overflow:hidden}}
    .hfil{{height:100%}}
    .hfil.p{{background:#1e3a5f}}
    .hfil.b{{background:#2f5d50}}
    .hv{{font-size:11.2px;text-align:right;color:#0f172a}}
    .scard{{background:#f8fafc;border:1.2px solid #cbd5e1;border-left:4px solid #992b2b;border-radius:3px;padding:10px 12px;margin-bottom:10px}}
    .scard.g{{border-left-color:#2f5d50}}
    .scard.m{{border-left-color:#365b85;margin-bottom:0}}
    .scard > b{{display:block;font-size:12.4px;color:#0f172a;margin-bottom:3px}}
    .scard > span{{display:block;font-size:10.8px;color:#334155;line-height:1.38}}
    </style></head><body><div class="wrap">
    <div class="hdr"><h1 style="white-space:nowrap">ĐỢT B (BẢNG 5) — GÁN TAY vs. LLM CỤC BỘ (H1–H6)</h1><span style="white-space:nowrap">Train đối chứng: 1.960 ID (1.955 VB) · Test = 688 câu (Bootstrap 10.000, Holm m=5)</span></div>
    <div class="grid">
      <div class="panel">{"".join(rows)}</div>
      <div class="panel" style="background:#f8fafc">
        <div class="scard"><b>H1 − H3 = +10,56 / +13,17</b><span>Thay nhãn người của 1.960 câu bằng LLM+Verifier (H6) làm Strict F1 sụt mạnh ở cả PhoBERT (+10,56) và BARTpho (+13,17), <b>p_Holm = 0,0000</b> (0/10.000 lượt).</span></div>
        <div class="scard g"><b>H4 − H5 = +13,22 / +17,55</b><span>Trên cùng 1.960 câu, nhãn người vượt xa nhãn LLM thô Qwen3-4B (<b>p_Holm = 0,0000</b>); thậm chí <b>H3 &lt; H2</b> (trộn nhãn LLM nhiễu còn kém hơn bỏ hẳn).</span></div>
        <div class="scard m"><b>H6 − H5: Chưa có ý nghĩa thống kê</b><span>Bộ lọc Verifier cải thiện nhãn trên train (+2,00 điểm) nhưng sau huấn luyện chỉ thay đổi <b>+0,74</b> (p=0,52) và <b>−1,12</b> (p=0,45) — chưa thể thay thế chuẩn hóa gán tay.</span></div>
      </div>
    </div></div></body></html>"""
    return html, w, h


def render_all():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    browser = find_browser()
    figs = [
        ("fig_v2_01_architecture.png", fig1_architecture()),
        ("fig_v2_02_ai_dual_path.png", fig2_ai_dual_path()),
        ("fig_v2_03_dataset_pipeline.png", fig3_dataset_pipeline()),
        ("fig_v2_04_dataset_stats.png", fig4_dataset_stats()),
        ("fig_v2_05_system_latency.png", fig5_system_latency()),
        ("fig_v2_06_geo_veracity.png", fig6_geo_veracity()),
        ("fig_v2_07_dotA_main_aste.png", fig7_dotA_main_aste()),
        ("fig_v2_08_hinh2_errors.png", fig8_hinh2_svg()),
        ("fig_v2_09_dotB_h1_h6.png", fig9_dotB_h1_h6()),
    ]
    with tempfile.TemporaryDirectory(prefix="se363_v2_figs_") as tmp:
        tmp_dir = Path(tmp)
        for fname, (html, w, h) in figs:
            hf = tmp_dir / f"{fname}.html"
            hf.write_text(html, encoding="utf-8")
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
                hf.as_uri(),
            ]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            if res.returncode != 0 or not png_path.exists():
                raise RuntimeError(f"Failed rendering {fname}: {res.stderr}")
            print(f"[OK] {png_path.name} ({png_path.stat().st_size:,} B)")


if __name__ == "__main__":
    render_all()
