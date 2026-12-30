#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
scripts/figures/build_00_doc_truoc_pdf.py
--------------------------------------------------------------------------------
Builds the minimalist, executive 3-page PDF guide placed at the ROOT of the
Google Drive submission folder (`Nhóm 9/00_DOC_TRUOC.pdf`) so advisors can
grasp all achievements, reading order, folder map, links, and setup effortlessly.
"""

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "documents" / "se363_final_report"
OUT_HTML = OUT_DIR / "00_DOC_TRUOC.html"
OUT_PDF = OUT_DIR / "00_DOC_TRUOC.pdf"


def find_browser() -> str:
    for cand in [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]:
        if Path(cand).exists():
            return cand
    raise FileNotFoundError("Chrome/Edge not found for headless PDF rendering.")


def get_git_head() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True
        ).strip()
    except Exception:
        return "f53ca94"


def build_html(git_short: str) -> str:
    return rf"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<title>00_DOC_TRUOC — Hướng dẫn Tra cứu Hồ sơ Nhóm 09 (RadiNet v2.0)</title>
<style>
  @page {{ size: A4; margin: 12mm 13mm 12mm 13mm; }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: "Segoe UI", Arial, sans-serif;
    color: #0f172a;
    font-size: 9.4pt;
    line-height: 1.44;
    background: #fff;
  }}
  .page {{
    page-break-after: always;
    height: 271mm;
    display: flex;
    flex-direction: column;
  }}
  .page:last-child {{ page-break-after: auto; }}
  .topbar {{
    display: flex;
    justify-content: space-between;
    font-size: 7.8pt;
    font-weight: 700;
    letter-spacing: 0.4px;
    color: #475569;
    text-transform: uppercase;
    border-bottom: 1px solid #cbd5e1;
    padding-bottom: 4.5px;
    margin-bottom: 10px;
  }}
  .hero {{
    border-left: 4.5px solid #1e3a5f;
    background: #f8fafc;
    padding: 11px 14px;
    margin-bottom: 12px;
    border-top: 1px solid #e2e8f0;
    border-right: 1px solid #e2e8f0;
    border-bottom: 1px solid #e2e8f0;
  }}
  .hero h1 {{
    font-size: 14.5pt;
    color: #1e3a5f;
    font-weight: 800;
    letter-spacing: -0.2px;
    margin-bottom: 4px;
  }}
  .hero .sub {{
    font-size: 9.3pt;
    color: #334155;
    margin-bottom: 7px;
  }}
  .meta {{
    display: flex;
    flex-wrap: wrap;
    gap: 14px;
    font-size: 8.5pt;
    color: #475569;
  }}
  .meta b {{ color: #0f172a; }}
  h2 {{
    font-size: 10.6pt;
    color: #1e3a5f;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.25px;
    border-bottom: 1.5px solid #1e3a5f;
    padding-bottom: 3px;
    margin: 11px 0 8px 0;
  }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 9px;
    margin-bottom: 10px;
  }}
  .kpi {{
    border: 1px solid #cbd5e1;
    border-top: 3px solid #1e3a5f;
    border-radius: 3px;
    padding: 8px 9px;
    background: #ffffff;
  }}
  .kpi.sage {{ border-top-color: #2f5d50; }}
  .kpi .val {{
    font-size: 10.3pt;
    font-weight: 800;
    color: #1e3a5f;
    line-height: 1.22;
    margin-bottom: 3px;
  }}
  .kpi.sage .val {{ color: #2f5d50; }}
  .kpi .lbl {{
    font-size: 8.1pt;
    color: #334155;
    line-height: 1.36;
  }}
  .order-list {{
    list-style: none;
    margin-bottom: 10px;
  }}
  .order-list li {{
    display: grid;
    grid-template-columns: 24px 1fr;
    gap: 9px;
    padding: 7px 0;
    border-bottom: 1px dashed #e2e8f0;
    align-items: start;
  }}
  .order-list li:last-child {{ border-bottom: none; }}
  .step-num {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 22px;
    height: 22px;
    border-radius: 50%;
    background: #1e3a5f;
    color: #fff;
    font-size: 8.5pt;
    font-weight: 800;
    margin-top: 1px;
  }}
  .note-strip {{
    background: #eef2f6;
    border: 1px solid #cbd5e1;
    border-left: 4px solid #2f5d50;
    border-radius: 3px;
    padding: 9px 12px;
    font-size: 8.6pt;
    color: #1e293b;
    margin-top: 6px;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 8.15pt;
    margin-bottom: 9px;
  }}
  th {{
    background: #1e3a5f;
    color: #fff;
    text-align: left;
    padding: 4.5px 6.5px;
    font-weight: 700;
    border: 1px solid #1e3a5f;
  }}
  td {{
    padding: 4.3px 6.5px;
    border: 1px solid #cbd5e1;
    vertical-align: top;
    line-height: 1.33;
  }}
  tr:nth-child(even) td {{ background: #f8fafc; }}
  code {{
    font-family: "Consolas", "Courier New", monospace;
    font-size: 7.85pt;
    background: #eef2f6;
    color: #0f172a;
    padding: 0.5px 3.5px;
    border-radius: 2px;
  }}
  pre {{
    background: #0f172a;
    color: #f1f5f9;
    font-family: "Consolas", "Courier New", monospace;
    font-size: 7.9pt;
    line-height: 1.44;
    padding: 9px 11px;
    border-radius: 3px;
    margin: 7px 0 10px 0;
    white-space: pre-wrap;
  }}
  .cm {{ color: #94a3b8; }}
  .kw {{ color: #93c5fd; font-weight: 700; }}
  .two-col {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin-bottom: 9px;
  }}
  .box {{
    border: 1px solid #cbd5e1;
    border-left: 3.5px solid #1e3a5f;
    border-radius: 3px;
    padding: 8px 10px;
    background: #f8fafc;
    font-size: 8.45pt;
  }}
  .box.sage {{ border-left-color: #2f5d50; }}
  .box h3 {{
    font-size: 9.0pt;
    color: #1e3a5f;
    margin-bottom: 4px;
  }}
  .box.sage h3 {{ color: #2f5d50; }}
  .box ul {{ padding-left: 15px; }}
  .box li {{ margin-bottom: 3.5px; }}
  .badge {{
    display: inline-block;
    font-size: 7.2pt;
    font-weight: 700;
    padding: 1px 5px;
    border-radius: 2px;
    background: #dcfce7;
    color: #166534;
    border: 1px solid #86efac;
    white-space: nowrap;
  }}
  .badge.keep {{
    background: #eef2f6;
    color: #334155;
    border-color: #cbd5e1;
  }}
  .aside {{
    background: #eef2f6;
    border-left: 4px solid #1e3a5f;
    padding: 10px 13px;
    font-size: 8.8pt;
    color: #1e293b;
    margin-top: 8px;
    line-height: 1.46;
  }}
  footer {{
    margin-top: auto;
    padding-top: 6px;
    border-top: 1px solid #cbd5e1;
    display: flex;
    justify-content: space-between;
    font-size: 7.8pt;
    color: #64748b;
  }}
  a {{ color: #1e3a5f; text-decoration: none; font-weight: 600; }}
</style>
</head>
<body>

<!-- ==================== PAGE 1 / 3 ==================== -->
<section class="page">
  <div class="topbar">
    <span>UIT · ĐHQG-HCM · KHOA CÔNG NGHỆ PHẦN MỀM · SE363.R11</span>
    <span>HỒ SƠ BÀN GIAO CUỐI KỲ · NHÓM 09</span>
  </div>

  <div class="hero">
    <h1>00_DOC_TRUOC — HƯỚNG DẪN TRA CỨU NHANH HỒ SƠ RADINET v2.0</h1>
    <div class="sub">Hệ thống Giám sát &amp; Cảnh báo Ngập lụt Đô thị Thời gian thực trên nền tảng Dữ liệu lớn và AI Đa phương thức (TP.HCM Mở rộng)</div>
    <div class="meta">
      <span><b>Nhóm 09:</b> Trần Minh Thuận (24521746) &amp; Phan Huỳnh Hưng (24520623)</span>
      <span><b>GVHD:</b> TS. Đỗ Trọng Hợp, ThS. Nguyễn Ngọc Quí</span>
      <span><b>Chốt bản nộp:</b> 30/12/2026</span>
    </div>
  </div>

  <h2>1. Tóm tắt Thành quả Đã Khóa &amp; Kiểm chứng Độc lập</h2>
  <div class="kpi-grid">
    <div class="kpi">
      <div class="val">12.749 câu / 16.627 bộ ba</div>
      <div class="lbl">Bộ dữ liệu <code>RadiNet v2.0 Clean</code> (6 nhánh đóng băng, <b>0</b> rò rỉ train/dev/test, dev=688, test=688).</div>
    </div>
    <div class="kpi sage">
      <div class="val">85,80% Strict · 92,61% IoU</div>
      <div class="lbl">Đồng thuận 2 người độc lập <b>IAA R4</b> (<code>v2.3-final</code>); hậu kiểm 200 câu train đạt lỗi xác nhận <b>2,50% &lt; 5%</b>.</div>
    </div>
    <div class="kpi">
      <div class="val">49,67% Strict · 66,73% IoU</div>
      <div class="lbl"><b>PhoBERT-base-v2 AllSyn</b> dẫn đầu 10 mô hình Đợt A (+3,80 vs. Real-only, <i>p</i>=0,0158); vận hành <code>HA1</code>.</div>
    </div>
    <div class="kpi sage">
      <div class="val">−11,47% lỗi · p_Holm = 0</div>
      <div class="lbl">Đợt B: M0–M6 (KS&lt;0,25), SemEval 72,50%/70,02%, H1−H3 = +10,56/+13,17 trên 688 test (10.000 lượt).</div>
    </div>
    <div class="kpi">
      <div class="val">90,00% Geo · 0 nhảy xa</div>
      <div class="lbl">Định vị OSM 3 cụm TP.HCM (88.012 đường, 168 phường/xã NQ 1685): mẫu độc lập N=150 đúng <b>135/150</b>.</div>
    </div>
    <div class="kpi sage">
      <div class="val">95,43% CV · 86,96% L3</div>
      <div class="lbl">Veracity LogReg (0 rò rỉ tương lai, 0 rejected lên bản đồ); Dashboard 2,77 ms, failover JSON nhanh <b>70×</b>.</div>
    </div>
  </div>

  <h2>2. Thứ tự Khuyến nghị Xem Hồ sơ cho Giảng viên (5 Bước Nhanh)</h2>
  <ol class="order-list">
    <li><span class="step-num">1</span><div><b>Xem Video Demo Hệ thống Vận hành Thực tế (3–5 phút):</b> <code>SE363.R11_Nhom9_Demo_HeThong_RadiNet_v2.mp4</code> — ghi hình trực tiếp hệ thống chạy thật trên Docker (Kafka KRaft, Redis, AI <code>HA1 AllSyn</code> 4/4, PySpark, Dashboard 7 phân hệ), phân tách minh bạch Chế độ Live (&lt;24h) và Chế độ Mô phỏng lịch sử, có lồng tiếng thuyết minh.</div></li>
    <li><span class="step-num">2</span><div><b>Đọc Báo cáo Tổng hợp Kỹ thuật (8 trang):</b> <code>BaoCao_TongHop_QuyTrinh_Dataset_DotA_DotB_RadiNet_30122026.pdf</code> — tóm tắt cô đọng toàn bộ quy trình chuẩn hóa bộ dữ liệu, chuỗi thực nghiệm Đợt A–B, kết quả kiểm thử vận hành <code>HA1</code>, hoàn tất <b>Task C1–C2</b> và kiến nghị xin phê duyệt <b>Task C3</b>.</div></li>
    <li><span class="step-num">3</span><div><b>Xem Báo cáo Đồ án Cuối kỳ (30 trang) &amp; Slide Bảo vệ (22 trang):</b> <code>SE363.R11_Nhom9_BaoCaoDoAn_RadiNet.pdf</code> (<code>.docx</code>) và <code>SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet.pdf</code> (<code>.pptx</code>). <i>Slide tiến độ ngày 18/12/2026 được giữ nguyên vẹn bản gốc không chỉnh sửa.</i></div></li>
    <li><span class="step-num">4</span><div><b>Kiểm tra Dữ liệu, Minh chứng IAA &amp; Benchmark của Cả 2 Thành viên:</b> mở thư mục <code>Project_Code_Dataset/</code> (các mục <code>01</code> → <code>06</code>: 6 bộ dữ liệu đóng băng, bài làm mù 4 vòng IAA của Thuận &amp; Hưng, hậu kiểm QC 200, toàn bộ kết quả huấn luyện GPU của Hưng và phiếu kiểm định của Thuận).</div></li>
    <li><span class="step-num">5</span><div><b>Kiểm tra Toàn vẹn SHA-256 &amp; Chạy Tái lập:</b> đối chiếu mã băm tại <code>Project_Code_Dataset/00_SHA256_VA_PHIEN_BAN_THUC_NGHIEM.md</code> (và <code>.json</code>) cùng hướng dẫn cài đặt đầy đủ tại <code>Project_Code_Dataset/README_LINK_REPO_VA_HUONG_DAN.md</code>.</div></li>
  </ol>

  <div class="note-strip">
    <b>Phân công đóng góp trong gói hồ sơ:</b> Toàn bộ tài nguyên trong thư mục <code>Nhóm 9/</code> hợp nhất đầy đủ sản phẩm của cả hai thành viên — <b>Trần Minh Thuận</b> (kiến trúc Big Data 5 tầng, GIS OSM 3 cụm, Veracity LogReg, Dashboard 7 phân hệ, chủ trì chuẩn hóa dữ liệu &amp; kiểm toán Đợt A–B–C) và <b>Phan Huỳnh Hưng</b> (gán nhãn độc lập IAA 4 vòng + GĐ [6], hậu kiểm QC 200, huấn luyện toàn bộ mô hình GPU Đợt A, M1–M6, SemEval 14res/16res, H1–H6 và phát hành trọng số <code>HA1 AllSyn</code> trên HuggingFace).
  </div>

  <footer>
    <span>RadiNet v2.0 · SE363.R11 Nhóm 09 · Kính trình TS. Đỗ Trọng Hợp &amp; ThS. Nguyễn Ngọc Quí</span>
    <span>Trang 1 / 3</span>
  </footer>
</section>

<!-- ==================== PAGE 2 / 3 ==================== -->
<section class="page">
  <div class="topbar">
    <span>RADINET v2.0 · CẤU TRÚC HỒ SƠ GOOGLE DRIVE &amp; LIÊN KẾT CHÍNH THỨC</span>
    <span>NHÓM 09 · 30/12/2026</span>
  </div>

  <h2>3. Cấu trúc Đầy đủ Hồ sơ Google Drive (Thư mục <code>Nhóm 9/</code>)</h2>
  <table>
    <thead>
      <tr><th style="width:39%">Đường dẫn Tệp / Thư mục</th><th style="width:48%">Nội dung chính &amp; Minh chứng</th><th style="width:13%">Trạng thái</th></tr>
    </thead>
    <tbody>
      <tr><td><code>00_DOC_TRUOC.pdf</code></td><td>Tài liệu dẫn đường nhanh 3 trang cho Giảng viên (chính tệp này).</td><td><span class="badge">Mới · 30/12</span></td></tr>
      <tr><td><code>SE363.R11_Nhom9_Demo_HeThong_RadiNet_v2.mp4</code></td><td>Video demo hệ thống vận hành thực tế 3–5 phút (lồng tiếng + nhạc nhẹ).</td><td><span class="badge">Mới · 30/12</span></td></tr>
      <tr><td><code>SE363.R11_Nhom9_BaoCaoDoAn_RadiNet.{{docx,pdf}}</code></td><td>Báo cáo đồ án SE363 bản v2.0 (30 trang chuẩn UIT, 11 Hình + 12 Bảng).</td><td><span class="badge">Cập nhật</span></td></tr>
      <tr><td><code>SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet.{{pptx,pdf}}</code></td><td>Slide bảo vệ cuối kỳ v2.0 (22 trang mẫu UIT Blue, chuẩn hóa Slide 16).</td><td><span class="badge">Cập nhật</span></td></tr>
      <tr><td><code>BaoCao_TongHop_QuyTrinh_Dataset_DotA_DotB_RadiNet_30122026.pdf</code></td><td>Báo cáo tổng hợp kỹ thuật 8 trang toàn bộ Dataset + Đợt A–B + C1–C2.</td><td><span class="badge">Cập nhật</span></td></tr>
      <tr><td><code>SE363.R11_Nhom9_Slide_BaoCaoTienDo_RadiNet.pptx</code></td><td>Slide báo cáo tiến độ ngày 18/12/2026 (khớp MD5 gốc <code>61671414…</code>).</td><td><span class="badge keep">Giữ nguyên</span></td></tr>
      <tr><td><code>Project_Code_Dataset/README_LINK_REPO_VA_HUONG_DAN.md</code></td><td>Cẩm nang cài đặt Big Data + AI, đường dẫn GIS/Sim &amp; lệnh chạy chuẩn.</td><td><span class="badge">Cập nhật</span></td></tr>
      <tr><td><code>Project_Code_Dataset/00_SHA256_VA_PHIEN_BAN_THUC_NGHIEM.{{md,json}}</code></td><td>Danh mục SHA-256 toàn phần, commit Git, HuggingFace rev &amp; tái lập.</td><td><span class="badge">Mới · 30/12</span></td></tr>
      <tr><td><code>Project_Code_Dataset/00_SourceCode_RadiNet_v2_Clean.zip</code></td><td>Mã nguồn sạch đầy đủ + JSON chạy Simulation/verify_ha1 (0 bí mật).</td><td><span class="badge">Cập nhật</span></td></tr>
      <tr><td><code>Project_Code_Dataset/01_Dataset_RadiNet_v2_Clean/</code></td><td>6 bộ đóng băng <code>aste_frozen_v2_*</code> (12.749 câu) + Cẩm nang v2.3-final.</td><td><span class="badge keep">Đã khóa</span></td></tr>
      <tr><td><code>Project_Code_Dataset/02_Minh_Chung_Dong_Thuan_IAA_QC/</code></td><td>Stage-0 (31,16% / 49,32% / 71,92%), Pilot 4 vòng R1–R4, GĐ [6] &amp; QC 200.</td><td><span class="badge keep">Đã khóa</span></td></tr>
      <tr><td><code>Project_Code_Dataset/03_Ket_Qua_Benchmark_DotA_DotB/</code></td><td>Đầy đủ Đợt A &amp; Đợt B (M0–M6, <code>m6_release_v1</code>, SemEval, E1–E6, H1–H6, <code>a_final</code>).</td><td><span class="badge">0 link gãy</span></td></tr>
      <tr><td><code>Project_Code_Dataset/04_Bao_Cao_Kiem_Dinh_PDF/</code></td><td>Trọn bộ 8 báo cáo kiểm định PDF qua mọi giai đoạn dự án.</td><td><span class="badge">Đầy đủ</span></td></tr>
      <tr><td><code>Project_Code_Dataset/05_GIS_Va_Checkpoints/</code></td><td>OSM SQLite (88.012 đường), 168 phường/xã, 122 CSGT, <code>ha1_files.json</code>, <code>HA1.md</code>.</td><td><span class="badge">0 link gãy</span></td></tr>
      <tr><td><code>Project_Code_Dataset/06_Bieu_Do_Va_Tai_Lieu_Ky_Thuat/</code></td><td>12 biểu đồ 2,5× DPI/SVG, công thức đo ASTE, kiến trúc 5 tầng &amp; log E2E 30/12.</td><td><span class="badge">Đầy đủ</span></td></tr>
    </tbody>
  </table>

  <h2>4. Liên kết Tài nguyên Chính thức &amp; Phiên bản Đã Khóa</h2>
  <table>
    <thead>
      <tr><th style="width:24%">Tài nguyên</th><th style="width:50%">Đường dẫn chính thức</th><th style="width:26%">Phiên bản / Mã khóa</th></tr>
    </thead>
    <tbody>
      <tr><td><b>Kho mã nguồn GitHub</b></td><td><a href="https://github.com/SE363-HVT/urban-flood-monitor">https://github.com/SE363-HVT/urban-flood-monitor</a></td><td>HEAD <code>{git_short}</code><br>(+ bản ZIP sạch trong gói Drive)</td></tr>
      <tr><td><b>Trọng số AI (HuggingFace)</b></td><td><a href="https://huggingface.co/RyanWithIT/radinet-v2-ha-checkpoints">https://huggingface.co/RyanWithIT/radinet-v2-ha-checkpoints</a></td><td><code>HA1 AllSyn</code> (14 tệp, ~1,1 GB)<br>Rev: <code>a602095b…5956bdb</code></td></tr>
      <tr><td><b>Thư mục Google Drive</b></td><td><a href="https://drive.google.com/drive/folders/18SWXYeYt5JnVMI9tUMfVIoZ5hS_yb8e7">https://drive.google.com/drive/folders/18SWXYeYt5JnVMI9tUMfVIoZ5hS_yb8e7</a></td><td>Nhóm 9 · Khớp MD5 hai chiều<br>với gói cục bộ (0 sai khác)</td></tr>
      <tr><td><b>Chỉ mục đường phố OSM</b></td><td><code>Project_Code_Dataset/05_GIS_Va_Checkpoints/osm_named_roads.sqlite3</code></td><td><code>vietnam-261121.osm.pbf</code><br>88.012 đoạn đường / 3 cụm TP.HCM</td></tr>
    </tbody>
  </table>

  <footer>
    <span>Toàn bộ liên kết nội bộ trong gói Drive đã được kiểm toán tự động: 0 liên kết gãy · 0 bí mật rò rỉ</span>
    <span>Trang 2 / 3</span>
  </footer>
</section>

<!-- ==================== PAGE 3 / 3 ==================== -->
<section class="page">
  <div class="topbar">
    <span>RADINET v2.0 · HƯỚNG DẪN KHỞI CHẠY TÁI LẬP &amp; KIẾN NGHỊ ĐỢT C</span>
    <span>NHÓM 09 · 30/12/2026</span>
  </div>

  <h2>5. Hướng dẫn Khởi chạy Nhanh Hệ thống RadiNet v2.0 (Từ GitHub hoặc ZIP)</h2>
  <div class="two-col">
    <div class="box">
      <h3>Yêu cầu Môi trường Hệ thống</h3>
      <ul>
        <li><b>Python 3.10+</b> (đã kiểm thử ổn định trên Windows 11, venv <code>.venv</code>).</li>
        <li><b>OpenJDK 17</b> (biến môi trường <code>JAVA_HOME</code> cho PySpark 4.2 + Delta Lake 4.4).</li>
        <li><b>Docker Desktop</b> (chạy Kafka 4.3.1 KRaft <code>:9092</code>, Kafka-UI <code>:8080</code>, Redis 7.2 <code>:6379</code>).</li>
        <li><b>FFmpeg</b> (hoặc gói Python <code>imageio-ffmpeg</code>) cho tách âm thanh Slow Path.</li>
      </ul>
    </div>
    <div class="box sage">
      <h3>Vị trí Tài nguyên Khi Chạy từ ZIP / GitHub</h3>
      <ul>
        <li><b>OSM SQLite (chép thủ công do gitignore):</b> chép <code>05_GIS_Va_Checkpoints/osm_named_roads.sqlite3</code> vào <code>data/osm_named_roads.sqlite3</code>.</li>
        <li><b>Dữ liệu Mô phỏng (3.818 mẫu) &amp; GIS JSON:</b> đã đóng gói sẵn trong cả GitHub và <code>00_SourceCode_RadiNet_v2_Clean.zip</code> (<code>data/processed/hcmc_flood_annotated_v1.json</code>).</li>
        <li><b>Trọng số HA1:</b> tải &amp; kiểm chứng tự động bằng 2 lệnh <code>install_ha1</code> và <code>verify_ha1 --activate</code>.</li>
      </ul>
    </div>
  </div>

  <pre><span class="cm"># Bước 1: Lấy mã nguồn (từ GitHub hoặc giải nén Project_Code_Dataset\00_SourceCode_RadiNet_v2_Clean.zip)</span>
<span class="kw">git clone</span> https://github.com/SE363-HVT/urban-flood-monitor.git ; <span class="kw">cd</span> urban-flood-monitor
<span class="kw">python</span> -m venv .venv ; .\.venv\Scripts\Activate.ps1

<span class="cm"># Bước 2: Cài đặt thư viện Big Data (requirements.txt) + thư viện AI &amp; Đa phương tiện</span>
<span class="kw">pip install</span> -r requirements.txt
<span class="kw">pip install</span> torch transformers sentencepiece fastapi uvicorn httpx yt-dlp tqdm opencv-python imageio-ffmpeg

<span class="cm"># Bước 3: Chép bản đồ OSM vào data/ + Tải và kích hoạt cặp trọng số HA1 AllSyn (đối chiếu 14 tệp &amp; 16 câu dev)</span>
<span class="kw">Copy-Item</span> "&lt;goi-Drive&gt;\Project_Code_Dataset\05_GIS_Va_Checkpoints\osm_named_roads.sqlite3" "data\osm_named_roads.sqlite3"
<span class="kw">python</span> -B -m scripts.benchmarks.install_ha1
<span class="kw">python</span> -B -m scripts.benchmarks.verify_ha1 --activate
<span class="kw">python</span> -B -m scripts.benchmarks.verify_ha1

<span class="cm"># Bước 4: Khởi động cụm Docker và chạy toàn hệ thống (Dashboard :8050 | AI :8001 | Kafka-UI :8080)</span>
<span class="kw">docker compose</span> -f bigdata/docker-compose.yml up -d
.\run_demo.ps1 live-ai      <span class="cm"># Chế độ Trực tiếp đa nguồn (&lt;24h) + AI 4/4 mô hình</span>
.\run_demo.ps1 sim-ai       <span class="cm"># Chế độ Mô phỏng lịch sử (3.818 sự kiện sạch) + AI 4/4 mô hình</span></pre>

  <h2>6. Tiêu chuẩn Kiểm toán Toàn vẹn, Bảo mật &amp; Minh bạch Học thuật</h2>
  <div class="two-col">
    <div class="box">
      <h3>Kiểm toán Gói Nộp Tự động</h3>
      <ul>
        <li><b>0 liên kết nội bộ gãy</b> trên toàn bộ tài liệu Markdown trong gói Drive (đã bổ sung đầy đủ <code>m6_release_v1/</code>, <code>m6_review_v1/</code>, <code>a_final_20261228/</code>, <code>BAN_GIAO_B1_B2.md</code>, <code>closure_step22_406668a.json</code>, <code>ha1_files.json</code>).</li>
        <li><b>0 bí mật / PII rò rỉ:</b> loại trừ tuyệt đối <code>.env</code>, token Apify/HF/GitHub, phiếu chấm cá nhân và bản ghi chưa ẩn danh.</li>
        <li><b>Danh mục SHA-256 đầy đủ:</b> kiểm tra toàn bộ tệp gói nộp tại <code>00_SHA256_VA_PHIEN_BAN_THUC_NGHIEM.md</code> (<code>.json</code>).</li>
      </ul>
    </div>
    <div class="box sage">
      <h3>Minh bạch Số liệu &amp; Trình diễn</h3>
      <ul>
        <li><b>Bảo toàn số liệu đã khóa:</b> giữ nguyên 100% nhãn <code>RadiNet v2.0 Clean</code>, Stage-0 (31,16% / 49,32% / 71,92%), IAA R1–R4, Đợt A–B và Slide tiến độ 18/12.</li>
        <li><b>Phân tách dữ liệu rõ ràng:</b> tách bạch bộ phát triển và tập đo độc lập (T-A1 N=150, T-A2 L3); phân biệt 1.960 ID huấn luyện đối chứng với 688 câu test ở Bảng 5.</li>
        <li><b>Video demo trung thực:</b> quay trực tiếp hệ thống chạy thật, gắn nhãn tường minh giữa Chế độ Live (&lt;24h) và Chế độ Mô phỏng lịch sử.</li>
      </ul>
    </div>
  </div>

  <div class="aside">
    <b>Lời kính trình Giảng viên Hướng dẫn (TS. Đỗ Trọng Hợp &amp; ThS. Nguyễn Ngọc Quí):</b><br>
    Nhóm 09 đã hoàn thiện trọn vẹn toàn bộ hạng mục của Đồ án môn học SE363 — gồm hệ thống Big Data 5 tầng vận hành thực tế tích hợp <code>HA1 AllSyn</code> (<b>Task C1</b>), bộ dữ liệu chuẩn hóa <code>RadiNet v2.0 Clean</code>, chuỗi thực nghiệm benchmark Đợt A–B, bộ hồ sơ báo cáo/slide/video demo và gói tài nguyên tái lập đã kiểm toán toàn vẹn trên Google Drive (<b>Task C2</b>). Nhóm kính mong Quý Thầy rà soát bộ hồ sơ và cho ý kiến phê duyệt định hướng nghiên cứu trước khi nhóm triển khai giai đoạn <b>Task C3</b> (Datasheet for Datasets, Zenodo DOI và bản thảo bài báo NCKH).
  </div>

  <footer>
    <span>Kiểm toàn vẹn SHA-256: Project_Code_Dataset/00_SHA256_VA_PHIEN_BAN_THUC_NGHIEM.md</span>
    <span>Trang 3 / 3</span>
  </footer>
</section>

</body>
</html>
"""


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    html = build_html(get_git_head())
    OUT_HTML.write_text(html, encoding="utf-8")
    browser = find_browser()
    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        f"--print-to-pdf={str(OUT_PDF)}",
        "--no-pdf-header-footer",
        OUT_HTML.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if res.returncode != 0 or not OUT_PDF.exists():
        raise RuntimeError(f"Failed rendering 00_DOC_TRUOC.pdf: {res.stderr}")
    print(f"[OK] Built {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
