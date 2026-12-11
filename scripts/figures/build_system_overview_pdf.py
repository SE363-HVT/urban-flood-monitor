#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/figures/build_system_overview_pdf.py
--------------------------------------------------------------------------------
Generates a publication-grade 2-page A4 Executive System Overview PDF for the
RadiNet urban flood monitoring project, summarizing the end-to-end 5-tier
architecture, verified completed engineering components, and the decoupled AI
(ASTE) integration slot pending Dataset v2 freeze and model training.

Output:
  documents/dataset_pipeline_v2/BAO_CAO_TONG_QUAN_HE_THONG_RADINET.pdf
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
OUT_PDF = (
    ROOT_DIR
    / "documents"
    / "dataset_pipeline_v2"
    / "BAO_CAO_TONG_QUAN_HE_THONG_RADINET.pdf"
)

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


def find_browser() -> str:
    for path in CHROME_CANDIDATES:
        if os.path.exists(path):
            return path
    for name in ("chrome", "msedge", "chromium"):
        found = shutil.which(name)
        if found:
            return found
    raise RuntimeError("No Chromium/Chrome/Edge browser found for headless PDF printing.")


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8" />
<title>Báo cáo Tổng quan Kiến trúc Hệ thống RadiNet</title>
<style>
  @page {
    size: A4 portrait;
    margin: 0;
  }

  * {
    box-sizing: border-box;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }

  html, body {
    margin: 0;
    padding: 0;
    background: #ffffff;
    color: #0f172a;
    font-family: "Segoe UI", "Calibri", Arial, sans-serif;
    font-size: 9pt;
    line-height: 1.4;
  }

  .page {
    width: 210mm;
    height: 297mm;
    padding: 13mm 14mm 16mm 14mm;
    position: relative;
    overflow: hidden;
    page-break-after: always;
    break-after: page;
    background: #ffffff;
  }
  .page:last-child {
    page-break-after: auto;
    break-after: auto;
  }

  /* Running Header (Page 2) */
  .running-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 16px;
    border-bottom: 1.2px solid #cbd5e1;
    padding-bottom: 5px;
    margin-bottom: 11px;
    font-size: 7.5pt;
    color: #475569;
  }
  .running-header .rh-left {
    font-weight: 700;
    color: #0f2942;
    letter-spacing: 0.25px;
    white-space: nowrap;
  }
  .running-header .rh-right {
    font-family: "Consolas", monospace;
    color: #64748b;
    white-space: nowrap;
  }

  /* Running Footer */
  .page-footer {
    position: absolute;
    left: 14mm;
    right: 14mm;
    bottom: 8.5mm;
    border-top: 1px solid #cbd5e1;
    padding-top: 5px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    font-size: 7.3pt;
    color: #64748b;
  }
  .page-footer .pf-page {
    font-weight: 700;
    color: #0f2942;
    white-space: nowrap;
  }

  /* Hero Banner */
  .hero {
    background: linear-gradient(135deg, #0b2239 0%, #153e63 100%);
    color: #ffffff;
    border-radius: 8px;
    padding: 14px 18px 13px 18px;
    margin-bottom: 10px;
    border-left: 5px solid #38bdf8;
  }
  .hero-kicker {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 7.3pt;
    font-weight: 700;
    letter-spacing: 0.8px;
    text-transform: uppercase;
    color: #7dd3fc;
    margin-bottom: 5px;
  }
  .hero h1 {
    margin: 0 0 5px 0;
    font-size: 13.8pt;
    line-height: 1.24;
    font-weight: 700;
    letter-spacing: -0.1px;
    color: #ffffff;
  }
  .hero-sub {
    margin: 0;
    font-size: 8.45pt;
    color: #e2e8f0;
    line-height: 1.38;
  }

  /* Metadata Grid */
  .meta-bar {
    display: grid;
    grid-template-columns: 1.15fr 1.15fr 1.25fr 1.25fr;
    gap: 7px;
    margin-bottom: 10px;
  }
  .meta-item {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 6px 8px;
  }
  .meta-label {
    font-size: 6.7pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.35px;
    color: #64748b;
    margin-bottom: 2px;
  }
  .meta-val {
    font-size: 8pt;
    font-weight: 600;
    color: #0f172a;
    line-height: 1.26;
  }

  /* KPI Strip */
  .kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
    margin-bottom: 11px;
  }
  .kpi-card {
    border-radius: 7px;
    padding: 8px 10px;
    border: 1px solid #dbeafe;
    background: #f8fafc;
    border-top: 3px solid #0f2942;
  }
  .kpi-card.emerald { border-top-color: #059669; background: #f0fdf4; border-color: #bbf7d0; }
  .kpi-card.blue    { border-top-color: #2563eb; background: #eff6ff; border-color: #bfdbfe; }
  .kpi-card.indigo  { border-top-color: #4f46e5; background: #eef2ff; border-color: #c7d2fe; }
  .kpi-card.amber   { border-top-color: #d97706; background: #fffbeb; border-color: #fde68a; }
  .kpi-num {
    font-size: 13.4pt;
    font-weight: 800;
    line-height: 1.12;
    margin-bottom: 2px;
  }
  .kpi-card.emerald .kpi-num { color: #047857; }
  .kpi-card.blue    .kpi-num { color: #1d4ed8; }
  .kpi-card.indigo  .kpi-num { color: #4338ca; }
  .kpi-card.amber   .kpi-num { color: #b45309; }
  .kpi-title {
    font-size: 7.7pt;
    font-weight: 700;
    color: #1e293b;
    margin-bottom: 2px;
  }
  .kpi-desc {
    font-size: 7.05pt;
    color: #475569;
    line-height: 1.28;
  }

  /* Section Headings */
  .sec-title {
    display: flex;
    align-items: center;
    gap: 7px;
    margin: 0 0 8px 0;
    padding-bottom: 4px;
    border-bottom: 1.6px solid #0f2942;
  }
  .sec-num {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 19px;
    height: 19px;
    border-radius: 4px;
    background: #0f2942;
    color: #ffffff;
    font-size: 8.3pt;
    font-weight: 700;
    flex-shrink: 0;
  }
  .sec-title h2 {
    margin: 0;
    font-size: 10pt;
    font-weight: 700;
    color: #0f2942;
    letter-spacing: -0.1px;
  }
  .sec-title .sec-tag {
    margin-left: auto;
    font-size: 7pt;
    font-weight: 600;
    color: #475569;
    background: #f1f5f9;
    border: 1px solid #e2e8f0;
    padding: 2px 8px;
    border-radius: 99px;
    white-space: nowrap;
    flex-shrink: 0;
  }

  /* Diagram Container */
  .diagram-box {
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    background: #fcfdff;
    padding: 8px 8px 7px 8px;
    margin-bottom: 5px;
  }
  .diagram-caption {
    font-size: 7.45pt;
    color: #475569;
    text-align: center;
    margin-top: 3px;
    font-style: italic;
  }

  /* Legend Strip */
  .legend-row {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 18px;
    font-size: 7.4pt;
    color: #334155;
    margin-top: 5px;
    padding-top: 5px;
    border-top: 1px dashed #e2e8f0;
  }
  .legend-item {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-weight: 600;
    white-space: nowrap;
  }
  .dot {
    width: 9px;
    height: 9px;
    border-radius: 2px;
    display: inline-block;
    flex-shrink: 0;
  }
  .dot-dashed {
    width: 11px;
    height: 9px;
    border-radius: 2px;
    border: 1.6px dashed #d97706;
    background: #fffbeb;
    display: inline-block;
    flex-shrink: 0;
  }

  /* Tables */
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 7.8pt;
    margin-bottom: 11px;
  }
  th {
    background: #0f2942;
    color: #ffffff;
    font-weight: 700;
    text-align: left;
    padding: 5.5px 7px;
    border: 1px solid #0f2942;
    line-height: 1.25;
  }
  td {
    padding: 5.5px 7px;
    border: 1px solid #cbd5e1;
    vertical-align: top;
    line-height: 1.35;
    color: #1e293b;
  }
  tr:nth-child(even) td {
    background: #f8fafc;
  }
  .tc { text-align: center; }

  .pill {
    display: inline-block;
    font-size: 6.7pt;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 99px;
    letter-spacing: 0.15px;
    white-space: nowrap;
  }
  .pill-done    { background: #dcfce7; color: #065f46; border: 1px solid #86efac; }
  .pill-active  { background: #fef3c7; color: #92400e; border: 1px solid #fcd34d; }
  .pill-pending { background: #fee2e2; color: #991b1b; border: 1px solid #fca5a5; }

  code {
    font-family: "Consolas", monospace;
    font-size: 7.3pt;
    background: #f1f5f9;
    color: #0f2942;
    padding: 0.5px 3.5px;
    border-radius: 3px;
  }

  /* Two-Column Cards */
  .two-col {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin-bottom: 12px;
  }
  .card {
    border: 1px solid #cbd5e1;
    border-radius: 7px;
    padding: 9px 11px;
    background: #ffffff;
  }
  .card.emerald-top { border-top: 3px solid #059669; background: #fbfefc; }
  .card.amber-top   { border-top: 3px solid #d97706; background: #fffdf7; }
  .card-title {
    font-size: 8.6pt;
    font-weight: 700;
    color: #0f2942;
    margin: 0 0 6px 0;
    padding-bottom: 4px;
    border-bottom: 1px solid #e2e8f0;
  }
  .card.emerald-top .card-title { color: #065f46; }
  .card.amber-top   .card-title { color: #92400e; }

  .card ul, .card ol {
    margin: 0;
    padding-left: 15px;
    font-size: 7.9pt;
    color: #334155;
  }
  .card li {
    margin-bottom: 4.5px;
    line-height: 1.38;
  }
  .card li:last-child { margin-bottom: 0; }

  /* Callout Box */
  .callout {
    border-radius: 7px;
    padding: 9px 12px;
    border: 1px solid #bae6fd;
    border-left: 4px solid #0284c7;
    background: #f0f9ff;
    font-size: 8pt;
    color: #0c4a6e;
    line-height: 1.42;
  }
  .callout-title {
    font-weight: 700;
    font-size: 8.4pt;
    margin-bottom: 3px;
    color: #0f2942;
  }
</style>
</head>
<body>

<!-- ==================== PAGE 1 ==================== -->
<div class="page">
  <div class="hero">
    <div class="hero-kicker">
      <span>BÁO CÁO TỔNG QUAN HỆ THỐNG NGHIÊN CỨU KHOA HỌC &bull; GỬI GIẢNG VIÊN HƯỚNG DẪN</span>
      <span>DỰ ÁN RADINET &bull; TP.HCM</span>
    </div>
    <h1>TỔNG QUAN KIẾN TRÚC HỆ THỐNG GIÁM SÁT NGẬP LỤT ĐÔ THỊ RADINET &amp; TIẾN ĐỘ TÍCH HỢP END-TO-END</h1>
    <p class="hero-sub">
      Trình bày bức tranh tổng thể pipeline 5 tầng vận hành thời gian thực cho khu vực TP.HCM — phân định rõ các phân hệ
      Dữ liệu lớn, Định vị bản đồ offline và Trực quan hóa đã hoàn thiện với khớp nối Mô hình AI (ASTE) đang chờ tích hợp
      sau khi hoàn tất chuẩn hóa bộ dữ liệu v2.
    </p>
  </div>

  <div class="meta-bar">
    <div class="meta-item">
      <div class="meta-label">Mục tiêu Hệ thống</div>
      <div class="meta-val">Giám sát &amp; cảnh báo ngập đô thị thời gian thực (Big Data + ASTE)</div>
    </div>
    <div class="meta-item">
      <div class="meta-label">Phạm vi Địa lý</div>
      <div class="meta-val">TP.HCM mở rộng (168 phường/xã mới &bull; 122 điểm ngập CSGT)</div>
    </div>
    <div class="meta-item">
      <div class="meta-label">Nền tảng Công nghệ</div>
      <div class="meta-val">Kafka KRaft &bull; PySpark &bull; Delta Lake &bull; SQLite OSM &bull; Redis</div>
    </div>
    <div class="meta-item">
      <div class="meta-label">Trạng thái Tổng thể</div>
      <div class="meta-val">Hạ tầng cốt lõi <strong>Đã xong</strong> &bull; Chờ khóa Data v2 &rarr; Gắn AI</div>
    </div>
  </div>

  <div class="kpi-grid">
    <div class="kpi-card emerald">
      <div class="kpi-num">4 / 5 tầng</div>
      <div class="kpi-title">Hạ tầng đã chạy thật</div>
      <div class="kpi-desc">Thu thập, Kafka–Spark, Delta Lake, Định vị OSM, Redis &amp; Dashboard đều đã kiểm thử xanh (70/70 tests).</div>
    </div>
    <div class="kpi-card blue">
      <div class="kpi-num">1,230 / 0</div>
      <div class="kpi-title">Tải thử / Bản ghi trùng</div>
      <div class="kpi-desc">Chịu tải 10 ev/s + burst 30; 0 trùng lặp qua Delta ACID MERGE; crash-replay &amp; failover Redis PASS.</div>
    </div>
    <div class="kpi-card indigo">
      <div class="kpi-num">2.77 / 18.6 ms</div>
      <div class="kpi-title">API Map / Định vị OSM</div>
      <div class="kpi-desc">Bản đồ đọc từ Redis cache 2.77 ms; định vị offline trên 88,012 đoạn đường OSM chỉ mất 18.63 ms.</div>
    </div>
    <div class="kpi-card amber">
      <div class="kpi-num">1 khớp nối</div>
      <div class="kpi-title">Dịch vụ AI ASTE (:8001)</div>
      <div class="kpi-desc">Thiết kế tách rời (plug-and-play); chờ chốt Dataset v2 &rarr; huấn luyện &amp; gắn mô hình tốt nhất.</div>
    </div>
  </div>

  <div class="sec-title">
    <span class="sec-num">1</span>
    <h2>Kiến trúc Tổng quan 5 Tầng &amp; Khớp nối Mô hình AI (End-to-End Pipeline)</h2>
    <span class="sec-tag">Tách biệt Hạ tầng Hệ thống &harr; Mô hình AI</span>
  </div>

  <div class="diagram-box">
    <svg viewBox="0 0 700 432" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Calibri, Arial, sans-serif">
      <defs>
        <marker id="arr-dark" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
          <path d="M 0 1 L 10 5 L 0 9 z" fill="#334155"/>
        </marker>
        <marker id="arr-emerald" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
          <path d="M 0 1 L 10 5 L 0 9 z" fill="#059669"/>
        </marker>
        <marker id="arr-amber" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
          <path d="M 0 1 L 10 5 L 0 9 z" fill="#d97706"/>
        </marker>
        <filter id="sh" x="-2%" y="-4%" width="104%" height="114%">
          <feDropShadow dx="0" dy="1.2" stdDeviation="1.4" flood-color="#0f172a" flood-opacity="0.07"/>
        </filter>
      </defs>

      <!-- Background Framing Labels -->
      <text x="12" y="13" font-size="8.2" font-weight="700" fill="#0f2942" letter-spacing="0.4">LUỒNG XỬ LÝ THỜI GIAN THỰC (REAL-TIME PIPELINE)</text>
      <text x="515" y="13" font-size="8.2" font-weight="700" fill="#0f2942" letter-spacing="0.4">LƯU TRỮ &amp; DỰ PHÒNG</text>

      <!-- ========== TIER 1: INGESTION ========== -->
      <rect x="10" y="20" width="680" height="62" rx="7" fill="#f0fdf4" stroke="#059669" stroke-width="1.5" filter="url(#sh)"/>
      <rect x="10" y="20" width="60" height="62" rx="7" fill="#059669"/>
      <rect x="62" y="20" width="8" height="62" fill="#059669"/>
      <text x="40" y="45" text-anchor="middle" font-size="7.5" font-weight="700" fill="#d1fae5">TẦNG 1</text>
      <text x="40" y="61" text-anchor="middle" font-size="9.5" font-weight="800" fill="#ffffff">THU THẬP</text>

      <text x="82" y="38" font-size="9.6" font-weight="700" fill="#064e3b">Thu thập Đa nguồn Thời gian thực &amp; Chế độ Mô phỏng Lịch sử</text>
      <rect x="596" y="27" width="84" height="16" rx="8" fill="#059669"/>
      <text x="638" y="38" text-anchor="middle" font-size="7.1" font-weight="700" fill="#ffffff">ĐÃ HOÀN THIỆN</text>

      <!-- Source chips -->
      <rect x="82" y="47" width="84" height="24" rx="4" fill="#ffffff" stroke="#86efac" stroke-width="1"/>
      <text x="124" y="62" text-anchor="middle" font-size="7.6" font-weight="600" fill="#1e293b">Cổng 1022 / VOV</text>

      <rect x="172" y="47" width="106" height="24" rx="4" fill="#ffffff" stroke="#86efac" stroke-width="1"/>
      <text x="225" y="62" text-anchor="middle" font-size="7.6" font-weight="600" fill="#1e293b">Báo chí RSS &amp; YouTube</text>

      <rect x="284" y="47" width="112" height="24" rx="4" fill="#ffffff" stroke="#86efac" stroke-width="1"/>
      <text x="340" y="62" text-anchor="middle" font-size="7.6" font-weight="600" fill="#1e293b">Mạng XH / Mô phỏng</text>

      <line x1="396" y1="59" x2="416" y2="59" stroke="#059669" stroke-width="1.5" marker-end="url(#arr-emerald)"/>

      <rect x="420" y="47" width="260" height="24" rx="4" fill="#ecfdf5" stroke="#34d399" stroke-width="1"/>
      <text x="550" y="62" text-anchor="middle" font-size="7.6" font-weight="700" fill="#065f46">Crawler 16 luồng + Chuẩn hóa Schema + Spool cục bộ</text>

      <!-- Arrow 1 -> 2 -->
      <line x1="255" y1="82" x2="255" y2="99" stroke="#334155" stroke-width="1.8" marker-end="url(#arr-dark)"/>

      <!-- ========== TIER 2: STREAMING + LAKEHOUSE ========== -->
      <rect x="10" y="102" width="480" height="68" rx="7" fill="#f0fdf4" stroke="#059669" stroke-width="1.5" filter="url(#sh)"/>
      <rect x="10" y="102" width="60" height="68" rx="7" fill="#059669"/>
      <rect x="62" y="102" width="8" height="68" fill="#059669"/>
      <text x="40" y="130" text-anchor="middle" font-size="7.5" font-weight="700" fill="#d1fae5">TẦNG 2</text>
      <text x="40" y="146" text-anchor="middle" font-size="9.2" font-weight="800" fill="#ffffff">LUỒNG</text>

      <text x="82" y="120" font-size="9.6" font-weight="700" fill="#064e3b">Apache Kafka (KRaft) &rarr; PySpark Structured Streaming</text>
      <rect x="398" y="109" width="84" height="16" rx="8" fill="#059669"/>
      <text x="440" y="120" text-anchor="middle" font-size="7.1" font-weight="700" fill="#ffffff">ĐÃ HOÀN THIỆN</text>

      <text x="82" y="137" font-size="7.8" fill="#1e293b">&bull; Broker 3 phân vùng (social.live.raw, social.sim.raw) + Hàng đợi lỗi DLQ.</text>
      <text x="82" y="152" font-size="7.8" fill="#1e293b">&bull; Xử lý theo lô có checkpoint, Watermark 24 giờ, khóa chống trùng lặp nội dung.</text>

      <!-- Lakehouse Side Box -->
      <line x1="490" y1="136" x2="508" y2="136" stroke="#059669" stroke-width="1.8" marker-end="url(#arr-emerald)"/>
      <rect x="512" y="102" width="178" height="68" rx="7" fill="#eff6ff" stroke="#2563eb" stroke-width="1.4" filter="url(#sh)"/>
      <text x="522" y="119" font-size="8.6" font-weight="700" fill="#1e3a8a">Delta Lake Lakehouse</text>
      <rect x="636" y="108" width="46" height="14" rx="7" fill="#2563eb"/>
      <text x="659" y="118" text-anchor="middle" font-size="6.7" font-weight="700" fill="#ffffff">XONG</text>
      <text x="522" y="135" font-size="7.4" fill="#1e293b">&bull; ACID MERGE chống trùng</text>
      <text x="522" y="148" font-size="7.4" fill="#1e293b">&bull; Thống kê theo giờ (24h)</text>
      <text x="522" y="161" font-size="7.4" fill="#1e293b">&bull; Nén Snappy Parquet</text>

      <!-- Arrow 2 -> 3 -->
      <line x1="255" y1="170" x2="255" y2="188" stroke="#d97706" stroke-width="1.8" stroke-dasharray="4,2" marker-end="url(#arr-amber)"/>

      <!-- ========== TIER 3: AI ASTE PLUG-IN SLOT (PENDING) ========== -->
      <rect x="10" y="191" width="480" height="76" rx="7" fill="#fffbeb" stroke="#d97706" stroke-width="2" stroke-dasharray="6,3" filter="url(#sh)"/>
      <rect x="10" y="191" width="60" height="76" rx="7" fill="#d97706"/>
      <rect x="62" y="191" width="8" height="76" fill="#d97706"/>
      <text x="40" y="223" text-anchor="middle" font-size="7.5" font-weight="700" fill="#fef3c7">TẦNG 3</text>
      <text x="40" y="240" text-anchor="middle" font-size="9.5" font-weight="800" fill="#ffffff">AI ASTE</text>

      <text x="82" y="209" font-size="9.6" font-weight="700" fill="#92400e">Khối AI Trích xuất Ngữ nghĩa ASTE (Microservice :8001)</text>
      <rect x="372" y="198" width="110" height="16" rx="8" fill="#d97706"/>
      <text x="427" y="209" text-anchor="middle" font-size="7.1" font-weight="700" fill="#ffffff">CHỜ GẮN MODEL v2</text>

      <text x="82" y="226" font-size="7.8" fill="#1e293b">&bull; Đầu vào: văn bản tin ngập &rarr; Đầu ra: bộ ba (Địa điểm &ndash; Mức độ ngập &ndash; Cực tính).</text>
      <text x="82" y="241" font-size="7.8" fill="#1e293b">&bull; Đã tách rời hoàn toàn khỏi Spark (bật qua cờ --enable-ai); hiện dùng bộ dự phòng.</text>
      <text x="82" y="256" font-size="7.8" font-weight="600" fill="#b45309">&bull; Việc đang làm: Khóa Dataset v2 &rarr; Huấn luyện đa mô hình &rarr; Cắm bản tốt nhất vào đây.</text>

      <!-- Side Callout for Dataset + AI Track -->
      <line x1="512" y1="229" x2="494" y2="229" stroke="#d97706" stroke-width="1.8" stroke-dasharray="4,2" marker-end="url(#arr-amber)"/>
      <rect x="512" y="191" width="178" height="76" rx="7" fill="#fefce8" stroke="#ca8a04" stroke-width="1.4" filter="url(#sh)"/>
      <text x="522" y="208" font-size="8.4" font-weight="700" fill="#854d0e">Nhánh Dữ liệu &amp; Model</text>
      <text x="522" y="223" font-size="7.35" fill="#1e293b">1. Chuẩn hóa 12.7k câu (v2.1)</text>
      <text x="522" y="236" font-size="7.35" fill="#1e293b">2. Pilot IAA 4 vòng + QC &lt; 5%</text>
      <text x="522" y="249" font-size="7.35" fill="#1e293b">3. Train PhoBERT / BARTpho /</text>
      <text x="522" y="261" font-size="7.35" fill="#1e293b">    XLM-R/V / mT5</text>

      <!-- Arrow 3 -> 4 -->
      <line x1="255" y1="267" x2="255" y2="285" stroke="#334155" stroke-width="1.8" marker-end="url(#arr-dark)"/>

      <!-- ========== TIER 4: GEO & VERIFICATION ========== -->
      <rect x="10" y="288" width="680" height="62" rx="7" fill="#f0fdf4" stroke="#059669" stroke-width="1.5" filter="url(#sh)"/>
      <rect x="10" y="288" width="60" height="62" rx="7" fill="#059669"/>
      <rect x="62" y="288" width="8" height="62" fill="#059669"/>
      <text x="40" y="313" text-anchor="middle" font-size="7.5" font-weight="700" fill="#d1fae5">TẦNG 4</text>
      <text x="40" y="329" text-anchor="middle" font-size="9.2" font-weight="800" fill="#ffffff">ĐỊNH VỊ</text>

      <text x="82" y="306" font-size="9.6" font-weight="700" fill="#064e3b">Định vị Bản đồ Offline &amp; Xác thực Không gian &ndash; Thời gian</text>
      <rect x="596" y="295" width="84" height="16" rx="8" fill="#059669"/>
      <text x="638" y="306" text-anchor="middle" font-size="7.1" font-weight="700" fill="#ffffff">ĐÃ HOÀN THIỆN</text>

      <rect x="82" y="315" width="212" height="26" rx="4" fill="#ffffff" stroke="#86efac" stroke-width="1"/>
      <text x="188" y="331" text-anchor="middle" font-size="7.55" font-weight="600" fill="#1e293b">CSDL Đường bộ OSM Offline (88,012 đoạn)</text>

      <rect x="301" y="315" width="186" height="26" rx="4" fill="#ffffff" stroke="#86efac" stroke-width="1"/>
      <text x="394" y="331" text-anchor="middle" font-size="7.55" font-weight="600" fill="#1e293b">168 Phường/Xã mới &amp; 122 Điểm CSGT</text>

      <rect x="494" y="315" width="186" height="26" rx="4" fill="#ffffff" stroke="#86efac" stroke-width="1"/>
      <text x="587" y="331" text-anchor="middle" font-size="7.55" font-weight="600" fill="#1e293b">Gom cụm 400m/45p + Mưa Open-Meteo</text>

      <!-- Arrow 4 -> 5 -->
      <line x1="255" y1="350" x2="255" y2="368" stroke="#334155" stroke-width="1.8" marker-end="url(#arr-dark)"/>

      <!-- ========== TIER 5: SERVING & DASHBOARD ========== -->
      <rect x="10" y="371" width="480" height="54" rx="7" fill="#f0fdf4" stroke="#059669" stroke-width="1.5" filter="url(#sh)"/>
      <rect x="10" y="371" width="60" height="54" rx="7" fill="#059669"/>
      <rect x="62" y="371" width="8" height="54" fill="#059669"/>
      <text x="40" y="393" text-anchor="middle" font-size="7.5" font-weight="700" fill="#d1fae5">TẦNG 5</text>
      <text x="40" y="409" text-anchor="middle" font-size="9.1" font-weight="800" fill="#ffffff">HIỂN THỊ</text>

      <text x="82" y="389" font-size="9.5" font-weight="700" fill="#064e3b">Redis 7.2 (Kho Nóng) &rarr; Web Dashboard Bản đồ nhiệt (:8050)</text>
      <rect x="398" y="378" width="84" height="16" rx="8" fill="#059669"/>
      <text x="440" y="389" text-anchor="middle" font-size="7.1" font-weight="700" fill="#ffffff">ĐÃ HOÀN THIỆN</text>
      <text x="82" y="407" font-size="7.8" fill="#1e293b">&bull; Chỉ mục GEO + TTL 24h; API đọc nhanh (2.77 ms) &amp; Bản đồ tương tác Leaflet.</text>

      <!-- Failover Box -->
      <line x1="490" y1="398" x2="508" y2="398" stroke="#334155" stroke-width="1.6" stroke-dasharray="3,2" marker-end="url(#arr-dark)"/>
      <rect x="512" y="371" width="178" height="54" rx="7" fill="#f8fafc" stroke="#64748b" stroke-width="1.3" filter="url(#sh)"/>
      <text x="522" y="389" font-size="8.3" font-weight="700" fill="#0f2942">Dự phòng Sự cố (Failover)</text>
      <text x="522" y="404" font-size="7.35" fill="#334155">&bull; Tự chuyển JSON cục bộ</text>
      <text x="522" y="417" font-size="7.35" fill="#334155">  (98.65 ms) khi mất Redis</text>
    </svg>

    <div class="legend-row">
      <span class="legend-item"><span class="dot" style="background:#059669;"></span>Phân hệ đã hoàn thiện &amp; kiểm thử</span>
      <span class="legend-item"><span class="dot" style="background:#2563eb;"></span>Kho lưu trữ Lakehouse đã hoàn thiện</span>
      <span class="legend-item"><span class="dot-dashed"></span>Khớp nối AI chờ Dataset v2 &amp; Model</span>
    </div>
  </div>
  <div class="diagram-caption">
    Hình 1. Kiến trúc tổng thể 5 tầng của hệ thống RadiNet: 4 tầng hạ tầng kỹ thuật đã vận hành khép kín, tách rời khớp nối AI (:8001) để tích hợp mô hình ASTE sau khi chuẩn hóa dữ liệu.
  </div>

  <div class="page-footer">
    <span>Dự án RadiNet &mdash; Hệ thống Giám sát Ngập lụt Đô thị TP.HCM</span>
    <span>Repo: SE363-HVT/urban-flood-monitor</span>
    <span class="pf-page">Trang 1 / 2</span>
  </div>
</div>

<!-- ==================== PAGE 2 ==================== -->
<div class="page">
  <div class="running-header">
    <span class="rh-left">BÁO CÁO TỔNG QUAN KIẾN TRÚC HỆ THỐNG RADINET (TP.HCM)</span>
    <span class="rh-right">Mục 2&ndash;3: Hiện trạng Kiểm chứng &amp; Lộ trình Khép kín</span>
  </div>

  <div class="sec-title">
    <span class="sec-num">2</span>
    <h2>Hiện trạng Các Phân hệ: Đã Hoàn thành vs. Hạng mục Chưa Hoàn thành</h2>
    <span class="sec-tag">Đo kiểm thực tế trên Docker Stack</span>
  </div>

  <table>
    <thead>
      <tr>
        <th style="width:23%;">Phân hệ / Khối chức năng</th>
        <th style="width:14%;" class="tc">Trạng thái</th>
        <th style="width:63%;">Kết quả Đã kiểm chứng / Hạng mục Còn lại cần thực hiện</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>1. Thu thập Đa nguồn</strong><br/><code>pipeline/live_free_crawler.py</code></td>
        <td class="tc"><span class="pill pill-done">Đã hoàn thành</span></td>
        <td>Chạy đồng thời <strong>16 luồng</strong> từ Cổng 1022, VOV, YouTube, Báo chí RSS; hỗ trợ chế độ <strong>Mô phỏng lịch sử</strong> để trình diễn offline; có cơ chế ngắt mạch lỗi và lưu đệm cục bộ khi Kafka gián đoạn.</td>
      </tr>
      <tr>
        <td><strong>2. Luồng &amp; Hồ Dữ liệu</strong><br/><code>Kafka + PySpark + Delta Lake</code></td>
        <td class="tc"><span class="pill pill-done">Đã hoàn thành</span></td>
        <td>Kiểm thử tải <strong>1,230 sự kiện</strong> (10 ev/s + burst 30) vào bảng ~10K dòng: <strong>0 trùng lặp</strong>, xử lý lô trung vị <strong>10.87 giây</strong>. Kiểm thử sập giữa chừng &amp; phát lại (Crash-Replay) đạt <strong>PASS</strong> toàn diện.</td>
      </tr>
      <tr>
        <td><strong>3. Định vị &amp; Xác thực</strong><br/><code>SQLite OSM + Open-Meteo</code></td>
        <td class="tc"><span class="pill pill-done">Đã hoàn thành</span></td>
        <td>CSDL đường bộ OSM nội bộ (<strong>88,012 đoạn đường</strong>, 168 phường/xã sau sắp xếp, 122 điểm ngập CSGT) tra cứu offline <strong>18.63 ms</strong>, không phụ thuộc API ngoài; gom cụm <strong>400 m / 45 phút</strong> + đối chiếu mưa; đạt <strong>16/16</strong> mẫu kiểm định khớp tâm đường và tự hạ cấp về phường/TP khi thiếu ngữ cảnh.</td>
      </tr>
      <tr>
        <td><strong>4. Kho nóng &amp; Bản đồ</strong><br/><code>Redis 7.2 + Leaflet (:8050)</code></td>
        <td class="tc"><span class="pill pill-done">Đã hoàn thành</span></td>
        <td>API bản đồ phản hồi <strong>2.77 ms</strong> (cache) / <strong>7.25 ms</strong> (Redis); khi tắt Redis tự động chuyển sang file JSON cục bộ trong <strong>98.65 ms</strong> và tự khôi phục. Bộ kiểm thử tự động nền tảng đạt <strong>70/70 PASS</strong>.</td>
      </tr>
      <tr>
        <td><strong>5. Bộ Dữ liệu ASTE v2</strong><br/><code>12,749 câu (6,880 thật)</code></td>
        <td class="tc"><span class="pill pill-active">Đang chuẩn hóa</span></td>
        <td>Đã xong kiểm toán nền Stage-0 (độ lệch <code>2.50% &le; 10%</code>, sạch 5,457 hashtag, <strong>0 rò rỉ</strong> train&harr;test). <strong>Chưa xong:</strong> chạy 4 vòng Pilot IAA (350 mẫu), rà Anti-Greedy 1,432 câu và kiểm định chéo Expert QC &lt; 5% <em>(trình bày chi tiết tại Báo cáo Quy trình Gán nhãn gửi kèm)</em>.</td>
      </tr>
      <tr>
        <td><strong>6. Model AI &amp; Gắn vào :8001</strong><br/><code>AI/ + ai_microservice.py</code></td>
        <td class="tc"><span class="pill pill-pending">Chưa hoàn thành</span></td>
        <td>Đã xây sẵn khung huấn luyện &amp; đánh giá nháp v1 trên 9 mô hình (<code>PhoBERT</code>, <code>BARTpho</code>, <code>XLM-R/V</code>, <code>mT5</code>, LLM 0-shot). <strong>Chưa xong (phụ thuộc Mục 5):</strong> huấn luyện chính thức trên Dataset v2 sạch, phân tích lỗi &rarr; làm giàu dữ liệu &rarr; đối chứng bỏ mẫu gán tay, rồi đóng gói mô hình tốt nhất cắm vào dịch vụ <code>:8001</code>.</td>
      </tr>
    </tbody>
  </table>

  <div class="two-col">
    <div class="card emerald-top">
      <div class="card-title">Lợi thế Thiết kế Tách rời (Plug-and-Play)</div>
      <ul>
        <li><strong>Kiểm chứng hạ tầng độc lập trước:</strong> Toàn bộ luồng thu thập, xử lý song song, chống trùng lặp, định vị bản đồ và giao diện đều đã chạy thật ổn định mà không bị tắc nghẽn trong lúc làm sạch dữ liệu AI.</li>
        <li><strong>Giao tiếp chuẩn hóa:</strong> Dịch vụ AI chạy tách ở cổng <code>:8001</code> (bật/tắt bằng tham số <code>--enable-ai</code>), trả về đúng cấu trúc bộ ba <code>(aspect, opinion, polarity)</code> nên khi có checkpoint mô hình v2 chỉ cần cắm thay thế, không phải viết lại luồng Spark hay Dashboard.</li>
        <li><strong>Trình diễn được ngay:</strong> Hệ thống có sẵn chế độ <em>Simulation</em> phát lại các đợt ngập lịch sử TP.HCM để kiểm tra trực quan trên bản đồ bất cứ lúc nào.</li>
      </ul>
    </div>

    <div class="card amber-top">
      <div class="card-title">3 Việc Chưa Hoàn thành &amp; Thứ tự Phụ thuộc</div>
      <ol>
        <li><strong>Khóa Bộ Dữ liệu Chuẩn v2 (Đang làm):</strong> Hoàn tất 4 vòng đo đồng thuận IAA (350 mẫu), chuẩn hóa ranh giới Opinion trên 1,432 câu thật và đạt ngưỡng hậu kiểm chuyên gia &lt; 5%.</li>
        <li><strong>Huấn luyện &amp; Thực nghiệm Mô hình ASTE (Chờ Bước 1):</strong> Huấn luyện dàn mô hình nền trên Dataset v2 theo trình tự: Phân tích lỗi nền &rarr; Làm giàu bảo toàn span &rarr; Phân tích lỗi đối chứng &rarr; Thực nghiệm bỏ mẫu gán tay vs. LLM.</li>
        <li><strong>Tích hợp AI vào Hệ thống &amp; Đo End-to-End (Chờ Bước 2):</strong> Triển khai mô hình đạt F1 cao nhất lên microservice <code>:8001</code>, đo độ trễ suy luận thực tế trên luồng Kafka&ndash;Spark và kiểm định chất lượng cảnh báo cuối trên bản đồ.</li>
      </ol>
    </div>
  </div>

  <div class="sec-title">
    <span class="sec-num">3</span>
    <h2>Lộ trình 3 Chặng Khép kín Hệ thống (Kết nối Mảng Dữ liệu/AI &rarr; System)</h2>
    <span class="sec-tag">Định hướng triển khai tiếp theo</span>
  </div>

  <div class="diagram-box" style="margin-bottom: 10px;">
    <svg viewBox="0 0 700 120" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Calibri, Arial, sans-serif">
      <defs>
        <marker id="arr-road" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
          <path d="M 0 1 L 10 5 L 0 9 z" fill="#0f2942"/>
        </marker>
      </defs>

      <!-- Stage 1 -->
      <rect x="8" y="10" width="210" height="100" rx="7" fill="#fffbeb" stroke="#d97706" stroke-width="1.8"/>
      <rect x="8" y="10" width="210" height="24" rx="7" fill="#d97706"/>
      <rect x="8" y="26" width="210" height="8" fill="#d97706"/>
      <text x="113" y="26" text-anchor="middle" font-size="8.4" font-weight="700" fill="#ffffff">CHẶNG 1 (ĐANG THỰC HIỆN)</text>
      <text x="18" y="50" font-size="8.7" font-weight="700" fill="#92400e">Khóa Dataset RadiNet v2</text>
      <text x="18" y="66" font-size="7.6" fill="#334155">&bull; Chạy 4 vòng Pilot IAA (350 mẫu)</text>
      <text x="18" y="80" font-size="7.6" fill="#334155">&bull; Rà Anti-Greedy 1,432 câu thật</text>
      <text x="18" y="94" font-size="7.6" fill="#334155">&bull; Expert QC &lt; 5% &rarr; Master v2</text>

      <!-- Arrow 1 -> 2 -->
      <line x1="218" y1="60" x2="241" y2="60" stroke="#0f2942" stroke-width="2" marker-end="url(#arr-road)"/>

      <!-- Stage 2 -->
      <rect x="245" y="10" width="210" height="100" rx="7" fill="#eef2ff" stroke="#4f46e5" stroke-width="1.6"/>
      <rect x="245" y="10" width="210" height="24" rx="7" fill="#4f46e5"/>
      <rect x="245" y="26" width="210" height="8" fill="#4f46e5"/>
      <text x="350" y="26" text-anchor="middle" font-size="8.4" font-weight="700" fill="#ffffff">CHẶNG 2 (KẾ TIẾP)</text>
      <text x="255" y="50" font-size="8.7" font-weight="700" fill="#3730a3">Huấn luyện &amp; Đánh giá AI</text>
      <text x="255" y="66" font-size="7.6" fill="#334155">&bull; Train nền &amp; Phân tích lỗi E1&ndash;E6</text>
      <text x="255" y="80" font-size="7.6" fill="#334155">&bull; Làm giàu &rarr; Phân tích lỗi đối chứng</text>
      <text x="255" y="94" font-size="7.6" fill="#334155">&bull; Bỏ mẫu gán tay vs. LLM &amp; chọn bản tối ưu</text>

      <!-- Arrow 2 -> 3 -->
      <line x1="455" y1="60" x2="478" y2="60" stroke="#0f2942" stroke-width="2" marker-end="url(#arr-road)"/>

      <!-- Stage 3 -->
      <rect x="482" y="10" width="210" height="100" rx="7" fill="#f0fdf4" stroke="#059669" stroke-width="1.6"/>
      <rect x="482" y="10" width="210" height="24" rx="7" fill="#059669"/>
      <rect x="482" y="26" width="210" height="8" fill="#059669"/>
      <text x="587" y="26" text-anchor="middle" font-size="8.4" font-weight="700" fill="#ffffff">CHẶNG 3 (HOÀN THIỆN)</text>
      <text x="492" y="50" font-size="8.7" font-weight="700" fill="#065f46">Tích hợp &amp; Nghiệm thu</text>
      <text x="492" y="66" font-size="7.6" fill="#334155">&bull; Cắm mô hình v2 vào dịch vụ :8001</text>
      <text x="492" y="80" font-size="7.6" fill="#334155">&bull; Đo độ trễ &amp; độ chính xác End-to-End</text>
      <text x="492" y="94" font-size="7.6" fill="#334155">&bull; Hoàn thiện báo cáo &amp; bài báo khoa học</text>
    </svg>
  </div>

  <div class="callout">
    <div class="callout-title">Bộ Hồ sơ Báo cáo Đồng bộ (2 Tài liệu Gửi kèm)</div>
    Tài liệu này tóm lược <strong>kiến trúc và hiện trạng toàn hệ thống RadiNet</strong> để thuận tiện theo dõi tổng thể.
    Toàn bộ chi tiết phương pháp chuẩn hóa dữ liệu ở <strong>Chặng 1</strong> (kiểm toán nền Stage-0, thiết kế 4 vòng Pilot IAA,
    cẩm nang gán nhãn Anti-Greedy v2.1, đối chiếu 4 bài báo quốc tế và kế hoạch thực nghiệm Chặng 2) được trình bày đầy đủ trong
    tài liệu gửi kèm: <code>BAO_CAO_QUY_TRINH_GAN_NHAN_VA_CHUAN_HOA_DATASET_RADINET_V2.pdf</code>.
    Nhóm kính mong nhận được ý kiến góp ý của Thầy về tổng thể hệ thống và lộ trình 3 chặng nêu trên.
  </div>

  <div class="page-footer">
    <span>Dự án RadiNet &mdash; Báo cáo Tổng quan Kiến trúc Hệ thống</span>
    <span>Kèm theo: Báo cáo Quy trình Gán nhãn &amp; Chuẩn hóa Dataset v2.1</span>
    <span class="pf-page">Trang 2 / 2</span>
  </div>
</div>

</body>
</html>
"""


def build_pdf() -> None:
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    browser = find_browser()

    with tempfile.TemporaryDirectory(prefix="radinet_sys_pdf_") as tmpdir:
        html_path = Path(tmpdir) / "report.html"
        html_path.write_text(HTML_TEMPLATE, encoding="utf-8")

        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--run-all-compositor-stages-before-draw",
            "--virtual-time-budget=3000",
            "--no-pdf-header-footer",
            f"--print-to-pdf={str(OUT_PDF)}",
            html_path.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if res.returncode != 0 or not OUT_PDF.exists():
            raise RuntimeError(
                f"Headless browser failed (rc={res.returncode}):\nSTDOUT: {res.stdout}\nSTDERR: {res.stderr}"
            )

    print(f"[OK] Generated PDF: {OUT_PDF}")
    print(f"[OK] Size: {OUT_PDF.stat().st_size:,} bytes")


if __name__ == "__main__":
    build_pdf()
