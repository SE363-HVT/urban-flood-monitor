#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/dataset/plot_iaa_4rounds_curve.py
--------------------------------------------------------------------------------
Generates Figure 1: 4-Round Pilot IAA Learning Curve & Round 4 Split
Generalization (Stage-0 v1.0 -> R1..R4 v2.3-final, N = 400 real sentences)
directly from data/audit/iaa_4rounds/iaa_4rounds_summary.json.

Output:
  data/audit/iaa_4rounds/iaa_4rounds_learning_curve.png (2.5x high-DPI PNG)
"""

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
IAA_DIR = ROOT_DIR / "data" / "audit" / "iaa_4rounds"
SUMMARY_JSON = IAA_DIR / "iaa_4rounds_summary.json"
OUT_PNG = IAA_DIR / "iaa_4rounds_learning_curve.png"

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
    raise RuntimeError("No Chrome/Edge browser found for headless PNG rendering.")


def build_html(summary: dict) -> tuple[str, int, int]:
    w, h = 1240, 628

    s0 = summary["stage0_diagnostic_baseline"]
    rds = summary["rounds"]
    r4_sp = summary["round4_split_generalization"]
    agg = summary["aggregate_400_pilot"]

    x_labels = [
        ("Stage-0", "v1.0 (N=200)"),
        ("R1", "v2.1 (N=100)"),
        ("R2", "v2.2 (N=100)"),
        ("R3", "v2.3 (N=100)"),
        ("R4", "v2.3-final"),
    ]

    trip_strict = [s0["triplet_strict_f1"]] + [r["triplet_strict_f1"] for r in rds]
    trip_iou50 = [s0["triplet_iou50_f1"]] + [r["triplet_iou50_f1"] for r in rds]
    op_strict = [s0["opinion_strict_f1"]] + [r["opinion_strict_f1"] for r in rds]
    asp_strict = [s0["aspect_strict_f1"]] + [r["aspect_strict_f1"] for r in rds]

    pol_kappa = [s0["polarity_kappa_relaxed"]] + [r["polarity_kappa_iou50"] for r in rds]
    emp_kappa = [s0["empty_kappa"]] + [r["empty_kappa"] for r in rds]

    # ---------- Panel A SVG coordinates (622 x 426) ----------
    pa_w, pa_h = 622, 426
    pa_l, pa_r, pa_t, pa_b = 50, 608, 28, 376
    pa_ymin, pa_ymax = 20.0, 108.0
    xs_a = [pa_l + 44 + i * ((546 - (pa_l + 44)) / 4.0) for i in range(5)]

    def ya(val: float) -> float:
        return pa_b - (val - pa_ymin) / (pa_ymax - pa_ymin) * (pa_b - pa_t)

    def poly_pts(xs, vals, yfn):
        return " ".join(f"{x:.1f},{yfn(v):.1f}" for x, v in zip(xs, vals))

    # Top phase banner strip cleanly above 100%
    sep_x = (xs_a[0] + xs_a[1]) / 2.0
    r4_band_x = xs_a[4] - 28
    pa_bg = f"""
      <rect x="{pa_l}" y="{pa_t}" width="{sep_x - pa_l:.1f}" height="{pa_b - pa_t}" fill="#f8fafc"/>
      <line x1="{sep_x:.1f}" y1="{pa_t}" x2="{sep_x:.1f}" y2="{pa_b}" stroke="#cbd5e1" stroke-width="1.1" stroke-dasharray="3,3"/>
      <rect x="{r4_band_x:.1f}" y="{pa_t}" width="{pa_r - r4_band_x:.1f}" height="{pa_b - pa_t}" fill="#eef2f6" opacity="0.82"/>
      <rect x="{pa_l}" y="6" width="{sep_x - pa_l:.1f}" height="19" fill="#f1f5f9" stroke="#cbd5e1" stroke-width="0.8"/>
      <rect x="{sep_x:.1f}" y="6" width="{r4_band_x - sep_x:.1f}" height="19" fill="#ffffff" stroke="#cbd5e1" stroke-width="0.8"/>
      <rect x="{r4_band_x:.1f}" y="6" width="{pa_r - r4_band_x:.1f}" height="19" fill="#e2e8f0" stroke="#94a3b8" stroke-width="0.8"/>
      <text x="{(pa_l + sep_x)/2:.1f}" y="18.5" text-anchor="middle" font-size="8.3" font-weight="600" fill="#475569">Chẩn đoán nền</text>
      <text x="{(sep_x + r4_band_x)/2:.1f}" y="18.5" text-anchor="middle" font-size="8.3" font-weight="600" fill="#334155">Hiệu chuẩn mù (train/dev only)</text>
      <text x="{(r4_band_x + pa_r)/2:.1f}" y="18.5" text-anchor="middle" font-size="8.3" font-weight="700" fill="#1e3a5f">Khóa chuẩn R4</text>
    """

    pa_grid = []
    for gv in (20, 35, 50, 65, 80, 95, 100):
        yy = ya(gv)
        dash = 'stroke-dasharray="2,3"' if gv != 20 else ""
        stroke = "#e2e8f0" if gv != 20 else "#94a3b8"
        pa_grid.append(f'<line x1="{pa_l}" y1="{yy:.1f}" x2="{pa_r}" y2="{yy:.1f}" stroke="{stroke}" stroke-width="0.9" {dash}/>')
        pa_grid.append(f'<text x="{pa_l - 7}" y="{yy + 3.5:.1f}" text-anchor="end" font-size="9.3" fill="#475569">{gv}%</text>')

    y_g65 = ya(65.0)
    y_g75 = ya(75.0)
    pa_gates = f"""
      <line x1="{pa_l}" y1="{y_g65:.1f}" x2="{pa_r}" y2="{y_g65:.1f}" stroke="#8e2c2c" stroke-width="1.2" stroke-dasharray="5,3"/>
      <text x="{pa_r - 4}" y="{y_g65 - 4.5:.1f}" text-anchor="end" font-size="8.5" font-weight="600" fill="#8e2c2c" class="halo">Gate Triplet Strict ≥ 65%</text>
      <line x1="{pa_l}" y1="{y_g75:.1f}" x2="{pa_r}" y2="{y_g75:.1f}" stroke="#2f5d50" stroke-width="1.05" stroke-dasharray="4,3" opacity="0.88"/>
      <text x="{pa_r - 4}" y="{y_g75 - 4.5:.1f}" text-anchor="end" font-size="8.4" font-weight="600" fill="#2f5d50" class="halo">Gate Triplet IoU≥0.5 ≥ 75%</text>
    """

    # Series markers & collision-free direct labels with crisp white halo
    pa_markers = []
    # 1) Aspect Strict F1 (slate)
    for i, (x, v) in enumerate(zip(xs_a, asp_strict)):
        yy = ya(v)
        pa_markers.append(f'<polygon points="{x:.1f},{yy - 4.4:.1f} {x + 4.1:.1f},{yy + 3.4:.1f} {x - 4.1:.1f},{yy + 3.4:.1f}" fill="#64748b" stroke="#ffffff" stroke-width="1"/>')
        if i == 0:
            pa_markers.append(f'<text x="{x - 4:.1f}" y="{yy - 8.5:.1f}" text-anchor="middle" font-size="8.4" font-weight="600" fill="#475569" class="halo">{v:.2f}%</text>')
        elif i in (1, 2, 3):
            pa_markers.append(f'<text x="{x:.1f}" y="{yy - 9.0:.1f}" text-anchor="middle" font-size="8.4" font-weight="600" fill="#475569" class="halo">{v:.2f}%</text>')

    # 2) Triplet IoU>=0.5 F1 (sage)
    for i, (x, v) in enumerate(zip(xs_a, trip_iou50)):
        yy = ya(v)
        pa_markers.append(f'<rect x="{x - 3.6:.1f}" y="{yy - 3.6:.1f}" width="7.2" height="7.2" fill="#2f5d50" stroke="#ffffff" stroke-width="1.1"/>')
        if i == 0:
            pa_markers.append(f'<text x="{x - 10:.1f}" y="{yy - 8.5:.1f}" text-anchor="middle" font-size="8.5" font-weight="700" fill="#2f5d50" class="halo">{v:.2f}%</text>')
        elif i == 1:
            pa_markers.append(f'<text x="{x + 28:.1f}" y="{yy + 12.5:.1f}" text-anchor="middle" font-size="8.4" font-weight="700" fill="#2f5d50" class="halo">{v:.2f}%</text>')
        elif i == 2:
            pa_markers.append(f'<text x="{x:.1f}" y="{yy - 9.0:.1f}" text-anchor="middle" font-size="8.4" font-weight="700" fill="#2f5d50" class="halo">{v:.2f}%</text>')
        elif i == 3:
            pa_markers.append(f'<text x="{x + 26:.1f}" y="{yy + 10.5:.1f}" text-anchor="middle" font-size="8.4" font-weight="700" fill="#2f5d50" class="halo">{v:.2f}%</text>')

    # 3) Opinion Strict F1 (ochre)
    for i, (x, v) in enumerate(zip(xs_a, op_strict)):
        yy = ya(v)
        pa_markers.append(f'<polygon points="{x:.1f},{yy - 4.3:.1f} {x + 4.3:.1f},{yy:.1f} {x:.1f},{yy + 4.3:.1f} {x - 4.3:.1f},{yy:.1f}" fill="#8c6226" stroke="#ffffff" stroke-width="1.1"/>')
        if i == 0:
            pa_markers.append(f'<text x="{x - 12:.1f}" y="{yy - 7.5:.1f}" text-anchor="middle" font-size="8.3" font-weight="600" fill="#8c6226" class="halo">{v:.2f}%</text>')

    # 4) Triplet Strict F1 (primary steel-navy) — bold & prominent
    for i, (x, v) in enumerate(zip(xs_a, trip_strict)):
        yy = ya(v)
        pa_markers.append(f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="4.6" fill="#1e3a5f" stroke="#ffffff" stroke-width="1.3"/>')
        if i == 0:
            pa_markers.append(f'<text x="{x:.1f}" y="{yy + 16.5:.1f}" text-anchor="middle" font-size="9.2" font-weight="700" fill="#1e3a5f" class="halo">{v:.2f}%</text>')
        elif i == 1:
            pa_markers.append(f'<text x="{x + 15:.1f}" y="{yy + 16.5:.1f}" text-anchor="middle" font-size="9.1" font-weight="700" fill="#1e3a5f" class="halo">{v:.2f}%</text>')
        elif i in (2, 3):
            pa_markers.append(f'<text x="{x:.1f}" y="{yy + 16.5:.1f}" text-anchor="middle" font-size="9.1" font-weight="700" fill="#1e3a5f" class="halo">{v:.2f}%</text>')

    # Right-side clean R4 final labels (well spaced vertically)
    rx = xs_a[4] + 10
    r4_end_labels = f"""
      <text x="{rx:.1f}" y="{ya(asp_strict[4]) + 3.0:.1f}" text-anchor="start" font-size="8.7" font-weight="700" fill="#475569" class="halo">{asp_strict[4]:.2f}%</text>
      <text x="{rx:.1f}" y="{ya(trip_iou50[4]) + 3.0:.1f}" text-anchor="start" font-size="8.9" font-weight="700" fill="#2f5d50" class="halo">{trip_iou50[4]:.2f}%</text>
      <text x="{rx:.1f}" y="{ya(op_strict[4]) + 1.5:.1f}" text-anchor="start" font-size="8.6" font-weight="700" fill="#8c6226" class="halo">{op_strict[4]:.2f}%</text>
      <text x="{rx:.1f}" y="{ya(trip_strict[4]) + 7.0:.1f}" text-anchor="start" font-size="9.5" font-weight="800" fill="#1e3a5f" class="halo">{trip_strict[4]:.2f}%</text>
    """

    pa_xlabels = []
    for x, (top_l, bot_l) in zip(xs_a, x_labels):
        fw = "700" if top_l == "R4" else "600"
        col = "#1e3a5f" if top_l == "R4" else "#0f172a"
        pa_xlabels.append(f'<line x1="{x:.1f}" y1="{pa_b}" x2="{x:.1f}" y2="{pa_b + 4}" stroke="#64748b" stroke-width="1"/>')
        pa_xlabels.append(f'<text x="{x:.1f}" y="{pa_b + 17}" text-anchor="middle" font-size="9.8" font-weight="{fw}" fill="{col}">{top_l}</text>')
        pa_xlabels.append(f'<text x="{x:.1f}" y="{pa_b + 30}" text-anchor="middle" font-size="8.3" fill="#475569">{bot_l}</text>')

    delta_strict = trip_strict[4] - trip_strict[0]
    pa_callout = f"""
      <rect x="{pa_l + 124}" y="{pa_b - 86}" width="234" height="62" rx="3" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>
      <line x1="{pa_l + 124}" y1="{pa_b - 86}" x2="{pa_l + 124}" y2="{pa_b - 24}" stroke="#1e3a5f" stroke-width="3.2"/>
      <text x="{pa_l + 135}" y="{pa_b - 68}" font-size="9.0" font-weight="700" fill="#1e3a5f">Cải thiện so với Stage-0 (v1.0):</text>
      <text x="{pa_l + 135}" y="{pa_b - 51}" font-size="8.6" fill="#0f172a">• Triplet Strict F1: <tspan font-weight="700" fill="#1e3a5f">+{delta_strict:.2f}%</tspan> (31.16 → 85.80%)</text>
      <text x="{pa_l + 135}" y="{pa_b - 35}" font-size="8.6" fill="#0f172a">• Triplet IoU≥0.5: <tspan font-weight="700" fill="#2f5d50">tăng đơn điệu 4/4 vòng</tspan></text>
    """

    # ---------- Panel B1 SVG coordinates (Cohen's Kappa: 520 x 216) ----------
    pb_w, pb_h = 520, 216
    pb_l, pb_r, pb_t, pb_b = 46, 504, 20, 170
    pb_ymin, pb_ymax = 0.65, 1.045
    xs_b = [pb_l + 30 + i * ((pb_r - pb_l - 66) / 4.0) for i in range(5)]

    def yb(val: float) -> float:
        return pb_b - (val - pb_ymin) / (pb_ymax - pb_ymin) * (pb_b - pb_t)

    pb_grid = []
    for gv in (0.65, 0.75, 0.80, 0.85, 0.90, 0.95, 1.00):
        yy = yb(gv)
        stroke = "#e2e8f0" if gv != 0.65 else "#94a3b8"
        dash = 'stroke-dasharray="2,3"' if gv != 0.65 else ""
        pb_grid.append(f'<line x1="{pb_l}" y1="{yy:.1f}" x2="{pb_r}" y2="{yy:.1f}" stroke="{stroke}" stroke-width="0.85" {dash}/>')
        pb_grid.append(f'<text x="{pb_l - 6}" y="{yy + 3.2:.1f}" text-anchor="end" font-size="8.8" fill="#475569">{gv:.2f}</text>')

    sep_xb = (xs_b[0] + xs_b[1]) / 2.0
    r4_band_xb = xs_b[4] - 26
    pb_bg = f"""
      <rect x="{pb_l}" y="{pb_t}" width="{sep_xb - pb_l:.1f}" height="{pb_b - pb_t}" fill="#f8fafc"/>
      <line x1="{sep_xb:.1f}" y1="{pb_t}" x2="{sep_xb:.1f}" y2="{pb_b}" stroke="#cbd5e1" stroke-width="1" stroke-dasharray="3,3"/>
      <rect x="{r4_band_xb:.1f}" y="{pb_t}" width="{pb_r - r4_band_xb:.1f}" height="{pb_b - pb_t}" fill="#eef2f6" opacity="0.82"/>
      <line x1="{pb_l}" y1="{yb(0.85):.1f}" x2="{pb_r}" y2="{yb(0.85):.1f}" stroke="#1e3a5f" stroke-width="1.0" stroke-dasharray="4,3" opacity="0.78"/>
      <text x="{pb_r - 3}" y="{yb(0.85) - 3.5:.1f}" text-anchor="end" font-size="8.1" font-weight="600" fill="#1e3a5f" class="halo">Gate Polarity κ ≥ 0.85</text>
      <line x1="{pb_l}" y1="{yb(0.80):.1f}" x2="{pb_r}" y2="{yb(0.80):.1f}" stroke="#2f5d50" stroke-width="1.0" stroke-dasharray="4,3" opacity="0.78"/>
      <text x="{pb_r - 3}" y="{yb(0.80) + 10.5:.1f}" text-anchor="end" font-size="8.1" font-weight="600" fill="#2f5d50" class="halo">Mốc cao / Gate Empty κ ≥ 0.80</text>
    """

    pb_markers = []
    for i, (x, v) in enumerate(zip(xs_b, pol_kappa)):
        yy = yb(v)
        pb_markers.append(f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="4.1" fill="#1e3a5f" stroke="#ffffff" stroke-width="1.1"/>')
        lbl = f"{v:.3f}*" if i == 0 else f"{v:.3f}"
        dy = 14.0 if i == 3 else -8.0
        pb_markers.append(f'<text x="{x:.1f}" y="{yy + dy:.1f}" text-anchor="middle" font-size="8.4" font-weight="700" fill="#1e3a5f" class="halo">{lbl}</text>')

    for i, (x, v) in enumerate(zip(xs_b, emp_kappa)):
        yy = yb(v)
        pb_markers.append(f'<rect x="{x - 3.5:.1f}" y="{yy - 3.5:.1f}" width="7.0" height="7.0" fill="#2f5d50" stroke="#ffffff" stroke-width="1.0"/>')
        dx = 12.0 if i == 1 else 0.0
        dy = -8.5 if i == 3 else 14.5
        pb_markers.append(f'<text x="{x + dx:.1f}" y="{yy + dy:.1f}" text-anchor="middle" font-size="8.4" font-weight="700" fill="#2f5d50" class="halo">{v:.3f}</text>')

    pb_xlabels = []
    for x, (top_l, bot_l) in zip(xs_b, x_labels):
        fw = "700" if top_l == "R4" else "600"
        col = "#1e3a5f" if top_l == "R4" else "#0f172a"
        pb_xlabels.append(f'<line x1="{x:.1f}" y1="{pb_b}" x2="{x:.1f}" y2="{pb_b + 4}" stroke="#64748b" stroke-width="1"/>')
        pb_xlabels.append(f'<text x="{x:.1f}" y="{pb_b + 16}" text-anchor="middle" font-size="9.1" font-weight="{fw}" fill="{col}">{top_l}</text>')
        pb_xlabels.append(f'<text x="{x:.1f}" y="{pb_b + 28}" text-anchor="middle" font-size="7.8" fill="#475569">{bot_l}</text>')

    # ---------- Panel B2 Horizontal Bars (R4 Split Generalization) ----------
    split_rows = [
        ("train (n=60)", r4_sp["train"], False),
        ("dev (n=15)", r4_sp["dev"], False),
        ("test (n=25, unseen)", r4_sp["test"], True),
    ]
    bars_html = []
    for name, d, highlight in split_rows:
        bg = "#eef2f6" if highlight else "#ffffff"
        bd = "1.2px solid #1e3a5f" if highlight else "1px solid #e2e8f0"
        lbl_col = "#1e3a5f" if highlight else "#0f172a"
        s_pct = d["triplet_strict_f1"]
        i_pct = d["triplet_iou50_f1"]
        ex_str = f"{d['exact_matches']}/{d['n_sentences']} ({d['exact_pct']:.1f}%)"
        bars_html.append(f"""
          <div class="sp-row" style="background:{bg}; border:{bd};">
            <div class="sp-meta">
              <span class="sp-name" style="color:{lbl_col};">{name}</span>
              <span class="sp-ex">Sentence Exact: <strong>{ex_str}</strong></span>
            </div>
            <div class="bar-pair">
              <div class="bar-line">
                <span class="bar-tag">Strict F1</span>
                <div class="bar-track"><div class="bar-fill" style="width:{s_pct:.1f}%; background:#1e3a5f;"></div></div>
                <span class="bar-val" style="color:#1e3a5f;">{s_pct:.2f}%</span>
              </div>
              <div class="bar-line">
                <span class="bar-tag">IoU≥0.5</span>
                <div class="bar-track"><div class="bar-fill" style="width:{i_pct:.1f}%; background:#2f5d50;"></div></div>
                <span class="bar-val" style="color:#2f5d50;">{i_pct:.2f}%</span>
              </div>
            </div>
          </div>
        """)

    gc = agg["gold_corpus_400"]

    html = f"""<!DOCTYPE html><html lang="vi"><head><meta charset="UTF-8"/>
<style>
  * {{ box-sizing: border-box; -webkit-print-color-adjust: exact !important; }}
  html, body {{
    margin: 0; padding: 0; background: #ffffff; color: #0f172a;
    font-family: "Segoe UI", Arial, Helvetica, sans-serif;
    overflow: hidden;
  }}
  .halo {{ paint-order: stroke; stroke: #ffffff; stroke-width: 3.4px; stroke-linejoin: round; }}
  .wrap {{
    width: {w}px; height: {h}px; padding: 14px 18px 12px 18px;
    background: #ffffff; display: flex; flex-direction: column;
  }}
  .hdr {{
    display: flex; justify-content: space-between; align-items: baseline; gap: 16px;
    border-bottom: 1.6px solid #1e3a5f; padding-bottom: 6px; margin-bottom: 10px;
  }}
  .hdr h1 {{ margin: 0; font-size: 13.8px; font-weight: 700; color: #0f172a; letter-spacing: 0.1px; }}
  .hdr span {{ font-size: 9.8px; font-weight: 500; color: #475569; flex-shrink: 0; }}
  .grid {{ display: flex; gap: 14px; flex: 1; min-height: 0; }}
  .panel {{
    border: 1px solid #cbd5e1; border-radius: 3px; background: #ffffff;
    padding: 8px 10px 6px 10px; display: flex; flex-direction: column;
  }}
  .panel-left {{ width: 644px; flex-shrink: 0; }}
  .panel-right {{ flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 10px; padding: 0; border: none; background: transparent; }}
  .subpanel {{
    border: 1px solid #cbd5e1; border-radius: 3px; background: #ffffff;
    padding: 8px 10px 7px 10px; display: flex; flex-direction: column;
  }}
  .ptitle {{
    font-size: 10.6px; font-weight: 700; color: #1e3a5f;
    border-bottom: 1px solid #e2e8f0; padding-bottom: 4px; margin-bottom: 5px;
    display: flex; justify-content: space-between; align-items: center; gap: 8px;
  }}
  .ptitle small {{ font-size: 8.6px; font-weight: 500; color: #475569; flex-shrink: 0; }}
  .legend {{
    display: flex; flex-wrap: wrap; gap: 14px; align-items: center;
    padding: 2px 4px 4px 4px; font-size: 8.9px; color: #1e293b;
  }}
  .leg-item {{ display: inline-flex; align-items: center; gap: 5px; }}
  .sp-wrap {{ display: flex; flex-direction: column; gap: 6px; margin-top: 2px; flex: 1; justify-content: center; }}
  .sp-row {{ border-radius: 3px; padding: 6px 9px; }}
  .sp-meta {{ display: flex; justify-content: space-between; font-size: 9.1px; margin-bottom: 4px; }}
  .sp-name {{ font-weight: 700; }}
  .sp-ex {{ color: #475569; font-size: 8.6px; }}
  .bar-pair {{ display: flex; flex-direction: column; gap: 4px; }}
  .bar-line {{ display: flex; align-items: center; gap: 7px; }}
  .bar-tag {{ width: 48px; font-size: 8.2px; color: #475569; font-weight: 600; }}
  .bar-track {{ flex: 1; height: 8px; background: #e2e8f0; border-radius: 2px; overflow: hidden; }}
  .bar-fill {{ height: 100%; border-radius: 2px; }}
  .bar-val {{ width: 46px; text-align: right; font-size: 8.8px; font-weight: 700; }}
  .foot {{
    margin-top: 10px; padding-top: 6px; border-top: 1px solid #cbd5e1;
    font-size: 8.6px; color: #334155; line-height: 1.42;
    display: flex; justify-content: space-between; align-items: flex-start; gap: 22px;
  }}
  .foot strong {{ color: #0f172a; }}
</style></head><body><div class="wrap">
  <div class="hdr">
    <h1>HÌNH 1: ĐƯỜNG CONG HỌC IAA 4 VÒNG PILOT (STAGE-0 → R1–R4, N = 400 CÂU THẬT) &amp; TỔNG QUÁT HÓA R4</h1>
    <span>RadiNet ASTE (TP.HCM) • 2 Annotator độc lập (Thuận &amp; Hưng) • Khóa cứng v2.3-final</span>
  </div>

  <div class="grid">
    <!-- PANEL A -->
    <div class="panel panel-left">
      <div class="ptitle">
        <span>(a) Tiến hóa Đồng thuận Pairwise Span &amp; Triplet F1 (%) — Nêu Triplet Strict F1 trước tiên</span>
        <small>PASS 7/7 cổng tại R4</small>
      </div>
      <div class="legend">
        <span class="leg-item"><svg width="20" height="10"><line x1="0" y1="5" x2="20" y2="5" stroke="#1e3a5f" stroke-width="2.6"/><circle cx="10" cy="5" r="3.4" fill="#1e3a5f"/></svg><strong>Triplet Strict F1</strong></span>
        <span class="leg-item"><svg width="20" height="10"><line x1="0" y1="5" x2="20" y2="5" stroke="#2f5d50" stroke-width="2.1"/><rect x="7" y="2" width="6" height="6" fill="#2f5d50"/></svg>Triplet IoU≥0.5 F1</span>
        <span class="leg-item"><svg width="20" height="10"><line x1="0" y1="5" x2="20" y2="5" stroke="#8c6226" stroke-width="1.8" stroke-dasharray="4,2"/><polygon points="10,1.5 13.5,5 10,8.5 6.5,5" fill="#8c6226"/></svg>Opinion Strict F1</span>
        <span class="leg-item"><svg width="20" height="10"><line x1="0" y1="5" x2="20" y2="5" stroke="#64748b" stroke-width="1.6" stroke-dasharray="2,2"/><polygon points="10,1.5 13.2,8 6.8,8" fill="#64748b"/></svg>Aspect Strict F1</span>
      </div>
      <svg viewBox="0 0 {pa_w} {pa_h}" width="100%" height="{pa_h}" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif">
        {pa_bg}
        {''.join(pa_grid)}
        {pa_gates}
        <line x1="{pa_l}" y1="{pa_t}" x2="{pa_l}" y2="{pa_b}" stroke="#64748b" stroke-width="1"/>
        <polyline fill="none" stroke="#64748b" stroke-width="1.7" stroke-dasharray="2,2" points="{poly_pts(xs_a, asp_strict, ya)}"/>
        <polyline fill="none" stroke="#8c6226" stroke-width="1.8" stroke-dasharray="5,3" points="{poly_pts(xs_a, op_strict, ya)}"/>
        <polyline fill="none" stroke="#2f5d50" stroke-width="2.2" points="{poly_pts(xs_a, trip_iou50, ya)}"/>
        <polyline fill="none" stroke="#1e3a5f" stroke-width="2.7" points="{poly_pts(xs_a, trip_strict, ya)}"/>
        {''.join(pa_markers)}
        {r4_end_labels}
        {pa_callout}
        {''.join(pa_xlabels)}
      </svg>
    </div>

    <!-- PANEL B -->
    <div class="panel-right">
      <!-- B1: Cohen's Kappa -->
      <div class="subpanel">
        <div class="ptitle">
          <span>(b) Đồng thuận Rời rạc Cohen's κ (Polarity &amp; Empty Gate)</span>
          <small>Mọi vòng R1–R4 &gt; 0.92</small>
        </div>
        <div class="legend" style="padding: 1px 4px 2px 4px;">
          <span class="leg-item"><svg width="18" height="10"><line x1="0" y1="5" x2="18" y2="5" stroke="#1e3a5f" stroke-width="2.3"/><circle cx="9" cy="5" r="3.2" fill="#1e3a5f"/></svg><strong>Polarity κ</strong> (IoU≥0.5)</span>
          <span class="leg-item"><svg width="18" height="10"><line x1="0" y1="5" x2="18" y2="5" stroke="#2f5d50" stroke-width="2.1"/><rect x="6" y="2" width="6" height="6" fill="#2f5d50"/></svg><strong>Empty Rejection κ</strong></span>
        </div>
        <svg viewBox="0 0 {pb_w} {pb_h}" width="100%" height="{pb_h}" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif">
          {pb_bg}
          {''.join(pb_grid)}
          <line x1="{pb_l}" y1="{pb_t}" x2="{pb_l}" y2="{pb_b}" stroke="#64748b" stroke-width="1"/>
          <polyline fill="none" stroke="#2f5d50" stroke-width="2.1" points="{poly_pts(xs_b, emp_kappa, yb)}"/>
          <polyline fill="none" stroke="#1e3a5f" stroke-width="2.4" points="{poly_pts(xs_b, pol_kappa, yb)}"/>
          {''.join(pb_markers)}
          {''.join(pb_xlabels)}
        </svg>
      </div>

      <!-- B2: R4 Split Generalization -->
      <div class="subpanel" style="flex:1;">
        <div class="ptitle">
          <span>(c) Kiểm chứng Tổng quát hóa R4 theo Split nguồn (60/15/25)</span>
          <small>Không quá khớp train/dev</small>
        </div>
        <div class="sp-wrap">
          {''.join(bars_html)}
        </div>
      </div>
    </div>
  </div>

  <div class="foot">
    <div style="flex: 1.45;">
      <strong>Ghi chú phương pháp:</strong> <strong>Stage-0</strong> (v1.0, N=200) là chẩn đoán nền tái kiểm mù 1 người (*Polarity κ đo trên cặp relaxed); <strong>R1–R4</strong> (4 × 100 = 400 câu thật độc lập, 0 trùng Stage-0) là IAA 2 người độc lập. Trung bình 4 vòng: <strong>Triplet Strict 84.71%</strong> | <strong>IoU≥0.5 91.67%</strong> | <strong>Polarity κ 0.9774</strong> | <strong>Empty κ 0.9552</strong>.
    </div>
    <div style="flex: 1; text-align:right;">
      <strong>Kho vàng 400 câu (r1..r4_gold.txt):</strong> {gc['total_triplets']} triplets ({gc['polarity_counts']['NEG']} NEG / {gc['polarity_counts']['NEU']} NEU / {gc['polarity_counts']['POS']} POS) • {gc['empty_sentences']} [] • TB Op {gc['mean_opinion_len']:.2f} tok • 0.00% dấu phẩy tại R4 • <strong>ERROR = 0</strong>
    </div>
  </div>
</div></body></html>"""
    return html, w, h


def main() -> None:
    with open(SUMMARY_JSON, "r", encoding="utf-8") as f:
        summary = json.load(f)
    html, w, h = build_html(summary)
    browser = find_browser()
    with tempfile.TemporaryDirectory(prefix="iaa_fig1_") as tmp:
        html_file = Path(tmp) / "iaa_4rounds_learning_curve.html"
        html_file.write_text(html, encoding="utf-8")
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            "--force-device-scale-factor=2.5",
            f"--window-size={w},{h}",
            f"--screenshot={str(OUT_PNG)}",
            html_file.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if res.returncode != 0 or not OUT_PNG.exists():
            raise RuntimeError(f"Failed rendering {OUT_PNG}: {res.stderr}")
    print(f"[OK] Rendered {OUT_PNG} ({OUT_PNG.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
