#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/figures/build_annotation_comparison_pdf.py
--------------------------------------------------------------------------------
Generates:
  1. Five publication-grade, international-paper-style vector annotation workflow
     diagrams (ACL / LREC / ACM TALLIP / Springer SNAM aesthetic — monochrome
     academic palette, clean planar orthogonal routing, 100% verbatim-audited
     against the 4 original PDFs) exported as both standalone .svg and 3x .png:
       - fig1_uit_visd4sa_workflow.{svg,png}
       - fig2_vi_absqa_workflow.{svg,png}
       - fig3_polish_aste_workflow.{svg,png}
       - fig4_emograce_workflow.{svg,png}
       - fig5_radinet_v2_workflow.{svg,png}
  2. A clean, focused 2-page A4 monochrome visual comparison PDF for the advisor:
       documents/dataset_pipeline_v2/DOI_SANH_QUY_TRINH_GAN_NHAN_RADINET_VS_4_PAPER_QUOC_TE.pdf
     containing:
       - Page 1: Title header, standardized notation legend, Figures 1–3
       - Page 2: Figure 4 (EmoGRACE), Figure 5 (Redesigned RadiNet v2.1 with
                 uniform N = 100/round), concise synthesis & References [1–4].

Note: Detailed comparative table & statistical justification for uniform N = 100
are maintained separately in:
  documents/dataset_pipeline_v2/GHI_CHU_LY_GIAI_CO_MAU_N100_VA_DOI_SANH.md
"""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT_DIR / "documents" / "dataset_pipeline_v2"
FIG_DIR = OUT_DIR / "figures"
OUT_PDF = OUT_DIR / "DOI_SANH_QUY_TRINH_GAN_NHAN_RADINET_VS_4_PAPER_QUOC_TE.pdf"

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
    raise RuntimeError("No Chromium/Chrome/Edge browser found for headless PDF/PNG export.")


# ==============================================================================
# SHARED SVG PRIMITIVES — AUTHENTIC ACL / LREC / ACM TALLIP MONOCHROME STYLE
# ==============================================================================

SVG_STYLE_DEFS = """
  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1.2 L 9.5 5 L 0 8.8 z" fill="#111827"/>
    </marker>
    <marker id="arr-muted" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.8" markerHeight="5.8" orient="auto-start-reverse">
      <path d="M 0 1.2 L 9.5 5 L 0 8.8 z" fill="#4b5563"/>
    </marker>
    <style>
      .phase-box   { fill: #fafafa; stroke: #9ca3af; stroke-width: 0.9; stroke-dasharray: 3.5,2.5; }
      .phase-lbl   { font-size: 6.7px; font-weight: 700; fill: #4b5563; letter-spacing: 0.45px; }
      .node        { fill: #ffffff; stroke: #1f2937; stroke-width: 1.15; }
      .node-core   { fill: #f3f4f6; stroke: #111827; stroke-width: 1.45; }
      .node-dashed { fill: #ffffff; stroke: #4b5563; stroke-width: 1.05; stroke-dasharray: 3.5,2; }
      .cyl-body    { fill: #ffffff; stroke: #1f2937; stroke-width: 1.15; }
      .cyl-top     { fill: #f3f4f6; stroke: #1f2937; stroke-width: 1.15; }
      .diamond     { fill: #ffffff; stroke: #111827; stroke-width: 1.35; }
      .t-title     { font-size: 7.7px; font-weight: 700; fill: #111827; text-anchor: middle; }
      .t-sub       { font-size: 6.65px; font-weight: 400; fill: #374151; text-anchor: middle; }
      .t-sub-b     { font-size: 6.65px; font-weight: 700; fill: #111827; text-anchor: middle; }
      .t-edge      { font-size: 6.5px; font-weight: 700; fill: #111827; }
      .t-note      { font-size: 6.5px; font-style: italic; fill: #4b5563; }
      .edge        { fill: none; stroke: #111827; stroke-width: 1.15; }
      .edge-dash   { fill: none; stroke: #4b5563; stroke-width: 1.05; stroke-dasharray: 3.5,2; }
    </style>
  </defs>
"""


def _cylinder(x: float, y: float, w: float, h: float, lines: list[tuple[str, str]]) -> str:
    """Draw a clean vector database/corpus cylinder centered with text lines."""
    ry = 5.5
    cx = x + w / 2.0
    body_path = (
        f"M {x},{y + ry} "
        f"L {x},{y + h - ry} "
        f"A {w/2.0},{ry} 0 0 0 {x + w},{y + h - ry} "
        f"L {x + w},{y + ry} Z"
    )
    parts = [
        f'<path d="{body_path}" class="cyl-body"/>',
        f'<ellipse cx="{cx}" cy="{y + ry}" rx="{w/2.0}" ry="{ry}" class="cyl-top"/>',
    ]
    n = len(lines)
    top_pad = y + ry * 2 + 2
    avail = h - ry * 2 - 4
    step = avail / max(n, 1)
    for i, (cls, txt) in enumerate(lines):
        ty = top_pad + step * (i + 0.62)
        parts.append(f'<text x="{cx}" y="{ty:.1f}" class="{cls}">{txt}</text>')
    return "\n  ".join(parts)


def _box(
    x: float,
    y: float,
    w: float,
    h: float,
    lines: list[tuple[str, str]],
    cls: str = "node",
    rx: float = 3.5,
) -> str:
    cx = x + w / 2.0
    parts = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" class="{cls}"/>']
    n = len(lines)
    line_h = 10.0 if n <= 2 else 9.4
    total_h = (n - 1) * line_h
    start_y = y + h / 2.0 - total_h / 2.0 + 2.6
    for i, (tcls, txt) in enumerate(lines):
        ty = start_y + i * line_h
        parts.append(f'<text x="{cx}" y="{ty:.1f}" class="{tcls}">{txt}</text>')
    return "\n  ".join(parts)


def _diamond(cx: float, cy: float, hw: float, hh: float, lines: list[tuple[str, str]]) -> str:
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    parts = [f'<polygon points="{pts}" class="diamond"/>']
    n = len(lines)
    line_h = 9.2
    total_h = (n - 1) * line_h
    start_y = cy - total_h / 2.0 + 2.5
    for i, (tcls, txt) in enumerate(lines):
        ty = start_y + i * line_h
        parts.append(f'<text x="{cx}" y="{ty:.1f}" class="{tcls}">{txt}</text>')
    return "\n  ".join(parts)


def _phase(x: float, y: float, w: float, h: float, title: str) -> str:
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" class="phase-box"/>\n'
        f'  <text x="{x + 6}" y="{y + 11.5}" class="phase-lbl">{title}</text>'
    )


# ==============================================================================
# FIGURE 1: UIT-ViSD4SA (Nguyen et al., PACLIC 2021) — Verbatim §3.1–3.2 & Fig. 3
# ==============================================================================

def svg_uit_visd4sa() -> str:
    w, h = 740, 162
    body = [
        _phase(6, 5, 200, 151, "I. DATA &amp; GUIDELINES"),
        _phase(214, 5, 298, 151, "II. ANNOTATOR TRAINING (4 ROUNDS)"),
        _phase(520, 5, 214, 151, "III. ANNOTATION &amp; SPLIT"),
        # Phase I
        _cylinder(14, 34, 86, 56, [
            ("t-title", "UIT-ViSFD"),
            ("t-sub", "11,122 reviews"),
            ("t-sub", "(Smartphones)"),
        ]),
        '<path d="M 100,62 L 114,62" class="edge" marker-end="url(#arr)"/>',
        _box(114, 34, 84, 56, [
            ("t-title", "Guidelines"),
            ("t-sub", "Shortest span"),
            ("t-sub", "10 asp × 3 pol"),
        ]),
        # Phase I -> II
        '<path d="M 198,62 L 222,62" class="edge" marker-end="url(#arr)"/>',
        # Phase II
        _box(222, 34, 96, 56, [
            ("t-title", "Training Rounds"),
            ("t-sub", "30–70 reviews/rnd"),
            ("t-sub", "Random sample"),
        ], cls="node-core"),
        '<path d="M 318,62 L 332,62" class="edge" marker-end="url(#arr)"/>',
        _box(332, 34, 86, 56, [
            ("t-title", "Pairwise F1"),
            ("t-sub", "65.1 → 71.1 →"),
            ("t-sub", "79.2 → 80.9%"),
        ]),
        '<path d="M 418,62 L 432,62" class="edge" marker-end="url(#arr)"/>',
        _diamond(468, 62, 36, 28, [
            ("t-title", "Mean F1"),
            ("t-sub-b", "&gt; 80%?"),
        ]),
        # Feedback loop (No)
        '<path d="M 468,90 L 468,128 L 432,128" class="edge" marker-end="url(#arr)"/>',
        '<text x="473" y="112" class="t-edge">No</text>',
        _box(294, 110, 138, 36, [
            ("t-title", "Discussion &amp; Voting Poll"),
            ("t-sub", "Resolve disagreement cases"),
        ]),
        '<path d="M 294,128 L 270,128 L 270,90" class="edge" marker-end="url(#arr)"/>',
        # Yes -> Phase III
        '<path d="M 504,62 L 528,62" class="edge" marker-end="url(#arr)"/>',
        '<text x="507" y="56" class="t-edge">Yes</text>',
        _box(528, 34, 96, 56, [
            ("t-title", "Indep. Labeling"),
            ("t-sub", "Full corpus"),
            ("t-sub", "35,396 spans"),
        ], cls="node-core"),
        '<path d="M 624,62 L 638,62" class="edge" marker-end="url(#arr)"/>',
        _cylinder(638, 34, 88, 56, [
            ("t-title", "UIT-ViSD4SA"),
            ("t-sub", "Random split"),
            ("t-sub", "7 : 1 : 2"),
        ]),
    ]
    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" '
        f'font-family="Segoe UI, Arial, Helvetica, sans-serif">\n'
        f'  <rect x="0" y="0" width="{w}" height="{h}" fill="#ffffff"/>\n'
        f'{SVG_STYLE_DEFS}\n  ' + "\n  ".join(body) + "\n</svg>"
    )


# ==============================================================================
# FIGURE 2: Vi-AbSQA (Dang, Hao, & Nguyen, ACM TALLIP 2024) — Verbatim §3 & Fig. 2
# Note: Paper does NOT state a numeric threshold (only "acceptable / required
# threshold"), and reports reaching Cohen's κ = 0.81 after 5 rounds.
# ==============================================================================

def svg_vi_absqa() -> str:
    w, h = 740, 174
    body = [
        _phase(6, 5, 190, 163, "I. COLLECTION &amp; GUIDELINES"),
        _phase(204, 5, 274, 163, "II. STAGE 1: TRAINING ANNOTATORS (5 ROUNDS)"),
        _phase(486, 5, 248, 163, "III. STAGE 2: ANNOTATION, VERIFY &amp; SPLIT"),
        # Phase I
        _cylinder(14, 26, 76, 56, [
            ("t-title", "Foody.vn"),
            ("t-sub", "Restaurant"),
            ("t-sub", "reviews"),
        ]),
        '<path d="M 90,54 L 102,54" class="edge" marker-end="url(#arr)"/>',
        _box(102, 26, 86, 56, [
            ("t-title", "Preprocess"),
            ("t-sub", "Sent. split + TF-IDF"),
            ("t-sub", "Filter &lt; 5 words"),
        ]),
        _box(14, 112, 174, 44, [
            ("t-title", "Guideline Development"),
            ("t-sub", "Expert + 3 Ann. • {C, A, P, O} + null"),
        ]),
        # Phase I -> II
        '<path d="M 188,54 L 214,54" class="edge" marker-end="url(#arr)"/>',
        '<path d="M 188,134 L 254,134 L 254,82" class="edge" marker-end="url(#arr)"/>',
        # Phase II
        _box(214, 26, 88, 56, [
            ("t-title", "Training Annot."),
            ("t-sub", "3 Ann. + Expert"),
            ("t-sub", "5 continuous rnds"),
        ], cls="node-core"),
        '<path d="M 302,54 L 314,54" class="edge" marker-end="url(#arr)"/>',
        _box(314, 26, 72, 56, [
            ("t-title", "Cohen\'s κ"),
            ("t-sub", "Quadruple"),
            ("t-sub", "κ = 0.81 (R5)"),
        ]),
        '<path d="M 386,54 L 398,54" class="edge" marker-end="url(#arr)"/>',
        _diamond(434, 54, 36, 28, [
            ("t-title", "IAA"),
            ("t-sub-b", "acceptable?"),
        ]),
        # Feedback loop (No) -> Expert decision & revise guidelines -> Guidelines box (per Fig. 2)
        '<path d="M 434,82 L 434,134 L 404,134" class="edge" marker-end="url(#arr)"/>',
        '<text x="439" y="109" class="t-edge">No</text>',
        _box(274, 114, 130, 40, [
            ("t-title", "Discuss &amp; Expert Decision"),
            ("t-sub", "Revise guidelines if needed"),
        ]),
        '<path d="M 274,134 L 266,134 L 266,82" class="edge" marker-end="url(#arr)"/>',
        # Yes -> Phase III
        '<path d="M 470,54 L 494,54" class="edge" marker-end="url(#arr)"/>',
        '<text x="473" y="48" class="t-edge">Yes</text>',
        _box(494, 26, 74, 56, [
            ("t-title", "Indep. Annot."),
            ("t-sub", "Annotation tool"),
            ("t-sub", "+ Expert consult"),
        ], cls="node-core"),
        '<path d="M 568,54 L 578,54" class="edge" marker-end="url(#arr)"/>',
        _box(578, 26, 68, 56, [
            ("t-title", "Cross-Check"),
            ("t-sub", "&amp; Expert"),
            ("t-sub", "verification"),
        ]),
        '<path d="M 646,54 L 656,54" class="edge" marker-end="url(#arr)"/>',
        _cylinder(656, 26, 72, 56, [
            ("t-title", "Vi-AbSQA"),
            ("t-sub", "2,950 sents"),
            ("t-sub", "7 : 1 : 2*"),
        ]),
        '<text x="610" y="128" class="t-note" text-anchor="middle">Verify: ≥ 2 aspect categories with distinct polarities</text>',
        '<text x="610" y="141" class="t-note" text-anchor="middle">*Split via iterative stratification (9,660 quadruples)</text>',
    ]
    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" '
        f'font-family="Segoe UI, Arial, Helvetica, sans-serif">\n'
        f'  <rect x="0" y="0" width="{w}" height="{h}" fill="#ffffff"/>\n'
        f'{SVG_STYLE_DEFS}\n  ' + "\n  ".join(body) + "\n</svg>"
    )


# ==============================================================================
# FIGURE 3: Polish-ASTE (Lango et al., LREC-COLING 2024) — Verbatim §3.1 & §4.1
# ==============================================================================

def svg_polish_aste() -> str:
    w, h = 740, 162
    body = [
        _phase(6, 5, 224, 151, "I. SOURCE &amp; EXPERT GUIDELINES"),
        _phase(238, 5, 162, 151, "II. ANNOTATION (DOCCANO)"),
        _phase(408, 5, 326, 151, "III. EXPERT QC, IAA CHECK &amp; RELEASE"),
        # Phase I
        _cylinder(14, 30, 88, 54, [
            ("t-title", "WCCRS Train"),
            ("t-sub", "Hotels &amp; Prod."),
            ("t-sub", "(Strip doc lbl)"),
        ]),
        '<path d="M 102,57 L 114,57" class="edge" marker-end="url(#arr)"/>',
        _box(114, 30, 108, 54, [
            ("t-title", "Guidelines &amp; Q&amp;A"),
            ("t-sub", "NLP Expert rules"),
            ("t-sub", "(A, O, P) triplets"),
        ]),
        # Phase I -> II
        '<path d="M 222,57 L 248,57" class="edge" marker-end="url(#arr)"/>',
        _box(248, 30, 142, 54, [
            ("t-title", "Manual Annotation"),
            ("t-sub", "Doccano • Native speakers"),
            ("t-sub", "Flag press releases (OOD)"),
        ], cls="node-core"),
        # Phase II -> III (Expert QC + IAA Check)
        '<path d="M 390,57 L 418,57" class="edge" marker-end="url(#arr)"/>',
        '<path d="M 390,68 L 402,68 L 402,124 L 418,124" class="edge-dash" marker-end="url(#arr-muted)"/>',
        _box(418, 30, 96, 54, [
            ("t-title", "Expert QC"),
            ("t-sub", "NLP expert review"),
            ("t-sub-b", "Correction &lt; 5%"),
        ]),
        _box(418, 102, 134, 44, [
            ("t-title", "IAA Measurement"),
            ("t-sub", "Re-annotate 50 Hotels → 78% same"),
        ], cls="node-dashed"),
        '<path d="M 514,57 L 528,57" class="edge" marker-end="url(#arr)"/>',
        _box(528, 30, 88, 54, [
            ("t-title", "OOD Exclusion"),
            ("t-sub", "Exclude flagged"),
            ("t-sub", "press releases"),
        ]),
        '<path d="M 616,57 L 630,57" class="edge" marker-end="url(#arr)"/>',
        _cylinder(630, 30, 96, 54, [
            ("t-title", "Polish-ASTE"),
            ("t-sub", "590 Hot. / 511 Prod."),
            ("t-sub", "Split 60 / 20 / 20"),
        ]),
        '<path d="M 572,84 L 572,124 L 586,124" class="edge-dash" marker-end="url(#arr-muted)"/>',
        _box(586, 108, 140, 32, [
            ("t-title", "OOD Auxiliary Set"),
            ("t-sub", "Released separately"),
        ], cls="node-dashed"),
    ]
    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" '
        f'font-family="Segoe UI, Arial, Helvetica, sans-serif">\n'
        f'  <rect x="0" y="0" width="{w}" height="{h}" fill="#ffffff"/>\n'
        f'{SVG_STYLE_DEFS}\n  ' + "\n  ".join(body) + "\n</svg>"
    )


# ==============================================================================
# FIGURE 4: EmoGRACE (Zorenböhmer, Schmidt, & Resch, SNAM 2026) — Verbatim §3.1–3.2
# ==============================================================================

def svg_emograce() -> str:
    w, h = 740, 126
    body = [
        _phase(6, 5, 258, 115, "I. DATA &amp; PILOT REVISION"),
        _phase(272, 5, 174, 115, "II. IN-PERSON ANNOTATION"),
        _phase(454, 5, 280, 115, "III. MAJORITY VOTE &amp; SPLIT"),
        # Phase I
        _cylinder(14, 34, 86, 62, [
            ("t-title", "Twitter/X API"),
            ("t-sub", "75% UK random"),
            ("t-sub", "25% US disaster"),
        ]),
        '<path d="M 100,65 L 112,65" class="edge" marker-end="url(#arr)"/>',
        _box(112, 34, 144, 62, [
            ("t-title", "Pilot Test &amp; Guideline Rev."),
            ("t-sub", "Shaver (4 emo + None)"),
            ("t-sub", "Pilot 50 Tweets → N/Pron/V"),
        ]),
        # Phase I -> II
        '<path d="M 256,65 L 282,65" class="edge" marker-end="url(#arr)"/>',
        _box(282, 34, 154, 62, [
            ("t-title", "In-Person Sessions (Doccano)"),
            ("t-sub", "7 ann. (3/Tweet) • 2,766 Tweets"),
            ("t-sub", "Same pace + live discussion"),
        ], cls="node-core"),
        # Phase II -> III
        '<path d="M 436,65 L 464,65" class="edge" marker-end="url(#arr)"/>',
        _box(464, 34, 152, 62, [
            ("t-title", "Majority Vote (≥ 2/3)"),
            ("t-sub", "Char-level aspect (89% kept)"),
            ("t-sub", "Drop 0-overlap; 12 ties rev."),
        ]),
        '<path d="M 616,65 L 630,65" class="edge" marker-end="url(#arr)"/>',
        _cylinder(630, 34, 96, 62, [
            ("t-title", "ABEA Corpus"),
            ("t-sub", "2,621 Tweets"),
            ("t-sub", "Split 70 / 10 / 20"),
        ]),
    ]
    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" '
        f'font-family="Segoe UI, Arial, Helvetica, sans-serif">\n'
        f'  <rect x="0" y="0" width="{w}" height="{h}" fill="#ffffff"/>\n'
        f'{SVG_STYLE_DEFS}\n  ' + "\n  ".join(body) + "\n</svg>"
    )


# ==============================================================================
# FIGURE 5: RadiNet v2.1 (Proposed Protocol — Uniform N = 100 / Round)
# Strictly planar (0 crossing edges), authentic ACL / LREC / TALLIP diagram style
# ==============================================================================

def svg_radinet_v2() -> str:
    w, h = 740, 224
    body = [
        _phase(6, 5, 168, 213, "I. STAGE-0 AUDIT &amp; SCHEMA"),
        _phase(182, 5, 272, 213, "II. BLIND PILOT LOOP (4 × N = 100)"),
        _phase(462, 5, 92, 213, "III. REVISION"),
        _phase(562, 5, 172, 213, "IV. EXPERT QC &amp; RELEASE"),

        # --- PHASE I ---
        _cylinder(12, 28, 70, 50, [
            ("t-title", "Raw Corpus"),
            ("t-sub", "6,880 Real"),
            ("t-sub", "+ 5,869 Syn"),
        ]),
        '<path d="M 82,53 L 92,53" class="edge" marker-end="url(#arr)"/>',
        _box(92, 28, 76, 50, [
            ("t-title", "Stage-0 Audit"),
            ("t-sub", "0 near-dup"),
            ("t-sub", "Drift 2.5%"),
        ]),
        '<path d="M 130,78 L 130,108" class="edge" marker-end="url(#arr)"/>',
        _box(12, 108, 156, 48, [
            ("t-title", "Anti-Greedy Guidelines (v2.1)"),
            ("t-sub", "Location-Anchored (A, O, P) + []"),
            ("t-sub", "Clause-boundary &amp; intensity rules"),
        ]),

        # --- PHASE II ---
        '<path d="M 168,53 L 190,53" class="edge" marker-end="url(#arr)"/>',
        _box(190, 28, 124, 50, [
            ("t-title", "Sampling &amp; Queue Split"),
            ("t-sub-b", "4 Rounds × N = 100"),
            ("t-sub", "0 test in R1–R3"),
        ]),
        # Down from Sampling -> Blind Labeling
        '<path d="M 231,78 L 231,108" class="edge" marker-end="url(#arr)"/>',
        '<text x="236" y="96" class="t-edge">N = 100</text>',
        # Guidelines -> Blind Labeling
        '<path d="M 168,132 L 190,132" class="edge" marker-end="url(#arr)"/>',
        _box(190, 108, 82, 48, [
            ("t-title", "Blind Labeling"),
            ("t-sub", "2 Isolated Ann."),
            ("t-sub", "Raw text only"),
        ], cls="node-core"),
        '<path d="M 272,132 L 284,132" class="edge" marker-end="url(#arr)"/>',
        _box(284, 108, 74, 48, [
            ("t-title", "IAA Metrics"),
            ("t-sub", "Pairwise F1"),
            ("t-sub", "&amp; Cohen\'s κ"),
        ]),
        '<path d="M 358,132 L 370,132" class="edge" marker-end="url(#arr)"/>',
        _diamond(408, 132, 38, 25, [
            ("t-title", "R4 Gate"),
            ("t-sub-b", "Met?"),
        ]),
        # Feedback loop (No / R1–R3)
        '<path d="M 408,157 L 408,192 L 358,192" class="edge" marker-end="url(#arr)"/>',
        '<text x="413" y="176" class="t-edge">No /</text>',
        '<text x="413" y="185" class="t-edge">R1–R3</text>',
        _box(190, 174, 168, 36, [
            ("t-title", "Adjudicate 100% &amp; Revise Guide"),
            ("t-sub", "Update v2.1→v2.3 • Freeze after R3"),
        ]),
        '<path d="M 190,192 L 90,192 L 90,156" class="edge" marker-end="url(#arr)"/>',
        '<text x="136" y="187" class="t-note" text-anchor="middle">Next round (r + 1)</text>',

        # --- PHASE II -> PHASE III (Two clean non-crossing inputs) ---
        '<path d="M 314,44 L 468,44" class="edge" marker-end="url(#arr)"/>',
        '<text x="391" y="39" class="t-note" text-anchor="middle">1,432 flagged real sents</text>',
        '<path d="M 408,107 L 408,62 L 468,62" class="edge" marker-end="url(#arr)"/>',
        '<text x="413" y="88" class="t-edge">Yes</text>',
        '<text x="413" y="97" class="t-note">(Frozen)</text>',

        # --- PHASE III ---
        _box(468, 28, 80, 50, [
            ("t-title", "Targeted Rev."),
            ("t-sub", "100% 2× dev/test"),
            ("t-sub", "50/50 train"),
        ], cls="node-core"),

        # --- PHASE IV ---
        '<path d="M 548,53 L 568,53" class="edge" marker-end="url(#arr)"/>',
        _box(568, 28, 72, 50, [
            ("t-title", "Expert QC"),
            ("t-sub", "Cross-check"),
            ("t-sub", "200 random"),
        ]),
        '<path d="M 604,78 L 604,107" class="edge" marker-end="url(#arr)"/>',
        _diamond(604, 132, 34, 25, [
            ("t-title", "QC Edit"),
            ("t-sub-b", "&lt; 5%?"),
        ]),
        # QC Fail loop back to Targeted Revision (clean, zero crossing)
        '<path d="M 570,132 L 508,132 L 508,78" class="edge" marker-end="url(#arr)"/>',
        '<text x="536" y="126" class="t-edge">No</text>',
        # QC Pass -> Master v2
        '<path d="M 638,132 L 660,132" class="edge" marker-end="url(#arr)"/>',
        '<text x="642" y="125" class="t-edge">Yes</text>',
        _cylinder(660, 104, 68, 56, [
            ("t-title", "Master v2"),
            ("t-sub", "12,749 sents"),
            ("t-sub", "80 / 10 / 10"),
        ]),
        '<text x="648" y="186" class="t-note" text-anchor="middle">Immutable splits (80/10/10);</text>',
        '<text x="648" y="197" class="t-note" text-anchor="middle">ready for Phase 2 training</text>',
    ]
    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" '
        f'font-family="Segoe UI, Arial, Helvetica, sans-serif">\n'
        f'  <rect x="0" y="0" width="{w}" height="{h}" fill="#ffffff"/>\n'
        f'{SVG_STYLE_DEFS}\n  ' + "\n  ".join(body) + "\n</svg>"
    )


def build_html() -> str:
    s1 = svg_uit_visd4sa()
    s2 = svg_vi_absqa()
    s3 = svg_polish_aste()
    s4 = svg_emograce()
    s5 = svg_radinet_v2()

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8" />
<title>Đối sánh Quy trình Gán nhãn: RadiNet v2.1 vs. 4 Bài báo Quốc tế</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 0;
  }}
  * {{
    box-sizing: border-box;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }}
  html, body {{
    margin: 0;
    padding: 0;
    background: #ffffff;
    color: #111827;
    font-family: "Segoe UI", "Calibri", Arial, sans-serif;
    font-size: 8.4pt;
    line-height: 1.38;
  }}
  .page {{
    width: 210mm;
    height: 297mm;
    padding: 11.5mm 13.5mm 14mm 13.5mm;
    position: relative;
    overflow: hidden;
    page-break-after: always;
    break-after: page;
    background: #ffffff;
  }}
  .page:last-child {{
    page-break-after: auto;
    break-after: auto;
  }}

  /* Running Header */
  .running-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 14px;
    border-bottom: 1px solid #9ca3af;
    padding-bottom: 4px;
    margin-bottom: 9px;
    font-size: 7.2pt;
    color: #4b5563;
  }}
  .running-header .rh-left {{
    font-weight: 700;
    color: #111827;
    white-space: nowrap;
  }}
  .running-header .rh-right {{
    font-family: "Consolas", monospace;
    color: #6b7280;
    white-space: nowrap;
  }}

  /* Footer */
  .page-footer {{
    position: absolute;
    left: 13.5mm;
    right: 13.5mm;
    bottom: 7.5mm;
    border-top: 1px solid #d1d5db;
    padding-top: 4px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 7.1pt;
    color: #6b7280;
  }}
  .page-footer .pf-page {{
    font-weight: 700;
    color: #111827;
  }}

  /* Academic Header */
  .doc-header {{
    border-top: 2.8px solid #111827;
    border-bottom: 1.4px solid #111827;
    padding: 9px 2px 9px 2px;
    margin-bottom: 9px;
  }}
  .doc-kicker {{
    display: flex;
    justify-content: space-between;
    font-size: 7pt;
    font-weight: 700;
    letter-spacing: 0.7px;
    text-transform: uppercase;
    color: #4b5563;
    margin-bottom: 4px;
  }}
  .doc-header h1 {{
    margin: 0 0 4px 0;
    font-size: 13.2pt;
    line-height: 1.24;
    font-weight: 800;
    color: #111827;
  }}
  .doc-sub {{
    margin: 0;
    font-size: 8.05pt;
    color: #374151;
    line-height: 1.38;
  }}

  /* Legend Bar */
  .legend-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    background: #f9fafb;
    border: 1px solid #d1d5db;
    border-radius: 3px;
    padding: 5px 10px;
    margin-bottom: 10px;
    font-size: 7.15pt;
    color: #374151;
  }}
  .leg-item {{
    display: inline-flex;
    align-items: center;
    gap: 5px;
    white-space: nowrap;
  }}

  /* Section Title */
  .sec-title {{
    display: flex;
    align-items: center;
    gap: 7px;
    margin: 0 0 7px 0;
    padding-bottom: 3px;
    border-bottom: 1.4px solid #111827;
  }}
  .sec-num {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 17px;
    height: 17px;
    border-radius: 2px;
    background: #111827;
    color: #ffffff;
    font-size: 7.6pt;
    font-weight: 700;
    flex-shrink: 0;
  }}
  .sec-title h2 {{
    margin: 0;
    font-size: 9.4pt;
    font-weight: 700;
    color: #111827;
  }}
  .sec-tag {{
    margin-left: auto;
    font-size: 6.7pt;
    font-weight: 600;
    color: #374151;
    background: #f3f4f6;
    border: 1px solid #d1d5db;
    padding: 1.5px 7px;
    border-radius: 2px;
    white-space: nowrap;
  }}

  /* Figure Cards */
  .fig-block {{
    border: 1px solid #d1d5db;
    border-radius: 4px;
    background: #ffffff;
    padding: 6.5px 8px 5.5px 8px;
    margin-bottom: 9px;
  }}
  .fig-block.highlight {{
    border: 1.5px solid #111827;
    background: #ffffff;
  }}
  .fig-head {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 10px;
    margin-bottom: 3px;
    padding-bottom: 2.5px;
    border-bottom: 1px solid #e5e7eb;
  }}
  .fig-name {{
    font-size: 8.2pt;
    font-weight: 700;
    color: #111827;
  }}
  .fig-venue {{
    font-size: 7.1pt;
    font-weight: 600;
    color: #4b5563;
    white-space: nowrap;
  }}
  .fig-cap {{
    font-size: 7.25pt;
    color: #374151;
    margin-top: 3.5px;
    line-height: 1.33;
  }}
  .fig-cap strong {{ color: #111827; }}

  /* Callout */
  .callout {{
    border: 1px solid #d1d5db;
    border-left: 3px solid #111827;
    background: #f9fafb;
    border-radius: 3px;
    padding: 7.5px 10px;
    margin-bottom: 10px;
    font-size: 7.55pt;
    color: #1f2937;
    line-height: 1.38;
  }}
  .callout-title {{
    font-weight: 700;
    font-size: 8.05pt;
    color: #111827;
    margin-bottom: 3px;
  }}
  .callout ul {{
    margin: 0;
    padding-left: 15px;
  }}
  .callout li {{
    margin-bottom: 2.5px;
  }}
  .callout li:last-child {{ margin-bottom: 0; }}

  code {{
    font-family: "Consolas", monospace;
    font-size: 6.95pt;
    background: #f3f4f6;
    color: #111827;
    padding: 0.5px 3px;
    border-radius: 2px;
    border: 0.5px solid #e5e7eb;
  }}

  /* References */
  .refs-box {{
    border: 1px solid #d1d5db;
    border-radius: 3px;
    padding: 6px 9px;
    background: #ffffff;
  }}
  .refs-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 3.5px 14px;
    font-size: 6.75pt;
    color: #374151;
    line-height: 1.3;
  }}
  .ref-item {{ margin: 0; }}
  .ref-num {{ font-weight: 700; color: #111827; }}
</style>
</head>
<body>

<!-- ==================== PAGE 1 ==================== -->
<div class="page">
  <div class="doc-header">
    <div class="doc-kicker">
      <span>BÁO CÁO ĐỐI SÁNH SƠ ĐỒ QUY TRÌNH GÁN NHÃN &bull; GỬI GIẢNG VIÊN HƯỚNG DẪN</span>
      <span>DỰ ÁN RADINET &bull; TP.HCM</span>
    </div>
    <h1>ĐỐI SÁNH SƠ ĐỒ QUY TRÌNH GÁN NHÃN ASTE: RADINET v2.1 SO VỚI 4 BÀI BÁO QUỐC TẾ</h1>
    <p class="doc-sub">
      Trình bày lại toàn bộ quy trình gán nhãn của 4 công trình quốc tế tham chiếu (<em>UIT-ViSD4SA</em> [1], <em>Vi-AbSQA</em> [2],
      <em>Polish-ASTE</em> [3], <em>EmoGRACE</em> [4]) cùng quy trình đề xuất <strong>RadiNet v2.1</strong> theo cùng chuẩn lưu đồ bài báo khoa học
      (ACL/LREC/ACM TALLIP), đồng thời điều chỉnh cỡ mẫu các vòng pilot về giá trị đồng đều <strong>N = 100 câu/vòng</strong>.
    </p>
  </div>

  <div class="legend-bar">
    <strong style="white-space:nowrap;">Ký hiệu chuẩn:</strong>
    <span class="leg-item">
      <svg width="20" height="13" viewBox="0 0 20 13"><path d="M2,3 L2,10 A8,2.2 0 0 0 18,10 L18,3 Z" fill="#fff" stroke="#1f2937" stroke-width="1"/><ellipse cx="10" cy="3" rx="8" ry="2.2" fill="#f3f4f6" stroke="#1f2937" stroke-width="1"/></svg>
      Kho ngữ liệu / Đầu ra
    </span>
    <span class="leg-item">
      <svg width="20" height="12" viewBox="0 0 20 12"><rect x="1" y="1" width="18" height="10" rx="2" fill="#fff" stroke="#1f2937" stroke-width="1"/></svg>
      Bước xử lý / Đánh giá
    </span>
    <span class="leg-item">
      <svg width="20" height="12" viewBox="0 0 20 12"><rect x="1" y="1" width="18" height="10" rx="2" fill="#f3f4f6" stroke="#111827" stroke-width="1.3"/></svg>
      Gán nhãn thủ công
    </span>
    <span class="leg-item">
      <svg width="16" height="13" viewBox="0 0 16 13"><polygon points="8,1 15,6.5 8,12 1,6.5" fill="#fff" stroke="#111827" stroke-width="1.2"/></svg>
      Cổng quyết định (IAA / QC)
    </span>
    <span class="leg-item">
      <svg width="20" height="12" viewBox="0 0 20 12"><rect x="1" y="1" width="18" height="10" rx="2" fill="#fafafa" stroke="#9ca3af" stroke-width="0.9" stroke-dasharray="3,2"/></svg>
      Phân pha quy trình
    </span>
  </div>

  <div class="sec-title">
    <span class="sec-num">1</span>
    <h2>Hệ thống Sơ đồ Quy trình Gán nhãn của 4 Công trình Quốc tế [1&ndash;4]</h2>
    <span class="sec-tag">Đối chiếu trung thực từ toàn văn 4 PDF gốc</span>
  </div>

  <div class="fig-block">
    <div class="fig-head">
      <span class="fig-name">Hình 1. Quy trình gán nhãn của UIT-ViSD4SA (Nguyen et al.) [1]</span>
      <span class="fig-venue">PACLIC 35 (2021) &bull; Tiếng Việt (Điện thoại) &bull; 11,122 bình luận</span>
    </div>
    {s1}
    <div class="fig-cap">
      <strong>Tóm lược theo Mục 3.1&ndash;3.2 &amp; Hình 3 [1]:</strong> Chỉnh sửa bộ luật từ UIT-ViSFD để xác định span ngắn nhất (10 khía cạnh &times; 3 cực tính),
      huấn luyện qua 4 vòng lặp (lấy ngẫu nhiên 30&ndash;70 câu/vòng) đo <em>Pairwise F1</em> tăng dần (65.10% &rarr; 71.10% &rarr; 79.20% &rarr; 80.90%),
      thảo luận và bỏ phiếu các ca lệch trước khi gán độc lập toàn bộ 11,122 bình luận (35,396 span) rồi chia ngẫu nhiên theo tỷ lệ 7:1:2.
    </div>
  </div>

  <div class="fig-block">
    <div class="fig-head">
      <span class="fig-name">Hình 2. Quy trình gán nhãn của Vi-AbSQA (Dang, Hao, &amp; Nguyen) [2]</span>
      <span class="fig-venue">ACM TALLIP (2024) &bull; Tiếng Việt (Nhà hàng) &bull; 2,950 câu (9,660 bộ tứ)</span>
    </div>
    {s2}
    <div class="fig-cap">
      <strong>Tóm lược theo Mục 3 &amp; Hình 2 [2]:</strong> Thu thập đánh giá từ Foody.vn, tách câu, khử trùng bằng TF-IDF và lọc câu &lt; 5 từ/không dấu.
      Chia 2 giai đoạn: (1) 3 người gán nhãn cùng chuyên gia gán lặp 5 vòng liên tiếp đo <em>Cohen's &kappa;</em> (đạt <strong>&kappa; = 0.81</strong>) và cập nhật bộ luật;
      (2) gán độc lập có kiểm chéo chuyên gia, xác minh ràng buộc &ge; 2 khía cạnh khác cực tính rồi chia tập 7:1:2 bằng phân tầng lặp.
    </div>
  </div>

  <div class="fig-block" style="margin-bottom: 0;">
    <div class="fig-head">
      <span class="fig-name">Hình 3. Quy trình gán nhãn của Polish-ASTE (Lango et al.) [3]</span>
      <span class="fig-venue">LREC-COLING (2024) &bull; Tiếng Ba Lan (Khách sạn &amp; Sản phẩm) &bull; 1,101 câu</span>
    </div>
    {s3}
    <div class="fig-cap">
      <strong>Tóm lược theo Mục 3.1 &amp; 4.1 [3]:</strong> Lấy dữ liệu khách sạn và sản phẩm từ tập train của WCCRS (bỏ nhãn cũ), người bản ngữ học bộ luật do chuyên gia NLP
      biên soạn kèm phiên Q&amp;A rồi gán bộ ba <code>(A, O, P)</code> trên Doccano (gắn cờ loại bài báo chí OOD để phát hành riêng). Chuyên gia NLP rà soát &amp; chỉnh sửa đầu ra
      (tỷ lệ sửa <strong>&lt; 5%</strong>); đo IAA bằng cách gán lại 50 câu khách sạn (đạt 78% khớp nguyên câu); chia tập 60/20/20.
    </div>
  </div>

  <div class="page-footer">
    <span>Dự án RadiNet &mdash; Đối sánh Sơ đồ Quy trình Gán nhãn ASTE</span>
    <span>Hình 1&ndash;3: UIT-ViSD4SA, Vi-AbSQA &amp; Polish-ASTE</span>
    <span class="pf-page">Trang 1 / 2</span>
  </div>
</div>

<!-- ==================== PAGE 2 ==================== -->
<div class="page">
  <div class="running-header">
    <span class="rh-left">ĐỐI SÁNH SƠ ĐỒ QUY TRÌNH GÁN NHÃN: RADINET v2.1 VS. 4 BÀI BÁO QUỐC TẾ</span>
    <span class="rh-right">Hình 4&ndash;5: EmoGRACE, RadiNet v2.1 &amp; Tài liệu Tham khảo</span>
  </div>

  <div class="fig-block">
    <div class="fig-head">
      <span class="fig-name">Hình 4. Quy trình gán nhãn của EmoGRACE (Zorenb&ouml;hmer et al.) [4]</span>
      <span class="fig-venue">Springer SNAM (2026) &bull; Tiếng Anh (MXH &amp; Thiên tai) &bull; 2,621 Tweets</span>
    </div>
    {s4}
    <div class="fig-cap">
      <strong>Tóm lược theo Mục 3.1&ndash;3.2 [4]:</strong> Thu thập 75% Tweet ngẫu nhiên (Anh) + 25% Tweet thiên tai (Mỹ, lọc bằng XLM-R). Thử nghiệm bộ luật
      trên tập pilot 50 Tweet để siết khía cạnh về danh từ/đại từ/động từ. Sau đó 7 người gán (3 người/Tweet, tổng 2,766 Tweet) gán đồng bộ trực tiếp trên Doccano
      (có thảo luận tại chỗ), tổng hợp bằng biểu quyết đa số mức ký tự (&ge; 2/3, giữ 89% ký tự; duyệt tay 12 ca hòa cảm xúc) thu về 2,621 Tweet, chia 70/10/20.
    </div>
  </div>

  <div class="sec-title" style="margin-top: 9px;">
    <span class="sec-num">2</span>
    <h2>Sơ đồ Quy trình Gán nhãn &amp; Chuẩn hóa RadiNet v2.1 (Chuẩn Bài báo)</h2>
    <span class="sec-tag">Mẫu đều N = 100 / vòng &bull; Bảo vệ kép IAA + Expert QC</span>
  </div>

  <div class="fig-block highlight">
    <div class="fig-head">
      <span class="fig-name">Hình 5. Quy trình chuẩn hóa &amp; kiểm định chất lượng dữ liệu ASTE RadiNet v2.1</span>
      <span class="fig-venue">Kế thừa [1&ndash;4] &bull; 6,880 câu thật + 5,869 tổng hợp (TP.HCM)</span>
    </div>
    {s5}
    <div class="fig-cap">
      <strong>Kiến trúc 4 pha khép kín:</strong> (I) Kiểm toán nền Stage-0 (khử gần trùng lặp 0 cặp &ge; 0.90, kiểm tra lệch schema 2.5% &le; 10%, khóa chia tập 80/10/10)
      và ban hành bộ luật chống tham lam v2.1; (II) Vòng lặp Pilot mù độc lập gồm <strong>4 vòng cỡ mẫu đều N = 100 câu</strong> (cách ly 0 câu <code>test</code> ở R1&ndash;R3,
      khóa bộ luật sau R3, kiểm định cổng dừng R4 bằng đồng thời <em>Pairwise Span-F1</em> &amp; <em>Cohen's &kappa;</em>); (III) Chuẩn hóa có mục tiêu trên 1,432 câu thật bị gắn cờ
      (kiểm kép 100% <code>dev/test</code>); (IV) Hậu kiểm chéo chuyên gia 200 câu với ngưỡng sửa lỗi <strong>&lt; 5%</strong> trước khi đóng băng Master v2.
    </div>
  </div>

  <div class="callout">
    <div class="callout-title">Tổng hợp Điểm Kế thừa &amp; Cải tiến của RadiNet v2.1 khi Đối sánh Trực quan với 4 Công trình [1&ndash;4]</div>
    <ul>
      <li><strong>Chuẩn hóa vòng lặp Pilot đều mẫu (4 &times; N = 100):</strong> Kế thừa cơ chế hiệu chuẩn đa vòng có cổng dừng từ <em>UIT-ViSD4SA</em> [1] và <em>Vi-AbSQA</em> [2]
      (khắc phục việc thiếu pilot tiền kỳ ở <em>Polish-ASTE</em> [3] và chỉ thử 50 mẫu ở <em>EmoGRACE</em> [4]), đồng thời cố định cỡ mẫu bằng nhau giữa mọi vòng.</li>
      <li><strong>Triệt tiêu thiên lệch đồng thuận nhóm (<em>Peer Conformity</em>):</strong> Khác với phiên gán trực tiếp có thảo luận tại chỗ của <em>EmoGRACE</em> [4]
      (được chính tác giả ghi nhận là rủi ro ở Mục 5.1.4), RadiNet v2.1 bắt buộc chấm mù cách ly 100% trên văn bản trắng và chỉ họp phân xử sau khi khóa kết quả đo IAA.</li>
      <li><strong>Lớp bảo vệ kép (Tiền kỳ IAA + Hậu kỳ Expert QC &lt; 5%):</strong> Kết hợp vòng lặp IAA trước khi gán của [1, 2] với cổng hậu kiểm chuyên gia
      <em>Correction Rate &lt; 5%</em> của <em>Polish-ASTE</em> [3] và kiểm kép 100% tập đánh giá <code>dev/test</code>.</li>
      <li><strong>Kiểm soát chống rò rỉ dữ liệu chặt chẽ:</strong> Kết hợp khử gần trùng TF-IDF/Jaccard &ge; 0.90 (kế thừa <em>Vi-AbSQA</em> [2]), tách nguồn <code>news/social</code>
      (mở rộng ý tưởng tách văn bản báo chí của <em>Polish-ASTE</em> [3]), và cách ly tuyệt đối <code>0</code> câu <code>test</code> khỏi các vòng sửa luật R1&ndash;R3.</li>
    </ul>
  </div>

  <div class="sec-title" style="margin-bottom: 5px;">
    <span class="sec-num">3</span>
    <h2>Tài liệu Tham khảo (4 Bài báo Đối sánh Gốc)</h2>
    <span class="sec-tag">Đã đối chiếu trực tiếp từ bản PDF gốc</span>
  </div>

  <div class="refs-box">
    <div class="refs-grid">
      <p class="ref-item"><span class="ref-num">[1]</span> K. T.-T. Nguyen, S. K. Huynh, P. H. Pham, L. L. Phan, D.-V. Nguyen &amp; K. V. Nguyen (2021). <em>Span Detection for Aspect-Based Sentiment Analysis in Vietnamese (UIT-ViSD4SA)</em>. Proc. PACLIC 35, pp. 318&ndash;328 (arXiv:2110.07833).</p>
      <p class="ref-item"><span class="ref-num">[2]</span> T. V. Dang, D. Hao &amp; N. Nguyen (2024). <em>Vi-AbSQA: Multi-task Prompt Instruction Tuning Model for Vietnamese Aspect-based Sentiment Quadruple Analysis</em>. ACM TALLIP, DOI: 10.1145/3676886.</p>
      <p class="ref-item"><span class="ref-num">[3]</span> M. Lango, B. Naglik, M. Lango &amp; I. Naglik (2024). <em>Polish-ASTE: Aspect-Sentiment Triplet Extraction Datasets for Polish</em>. Proc. LREC-COLING 2024, pp. 12821&ndash;12828.</p>
      <p class="ref-item"><span class="ref-num">[4]</span> C. Zorenb&ouml;hmer, S. Schmidt &amp; B. Resch (2026). <em>EmoGRACE: Aspect-based emotion analysis for social media data</em>. Social Network Analysis and Mining (SNAM), DOI: 10.1007/s13278-026-01585-5.</p>
    </div>
  </div>

  <div class="page-footer">
    <span>Dự án RadiNet &mdash; Đối sánh Sơ đồ Quy trình Gán nhãn ASTE</span>
    <span>Hình 4 (EmoGRACE), Hình 5 (RadiNet v2.1) &amp; Tham khảo [1&ndash;4]</span>
    <span class="pf-page">Trang 2 / 2</span>
  </div>
</div>

</body>
</html>
"""


def export_standalone_figures(browser: str) -> None:
    """Export each of the 5 publication-grade diagrams as both .svg and crisp 3x PNG."""
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("fig1_uit_visd4sa_workflow", svg_uit_visd4sa(), 740, 162),
        ("fig2_vi_absqa_workflow", svg_vi_absqa(), 740, 174),
        ("fig3_polish_aste_workflow", svg_polish_aste(), 740, 162),
        ("fig4_emograce_workflow", svg_emograce(), 740, 126),
        ("fig5_radinet_v2_workflow", svg_radinet_v2(), 740, 224),
    ]
    with tempfile.TemporaryDirectory(prefix="radinet_figs_") as tmpdir:
        tmp = Path(tmpdir)
        for name, svg_str, w, h in specs:
            svg_path = FIG_DIR / f"{name}.svg"
            svg_path.write_text(svg_str, encoding="utf-8")

            pad = 12
            win_w = w + 2 * pad
            win_h = h + 2 * pad
            html_wrap = (
                "<!DOCTYPE html><html><head><meta charset='UTF-8'/>"
                f"<style>html,body{{margin:0;padding:{pad}px;background:#ffffff;overflow:hidden;}}</style>"
                f"</head><body>{svg_str}</body></html>"
            )
            html_file = tmp / f"{name}.html"
            html_file.write_text(html_wrap, encoding="utf-8")
            png_path = FIG_DIR / f"{name}.png"
            cmd = [
                browser,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--hide-scrollbars",
                "--force-device-scale-factor=3",
                f"--window-size={win_w},{win_h}",
                f"--screenshot={str(png_path)}",
                html_file.as_uri(),
            ]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            if res.returncode != 0 or not png_path.exists():
                raise RuntimeError(f"PNG export failed for {name}: {res.stderr}")
            print(f"[OK] Exported {svg_path.name} & {png_path.name} ({png_path.stat().st_size:,} B)")


def build_pdf() -> None:
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    browser = find_browser()
    export_standalone_figures(browser)

    with tempfile.TemporaryDirectory(prefix="radinet_cmp_pdf_") as tmpdir:
        html_path = Path(tmpdir) / "comparison_report.html"
        html_path.write_text(build_html(), encoding="utf-8")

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
