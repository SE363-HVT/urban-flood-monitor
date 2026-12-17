#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/figures/build_system_overview_pdf.py
--------------------------------------------------------------------------------
Generates a publication-grade 2-page A4 monochrome academic report (black,
charcoal, gray, white — ACL/IEEE technical report style) for the RadiNet urban
flood monitoring project, summarizing the end-to-end 5-tier architecture,
verified completed engineering components, and the decoupled AI (ASTE)
integration slot pending Dataset v2 freeze and model training.

Output:
  documents/dataset_pipeline_v2/BAO_CAO_TONG_QUAN_HE_THONG_RADINET.pdf
"""

import os
import shutil
import subprocess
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
    color: #111827;
    font-family: "Segoe UI", "Calibri", Arial, sans-serif;
    font-size: 8.8pt;
    line-height: 1.4;
  }

  .page {
    width: 210mm;
    height: 297mm;
    padding: 12mm 14mm 15mm 14mm;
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
    border-bottom: 1px solid #9ca3af;
    padding-bottom: 4.5px;
    margin-bottom: 10px;
    font-size: 7.3pt;
    color: #4b5563;
  }
  .running-header .rh-left {
    font-weight: 700;
    color: #111827;
    letter-spacing: 0.2px;
    white-space: nowrap;
  }
  .running-header .rh-right {
    font-family: "Consolas", monospace;
    color: #6b7280;
    white-space: nowrap;
  }

  /* Running Footer */
  .page-footer {
    position: absolute;
    left: 14mm;
    right: 14mm;
    bottom: 8mm;
    border-top: 1px solid #d1d5db;
    padding-top: 4.5px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    font-size: 7.2pt;
    color: #6b7280;
  }
  .page-footer .pf-page {
    font-weight: 700;
    color: #111827;
    white-space: nowrap;
  }

  /* Academic Monochrome Header (Page 1) */
  .doc-header {
    border-top: 3px solid #111827;
    border-bottom: 1.5px solid #111827;
    padding: 11px 2px 11px 2px;
    margin-bottom: 11px;
    background: #ffffff;
  }
  .doc-kicker {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 7.2pt;
    font-weight: 700;
    letter-spacing: 0.75px;
    text-transform: uppercase;
    color: #4b5563;
    margin-bottom: 5px;
  }
  .doc-header h1 {
    margin: 0 0 6px 0;
    font-size: 13.8pt;
    line-height: 1.25;
    font-weight: 800;
    letter-spacing: -0.15px;
    color: #111827;
  }
  .doc-sub {
    margin: 0;
    font-size: 8.4pt;
    color: #374151;
    line-height: 1.4;
  }

  /* Metadata Bar */
  .meta-bar {
    display: grid;
    grid-template-columns: 1.15fr 1.15fr 1.25fr 1.25fr;
    gap: 8px;
    margin-bottom: 11px;
  }
  .meta-item {
    background: #f9fafb;
    border: 1px solid #d1d5db;
    border-radius: 4px;
    padding: 6px 8.5px;
  }
  .meta-label {
    font-size: 6.6pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.4px;
    color: #6b7280;
    margin-bottom: 2px;
  }
  .meta-val {
    font-size: 8pt;
    font-weight: 600;
    color: #111827;
    line-height: 1.28;
  }

  /* Scope / Verification Summary Box (Replaces colorful KPI cards) */
  .scope-box {
    border: 1px solid #d1d5db;
    border-left: 3px solid #111827;
    background: #f9fafb;
    border-radius: 4px;
    padding: 8px 11px;
    margin-bottom: 12px;
    font-size: 8.05pt;
    color: #1f2937;
    line-height: 1.44;
  }
  .scope-box strong { color: #111827; }

  /* Section Headings */
  .sec-title {
    display: flex;
    align-items: center;
    gap: 7px;
    margin: 0 0 7.5px 0;
    padding-bottom: 3.5px;
    border-bottom: 1.5px solid #111827;
  }
  .sec-num {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 18px;
    height: 18px;
    border-radius: 3px;
    background: #111827;
    color: #ffffff;
    font-size: 8pt;
    font-weight: 700;
    flex-shrink: 0;
  }
  .sec-title h2 {
    margin: 0;
    font-size: 9.75pt;
    font-weight: 700;
    color: #111827;
    letter-spacing: -0.1px;
  }
  .sec-title .sec-tag {
    margin-left: auto;
    font-size: 6.85pt;
    font-weight: 600;
    color: #374151;
    background: #f3f4f6;
    border: 1px solid #d1d5db;
    padding: 1.5px 7.5px;
    border-radius: 3px;
    white-space: nowrap;
    flex-shrink: 0;
  }

  /* Diagram Container */
  .diagram-box {
    border: 1px solid #d1d5db;
    border-radius: 5px;
    background: #ffffff;
    padding: 10px 9px 8px 9px;
    margin-bottom: 6px;
  }
  .diagram-caption {
    font-size: 7.5pt;
    color: #4b5563;
    text-align: center;
    margin-top: 4px;
    font-style: italic;
  }

  /* Legend Strip */
  .legend-row {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 20px;
    font-size: 7.35pt;
    color: #374151;
    margin-top: 6px;
    padding-top: 6px;
    border-top: 1px dashed #d1d5db;
  }
  .legend-item {
    display: inline-flex;
    align-items: center;
    gap: 5.5px;
    font-weight: 600;
    white-space: nowrap;
  }
  .sw {
    width: 11px;
    height: 9px;
    border-radius: 2px;
    display: inline-block;
    flex-shrink: 0;
  }
  .sw-done    { background: #1f2937; border: 1px solid #111827; }
  .sw-storage { background: #f3f4f6; border: 1.2px solid #4b5563; }
  .sw-pending { background: #f3f4f6; border: 1.5px dashed #111827; }

  /* Tables — Academic Monochrome */
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 7.75pt;
    margin-bottom: 11px;
  }
  th {
    background: #1f2937;
    color: #ffffff;
    font-weight: 700;
    text-align: left;
    padding: 5px 7px;
    border: 1px solid #1f2937;
    line-height: 1.25;
  }
  td {
    padding: 5px 7px;
    border: 1px solid #d1d5db;
    vertical-align: top;
    line-height: 1.35;
    color: #1f2937;
  }
  tr:nth-child(even) td {
    background: #f9fafb;
  }
  .tc { text-align: center; }

  .pill {
    display: inline-block;
    font-size: 6.55pt;
    font-weight: 700;
    padding: 1.8px 6.5px;
    border-radius: 3px;
    letter-spacing: 0.15px;
    white-space: nowrap;
  }
  .pill-done    { background: #111827; color: #ffffff; border: 1px solid #111827; }
  .pill-active  { background: #ffffff; color: #111827; border: 1.3px solid #111827; }
  .pill-pending { background: #f3f4f6; color: #374151; border: 1.2px dashed #6b7280; }

  code {
    font-family: "Consolas", monospace;
    font-size: 7.15pt;
    background: #f3f4f6;
    color: #111827;
    padding: 0.5px 3.2px;
    border-radius: 2px;
    border: 0.5px solid #e5e7eb;
  }

  /* Two-Column Cards (Monochrome) */
  .two-col {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin-bottom: 11px;
  }
  .card {
    border: 1px solid #d1d5db;
    border-radius: 4px;
    padding: 8.5px 10.5px;
    background: #ffffff;
  }
  .card.solid-top  { border-top: 2.8px solid #111827; background: #ffffff; }
  .card.dashed-top { border-top: 2.8px solid #4b5563; background: #f9fafb; }
  .card-title {
    font-size: 8.5pt;
    font-weight: 700;
    color: #111827;
    margin: 0 0 6px 0;
    padding-bottom: 4px;
    border-bottom: 1px solid #e5e7eb;
  }

  .card ul, .card ol {
    margin: 0;
    padding-left: 15px;
    font-size: 7.8pt;
    color: #374151;
  }
  .card li {
    margin-bottom: 4.5px;
    line-height: 1.37;
  }
  .card li:last-child { margin-bottom: 0; }

  /* Callout Box (Monochrome) */
  .callout {
    border-radius: 4px;
    padding: 8.5px 11px;
    border: 1px solid #d1d5db;
    border-left: 3px solid #111827;
    background: #f9fafb;
    font-size: 7.9pt;
    color: #1f2937;
    line-height: 1.4;
  }
  .callout-title {
    font-weight: 700;
    font-size: 8.25pt;
    margin-bottom: 3px;
    color: #111827;
  }
</style>
</head>
<body>

<!-- ==================== PAGE 1 ==================== -->
<div class="page">
  <div class="doc-header">
    <div class="doc-kicker">
      <span>BÁO CÁO TỔNG QUAN HỆ THỐNG NGHIÊN CỨU KHOA HỌC &bull; GỬI GIẢNG VIÊN HƯỚNG DẪN</span>
      <span>DỰ ÁN RADINET &bull; TP.HCM</span>
    </div>
    <h1>TỔNG QUAN KIẾN TRÚC HỆ THỐNG GIÁM SÁT NGẬP LỤT ĐÔ THỊ RADINET &amp; TIẾN ĐỘ TÍCH HỢP END-TO-END</h1>
    <p class="doc-sub">
      Trình bày bức tranh tổng thể pipeline 5 tầng vận hành thời gian thực cho khu vực TP.HCM &mdash; phân định rõ các phân hệ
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

  <div class="scope-box">
    <strong>Tóm tắt Kiểm chứng Hạ tầng:</strong> Hiện tại <strong>4/5 tầng kỹ thuật</strong> (Thu thập đa nguồn, luồng Kafka&ndash;Spark + Delta Lake, Định vị bản đồ OSM offline trên 88,012 đoạn đường, Kho nóng Redis &amp; Dashboard bản đồ) đã vận hành ổn định với <strong>70/70 bài kiểm thử tự động PASS</strong>, vượt qua kiểm thử chịu tải <strong>1,230 sự kiện / 0 trùng lặp</strong>, độ trễ API bản đồ <strong>2.77 ms</strong> và tra cứu định vị offline <strong>18.63 ms</strong>. Thành phần duy nhất chưa tích hợp bản chính thức là <strong>1 khớp nối Dịch vụ AI ASTE (:8001)</strong> được thiết kế tách rời (plug-and-play), đang chờ chốt Dataset v2 và huấn luyện mô hình tốt nhất.
  </div>

  <div class="sec-title">
    <span class="sec-num">1</span>
    <h2>Kiến trúc Tổng quan 5 Tầng &amp; Khớp nối Mô hình AI (End-to-End Pipeline)</h2>
    <span class="sec-tag">Tách biệt Hạ tầng Hệ thống &harr; Mô hình AI</span>
  </div>

  <div class="diagram-box">
    <svg viewBox="0 0 700 456" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Calibri, Arial, sans-serif">
      <defs>
        <marker id="arr-dark" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
          <path d="M 0 1 L 10 5 L 0 9 z" fill="#111827"/>
        </marker>
        <marker id="arr-gray" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
          <path d="M 0 1 L 10 5 L 0 9 z" fill="#4b5563"/>
        </marker>
      </defs>

      <!-- Background Framing Labels -->
      <text x="12" y="14" font-size="8.2" font-weight="700" fill="#111827" letter-spacing="0.4">LUỒNG XỬ LÝ THỜI GIAN THỰC (REAL-TIME PIPELINE)</text>
      <text x="515" y="14" font-size="8.2" font-weight="700" fill="#111827" letter-spacing="0.4">LƯU TRỮ &amp; DỰ PHÒNG</text>

      <!-- ========== TIER 1: INGESTION (DONE) ========== -->
      <rect x="10" y="22" width="680" height="66" rx="5" fill="#ffffff" stroke="#374151" stroke-width="1.3"/>
      <rect x="10" y="22" width="62" height="66" rx="5" fill="#1f2937"/>
      <rect x="64" y="22" width="8" height="66" fill="#1f2937"/>
      <text x="41" y="48" text-anchor="middle" font-size="7.5" font-weight="700" fill="#d1d5db">TẦNG 1</text>
      <text x="41" y="65" text-anchor="middle" font-size="9.4" font-weight="800" fill="#ffffff">THU THẬP</text>

      <text x="84" y="40" font-size="9.6" font-weight="700" fill="#111827">Thu thập Đa nguồn Thời gian thực &amp; Chế độ Mô phỏng Lịch sử</text>
      <rect x="596" y="29" width="84" height="16" rx="3" fill="#111827"/>
      <text x="638" y="40" text-anchor="middle" font-size="7" font-weight="700" fill="#ffffff">ĐÃ HOÀN THIỆN</text>

      <!-- Source chips -->
      <rect x="84" y="51" width="88" height="25" rx="3" fill="#f9fafb" stroke="#9ca3af" stroke-width="1"/>
      <text x="128" y="66.5" text-anchor="middle" font-size="7.6" font-weight="600" fill="#1f2937">Cổng 1022 / VOV</text>

      <rect x="178" y="51" width="108" height="25" rx="3" fill="#f9fafb" stroke="#9ca3af" stroke-width="1"/>
      <text x="232" y="66.5" text-anchor="middle" font-size="7.6" font-weight="600" fill="#1f2937">Báo chí RSS &amp; YouTube</text>

      <rect x="292" y="51" width="110" height="25" rx="3" fill="#f9fafb" stroke="#9ca3af" stroke-width="1"/>
      <text x="347" y="66.5" text-anchor="middle" font-size="7.6" font-weight="600" fill="#1f2937">Mạng XH / Mô phỏng</text>

      <line x1="402" y1="63.5" x2="420" y2="63.5" stroke="#111827" stroke-width="1.4" marker-end="url(#arr-dark)"/>

      <rect x="424" y="51" width="256" height="25" rx="3" fill="#f3f4f6" stroke="#4b5563" stroke-width="1"/>
      <text x="552" y="66.5" text-anchor="middle" font-size="7.6" font-weight="700" fill="#111827">Crawler 16 luồng + Chuẩn hóa Schema + Spool cục bộ</text>

      <!-- Arrow 1 -> 2 -->
      <line x1="255" y1="88" x2="255" y2="107" stroke="#111827" stroke-width="1.6" marker-end="url(#arr-dark)"/>

      <!-- ========== TIER 2: STREAMING + LAKEHOUSE (DONE) ========== -->
      <rect x="10" y="110" width="480" height="72" rx="5" fill="#ffffff" stroke="#374151" stroke-width="1.3"/>
      <rect x="10" y="110" width="62" height="72" rx="5" fill="#1f2937"/>
      <rect x="64" y="110" width="8" height="72" fill="#1f2937"/>
      <text x="41" y="140" text-anchor="middle" font-size="7.5" font-weight="700" fill="#d1d5db">TẦNG 2</text>
      <text x="41" y="157" text-anchor="middle" font-size="9.4" font-weight="800" fill="#ffffff">LUỒNG</text>

      <text x="84" y="129" font-size="9.6" font-weight="700" fill="#111827">Apache Kafka (KRaft) &rarr; PySpark Structured Streaming</text>
      <rect x="398" y="117" width="84" height="16" rx="3" fill="#111827"/>
      <text x="440" y="128" text-anchor="middle" font-size="7" font-weight="700" fill="#ffffff">ĐÃ HOÀN THIỆN</text>

      <text x="84" y="147" font-size="7.85" fill="#374151">&bull; Broker 3 phân vùng (social.live.raw, social.sim.raw) + Hàng đợi lỗi DLQ.</text>
      <text x="84" y="163" font-size="7.85" fill="#374151">&bull; Xử lý theo lô có checkpoint, Watermark 24 giờ, khóa chống trùng lặp nội dung.</text>

      <!-- Lakehouse Side Box -->
      <line x1="490" y1="146" x2="508" y2="146" stroke="#4b5563" stroke-width="1.5" marker-end="url(#arr-gray)"/>
      <rect x="512" y="110" width="178" height="72" rx="5" fill="#f9fafb" stroke="#4b5563" stroke-width="1.2"/>
      <text x="522" y="128" font-size="8.6" font-weight="700" fill="#111827">Delta Lake Lakehouse</text>
      <rect x="636" y="117" width="46" height="14" rx="3" fill="#374151"/>
      <text x="659" y="127" text-anchor="middle" font-size="6.7" font-weight="700" fill="#ffffff">XONG</text>
      <text x="522" y="145" font-size="7.45" fill="#374151">&bull; ACID MERGE chống trùng</text>
      <text x="522" y="159" font-size="7.45" fill="#374151">&bull; Thống kê theo giờ (24h)</text>
      <text x="522" y="173" font-size="7.45" fill="#374151">&bull; Nén Snappy Parquet</text>

      <!-- Arrow 2 -> 3 -->
      <line x1="255" y1="182" x2="255" y2="202" stroke="#111827" stroke-width="1.6" stroke-dasharray="4,2" marker-end="url(#arr-dark)"/>

      <!-- ========== TIER 3: AI ASTE PLUG-IN SLOT (PENDING) ========== -->
      <rect x="10" y="205" width="480" height="80" rx="5" fill="#f3f4f6" stroke="#111827" stroke-width="1.9" stroke-dasharray="6,3"/>
      <rect x="10" y="205" width="62" height="80" rx="5" fill="#374151"/>
      <rect x="64" y="205" width="8" height="80" fill="#374151"/>
      <text x="41" y="239" text-anchor="middle" font-size="7.5" font-weight="700" fill="#e5e7eb">TẦNG 3</text>
      <text x="41" y="256" text-anchor="middle" font-size="9.4" font-weight="800" fill="#ffffff">AI ASTE</text>

      <text x="84" y="224" font-size="9.6" font-weight="700" fill="#111827">Khối AI Trích xuất Ngữ nghĩa ASTE (Microservice :8001)</text>
      <rect x="372" y="212" width="110" height="16" rx="3" fill="#ffffff" stroke="#111827" stroke-width="1.2"/>
      <text x="427" y="223" text-anchor="middle" font-size="6.95" font-weight="700" fill="#111827">CHỜ GẮN MODEL v2</text>

      <text x="84" y="242" font-size="7.85" fill="#1f2937">&bull; Đầu vào: văn bản tin ngập &rarr; Đầu ra: bộ ba (Địa điểm &ndash; Mức độ ngập &ndash; Cực tính).</text>
      <text x="84" y="257" font-size="7.85" fill="#1f2937">&bull; Đã tách rời hoàn toàn khỏi Spark (bật qua cờ --enable-ai); hiện dùng bộ dự phòng.</text>
      <text x="84" y="273" font-size="7.85" font-weight="700" fill="#111827">&bull; Việc đang làm: Khóa Dataset v2 &rarr; Huấn luyện đa mô hình &rarr; Cắm bản tốt nhất vào đây.</text>

      <!-- Side Callout for Dataset + AI Track -->
      <line x1="512" y1="245" x2="494" y2="245" stroke="#111827" stroke-width="1.5" stroke-dasharray="4,2" marker-end="url(#arr-dark)"/>
      <rect x="512" y="205" width="178" height="80" rx="5" fill="#fafafa" stroke="#4b5563" stroke-width="1.2" stroke-dasharray="5,3"/>
      <text x="522" y="223" font-size="8.45" font-weight="700" fill="#111827">Nhánh Dữ liệu &amp; Model</text>
      <text x="522" y="239" font-size="7.4" fill="#374151">1. Chuẩn hóa 12.7k câu (v2.1)</text>
      <text x="522" y="252" font-size="7.4" fill="#374151">2. Pilot IAA 4 vòng + QC &lt; 5%</text>
      <text x="522" y="265" font-size="7.4" fill="#374151">3. Train PhoBERT / BARTpho /</text>
      <text x="522" y="277" font-size="7.4" fill="#374151">    XLM-R/V / mT5</text>

      <!-- Arrow 3 -> 4 -->
      <line x1="255" y1="285" x2="255" y2="305" stroke="#111827" stroke-width="1.6" marker-end="url(#arr-dark)"/>

      <!-- ========== TIER 4: GEO & VERIFICATION (DONE) ========== -->
      <rect x="10" y="308" width="680" height="66" rx="5" fill="#ffffff" stroke="#374151" stroke-width="1.3"/>
      <rect x="10" y="308" width="62" height="66" rx="5" fill="#1f2937"/>
      <rect x="64" y="308" width="8" height="66" fill="#1f2937"/>
      <text x="41" y="335" text-anchor="middle" font-size="7.5" font-weight="700" fill="#d1d5db">TẦNG 4</text>
      <text x="41" y="352" text-anchor="middle" font-size="9.4" font-weight="800" fill="#ffffff">ĐỊNH VỊ</text>

      <text x="84" y="327" font-size="9.6" font-weight="700" fill="#111827">Định vị Bản đồ Offline &amp; Xác thực Không gian &ndash; Thời gian</text>
      <rect x="596" y="315" width="84" height="16" rx="3" fill="#111827"/>
      <text x="638" y="326" text-anchor="middle" font-size="7" font-weight="700" fill="#ffffff">ĐÃ HOÀN THIỆN</text>

      <rect x="84" y="337" width="210" height="26" rx="3" fill="#f9fafb" stroke="#9ca3af" stroke-width="1"/>
      <text x="189" y="353" text-anchor="middle" font-size="7.55" font-weight="600" fill="#1f2937">CSDL Đường bộ OSM Offline (88,012 đoạn)</text>

      <rect x="301" y="337" width="186" height="26" rx="3" fill="#f9fafb" stroke="#9ca3af" stroke-width="1"/>
      <text x="394" y="353" text-anchor="middle" font-size="7.55" font-weight="600" fill="#1f2937">168 Phường/Xã mới &amp; 122 Điểm CSGT</text>

      <rect x="494" y="337" width="186" height="26" rx="3" fill="#f9fafb" stroke="#9ca3af" stroke-width="1"/>
      <text x="587" y="353" text-anchor="middle" font-size="7.55" font-weight="600" fill="#1f2937">Gom cụm 400m/45p + Mưa Open-Meteo</text>

      <!-- Arrow 4 -> 5 -->
      <line x1="255" y1="374" x2="255" y2="393" stroke="#111827" stroke-width="1.6" marker-end="url(#arr-dark)"/>

      <!-- ========== TIER 5: SERVING & DASHBOARD (DONE) ========== -->
      <rect x="10" y="396" width="480" height="54" rx="5" fill="#ffffff" stroke="#374151" stroke-width="1.3"/>
      <rect x="10" y="396" width="62" height="54" rx="5" fill="#1f2937"/>
      <rect x="64" y="396" width="8" height="54" fill="#1f2937"/>
      <text x="41" y="418" text-anchor="middle" font-size="7.5" font-weight="700" fill="#d1d5db">TẦNG 5</text>
      <text x="41" y="435" text-anchor="middle" font-size="9.2" font-weight="800" fill="#ffffff">HIỂN THỊ</text>

      <text x="84" y="415" font-size="9.5" font-weight="700" fill="#111827">Redis 7.2 (Kho Nóng) &rarr; Web Dashboard Bản đồ nhiệt (:8050)</text>
      <rect x="398" y="403" width="84" height="16" rx="3" fill="#111827"/>
      <text x="440" y="414" text-anchor="middle" font-size="7" font-weight="700" fill="#ffffff">ĐÃ HOÀN THIỆN</text>
      <text x="84" y="434" font-size="7.85" fill="#374151">&bull; Chỉ mục GEO + TTL 24h; API đọc nhanh (2.77 ms) &amp; Bản đồ tương tác Leaflet.</text>

      <!-- Failover Box -->
      <line x1="490" y1="423" x2="508" y2="423" stroke="#4b5563" stroke-width="1.4" stroke-dasharray="3,2" marker-end="url(#arr-gray)"/>
      <rect x="512" y="396" width="178" height="54" rx="5" fill="#f9fafb" stroke="#6b7280" stroke-width="1.1"/>
      <text x="522" y="414" font-size="8.3" font-weight="700" fill="#111827">Dự phòng Sự cố (Failover)</text>
      <text x="522" y="429" font-size="7.4" fill="#374151">&bull; Tự chuyển JSON cục bộ</text>
      <text x="522" y="442" font-size="7.4" fill="#374151">  (98.65 ms) khi mất Redis</text>
    </svg>

    <div class="legend-row">
      <span class="legend-item"><span class="sw sw-done"></span>Phân hệ đã hoàn thiện &amp; kiểm thử</span>
      <span class="legend-item"><span class="sw sw-storage"></span>Kho lưu trữ &amp; dự phòng đã hoàn thiện</span>
      <span class="legend-item"><span class="sw sw-pending"></span>Khớp nối AI chờ Dataset v2 &amp; Model</span>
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
        <th style="width:15%;" class="tc">Trạng thái</th>
        <th style="width:62%;">Kết quả Đã kiểm chứng / Hạng mục Còn lại cần thực hiện</th>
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
        <td>Đã xong kiểm toán nền Stage-0 (độ lệch <code>2.50% &le; 10%</code>, sạch 5,457 hashtag, <strong>0 rò rỉ</strong> train&harr;test). <strong>Chưa xong:</strong> chạy 4 vòng Pilot IAA đều nhau (4 &times; 100 = 400 mẫu), rà Anti-Greedy 1,432 câu và kiểm định chéo Expert QC &lt; 5% <em>(trình bày chi tiết tại Báo cáo Quy trình Gán nhãn gửi kèm)</em>.</td>
      </tr>
      <tr>
        <td><strong>6. Model AI &amp; Gắn vào :8001</strong><br/><code>AI/ + ai_microservice.py</code></td>
        <td class="tc"><span class="pill pill-pending">Chưa hoàn thành</span></td>
        <td>Đã xây sẵn khung huấn luyện &amp; đánh giá nháp v1 trên 9 mô hình (<code>PhoBERT</code>, <code>BARTpho</code>, <code>XLM-R/V</code>, <code>mT5</code>, LLM 0-shot). <strong>Chưa xong (phụ thuộc Mục 5):</strong> huấn luyện chính thức trên Dataset v2 sạch, phân tích lỗi &rarr; làm giàu dữ liệu &rarr; đối chứng bỏ mẫu gán tay, rồi đóng gói mô hình tốt nhất cắm vào dịch vụ <code>:8001</code>.</td>
      </tr>
    </tbody>
  </table>

  <div class="two-col">
    <div class="card solid-top">
      <div class="card-title">Lợi thế Thiết kế Tách rời (Plug-and-Play)</div>
      <ul>
        <li><strong>Kiểm chứng hạ tầng độc lập trước:</strong> Toàn bộ luồng thu thập, xử lý song song, chống trùng lặp, định vị bản đồ và giao diện đều đã chạy thật ổn định mà không bị tắc nghẽn trong lúc làm sạch dữ liệu AI.</li>
        <li><strong>Giao tiếp chuẩn hóa:</strong> Dịch vụ AI chạy tách ở cổng <code>:8001</code> (bật/tắt bằng tham số <code>--enable-ai</code>), trả về đúng cấu trúc bộ ba <code>(aspect, opinion, polarity)</code> nên khi có checkpoint mô hình v2 chỉ cần cắm thay thế, không phải viết lại luồng Spark hay Dashboard.</li>
        <li><strong>Trình diễn được ngay:</strong> Hệ thống có sẵn chế độ <em>Simulation</em> phát lại các đợt ngập lịch sử TP.HCM để kiểm tra trực quan trên bản đồ bất cứ lúc nào.</li>
      </ul>
    </div>

    <div class="card dashed-top">
      <div class="card-title">3 Việc Chưa Hoàn thành &amp; Thứ tự Phụ thuộc</div>
      <ol>
        <li><strong>Khóa Bộ Dữ liệu Chuẩn v2 (Đang làm):</strong> Hoàn tất 4 vòng đo đồng thuận IAA đều nhau (4 &times; 100 = 400 mẫu), chuẩn hóa ranh giới Opinion trên 1,432 câu thật và đạt ngưỡng hậu kiểm chuyên gia &lt; 5%.</li>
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
          <path d="M 0 1 L 10 5 L 0 9 z" fill="#111827"/>
        </marker>
      </defs>

      <!-- Stage 1 (Active) -->
      <rect x="8" y="10" width="210" height="100" rx="5" fill="#f3f4f6" stroke="#111827" stroke-width="1.8"/>
      <rect x="8" y="10" width="210" height="24" rx="5" fill="#111827"/>
      <rect x="8" y="26" width="210" height="8" fill="#111827"/>
      <text x="113" y="26" text-anchor="middle" font-size="8.3" font-weight="700" fill="#ffffff">CHẶNG 1 (ĐANG THỰC HIỆN)</text>
      <text x="18" y="50" font-size="8.7" font-weight="700" fill="#111827">Khóa Dataset RadiNet v2</text>
      <text x="18" y="66" font-size="7.6" fill="#1f2937">&bull; Chạy 4 vòng Pilot IAA (4 &times; 100 mẫu)</text>
      <text x="18" y="80" font-size="7.6" fill="#1f2937">&bull; Rà Anti-Greedy 1,432 câu thật</text>
      <text x="18" y="94" font-size="7.6" fill="#1f2937">&bull; Expert QC &lt; 5% &rarr; Master v2</text>

      <!-- Arrow 1 -> 2 -->
      <line x1="218" y1="60" x2="241" y2="60" stroke="#111827" stroke-width="1.8" marker-end="url(#arr-road)"/>

      <!-- Stage 2 (Next) -->
      <rect x="245" y="10" width="210" height="100" rx="5" fill="#ffffff" stroke="#4b5563" stroke-width="1.4"/>
      <rect x="245" y="10" width="210" height="24" rx="5" fill="#374151"/>
      <rect x="245" y="26" width="210" height="8" fill="#374151"/>
      <text x="350" y="26" text-anchor="middle" font-size="8.3" font-weight="700" fill="#ffffff">CHẶNG 2 (KẾ TIẾP)</text>
      <text x="255" y="50" font-size="8.7" font-weight="700" fill="#111827">Huấn luyện &amp; Đánh giá AI</text>
      <text x="255" y="66" font-size="7.6" fill="#374151">&bull; Train nền &amp; Phân tích lỗi E1&ndash;E6</text>
      <text x="255" y="80" font-size="7.6" fill="#374151">&bull; Làm giàu &rarr; Phân tích lỗi đối chứng</text>
      <text x="255" y="94" font-size="7.6" fill="#374151">&bull; Bỏ mẫu gán tay vs. LLM &amp; chọn bản tối ưu</text>

      <!-- Arrow 2 -> 3 -->
      <line x1="455" y1="60" x2="478" y2="60" stroke="#111827" stroke-width="1.8" marker-end="url(#arr-road)"/>

      <!-- Stage 3 (Final) -->
      <rect x="482" y="10" width="210" height="100" rx="5" fill="#fafafa" stroke="#6b7280" stroke-width="1.3" stroke-dasharray="5,3"/>
      <rect x="482" y="10" width="210" height="24" rx="5" fill="#e5e7eb"/>
      <rect x="482" y="26" width="210" height="8" fill="#e5e7eb"/>
      <line x1="482" y1="34" x2="692" y2="34" stroke="#6b7280" stroke-width="1"/>
      <text x="587" y="26" text-anchor="middle" font-size="8.3" font-weight="700" fill="#111827">CHẶNG 3 (HOÀN THIỆN)</text>
      <text x="492" y="50" font-size="8.7" font-weight="700" fill="#111827">Tích hợp &amp; Nghiệm thu</text>
      <text x="492" y="66" font-size="7.6" fill="#374151">&bull; Cắm mô hình v2 vào dịch vụ :8001</text>
      <text x="492" y="80" font-size="7.6" fill="#374151">&bull; Đo độ trễ &amp; độ chính xác End-to-End</text>
      <text x="492" y="94" font-size="7.6" fill="#374151">&bull; Hoàn thiện báo cáo &amp; bài báo khoa học</text>
    </svg>
  </div>

  <div class="callout">
    <div class="callout-title">Bộ Hồ sơ Báo cáo Đồng bộ (2 Tài liệu Gửi kèm)</div>
    Tài liệu này tóm lược <strong>kiến trúc và hiện trạng toàn hệ thống RadiNet</strong> để thuận tiện theo dõi tổng thể.
    Toàn bộ chi tiết phương pháp chuẩn hóa dữ liệu ở <strong>Chặng 1</strong> (kiểm toán nền Stage-0, thiết kế 4 vòng Pilot IAA,
    cẩm nang gán nhãn Anti-Greedy v2.1, đối chiếu 4 bài báo quốc tế, chú giải chỉ số và kế hoạch thực nghiệm Chặng 2) được trình bày đầy đủ trong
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
