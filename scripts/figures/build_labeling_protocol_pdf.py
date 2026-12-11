#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/figures/build_labeling_protocol_pdf.py
--------------------------------------------------------------------------------
Generates a publication-grade 3-page A4 academic progress & labeling protocol PDF
for the research advisor (Giang vien Huong dan NCKH), reflecting the latest
unified RadiNet v2.1 dataset standardization pipeline:
  - Page 1: Executive header, KPI strip, minimalist 5-step vector flowchart
  - Page 2: Detailed 5-step protocol + 4-round Pilot IAA design & Target Stopping Gate
  - Page 3: 4-paper benchmark, 12-stage progress, frozen corpus stats, Phase 2 roadmap & References

Output:
  documents/dataset_pipeline_v2/BAO_CAO_QUY_TRINH_GAN_NHAN_VA_CHUAN_HOA_DATASET_RADINET_V2.pdf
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
    / "BAO_CAO_QUY_TRINH_GAN_NHAN_VA_CHUAN_HOA_DATASET_RADINET_V2.pdf"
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
<title>Báo cáo Quy trình Gán nhãn & Chuẩn hóa Dataset RadiNet v2.1</title>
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
    font-size: 8.8pt;
    line-height: 1.38;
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

  /* Running Header for Pages 2-3 */
  .running-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 16px;
    border-bottom: 1.2px solid #cbd5e1;
    padding-bottom: 4px;
    margin-bottom: 8.5px;
    font-size: 7.4pt;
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
    bottom: 8mm;
    border-top: 1px solid #cbd5e1;
    padding-top: 4.5px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    font-size: 7.25pt;
    color: #64748b;
  }
  .page-footer .pf-page {
    font-weight: 700;
    color: #0f2942;
    white-space: nowrap;
  }

  /* Hero Banner on Page 1 */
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
    font-size: 14pt;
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
    grid-template-columns: 1.08fr 1.28fr 1.06fr 1.28fr;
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
    margin-bottom: 12px;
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
  .kpi-card.amber   { border-top-color: #d97706; background: #fffbeb; border-color: #fde68a; }
  .kpi-card.indigo  { border-top-color: #4f46e5; background: #eef2ff; border-color: #c7d2fe; }
  .kpi-num {
    font-size: 13.8pt;
    font-weight: 800;
    line-height: 1.1;
    margin-bottom: 2px;
  }
  .kpi-card.emerald .kpi-num { color: #047857; }
  .kpi-card.blue    .kpi-num { color: #1d4ed8; }
  .kpi-card.amber   .kpi-num { color: #b45309; }
  .kpi-card.indigo  .kpi-num { color: #4338ca; }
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
    margin: 0 0 6.5px 0;
    padding-bottom: 3px;
    border-bottom: 1.6px solid #0f2942;
  }
  .sec-num {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 18px;
    height: 18px;
    border-radius: 4px;
    background: #0f2942;
    color: #ffffff;
    font-size: 8pt;
    font-weight: 700;
    flex-shrink: 0;
  }
  .sec-title h2 {
    margin: 0;
    font-size: 9.65pt;
    font-weight: 700;
    color: #0f2942;
    letter-spacing: -0.1px;
  }
  .sec-title .sec-tag {
    margin-left: auto;
    font-size: 6.9pt;
    font-weight: 600;
    color: #475569;
    background: #f1f5f9;
    border: 1px solid #e2e8f0;
    padding: 1.5px 7.5px;
    border-radius: 99px;
    white-space: nowrap;
    flex-shrink: 0;
  }

  /* Diagram Container */
  .diagram-box {
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    background: #fcfdff;
    padding: 10px 10px 8px 10px;
    margin-bottom: 6px;
  }
  .diagram-caption {
    font-size: 7.5pt;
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
    margin-top: 6px;
    padding-top: 6px;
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

  /* Step Cards (Page 2 — compact & crisp) */
  .steps-list {
    display: flex;
    flex-direction: column;
    gap: 5px;
    margin-bottom: 9px;
  }
  .step-card {
    display: grid;
    grid-template-columns: 26px 1fr;
    gap: 8px;
    border: 1px solid #e2e8f0;
    border-left: 3.5px solid #0f2942;
    border-radius: 6px;
    padding: 5px 8.5px;
    background: #ffffff;
  }
  .step-card.done   { border-left-color: #059669; background: #fbfefc; }
  .step-card.active { border-left-color: #d97706; background: #fffdf7; }
  .step-card.next   { border-left-color: #4f46e5; background: #fcfcff; }

  .step-badge-num {
    width: 24px;
    height: 24px;
    border-radius: 5px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    font-size: 8.9pt;
    color: #ffffff;
    margin-top: 1px;
  }
  .step-card.done   .step-badge-num { background: #059669; }
  .step-card.active .step-badge-num { background: #d97706; }
  .step-card.next   .step-badge-num { background: #4f46e5; }

  .step-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 1.5px;
  }
  .step-name {
    font-size: 8.45pt;
    font-weight: 700;
    color: #0f172a;
  }
  .pill {
    font-size: 6.35pt;
    font-weight: 700;
    padding: 1px 6px;
    border-radius: 99px;
    letter-spacing: 0.2px;
    white-space: nowrap;
    flex-shrink: 0;
  }
  .pill-done   { background: #dcfce7; color: #065f46; border: 1px solid #86efac; }
  .pill-active { background: #fef3c7; color: #92400e; border: 1px solid #fcd34d; }
  .pill-next   { background: #e0e7ff; color: #3730a3; border: 1px solid #a5b4fc; }

  .step-body {
    font-size: 7.5pt;
    color: #334155;
    margin: 0;
    line-height: 1.3;
  }
  .step-meta {
    margin-top: 2px;
    font-size: 6.95pt;
    color: #475569;
  }

  code {
    font-family: "Consolas", monospace;
    font-size: 7pt;
    background: #f1f5f9;
    color: #0f2942;
    padding: 0.5px 3px;
    border-radius: 3px;
  }
  th code {
    background: rgba(255, 255, 255, 0.16);
    color: #e0f2fe;
  }
  .cite {
    font-weight: 600;
    color: #1d4ed8;
  }

  /* Tables */
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 7.35pt;
    margin-bottom: 7px;
  }
  th {
    background: #0f2942;
    color: #ffffff;
    font-weight: 700;
    text-align: left;
    padding: 4px 5.5px;
    border: 1px solid #0f2942;
    line-height: 1.22;
  }
  td {
    padding: 3.6px 5.5px;
    border: 1px solid #cbd5e1;
    vertical-align: top;
    line-height: 1.28;
    color: #1e293b;
  }
  tr:nth-child(even) td {
    background: #f8fafc;
  }
  .tc { text-align: center; }

  /* Callout Boxes */
  .callout {
    border-radius: 6px;
    padding: 6px 9px;
    margin-bottom: 7px;
    font-size: 7.3pt;
    line-height: 1.31;
  }
  .callout-amber {
    background: #fffbeb;
    border: 1px solid #fde68a;
    border-left: 3.5px solid #d97706;
    color: #78350f;
  }
  .callout-emerald {
    background: #f0fdf4;
    border: 1px solid #bbf7d0;
    border-left: 3.5px solid #059669;
    color: #064e3b;
  }
  .callout-title {
    font-weight: 700;
    font-size: 7.75pt;
    margin-bottom: 2.5px;
    color: #0f172a;
  }
  .callout ul {
    margin: 0;
    padding-left: 14px;
  }
  .callout li {
    margin-bottom: 2px;
  }
  .callout li:last-child { margin-bottom: 0; }

  /* 12-Stage Ribbon */
  .stage-ribbon {
    display: grid;
    grid-template-columns: repeat(13, 1fr);
    gap: 3px;
    margin: 5px 0 8px 0;
  }
  .st-box {
    border-radius: 4px;
    padding: 3.5px 2px;
    text-align: center;
    border: 1px solid #cbd5e1;
    background: #f8fafc;
    font-size: 6.45pt;
    line-height: 1.18;
  }
  .st-box .st-id { font-weight: 800; display: block; font-size: 6.9pt; }
  .st-box.done   { background: #dcfce7; border-color: #86efac; color: #065f46; }
  .st-box.active { background: #fef3c7; border-color: #f59e0b; color: #92400e; }
  .st-box.next   { background: #e0e7ff; border-color: #a5b4fc; color: #3730a3; }
  .st-box.later  { background: #f1f5f9; border-color: #cbd5e1; color: #475569; }

  /* Phase 2 2x2 Grid */
  .p2-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 7px;
    margin-bottom: 8px;
  }
  .p2-card {
    border: 1px solid #cbd5e1;
    border-left: 3px solid #0284c7;
    border-radius: 6px;
    padding: 6px 8.5px;
    background: #f8fafc;
  }
  .p2-kicker {
    font-size: 6.45pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.3px;
    color: #0369a1;
    margin-bottom: 1.5px;
  }
  .p2-title {
    font-size: 8.1pt;
    font-weight: 700;
    color: #0f172a;
    margin-bottom: 2.5px;
  }
  .p2-body {
    font-size: 7.3pt;
    color: #334155;
    line-height: 1.32;
    margin: 0;
  }

  /* References Box */
  .refs-box {
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    background: #f8fafc;
    padding: 6.5px 9px;
    margin-bottom: 7px;
  }
  .refs-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 3px 12px;
    font-size: 6.75pt;
    color: #334155;
    line-height: 1.3;
  }
  .ref-item { margin: 0; }
  .ref-num {
    font-weight: 700;
    color: #0f2942;
  }
</style>
</head>
<body>

<!-- ==================== PAGE 1 ==================== -->
<div class="page">
  <div class="hero">
    <div class="hero-kicker">
      <span>BÁO CÁO QUY TRÌNH NGHIÊN CỨU KHOA HỌC &bull; GỬI GIẢNG VIÊN HƯỚNG DẪN</span>
      <span>DỰ ÁN RADINET &bull; TP.HCM</span>
    </div>
    <h1>QUY TRÌNH GÁN NHÃN, ĐO ĐỘ ĐỒNG THUẬN (IAA) ĐA VÒNG &amp; CHUẨN HÓA BỘ DỮ LIỆU ASTE NGẬP LỤT ĐÔ THỊ (v2.1)</h1>
    <p class="hero-sub">
      Thiết kế tích hợp trọn bộ kết quả kiểm toán Stage-0 và khung 12 giai đoạn xây dựng tài nguyên ngữ liệu chuẩn quốc tế
      (tham chiếu <em>UIT-ViSD4SA</em> [4], <em>Vi-AbSQA</em> [5], <em>Polish-ASTE</em> [6], <em>EmoGRACE</em> [7]),
      đáp ứng trực tiếp góp ý chuẩn hóa quy trình gán nhãn và đo Cohen's &kappa; / Pairwise Span-F1 nhiều vòng nhỏ.
    </p>
  </div>

  <div class="meta-bar">
    <div class="meta-item">
      <div class="meta-label">Nhóm thực hiện</div>
      <div class="meta-val">Thuận &amp; Hưng (2 Annotator độc lập)</div>
    </div>
    <div class="meta-item">
      <div class="meta-label">Nguồn dữ liệu Master khóa</div>
      <div class="meta-val">12,749 câu (6,880 thật + 5,869 syn)</div>
    </div>
    <div class="meta-item">
      <div class="meta-label">Quy chuẩn gán nhãn</div>
      <div class="meta-val">Cẩm nang v2.1 (Chống tham lam)</div>
    </div>
    <div class="meta-item">
      <div class="meta-label">Trạng thái hiện tại</div>
      <div class="meta-val">Xong 6/12 bước nền &bull; Chạy Pilot R1</div>
    </div>
  </div>

  <div class="kpi-grid">
    <div class="kpi-card emerald">
      <div class="kpi-num">2.50%</div>
      <div class="kpi-title">Schema Drift (Stage-0)</div>
      <div class="kpi-desc">5/200 mẫu thật (95% CI: 1.07&ndash;5.72%) &le; 10% &rarr; PASS Gate 1A, không gán lại từ đầu.</div>
    </div>
    <div class="kpi-card blue">
      <div class="kpi-num">0 / 5,457</div>
      <div class="kpi-title">Rò rỉ / Hashtag đã bóc</div>
      <div class="kpi-desc">0 cặp near-duplicate train&harr;dev/test (TF-IDF/Jaccard &ge; 0.90); sạch 100% ký tự <code>#</code>.</div>
    </div>
    <div class="kpi-card amber">
      <div class="kpi-num">350 câu</div>
      <div class="kpi-title">Pilot IAA 4 Vòng Mù</div>
      <div class="kpi-desc">50 &rarr; 75 &rarr; 100 &rarr; 125 câu thật mới (5.1% tập thật; tổng 8.0% gồm Stage-0); 0 câu test ở R1&ndash;R3.</div>
    </div>
    <div class="kpi-card indigo">
      <div class="kpi-num">1,432 câu</div>
      <div class="kpi-title">Hàng đợi Chuẩn hóa</div>
      <div class="kpi-desc">20.8% tập thật cần rà; dev (146) &amp; test (118) kiểm kép 100%; Expert QC &lt; 5% [6].</div>
    </div>
  </div>

  <div class="sec-title">
    <span class="sec-num">1</span>
    <h2>Sơ đồ Quy trình Gán nhãn &amp; Kiểm định Chất lượng (5 Bước &harr; 12 Giai đoạn)</h2>
    <span class="sec-tag">Giai đoạn 1: Khóa Dataset Chuẩn</span>
  </div>

  <div class="diagram-box">
    <!-- Minimalist, Clean, High-Scannability Flowchart SVG -->
    <svg viewBox="0 0 700 416" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Calibri, Arial, sans-serif">
      <defs>
        <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
          <path d="M 0 1 L 10 5 L 0 9 z" fill="#334155"/>
        </marker>
        <marker id="arrow-amber" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
          <path d="M 0 1 L 10 5 L 0 9 z" fill="#b45309"/>
        </marker>
        <filter id="shadow" x="-2%" y="-4%" width="104%" height="114%">
          <feDropShadow dx="0" dy="1.2" stdDeviation="1.4" flood-color="#0f172a" flood-opacity="0.07"/>
        </filter>
      </defs>

      <!-- Column Header Strip -->
      <rect x="8" y="4" width="516" height="20" rx="4" fill="#f1f5f9"/>
      <text x="266" y="17.5" text-anchor="middle" font-size="8.2" font-weight="700" fill="#0f2942" letter-spacing="0.4">LUỒNG THỰC THI CHÍNH (5 BƯỚC + CỔNG DỪNG MỤC TIÊU)</text>
      <rect x="534" y="4" width="158" height="20" rx="4" fill="#f1f5f9"/>
      <text x="613" y="17.5" text-anchor="middle" font-size="8.2" font-weight="700" fill="#0f2942" letter-spacing="0.4">ÁNH XẠ 12 GIAI ĐOẠN</text>

      <!-- STEP 1 -->
      <rect x="18" y="34" width="500" height="46" rx="7" fill="#f0fdf4" stroke="#059669" stroke-width="1.5" filter="url(#shadow)"/>
      <rect x="18" y="34" width="56" height="46" rx="7" fill="#059669"/>
      <rect x="66" y="34" width="8" height="46" fill="#059669"/>
      <text x="46" y="53" text-anchor="middle" font-size="7.4" font-weight="700" fill="#d1fae5">BƯỚC</text>
      <text x="46" y="69" text-anchor="middle" font-size="13.5" font-weight="800" fill="#ffffff">1</text>
      <text x="86" y="54" font-size="9.6" font-weight="700" fill="#064e3b">Kiểm toán Nền (Stage-0) &amp; Ban hành Cẩm nang v2.1</text>
      <text x="86" y="69" font-size="7.7" fill="#334155">Audit 200 mẫu (2.50% drift) &bull; Bóc 5,457 hashtag &bull; Khóa master_frozen_12k7.jsonl</text>
      <rect x="434" y="41" width="76" height="16" rx="8" fill="#059669"/>
      <text x="472" y="52" text-anchor="middle" font-size="7" font-weight="700" fill="#ffffff">ĐÃ HOÀN TẤT</text>

      <!-- Map 1 -->
      <line x1="518" y1="57" x2="534" y2="57" stroke="#94a3b8" stroke-width="1.2" stroke-dasharray="3,2"/>
      <rect x="534" y="34" width="158" height="46" rx="6" fill="#ffffff" stroke="#86efac" stroke-width="1.2"/>
      <text x="613" y="53" text-anchor="middle" font-size="8.2" font-weight="700" fill="#065f46">Giai đoạn [0]&ndash;[3], [9]</text>
      <text x="613" y="68" text-anchor="middle" font-size="7.3" fill="#475569">Spec, Norm, Dedup &amp; Split</text>

      <!-- Arrow 1 -> 2 -->
      <line x1="268" y1="80" x2="268" y2="96" stroke="#334155" stroke-width="1.8" marker-end="url(#arrow)"/>

      <!-- STEP 2 -->
      <rect x="18" y="99" width="500" height="46" rx="7" fill="#f0fdf4" stroke="#059669" stroke-width="1.5" filter="url(#shadow)"/>
      <rect x="18" y="99" width="56" height="46" rx="7" fill="#059669"/>
      <rect x="66" y="99" width="8" height="46" fill="#059669"/>
      <text x="46" y="118" text-anchor="middle" font-size="7.4" font-weight="700" fill="#d1fae5">BƯỚC</text>
      <text x="46" y="134" text-anchor="middle" font-size="13.5" font-weight="800" fill="#ffffff">2</text>
      <text x="86" y="119" font-size="9.6" font-weight="700" fill="#064e3b">Lấy mẫu Phân tầng 4 Vòng Pilot Mù &amp; Hàng đợi Bước 4</text>
      <text x="86" y="134" font-size="7.7" fill="#334155">350 câu văn bản trắng (50&rarr;75&rarr;100&rarr;125, 0 test ở R1&ndash;R3) &bull; Tách thư mục thuan/ &amp; hung/</text>
      <rect x="434" y="106" width="76" height="16" rx="8" fill="#059669"/>
      <text x="472" y="117" text-anchor="middle" font-size="7" font-weight="700" fill="#ffffff">ĐÃ HOÀN TẤT</text>

      <!-- Map 2 -->
      <line x1="518" y1="122" x2="534" y2="122" stroke="#94a3b8" stroke-width="1.2" stroke-dasharray="3,2"/>
      <rect x="534" y="99" width="158" height="46" rx="6" fill="#ffffff" stroke="#86efac" stroke-width="1.2"/>
      <text x="613" y="118" text-anchor="middle" font-size="8.2" font-weight="700" fill="#065f46">Giai đoạn [4] &mdash; Sample</text>
      <text x="613" y="133" text-anchor="middle" font-size="7.3" fill="#475569">28/28 unit tests PASS</text>

      <!-- Arrow 2 -> 3 -->
      <line x1="268" y1="145" x2="268" y2="161" stroke="#334155" stroke-width="1.8" marker-end="url(#arrow)"/>

      <!-- STEP 3 -->
      <rect x="18" y="164" width="500" height="50" rx="7" fill="#fffbeb" stroke="#d97706" stroke-width="1.8" filter="url(#shadow)"/>
      <rect x="18" y="164" width="56" height="50" rx="7" fill="#d97706"/>
      <rect x="66" y="164" width="8" height="50" fill="#d97706"/>
      <text x="46" y="185" text-anchor="middle" font-size="7.4" font-weight="700" fill="#fef3c7">BƯỚC</text>
      <text x="46" y="201" text-anchor="middle" font-size="13.5" font-weight="800" fill="#ffffff">3</text>
      <text x="86" y="184" font-size="9.6" font-weight="700" fill="#92400e">Chấm Mù Độc lập 2 Người, Đo IAA 4 Vòng &amp; Hiệu chuẩn Luật</text>
      <text x="86" y="201" font-size="7.7" fill="#334155">Chấm độc lập &rarr; compute_iaa_round.py (Pairwise F1 + &kappa;) &rarr; Họp phân xử &rarr; Khóa Luật sau R3</text>
      <rect x="424" y="171" width="86" height="16" rx="8" fill="#d97706"/>
      <text x="467" y="182" text-anchor="middle" font-size="7" font-weight="700" fill="#ffffff">ĐANG TRIỂN KHAI</text>

      <!-- Map 3 -->
      <line x1="518" y1="189" x2="534" y2="189" stroke="#d97706" stroke-width="1.2" stroke-dasharray="3,2"/>
      <rect x="534" y="164" width="158" height="50" rx="6" fill="#fffdf7" stroke="#fcd34d" stroke-width="1.3"/>
      <text x="613" y="185" text-anchor="middle" font-size="8.2" font-weight="700" fill="#92400e">Giai đoạn [5] &mdash; Pilot IAA</text>
      <text x="613" y="200" text-anchor="middle" font-size="7.3" fill="#475569">Đường cong học IAA (&sect;3.5)</text>

      <!-- Arrow 3 -> Gate -->
      <line x1="268" y1="214" x2="268" y2="229" stroke="#334155" stroke-width="1.8" marker-end="url(#arrow)"/>

      <!-- STOPPING GATE -->
      <rect x="68" y="232" width="414" height="32" rx="16" fill="#0f2942" stroke="#38bdf8" stroke-width="1.4" filter="url(#shadow)"/>
      <text x="275" y="246" text-anchor="middle" font-size="8.2" font-weight="700" fill="#7dd3fc">CỔNG DỪNG MỤC TIÊU TẠI R4 (THAM CHIẾU CHUẨN QUỐC TẾ [1,2,4,5,6])</text>
      <text x="275" y="258.5" text-anchor="middle" font-size="7.4" font-weight="600" fill="#ffffff">Empty &kappa; &ge; 0.80  |  Polarity &kappa; &ge; 0.85  |  Aspect &ge; 85%  |  Op IoU-50 &ge; 80%  |  Triplet Strict &ge; 65%</text>

      <!-- Loopback arrow Gate -> Step 3 -->
      <path d="M 68 248 L 10 248 L 10 189 L 15 189" fill="none" stroke="#b45309" stroke-width="1.4" stroke-dasharray="3,2" marker-end="url(#arrow-amber)"/>
      <rect x="13" y="220" width="48" height="22" rx="4" fill="#fef3c7" stroke="#f59e0b" stroke-width="0.9"/>
      <text x="37" y="230" text-anchor="middle" font-size="6.4" font-weight="700" fill="#92400e">Chưa đạt</text>
      <text x="37" y="239" text-anchor="middle" font-size="6.4" font-weight="700" fill="#92400e">Chạy R5</text>

      <!-- Arrow Gate -> Step 4 -->
      <line x1="268" y1="264" x2="268" y2="281" stroke="#059669" stroke-width="1.8" marker-end="url(#arrow)"/>
      <rect x="276" y="266" width="90" height="13" rx="3" fill="#dcfce7" stroke="#86efac" stroke-width="0.8"/>
      <text x="321" y="275.5" text-anchor="middle" font-size="6.7" font-weight="700" fill="#065f46">ĐẠT MỤC TIÊU &rarr; Khóa</text>

      <!-- STEP 4 -->
      <rect x="18" y="284" width="500" height="44" rx="7" fill="#eef2ff" stroke="#4f46e5" stroke-width="1.5" filter="url(#shadow)"/>
      <rect x="18" y="284" width="56" height="44" rx="7" fill="#4f46e5"/>
      <rect x="66" y="284" width="8" height="44" fill="#4f46e5"/>
      <text x="46" y="302" text-anchor="middle" font-size="7.4" font-weight="700" fill="#e0e7ff">BƯỚC</text>
      <text x="46" y="318" text-anchor="middle" font-size="13.5" font-weight="800" fill="#ffffff">4</text>
      <text x="86" y="303" font-size="9.6" font-weight="700" fill="#312e81">Chuẩn hóa Có Mục Tiêu trên 1,432 Câu Thật &amp; Vá 5 Ca Drift</text>
      <text x="86" y="318" font-size="7.7" fill="#334155">dev (146) &amp; test (118) kiểm kép 100% &bull; train chia 50&ndash;50 &bull; Ghi nhận tỷ lệ KEEP / TRIM / SPLIT</text>
      <rect x="448" y="291" width="62" height="16" rx="8" fill="#4f46e5"/>
      <text x="479" y="302" text-anchor="middle" font-size="7" font-weight="700" fill="#ffffff">KẾ TIẾP</text>

      <!-- Map 4 -->
      <line x1="518" y1="306" x2="534" y2="306" stroke="#94a3b8" stroke-width="1.2" stroke-dasharray="3,2"/>
      <rect x="534" y="284" width="158" height="44" rx="6" fill="#ffffff" stroke="#a5b4fc" stroke-width="1.2"/>
      <text x="613" y="302" text-anchor="middle" font-size="8.2" font-weight="700" fill="#3730a3">Giai đoạn [6] &mdash; Annotate</text>
      <text x="613" y="317" text-anchor="middle" font-size="7.3" fill="#475569">Mỗi người rà 848 câu</text>

      <!-- Arrow 4 -> 5 -->
      <line x1="268" y1="328" x2="268" y2="342" stroke="#334155" stroke-width="1.8" marker-end="url(#arrow)"/>

      <!-- STEP 5 -->
      <rect x="18" y="345" width="500" height="44" rx="7" fill="#eef2ff" stroke="#4f46e5" stroke-width="1.5" filter="url(#shadow)"/>
      <rect x="18" y="345" width="56" height="44" rx="7" fill="#4f46e5"/>
      <rect x="66" y="345" width="8" height="44" fill="#4f46e5"/>
      <text x="46" y="363" text-anchor="middle" font-size="7.4" font-weight="700" fill="#e0e7ff">BƯỚC</text>
      <text x="46" y="379" text-anchor="middle" font-size="13.5" font-weight="800" fill="#ffffff">5</text>
      <text x="86" y="364" font-size="9.6" font-weight="700" fill="#312e81">Hậu kiểm Chéo Chuyên gia (Expert QC &lt; 5% [6]) &amp; Đóng băng Master v2</text>
      <text x="86" y="379" font-size="7.7" fill="#334155">Kiểm chéo 200 câu ngẫu nhiên &bull; Khóa master_v2_clean_12k7.jsonl (giữ nguyên split_ids.json)</text>
      <rect x="448" y="352" width="62" height="16" rx="8" fill="#4f46e5"/>
      <text x="479" y="363" text-anchor="middle" font-size="7" font-weight="700" fill="#ffffff">KẾ TIẾP</text>

      <!-- Map 5 -->
      <line x1="518" y1="367" x2="534" y2="367" stroke="#94a3b8" stroke-width="1.2" stroke-dasharray="3,2"/>
      <rect x="534" y="345" width="158" height="44" rx="6" fill="#ffffff" stroke="#a5b4fc" stroke-width="1.2"/>
      <text x="613" y="363" text-anchor="middle" font-size="8.2" font-weight="700" fill="#3730a3">Giai đoạn [7] &mdash; QC &lt; 5%</text>
      <text x="613" y="378" text-anchor="middle" font-size="7.3" fill="#475569">Sẵn sàng Giai đoạn 2</text>

      <!-- Phase 2 Handoff Bar -->
      <rect x="18" y="395" width="674" height="18" rx="5" fill="#0f2942"/>
      <text x="355" y="407" text-anchor="middle" font-size="7.45" font-weight="700" fill="#e0f2fe">
        LỘ TRÌNH GIAI ĐOẠN 2: (1) Phân tích Lỗi Nền &rarr; (2) Làm giàu Bảo toàn Span &rarr; (3) Phân tích Lỗi Đối chứng &rarr; (4) Ablation Bỏ mẫu Gán tay
      </text>
    </svg>

    <div class="legend-row">
      <span class="legend-item"><span class="dot" style="background:#059669;"></span>Đã hoàn tất &amp; kiểm thử xanh</span>
      <span class="legend-item"><span class="dot" style="background:#d97706;"></span>Đang triển khai (Pilot R1&ndash;R4)</span>
      <span class="legend-item"><span class="dot" style="background:#4f46e5;"></span>Kế tiếp (Bước 4&ndash;5)</span>
      <span class="legend-item"><span class="dot" style="background:#0f2942;"></span>Cổng dừng mục tiêu / GĐ2</span>
    </div>
  </div>
  <div class="diagram-caption">
    Hình 1. Sơ đồ tổng quan 5 bước chuẩn hóa và kiểm định chất lượng bộ dữ liệu RadiNet (TP.HCM), tích hợp Stage-0 và 12 giai đoạn chuẩn quốc tế.
  </div>

  <div class="page-footer">
    <span>Dự án RadiNet &mdash; Location-Anchored Flood Impact ASTE (TP.HCM)</span>
    <span>Repo: SE363-HVT/urban-flood-monitor &bull; documents/dataset_pipeline_v2/</span>
    <span class="pf-page">Trang 1 / 3</span>
  </div>
</div>

<!-- ==================== PAGE 2 ==================== -->
<div class="page">
  <div class="running-header">
    <span class="rh-left">BÁO CÁO QUY TRÌNH GÁN NHÃN &amp; CHUẨN HÓA DATASET RADINET (v2.1)</span>
    <span class="rh-right">Mục 2&ndash;3: Chi tiết 5 Bước &amp; Thiết kế 4 Vòng Pilot IAA</span>
  </div>

  <div class="sec-title">
    <span class="sec-num">2</span>
    <h2>Diễn giải Chi tiết 5 Bước Quy trình &amp; Bằng chứng Đã khóa</h2>
    <span class="sec-tag">Tái lập 100% (seed=42 &amp; SHA-256)</span>
  </div>

  <div class="steps-list">
    <div class="step-card done">
      <div class="step-badge-num">1</div>
      <div>
        <div class="step-head">
          <span class="step-name">Bước 1 &mdash; Kiểm toán Nền (Stage-0) &amp; Ban hành Cẩm nang v2.1 (Chống tham lam)</span>
          <span class="pill pill-done">ĐÃ HOÀN TẤT &bull; [0]&ndash;[3], [9]</span>
        </div>
        <p class="step-body">
          Audit <code>200</code> mẫu thật xác nhận tỷ lệ lệch schema hạ tầng chỉ <strong>2.50%</strong> (<code>5/200</code>, 95% CI <code>[1.07%, 5.72%] &le; 10%</code> &mdash; PASS Gate 1A), giữ nguyên khung <em>Location-Anchored Flood Impact ASTE</em> mà không cần gán lại toàn bộ <code>6,880</code> câu thật. Đã bóc sạch <strong>5,457 hashtag</strong>, kiểm định <strong>0</strong> cặp gần trùng <code>train&harr;dev/test</code> (TF-IDF/Jaccard &ge; 0.90) và ban hành Cẩm nang v2.1 trị lỗi kéo Opinion qua dấu phẩy (mốc IAA cũ chỉ đạt <code>31.16%</code> Strict F1).
        </p>
        <div class="step-meta"><strong>Khóa repo:</strong> <code>master_frozen_12k7.jsonl</code> (12,749 câu, 15,618 triplets, 0 lỗi index), <code>STAGE0_AUDIT_AND_FREEZE_REPORT.md</code>.</div>
      </div>
    </div>

    <div class="step-card done">
      <div class="step-badge-num">2</div>
      <div>
        <div class="step-head">
          <span class="step-name">Bước 2 &mdash; Lấy mẫu Phân tầng 4 Vòng Pilot Mù (350 câu) &amp; Hàng đợi Bước 4</span>
          <span class="pill pill-done">ĐÃ HOÀN TẤT &bull; [4]</span>
        </div>
        <p class="step-body">
          Script <code>sample_4round_pilot.py</code> trích sẵn 4 lô văn bản trắng 100% (<code>50 &rarr; 75 &rarr; 100 &rarr; 125 = 350</code> câu thật mới, loại trừ 200 mẫu Stage-0, <code>350/350</code> <code>parent_id</code> độc lập). Mỗi vòng ép <strong>40% câu khó</strong> (dính dấu phẩy/Opinion dài) và ~10% câu rỗng; cách ly <strong>0 câu test</strong> khỏi <code>R1&ndash;R3</code> để tránh rò rỉ vào quá trình sửa luật.
        </p>
        <div class="step-meta"><strong>Khóa repo:</strong> <code>data/audit/iaa_4rounds/round_{1..4}/</code> (tách riêng <code>thuan/</code> &amp; <code>hung/</code>); <strong>28/28 unit tests PASS</strong>.</div>
      </div>
    </div>

    <div class="step-card active">
      <div class="step-badge-num">3</div>
      <div>
        <div class="step-head">
          <span class="step-name">Bước 3 &mdash; Chấm Mù Độc lập, Đo IAA 4 Vòng &amp; Đóng băng Guideline (Cổng Dừng Mục tiêu)</span>
          <span class="pill pill-active">ĐANG TRIỂN KHAI &bull; [5]</span>
        </div>
        <p class="step-body">
          Hai thành viên chấm mù độc lập từng vòng vào thư mục riêng, chạy <code>compute_iaa_round.py --round {k}</code> khóa <code>r{k}_metrics.json</code> (timestamp &amp; SHA-256) và xuất <code>r{k}_disagreements.csv</code> để họp phân xử 100% ca lệch thành <code>r{k}_gold.txt</code>. Sau <code>R1&ndash;R3</code>, nhóm cập nhật quy ước rồi <strong>đóng băng Guideline trước vòng R4 (125 câu)</strong> để thu đường cong học IAA khách quan công bố trong &sect;3.5.
        </p>
      </div>
    </div>

    <div class="step-card next">
      <div class="step-badge-num">4</div>
      <div>
        <div class="step-head">
          <span class="step-name">Bước 4 &mdash; Chuẩn hóa Có Mục Tiêu trên 1,432 Câu Thật &amp; Vá 5 Ca Drift Stage-0</span>
          <span class="pill pill-next">KẾ TIẾP &bull; [6]</span>
        </div>
        <p class="step-body">
          Áp dụng Guideline đã khóa tại R4 rà soát <strong>1,432 / 6,880 câu thật (20.8%)</strong> bị cờ Opinion chứa dấu phẩy hoặc &ge; 10 token (giữ nguyên <code>5,448</code> câu đã sạch). Tập đánh giá (<code>dev = 146</code>, <code>test = 118</code>) <strong>kiểm kép độc lập 100%</strong>, tập <code>train</code> chia 50&ndash;50 (<code>584</code> câu/người), vá dứt điểm 5 ca drift Stage-0 (<code>A009, A066, A086, A100, A197</code>) và log tỷ lệ <code>KEEP / TRIM / SPLIT</code>.
        </p>
      </div>
    </div>

    <div class="step-card next">
      <div class="step-badge-num">5</div>
      <div>
        <div class="step-head">
          <span class="step-name">Bước 5 &mdash; Hậu kiểm Chéo Chuyên gia (Expert QC &lt; 5% [6]) &amp; Đóng băng Master v2</span>
          <span class="pill pill-next">KẾ TIẾP &bull; [7] &rarr; KHÓA</span>
        </div>
        <p class="step-body">
          Rút ngẫu nhiên <strong>200 câu thật</strong> sau Bước 4 (100 câu mỗi bên kiểm chéo) đo <em>Expert QC Correction Rate</em> &mdash; ngưỡng nghiệm thu <strong>&lt; 5.0%</strong> theo <em>Polish-ASTE</em> <span class="cite">[6]</span>. Đạt chuẩn xong, xuất <code>master_v2_clean_12k7.jsonl</code> và đồng bộ splits (giữ bất biến <code>split_ids.json</code> để so trực tiếp <code>v1-frozen</code> vs. <code>v2-clean</code>).
        </p>
      </div>
    </div>
  </div>

  <div class="sec-title">
    <span class="sec-num">3</span>
    <h2>Thiết kế Phân tầng 4 Vòng Pilot Mù (350 Mẫu) &amp; Cổng Dừng Mục tiêu</h2>
    <span class="sec-tag">Tham chiếu [1, 2, 3, 4, 5, 6]</span>
  </div>

  <table>
    <thead>
      <tr>
        <th style="width:9%;" class="tc">Vòng</th>
        <th style="width:6%;" class="tc">N</th>
        <th style="width:21%;">Phân bổ Split (Chống rò rỉ)</th>
        <th style="width:18%;">Nguồn &amp; Độ khó</th>
        <th style="width:10%;" class="tc">Câu rỗng []</th>
        <th style="width:36%;">Vai trò hiệu chuẩn &amp; Cổng Dừng Mục tiêu (Stopping Gate)</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td class="tc"><strong>Mốc v1</strong><br/><span style="font-size:6.5pt;color:#64748b;">Stage-0</span></td>
        <td class="tc"><strong>200</strong></td>
        <td>100 train / 50 dev / 50 test<br/><span style="font-size:6.5pt;color:#64748b;">(Đã loại khỏi R1&ndash;R4)</span></td>
        <td>79 News / 121 Social</td>
        <td class="tc">20 (10.0%)</td>
        <td><strong>Mốc đối chứng Before v2.1:</strong> Polarity &kappa; = <code>0.9048</code>, Aspect = <code>70.52%</code>, Op Strict = <code>39.91%</code>, Triplet Strict = <code>31.16%</code>.</td>
      </tr>
      <tr>
        <td class="tc"><strong>R1</strong></td>
        <td class="tc">50</td>
        <td>46 train / 4 dev / <strong>0 test</strong></td>
        <td>19 News / 31 Social<br/><strong>20 câu khó (40%)</strong></td>
        <td class="tc">5 (10.0%)</td>
        <td>Chẩn đoán điểm lệch biên đầu tiên trên Cẩm nang v2.1 &rarr; Phân xử 100% ca lệch &rarr; Cập nhật <code>v2.1 &rarr; v2.2</code>.</td>
      </tr>
      <tr>
        <td class="tc"><strong>R2</strong></td>
        <td class="tc">75</td>
        <td>66 train / 9 dev / <strong>0 test</strong></td>
        <td>31 News / 44 Social<br/><strong>30 câu khó (40%)</strong></td>
        <td class="tc">8 (10.7%)</td>
        <td>Siết quy ước cắt rìa &amp; tách đa triplet &rarr; Mục tiêu trung gian: Aspect &ge; 82%, Op IoU-50 &ge; 74%, Pol &kappa; &ge; 0.82 &rarr; <code>v2.3</code>.</td>
      </tr>
      <tr>
        <td class="tc"><strong>R3</strong></td>
        <td class="tc">100</td>
        <td>90 train / 10 dev / <strong>0 test</strong></td>
        <td>41 News / 59 Social<br/><strong>40 câu khó (40%)</strong></td>
        <td class="tc">10 (10.0%)</td>
        <td>Xử lý ngoại lệ địa phương TP.HCM còn sót &rarr; <strong>ĐÓNG BĂNG GUIDELINE FINAL</strong> (cấm sửa luật sau R3).</td>
      </tr>
      <tr style="background:#ecfdf5;">
        <td class="tc" style="background:#ecfdf5;"><strong>R4</strong><br/><span style="font-size:6.5pt;color:#047857;font-weight:700;">Chốt</span></td>
        <td class="tc" style="background:#ecfdf5;"><strong>125</strong></td>
        <td style="background:#ecfdf5;"><strong>75 train / 20 dev / 30 test</strong><br/><span style="font-size:6.5pt;color:#047857;">(Kiểm chứng tổng quát)</span></td>
        <td style="background:#ecfdf5;"><strong>49 News / 76 Social</strong><br/><strong>50 câu khó (40%)</strong></td>
        <td class="tc" style="background:#ecfdf5;"><strong>13 (10.4%)</strong></td>
        <td style="background:#ecfdf5;"><strong>CỔNG DỪNG MỤC TIÊU</strong> <em>([1,2,4,5,6])</em>: <strong>Empty &kappa; &ge; 0.80 &bull; Polarity &kappa; &ge; 0.85 &bull; Aspect &ge; 85%</strong> <em>([4] &gt; 80%)</em> &bull; <strong>Op Strict &ge; 70% / IoU-50 &ge; 80% &bull; Triplet Strict &ge; 65% / IoU-50 &ge; 75%</strong>.</td>
      </tr>
    </tbody>
  </table>

  <div class="callout callout-amber" style="margin-bottom:0;">
    <div class="callout-title">Cơ sở Khoa học của Cỡ mẫu (N = 350), Cổng Dừng Mục tiêu &amp; Cơ chế Chống Thiên lệch IAA</div>
    <ul>
      <li><strong>Cơ sở Cổng dừng mục tiêu:</strong> Ngưỡng <code>&kappa; &ge; 0.80&ndash;0.85</code> theo <em>Landis &amp; Koch</em> <span class="cite">[2]</span> &amp; <em>Artstein &amp; Poesio</em> <span class="cite">[1]</span> (khớp <em>Vi-AbSQA</em> <code>&kappa; = 0.81</code> <span class="cite">[5]</span>); <code>Aspect &ge; 85%</code> &amp; <code>IoU-50 &ge; 80%</code> là mục tiêu nội bộ siết chặt hơn ngưỡng <code>&gt; 80%</code> của <em>UIT-ViSD4SA</em> <span class="cite">[4]</span> (dùng Pairwise Span-F1 <span class="cite">[3]</span> cho biên span).</li>
      <li><strong>Cơ sở cỡ mẫu N = 350 (5.1% tập thật):</strong> Cộng <code>200</code> mẫu Stage-0 đạt <strong>550 mẫu kiểm toán (8.0%)</strong>, cùng <code>264</code> câu <code>dev/test</code> kiểm kép và <code>200</code> câu Expert QC (<strong>&gt; 1,000 câu</strong> có 2 người đọc) &mdash; vượt tỷ lệ của <em>Polish-ASTE</em> (50 mẫu <span class="cite">[6]</span>) và <em>UIT-ViSD4SA</em> (~200&ndash;280 mẫu / 11.1k câu <span class="cite">[4]</span>).</li>
      <li><strong>Chống thiên lệch (Peer Conformity &amp; Shared-LLM Bias):</strong> Đầu vào văn bản trắng 100%, cách ly tuyệt đối, chỉ họp sau khi khóa <code>r{k}_metrics.json</code> (SHA-256). Vòng chốt <strong>R4 (125 câu)</strong> khuyến nghị chấm tay 100% (chỉ dùng <code>span_helper.py</code> tính index) để số liệu &sect;3.5 là <em>Pure Human Independent Agreement</em>.</li>
    </ul>
  </div>

  <div class="page-footer">
    <span>Dự án RadiNet &mdash; Quy trình Chuẩn hóa ASTE (TP.HCM)</span>
    <span>Scripts: sample_4round_pilot.py &bull; compute_iaa_round.py</span>
    <span class="pf-page">Trang 2 / 3</span>
  </div>
</div>

<!-- ==================== PAGE 3 ==================== -->
<div class="page">
  <div class="running-header">
    <span class="rh-left">BÁO CÁO QUY TRÌNH GÁN NHÃN &amp; CHUẨN HÓA DATASET RADINET (v2.1)</span>
    <span class="rh-right">Mục 4&ndash;6: Chuẩn Quốc tế, Lộ trình GĐ2 &amp; Tài liệu Tham khảo</span>
  </div>

  <div class="sec-title">
    <span class="sec-num">4</span>
    <h2>Đối chiếu 4 Bài báo Quốc tế Cùng Chủ đề &amp; Thống kê Kho Dữ liệu Master</h2>
    <span class="sec-tag">Benchmarking Resource Papers [4&ndash;7]</span>
  </div>

  <table>
    <thead>
      <tr>
        <th style="width:15%;">Tiêu chí quy trình</th>
        <th style="width:16%;">UIT-ViSD4SA [4]<br/><span style="font-weight:400;font-size:6.6pt;color:#cbd5e1;">(PACLIC 2021)</span></th>
        <th style="width:16%;">Vi-AbSQA [5]<br/><span style="font-weight:400;font-size:6.6pt;color:#cbd5e1;">(ACM TALLIP 2024)</span></th>
        <th style="width:17%;">Polish-ASTE [6]<br/><span style="font-weight:400;font-size:6.6pt;color:#cbd5e1;">(LREC-COLING 2024)</span></th>
        <th style="width:15%;">EmoGRACE [7]<br/><span style="font-weight:400;font-size:6.6pt;color:#cbd5e1;">(SNAM 2026)</span></th>
        <th style="width:21%;">RadiNet v2.1 (Nhóm)</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Miền &amp; Cấu trúc</strong></td>
        <td>Tiếng Việt (Điện thoại)<br/>3-tuple (A, Cat, Pol)</td>
        <td>Tiếng Việt (Nhà hàng)<br/>4-tuple explicit/implicit</td>
        <td>Ba Lan (Khách sạn)<br/>3-tuple SemEval-V2</td>
        <td>Tiếng Anh (Thiên tai)<br/>2-tuple (không O)</td>
        <td><strong>Tiếng Việt (Ngập TP.HCM)</strong><br/>3-tuple SemEval-V2 + 9.6% <code>[]</code></td>
      </tr>
      <tr>
        <td><strong>Vòng Pilot IAA</strong></td>
        <td>4 vòng &times; 30&ndash;70 mẫu</td>
        <td>5 vòng hiệu chuẩn</td>
        <td>1 vòng kiểm định 50 mẫu</td>
        <td>Họp trực tiếp (dễ peer conformity)</td>
        <td><strong>4 vòng mù 100% (350 mẫu)</strong>;<br/><code>0</code> câu test trong R1&ndash;R3</td>
      </tr>
      <tr>
        <td><strong>Thước đo &amp; Gate</strong></td>
        <td>Pairwise F1 &gt; 80%</td>
        <td>Cohen's &kappa; = 0.81</td>
        <td>Sentence agree 78% + <strong>QC &lt; 5%</strong></td>
        <td>Character agreement</td>
        <td><strong>Pairwise Span-F1 + Pol/Empty &kappa; + Expert QC &lt; 5%</strong></td>
      </tr>
      <tr>
        <td><strong>Chống rò rỉ &amp; Nguồn</strong></td>
        <td>Chia 7/1/2</td>
        <td>TF-IDF dedup</td>
        <td>Tách báo chí OOD riêng</td>
        <td>Lọc retweet</td>
        <td><strong>0 near-dup</strong> (TF-IDF/Jaccard &ge; 0.90) + tách cờ <code>news/social</code></td>
      </tr>
    </tbody>
  </table>

  <div style="font-size:7.35pt;font-weight:700;color:#0f2942;margin-bottom:2px;">
    Tiến độ tích hợp 12 giai đoạn chuẩn quốc tế (tổng 13 mốc <code>[0]&ndash;[12]</code> &mdash; đã hoàn thành 6 mốc nền tảng):
  </div>
  <div class="stage-ribbon">
    <div class="st-box done"><span class="st-id">[0]</span>Spec<br/>&#10003;</div>
    <div class="st-box done"><span class="st-id">[1]</span>Acquire<br/>&#10003;</div>
    <div class="st-box done"><span class="st-id">[2]</span>Norm<br/>&#10003;</div>
    <div class="st-box done"><span class="st-id">[3]</span>Dedup<br/>&#10003;</div>
    <div class="st-box done"><span class="st-id">[4]</span>Sample<br/>&#10003;</div>
    <div class="st-box active"><span class="st-id">[5]</span>Pilot<br/>&#9679;</div>
    <div class="st-box next"><span class="st-id">[6]</span>Revise<br/>&hellip;</div>
    <div class="st-box next"><span class="st-id">[7]</span>QC&lt;5%<br/>&hellip;</div>
    <div class="st-box later"><span class="st-id">[8]</span>Augment<br/>GĐ2</div>
    <div class="st-box done"><span class="st-id">[9]</span>Split<br/>&#10003;</div>
    <div class="st-box later"><span class="st-id">[10]</span>Models<br/>GĐ2</div>
    <div class="st-box later"><span class="st-id">[11]</span>Release<br/>GĐ2</div>
    <div class="st-box later"><span class="st-id">[12]</span>Maintain<br/>GĐ2</div>
  </div>

  <table>
    <thead>
      <tr>
        <th style="width:31%;">Phân vùng Master Đóng băng (<code>split_ids.json</code>)</th>
        <th style="width:10%;" class="tc">Số câu</th>
        <th style="width:11%;" class="tc">Số Triplet</th>
        <th style="width:13%;" class="tc">Câu rỗng []</th>
        <th style="width:19%;" class="tc">Cực tính (NEG/NEU/POS)</th>
        <th style="width:16%;" class="tc">Hàng đợi Bước 4</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Real Train</strong> (<code>news</code> 2,141 / <code>social</code> 3,363)</td>
        <td class="tc">5,504</td>
        <td class="tc">6,767</td>
        <td class="tc">530 (9.63%)</td>
        <td class="tc">5,054 / 1,182 / 531</td>
        <td class="tc"><strong>1,168</strong> (chia 50&ndash;50)</td>
      </tr>
      <tr>
        <td><strong>Frozen Dev</strong> (100% dữ liệu thật)</td>
        <td class="tc">688</td>
        <td class="tc">853</td>
        <td class="tc">69 (10.03%)</td>
        <td class="tc">660 / 124 / 69</td>
        <td class="tc"><strong>146</strong> (kiểm kép 100%)</td>
      </tr>
      <tr>
        <td><strong>Frozen Test</strong> (100% dữ liệu thật)</td>
        <td class="tc">688</td>
        <td class="tc">880</td>
        <td class="tc">61 (8.87%)</td>
        <td class="tc">678 / 134 / 68</td>
        <td class="tc"><strong>118</strong> (kiểm kép 100%)</td>
      </tr>
      <tr>
        <td><strong>Synthetic Train-Only</strong> (Chuyên gia + CDA + LLM tạo sinh)</td>
        <td class="tc">5,869</td>
        <td class="tc">7,118</td>
        <td class="tc">192 (3.27%)</td>
        <td class="tc">2,303 / 1,375 / 3,440</td>
        <td class="tc">Xử lý lại ở GĐ2 (M0&ndash;M6)</td>
      </tr>
    </tbody>
  </table>

  <div class="sec-title">
    <span class="sec-num">5</span>
    <h2>Lộ trình Thực nghiệm Tiếp theo (Giai đoạn 2 &mdash; Sau khi Khóa Master v2)</h2>
    <span class="sec-tag">Trình tự 4 bước: 2.1 &rarr; 2.2 &rarr; 2.3 &rarr; 2.4</span>
  </div>

  <div class="p2-grid">
    <div class="p2-card">
      <div class="p2-kicker">Bước 2.1 &mdash; Phân tích Lỗi Nền (Before Augmentation)</div>
      <div class="p2-title">Huấn luyện Baseline &amp; Chẩn đoán 6 Nhóm Lỗi (E1&ndash;E6)</div>
      <p class="p2-body">
        Huấn luyện lại dàn mô hình nền (<code>PhoBERT</code>, <code>BARTpho</code>, <code>XLM-R/V</code>, <code>mT5</code>) trên Master v2 và chạy <code>error_analysis_aste.py</code> phân rã 6 nhóm lỗi (<code>E1&ndash;E6</code>), đường cong F1 theo độ dài Opinion &amp; dấu phẩy, lát cắt <code>News vs. Social</code> để định vị đúng nút thắt.
      </p>
    </div>
    <div class="p2-card">
      <div class="p2-kicker">Bước 2.2 &mdash; Làm giàu Dữ liệu Bảo toàn Span (M0&ndash;M6)</div>
      <div class="p2-title">Thử nghiệm 6 Phương pháp Tăng cường Dữ liệu</div>
      <p class="p2-body">
        Từ các nhóm lỗi định danh ở Bước 2.1, triển khai 6 phương pháp làm giàu (Expert Gazetteer, Minimal-Edit CDA v2, Entity Swap + PhoBERT-MLM, T2S/GenDA, LLM+Self-Reflection Verifier &amp; KS-Gated Mixture) ràng buộc <strong>KS-test &lt; 0.25</strong> &amp; Human Accept-Rate.
      </p>
    </div>
    <div class="p2-card">
      <div class="p2-kicker">Bước 2.3 &mdash; Phân tích Lỗi Đối chứng (After Augmentation)</div>
      <div class="p2-title">Đánh giá Tác động Sau Làm giàu &amp; Sanity Check</div>
      <p class="p2-body">
        Chạy lại bộ phân tích lỗi <code>E1&ndash;E6</code> sau làm giàu để lượng hóa chính xác nhóm lỗi nào giảm mạnh, xác nhận không phát sinh hiện tượng phình span Opinion, kèm 12 Case Studies và đối chứng chéo trên <code>SemEval 14res/16res</code> <span class="cite">[6]</span>.
      </p>
    </div>
    <div class="p2-card">
      <div class="p2-kicker">Bước 2.4 &mdash; Thực nghiệm Bỏ Mẫu Gán tay (Ablation)</div>
      <div class="p2-title">Kiểm chứng Đóng góp của Tập Mẫu Đã Gán tay vs. LLM</div>
      <p class="p2-body">
        Thực nghiệm kiểm soát kích thước trên cùng <code>test = 688</code>: Full 5,504 vs. Bỏ nhóm mẫu gán tay (3,477) vs. Thay bằng nhãn LLM + đối đầu trực tiếp trên tập <code>2,027</code> câu gán tay (Human vs. LLM Raw vs. LLM+Verifier) kèm phân tích Pareto chi phí/F1.
      </p>
    </div>
  </div>

  <div class="sec-title">
    <span class="sec-num">6</span>
    <h2>Tài liệu Tham khảo (References)</h2>
    <span class="sec-tag">Chuẩn trích dẫn học thuật</span>
  </div>

  <div class="refs-box">
    <div class="refs-grid">
      <p class="ref-item"><span class="ref-num">[1]</span> R. Artstein &amp; M. Poesio (2008). <em>Inter-Coder Agreement for Computational Linguistics</em>. Computational Linguistics, 34(4):555&ndash;596.</p>
      <p class="ref-item"><span class="ref-num">[2]</span> J. R. Landis &amp; G. G. Koch (1977). <em>The Measurement of Observer Agreement for Categorical Data</em>. Biometrics, 33(1):159&ndash;174.</p>
      <p class="ref-item"><span class="ref-num">[3]</span> G. Hripcsak &amp; A. S. Rothschild (2005). <em>Agreement, the F-Measure, and Reliability in Information Retrieval</em>. JAMIA, 12(3):296&ndash;298.</p>
      <p class="ref-item"><span class="ref-num">[4]</span> K. T.-T. Nguyen et al. (2021). <em>Span Detection for Aspect-Based Sentiment Analysis in Vietnamese (UIT-ViSD4SA)</em>. Proc. PACLIC 35, pp. 318&ndash;328.</p>
      <p class="ref-item"><span class="ref-num">[5]</span> T. V. Dang, D. N. Hao &amp; N. L.-T. Nguyen (2024). <em>Vi-AbSQA: Multi-task Prompt Instruction Tuning Model for Vietnamese Aspect-based Sentiment Quadruple Analysis</em>. ACM TALLIP, DOI: 10.1145/3676886.</p>
      <p class="ref-item"><span class="ref-num">[6]</span> M. Lango, B. Naglik, M. Lango &amp; I. Naglik (2024). <em>Polish-ASTE: Aspect-Sentiment Triplet Extraction Datasets for Polish</em>. Proc. LREC-COLING 2024, pp. 12821&ndash;12828.</p>
      <p class="ref-item" style="grid-column: 1 / -1;"><span class="ref-num">[7]</span> C. Zorenb&ouml;hmer, S. Schmidt, D. Hanny &amp; B. Resch (2026). <em>EmoGRACE: Aspect-Based Emotion Analysis for Social Media Data</em>. Social Network Analysis and Mining (SNAM), 16(1):42, DOI: 10.1007/s13278-026-01585-5.</p>
    </div>
  </div>

  <div class="callout callout-emerald" style="margin-bottom:0;padding:6px 10px;">
    <strong>Mốc Báo cáo Kế tiếp:</strong> Ngay khi hoàn tất <strong>Bước 3 (4 vòng Pilot IAA &mdash; 350 mẫu)</strong>, nhóm sẽ gửi Thầy Bảng Đường cong học IAA (R1&ndash;R4) kèm biên bản phân xử và Guideline Final Lock để Thầy duyệt trước khi mở Bước 4 (1,432 câu) và Giai đoạn 2.
  </div>

  <div class="page-footer">
    <span>Dự án RadiNet &mdash; Báo cáo Quy trình Chuẩn hóa Dữ liệu ASTE (v2.1)</span>
    <span>Nhóm thực hiện: Thuận &amp; Hưng &bull; Commit nền: fe548c0</span>
    <span class="pf-page">Trang 3 / 3</span>
  </div>
</div>

</body>
</html>
"""


def build_pdf() -> None:
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    browser = find_browser()

    with tempfile.TemporaryDirectory(prefix="radinet_pdf_") as tmpdir:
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
