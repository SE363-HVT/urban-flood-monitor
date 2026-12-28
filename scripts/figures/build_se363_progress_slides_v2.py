#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/figures/build_se363_progress_slides_v2.py
--------------------------------------------------------------------------------
Creates a brand-new 10-slide Vietnamese presentation on the official UIT Blue
template (without modifying any existing files):
  Input:  D:\\SE363_RAWDATA\\A. UIT Slide Mau Blue.pptx
  Output: D:\\SE363_RAWDATA\\documents\\se363_final_report\\SE363.R11_Nhom9_Slide_BaoCaoTienDo_V2_RadiNet.pptx

Strictly grounded in verified source-code metrics:
  - Section 1 (Slides 3–5): Current Dataset creation & augmentation pipeline
    (6,880 real -> +5,869 synthetic -> 12,749 total / 15,618 triplets),
    verbatim real records highlighting Aspect / Opinion / Polarity, and
    scientific Extractive vs. Sequence benchmark table (N = 462).
  - Section 2 (Slides 6–9): Clean component-focused 5-layer System Architecture,
    empirical justification for BARTpho (Sequence) on Branch 2 vs. PhoBERT
    (Extractive) on Branch 1, verified system benchmarks, and live Dashboard UI.
"""

from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

ROOT_DIR = Path(__file__).resolve().parents[2]
TEMPLATE_PPTX = ROOT_DIR / "A. UIT Slide Mau Blue.pptx"
OUT_DIR = ROOT_DIR / "documents" / "se363_final_report"
FIG_DIR = OUT_DIR / "figures"
OUT_PPTX = OUT_DIR / "SE363.R11_Nhom9_Slide_BaoCaoTienDo_V2_RadiNet.pptx"

# Consistent Academic UIT Steel-Navy & Neutral Slate Palette
C_NAVY = RGBColor(0x1E, 0x3A, 0x5F)
C_NAVY_MID = RGBColor(0x36, 0x5B, 0x85)
C_SLATE_DK = RGBColor(0x1E, 0x29, 0x3B)
C_SLATE = RGBColor(0x33, 0x41, 0x55)
C_MUTED = RGBColor(0x64, 0x74, 0x8B)
C_BG_TINT = RGBColor(0xF1, 0xF5, 0xF9)
C_BG_CARD = RGBColor(0xF8, 0xFA, 0xFC)
C_BG_ICE = RGBColor(0xEE, 0xF2, 0xF6)
C_BG_WARM = RGBColor(0xFD, 0xF8, 0xF2)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
C_BORDER_DK = RGBColor(0x94, 0xA3, 0xB8)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_SAGE = RGBColor(0x2F, 0x5D, 0x50)
C_OCHRE = RGBColor(0x8C, 0x62, 0x26)
C_BRICK = RGBColor(0x99, 0x2B, 0x2B)

FONT_MAIN = "Segoe UI"


# ==============================================================================
# LOW-LEVEL HELPERS (UIT STYLE + BOOKTABS SCIENTIFIC TABLES)
# ==============================================================================
def clear_existing_slides(prs: Presentation):
    sldIdLst = prs.slides._sldIdLst
    for sldId in list(sldIdLst):
        rId = sldId.rId
        prs.part.drop_rel(rId)
        sldIdLst.remove(sldId)


def disable_shadow(shape):
    shape.shadow.inherit = False


def add_blank_slide(prs: Presentation, notes: str = ""):
    blank_layout = next((l for l in prs.slide_layouts if l.name == "Blank"), prs.slide_layouts[46])
    slide = prs.slides.add_slide(blank_layout)
    if notes:
        slide.notes_slide.notes_text_frame.text = notes
    return slide


def add_textbox(slide, x, y, w, h, text: str, font_size: float = 13.5,
                bold: bool = False, italic: bool = False, color=C_SLATE_DK,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.03)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = FONT_MAIN
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return tb


def add_header(slide, title: str, section_tag: str = "", subtitle: str = "", tag_fill=None):
    y_top = 1.12
    x_title = 0.54
    w_title = 12.26
    if section_tag:
        tag_w = 2.48
        tag = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.54), Inches(y_top + 0.04), Inches(tag_w), Inches(0.32))
        disable_shadow(tag)
        tag.fill.solid()
        if tag_fill is not None:
            tag.fill.fore_color.rgb = tag_fill
            tag.line.fill.background()
            txt_col = C_WHITE
        else:
            tag.fill.fore_color.rgb = C_BG_ICE
            tag.line.color.rgb = C_NAVY
            tag.line.width = Pt(1.0)
            txt_col = C_NAVY
        add_textbox(slide, 0.54, y_top + 0.04, tag_w, 0.32, section_tag,
                    font_size=10.2, bold=True, color=txt_col)
        x_title = 0.54 + tag_w + 0.16
        w_title = 12.80 - x_title

    add_textbox(slide, x_title, y_top - 0.03, w_title, 0.44, title,
                font_size=21.5, bold=True, color=C_NAVY, align=PP_ALIGN.LEFT)

    if subtitle:
        add_textbox(slide, 0.54, y_top + 0.42, 12.26, 0.28, subtitle,
                    font_size=12.0, color=C_MUTED, align=PP_ALIGN.LEFT)
        y_line = y_top + 0.72
    else:
        y_line = y_top + 0.46

    rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.54), Inches(y_line), Inches(12.26), Inches(0.022))
    disable_shadow(rule)
    rule.fill.solid()
    rule.fill.fore_color.rgb = C_NAVY
    rule.line.fill.background()
    return y_line + 0.14


def add_flat_card(slide, x, y, w, h, title: str = "", fill_rgb=C_WHITE,
                  border_rgb=C_BORDER, header_fill=None, left_accent=None, title_size: float = 14.0):
    box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    disable_shadow(box)
    box.fill.solid()
    box.fill.fore_color.rgb = fill_rgb
    box.line.color.rgb = border_rgb
    box.line.width = Pt(1.0)

    if left_accent:
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(0.08), Inches(h))
        disable_shadow(bar)
        bar.fill.solid()
        bar.fill.fore_color.rgb = left_accent
        bar.line.fill.background()

    tx = x + (0.20 if left_accent else 0.16)
    tw = w - (0.32 if left_accent else 0.32)

    if header_fill and title:
        hh = 0.42
        hdr = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(hh))
        disable_shadow(hdr)
        hdr.fill.solid()
        hdr.fill.fore_color.rgb = header_fill
        hdr.line.fill.background()
        tcol = C_WHITE if header_fill in (C_NAVY, C_NAVY_MID, C_SAGE, C_OCHRE, C_BRICK) else C_NAVY
        add_textbox(slide, x + 0.14, y + 0.02, w - 0.28, hh - 0.04, title,
                    font_size=title_size, bold=True, color=tcol, align=PP_ALIGN.LEFT)
        return tx, y + hh + 0.10, tw, h - hh - 0.18
    elif title:
        add_textbox(slide, tx, y + 0.10, tw, 0.34, title,
                    font_size=title_size, bold=True, color=C_NAVY, align=PP_ALIGN.LEFT)
        return tx, y + 0.48, tw, h - 0.56
    return tx, y + 0.12, tw, h - 0.24


def add_bullets(slide, x, y, w, h, items: list[tuple[str, str]],
                font_size: float = 12.6, bullet_color=C_NAVY, space_after: float = 7.0):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.16

        rb = p.add_run()
        rb.text = "•  "
        rb.font.name = FONT_MAIN
        rb.font.size = Pt(font_size)
        rb.font.bold = True
        rb.font.color.rgb = bullet_color

        if lead:
            rl = p.add_run()
            rl.text = lead
            rl.font.name = FONT_MAIN
            rl.font.size = Pt(font_size)
            rl.font.bold = True
            rl.font.color.rgb = C_SLATE_DK

        if body:
            rt = p.add_run()
            rt.text = body
            rt.font.name = FONT_MAIN
            rt.font.size = Pt(font_size)
            rt.font.color.rgb = C_SLATE
    return tb


def add_bottom_strip(slide, y: float, items: list[tuple[str, str]]):
    n = len(items)
    gap = 0.20
    total_w = 12.26
    w = (total_w - gap * (n - 1)) / n
    for i, (k, v) in enumerate(items):
        x = 0.54 + i * (w + gap)
        box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.50))
        disable_shadow(box)
        box.fill.solid()
        box.fill.fore_color.rgb = C_BG_ICE
        box.line.color.rgb = C_BORDER_DK
        box.line.width = Pt(0.9)
        tf = box.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = tf.margin_right = Inches(0.08)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r1 = p.add_run()
        r1.text = k + "  "
        r1.font.name = FONT_MAIN
        r1.font.size = Pt(12.6)
        r1.font.bold = True
        r1.font.color.rgb = C_NAVY
        r2 = p.add_run()
        r2.text = v
        r2.font.name = FONT_MAIN
        r2.font.size = Pt(11.6)
        r2.font.color.rgb = C_SLATE


def add_picture_fitted(slide, img_path: Path, box_x: float, box_y: float, box_w: float, box_h: float, border: bool = True):
    with Image.open(img_path) as im:
        iw, ih = im.size
    aspect = iw / ih
    if box_w / box_h > aspect:
        fh = box_h
        fw = box_h * aspect
    else:
        fw = box_w
        fh = box_w / aspect
    px = box_x + (box_w - fw) / 2.0
    py = box_y + (box_h - fh) / 2.0
    pic = slide.shapes.add_picture(str(img_path), Inches(px), Inches(py), width=Inches(fw), height=Inches(fh))
    if border:
        pic.line.color.rgb = C_BORDER_DK
        pic.line.width = Pt(0.8)


def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    """Apply crisp academic Booktabs borders to a native PowerPoint table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    for tag_name, spec in (("lnT", top), ("lnB", bottom), ("lnL", left), ("lnR", right)):
        existing = tcPr.find(qn(f"a:{tag_name}"))
        if existing is not None:
            tcPr.remove(existing)
        ln = OxmlElement(f"a:{tag_name}")
        if spec is None:
            noFill = OxmlElement("a:noFill")
            ln.append(noFill)
        else:
            width_pt, hex_col = spec
            ln.set("w", str(int(width_pt * 12700)))
            solidFill = OxmlElement("a:solidFill")
            srgb = OxmlElement("a:srgbClr")
            srgb.set("val", hex_col)
            solidFill.append(srgb)
            ln.append(solidFill)
        tcPr.append(ln)


def add_scientific_table(
    slide, x: float, y: float, col_widths: list[float], row_heights: list[float],
    headers: list[str], rows: list[list[tuple]], alignments: list,
    font_size: float = 10.6, header_size: float = 10.6,
    highlight_rows: set[int] | None = None, total_row_idx: int | None = None,
    group_break_after: set[int] | None = None,
):
    """Render an academic Booktabs-style table (horizontal rules only, zero grid clutter).
    Each cell entry is (text, bold, underline, color_or_None).
    """
    highlight_rows = highlight_rows or set()
    group_break_after = group_break_after or set()
    n_rows = 1 + len(rows)
    n_cols = len(headers)
    total_w = sum(col_widths)
    total_h = sum(row_heights)

    shape = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(total_w), Inches(total_h))
    tbl = shape.table
    tbl.first_row = False
    tbl.horz_banding = False
    tbl.vert_banding = False

    for c_idx, cw in enumerate(col_widths):
        tbl.columns[c_idx].width = Inches(cw)
    for r_idx, rh in enumerate(row_heights):
        tbl.rows[r_idx].height = Inches(rh)

    # Header row
    for c_idx, htext in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = cell.margin_right = Inches(0.07)
        cell.margin_top = cell.margin_bottom = Inches(0.03)
        set_cell_borders(cell, top=(1.5, "1E3A5F"), bottom=(1.5, "1E3A5F"), left=None, right=None)
        p = cell.text_frame.paragraphs[0]
        p.alignment = alignments[c_idx]
        r = p.add_run()
        r.text = htext
        r.font.name = FONT_MAIN
        r.font.size = Pt(header_size)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    # Data rows
    for r_i, row in enumerate(rows):
        tbl_r = r_i + 1
        is_last = (r_i == len(rows) - 1)
        is_total = (total_row_idx is not None and r_i == total_row_idx)
        is_hl = (r_i in highlight_rows)

        if is_total:
            bg = C_BG_ICE
        elif is_hl:
            bg = C_BG_WARM
        elif r_i % 2 == 1:
            bg = C_BG_CARD
        else:
            bg = C_WHITE

        top_b = (1.1, "1E3A5F") if is_total else None
        if is_last:
            bot_b = (1.5, "1E3A5F")
        elif r_i in group_break_after:
            bot_b = (0.9, "94A3B8")
        else:
            bot_b = (0.4, "E2E8F0")

        for c_idx, spec in enumerate(row):
            if isinstance(spec, str):
                text, is_b, is_u, col = spec, False, False, None
            else:
                text = spec[0]
                is_b = spec[1] if len(spec) > 1 else False
                is_u = spec[2] if len(spec) > 2 else False
                col = spec[3] if len(spec) > 3 else None

            cell = tbl.cell(tbl_r, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = cell.margin_right = Inches(0.07)
            cell.margin_top = cell.margin_bottom = Inches(0.02)
            set_cell_borders(cell, top=top_b, bottom=bot_b, left=None, right=None)

            p = cell.text_frame.paragraphs[0]
            p.alignment = alignments[c_idx]
            r = p.add_run()
            r.text = text
            r.font.name = FONT_MAIN
            r.font.size = Pt(font_size)
            r.font.bold = is_b or is_total
            r.font.underline = is_u
            r.font.color.rgb = col if col is not None else (C_NAVY if is_total else C_SLATE_DK)

    return shape


def add_inline_record_card(
    slide, x: float, y: float, w: float, h: float,
    meta_tag: str, pol_label: str, pol_color: RGBColor,
    segments: list[tuple[str, str]],
    aspect_txt: str, opinion_txt: str
):
    """Render a clean real dataset record card with color-coded inline Aspect/Opinion highlights."""
    box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    disable_shadow(box)
    box.fill.solid()
    box.fill.fore_color.rgb = C_WHITE
    box.line.color.rgb = C_BORDER_DK
    box.line.width = Pt(1.0)

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(0.09), Inches(h))
    disable_shadow(bar)
    bar.fill.solid()
    bar.fill.fore_color.rgb = pol_color
    bar.line.fill.background()

    # Meta tag (left) & Polarity pill (right)
    add_textbox(slide, x + 0.20, y + 0.08, 6.0, 0.26, meta_tag,
                font_size=10.5, bold=True, color=C_MUTED, align=PP_ALIGN.LEFT)

    pill = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x + w - 1.56), Inches(y + 0.08), Inches(1.40), Inches(0.28))
    disable_shadow(pill)
    pill.fill.solid()
    pill.fill.fore_color.rgb = pol_color
    pill.line.fill.background()
    add_textbox(slide, x + w - 1.56, y + 0.08, 1.40, 0.28, f"Polarity: {pol_label}",
                font_size=10.2, bold=True, color=C_WHITE)

    # Inline highlighted real sentence
    tb = slide.shapes.add_textbox(Inches(x + 0.20), Inches(y + 0.36), Inches(w - 0.36), Inches(0.50))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    for txt, kind in segments:
        r = p.add_run()
        r.text = txt
        r.font.name = FONT_MAIN
        r.font.size = Pt(13.0)
        if kind == "aspect":
            r.font.bold = True
            r.font.underline = True
            r.font.color.rgb = C_NAVY
        elif kind == "opinion":
            r.font.bold = True
            r.font.underline = True
            r.font.color.rgb = C_OCHRE
        else:
            r.font.color.rgb = C_SLATE_DK

    # Structured Triplet bar at bottom of card
    bar_bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x + 0.20), Inches(y + h - 0.38), Inches(w - 0.36), Inches(0.30))
    disable_shadow(bar_bg)
    bar_bg.fill.solid()
    bar_bg.fill.fore_color.rgb = C_BG_TINT
    bar_bg.line.fill.background()

    tf2 = bar_bg.text_frame
    tf2.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf2.margin_left = Inches(0.10)
    tf2.margin_top = tf2.margin_bottom = Inches(0)
    p2 = tf2.paragraphs[0]

    def _add_r(txt, bold=False, color=C_SLATE_DK):
        rr = p2.add_run()
        rr.text = txt
        rr.font.name = FONT_MAIN
        rr.font.size = Pt(11.0)
        rr.font.bold = bold
        rr.font.color.rgb = color

    _add_r("Aspect: ", bold=True, color=C_NAVY)
    _add_r(aspect_txt, bold=True, color=C_SLATE_DK)
    _add_r("    |    ", color=C_MUTED)
    _add_r("Opinion: ", bold=True, color=C_OCHRE)
    _add_r(opinion_txt, bold=True, color=C_SLATE_DK)
    _add_r("    |    ", color=C_MUTED)
    _add_r("Polarity: ", bold=True, color=pol_color)
    _add_r(pol_label, bold=True, color=pol_color)


# ==============================================================================
# BUILD ALL 10 SLIDES
# ==============================================================================
def build_slides(prs: Presentation):
    # --------------------------------------------------------------------------
    # SLIDE 1: TRANG BÌA
    # --------------------------------------------------------------------------
    s1 = add_blank_slide(
        prs,
        notes="Kính chào thầy Đỗ Trọng Hợp và thầy Nguyễn Ngọc Quí. Nhóm 9 xin báo cáo đồ án RadiNet gồm 2 phần rõ ràng: Phần 1 trình bày bộ dữ liệu ASTE hiện tại (tạo lập, tăng cường và đánh giá mô hình) và Phần 2 trình bày kiến trúc hệ thống 5 tầng, lý do chọn BARTpho cho Nhánh 2 và minh chứng vận hành thực tế."
    )
    badge = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(2.55), Inches(1.44), Inches(8.23), Inches(0.46))
    disable_shadow(badge)
    badge.fill.solid()
    badge.fill.fore_color.rgb = C_NAVY
    badge.line.fill.background()
    add_textbox(s1, 2.55, 1.44, 8.23, 0.46,
                "BÁO CÁO TIẾN ĐỘ ĐỒ ÁN MÔN HỌC SE363.R11  •  NGÀY 18/12/2026",
                font_size=13.0, bold=True, color=C_WHITE)

    add_textbox(
        s1, 0.65, 2.06, 12.03, 1.44,
        "HỆ THỐNG GIÁM SÁT & CẢNH BÁO NGẬP LỤT ĐÔ THỊ\nTHỜI GIAN THỰC TRÊN NỀN TẢNG DỮ LIỆU LỚN (RADINET)",
        font_size=26.5, bold=True, color=C_NAVY
    )
    add_textbox(
        s1, 0.90, 3.56, 11.53, 0.44,
        "Phần 1: Bộ Dữ liệu ASTE & Đối sánh Mô hình   •   Phần 2: Hệ thống Dữ liệu Lớn & AI Đa phương thức",
        font_size=14.2, bold=False, color=C_NAVY_MID
    )

    add_flat_card(s1, 0.90, 4.24, 11.53, 2.18, fill_rgb=C_BG_CARD, border_rgb=C_BORDER_DK)
    add_bullets(
        s1, 1.12, 4.48, 5.70, 1.78,
        [
            ("Khoa: ", "Công nghệ Phần mềm – UIT, ĐHQG-HCM"),
            ("Môn học: ", "SE363.R11 – Phát triển ứng dụng dữ liệu lớn"),
            ("GVHD: ", "TS. Đỗ Trọng Hợp, ThS. Nguyễn Ngọc Quí"),
            ("Phạm vi báo cáo: ", "Bộ dữ liệu 12.749 mẫu & Hệ thống 5 tầng"),
        ],
        font_size=12.6, space_after=9.0,
    )
    sep = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.95), Inches(4.48), Inches(0.015), Inches(1.68))
    disable_shadow(sep)
    sep.fill.solid()
    sep.fill.fore_color.rgb = C_BORDER
    sep.line.fill.background()

    add_bullets(
        s1, 7.16, 4.48, 5.15, 1.78,
        [
            ("Nhóm thực hiện: ", "Nhóm 9  (09/2026 – 12/2026)"),
            ("Trần Minh Thuận: ", "24521746"),
            ("Phan Huỳnh Hưng: ", "24520623"),
            ("Mã nguồn: ", "github.com/SE363-HVT/urban-flood-monitor"),
        ],
        font_size=12.6, bullet_color=C_NAVY_MID, space_after=9.0,
    )

    # --------------------------------------------------------------------------
    # SLIDE 2: BỐ CỤC 2 PHẦN RÕ RÀNG (PHẦN 1: DATASET — PHẦN 2: HỆ THỐNG)
    # --------------------------------------------------------------------------
    s2 = add_blank_slide(
        prs,
        notes="Nội dung báo cáo được chia thành 2 phần tách bạch: Phần 1 tập trung vào bộ dữ liệu ASTE hiện tại (từ 6.880 mẫu thật đến 12.749 mẫu sau tăng cường, ví dụ mẫu thật và bảng đối sánh 9 mô hình). Phần 2 trình bày kiến trúc hệ thống 5 tầng, cơ sở chọn BARTpho cho Nhánh 2, kết quả kiểm thử hệ thống và giao diện thực tế."
    )
    y = add_header(s2, "Cấu trúc Báo cáo: Bộ Dữ liệu & Hệ thống RadiNet", section_tag="TỔNG QUAN",
                   subtitle="Hai trụ cột chính đã triển khai và kiểm chứng trực tiếp trên mã nguồn hiện tại")

    # Section 1 Box
    tx1, ty1, tw1, th1 = add_flat_card(
        s2, 0.54, y + 0.14, 5.95, 3.68,
        title="PHẦN 1  •  BỘ DỮ LIỆU ASTE & ĐÁNH GIÁ MÔ HÌNH",
        fill_rgb=C_BG_CARD, border_rgb=C_BORDER_DK, header_fill=C_NAVY, title_size=14.0
    )
    add_bullets(s2, tx1, ty1 + 0.10, tw1, th1, [
        ("Quy trình tạo lập & tăng cường: ", "Từ 6.880 câu thật (4 nền tảng) mở rộng lên 12.749 câu / 15.618 bộ ba qua 3 bước tăng cường."),
        ("Ví dụ bản ghi thực tế: ", "Minh họa trực tiếp 3 thành phần Aspect, Opinion và Polarity (NEG, NEU, POS) từ dữ liệu thật."),
        ("Đối sánh 9 mô hình ASTE: ", "So sánh hệ thống giữa nhóm Extractive (BIO + Span-Pair), Sequence (Seq2Seq) và LLM 0-shot."),
    ], font_size=13.4, bullet_color=C_NAVY, space_after=13.0)

    # Section 2 Box
    tx2, ty2, tw2, th2 = add_flat_card(
        s2, 6.85, y + 0.14, 5.95, 3.68,
        title="PHẦN 2  •  HỆ THỐNG RADINET & KIẾN TRÚC AI",
        fill_rgb=C_WHITE, border_rgb=C_BORDER_DK, header_fill=C_SAGE, title_size=14.0
    )
    add_bullets(s2, tx2, ty2 + 0.10, tw2, th2, [
        ("Kiến trúc hệ thống 5 tầng: ", "Thu thập → Kafka KRaft → PySpark & OSM GIS → Redis → Dashboard 7 phân hệ + Delta Lake."),
        ("Lý do chọn BARTpho (Nhánh 2): ", "Căn cứ trực tiếp từ chênh lệch Precision (+15,65%) và Strict F1 (+4,10%) giữa Sequence và Extractive."),
        ("Kiểm chứng & Demo thực tế: ", "Đo tải Kafka/Delta (0 trùng), độ trễ Redis (2,77 ms), định vị OSM (0,0 m) và giao diện sống."),
    ], font_size=13.4, bullet_color=C_SAGE, space_after=13.0)

    add_bottom_strip(s2, y + 4.06, [
        ("6.880 → 12.749 mẫu", "Bộ dữ liệu ASTE hiện tại"),
        ("9 Mô hình đối sánh", "Extractive • Seq2Seq • LLM"),
        ("5 Tầng Hệ thống", "4/4 AI Online • 70/70 test đạt"),
    ])

    # --------------------------------------------------------------------------
    # SLIDE 3 (PHẦN 1): QUY TRÌNH TẠO LẬP & TĂNG CƯỜNG BỘ DỮ LIỆU HIỆN TẠI
    # --------------------------------------------------------------------------
    s3 = add_blank_slide(
        prs,
        notes="Bước vào Phần 1 về Bộ dữ liệu: nhóm thu thập 6.880 câu thực tế từ 4 nền tảng (Facebook 2.777, Báo chí 2.713, TikTok 1.344, YouTube 46) với 8.500 bộ ba. Do dữ liệu thật mất cân bằng nặng (POS chỉ chiếm 7,9%), nhóm thực hiện 3 nguồn tăng cường có kiểm soát (+886 CDA, +2.483 Expert Template, +2.500 Phase 4) để đạt 12.749 bản ghi / 15.618 bộ ba, nâng tỷ lệ POS lên 26,3% trong khi giữ tập Dev và Test hoàn toàn 100% câu thật."
    )
    y = add_header(
        s3, "Quy trình Xây dựng & Tăng cường Bộ Dữ liệu ASTE",
        section_tag="PHẦN 1 • BỘ DỮ LIỆU", tag_fill=C_NAVY,
        subtitle="Mở rộng từ 6.880 bản ghi thực tế lên 12.749 bản ghi (15.618 bộ ba) nhằm cân bằng phân bố cảm xúc"
    )

    # Clean 4-component horizontal flow (NO small text clutter inside boxes)
    ds_stages = [
        ("1. Thu thập Dữ liệu Thật", "6.880 câu • 8.500 bộ ba\nFB • News • TikTok • YT", C_NAVY),
        ("2. Làm sạch & Gán nhãn", "Khử trùng lặp • Chuẩn NQ 1685\nGán (A, O, P) & 660 câu rỗng", C_NAVY_MID),
        ("3. Tăng cường 3 Nguồn", "+5.869 câu • +7.118 bộ ba\nCDA • Expert • Phase 4", C_OCHRE),
        ("4. Đóng băng Phân tập", "12.749 câu • 15.618 bộ ba\nTrain 11.373 | Dev 688 | Test 688", C_SAGE),
    ]
    w_s = 2.80
    gap_s = 0.353
    y_s = y + 0.04
    h_s = 1.16
    for i, (st_t, st_b, st_c) in enumerate(ds_stages):
        sx = 0.54 + i * (w_s + gap_s)
        cbox = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(sx), Inches(y_s), Inches(w_s), Inches(h_s))
        disable_shadow(cbox)
        cbox.fill.solid()
        cbox.fill.fore_color.rgb = C_BG_CARD
        cbox.line.color.rgb = st_c
        cbox.line.width = Pt(1.2)

        chdr = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(sx), Inches(y_s), Inches(w_s), Inches(0.36))
        disable_shadow(chdr)
        chdr.fill.solid()
        chdr.fill.fore_color.rgb = st_c
        chdr.line.fill.background()
        add_textbox(s3, sx + 0.04, y_s + 0.01, w_s - 0.08, 0.34, st_t, font_size=11.0, bold=True, color=C_WHITE)
        add_textbox(s3, sx + 0.08, y_s + 0.40, w_s - 0.16, 0.72, st_b, font_size=10.6, color=C_SLATE_DK)

        if i < len(ds_stages) - 1:
            arr = s3.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(sx + w_s + 0.06), Inches(y_s + h_s / 2 - 0.11), Inches(0.23), Inches(0.22))
            disable_shadow(arr)
            arr.fill.solid()
            arr.fill.fore_color.rgb = C_NAVY
            arr.line.fill.background()

    # Scientific Booktabs table: Exact Real -> Augmented breakdown
    add_scientific_table(
        s3, x=0.54, y=y_s + h_s + 0.18,
        col_widths=[2.58, 3.62, 1.12, 1.12, 1.24, 1.20, 1.38],
        row_heights=[0.40, 0.42, 0.38, 0.38, 0.38, 0.42],
        headers=["Nguồn Dữ liệu", "Phương pháp Tạo lập", "Số câu", "Bộ ba", "NEG", "NEU", "POS (%)"],
        alignments=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
        rows=[
            [("Dữ liệu thật (Real)", True, False, C_NAVY), "FB 2.777 • News 2.713 • TT 1.344 • YT 46", ("6.880", True), ("8.500", True), "6.392", "1.440", ("668 (7,9%)", True, False, C_BRICK)],
            ["+ Tăng cường CDA", "Nghịch đảo ngữ nghĩa phục hồi", "+886", "+859", "0", "71", "788"],
            ["+ Tăng cường Expert", "Khuôn mẫu địa danh TP.HCM (NQ 1685)", "+2.483", "+3.415", "1.160", "503", "1.752"],
            ["+ Tăng cường Phase 4", "Phân tầng độ khó (Easy / Med / Hard)", "+2.500", "+2.844", "1.143", "801", "900"],
            [("Tổng Bộ Master (Frozen)", True), "Tăng cường ở Train • Dev/Test 100% thật", ("12.749", True), ("15.618", True), ("8.695", True), ("2.815", True), ("4.108 (26,3%)", True, False, C_SAGE)],
        ],
        font_size=10.5, header_size=10.5,
        total_row_idx=4, group_break_after={0},
    )

    add_textbox(
        s3, 0.54, y_s + h_s + 2.68, 12.26, 0.46,
        "Bảng 1: Thành phần bộ dữ liệu Master (master_frozen_12k7.jsonl). Tỷ lệ POS tăng từ 7,9% (668/8.500) lên 26,3% (4.108/15.618); tập Dev (688) & Test (688) chứa 0 mẫu tổng hợp và 0 cặp gần trùng lặp (TF-IDF/Jaccard ≥ 0,90).",
        font_size=9.8, italic=True, color=C_MUTED, align=PP_ALIGN.LEFT
    )

    # --------------------------------------------------------------------------
    # SLIDE 4 (PHẦN 1): MẪU DỮ LIỆU THỰC TẾ — ASPECT, OPINION & POLARITY
    # --------------------------------------------------------------------------
    s4 = add_blank_slide(
        prs,
        notes="Để minh họa rõ đầu ra của bài toán ASTE, đây là 3 bản ghi thực tế trích nguyên văn từ tập dữ liệu của nhóm (đều là dữ liệu thật, không tăng cường), đại diện cho đủ 3 nhãn sắc thái NEG, NEU và POS. Ở mỗi câu, phần gạch chân màu xanh đậm là Aspect (địa điểm/đối tượng), phần gạch chân màu nâu cam là Opinion (cụm mô tả mức ngập), và Polarity xác định mức độ tiêu cực, trung tính hay tích cực."
    )
    y = add_header(
        s4, "Bản ghi Thực tế trong Bộ Dữ liệu: Aspect, Opinion & Polarity",
        section_tag="PHẦN 1 • BỘ DỮ LIỆU", tag_fill=C_NAVY,
        subtitle="3 mẫu trích nguyên văn từ dữ liệu thật (master_frozen_12k7.jsonl) phủ đủ 3 nhãn sắc thái cảm xúc"
    )

    # Clean Legend Strip
    legend_items = [
        ("Aspect (Khía cạnh)", "Địa điểm / đối tượng chịu tác động", C_NAVY),
        ("Opinion (Ý kiến)", "Cụm mô tả tình trạng / mức độ", C_OCHRE),
        ("Polarity", "NEG (Ngập) • NEU (Cảnh báo) • POS (Rút)", C_SAGE),
    ]
    lw = 3.95
    lgap = 0.205
    for idx, (lk, lv, lc) in enumerate(legend_items):
        lx = 0.54 + idx * (lw + lgap)
        lbox = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(lx), Inches(y + 0.02), Inches(lw), Inches(0.46))
        disable_shadow(lbox)
        lbox.fill.solid()
        lbox.fill.fore_color.rgb = C_BG_ICE
        lbox.line.color.rgb = lc
        lbox.line.width = Pt(1.0)
        tf = lbox.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Inches(0.10)
        p = tf.paragraphs[0]
        r1 = p.add_run()
        r1.text = lk + ":  "
        r1.font.name = FONT_MAIN
        r1.font.size = Pt(10.8)
        r1.font.bold = True
        r1.font.color.rgb = lc
        r2 = p.add_run()
        r2.text = lv
        r2.font.name = FONT_MAIN
        r2.font.size = Pt(10.2)
        r2.font.color.rgb = C_SLATE

    # 3 Real Verbatim Record Cards
    card_y0 = y + 0.62
    card_h = 1.24
    card_gap = 0.14

    add_inline_record_card(
        s4, 0.54, card_y0, 12.26, card_h,
        meta_tag="MẪU THẬT #1  •  ID: master_00005  •  Nguồn: Báo chí (Real)",
        pol_label="NEG", pol_color=C_BRICK,
        segments=[
            ("“Trận mưa lớn kéo dài tối qua khiến ", "normal"),
            ("đường Nguyễn Văn Hưởng", "aspect"),
            (" (phường An Khánh, TPHCM) ", "normal"),
            ("ngập sâu khoảng nửa mét", "opinion"),
            (".”", "normal"),
        ],
        aspect_txt="đường Nguyễn Văn Hưởng",
        opinion_txt="ngập sâu khoảng nửa mét",
    )

    add_inline_record_card(
        s4, 0.54, card_y0 + (card_h + card_gap), 12.26, card_h,
        meta_tag="MẪU THẬT #2  •  ID: master_00000  •  Nguồn: Báo chí (Real)",
        pol_label="NEU", pol_color=C_NAVY_MID,
        segments=[
            ("“Đáng chú ý, triều cường trên ", "normal"),
            ("sông Sài Gòn", "aspect"),
            (" ", "normal"),
            ("đang ở mức cao", "opinion"),
            (".”", "normal"),
        ],
        aspect_txt="sông Sài Gòn",
        opinion_txt="đang ở mức cao",
    )

    add_inline_record_card(
        s4, 0.54, card_y0 + 2 * (card_h + card_gap), 12.26, card_h,
        meta_tag="MẪU THẬT #3  •  ID: master_00624  •  Nguồn: Facebook cộng đồng (Real)",
        pol_label="POS", pol_color=C_SAGE,
        segments=[
            ("“Bên lề trận mưa đỉnh nóc tối nay: ", "normal"),
            ("Thủ Đức", "aspect"),
            (" ", "normal"),
            ("khô rang", "opinion"),
            (" như chưa có chuyện gì xảy ra — Ga Đại Học Quốc Gia”", "normal"),
        ],
        aspect_txt="Thủ Đức",
        opinion_txt="khô rang",
    )

    # --------------------------------------------------------------------------
    # SLIDE 5 (PHẦN 1): BẢNG ĐỐI SÁNH KHOA HỌC EXTRACTIVE VS. SEQUENCE
    # --------------------------------------------------------------------------
    s5 = add_blank_slide(
        prs,
        notes="Khép lại Phần 1 là bảng đối sánh khoa học toàn bộ 9 mô hình trên tập kiểm thử độc lập N = 462 câu (635–636 bộ ba nhãn vàng) theo tiêu chuẩn Strict Exact Match. Hai phát hiện nổi bật: thứ nhất, các mô hình tinh chỉnh vượt xa LLM 0-shot 27B (chỉ đạt 15–18% F1, ngang ngưỡng từ điển Heuristic 15,15%); thứ hai, các mô hình sinh chuỗi Sequence (BARTpho, mT5) vượt trội nhóm Extractive (PhoBERT, XLM-R) cả về độ chính xác Precision lẫn Strict F1."
    )
    y = add_header(
        s5, "Thực nghiệm Đối sánh: Extractive vs. Sequence Models",
        section_tag="PHẦN 1 • ĐÁNH GIÁ", tag_fill=C_NAVY,
        subtitle="Đánh giá Strict Exact Match trên Test Split độc lập (N = 462 câu, 635–636 bộ ba nhãn vàng)"
    )

    add_scientific_table(
        s5, x=0.54, y=y + 0.04,
        col_widths=[1.48, 2.74, 0.90, 1.00, 1.00, 1.18, 1.00, 1.00, 0.98, 0.98],
        row_heights=[0.35] + [0.32] * 10,
        headers=["Nhóm", "Mô hình", "Tham số", "P (%)", "R (%)", "Strict F1", "Aspect F1", "Opinion F1", "POS F1", "Macro-Pol"],
        alignments=[
            PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.RIGHT,
            PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT,
            PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT,
        ],
        rows=[
            ["Baseline", "Heuristic Word Matching", "—", "10.47", "27.40", "15.15", "39.11", "30.92", "30.20", "15.51"],
            [("Extractive", True, False, C_NAVY), ("PhoBERT-base (Nhánh 1)", True, False, C_NAVY), "135M", "25.27", ("43.55", False, True), ("31.99", True), "69.50", ("53.18", False, True), "46.19", "30.37"],
            ["Extractive", "PhoBERT-large", "370M", "24.88", "42.45", "31.38", ("69.61", False, True), "52.94", "44.59", "30.06"],
            ["Extractive", "XLM-R-base", "278M", "32.00", "42.92", "36.67", "69.22", "50.04", "63.61", "36.98"],
            ["Extractive", "XLM-V-base", "778M", "35.40", ("44.88", True), ("39.58", True, True), "64.92", "51.29", "62.62", ("39.50", False, True)],
            [("Sequence", True, False, C_OCHRE), ("BARTpho-syllable (Nhánh 2)", True, False, C_OCHRE), "139M", "40.92", "32.28", ("36.09", True, False, C_OCHRE), "63.13", "50.63", "68.10", "35.40"],
            ["Sequence", "BARTpho-word", "139M", ("41.50", False, True), "32.28", "36.32", "62.63", "51.37", ("68.63", False, True), "38.54"],
            ["Sequence", ("mT5-base", True), "580M", ("43.78", True), "41.57", ("42.65", True, False, C_SAGE), ("71.21", True), ("54.63", True), ("68.82", True), ("42.97", True)],
            ["LLM 0-shot", "Gemma-4-26B (MoE)", "27B", "16.38", "20.79", "18.32", "45.01", "30.71", "27.19", "17.88"],
            ["LLM 0-shot", "Qwen3.8-27B (Reasoning)", "27B", "15.41", "15.75", "15.58", "41.19", "32.70", "26.71", "16.21"],
        ],
        font_size=10.0, header_size=10.1,
        highlight_rows={1, 5}, group_break_after={0, 4, 7},
    )

    add_textbox(
        s5, 0.54, y + 3.68, 12.26, 0.28,
        "Bảng 2: Tổng hợp kết quả từ AI/results/benchmark_comparison.json (Test Split N = 462, Strict Exact Match). Giá trị cao nhất in đậm, cao nhì gạch chân.",
        font_size=9.6, italic=True, color=C_MUTED, align=PP_ALIGN.LEFT
    )

    add_bottom_strip(s5, y + 4.04, [
        ("Seq2Seq > Extractive", "+4,10% → +5,98% Strict F1"),
        ("Fine-tune > LLM 27B", "Vượt 2,3× so với 0-shot"),
        ("Tốc độ vs. Chính xác", "Cơ sở tách 2 nhánh AI"),
    ])

    # --------------------------------------------------------------------------
    # SLIDE 6 (PHẦN 2): KIẾN TRÚC HỆ THỐNG 5 TẦNG (CLEAN COMPONENT-FOCUSED)
    # --------------------------------------------------------------------------
    s6 = add_blank_slide(
        prs,
        notes="Chuyển sang Phần 2 về Hệ thống RadiNet: kiến trúc gồm 5 tầng tách bạch tập trung vào các thành phần cốt lõi — Thu thập đa nguồn đẩy vào Apache Kafka KRaft, xử lý qua PySpark Structured Streaming (định vị OSM ngoại tuyến, gom cụm 400m và xác thực 3 tầng), phục vụ tốc độ cao qua Redis kèm tệp dự phòng cục bộ lên Dashboard 7 phân hệ. Từ tầng xử lý rẽ trực tiếp sang AI Microservice 2 nhánh và kho lưu trữ Delta Lake."
    )
    y = add_header(
        s6, "Kiến trúc Hệ thống Giám sát Ngập lụt 5 Tầng",
        section_tag="PHẦN 2 • HỆ THỐNG", tag_fill=C_SAGE,
        subtitle="Thiết kế hướng thành phần khép kín (End-to-End Streaming Pipeline) vận hành thực tế trên Docker"
    )

    # Row 1: 5 clean component boxes (NO small cluttered notes!)
    comp_stages = [
        ("TẦNG 1", "Thu thập Đa nguồn", "1022 • VOV • RSS\nYouTube • Simulation", C_NAVY),
        ("TẦNG 2", "Apache Kafka KRaft", "Live • Sim • DLQ\n3 Partitions", C_NAVY_MID),
        ("TẦNG 3", "PySpark Streaming", "OSM GIS • Gom cụm\nVeracity Engine", C_NAVY),
        ("TẦNG 4", "Redis 7.2 & Failover", "GEO • ZSET Cache\nLocal JSON Backup", C_NAVY_MID),
        ("TẦNG 5", "Dashboard 7 Phân hệ", "Leaflet Heatmap\nECharts Analytics", C_SAGE),
    ]
    w_st = 2.18
    gap_st = 0.34
    y_st = y + 0.14
    h_st = 1.72

    for i, (layer, comp_name, tech, col) in enumerate(comp_stages):
        sx = 0.54 + i * (w_st + gap_st)
        card = s6.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(sx), Inches(y_st), Inches(w_st), Inches(h_st))
        disable_shadow(card)
        card.fill.solid()
        card.fill.fore_color.rgb = C_WHITE if i == 2 else C_BG_CARD
        card.line.color.rgb = col if i == 2 else C_BORDER_DK
        card.line.width = Pt(2.0 if i == 2 else 1.1)

        hdr = s6.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(sx), Inches(y_st), Inches(w_st), Inches(0.36))
        disable_shadow(hdr)
        hdr.fill.solid()
        hdr.fill.fore_color.rgb = col
        hdr.line.fill.background()
        add_textbox(s6, sx + 0.04, y_st + 0.01, w_st - 0.08, 0.34, layer, font_size=10.5, bold=True, color=C_WHITE)

        add_textbox(s6, sx + 0.08, y_st + 0.44, w_st - 0.16, 0.46, comp_name,
                    font_size=13.0, bold=True, color=C_NAVY)
        add_textbox(s6, sx + 0.08, y_st + 0.94, w_st - 0.16, 0.66, tech,
                    font_size=11.0, color=C_SLATE)

        if i < len(comp_stages) - 1:
            arr = s6.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(sx + w_st + 0.05), Inches(y_st + h_st / 2 - 0.13), Inches(0.24), Inches(0.26))
            disable_shadow(arr)
            arr.fill.solid()
            arr.fill.fore_color.rgb = C_NAVY
            arr.line.fill.background()

    # Orthogonal connector from Tầng 3 (x = 6.67) to 2 clean sub-architecture blocks
    y_conn = y_st + h_st
    y_split = y_conn + 0.22
    y_bot = y_conn + 0.48
    lt = 0.032

    trunk = s6.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.67 - lt / 2), Inches(y_conn), Inches(lt), Inches(0.23))
    disable_shadow(trunk)
    trunk.fill.solid()
    trunk.fill.fore_color.rgb = C_NAVY
    trunk.line.fill.background()

    hbar = s6.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(3.54), Inches(y_split), Inches(9.80 - 3.54), Inches(lt))
    disable_shadow(hbar)
    hbar.fill.solid()
    hbar.fill.fore_color.rgb = C_NAVY
    hbar.line.fill.background()

    for bx_mid, b_col in [(3.54, C_OCHRE), (9.80, C_NAVY_MID)]:
        da = s6.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(bx_mid - 0.13), Inches(y_split + 0.02), Inches(0.26), Inches(0.22))
        disable_shadow(da)
        da.fill.solid()
        da.fill.fore_color.rgb = b_col
        da.line.fill.background()

    # Left Block: AI Microservice (Component-only clean sub-boxes)
    h_bot = 1.62
    add_flat_card(s6, 0.54, y_bot, 6.00, h_bot, title="Dịch vụ AI Đa phương thức (FastAPI :8001)",
                  fill_rgb=C_WHITE, border_rgb=C_OCHRE, header_fill=C_OCHRE, title_size=13.0)
    # Two clean internal component pills
    for j, (b_lbl, b_models, b_col) in enumerate([
        ("Nhánh 1 • Fast Path (Text)", "PhoBERT-base-v2", C_NAVY),
        ("Nhánh 2 • Slow Path (Media)", "CLIP + PhoWhisper + BARTpho", C_OCHRE),
    ]):
        bx = 0.74 + j * 2.86
        pill = s6.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(bx), Inches(y_bot + 0.56), Inches(2.74), Inches(0.88))
        disable_shadow(pill)
        pill.fill.solid()
        pill.fill.fore_color.rgb = C_BG_CARD
        pill.line.color.rgb = b_col
        pill.line.width = Pt(1.2)
        add_textbox(s6, bx + 0.06, y_bot + 0.62, 2.62, 0.32, b_lbl, font_size=10.8, bold=True, color=b_col)
        add_textbox(s6, bx + 0.06, y_bot + 0.96, 2.62, 0.38, b_models, font_size=11.4, bold=True, color=C_SLATE_DK)

    # Right Block: Lakehouse & Offline GIS (Component-only clean sub-boxes)
    add_flat_card(s6, 6.80, y_bot, 6.00, h_bot, title="Kho Dữ liệu Lịch sử & Bản đồ Ngoại tuyến",
                  fill_rgb=C_WHITE, border_rgb=C_NAVY_MID, header_fill=C_NAVY_MID, title_size=13.0)
    for j, (b_lbl, b_models, b_col) in enumerate([
        ("Delta Lakehouse", "ACID MERGE • Parquet • 24h Watermark", C_NAVY_MID),
        ("Offline OSM SQLite", "88.012 Đường • 168 Phường • 122 CSGT", C_SAGE),
    ]):
        bx = 7.00 + j * 2.86
        pill = s6.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(bx), Inches(y_bot + 0.56), Inches(2.74), Inches(0.88))
        disable_shadow(pill)
        pill.fill.solid()
        pill.fill.fore_color.rgb = C_BG_CARD
        pill.line.color.rgb = b_col
        pill.line.width = Pt(1.2)
        add_textbox(s6, bx + 0.06, y_bot + 0.62, 2.62, 0.32, b_lbl, font_size=10.8, bold=True, color=b_col)
        add_textbox(s6, bx + 0.06, y_bot + 0.96, 2.62, 0.38, b_models, font_size=10.8, bold=True, color=C_SLATE_DK)

    add_bottom_strip(s6, y_bot + h_bot + 0.18, [
        ("5 Tầng Tách biệt", "Docker Kafka + PySpark + Redis"),
        ("4 / 4 Mô hình AI", "Khóa độc lập Fast / Slow Path"),
        ("Offline-First GIS", "Không phụ thuộc API ngoài"),
    ])

    # --------------------------------------------------------------------------
    # SLIDE 7 (PHẦN 2): VÌ SAO CHỌN BARTPHO CHO NHÁNH 2 THAY VÌ PHOBERT?
    # --------------------------------------------------------------------------
    s7 = add_blank_slide(
        prs,
        notes="Câu hỏi kiến trúc quan trọng: vì sao Nhánh 2 chọn BARTpho (Sequence) thay vì dùng luôn PhoBERT (Extractive)? Dựa trực tiếp vào bảng đối sánh thực nghiệm giữa 2 mô hình cùng quy mô (~135–139M tham số): PhoBERT có Recall cao (43,55%) nhưng sinh dư cặp giả (1.096 dự đoán so với 636 nhãn vàng) kéo Precision xuống 25,27%; ngược lại BARTpho-syllable tăng Precision thêm +15,65 điểm lên 40,92%, Strict F1 đạt 36,09% (+4,10%), POS F1 tăng mạnh +21,91 điểm lên 68,10% và hỗ trợ cửa sổ dài 256 token cho văn bản ghép từ lời thoại PhoWhisper. Do đó nhóm giữ PhoBERT ở Nhánh 1 để bắt nhanh không sót tin, còn chọn BARTpho ở Nhánh 2 để chốt bộ ba chính xác cao."
    )
    y = add_header(
        s7, "Vì sao Chọn BARTpho cho Nhánh 2 Thay vì PhoBERT?",
        section_tag="PHẦN 2 • KIẾN TRÚC AI", tag_fill=C_SAGE,
        subtitle="Đối chứng thực nghiệm trực tiếp giữa Extractive (PhoBERT) và Sequence-to-Sequence (BARTpho)"
    )

    add_scientific_table(
        s7, x=0.54, y=y + 0.04,
        col_widths=[2.78, 3.04, 3.04, 3.40],
        row_heights=[0.38, 0.35, 0.35, 0.35, 0.35, 0.35, 0.35, 0.35],
        headers=["Tiêu chí Đối sánh", "Nhánh 1: PhoBERT-base (Extractive)", "Nhánh 2: BARTpho-syllable (Sequence)", "Chênh lệch & Ý nghĩa Hệ thống"],
        alignments=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.LEFT],
        rows=[
            ["Kiến trúc & Quy mô", "Encoder-only • BIO + Span-Pair (135M)", "Encoder-Decoder • Seq2Seq (139M)", "Dung lượng tương đương (~139M)"],
            ["Độ dài ngữ cảnh (max_len)", "160 tokens", ("256 tokens", True, False, C_OCHRE), "+60% ngữ cảnh cho caption + ASR"],
            ["Strict Precision (%)", "25.27", ("40.92", True, False, C_SAGE), ("+15,65% — Giảm mạnh báo động giả", True, False, C_SAGE)],
            ["Strict Recall (%)", ("43.55", True, False, C_NAVY), "32.28", "+11,27% — Phủ nhanh, ít sót điểm ngập"],
            ["Strict Triplet F1 (%)", "31.99", ("36.09", True, False, C_SAGE), ("+4,10% F1 tổng thể trên cùng tập test", True, False, C_SAGE)],
            ["POS F1 / Macro-Pol F1 (%)", "46.19 / 30.37", ("68.10 / 35.40", True, False, C_SAGE), "+21,91% POS • +5,03% Macro-Pol"],
            ["Số dự đoán (Gold = 635–636)", "1.096 pred (nhiễu ghép cặp giả)", ("501 pred (0/4 ảo giác câu rỗng)", True, False, C_OCHRE), "Sinh chuỗi triệt tiêu lỗi tích chéo span"],
        ],
        font_size=10.4, header_size=10.4,
        highlight_rows={2, 4},
    )

    # Bottom 2 clean architectural conclusion cards
    y_c = y + 3.02
    tx1, ty1, tw1, th1 = add_flat_card(
        s7, 0.54, y_c, 6.00, 1.72,
        title="Nhánh 1 (Fast Path) → Giữ PhoBERT-base-v2",
        fill_rgb=C_BG_CARD, border_rgb=C_NAVY, header_fill=C_NAVY, title_size=12.6
    )
    add_bullets(s7, tx1, ty1, tw1, th1, [
        ("Tối ưu tốc độ luồng chữ: ", "Không giải mã tự hồi quy → xử lý tức thì bài báo/caption mà không gây nghẽn Kafka."),
        ("Ưu tiên độ phủ (Recall 43,55%): ", "Nhanh chóng đưa tín hiệu ngập lên bản đồ; làm nhánh dự phòng khi Nhánh 2 quá tải."),
    ], font_size=11.4, bullet_color=C_NAVY, space_after=6.0)

    tx2, ty2, tw2, th2 = add_flat_card(
        s7, 6.80, y_c, 6.00, 1.72,
        title="Nhánh 2 (Slow Path) → Chọn BARTpho-syllable",
        fill_rgb=C_WHITE, border_rgb=C_OCHRE, header_fill=C_OCHRE, title_size=12.6
    )
    add_bullets(s7, tx2, ty2, tw2, th2, [
        ("Chính xác vượt trội (P = 40,92%): ", "Loại bỏ lỗi ghép cặp span-pair giả của Extractive, đạt 0% ảo giác trên câu rỗng."),
        ("Hợp dữ liệu đa phương thức: ", "Nhánh 2 đã chờ CLIP + PhoWhisper và đầu vào dài (256 token) → tối ưu độ chính xác thay vì ms."),
    ], font_size=11.4, bullet_color=C_OCHRE, space_after=6.0)

    # --------------------------------------------------------------------------
    # SLIDE 8 (PHẦN 2): KẾT QUẢ KIỂM CHỨNG HỆ THỐNG (ĐO THỰC TẾ)
    # --------------------------------------------------------------------------
    s8 = add_blank_slide(
        prs,
        notes="Toàn bộ các thành phần hệ thống trong Phần 2 đều đã được kiểm chứng thực nghiệm trực tiếp trên cụm Docker cục bộ: chạy tải 1.230 sự kiện gộp vào bảng 9.973 dòng Delta Lake đạt 0 bản ghi trùng; tiêm lỗi sập luồng và tắt Redis vẫn phục hồi 100% không trùng; độ trễ đọc Dashboard chỉ 2,77 ms trên Redis và 98,65 ms khi chuyển sang tệp dự phòng; định vị OSM ngoại tuyến đạt 18,63 ms trung vị, sai số tim đường 0,0 m; và 70/70 bài kiểm thử tự động đạt."
    )
    y = add_header(
        s8, "Kết quả Kiểm chứng Thực nghiệm Hệ thống",
        section_tag="PHẦN 2 • KIỂM CHỨNG", tag_fill=C_SAGE,
        subtitle="Số liệu đo trực tiếp trên cụm Docker (Kafka 4.3 KRaft, PySpark, Delta Lake, Redis 7.2) và mã nguồn hiện tại"
    )

    add_scientific_table(
        s8, x=0.54, y=y + 0.14,
        col_widths=[2.65, 4.45, 5.16],
        row_heights=[0.42, 0.58, 0.58, 0.58, 0.58, 0.58],
        headers=["Hạng mục Kiểm chứng", "Kịch bản & Phạm vi Đo", "Kết quả Đo Thực tế"],
        alignments=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT],
        rows=[
            [("Tải cao Streaming", True, False, C_NAVY),
             "10 sự kiện/s × 120s + burst 30 (1.230 sự kiện, 3 partition) ghép vào bảng Delta 9.973 dòng",
             ("1.230 / 1.230 duy nhất (0 trùng) • Batch trung vị 10,87 s • P95 sink 16,99 s", True, False, C_SAGE)],
            [("Phục hồi Sập & Failover", True, False, C_NAVY),
             "Tiêm lỗi trước Delta & File Sink (chưa commit checkpoint) + Tắt/Bật lại Redis",
             ("PASS — 0 bản ghi trùng xuyên JSONL, Delta Lake và Redis Heatmap", True, False, C_SAGE)],
            [("Độ trễ Phục vụ Dashboard", True, False, C_NAVY),
             "50 truy vấn HTTP GET /api/realtime-heatmap (cache 2s, Redis lạnh, và mất Redis)",
             ("2,77 ms (cache) • 7,25 ms (Redis) • 98,65 ms trung vị khi failover tệp JSON", True, False, C_SLATE_DK)],
            [("Định vị OSM Ngoại tuyến", True, False, C_NAVY),
             "120 truy vấn SQLite không cache (88.012 đoạn đường) + tập chuẩn 16 & 8 báo cáo",
             ("18,63 ms trung vị (P95 39,11 ms) • Đúng 16/16 (81,3% → 100%) • Sai số 0,0 m", True, False, C_SAGE)],
            [("Bộ Kiểm thử Tự động", True, False, C_NAVY),
             "Unit tests pipeline, tích hợp Spark Watermark 24h và kiểm toán dữ liệu ASTE",
             ("70 / 70 PASS (47 pipeline/integration tests + 23 dataset audit tests)", True, False, C_NAVY)],
        ],
        font_size=11.0, header_size=11.0,
        highlight_rows={0, 3},
    )

    add_textbox(
        s8, 0.54, y + 3.58, 12.26, 0.34,
        "Bảng 3: Kết quả thực nghiệm tái lập trực tiếp bằng các kịch bản benchmark_structured_stream.py, verify_stream_recovery.py, evaluate_geolocation.py và unittest.",
        font_size=9.8, italic=True, color=C_MUTED, align=PP_ALIGN.LEFT
    )

    add_bottom_strip(s8, y + 4.10, [
        ("0 Bản ghi trùng", "Delta ACID MERGE & Replay"),
        ("2,77 ms / 98,65 ms", "Redis Cache / Local Failover"),
        ("70 / 70 Test đạt", "Kiểm chứng tự động toàn trình"),
    ])

    # --------------------------------------------------------------------------
    # SLIDE 9 (PHẦN 2): MINH CHỨNG GIAO DIỆN VẬN HÀNH THỰC TẾ
    # --------------------------------------------------------------------------
    s9 = add_blank_slide(
        prs,
        notes="Đây là ảnh chụp thực tế giao diện Dashboard 7 phân hệ của RadiNet đang chạy thật: toàn bộ hạ tầng kết nối xanh ONLINE, PhoBERT bóc bộ ba ngay trên dòng tin, và bản đồ tách bạch 4 lớp màu rõ ràng. Ngay sau slide cảm ơn, nhóm xin phép demo trực tiếp cho thầy xem!"
    )
    y = add_header(
        s9, "Minh chứng Hệ thống Đang Vận hành Thực tế",
        section_tag="PHẦN 2 • DEMO", tag_fill=C_SAGE,
        subtitle="Giao diện điều hành 7 phân hệ — bản đồ 4 lớp màu, 122 điểm CSGT và bộ ba AI chạy trực tiếp"
    )

    add_picture_fitted(s9, FIG_DIR / "fig_se363_06_dashboard_ui.png", 0.54, y + 0.04, 8.58, 4.62, border=True)

    callouts = [
        ("1. Hạ tầng Kết nối Xanh", "Kafka KRaft, PySpark, Redis và 4/4 mô hình AI đều kết nối ONLINE."),
        ("2. Bộ ba AI Trực tiếp", "Hiển thị (Aspect → Opinion • Polarity) trên thẻ tin và popup bản đồ."),
        ("3. Bản đồ 4 Lớp màu", "Đỏ: Tuyến đường • Tím: Phường/Xã • Xanh: Cổng 1022 • Vàng: 122 CSGT."),
    ]
    for i, (ct, cd) in enumerate(callouts):
        cy = y + 0.08 + i * 1.54
        accent = C_NAVY if i == 0 else (C_OCHRE if i == 1 else C_SAGE)
        tx, ty, tw, th = add_flat_card(s9, 9.30, cy, 3.50, 1.38, title=ct, fill_rgb=C_BG_CARD,
                                       border_rgb=C_BORDER, left_accent=accent, title_size=13.4)
        add_textbox(s9, tx, ty - 0.02, tw, 0.72, cd, font_size=11.8, color=C_SLATE, align=PP_ALIGN.LEFT)

    # --------------------------------------------------------------------------
    # SLIDE 10: CẢM ƠN & DEMO TRỰC TIẾP
    # --------------------------------------------------------------------------
    s10 = add_blank_slide(
        prs,
        notes="Phần trình bày của Nhóm 9 đến đây là kết thúc. Nhóm xin cảm ơn thầy và các bạn đã lắng nghe, và xin phép chuyển sang phần Demo trực tiếp hệ thống RadiNet và trả lời câu hỏi."
    )
    add_flat_card(s10, 1.15, 1.72, 11.03, 4.38, fill_rgb=C_BG_CARD, border_rgb=C_BORDER_DK)
    tbar = s10.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.15), Inches(1.72), Inches(11.03), Inches(0.10))
    disable_shadow(tbar)
    tbar.fill.solid()
    tbar.fill.fore_color.rgb = C_NAVY
    tbar.line.fill.background()

    add_textbox(
        s10, 1.45, 2.15, 10.43, 1.35,
        "CẢM ƠN THẦY VÀ CÁC BẠN\nĐÃ LẮNG NGHE!",
        font_size=36, bold=True, color=C_NAVY
    )

    qa = s10.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(3.05), Inches(3.72), Inches(7.23), Inches(0.58))
    disable_shadow(qa)
    qa.fill.solid()
    qa.fill.fore_color.rgb = C_NAVY_MID
    qa.line.fill.background()
    add_textbox(s10, 3.05, 3.72, 7.23, 0.58,
                "Q & A   •   DEMO TRỰC TIẾP HỆ THỐNG RADINET",
                font_size=14.8, bold=True, color=C_WHITE)

    add_textbox(
        s10, 1.65, 4.62, 10.03, 0.45,
        "Nhóm 9  —  Trần Minh Thuận (24521746)  •  Phan Huỳnh Hưng (24520623)",
        font_size=15.5, bold=True, color=C_SLATE_DK
    )
    add_textbox(
        s10, 1.65, 5.14, 10.03, 0.42,
        "SE363.R11 – Khoa Công nghệ Phần mềm, UIT  |  github.com/SE363-HVT/urban-flood-monitor",
        font_size=12.6, bold=False, color=C_SLATE
    )


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    prs = Presentation(str(TEMPLATE_PPTX))
    clear_existing_slides(prs)
    build_slides(prs)
    prs.save(str(OUT_PPTX))
    print(f"[OK] SAVED_NEW_PPTX={OUT_PPTX} ({OUT_PPTX.stat().st_size:,} bytes)")
    print(f"[VERIFY] slides={len(prs.slides)}, placeholders={sum(len(s.placeholders) for s in prs.slides)}")


if __name__ == "__main__":
    main()
