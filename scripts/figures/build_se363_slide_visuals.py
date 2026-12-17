#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/figures/build_se363_slide_visuals.py
--------------------------------------------------------------------------------
Generates 2 crisp, large-font, jargon-free projection diagrams specifically for
the 15-slide UIT Blue PowerPoint presentation:
  - fig_slide_07_ai_flow.png     (Connected 2-Branch Multimodal AI Flowchart)
  - fig_slide_13_perf_chart.png  (Clean System Speed & Offline Geolocation Benchmark)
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
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]


def find_browser() -> str:
    for p in CHROME_CANDIDATES:
        if os.path.exists(p):
            return p
    for name in ("chrome", "msedge", "chromium"):
        found = shutil.which(name)
        if found:
            return found
    raise RuntimeError("No Chrome/Edge found.")


BASE_CSS = """
  * { box-sizing: border-box; -webkit-print-color-adjust: exact !important; }
  html, body {
    margin: 0; padding: 0; background: #ffffff; color: #0f172a;
    font-family: "Segoe UI", Arial, Helvetica, sans-serif;
    overflow: hidden;
  }
"""


# ==============================================================================
# SLIDE 7: COMPLETE CONNECTED 2-BRANCH AI FLOWCHART (BIG LEGIBLE FONT)
# ==============================================================================
def html_slide07_ai_flow() -> tuple[str, int, int]:
    w, h = 1160, 448
    html = f"""<!DOCTYPE html><html lang="vi"><head><meta charset="UTF-8"/>
<style>{BASE_CSS}
  .wrap {{ width: {w}px; height: {h}px; padding: 6px 8px; background: #ffffff; }}
</style></head><body><div class="wrap">
  <svg viewBox="0 0 1144 436" width="1144" height="436" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif">
    <defs>
      <marker id="ak" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
        <path d="M 0 1 L 9.5 5 L 0 9 z" fill="#1e3a5f"/>
      </marker>
      <marker id="am" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
        <path d="M 0 1 L 9.5 5 L 0 9 z" fill="#365b85"/>
      </marker>
    </defs>

    <!-- 1. INPUT BOX -->
    <rect x="6" y="140" width="166" height="148" rx="4" fill="#eef2f6" stroke="#1e3a5f" stroke-width="1.8"/>
    <rect x="6" y="140" width="166" height="34" rx="3" fill="#1e3a5f"/>
    <text x="89" y="162" text-anchor="middle" font-size="13" font-weight="700" fill="#ffffff">Tin báo đầu vào</text>
    <text x="89" y="200" text-anchor="middle" font-size="12.5" font-weight="600" fill="#1e293b">Nội dung chữ</text>
    <text x="89" y="224" text-anchor="middle" font-size="12.5" font-weight="600" fill="#1e293b">+ Ảnh / Video</text>
    <text x="89" y="248" text-anchor="middle" font-size="12.5" font-weight="600" fill="#1e293b">+ Vị trí &amp; Thời gian</text>
    <text x="89" y="274" text-anchor="middle" font-size="10.8" fill="#475569">(Từ luồng xử lý chính)</text>

    <!-- Connector: Input -> Diamond -->
    <line x1="172" y1="214" x2="206" y2="214" stroke="#1e3a5f" stroke-width="2.0" marker-end="url(#ak)"/>

    <!-- 2. DECISION DIAMOND -->
    <polygon points="274,152 340,214 274,276 208,214" fill="#ffffff" stroke="#1e3a5f" stroke-width="2.0"/>
    <text x="274" y="209" text-anchor="middle" font-size="13.5" font-weight="700" fill="#1e3a5f">Có Ảnh /</text>
    <text x="274" y="228" text-anchor="middle" font-size="13.5" font-weight="700" fill="#1e3a5f">Video?</text>

    <!-- Connected orthogonal path UP: Diamond -> Branch 1 -->
    <path d="M 274,152 L 274,76 L 386,76" fill="none" stroke="#1e3a5f" stroke-width="2.0" marker-end="url(#ak)"/>
    <rect x="284" y="47" width="92" height="22" rx="2" fill="#ffffff"/>
    <text x="288" y="63" font-size="12" font-weight="700" fill="#1e3a5f">Chỉ có chữ</text>

    <!-- Connected orthogonal path DOWN: Diamond -> Branch 2 -->
    <path d="M 274,276 L 274,316 L 386,316" fill="none" stroke="#365b85" stroke-width="2.0" marker-end="url(#am)"/>
    <rect x="284" y="324" width="94" height="22" rx="2" fill="#ffffff"/>
    <text x="288" y="340" font-size="12" font-weight="700" fill="#365b85">Có Ảnh/Video</text>

    <!-- 3. BRANCH 1: FAST PATH -->
    <rect x="388" y="12" width="516" height="132" rx="4" fill="#f8fafc" stroke="#1e3a5f" stroke-width="1.8"/>
    <rect x="388" y="12" width="516" height="34" rx="3" fill="#1e3a5f"/>
    <text x="646" y="34" text-anchor="middle" font-size="13.5" font-weight="700" fill="#ffffff">NHÁNH 1 — XỬ LÝ NHANH VĂN BẢN (PHOBERT • ~30–40 ms)</text>

    <text x="406" y="72" font-size="12.8" font-weight="700" fill="#0f172a">&bull; Rút trích trực tiếp 3 thông tin chính từ câu văn:</text>
    <text x="422" y="96" font-size="12.5" font-weight="600" fill="#1e3a5f">[Địa điểm ngập]   &rarr;   [Tình trạng nước]   &rarr;   [Mức độ: Nặng / Trung tính / Đã rút]</text>
    <text x="406" y="125" font-size="12.2" fill="#334155">&bull; Tự động chuyển sang bộ lọc nhanh dự phòng nếu quá tải để không gây nghẽn.</text>

    <!-- 4. BRANCH 2: SLOW PATH (CONNECTED SUB-NODES) -->
    <rect x="388" y="166" width="516" height="258" rx="4" fill="#ffffff" stroke="#365b85" stroke-width="1.8"/>
    <rect x="388" y="166" width="516" height="34" rx="3" fill="#365b85"/>
    <text x="646" y="188" text-anchor="middle" font-size="13.5" font-weight="700" fill="#ffffff">NHÁNH 2 — THẨM ĐỊNH ẢNH &amp; VIDEO (KHÔNG LƯU TỆP RÁC LÊN ĐĨA)</text>

    <!-- Sub-node 2A: CLIP -->
    <rect x="406" y="216" width="220" height="88" rx="3" fill="#f8fafc" stroke="#94a3b8" stroke-width="1.3"/>
    <text x="516" y="238" text-anchor="middle" font-size="12.8" font-weight="700" fill="#1e3a5f">1. Xem hình ảnh (CLIP)</text>
    <text x="516" y="261" text-anchor="middle" font-size="11.6" fill="#334155">Kiểm tra ảnh bài đăng có</text>
    <text x="516" y="279" text-anchor="middle" font-size="11.6" fill="#334155">thật sự là cảnh ngập nước</text>
    <text x="516" y="296" text-anchor="middle" font-size="11.2" font-weight="600" fill="#475569">hay đường khô / tin rác</text>

    <!-- Sub-node 2B: PhoWhisper -->
    <rect x="406" y="318" width="220" height="88" rx="3" fill="#f8fafc" stroke="#94a3b8" stroke-width="1.3"/>
    <text x="516" y="340" text-anchor="middle" font-size="12.8" font-weight="700" fill="#1e3a5f">2. Nghe tiếng (PhoWhisper)</text>
    <text x="516" y="363" text-anchor="middle" font-size="11.6" fill="#334155">Tách âm thanh trực tiếp</text>
    <text x="516" y="381" text-anchor="middle" font-size="11.6" fill="#334155">trên RAM, chuyển lời thoại</text>
    <text x="516" y="398" text-anchor="middle" font-size="11.2" font-weight="600" fill="#475569">tiếng Việt (&le;30s) thành chữ</text>

    <!-- Arrows merging 2A + 2B -> 2C (BARTpho) -->
    <path d="M 626,260 L 650,260 L 650,298 L 672,298" fill="none" stroke="#365b85" stroke-width="1.8" marker-end="url(#am)"/>
    <path d="M 626,362 L 650,362 L 650,326 L 672,326" fill="none" stroke="#365b85" stroke-width="1.8" marker-end="url(#am)"/>

    <!-- Sub-node 2C: BARTpho -->
    <rect x="674" y="236" width="212" height="150" rx="3" fill="#eef2f6" stroke="#1e3a5f" stroke-width="1.5"/>
    <text x="780" y="264" text-anchor="middle" font-size="13" font-weight="700" fill="#1e3a5f">3. Tổng hợp (BARTpho)</text>
    <line x1="690" y1="276" x2="870" y2="276" stroke="#cbd5e1" stroke-width="1"/>
    <text x="780" y="300" text-anchor="middle" font-size="12" fill="#1e293b">Gộp chú thích bài đăng</text>
    <text x="780" y="321" text-anchor="middle" font-size="12" fill="#1e293b">+ lời thoại video vừa gỡ</text>
    <text x="780" y="344" text-anchor="middle" font-size="12" font-weight="700" fill="#0f172a">&rarr; Rút trích địa điểm</text>
    <text x="780" y="365" text-anchor="middle" font-size="12" font-weight="700" fill="#0f172a">&amp; mức độ ngập chính xác</text>

    <!-- Arrows converging Branch 1 + Branch 2 -> Output Box -->
    <path d="M 904,76 L 934,76 L 934,196 L 958,196" fill="none" stroke="#1e3a5f" stroke-width="2.0" marker-end="url(#ak)"/>
    <path d="M 904,312 L 934,312 L 934,232 L 958,232" fill="none" stroke="#365b85" stroke-width="2.0" marker-end="url(#am)"/>

    <!-- 5. CONVERGED OUTPUT BOX -->
    <rect x="960" y="128" width="178" height="174" rx="4" fill="#1e3a5f"/>
    <text x="1049" y="156" text-anchor="middle" font-size="13.2" font-weight="700" fill="#ffffff">KẾT QUẢ AI</text>
    <line x1="976" y1="168" x2="1122" y2="168" stroke="#64748b" stroke-width="1"/>
    <text x="1049" y="193" text-anchor="middle" font-size="12.2" font-weight="600" fill="#f1f5f9">&bull; Tên đường / Khu vực</text>
    <text x="1049" y="216" text-anchor="middle" font-size="12.2" font-weight="600" fill="#f1f5f9">&bull; Mức độ ngập</text>
    <text x="1049" y="239" text-anchor="middle" font-size="12.2" font-weight="600" fill="#f1f5f9">&bull; Điểm xác nhận ảnh</text>
    <rect x="974" y="256" width="150" height="32" rx="3" fill="#ffffff"/>
    <text x="1049" y="277" text-anchor="middle" font-size="11.5" font-weight="700" fill="#1e3a5f">Chuyển Kiểm chứng &rarr;</text>
  </svg>
</div></body></html>"""
    return html, w, h


# ==============================================================================
# SLIDE 13: CLEAN PROJECTION BENCHMARK CHART (SPEED + GEOLOCATION BEFORE/AFTER)
# ==============================================================================
def html_slide13_perf_chart() -> tuple[str, int, int]:
    w, h = 1160, 448
    html = f"""<!DOCTYPE html><html lang="vi"><head><meta charset="UTF-8"/>
<style>{BASE_CSS}
  .wrap {{ width: {w}px; height: {h}px; padding: 4px 6px; background: #ffffff; }}
  .grid {{ display: grid; grid-template-columns: 1.18fr 0.92fr; gap: 18px; height: 438px; }}
  .panel {{ border: 1.2px solid #cbd5e1; border-radius: 3px; padding: 14px 18px; background: #ffffff; display: flex; flex-direction: column; }}
  .ptitle {{ font-size: 15px; font-weight: 700; color: #1e3a5f; border-bottom: 1.5px solid #1e3a5f; padding-bottom: 7px; margin: 0 0 14px 0; }}
  .brow {{ margin-bottom: 14px; }}
  .blbl {{ display: flex; justify-content: space-between; font-size: 13px; font-weight: 600; color: #1e293b; margin-bottom: 4px; }}
  .blbl strong {{ color: #1e3a5f; font-weight: 700; }}
  .trk {{ height: 18px; background: #f1f5f9; border: 1px solid #e2e8f0; border-radius: 2px; overflow: hidden; }}
  .fil {{ height: 100%; }}
  .navy {{ background: #1e3a5f; }}
  .mid  {{ background: #4b6a8e; }}
  .gray {{ background: #94a3b8; }}
  .warn {{ background: #8e2c2c; }}
  .note {{ margin-top: auto; padding-top: 10px; border-top: 1px solid #e2e8f0; font-size: 12.2px; color: #334155; line-height: 1.4; }}
  .stat-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-top: auto; }}
  .sbox {{ background: #f8fafc; border: 1px solid #cbd5e1; border-left: 4px solid #1e3a5f; padding: 10px 12px; border-radius: 2px; }}
  .sbox b {{ display: block; font-size: 20px; color: #1e3a5f; line-height: 1.15; }}
  .sbox span {{ display: block; font-size: 11.8px; color: #475569; margin-top: 3px; }}
  .grp-title {{ font-size: 13.5px; font-weight: 700; color: #0f172a; margin: 4px 0 6px 0; }}
</style></head><body><div class="wrap">
  <div class="grid">
    <!-- Left: System Latency Comparison -->
    <div class="panel">
      <div class="ptitle">(a) Tốc độ Phản hồi Các Thành phần (ms — Càng thấp càng nhanh)</div>
      <div class="brow">
        <div class="blbl"><span>Tải bản đồ (Có bộ nhớ đệm 2 giây)</span><strong>2,8 ms</strong></div>
        <div class="trk"><div class="fil navy" style="width: 4%;"></div></div>
      </div>
      <div class="brow">
        <div class="blbl"><span>Tải bản đồ (Đọc trực tiếp từ Redis)</span><strong>7,3 ms</strong></div>
        <div class="trk"><div class="fil navy" style="width: 9%;"></div></div>
      </div>
      <div class="brow">
        <div class="blbl"><span>Định vị đường phố ngoại tuyến (88.012 đường)</span><strong>18,6 ms</strong></div>
        <div class="trk"><div class="fil mid" style="width: 21%;"></div></div>
      </div>
      <div class="brow">
        <div class="blbl"><span>AI phân tích câu văn bản (PhoBERT)</span><strong>29 – 39 ms</strong></div>
        <div class="trk"><div class="fil mid" style="width: 34%;"></div></div>
      </div>
      <div class="brow">
        <div class="blbl"><span>Tự chuyển đọc dự phòng khi tắt Redis (Sau tối ưu)</span><strong>98,7 ms</strong></div>
        <div class="trk"><div class="fil gray" style="width: 68%;"></div></div>
      </div>
      <div class="brow" style="margin-bottom: 6px;">
        <div class="blbl"><span>Trang bị treo khi mất Redis (Trước khi tối ưu)</span><strong style="color:#8e2c2c;">6.900 ms (chậm 70&times;)</strong></div>
        <div class="trk"><div class="fil warn" style="width: 100%;"></div></div>
      </div>
      <div class="note"><strong>Ý nghĩa thực tế:</strong> Người dùng mở bản đồ luôn mượt dưới <strong>3 ms</strong>; kể cả khi tắt kho Redis giữa chừng, hệ thống vẫn tự chuyển dự phòng trong chưa tới <strong>0,1 giây</strong>.</div>
    </div>

    <!-- Right: Offline Geolocation Before vs After -->
    <div class="panel">
      <div class="ptitle">(b) Độ chính xác Định vị Bản đồ (Trước &amp; Sau)</div>

      <div class="grp-title">1. Xác định đúng khu vực / địa bàn (16 mẫu thực tế)</div>
      <div class="brow" style="margin-bottom: 8px;">
        <div class="blbl"><span>Trước khi dùng bản đồ ngoại tuyến</span><strong style="color:#64748b;">81,3% (13 / 16)</strong></div>
        <div class="trk"><div class="fil gray" style="width: 81.3%;"></div></div>
      </div>
      <div class="brow" style="margin-bottom: 16px;">
        <div class="blbl"><span>Sau khi tích hợp bản đồ ngoại tuyến</span><strong>100% (16 / 16)</strong></div>
        <div class="trk"><div class="fil navy" style="width: 100%;"></div></div>
      </div>

      <div class="grp-title">2. Khớp đúng tên tuyến đường (11 mẫu có tên đường)</div>
      <div class="brow" style="margin-bottom: 8px;">
        <div class="blbl"><span>Trước khi dùng bản đồ ngoại tuyến</span><strong style="color:#64748b;">63,6% (7 / 11)</strong></div>
        <div class="trk"><div class="fil gray" style="width: 63.6%;"></div></div>
      </div>
      <div class="brow" style="margin-bottom: 14px;">
        <div class="blbl"><span>Sau khi tích hợp bản đồ ngoại tuyến</span><strong>100% (11 / 11)</strong></div>
        <div class="trk"><div class="fil navy" style="width: 100%;"></div></div>
      </div>

      <div class="stat-grid">
        <div class="sbox">
          <b>0,0 m</b>
          <span>Sai số gắn ghim lên tim đường (kiểm tra thêm 8/8 mẫu mở rộng)</span>
        </div>
        <div class="sbox">
          <b>70 / 70 Đạt</b>
          <span>Bài kiểm thử tự động toàn hệ thống (mở rộng lên 89 bài)</span>
        </div>
      </div>
    </div>
  </div>
</div></body></html>"""
    return html, w, h


def render_all() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    browser = find_browser()
    figs = [
        ("fig_slide_07_ai_flow.png", html_slide07_ai_flow()),
        ("fig_slide_13_perf_chart.png", html_slide13_perf_chart()),
    ]
    with tempfile.TemporaryDirectory(prefix="se363_slide_figs_") as tmp:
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
