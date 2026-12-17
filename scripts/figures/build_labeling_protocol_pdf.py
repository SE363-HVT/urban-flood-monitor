#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/figures/build_labeling_protocol_pdf.py
--------------------------------------------------------------------------------
Generates a publication-grade 3-page A4 monochrome academic report (black,
charcoal, gray, white — ACL/IEEE technical report style) for the research
advisor, covering:
  - Page 1: Title header, metadata, scope summary & minimalist 5-step vector flowchart
  - Page 2: Detailed 5-step protocol + 4-round Pilot IAA design & Target Stopping Gate
  - Page 3: 4-paper benchmark, 12-stage progress, frozen corpus stats, Phase 2 roadmap,
            Metrics Glossary (IAA, Cohen's kappa, Pairwise F1, Jaccard, KS-test, QC...) & References

Output:
  documents/dataset_pipeline_v2/BAO_CAO_QUY_TRINH_GAN_NHAN_VA_CHUAN_HOA_DATASET_RADINET_V2.pdf
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_annotation_comparison_pdf import svg_radinet_v2  # noqa: E402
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
    color: #111827;
    font-family: "Segoe UI", "Calibri", Arial, sans-serif;
    font-size: 8.6pt;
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

  /* Running Header (Pages 2-3) */
  .running-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 16px;
    border-bottom: 1px solid #9ca3af;
    padding-bottom: 4px;
    margin-bottom: 8.5px;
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
    padding-top: 4px;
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
    font-size: 14.2pt;
    line-height: 1.25;
    font-weight: 800;
    letter-spacing: -0.15px;
    color: #111827;
  }
  .doc-sub {
    margin: 0;
    font-size: 8.45pt;
    color: #374151;
    line-height: 1.4;
  }

  /* Metadata Bar */
  .meta-bar {
    display: grid;
    grid-template-columns: 1.08fr 1.28fr 1.06fr 1.28fr;
    gap: 8px;
    margin-bottom: 12px;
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
    font-size: 8.05pt;
    font-weight: 600;
    color: #111827;
    line-height: 1.28;
  }

  /* Abstract / Scope Note on Page 1 */
  .scope-box {
    border: 1px solid #d1d5db;
    border-left: 3px solid #111827;
    background: #f9fafb;
    border-radius: 4px;
    padding: 8px 11px;
    margin-bottom: 13px;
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
    margin: 0 0 6.5px 0;
    padding-bottom: 3px;
    border-bottom: 1.5px solid #111827;
  }
  .sec-num {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 17px;
    height: 17px;
    border-radius: 3px;
    background: #111827;
    color: #ffffff;
    font-size: 7.8pt;
    font-weight: 700;
    flex-shrink: 0;
  }
  .sec-title h2 {
    margin: 0;
    font-size: 9.55pt;
    font-weight: 700;
    color: #111827;
    letter-spacing: -0.1px;
  }
  .sec-title .sec-tag {
    margin-left: auto;
    font-size: 6.8pt;
    font-weight: 600;
    color: #374151;
    background: #f3f4f6;
    border: 1px solid #d1d5db;
    padding: 1.5px 7px;
    border-radius: 3px;
    white-space: nowrap;
    flex-shrink: 0;
  }

  /* Diagram Container */
  .diagram-box {
    border: 1px solid #d1d5db;
    border-radius: 5px;
    background: #ffffff;
    padding: 11px 10px 8px 10px;
    margin-bottom: 7px;
  }
  .diagram-caption {
    font-size: 7.6pt;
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
    gap: 18px;
    font-size: 7.35pt;
    color: #374151;
    margin-top: 7px;
    padding-top: 6px;
    border-top: 1px dashed #d1d5db;
  }
  .legend-item {
    display: inline-flex;
    align-items: center;
    gap: 5px;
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
  .sw-done   { background: #1f2937; border: 1px solid #111827; }
  .sw-active { background: #e5e7eb; border: 1.6px solid #111827; }
  .sw-next   { background: #ffffff; border: 1.3px dashed #6b7280; }
  .sw-gate   { background: #111827; border: 1px solid #111827; border-radius: 99px; }

  /* Step Cards (Page 2) */
  .steps-list {
    display: flex;
    flex-direction: column;
    gap: 5px;
    margin-bottom: 9px;
  }
  .step-card {
    display: grid;
    grid-template-columns: 24px 1fr;
    gap: 8px;
    border: 1px solid #d1d5db;
    border-left: 3px solid #111827;
    border-radius: 4px;
    padding: 5px 8.5px;
    background: #ffffff;
  }
  .step-card.done   { border-left-color: #111827; background: #ffffff; }
  .step-card.active { border-left-color: #111827; border-width: 1.2px 1.2px 1.2px 3.5px; background: #f3f4f6; }
  .step-card.next   { border-left-color: #6b7280; border-style: dashed dashed dashed solid; background: #fafafa; }

  .step-badge-num {
    width: 22px;
    height: 22px;
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    font-size: 8.6pt;
    margin-top: 1px;
  }
  .step-card.done   .step-badge-num { background: #111827; color: #ffffff; }
  .step-card.active .step-badge-num { background: #374151; color: #ffffff; }
  .step-card.next   .step-badge-num { background: #ffffff; color: #374151; border: 1.3px solid #6b7280; }

  .step-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 1.5px;
  }
  .step-name {
    font-size: 8.35pt;
    font-weight: 700;
    color: #111827;
  }
  .pill {
    font-size: 6.3pt;
    font-weight: 700;
    padding: 1px 6px;
    border-radius: 3px;
    letter-spacing: 0.2px;
    white-space: nowrap;
    flex-shrink: 0;
  }
  .pill-done   { background: #111827; color: #ffffff; border: 1px solid #111827; }
  .pill-active { background: #ffffff; color: #111827; border: 1.3px solid #111827; }
  .pill-next   { background: #f3f4f6; color: #4b5563; border: 1px dashed #6b7280; }

  .step-body {
    font-size: 7.45pt;
    color: #374151;
    margin: 0;
    line-height: 1.31;
  }
  .step-meta {
    margin-top: 2px;
    font-size: 6.9pt;
    color: #4b5563;
  }

  code {
    font-family: "Consolas", monospace;
    font-size: 6.95pt;
    background: #f3f4f6;
    color: #111827;
    padding: 0.5px 3px;
    border-radius: 2px;
    border: 0.5px solid #e5e7eb;
  }
  th code {
    background: rgba(255, 255, 255, 0.14);
    color: #f9fafb;
    border-color: rgba(255, 255, 255, 0.25);
  }
  .cite {
    font-weight: 700;
    color: #111827;
  }

  /* Tables — Classic Booktabs / Academic Style */
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 7.25pt;
    margin-bottom: 6.5px;
  }
  th {
    background: #1f2937;
    color: #ffffff;
    font-weight: 700;
    text-align: left;
    padding: 3.8px 5.5px;
    border: 1px solid #1f2937;
    line-height: 1.22;
  }
  td {
    padding: 3.4px 5.5px;
    border: 1px solid #d1d5db;
    vertical-align: top;
    line-height: 1.27;
    color: #1f2937;
  }
  tr:nth-child(even) td {
    background: #f9fafb;
  }
  tr.row-hl td {
    background: #f3f4f6 !important;
    border-top: 1.4px solid #374151;
    border-bottom: 1.4px solid #374151;
  }
  .tc { text-align: center; }

  /* Callout Boxes (Monochrome) */
  .callout {
    border-radius: 4px;
    padding: 6px 9px;
    margin-bottom: 6px;
    font-size: 7.25pt;
    line-height: 1.32;
    background: #f9fafb;
    border: 1px solid #d1d5db;
    border-left: 3px solid #111827;
    color: #1f2937;
  }
  .callout-title {
    font-weight: 700;
    font-size: 7.7pt;
    margin-bottom: 2.5px;
    color: #111827;
  }
  .callout ul {
    margin: 0;
    padding-left: 14px;
  }
  .callout li {
    margin-bottom: 2px;
  }
  .callout li:last-child { margin-bottom: 0; }

  /* 12-Stage Ribbon (Monochrome) */
  .stage-ribbon {
    display: grid;
    grid-template-columns: repeat(13, 1fr);
    gap: 2.5px;
    margin: 4px 0 6.5px 0;
  }
  .st-box {
    border-radius: 3px;
    padding: 2.5px 1.5px;
    text-align: center;
    border: 1px solid #d1d5db;
    background: #ffffff;
    font-size: 6.2pt;
    line-height: 1.15;
    color: #4b5563;
  }
  .st-box .st-id { font-weight: 800; display: block; font-size: 6.6pt; }
  .st-box.done   { background: #1f2937; border-color: #111827; color: #ffffff; }
  .st-box.active { background: #e5e7eb; border: 1.5px solid #111827; color: #111827; font-weight: 700; }
  .st-box.next   { background: #f9fafb; border: 1px dashed #6b7280; color: #374151; }
  .st-box.later  { background: #ffffff; border: 1px solid #e5e7eb; color: #9ca3af; }

  /* Phase 2 2x2 Grid (Monochrome) */
  .p2-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
    margin-bottom: 7px;
  }
  .p2-card {
    border: 1px solid #d1d5db;
    border-left: 2.8px solid #374151;
    border-radius: 4px;
    padding: 4.5px 7.5px;
    background: #fafafa;
  }
  .p2-kicker {
    font-size: 6.25pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.25px;
    color: #4b5563;
    margin-bottom: 1px;
  }
  .p2-title {
    font-size: 7.7pt;
    font-weight: 700;
    color: #111827;
    margin-bottom: 1.5px;
  }
  .p2-body {
    font-size: 6.95pt;
    color: #374151;
    line-height: 1.28;
    margin: 0;
  }

  /* Metrics Glossary (Page 3) */
  .glossary-box {
    border: 1px solid #d1d5db;
    border-radius: 4px;
    background: #f9fafb;
    padding: 5.5px 8px;
    margin-bottom: 7px;
  }
  .glossary-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 3px 12px;
    font-size: 6.75pt;
    color: #374151;
    line-height: 1.28;
  }
  .gl-item { margin: 0; }
  .gl-term { font-weight: 700; color: #111827; }

  /* References Box */
  .refs-box {
    border: 1px solid #d1d5db;
    border-radius: 4px;
    background: #ffffff;
    padding: 5px 8px;
    margin-bottom: 0;
  }
  .refs-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 2.5px 12px;
    font-size: 6.5pt;
    color: #374151;
    line-height: 1.26;
  }
  .ref-item { margin: 0; }
  .ref-num { font-weight: 700; color: #111827; }
</style>
</head>
<body>

<!-- ==================== PAGE 1 ==================== -->
<div class="page">
  <div class="doc-header">
    <div class="doc-kicker">
      <span>BÁO CÁO QUY TRÌNH NGHIÊN CỨU KHOA HỌC &bull; GỬI GIẢNG VIÊN HƯỚNG DẪN</span>
      <span>DỰ ÁN RADINET &bull; TP.HCM</span>
    </div>
    <h1>QUY TRÌNH GÁN NHÃN, ĐO ĐỘ ĐỒNG THUẬN (IAA) ĐA VÒNG &amp; CHUẨN HÓA BỘ DỮ LIỆU ASTE NGẬP LỤT ĐÔ THỊ (v2.1)</h1>
    <p class="doc-sub">
      Thiết kế tích hợp trọn bộ kết quả kiểm toán Stage-0 và khung 12 giai đoạn xây dựng tài nguyên ngữ liệu chuẩn quốc tế
      (tham chiếu <em>UIT-ViSD4SA</em> [4], <em>Vi-AbSQA</em> [5], <em>Polish-ASTE</em> [6], <em>EmoGRACE</em> [7]),
      nhằm chuẩn hóa quy trình gán nhãn, đo lường độ đồng thuận nhiều vòng nhỏ và kiểm soát chất lượng trước giai đoạn huấn luyện.
    </p>
  </div>

  <div class="meta-bar">
    <div class="meta-item">
      <div class="meta-label">Nhóm thực hiện</div>
      <div class="meta-val">Thuận &amp; Hưng (2 Annotator độc lập)</div>
    </div>
    <div class="meta-item">
      <div class="meta-label">Kho dữ liệu Master khóa</div>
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

  <div class="scope-box">
    <strong>Tóm tắt mục tiêu &amp; phạm vi:</strong> Thay vì gán lại từ đầu toàn bộ 6,880 câu thật, kiểm toán nền Stage-0 (200 mẫu) xác nhận tỷ lệ lệch schema chỉ <strong>2.50%</strong> (đạt ngưỡng &le; 10%), <strong>0</strong> cặp gần trùng lặp <code>train&harr;dev/test</code> và đã bóc sạch <strong>5,457 hashtag</strong>. Giai đoạn 1 tập trung chạy <strong>4 vòng Pilot mù cỡ mẫu đều nhau (4 &times; N = 100 = 400 câu)</strong> để hiệu chuẩn bộ luật và đo đường cong IAA đồng nhất phương sai, sau đó chuẩn hóa có mục tiêu trên <strong>1,432 câu thật</strong> bị gắn cờ dấu phẩy/dài và chốt kiểm định chéo chuyên gia (<strong>Expert QC &lt; 5%</strong> [6]). <em>Bản đối sánh sơ đồ chi tiết với 4 công trình quốc tế [4&ndash;7] được trình bày trong tài liệu gửi kèm.</em>
  </div>

  <div class="sec-title">
    <span class="sec-num">1</span>
    <h2>Sơ đồ Quy trình Gán nhãn &amp; Kiểm định Chất lượng RadiNet v2.1 (Chuẩn Bài báo)</h2>
    <span class="sec-tag">Giai đoạn 1: Khóa Dataset Chuẩn</span>
  </div>

  <div class="diagram-box" style="padding: 9px 8px 7px 8px;">
    __RADINET_WORKFLOW_SVG__

    <div class="legend-row" style="gap: 14px; margin-top: 5px; padding-top: 5px;">
      <span class="legend-item">
        <svg width="18" height="12" viewBox="0 0 20 13"><path d="M2,3 L2,10 A8,2.2 0 0 0 18,10 L18,3 Z" fill="#fff" stroke="#1f2937" stroke-width="1"/><ellipse cx="10" cy="3" rx="8" ry="2.2" fill="#f3f4f6" stroke="#1f2937" stroke-width="1"/></svg>
        Kho ngữ liệu / Đầu ra
      </span>
      <span class="legend-item">
        <svg width="18" height="11" viewBox="0 0 20 12"><rect x="1" y="1" width="18" height="10" rx="2" fill="#fff" stroke="#1f2937" stroke-width="1"/></svg>
        Bước xử lý / Đánh giá
      </span>
      <span class="legend-item">
        <svg width="18" height="11" viewBox="0 0 20 12"><rect x="1" y="1" width="18" height="10" rx="2" fill="#f3f4f6" stroke="#111827" stroke-width="1.3"/></svg>
        Gán nhãn thủ công
      </span>
      <span class="legend-item">
        <svg width="15" height="12" viewBox="0 0 16 13"><polygon points="8,1 15,6.5 8,12 1,6.5" fill="#fff" stroke="#111827" stroke-width="1.2"/></svg>
        Cổng quyết định (IAA / QC)
      </span>
      <span class="legend-item">
        <svg width="18" height="11" viewBox="0 0 20 12"><rect x="1" y="1" width="18" height="10" rx="2" fill="#fafafa" stroke="#9ca3af" stroke-width="0.9" stroke-dasharray="3,2"/></svg>
        Phân pha quy trình
      </span>
    </div>
  </div>
  <div class="diagram-caption" style="margin-bottom: 11px;">
    Hình 1. Lưu đồ 4 pha chuẩn hóa và kiểm định chất lượng bộ dữ liệu ASTE RadiNet v2.1 (TP.HCM) theo phong cách bài báo quốc tế (ACL / LREC / ACM TALLIP).
  </div>

  <div class="sec-title">
    <span class="sec-num" style="width:22px;font-size:7pt;">1.1</span>
    <h2>Ánh xạ 4 Pha Quy trình &harr; Khung 12 Giai đoạn &amp; Cổng Dừng Mục tiêu tại R4</h2>
    <span class="sec-tag">Tóm tắt Đầu vào / Đầu ra</span>
  </div>

  <table style="margin-bottom: 9px; font-size: 7.45pt;">
    <thead>
      <tr>
        <th style="width:23%;">Pha trong Hình 1</th>
        <th style="width:15%;" class="tc">Khung 12 GĐ</th>
        <th style="width:39%;">Hoạt động Cốt lõi &amp; Cơ chế Kiểm soát</th>
        <th style="width:23%;">Đầu ra / Ngưỡng Nghiệm thu</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Pha I. Kiểm toán &amp; Bộ luật</strong></td>
        <td class="tc">[0]&ndash;[3], [9]</td>
        <td>Bóc 5,457 hashtag; kiểm định 0 gần trùng (TF-IDF/Jaccard &ge; 0.90); audit 200 mẫu đo Schema Drift; ban hành Cẩm nang v2.1.</td>
        <td>Drift <strong>2.50% &le; 10%</strong>; khóa <code>master_frozen</code> &amp; chia tập 80/10/10.</td>
      </tr>
      <tr>
        <td><strong>Pha II. Pilot Mù &amp; Đo IAA</strong></td>
        <td class="tc">[4]&ndash;[5]</td>
        <td>Lấy mẫu phân tầng <strong>4 vòng đều &times; N = 100</strong> (<code>0</code> câu <code>test</code> ở R1&ndash;R3); 2 người chấm mù cách ly; phân xử 100% ca lệch &amp; khóa luật sau R3.</td>
        <td><strong>Cổng R4:</strong> &kappa; &ge; 0.80/0.85; Asp &ge; 85%; Op IoU-50 &ge; 80%; Trip &ge; 65%.</td>
      </tr>
      <tr>
        <td><strong>Pha III. Chuẩn hóa Mục tiêu</strong></td>
        <td class="tc">[6]</td>
        <td>Rà soát <strong>1,432 câu thật</strong> bị cờ Opinion dấu phẩy/&ge;10 token trên luật đã khóa; kiểm kép 100% <code>dev/test</code> (264 câu), chia 50&ndash;50 <code>train</code>.</td>
        <td>Vá 5 ca drift Stage-0; log tỷ lệ <code>KEEP / TRIM / SPLIT</code>.</td>
      </tr>
      <tr>
        <td><strong>Pha IV. Hậu kiểm QC &amp; Khóa</strong></td>
        <td class="tc">[7] &rarr; GĐ2</td>
        <td>Kiểm chéo ngẫu nhiên <strong>200 câu</strong> (100 câu/bên) đo tỷ lệ chỉnh sửa hậu kỳ theo chuẩn <em>Polish-ASTE</em> [6]; đồng bộ splits bất biến.</td>
        <td><strong>Expert QC &lt; 5.0%</strong>; khóa <code>master_v2_clean</code> (12,749 câu).</td>
      </tr>
    </tbody>
  </table>

  <div class="callout" style="margin-bottom: 0;">
    <div class="callout-title">Chuyển tiếp sang Giai đoạn 2 (Thực nghiệm Mô hình &amp; Làm giàu Dữ liệu)</div>
    Sau khi hoàn tất Pha IV và khóa <code>master_v2_clean_12k7.jsonl</code>, nhóm thực hiện tuần tự 4 bước thực nghiệm trên cùng tập kiểm thử cố định (<code>test = 688</code>):
    <strong>(2.1)</strong> Huấn luyện nền &amp; Phân tích lỗi E1&ndash;E6 &rarr; <strong>(2.2)</strong> Làm giàu dữ liệu bảo toàn span (M0&ndash;M6, KS &lt; 0.25) &rarr;
    <strong>(2.3)</strong> Phân tích lỗi đối chứng &amp; Sanity Check SemEval &rarr; <strong>(2.4)</strong> Ablation bỏ mẫu gán tay vs. LLM <em>(chi tiết tại Mục 5, Trang 3)</em>.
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
          Audit <code>200</code> mẫu thật xác nhận tỷ lệ lệch schema hạ tầng chỉ <strong>2.50%</strong> (<code>5/200</code>, 95% Wilson CI <code>[1.07%, 5.72%] &le; 10%</code> &mdash; PASS Gate 1A), giữ nguyên khung <em>Location-Anchored Flood Impact ASTE</em> mà không cần gán lại toàn bộ <code>6,880</code> câu thật. Đã bóc sạch <strong>5,457 hashtag</strong>, kiểm định <strong>0</strong> cặp gần trùng <code>train&harr;dev/test</code> (TF-IDF/Jaccard &ge; 0.90) và ban hành Cẩm nang v2.1 trị lỗi kéo Opinion qua dấu phẩy (mốc IAA cũ chỉ đạt <code>31.16%</code> Strict F1).
        </p>
        <div class="step-meta"><strong>Khóa repo:</strong> <code>master_frozen_12k7.jsonl</code> (12,749 câu, 15,618 triplets, 0 lỗi index), <code>STAGE0_AUDIT_AND_FREEZE_REPORT.md</code>.</div>
      </div>
    </div>

    <div class="step-card done">
      <div class="step-badge-num">2</div>
      <div>
        <div class="step-head">
          <span class="step-name">Bước 2 &mdash; Lấy mẫu Phân tầng 4 Vòng Pilot Mù (4 &times; N = 100 = 400 câu) &amp; Hàng đợi Bước 4</span>
          <span class="pill pill-done">ĐÃ HOÀN TẤT &bull; [4]</span>
        </div>
        <p class="step-body">
          Script <code>sample_4round_pilot.py</code> trích 4 lô văn bản trắng 100% với <strong>cỡ mẫu đồng đều</strong> (<code>100 &ndash; 100 &ndash; 100 &ndash; 100 = 400</code> câu thật mới, loại trừ 200 mẫu Stage-0, tối đa hóa <code>parent_id</code> độc lập). Mỗi vòng cố định 7 tầng số nguyên tròn (<strong>40% câu khó</strong> dính dấu phẩy/Opinion dài, <strong>10% câu rỗng</strong>, 8% POS, 12% NEU); cách ly <strong>0 câu test</strong> khỏi <code>R1&ndash;R3</code> để tránh rò rỉ vào quá trình sửa luật.
        </p>
        <div class="step-meta"><strong>Khóa repo:</strong> <code>data/audit/iaa_4rounds/round_{1..4}/</code> (tách riêng <code>thuan/</code> &amp; <code>hung/</code>); <strong>28/28 unit tests PASS</strong>.</div>
      </div>
    </div>

    <div class="step-card active">
      <div class="step-badge-num">3</div>
      <div>
        <div class="step-head">
          <span class="step-name">Bước 3 &mdash; Chấm Mù Độc lập, Đo IAA 4 Vòng &amp; Đóng băng Guideline (Cổng Dừng Mục tiêu)</span>
          <span class="pill pill-active">&bull; ĐANG TRIỂN KHAI &bull; [5]</span>
        </div>
        <p class="step-body">
          Hai thành viên chấm mù độc lập từng vòng vào thư mục riêng, chạy <code>compute_iaa_round.py --round {k}</code> khóa <code>r{k}_metrics.json</code> (timestamp &amp; SHA-256) và xuất <code>r{k}_disagreements.csv</code> để họp phân xử 100% ca lệch thành <code>r{k}_gold.txt</code>. Sau <code>R1&ndash;R3</code>, nhóm cập nhật quy ước rồi <strong>đóng băng Guideline trước vòng R4 (100 câu)</strong> để thu đường cong học IAA khách quan công bố trong &sect;3.5.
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
    <h2>Thiết kế Phân tầng 4 Vòng Pilot Mù Đồng đều (4 &times; N = 100 = 400 Mẫu) &amp; Cổng Dừng</h2>
    <span class="sec-tag">Tham chiếu [1&ndash;6, 8, 9]</span>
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
        <td class="tc"><strong>Mốc v1</strong><br/><span style="font-size:6.5pt;color:#6b7280;">Stage-0</span></td>
        <td class="tc"><strong>200</strong></td>
        <td>100 train / 50 dev / 50 test<br/><span style="font-size:6.5pt;color:#6b7280;">(Đã loại khỏi R1&ndash;R4)</span></td>
        <td>79 News / 121 Social</td>
        <td class="tc">20 (10.0%)</td>
        <td><strong>Mốc đối chứng Before v2.1:</strong> Polarity &kappa; = <code>0.9048</code>, Aspect = <code>70.52%</code>, Op Strict = <code>39.91%</code>, Triplet Strict = <code>31.16%</code>.</td>
      </tr>
      <tr>
        <td class="tc"><strong>R1</strong></td>
        <td class="tc"><strong>100</strong></td>
        <td>90 train / 10 dev / <strong>0 test</strong></td>
        <td>~40 News / ~60 Social<br/><strong>40 câu khó (40%)</strong></td>
        <td class="tc">10 (10.0%)</td>
        <td>Chẩn đoán điểm lệch biên đầu tiên trên Cẩm nang v2.1 &rarr; Phân xử 100% ca lệch &rarr; Cập nhật <code>v2.1 &rarr; v2.2</code>.</td>
      </tr>
      <tr>
        <td class="tc"><strong>R2</strong></td>
        <td class="tc"><strong>100</strong></td>
        <td>90 train / 10 dev / <strong>0 test</strong></td>
        <td>~40 News / ~60 Social<br/><strong>40 câu khó (40%)</strong></td>
        <td class="tc">10 (10.0%)</td>
        <td>Siết quy ước cắt rìa &amp; tách đa triplet &rarr; Mục tiêu trung gian: Aspect &ge; 82%, Op IoU-50 &ge; 74%, Pol &kappa; &ge; 0.82 &rarr; <code>v2.3</code>.</td>
      </tr>
      <tr>
        <td class="tc"><strong>R3</strong></td>
        <td class="tc"><strong>100</strong></td>
        <td>90 train / 10 dev / <strong>0 test</strong></td>
        <td>~40 News / ~60 Social<br/><strong>40 câu khó (40%)</strong></td>
        <td class="tc">10 (10.0%)</td>
        <td>Xử lý ngoại lệ địa phương TP.HCM còn sót &rarr; <strong>ĐÓNG BĂNG GUIDELINE FINAL</strong> (cấm sửa luật sau R3).</td>
      </tr>
      <tr class="row-hl">
        <td class="tc"><strong>R4</strong><br/><span style="font-size:6.5pt;font-weight:700;color:#111827;">Chốt</span></td>
        <td class="tc"><strong>100</strong></td>
        <td><strong>60 train / 15 dev / 25 test</strong><br/><span style="font-size:6.5pt;color:#4b5563;">(Kiểm chứng tổng quát)</span></td>
        <td><strong>~40 News / ~60 Social</strong><br/><strong>40 câu khó (40%)</strong></td>
        <td class="tc"><strong>10 (10.0%)</strong></td>
        <td><strong>CỔNG DỪNG MỤC TIÊU</strong> <em>([1,2,4,5,6])</em>: <strong>Empty &kappa; &ge; 0.80 &bull; Polarity &kappa; &ge; 0.85 &bull; Aspect &ge; 85%</strong> <em>([4] &gt; 80%)</em> &bull; <strong>Op Strict &ge; 70% / IoU-50 &ge; 80% &bull; Triplet Strict &ge; 65% / IoU-50 &ge; 75%</strong>.</td>
      </tr>
    </tbody>
  </table>

  <div class="callout" style="margin-bottom:0;">
    <div class="callout-title">Cơ sở Khoa học của Cỡ mẫu Đồng đều (N = 100/vòng), Cổng Dừng &amp; Cơ chế Chống Thiên lệch IAA</div>
    <ul>
      <li><strong>Lý giải cỡ mẫu đồng đều N = 100/vòng (4 &times; 100 = 400 câu):</strong> Giữ phương sai ước lượng (&prop; 1/&radic;N) và tỷ lệ 7 tầng (<code>10+16+24+8+12+14+16 = 100</code>) bất biến giữa R1&ndash;R4. Theo công thức lực kiểm định &amp; độ rộng khoảng tin cậy của Cohen's &kappa; <span class="cite">[8, 9]</span>, lớp hiếm nhất (<code>[]</code>, <em>p</em> = 10%) cần <strong>N &ge; 89</strong> để đạt power 80% (&alpha; = 0.05, &kappa;<sub>0</sub> = 0.40 &rarr; &kappa;<sub>1</sub> = 0.80); tại <strong>N = 100</strong>, biên 95% CI hội tụ đồng thời (Polarity &kappa;: <code>&plusmn;0.103</code>, Span-F1: <code>&plusmn;0.070</code>, Empty &kappa;: <code>&plusmn;0.200</code>) và tổng 400/6,880 (<strong>5.81%</strong>; cộng Stage-0 đạt <strong>8.72%</strong>) khớp chuẩn kiểm định kép 5&ndash;10% <span class="cite">[1]</span>.</li>
      <li><strong>Cơ sở Cổng dừng mục tiêu:</strong> Ngưỡng <code>&kappa; &ge; 0.80&ndash;0.85</code> theo <em>Landis &amp; Koch</em> <span class="cite">[2]</span> &amp; <em>Artstein &amp; Poesio</em> <span class="cite">[1]</span> (khớp <em>Vi-AbSQA</em> <code>&kappa; = 0.81</code> <span class="cite">[5]</span>); <code>Aspect &ge; 85%</code> &amp; <code>IoU-50 &ge; 80%</code> siết chặt hơn ngưỡng <code>&gt; 80%</code> của <em>UIT-ViSD4SA</em> <span class="cite">[4]</span> (dùng Pairwise Span-F1 <span class="cite">[3]</span>).</li>
      <li><strong>Chống thiên lệch (Peer Conformity &amp; Shared-LLM Bias):</strong> Văn bản trắng 100%, cách ly tuyệt đối, khóa <code>r{k}_metrics.json</code> (SHA-256) trước khi họp phân xử. Vòng chốt <strong>R4 (100 câu)</strong> khuyến nghị chấm tay 100% để số liệu &sect;3.5 là <em>Pure Human Independent Agreement</em>.</li>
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
    <span class="rh-right">Mục 4&ndash;7: Đối chiếu, GĐ2, Chú giải &amp; Tham khảo</span>
  </div>

  <div class="sec-title">
    <span class="sec-num">4</span>
    <h2>Đối chiếu 4 Bài báo Quốc tế [4&ndash;7] &amp; Thống kê Kho Dữ liệu Master</h2>
    <span class="sec-tag">Benchmarking Resource Papers</span>
  </div>

  <table>
    <thead>
      <tr>
        <th style="width:15%;">Tiêu chí quy trình</th>
        <th style="width:16%;">UIT-ViSD4SA [4]<br/><span style="font-weight:400;font-size:6.4pt;color:#d1d5db;">(PACLIC 2021)</span></th>
        <th style="width:16%;">Vi-AbSQA [5]<br/><span style="font-weight:400;font-size:6.4pt;color:#d1d5db;">(ACM TALLIP 2024)</span></th>
        <th style="width:17%;">Polish-ASTE [6]<br/><span style="font-weight:400;font-size:6.4pt;color:#d1d5db;">(LREC-COLING 2024)</span></th>
        <th style="width:15%;">EmoGRACE [7]<br/><span style="font-weight:400;font-size:6.4pt;color:#d1d5db;">(SNAM 2026)</span></th>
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
        <td>Hậu kiểm 1 lô 50 mẫu</td>
        <td>1 pilot 50 mẫu + họp trực tiếp</td>
        <td><strong>4 vòng mù đều (4 &times; 100 = 400)</strong>;<br/><code>0</code> câu test trong R1&ndash;R3</td>
      </tr>
      <tr>
        <td><strong>Thước đo &amp; Gate</strong></td>
        <td>Pairwise F1 &gt; 80% (80.9%)</td>
        <td>Cohen's &kappa; = 0.81</td>
        <td>Sentence agree 78% + <strong>QC &lt; 5%</strong></td>
        <td>Biểu quyết ký tự &ge; 2/3 (89%)</td>
        <td><strong>Pairwise Span-F1 + Pol/Empty &kappa; + Expert QC &lt; 5%</strong></td>
      </tr>
      <tr>
        <td><strong>Chống rò rỉ &amp; Nguồn</strong></td>
        <td>Chia 7/1/2</td>
        <td>TF-IDF dedup; 7/1/2</td>
        <td>Tách báo chí OOD; 6/2/2</td>
        <td>75% rand / 25% disaster; 7/1/2</td>
        <td><strong>0 near-dup</strong> (TF-IDF/Jaccard &ge; 0.90) + tách cờ <code>news/social</code></td>
      </tr>
    </tbody>
  </table>

  <div class="stage-ribbon">
    <div class="st-box done"><span class="st-id">[0]</span>Spec &#10003;</div>
    <div class="st-box done"><span class="st-id">[1]</span>Acquire &#10003;</div>
    <div class="st-box done"><span class="st-id">[2]</span>Norm &#10003;</div>
    <div class="st-box done"><span class="st-id">[3]</span>Dedup &#10003;</div>
    <div class="st-box done"><span class="st-id">[4]</span>Sample &#10003;</div>
    <div class="st-box active"><span class="st-id">[5]</span>Pilot &bull;</div>
    <div class="st-box next"><span class="st-id">[6]</span>Revise</div>
    <div class="st-box next"><span class="st-id">[7]</span>QC&lt;5%</div>
    <div class="st-box later"><span class="st-id">[8]</span>Aug GĐ2</div>
    <div class="st-box done"><span class="st-id">[9]</span>Split &#10003;</div>
    <div class="st-box later"><span class="st-id">[10]</span>Model</div>
    <div class="st-box later"><span class="st-id">[11]</span>Release</div>
    <div class="st-box later"><span class="st-id">[12]</span>Maint.</div>
  </div>

  <table>
    <thead>
      <tr>
        <th style="width:32%;">Phân vùng Master Đóng băng (<code>split_ids.json</code>)</th>
        <th style="width:10%;" class="tc">Số câu</th>
        <th style="width:10%;" class="tc">Triplet</th>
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
        <td class="tc">Xử lý ở GĐ2 (M0&ndash;M6)</td>
      </tr>
    </tbody>
  </table>

  <div class="sec-title">
    <span class="sec-num">5</span>
    <h2>Lộ trình Thực nghiệm Tiếp theo (Giai đoạn 2 &mdash; Sau khi Khóa Master v2)</h2>
    <span class="sec-tag">Trình tự: 2.1 &rarr; 2.2 &rarr; 2.3 &rarr; 2.4</span>
  </div>

  <div class="p2-grid">
    <div class="p2-card">
      <div class="p2-kicker">Bước 2.1 &mdash; Phân tích Lỗi Nền (Before Augmentation)</div>
      <div class="p2-title">Huấn luyện Baseline &amp; Chẩn đoán 6 Nhóm Lỗi (E1&ndash;E6)</div>
      <p class="p2-body">
        Huấn luyện dàn mô hình nền (<code>PhoBERT</code>, <code>BARTpho</code>, <code>XLM-R/V</code>, <code>mT5</code>) trên Master v2 và chạy <code>error_analysis_aste.py</code> phân rã 6 nhóm lỗi, đường cong F1 theo độ dài Opinion &amp; lát cắt <code>News vs. Social</code>.
      </p>
    </div>
    <div class="p2-card">
      <div class="p2-kicker">Bước 2.2 &mdash; Làm giàu Dữ liệu Bảo toàn Span (M0&ndash;M6)</div>
      <div class="p2-title">Thử nghiệm 6 Phương pháp Tăng cường Dữ liệu</div>
      <p class="p2-body">
        Dựa trên lỗi ở 2.1, triển khai 6 phương pháp làm giàu (Expert Gazetteer, Minimal-Edit CDA v2, Entity Swap + PhoBERT-MLM, T2S/GenDA, LLM+Verifier &amp; KS-Gated Mixture) ràng buộc <strong>KS-test &lt; 0.25</strong> &amp; Human Accept-Rate.
      </p>
    </div>
    <div class="p2-card">
      <div class="p2-kicker">Bước 2.3 &mdash; Phân tích Lỗi Đối chứng (After Augmentation)</div>
      <div class="p2-title">Đánh giá Tác động Sau Làm giàu &amp; Sanity Check</div>
      <p class="p2-body">
        Chạy lại phân tích lỗi <code>E1&ndash;E6</code> sau làm giàu để lượng hóa mức giảm từng nhóm lỗi, kiểm chứng không phình span Opinion, kèm 12 Case Studies và Sanity Check trên <code>SemEval 14res/16res</code> <span class="cite">[6]</span>.
      </p>
    </div>
    <div class="p2-card">
      <div class="p2-kicker">Bước 2.4 &mdash; Thực nghiệm Bỏ Mẫu Gán tay (Ablation)</div>
      <div class="p2-title">Kiểm chứng Đóng góp Mẫu Gán tay vs. LLM</div>
      <p class="p2-body">
        Đối chứng trên cùng <code>test = 688</code>: Full 5,504 vs. Bỏ nhóm mẫu gán tay (3,477) vs. Thay bằng LLM + so trực tiếp trên <code>2,027</code> câu gán tay (Human vs. LLM Raw vs. LLM+Verifier) kèm phân tích Pareto chi phí/F1.
      </p>
    </div>
  </div>

  <div class="sec-title">
    <span class="sec-num">6</span>
    <h2>Chú giải Thuật ngữ &amp; Các Chỉ số Đánh giá (Metrics Glossary)</h2>
    <span class="sec-tag">Định nghĩa ngắn gọn các thước đo</span>
  </div>

  <div class="glossary-box">
    <div class="glossary-grid">
      <p class="gl-item"><span class="gl-term">&bull; IAA (Inter-Annotator Agreement):</span> Độ đồng thuận giữa hai người gán nhãn độc lập trên cùng tập văn bản trắng, dùng để chứng minh bộ luật rõ ràng và dữ liệu đáng tin cậy <span class="cite">[1]</span>.</p>
      <p class="gl-item"><span class="gl-term">&bull; Cohen's &kappa; (Kappa):</span> Thước đo đồng thuận cho biến phân loại rời rạc (Cực tính 3 lớp, Câu rỗng <code>[]</code> vs. Có nhãn) có hiệu chỉnh xác suất trùng ngẫu nhiên; &kappa; &ge; 0.80 đạt chuẩn xuất bản <span class="cite">[1,2]</span>.</p>
      <p class="gl-item"><span class="gl-term">&bull; Pairwise Span-F1:</span> F1 tính chéo giữa 2 người gán nhãn cho ranh giới span (Aspect/Opinion/Triplet), thay thế &kappa; vì số lượng span âm là vô hạn <span class="cite">[3]</span>.</p>
      <p class="gl-item"><span class="gl-term">&bull; Strict vs. IoU-50:</span> <em>Strict</em> đòi khớp 100% chỉ số token đầu&ndash;cuối; <em>IoU-50</em> chấp nhận cặp span giao nhau &ge; 50% (<code>|A&cap;B|/|A&cup;B| &ge; 0.50</code>) để đo đồng thuận ngữ nghĩa.</p>
      <p class="gl-item"><span class="gl-term">&bull; TF-IDF / Jaccard (&ge; 0.90):</span> Hai độ đo tương đồng văn bản (vector tần suất từ TF-IDF và tỷ lệ giao/hợp tập từ Jaccard) dùng để phát hiện và loại bỏ câu gần trùng lặp giữa <code>train</code> và <code>dev/test</code>.</p>
      <p class="gl-item"><span class="gl-term">&bull; Schema Drift &amp; Wilson CI:</span> Tỷ lệ mẫu sai lệch định nghĩa cấu trúc nhãn gốc; <em>Wilson 95% CI</em> là khoảng tin cậy thống kê cho tỷ lệ mẫu nhỏ (n = 200).</p>
      <p class="gl-item"><span class="gl-term">&bull; Expert QC Correction Rate:</span> Tỷ lệ % câu phải chỉnh sửa khi chuyên gia/người thứ hai hậu kiểm chéo ngẫu nhiên 200 câu sau gán nhãn; chuẩn <em>Polish-ASTE</em> yêu cầu &lt; 5% <span class="cite">[6]</span>.</p>
      <p class="gl-item"><span class="gl-term">&bull; KS-test (Kolmogorov&ndash;Smirnov):</span> Kiểm định sai khác giữa 2 phân phối độ dài Opinion (dữ liệu làm giàu vs. dữ liệu thật); <code>KS &lt; 0.25</code> đảm bảo dữ liệu sinh thêm không làm méo biên span.</p>
    </div>
  </div>

  <div class="sec-title">
    <span class="sec-num">7</span>
    <h2>Tài liệu Tham khảo (References)</h2>
    <span class="sec-tag">Chuẩn trích dẫn học thuật</span>
  </div>

  <div class="refs-box">
    <div class="refs-grid">
      <p class="ref-item"><span class="ref-num">[1]</span> R. Artstein &amp; M. Poesio (2008). <em>Inter-Coder Agreement for Computational Linguistics</em>. Computational Linguistics, 34(4):555&ndash;596.</p>
      <p class="ref-item"><span class="ref-num">[2]</span> J. R. Landis &amp; G. G. Koch (1977). <em>The Measurement of Observer Agreement for Categorical Data</em>. Biometrics, 33(1):159&ndash;174.</p>
      <p class="ref-item"><span class="ref-num">[3]</span> G. Hripcsak &amp; A. S. Rothschild (2005). <em>Agreement, the F-Measure, and Reliability in Information Retrieval</em>. JAMIA, 12(3):296&ndash;298.</p>
      <p class="ref-item"><span class="ref-num">[4]</span> K. T.-T. Nguyen et al. (2021). <em>Span Detection for Aspect-Based Sentiment Analysis in Vietnamese (UIT-ViSD4SA)</em>. Proc. PACLIC 35, pp. 318&ndash;328.</p>
      <p class="ref-item"><span class="ref-num">[5]</span> T. V. Dang, D. Hao &amp; N. Nguyen (2024). <em>Vi-AbSQA: Multi-task Prompt Instruction Tuning Model for Vietnamese Aspect-based Sentiment Quadruple Analysis</em>. ACM TALLIP, DOI: 10.1145/3676886.</p>
      <p class="ref-item"><span class="ref-num">[6]</span> M. Lango, B. Naglik, M. Lango &amp; I. Naglik (2024). <em>Polish-ASTE: Aspect-Sentiment Triplet Extraction Datasets for Polish</em>. Proc. LREC-COLING 2024, pp. 12821&ndash;12828.</p>
      <p class="ref-item"><span class="ref-num">[7]</span> C. Zorenb&ouml;hmer, S. Schmidt &amp; B. Resch (2026). <em>EmoGRACE: Aspect-based emotion analysis for social media data</em>. Social Network Analysis and Mining (SNAM), DOI: 10.1007/s13278-026-01585-5.</p>
      <p class="ref-item"><span class="ref-num">[8]</span> J. Sim &amp; C. C. Wright (2005). <em>The Kappa Statistic in Reliability Studies: Use, Interpretation, and Sample Size Requirements</em>. Physical Therapy, 85(3):257&ndash;268 (cùng A. B. Cantor 1996; Fleiss et al. 1969).</p>
      <p class="ref-item" style="grid-column: 1 / -1;"><span class="ref-num">[9]</span> A. Donner &amp; M. A. Rotondi (2010). <em>Sample Size Requirements for Interval Estimation of the Kappa Statistic for Interobserver Agreement Studies</em>. Int. J. Biostatistics, 6(1):Article 31.</p>
    </div>
  </div>

  <div class="page-footer">
    <span>Dự án RadiNet &mdash; Báo cáo Quy trình Chuẩn hóa Dữ liệu ASTE (v2.1)</span>
    <span>Nhóm thực hiện: Thuận &amp; Hưng</span>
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
        rendered_html = HTML_TEMPLATE.replace("__RADINET_WORKFLOW_SVG__", svg_radinet_v2())
        html_path.write_text(rendered_html, encoding="utf-8")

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
