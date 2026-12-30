#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
scripts/figures/build_se363_pptx_slides_v2.py
--------------------------------------------------------------------------------
Builds the upgraded, ultra-legible, large-font 22-slide UIT SE363.R11 Final Defense
Presentation (v2.0) directly on top of the official UIT Blue PowerPoint template:
  Input:  D:\SE363_RAWDATA\A. UIT Slide Mau Blue.pptx
  Output: D:\SE363_RAWDATA\documents\se363_final_report\SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pptx

Key visual upgrades:
  - Dedicated full-width slides for every major diagram/chart (ZERO tiny 3-in-1 collages!).
  - New Slide 9: Dedicated 4-Stage Dataset Standardization Flowchart (RadiNet v2.0 Clean).
  - Classroom-legible font sizes throughout (13-14.5pt body bullets, 10.8-12pt tables,
    15-16pt headers, 21-22pt titles) + presenter speaker notes on every slide.
  - 100% verified locked metrics across Stage 1, Phase A, Phase B & Task C1.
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
FIG_V2 = OUT_DIR / "figures_v2"
FIG_V1 = OUT_DIR / "figures"
IAA_FIG = ROOT_DIR / "data" / "audit" / "iaa_4rounds" / "iaa_4rounds_learning_curve.png"
OUT_PPTX = OUT_DIR / "SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_v2.pptx"

# Consistent Academic UIT Steel-Navy & Neutral Slate Palette
C_NAVY = RGBColor(0x1E, 0x3A, 0x5F)
C_NAVY_MID = RGBColor(0x36, 0x5B, 0x85)
C_SLATE_DK = RGBColor(0x1E, 0x29, 0x3B)
C_SLATE = RGBColor(0x33, 0x41, 0x55)
C_MUTED = RGBColor(0x64, 0x74, 0x8B)
C_BG_TINT = RGBColor(0xF1, 0xF5, 0xF9)
C_BG_CARD = RGBColor(0xF8, 0xFA, 0xFC)
C_BG_ICE = RGBColor(0xEE, 0xF2, 0xF6)
C_BG_MINT = RGBColor(0xEE, 0xF7, 0xF4)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
C_BORDER_DK = RGBColor(0x94, 0xA3, 0xB8)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_SAGE = RGBColor(0x2F, 0x5D, 0x50)
C_OCHRE = RGBColor(0x8C, 0x62, 0x26)
C_BRICK = RGBColor(0x99, 0x2B, 0x2B)

FONT_MAIN = "Segoe UI"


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


def add_textbox(slide, x, y, w, h, text: str, font_size: float = 14.0,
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


def add_header(slide, title: str, section_tag: str = "", subtitle: str = "") -> float:
    y0 = 1.12
    if section_tag:
        tag_w = 2.25
        pill = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.54), Inches(y0 + 0.04), Inches(tag_w), Inches(0.32))
        disable_shadow(pill)
        pill.fill.solid()
        pill.fill.fore_color.rgb = C_BG_ICE
        pill.line.color.rgb = C_NAVY
        pill.line.width = Pt(1.0)
        add_textbox(slide, 0.54, y0 + 0.04, tag_w, 0.32, section_tag.upper(),
                    font_size=10.2, bold=True, color=C_NAVY)
        tx, tw = 0.54 + tag_w + 0.14, 12.80 - (0.54 + tag_w + 0.14)
    else:
        tx, tw = 0.54, 12.26

    add_textbox(slide, tx, y0 - 0.04, tw, 0.44, title,
                font_size=21.5, bold=True, color=C_NAVY, align=PP_ALIGN.LEFT)

    if subtitle:
        add_textbox(slide, 0.54, y0 + 0.41, 12.26, 0.28, subtitle,
                    font_size=12.4, color=C_MUTED, align=PP_ALIGN.LEFT)
        rule_y = y0 + 0.71
    else:
        rule_y = y0 + 0.46

    rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.54), Inches(rule_y), Inches(12.26), Inches(0.025))
    disable_shadow(rule)
    rule.fill.solid()
    rule.fill.fore_color.rgb = C_NAVY
    rule.line.fill.background()
    return rule_y + 0.12


def add_flat_card(slide, x, y, w, h, title: str = "", fill_rgb=C_WHITE,
                  border_rgb=C_BORDER, left_accent=None, header_fill=None, title_size: float = 15.0):
    box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    disable_shadow(box)
    box.fill.solid()
    box.fill.fore_color.rgb = fill_rgb
    box.line.color.rgb = border_rgb
    box.line.width = Pt(1.0)

    cx, cy, cw = x + 0.18, y + 0.12, w - 0.36

    if left_accent is not None:
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(0.09), Inches(h))
        disable_shadow(bar)
        bar.fill.solid()
        bar.fill.fore_color.rgb = left_accent
        bar.line.fill.background()
        cx, cw = x + 0.24, w - 0.40

    if header_fill is not None and title:
        hh = 0.45
        hdr = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(hh))
        disable_shadow(hdr)
        hdr.fill.solid()
        hdr.fill.fore_color.rgb = header_fill
        hdr.line.color.rgb = header_fill
        tcol = C_WHITE if header_fill in (C_NAVY, C_NAVY_MID, C_SLATE_DK, C_SAGE, C_OCHRE, C_BRICK) else C_NAVY
        add_textbox(slide, x + 0.14, y + 0.02, w - 0.28, hh - 0.04, title,
                    font_size=title_size, bold=True, color=tcol, align=PP_ALIGN.LEFT)
        cy = y + hh + 0.10
    elif title:
        add_textbox(slide, cx, y + 0.10, cw, 0.36, title,
                    font_size=title_size, bold=True,
                    color=left_accent if left_accent else C_NAVY, align=PP_ALIGN.LEFT)
        cy = y + 0.50

    return cx, cy, cw, max(0.2, y + h - cy - 0.08)


def add_bullets(slide, x, y, w, h, items: list[tuple[str, str]], font_size: float = 13.8,
                bullet_color=C_NAVY, space_after: float = 8.5):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.18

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


def add_arrow_down(slide, x, y, w=0.22, h=0.16, color=C_NAVY):
    arr = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    disable_shadow(arr)
    arr.fill.solid()
    arr.fill.fore_color.rgb = color
    arr.line.fill.background()


def add_bottom_strip(slide, y: float, items: list[tuple[str, str]]):
    n = len(items)
    gap = 0.18
    total_w = 12.26
    w = (total_w - gap * (n - 1)) / n
    for i, (k, v) in enumerate(items):
        x = 0.54 + i * (w + gap)
        box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.54))
        disable_shadow(box)
        box.fill.solid()
        box.fill.fore_color.rgb = C_BG_ICE
        box.line.color.rgb = C_BORDER_DK
        box.line.width = Pt(1.0)
        tf = box.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = tf.margin_right = Inches(0.08)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r1 = p.add_run()
        r1.text = k + "  "
        r1.font.name = FONT_MAIN
        r1.font.size = Pt(13.2)
        r1.font.bold = True
        r1.font.color.rgb = C_NAVY
        r2 = p.add_run()
        r2.text = v
        r2.font.name = FONT_MAIN
        r2.font.size = Pt(12.0)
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
    tcPr = cell._tc.get_or_add_tcPr()
    for tag_name, spec in (("lnT", top), ("lnB", bottom), ("lnL", left), ("lnR", right)):
        existing = tcPr.find(qn(f"a:{tag_name}"))
        if existing is not None:
            tcPr.remove(existing)
        ln = OxmlElement(f"a:{tag_name}")
        if spec is None:
            ln.append(OxmlElement("a:noFill"))
        else:
            width_pt, hex_col = spec
            ln.set("w", str(int(width_pt * 12700)))
            sf = OxmlElement("a:solidFill")
            sr = OxmlElement("a:srgbClr")
            sr.set("val", hex_col)
            sf.append(sr)
            ln.append(sf)
        tcPr.append(ln)


def add_scientific_table(
    slide, x: float, y: float, col_widths: list[float], row_heights: list[float],
    headers: list[str], rows: list[list], alignments: list,
    font_size: float = 11.0, header_size: float = 11.0,
    highlight_rows: set[int] | None = None,
    group_break_after: set[int] | None = None,
):
    highlight_rows = highlight_rows or set()
    group_break_after = group_break_after or set()
    n_rows = 1 + len(rows)
    n_cols = len(headers)
    shape = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y),
                                   Inches(sum(col_widths)), Inches(sum(row_heights)))
    tbl = shape.table
    tbl.first_row = False
    tbl.horz_banding = False
    tbl.vert_banding = False
    for c_idx, cw in enumerate(col_widths):
        tbl.columns[c_idx].width = Inches(cw)
    for r_idx, rh in enumerate(row_heights):
        tbl.rows[r_idx].height = Inches(rh)

    for c_idx, htext in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = cell.margin_right = Inches(0.07)
        cell.margin_top = cell.margin_bottom = Inches(0.03)
        set_cell_borders(cell, top=(1.5, "1E3A5F"), bottom=(1.5, "1E3A5F"))
        p = cell.text_frame.paragraphs[0]
        p.alignment = alignments[c_idx]
        r = p.add_run()
        r.text = htext
        r.font.name = FONT_MAIN
        r.font.size = Pt(header_size)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    for r_i, row in enumerate(rows):
        is_last = (r_i == len(rows) - 1)
        is_hl = (r_i in highlight_rows)
        bg = C_BG_MINT if is_hl else (C_BG_CARD if r_i % 2 == 1 else C_WHITE)
        bot_b = (1.5, "1E3A5F") if is_last else ((0.9, "94A3B8") if r_i in group_break_after else (0.4, "E2E8F0"))

        for c_idx, spec in enumerate(row):
            if isinstance(spec, str):
                text, is_b, col = spec, False, None
            else:
                text = spec[0]
                is_b = spec[1] if len(spec) > 1 else False
                col = spec[2] if len(spec) > 2 else None
            cell = tbl.cell(r_i + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = cell.margin_right = Inches(0.07)
            cell.margin_top = cell.margin_bottom = Inches(0.02)
            set_cell_borders(cell, bottom=bot_b)
            p = cell.text_frame.paragraphs[0]
            p.alignment = alignments[c_idx]
            r = p.add_run()
            r.text = text
            r.font.name = FONT_MAIN
            r.font.size = Pt(font_size)
            r.font.bold = is_b or is_hl
            r.font.color.rgb = col if col is not None else (C_NAVY if is_hl else C_SLATE_DK)
    return shape


# ==============================================================================
# BUILD ALL 22 LARGE-FONT, UNCLUTTERED, CLASSROOM-LEGIBLE SLIDES
# ==============================================================================
def build_slides(prs: Presentation):
    # --------------------------------------------------------------------------
    # SLIDE 1: TRANG BÌA
    # --------------------------------------------------------------------------
    s1 = add_blank_slide(
        prs,
        notes="Kính chào quý thầy cô và các bạn. Hôm nay Nhóm 9 (Trần Minh Thuận và Phan Huỳnh Hưng) xin báo cáo cuối kỳ đồ án môn SE363.R11: Hệ thống RadiNet v2.0 – Giám sát và cảnh báo ngập lụt đô thị thời gian thực tại TP.HCM và vùng mở rộng."
    )
    badge = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(2.05), Inches(1.40), Inches(9.23), Inches(0.46))
    disable_shadow(badge)
    badge.fill.solid()
    badge.fill.fore_color.rgb = C_NAVY
    badge.line.fill.background()
    add_textbox(s1, 2.05, 1.40, 9.23, 0.46,
                "ĐỒ ÁN CUỐI KỲ SE363.R11  •  PHÁT TRIỂN ỨNG DỤNG TRÊN NỀN TẢNG DỮ LIỆU LỚN",
                font_size=13.0, bold=True, color=C_WHITE)

    add_textbox(
        s1, 0.60, 2.02, 12.13, 1.44,
        "HỆ THỐNG GIÁM SÁT & CẢNH BÁO NGẬP LỤT ĐÔ THỊ\nTHỜI GIAN THỰC TRÊN NỀN TẢNG DỮ LIỆU LỚN (RADINET v2.0)",
        font_size=27.0, bold=True, color=C_NAVY
    )
    add_textbox(
        s1, 0.80, 3.50, 11.73, 0.44,
        "Kiến trúc Big Data 5 Tầng  •  Bộ dữ liệu RadiNet v2.0 Clean  •  AI Đa phương thức HA1 AllSyn  •  Veracity Hiệu chuẩn",
        font_size=14.0, color=C_NAVY_MID
    )

    add_flat_card(s1, 0.84, 4.18, 11.65, 2.26, fill_rgb=C_BG_CARD, border_rgb=C_BORDER_DK)
    add_bullets(
        s1, 1.08, 4.40, 5.72, 1.88,
        [
            ("Khoa: ", "Công nghệ Phần mềm – Trường ĐH CNTT (UIT, ĐHQG-HCM)"),
            ("Môn học: ", "SE363.R11 – Phát triển ứng dụng trên nền tảng dữ liệu lớn"),
            ("GVHD: ", "TS. Đỗ Trọng Hợp, ThS. Nguyễn Ngọc Quí"),
            ("Phạm vi: ", "TP.HCM mở rộng (3 cụm địa bàn · 168 phường/xã NQ 1685)"),
        ],
        font_size=12.6, space_after=8.5,
    )
    sep = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.92), Inches(4.42), Inches(0.015), Inches(1.78))
    disable_shadow(sep)
    sep.fill.solid()
    sep.fill.fore_color.rgb = C_BORDER
    sep.line.fill.background()

    add_bullets(
        s1, 7.14, 4.40, 5.18, 1.88,
        [
            ("Nhóm thực hiện: ", "Nhóm 9  (09/2026 – 12/2026)"),
            ("Trần Minh Thuận: ", "24521746"),
            ("Phan Huỳnh Hưng: ", "24520623"),
            ("Mã nguồn: ", "github.com/SE363-HVT/urban-flood-monitor"),
        ],
        font_size=12.6, bullet_color=C_NAVY_MID, space_after=8.5,
    )

    # --------------------------------------------------------------------------
    # SLIDE 2: NỘI DUNG TRÌNH BÀY
    # --------------------------------------------------------------------------
    s2 = add_blank_slide(
        prs,
        notes="Bài báo cáo gồm 5 phần mạch lạc: (1) Đặt vấn đề và 5 nâng cấp v2.0, (2) Kiến trúc Big Data 5 tầng và Định vị OSM 3 vùng, (3) Quy trình 4 giai đoạn chuẩn hóa dữ liệu RadiNet v2.0 Clean, (4) Chuỗi thực nghiệm AI Đợt A–B và Veracity hiệu chuẩn, (5) Demo trực tiếp, đo hiệu năng và Kết luận."
    )
    y = add_header(s2, "Nội dung Trình bày", section_tag="MỤC LỤC",
                   subtitle="5 phần trọng tâm hoàn thiện đồng bộ cả hệ thống Big Data thực tế lẫn chuẩn mực thực nghiệm khoa học")

    agenda = [
        ("01", "Đặt vấn đề &\n5 Cải tiến v2.0", "Bài toán ngập TP.HCM và 5 nâng cấp trọng tâm theo góp ý giảng viên."),
        ("02", "Kiến trúc 5 Tầng\n& Định vị OSM", "Luồng Kafka–PySpark–Delta–Redis và định vị 3 cụm Đại đô thị TP.HCM."),
        ("03", "Chuẩn hóa Dữ liệu\nRadiNet v2.0 Clean", "Sơ đồ quy trình 4 giai đoạn, 4 vòng đồng thuận IAA (85,80%) & QC (2,50%)."),
        ("04", "Thực nghiệm AI\n& Veracity LogReg", "Đợt A (10 mô hình + Ablation), Đợt B (M0–M6, E1–E6, H1–H6) & LogReg."),
        ("05", "Demo Thực tế,\nHiệu năng & Tổng kết", "Giao diện 7 phân hệ, đo tốc độ/chịu tải/Live 30/12 và hướng mở rộng."),
    ]
    cw, gap = 2.29, 0.20
    for idx, (num, ttl, desc) in enumerate(agenda):
        cx = 0.54 + idx * (cw + gap)
        add_flat_card(s2, cx, y + 0.22, cw, 4.00, fill_rgb=C_WHITE, border_rgb=C_BORDER)
        nb = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(cx), Inches(y + 0.22), Inches(cw), Inches(0.70))
        disable_shadow(nb)
        nb.fill.solid()
        nb.fill.fore_color.rgb = C_NAVY if idx % 2 == 0 else C_NAVY_MID
        nb.line.fill.background()
        add_textbox(s2, cx, y + 0.22, cw, 0.70, num, font_size=24, bold=True, color=C_WHITE)
        add_textbox(s2, cx + 0.12, y + 1.10, cw - 0.24, 0.92, ttl,
                    font_size=15.5, bold=True, color=C_SLATE_DK, align=PP_ALIGN.LEFT)
        add_textbox(s2, cx + 0.12, y + 2.16, cw - 0.24, 1.88, desc,
                    font_size=13.2, color=C_SLATE, align=PP_ALIGN.LEFT)

    # --------------------------------------------------------------------------
    # SLIDE 3: ĐẶT VẤN ĐỀ & 5 NÂNG CẤP TRỌNG TÂM (v1 -> v2.0)
    # --------------------------------------------------------------------------
    s3 = add_blank_slide(
        prs,
        notes="Từ phiên bản v1 báo cáo tiến độ, nhóm đã tiếp thu đầy đủ 5 góp ý học thuật của giảng viên và hoàn thành nâng cấp toàn diện lên RadiNet v2.0."
    )
    y = add_header(s3, "Đặt vấn đề & 5 Nâng cấp Trọng tâm (v1 → v2.0)", section_tag="PHẦN 1 • TỔNG QUAN",
                   subtitle="Giải quyết bài toán cảnh báo ngập đô thị thời gian thực và chuẩn hóa toàn bộ quy trình kiểm định")

    cards_s3 = [
        ("1. Chuẩn hóa Bộ dữ liệu ASTE", C_NAVY,
         "Vấn đề v1: Cụm mô tả dài (15,3% ≥10 từ), dính dấu phẩy.\n"
         "Bản v2.0: Cẩm nang Anti-Greedy v2.3-final, 4 vòng IAA đạt 85,80% Strict F1, Expert QC chỉ 2,50% lỗi."),
        ("2. Benchmark Một chuẩn Duy nhất", C_NAVY_MID,
         "Vấn đề v1: Kết quả cũ phân tán trên nhiều tập chia.\n"
         "Bản v2.0: Khóa 1 bộ kiểm tra duy nhất (688 câu thật, 0 rò rỉ), đo đồng bộ 10 mô hình + Ablation 6 nhánh."),
        ("3. Đối chứng M0–M6 & H1–H6", C_NAVY,
         "Đợt B (Bước 2.1–2.4): So sánh 6 phương pháp làm giàu (KS < 0,25), lỗi E1–E6 và kiểm định H1–H6 (10.000 lượt)."),
        ("4. Định vị Mở rộng 3 Cụm TP.HCM", C_NAVY_MID,
         "Chiếu tim đường ≤1,5 km + khóa 54 tên phường trùng + giải mã hashtag → triệt tiêu 28 → 0 ca nhảy tọa độ xa; mẫu độc lập N=150 đạt 90,00%."),
        ("5. Veracity Hiệu chuẩn & Media Bất đồng bộ", C_SAGE,
         "Tách ASTE khỏi bằng chứng ngập; học trọng số LogReg (F1 95,43%, AUC 0,983); đẩy CLIP/PhoWhisper/BARTpho chạy nền (ghi đầu 0,106s)."),
    ]
    w_top, gap_x = 3.95, 0.205
    for i in range(3):
        ttl, col, txt = cards_s3[i]
        cx = 0.54 + i * (w_top + gap_x)
        tx, ty, tw, th = add_flat_card(s3, cx, y + 0.06, w_top, 2.26, title=ttl,
                                       fill_rgb=C_BG_CARD, border_rgb=C_BORDER, left_accent=col, title_size=14.4)
        add_textbox(s3, tx, ty + 0.02, tw, th, txt, font_size=12.8, color=C_SLATE,
                    align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP)

    w_bot = 6.02
    for j in range(2):
        ttl, col, txt = cards_s3[3 + j]
        cx = 0.54 + j * (w_bot + 0.22)
        tx, ty, tw, th = add_flat_card(s3, cx, y + 2.48, w_bot, 2.04, title=ttl,
                                       fill_rgb=C_WHITE, border_rgb=C_BORDER, left_accent=col, title_size=14.8)
        add_textbox(s3, tx, ty + 0.04, tw, th, txt, font_size=13.2, color=C_SLATE,
                    align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP)

    # --------------------------------------------------------------------------
    # SLIDE 4: TỔNG QUAN KIẾN TRÚC HỆ THỐNG 5 TẦNG
    # --------------------------------------------------------------------------
    s4 = add_blank_slide(
        prs,
        notes="Kiến trúc RadiNet v2.0 gồm 5 tầng tách biệt luồng xử lý – lưu lịch sử khỏi đường đọc bản đồ thời gian thực."
    )
    y = add_header(s4, "Tổng quan Kiến trúc Hệ thống 5 Tầng (RadiNet v2.0)", section_tag="PHẦN 2 • KIẾN TRÚC",
                   subtitle="Tách biệt đường xử lý – lưu lịch sử (Kafka · PySpark · Delta Lake) với đường đọc tức thời (Redis · Dashboard)")

    tiers = [
        ("TẦNG 1", "Thu nạp Đa nguồn", "Cổng 1022 • VOV • 5 Báo RSS • YouTube • TikTok/FB (16 luồng) + Mô phỏng 3.818 sự kiện sạch", C_BG_ICE),
        ("TẦNG 2", "Hàng đợi Kafka", "Apache Kafka 4.3.1 Pure KRaft (Docker) — 3 topics (live / sim / DLQ) • Lưu giữ 24h • Local Spool", C_WHITE),
        ("TẦNG 3", "Xử lý, GIS & AI", "PySpark 4.2 + Delta Lake 4.4 — OSM 3 vùng (0 nhảy xa) • AI HA1 2 nhánh • LogReg Veracity • Gom cụm 400m", C_BG_ICE),
        ("TẦNG 4", "Kho Đọc Nhanh", "Redis 7.2 trên RAM (TTL 24h) — Phản hồi 2,77 ms (cache 2s) • Tự chuyển JSON 98,65 ms (nhanh 70×)", C_WHITE),
        ("TẦNG 5", "Bản đồ 7 Phân hệ", "Dashboard (:8050 · Leaflet + ECharts) — Chỉ hiện confirmed (0 rejected) • 168 Phường/Xã • 122 CSGT", C_NAVY),
    ]
    th_h, gap_y = 0.72, 0.21
    for idx, (tag, name, desc, bg) in enumerate(tiers):
        ty = y + 0.04 + idx * (th_h + gap_y)
        is_last = (idx == 4)
        box = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.54), Inches(ty), Inches(12.26), Inches(th_h))
        disable_shadow(box)
        box.fill.solid()
        box.fill.fore_color.rgb = bg
        box.line.color.rgb = C_NAVY if is_last else C_BORDER_DK
        box.line.width = Pt(1.2 if idx in (2, 4) else 0.9)

        lb = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.54), Inches(ty), Inches(2.70), Inches(th_h))
        disable_shadow(lb)
        lb.fill.solid()
        lb.fill.fore_color.rgb = C_NAVY if idx in (0, 2, 4) else C_NAVY_MID
        lb.line.fill.background()
        add_textbox(s4, 0.60, ty + 0.04, 2.58, 0.24, tag, font_size=10.2, bold=True, color=C_BORDER)
        add_textbox(s4, 0.60, ty + 0.27, 2.58, 0.38, name, font_size=14.4, bold=True, color=C_WHITE)

        add_textbox(s4, 3.42, ty + 0.04, 9.22, th_h - 0.08, desc,
                    font_size=13.2, bold=is_last, color=C_WHITE if is_last else C_SLATE_DK,
                    align=PP_ALIGN.LEFT)
        if idx < 4:
            add_arrow_down(s4, 6.56, ty + th_h + 0.02, w=0.22, h=0.16, color=C_NAVY)

    # --------------------------------------------------------------------------
    # SLIDE 5: TẦNG 1 & 2 — THU NẠP ĐA NGUỒN & KAFKA KRAFT
    # --------------------------------------------------------------------------
    s5 = add_blank_slide(
        prs,
        notes="Tầng 1 thu thập song song 16 luồng miễn phí dưới 24 giờ và 9 tài khoản MXH; Tầng 2 Kafka KRaft giữ an toàn toàn bộ bản tin."
    )
    y = add_header(s5, "Tầng 1 & 2: Thu nạp Đa nguồn & Hàng đợi Kafka KRaft", section_tag="PHẦN 2 • THU NẠP",
                   subtitle="Thu thập song song 16 luồng miễn phí (<24h), chuẩn hóa hợp đồng dữ liệu và chống mất bản tin")

    tx, ty, tw, th = add_flat_card(
        s5, 0.54, y + 0.06, 6.00, 3.74,
        title="Tầng 1 — Thu nạp Đa nguồn Song song",
        fill_rgb=C_BG_CARD, border_rgb=C_BORDER, header_fill=C_NAVY, title_size=15.4
    )
    add_bullets(s5, tx, ty + 0.06, tw, th, [
        ("5 kênh miễn phí (<24h): ", "Cổng 1022 TP.HCM (OAuth2), VOV Giao Thông, 5 báo RSS, YouTube và Google News."),
        ("Mở rộng mạng xã hội: ", "Pool xoay vòng tự động 9 key miễn phí cho TikTok & Facebook theo hạn mức an toàn."),
        ("Chế độ Mô phỏng sạch: ", "Phát lại 3.818 sự kiện lịch sử có tọa độ thực để demo và kiểm thử chủ động."),
        ("Tiền lọc rác sớm: ", "Loại bài hóa đơn nước, tin quá ngắn, bài cũ trước khi đưa vào hàng đợi."),
    ], font_size=13.8, space_after=9.5)

    tx2, ty2, tw2, th2 = add_flat_card(
        s5, 6.80, y + 0.06, 6.00, 3.74,
        title="Tầng 2 — Hàng đợi Apache Kafka 4.3.1 (KRaft)",
        fill_rgb=C_WHITE, border_rgb=C_BORDER, header_fill=C_NAVY_MID, title_size=15.4
    )
    add_bullets(s5, tx2, ty2 + 0.06, tw2, th2, [
        ("Chạy gọn không ZooKeeper: ", "Container Docker tối ưu 1,5 GB RAM (JVM 1 GB), giám sát trực quan qua Kafka-UI (:8080)."),
        ("Phân tách 3 luồng Topic: ", "Luồng trực tiếp (live), luồng mô phỏng (sim) và hàng đợi cách ly lỗi (DLQ)."),
        ("Lưu giữ 24h & Phân vùng: ", "Phân vùng theo mã định danh nguồn, sẵn sàng đọc lại khi tiến trình khởi động lại."),
        ("Spool ổ cứng nguyên tử: ", "Tự lưu tệp cục bộ an toàn khi mất Kafka và nạp bù ngay khi kết nối khôi phục."),
    ], font_size=13.8, bullet_color=C_NAVY_MID, space_after=9.5)

    add_bottom_strip(s5, y + 3.98, [
        ("16 Luồng", "5 kênh miễn phí + 9 key"),
        ("3.818 Sự kiện sạch", "Sẵn sàng chế độ Mô phỏng"),
        ("0 Mất bản tin", "DLQ cách ly + Local Spool"),
    ])

    # --------------------------------------------------------------------------
    # SLIDE 6: TẦNG 3 — PYSPARK, DELTA LAKE & ĐỊNH VỊ OSM 3 VÙNG (T-A1)
    # --------------------------------------------------------------------------
    s6 = add_blank_slide(
        prs,
        notes="Tầng 3 kết hợp PySpark + Delta Lake chống trùng tuyệt đối và bộ định vị OSM phủ đủ 3 cụm TP.HCM mở rộng, triệt tiêu 28 ca nhảy tọa độ xa về 0 ca."
    )
    y = add_header(s6, "Tầng 3: PySpark, Delta Lake & Định vị OSM 3 Vùng (T-A1)", section_tag="PHẦN 2 • XỬ LÝ & GIS",
                   subtitle="Chống trùng tuyệt đối bằng Delta MERGE và định vị chuẩn xác TP.HCM mở rộng kèm KTC 95% Wilson")

    cols_s6 = [
        ("1. PySpark & Delta Lake", "Chống trùng & Cửa sổ 1 giờ", C_NAVY, [
            ("Checkpoint streaming: ", "Lưu vết tiêu thụ Kafka theo từng vi lô, phục hồi nguyên vẹn."),
            ("ACID MERGE 0 trùng: ", "Hợp nhất theo khóa băm SHA-256 → 0 bản ghi trùng lặp."),
            ("Gom cụm tất định: ", "Bán kính 400 m / 45 phút, tách rõ tin đang ngập – nước rút."),
        ]),
        ("2. Định vị OSM 3 Cụm TP.HCM", "88.012 đường · 18,6 ms · NQ 1685", C_NAVY_MID, [
            ("Phủ 3 cụm sau sáp nhập: ", "TP.HCM cũ, Bình Dương và BR-VT; đủ 168 phường/xã & 122 CSGT."),
            ("Vá nhảy xa (28 → 0 ca): ", "Chỉ chiếu tim đường ≤1,5 km; khóa 54 tên phường trùng nhau."),
            ("Giải mã hashtag dính liền: ", "Tách địa danh không dấu như #hunglongbinhchanh → Xã Hưng Long."),
        ]),
        ("3. Kiểm định T-A1 (Wilson CI)", "Tách tập sửa lỗi & tập mới", C_SAGE, [
            ("Bộ phát triển (N=200): ", "Đúng 194/200 = 97,00% [93,6–98,6%], giữ 100% vùng mở rộng."),
            ("Mẫu độc lập (N=150): ", "Đúng 135/150 = 90,00% [84,2–93,9%] trên bài chưa từng xem."),
            ("Đúng tên đường mới: ", "Đạt 20/23 = 86,96% [67,9–95,5%] trong 150 mẫu ngẫu nhiên."),
        ]),
    ]
    w3, g3 = 3.94, 0.22
    for idx, (ttl, sub, col, buls) in enumerate(cols_s6):
        cx = 0.54 + idx * (w3 + g3)
        tx, ty, tw, th = add_flat_card(s6, cx, y + 0.06, w3, 3.74, title=ttl,
                                       fill_rgb=C_WHITE if idx == 1 else C_BG_CARD,
                                       border_rgb=C_BORDER, header_fill=col, title_size=14.6)
        add_textbox(s6, tx, ty - 0.04, tw, 0.28, sub, font_size=11.6, bold=True, color=C_MUTED, align=PP_ALIGN.LEFT)
        add_bullets(s6, tx, ty + 0.28, tw, th - 0.28, buls, font_size=13.0, bullet_color=col, space_after=8.5)

    add_bottom_strip(s6, y + 3.98, [
        ("28 → 0 ca nhảy xa", "Trên toàn CSDL GIS 3 vùng"),
        ("90,00% (135/150)", "Mẫu ngẫu nhiên độc lập"),
        ("0 Bản ghi trùng", "Delta Lake ACID MERGE"),
    ])

    # --------------------------------------------------------------------------
    # SLIDE 7: KIẾN TRÚC AI 2 NHÁNH (HA1 ALLSYN) — FULL-SLIDE LARGE FIGURE
    # --------------------------------------------------------------------------
    s7 = add_blank_slide(
        prs,
        notes="Sơ đồ lớn rõ ràng mô tả toàn bộ dịch vụ AI 2 nhánh HA1 AllSyn: Fast Path PhoBERT 25–39 ms và Slow Path bất đồng bộ CLIP + PhoWhisper + BARTpho ghi bản ghi đầu sau 0,106s và cập nhật media sau 4,949s."
    )
    y = add_header(s7, "Dịch vụ AI 2 Nhánh (HA1 AllSyn) & Xử lý Media Bất đồng bộ", section_tag="PHẦN 3 • DỊCH VỤ AI",
                   subtitle="Checkpoint vận hành khóa rev a602095b kết hợp bổ sung ảnh/video chạy nền không chặn luồng streaming")
    add_picture_fitted(s7, FIG_V2 / "fig_v2_02_ai_dual_path.png", 0.50, y - 0.02, 12.34, 4.70, border=False)

    # --------------------------------------------------------------------------
    # SLIDE 8: VERACITY HIỆU CHUẨN BẰNG HỒI QUY LOGISTIC (T-A2 & v8)
    # --------------------------------------------------------------------------
    s8 = add_blank_slide(
        prs,
        notes="Tách bằng chứng ngập khỏi ASTE và học trọng số bằng Hồi quy Logistic giúp tăng F1 từ 86,84% lên 95,43% và giảm báo nhầm từ 29 xuống chỉ còn 3 ca; bản chốt v8 trên Lượt 3 độc lập đạt 86,96%."
    )
    y = add_header(s8, "Chống Tin giả 3 Tầng: Từ Đặt tay đến Học trọng số (T-A2 & v8)", section_tag="PHẦN 3 • VERACITY",
                   subtitle="Tách biệt bằng chứng ngập khỏi ASTE, chống rò rỉ tương lai (0/80) và hiệu chuẩn bằng Logistic Regression")

    headers_v = ["Phương pháp & Tập đánh giá", "Precision", "Recall", "F1-Score", "Báo nhầm (FP) / Ghi chú"]
    rows_v = [
        ["Trọng số đặt tay (0,40/0,35/0,25 · N=200)", "79,14%", "96,20%", "86,84%", "29 FP · Brier 0,093"],
        [("LogReg 5-fold CV (N=200 · Triển khai)", True), ("97,25%", True), ("93,68%", True), ("95,43%", True, C_SAGE), ("3 FP · AUC 0,9826 · Brier 0,0347", True, C_SAGE)],
        ["Bản chốt v8 · Gộp Lượt 1–2 (251/320 bài)", "91,34%", "90,63%", "90,98%", "Đo tiến hóa quy tắc lọc"],
        [("Bản chốt v8 · Tập mới Lượt 3 (69/84 bài)", True), ("85,71%", True), ("88,24%", True), ("86,96%", True, C_NAVY), ("TP=30, TN=30, FP=5, FN=4", True)],
    ]
    add_scientific_table(
        s8, 0.54, y + 0.08,
        col_widths=[4.30, 1.32, 1.24, 1.36, 4.04],
        row_heights=[0.44, 0.45, 0.48, 0.45, 0.48],
        headers=headers_v, rows=rows_v,
        alignments=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.LEFT],
        font_size=11.4, header_size=11.2, highlight_rows={1}, group_break_after={1}
    )

    fixes_v = [
        ("1. Học trọng số & Tách ASTE", C_NAVY,
         "Công thức hiệu chuẩn: σ(10,62·C + 2,50·W + 2,12·K − 8,22). Tách điểm nội dung khỏi số bộ ba ASTE cắt báo nhầm từ 82 → 1 ca."),
        ("2. Chống rò rỉ Thời gian (0/80)", C_NAVY_MID,
         "Đồng thuận 500 m / 60 phút chỉ tính các tin đến trước. Kiểm định toàn luồng HA1 xác nhận 0/80 liên kết dùng tin đến sau."),
        ("3. Bảo vệ Triều cường & Bản đồ", C_SAGE,
         "Giữ tín hiệu tại 39 điểm triều cường CSGT (≤800 m) dù trời khô; bản đồ chỉ hiển thị cụm confirmed (0 rejected lọt)."),
    ]
    for i, (ttl, col, desc) in enumerate(fixes_v):
        cx = 0.54 + i * (3.94 + 0.22)
        tx, ty, tw, th = add_flat_card(s8, cx, y + 2.56, 3.94, 2.00, title=ttl,
                                       fill_rgb=C_BG_CARD, border_rgb=C_BORDER, left_accent=col, title_size=13.8)
        add_textbox(s8, tx, ty + 0.02, tw, th, desc, font_size=12.4, color=C_SLATE,
                    align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP)

    # --------------------------------------------------------------------------
    # SLIDE 9 (NEW!): SƠ ĐỒ QUY TRÌNH CHUẨN HÓA DATASET 4 GIAI ĐOẠN
    # --------------------------------------------------------------------------
    s9 = add_blank_slide(
        prs,
        notes="Sơ đồ 4 giai đoạn khép kín thể hiện toàn bộ quy trình nhóm xây dựng bộ dữ liệu sạch RadiNet v2.0 Clean: từ chẩn đoán Stage-0 (31,16%), vòng lặp đồng thuận mù 4 vòng giữa hai người gán Thuận và Hưng đạt 85,80% Strict F1, chấm kép 100% dev và test ở Giai đoạn 6, đến hậu kiểm Expert QC 200 câu chỉ sai 2,50% trước khi khóa Master v2.0 Clean."
    )
    y = add_header(s9, "Quy trình 4 Giai đoạn Chuẩn hóa Dữ liệu RadiNet v2.0 Clean", section_tag="PHẦN 3 • QUY TRÌNH",
                   subtitle="Từ chẩn đoán Stage-0 → Vòng lặp đồng thuận mù 4 vòng → Chấm kép GĐ [6] → Expert QC & Khóa Master v2.0")
    add_picture_fitted(s9, FIG_V2 / "fig_v2_03_dataset_pipeline.png", 0.48, y - 0.02, 12.38, 4.70, border=False)

    # --------------------------------------------------------------------------
    # SLIDE 10: CƠ CẤU KHO NGỮ LIỆU & CẢI THIỆN CHẤT LƯỢNG v1 -> v2.0 CLEAN
    # --------------------------------------------------------------------------
    s10 = add_blank_slide(
        prs,
        notes="Nhờ quy trình chuẩn hóa 4 giai đoạn, kho dữ liệu 12.749 câu (6.880 thật và 5.869 tăng cường chỉ ở Train) đạt bước nhảy rõ về chất lượng: tỷ lệ cụm mô tả dài từ 10 token giảm 87,8% và dấu phẩy phi thập phân giảm 97,6% từ 13,09% xuống chỉ còn 0,28%."
    )
    y = add_header(s10, "Cơ cấu 12.749 Câu & Cải thiện Chất lượng Nhãn (v1 → v2.0 Clean)", section_tag="PHẦN 3 • DỮ LIỆU",
                   subtitle="Giảm 87,8% cụm mô tả dài ≥10 token, giảm 97,6% dấu phẩy phi thập phân và bóc sạch 5.457 hashtag")
    add_picture_fitted(s10, FIG_V2 / "fig_v2_04_dataset_stats.png", 0.50, y - 0.02, 12.34, 4.70, border=False)

    # --------------------------------------------------------------------------
    # SLIDE 11: ĐƯỜNG CONG HỌC TẬP IAA 4 VÒNG (FULL-WIDTH CRISP VIEW)
    # --------------------------------------------------------------------------
    s11 = add_blank_slide(
        prs,
        notes="Biểu đồ đường cong học tập IAA thể hiện rõ bước tiến từ 31,16% ở Stage-0 lên 85,80% Strict F1 và 92,61% IoU-50 ở vòng khóa R4, với độ đồng đều cao giữa train, dev và test chưa thấy (85,39%)."
    )
    y = add_header(s11, "Kết quả Đồng thuận IAA 4 Vòng (R1–R4) & Hậu kiểm QC", section_tag="PHẦN 3 • ĐỒNG THUẬN",
                   subtitle="Vượt trọn 7/7 cổng (R4: Triplet Strict 85,80% · IoU50 92,61% · Opinion IoU50 94,41% · Aspect 96,27%)")
    add_picture_fitted(s11, IAA_FIG, 0.54, y + 0.02, 12.26, 3.88, border=True)
    add_bottom_strip(s11, y + 4.02, [
        ("31,16% → 85,80%", "R4 Strict F1 (IoU50 92,6%)"),
        ("87,03% / 85,28%", "Chấm kép test_118 & dev_146"),
        ("2,50% (5/200)", "Expert QC độc lập (ĐẠT <5%)"),
    ])

    # --------------------------------------------------------------------------
    # SLIDE 12: ĐỢT A — SO SÁNH 10 MÔ HÌNH ASTE (FULL-WIDTH LARGE BAR CHART)
    # --------------------------------------------------------------------------
    s12 = add_blank_slide(
        prs,
        notes="Trên cùng một tập kiểm tra khóa duy nhất 688 câu thật (959 bộ ba), PhoBERT AllSyn đạt 49,67% Strict F1 và 66,73% IoU-50, vượt trội hoàn toàn so với BiLSTM-CRF, Gemma-26B 5-shot và Heuristic."
    )
    y = add_header(s12, "Đợt A: So sánh 10 Mô hình ASTE trên Bộ khóa Duy nhất", section_tag="PHẦN 4 • ĐỢT A",
                   subtitle="Loại bỏ hoàn toàn số liệu trộn split cũ — Đánh giá thống nhất trên test = 688 câu thật sạch (Seed 42)")
    add_picture_fitted(s12, FIG_V2 / "fig_v2_07_dotA_main_aste.png", 0.50, y - 0.02, 12.34, 4.70, border=False)

    # --------------------------------------------------------------------------
    # SLIDE 13: ĐỢT A — CHI TIẾT ABLATION 6 NHÁNH (POS / NEU / NEG)
    # --------------------------------------------------------------------------
    s13 = add_blank_slide(
        prs,
        notes="Bảng Ablation 6 nhánh trên hai họ mô hình triển khai cho thấy dữ liệu tăng cường cải thiện có ý nghĩa thống kê trên PhoBERT (+3,80 điểm, p = 0,0158), nhánh Expert nâng lớp hiếm POS lên tới 39,10%, trong khi BARTpho AllSyn đạt đỉnh họ BARTpho ở 42,80%."
    )
    y = add_header(s13, "Đợt A: Bảng Ablation 6 Cấu hình (POS / NEU / NEG)", section_tag="PHẦN 4 • ABLATION",
                   subtitle="Đánh giá đóng góp từng nguồn tăng cường trên PhoBERT-base-v2 và BARTpho-syllable (Test = 688 câu)")

    headers_ab = ["Mô hình · Cấu hình", "Train", "Dev F1", "Test Strict", "IoU-50", "NEG", "NEU", "POS"]
    rows_ab = [
        ["PhoBERT · Real-only", "5.504", "50,62%", "45,87%", "63,56%", "48,51%", "37,65%", "30,00%"],
        ["PhoBERT · +CDA (POS)", "6.390", "50,63%", "47,76%", "65,36%", "50,72%", "39,39%", "28,79%"],
        ["PhoBERT · +Expert", "7.987", "52,01%", "49,95%", "66,46%", "52,97%", "37,40%", ("39,10%", True, C_SAGE)],
        [("PhoBERT · +AllSyn (:8001)", True), ("11.373", True), ("50,64%", True), ("49,67%", True, C_SAGE), ("66,73%", True), ("52,55%", True), ("40,74%", True), ("33,33%", True)],
        ["BARTpho · Real-only", "5.504", "40,96%", "39,64%", "56,05%", "43,11%", "31,45%", "18,54%"],
        ["BARTpho · +CDA (POS)", "6.390", "43,92%", "40,88%", "57,57%", "44,38%", "30,77%", ("24,69%", True, C_NAVY)],
        [("BARTpho · +AllSyn (:8001)", True), ("11.373", True), ("45,18%", True), ("42,80%", True, C_NAVY), ("58,99%", True), ("47,55%", True), ("29,63%", True), ("17,69%", True)],
    ]
    add_scientific_table(
        s13, 0.54, y + 0.08,
        col_widths=[3.05, 0.90, 0.96, 1.08, 0.98, 0.94, 0.94, 0.94],
        row_heights=[0.44] + [0.45] * 7,
        headers=headers_ab, rows=rows_ab,
        alignments=[PP_ALIGN.LEFT] + [PP_ALIGN.RIGHT] * 7,
        font_size=11.0, header_size=10.8, highlight_rows={3, 6}, group_break_after={3}
    )

    tx, ty, tw, th = add_flat_card(
        s13, 10.50, y + 0.08, 2.30, 3.59,
        title="Quyết định C1",
        fill_rgb=C_BG_CARD, border_rgb=C_BORDER, header_fill=C_NAVY_MID, title_size=13.5
    )
    add_textbox(
        s13, tx - 0.04, ty, tw + 0.08, th,
        "Chọn cặp HA1 AllSyn làm checkpoint vận hành chính thức:\n\n"
        "• PhoBERT AllSyn vượt Real-only +3,80 (p=0,0158).\n\n"
        "• Chênh lệch dev của Expert/Phase4 đều chứa 0 trên Bootstrap.\n\n"
        "• BARTpho AllSyn đạt cao nhất họ BARTpho (42,80%).",
        font_size=11.4, color=C_SLATE, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP
    )

    add_bottom_strip(s13, y + 3.98, [
        ("+3,80 (p=0,0158)", "AllSyn vượt Real-only"),
        ("POS đạt 39,10%", "Đỉnh lớp hiếm (+Expert)"),
        ("Ensemble 49,47%", "Precision 50,38% (≤ PhoBERT)"),
    ])

    # --------------------------------------------------------------------------
    # SLIDE 14: ĐỢT B (2.1–2.2) — 6 PHƯƠNG PHÁP LÀM GIÀU (M0–M6) & SEMEVAL
    # --------------------------------------------------------------------------
    s14 = add_blank_slide(
        prs,
        notes="Trong Bước 2.2, 6 phương pháp làm giàu bảo toàn span M0–M6 đều đạt độ lệch phân bố KS dưới 0,25, 9/10 lượt M1–M5 vượt M0, chất lượng thẩm định người đạt 98,6% và kiểm chứng chéo mã huấn luyện trên SemEval 14res/16res đạt 72,50% và 70,02%."
    )
    y = add_header(s14, "Đợt B (2.1–2.2): 6 Phương pháp Làm giàu Span (M0–M6) & SemEval", section_tag="PHẦN 4 • ĐỢT B",
                   subtitle="Bảng 6 trên test = 688 (KS < 0,25), 3 phép đo chất lượng dữ liệu & đối chứng SemEval 14res/16res")

    headers_m = ["Phương pháp (KS < 0,25)", "Pho Dev", "Pho Test", "Δ M0", "BART Test", "Δ M0"]
    rows_m = [
        ["M0 · Dữ liệu thật sạch (5.504)", "50,62%", "45,87%", "—", "39,64%", "—"],
        ["M1 · Expert lọc (KS 0,2368)", "49,41%", "47,26%", "+1,39", "38,37%", "−1,27"],
        ["M2 · Ngắn 2–6 tok (KS 0,1959)", "48,84%", "48,28%", "+2,41", "40,87%", "+1,23"],
        ["M3 · Entity Swap+MLM (0,1799)", "50,68%", "48,64%", "+2,76", "40,58%", "+0,93"],
        ["M4 · Label-to-Text (KS 0,1214)", "49,95%", ("48,92%", True, C_SAGE), ("+3,05*", True, C_SAGE), "41,40%", "+1,76"],
        ["M5 · Sinh kiểm soát (KS 0,1904)", "49,40%", "48,51%", "+2,63", ("42,21%", True, C_NAVY), ("+2,57", True, C_NAVY)],
        [("M6 · Top chọn Dev (KS 0,14)", True), ("51,99%", True), ("47,94%", True, C_NAVY), ("+2,06", True), ("42,07%", True, C_NAVY), ("+2,42", True)],
    ]
    add_scientific_table(
        s14, 0.54, y + 0.06,
        col_widths=[3.26, 1.00, 1.06, 0.88, 1.12, 0.88],
        row_heights=[0.42] + [0.46] * 7,
        headers=headers_m, rows=rows_m,
        alignments=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
        font_size=10.8, header_size=10.4, highlight_rows={6}, group_break_after={0, 5}
    )

    tx, ty, tw, th = add_flat_card(
        s14, 8.94, y + 0.06, 3.86, 3.64,
        title="Chất lượng Dữ liệu & SemEval",
        fill_rgb=C_BG_CARD, border_rgb=C_BORDER, header_fill=C_NAVY, title_size=13.8
    )
    add_bullets(s14, tx, ty + 0.04, tw, th, [
        ("3 phép đo chất lượng: ", "493/500 (98,6%) M1–M5; 98/100 (98,0%) chấm mù M6; 9.028/9.331 (96,75%) lọc tự động M6."),
        ("9/10 lượt vượt M0: ", "Chọn M6 nghiêm ngặt theo Dev F1; ghi nhận trung thực điểm test M4 & M5."),
        ("SemEval 14res / 16res: ", "XLM-R đạt 72,50% / 70,02%; mT5 đạt 72,05% / 68,03% (khớp miền tham chiếu 71,85% / 70,26%)."),
    ], font_size=11.8, space_after=8.0)

    add_bottom_strip(s14, y + 3.98, [
        ("9/10 vượt M0", "M4 +3,05 · M5 +2,57"),
        ("KS < 0,25", "Đạt cả 11/11 tập tăng cường"),
        ("72,50% / 70,02%", "SemEval 14res/16res (XLM-R)"),
    ])

    # --------------------------------------------------------------------------
    # SLIDE 15: ĐỢT B (2.3) — PHÂN TÍCH LỖI ASTE (E1–E6) & HÌNH 2
    # --------------------------------------------------------------------------
    s15 = add_blank_slide(
        prs,
        notes="Phân tích lỗi đối chứng M0 vs. M6 cho thấy tổng số sự kiện lỗi giảm 11,47% ở PhoBERT và 7,99% ở BARTpho, giảm mạnh nhất ở nhóm E1 (-80 và -49)."
    )
    y = add_header(s15, "Đợt B (2.3): Phân tích Lỗi ASTE (E1–E6) & So sánh M0 vs. M6", section_tag="PHẦN 4 • LỖI ASTE",
                   subtitle="M6 giảm tổng sự kiện lỗi −11,47% (PhoBERT) và −7,99% (BARTpho), mạnh nhất ở nhóm E1 (−80 / −49)")

    add_picture_fitted(s15, FIG_V2 / "fig_v2_08_hinh2_errors.png", 0.54, y + 0.02, 12.26, 2.98, border=True)

    cards_e = [
        ("Giảm tổng lỗi (−11,47% / −7,99%)", C_SAGE,
         "PhoBERT giảm 767 → 679 (−88 sự kiện); BARTpho giảm 788 → 725 (−63). Nhóm E1 giảm mạnh nhất: −80 ở PhoBERT và −49 ở BARTpho."),
        ("Cụm mô tả dài 8+ tok & Dấu phẩy", C_NAVY_MID,
         "Nhóm 8+ token khó nhất (21,3% → 25,0% PhoBERT; 17,4% → 18,2% BARTpho). M6 tăng rõ trên câu có dấu phẩy (+3,4 / +2,7 điểm) và báo chí."),
        ("Lệch biên cụm mô tả (E2 + E3)", C_NAVY,
         "Lệch nhẹ (E2) và lệch nhiều (E3) còn 215 sự kiện (PhoBERT M6) và 242 sự kiện (BARTpho M6) — lý giải khoảng cách ~17 điểm với IoU-50."),
    ]
    for i, (ttl, col, desc) in enumerate(cards_e):
        cx = 0.54 + i * (3.94 + 0.22)
        tx, ty, tw, th = add_flat_card(s15, cx, y + 3.12, 3.94, 1.48, title=ttl,
                                       fill_rgb=C_BG_CARD, border_rgb=C_BORDER, left_accent=col, title_size=13.0)
        add_textbox(s15, tx, ty - 0.02, tw, th, desc, font_size=11.6, color=C_SLATE,
                    align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP)

    # --------------------------------------------------------------------------
    # SLIDE 16: ĐỢT B (2.4 · BẢNG 5) — FULL-SLIDE LARGE FIGURE H1–H6
    # --------------------------------------------------------------------------
    s16 = add_blank_slide(
        prs,
        notes="Bước 2.4 chứng minh bằng số liệu kiểm định thống kê: thay nhãn người của 1.960 câu bằng nhãn LLM+Verifier cục bộ làm Strict F1 giảm mạnh 10,56 điểm ở PhoBERT và 13,17 điểm ở BARTpho với p_Holm = 0,0000."
    )
    y = add_header(s16, "Đợt B (2.4 · Bảng 5): Dữ liệu Gán tay vs. LLM Cục bộ (H1–H6)", section_tag="PHẦN 4 • ĐỐI CHỨNG",
                   subtitle="Huấn luyện đối chứng trên 1.960 ID (1.955 văn bản · Qwen3-4B cục bộ, 0đ API) · Đánh giá trên test = 688 câu thật (Paired Bootstrap 10.000 lượt, Holm m=5)")
    add_picture_fitted(s16, FIG_V2 / "fig_v2_09_dotB_h1_h6.png", 0.50, y - 0.02, 12.34, 4.70, border=False)

    # --------------------------------------------------------------------------
    # SLIDE 17: TẦNG 4 & 5 — REDIS & GIAO DIỆN 7 PHÂN HỆ
    # --------------------------------------------------------------------------
    s17 = add_blank_slide(
        prs,
        notes="Tầng 4 Redis giúp bản đồ tải 2,77 ms và tự chuyển dự phòng JSON trong 98,65 ms khi Redis ngắt; Tầng 5 cung cấp giao diện điều hành 7 phân hệ."
    )
    y = add_header(s17, "Tầng 4 & 5: Kho Đọc Nhanh Redis 7.2 & Giao diện 7 Phân hệ", section_tag="PHẦN 5 • HIỂN THỊ",
                   subtitle="Phản hồi mức mili-giây, chuyển dự phòng 70× khi mất Redis và lọc sạch cảnh báo chưa xác nhận")

    tx, ty, tw, th = add_flat_card(
        s17, 0.54, y + 0.06, 5.95, 3.74,
        title="Tầng 4 — Redis 7.2 (CQRS) & Tự chuyển Dự phòng",
        fill_rgb=C_BG_CARD, border_rgb=C_BORDER, header_fill=C_NAVY, title_size=15.0
    )
    add_bullets(s17, tx, ty + 0.06, tw, th, [
        ("Cấu trúc GEO + ZSET + Hash: ", "Lưu sự kiện 24 giờ trên RAM (256 MB LRU), truy vấn không–thời gian tức thì."),
        ("Snapshot Cache 2 giây: ", "Đáp ứng nhiều người xem đồng thời ở độ trễ trung bình 2,77 ms (Redis: 7,25 ms)."),
        ("Failover nhanh hơn 70 lần: ", "Dò socket TCP 80 ms tự chuyển sang JSON dự phòng trong 98,65 ms (thay vì treo 6,9 giây)."),
        ("Chính sách bản đồ nghiêm ngặt: ", "Chỉ hiển thị điểm ở trạng thái confirmed; 0 điểm rejected lọt lên bản đồ."),
    ], font_size=13.5, space_after=9.0)

    tx2, ty2, tw2, th2 = add_flat_card(
        s17, 6.75, y + 0.06, 6.05, 3.74,
        title="Tầng 5 — Giao diện Điều hành GIS 7 Phân hệ (:8050)",
        fill_rgb=C_WHITE, border_rgb=C_BORDER, header_fill=C_NAVY_MID, title_size=15.0
    )
    add_bullets(s17, tx2, ty2 + 0.06, tw2, th2, [
        ("1. Bản đồ Nhiệt & 2. 168 Phường/Xã: ", "Phân 4 lớp màu rõ ràng, phủ 122 điểm CSGT & xếp hạng theo Nghị quyết 1685."),
        ("3. Diễn biến 6 giờ & 4. Lưu lượng nguồn: ", "Biểu đồ ECharts theo dõi tỷ lệ ngập nặng (NEG) / nước rút (POS) và tốc độ cào."),
        ("5. Dòng tin Hiện trường: ", "Hiển thị nguyên văn tin, bộ ba ASTE từ PhoBERT HA1, xác suất LogReg và nguồn gốc."),
        ("6. Sức khỏe HT & 7. Quản trị Apify: ", "Giám sát Kafka, Redis, 4/4 mô hình AI, SHA-256 OSM và 9 tài khoản MXH."),
    ], font_size=13.5, bullet_color=C_NAVY_MID, space_after=9.0)

    add_bottom_strip(s17, y + 3.98, [
        ("2,77 ms", "Tải dữ liệu bản đồ (Cache 2s)"),
        ("Nhanh hơn 70×", "Dự phòng JSON khi ngắt Redis"),
        ("0 Rejected lọt", "Chỉ hiện cảnh báo đã xác nhận"),
    ])

    # --------------------------------------------------------------------------
    # SLIDE 18: GIAO DIỆN VẬN HÀNH THỰC TẾ
    # --------------------------------------------------------------------------
    s18 = add_blank_slide(
        prs,
        notes="Ảnh chụp trực tiếp giao diện vận hành RadiNet cổng 8050 gồm dòng tin đa nguồn, kết quả AI PhoBERT, xác suất tin cậy và bản đồ nhiệt 4 lớp màu."
    )
    y = add_header(s18, "Giao diện Vận hành Thực tế (Dashboard :8050)", section_tag="PHẦN 5 • DEMO UI",
                   subtitle="Bản đồ nhiệt 4 lớp màu kết hợp dòng tin hiện trường, bộ ba AI PhoBERT HA1 và điều khiển thời gian thực")

    add_picture_fitted(s18, FIG_V1 / "fig_se363_06_dashboard_ui.png", 0.54, y + 0.02, 8.55, 4.62, border=True)

    callouts = [
        ("1. Dòng tin Đa nguồn", "Hợp nhất tức thời phản ánh từ Cổng 1022, VOV, báo chí, YouTube, TikTok và Facebook."),
        ("2. Bộ ba AI & LogReg", "Mỗi thẻ hiển thị địa điểm, mức ngập do PhoBERT HA1 trích và mức tin cậy hiệu chuẩn."),
        ("3. Bản đồ 4 Lớp màu", "Phân biệt rõ tuyến đường (đỏ), phường/xã (tím), Cổng 1022 (xanh) và 122 CSGT (vàng)."),
        ("4. Tương tác & Giám sát", "Nút cào tin tức thời, định vị 'Quanh tôi', chuyển Live/Mô phỏng và phím tắt 1–7."),
    ]
    for i, (ct, cd) in enumerate(callouts):
        cy = y + 0.04 + i * 1.15
        accent = C_NAVY if i % 2 == 0 else C_NAVY_MID
        tx, ty, tw, th = add_flat_card(s18, 9.28, cy, 3.52, 1.05, title=ct, fill_rgb=C_BG_CARD,
                                       border_rgb=C_BORDER, left_accent=accent, title_size=13.4)
        add_textbox(s18, tx, ty - 0.04, tw, 0.54, cd, font_size=11.8, color=C_SLATE, align=PP_ALIGN.LEFT)

    # --------------------------------------------------------------------------
    # SLIDE 19: ĐO HIỆU NĂNG HẠ TẦNG BIG DATA & DEMO 30/12 (FULL-SLIDE LARGE)
    # --------------------------------------------------------------------------
    s19 = add_blank_slide(
        prs,
        notes="Biểu đồ đo kiểm tốc độ phản hồi các tầng, failover 70×, tải đột biến 1.230 và tải bền bỉ 1.530 đều đạt 0 trùng, toàn luồng HA1 355/355 bài qua AI, và kiểm thử trực tiếp Docker ngày 30/12 nạp 335 cụm lên bản đồ."
    )
    y = add_header(s19, "Đo Hiệu năng Hạ tầng Big Data, Chịu tải & Demo Docker 30/12", section_tag="PHẦN 5 • HIỆU NĂNG",
                   subtitle="Tốc độ phục vụ mức mili-giây, phục hồi Crash-Replay 100%, 153/154 kiểm thử đơn vị và Live E2E 30/12")
    add_picture_fitted(s19, FIG_V2 / "fig_v2_05_system_latency.png", 0.50, y - 0.02, 12.34, 4.70, border=False)

    # --------------------------------------------------------------------------
    # SLIDE 20: KIỂM ĐỊNH ĐỊNH VỊ 3 VÙNG (T-A1) & VERACITY LOGREG (FULL-SLIDE LARGE)
    # --------------------------------------------------------------------------
    s20 = add_blank_slide(
        prs,
        notes="Biểu đồ chuyên biệt tổng hợp kết quả kiểm định mở rộng Định vị 3 cụm TP.HCM đạt 90% trên 150 mẫu độc lập (28 -> 0 ca nhảy xa) và Hồi quy Logistic tăng F1 Veracity lên 95,43% (Lượt 3 độc lập đạt 86,96%)."
    )
    y = add_header(s20, "Tổng hợp Kiểm định Định vị Mở rộng (T-A1) & Veracity (T-A2 / v8)", section_tag="PHẦN 5 • KIỂM ĐỊNH",
                   subtitle="Phân biệt rõ bộ phát triển và mẫu mới độc lập — Triệt tiêu 28 → 0 ca nhảy xa & giảm 26 báo nhầm")
    add_picture_fitted(s20, FIG_V2 / "fig_v2_06_geo_veracity.png", 0.50, y - 0.02, 12.34, 4.70, border=False)

    # --------------------------------------------------------------------------
    # SLIDE 21: KẾT LUẬN, HẠN CHẾ TRUNG THỰC & HƯỚNG PHÁT TRIỂN
    # --------------------------------------------------------------------------
    s21 = add_blank_slide(
        prs,
        notes="Tổng kết 4 thành tựu cốt lõi đạt được cùng đánh giá trung thực 3 hạn chế hiện tại và định hướng phát triển tiếp theo của dự án."
    )
    y = add_header(s21, "Kết luận, Hạn chế Trung thực & Hướng Phát triển", section_tag="PHẦN 5 • TỔNG KẾT",
                   subtitle="Tổng hợp 4 đóng góp chính đạt được và đánh giá khách quan những giới hạn cần tiếp tục cải tiến")

    tx1, ty1, tw1, th1 = add_flat_card(
        s21, 0.54, y + 0.06, 6.00, 4.44,
        title="4 Thành tựu Cốt lõi Đạt được",
        fill_rgb=C_BG_CARD, border_rgb=C_BORDER, header_fill=C_NAVY, title_size=15.6
    )
    add_bullets(s21, tx1, ty1 + 0.08, tw1, th1, [
        ("Hệ thống Big Data 5 tầng hoàn chỉnh: ", "Kafka–PySpark–Delta–Redis–Dashboard chạy ổn định (0 trùng, phục hồi 100%, failover 70×, 153/154 test)."),
        ("Kho dữ liệu RadiNet v2.0 Clean chuẩn mực: ", "12.749 câu, quy trình 4 giai đoạn, IAA R4 85,80% (IoU-50 92,61%), Expert QC 2,50%, 0 rò rỉ."),
        ("Chứng minh khoa học Đợt A & Đợt B: ", "PhoBERT AllSyn 49,67% (vượt Gemma-26B +26,24); H1−H3 = +10,56/+13,17 khẳng định giá trị nhãn người."),
        ("Định vị 3 vùng & Veracity hiệu chuẩn: ", "28 → 0 ca nhảy xa (90% mẫu độc lập); LogReg nâng F1 lên 95,43% (3 FP), bản v8 L3 đạt 86,96%."),
    ], font_size=13.2, bullet_color=C_NAVY, space_after=10.5)

    tx2, ty2, tw2, th2 = add_flat_card(
        s21, 6.80, y + 0.06, 6.00, 4.44,
        title="Hạn chế Trung thực & Hướng Phát triển",
        fill_rgb=C_WHITE, border_rgb=C_BORDER, header_fill=C_NAVY_MID, title_size=15.6
    )
    add_bullets(s21, tx2, ty2 + 0.08, tw2, th2, [
        ("Độ trễ bổ sung ảnh/video trên CPU (~4,95s): ", "Đã đẩy chạy nền (0,106s lên bản đồ), cần tách worker GPU riêng để tăng thông lượng khi mưa lớn."),
        ("Khoảng cách Strict F1 (49,67%) vs. IoU-50 (66,73%): ", "Cụm mô tả dài ≥8 token vẫn dễ lệch biên 1–2 từ → cải tiến chuẩn hóa span và giải mã ranh giới."),
        ("Độ phủ vị trí trên nguồn video ngắn (TikTok): ", "Xây dựng tập gán nhãn đa phương tiện thực tế và mở rộng nguồn dữ liệu mở chính thức."),
        ("Dự báo ngập sớm 30–60 phút & Công bố: ", "Kết nối camera giao thông TP.HCM + radar mưa và hoàn thiện bản thảo bài báo NCKH."),
    ], font_size=13.2, bullet_color=C_NAVY_MID, space_after=10.5)

    # --------------------------------------------------------------------------
    # SLIDE 22: CẢM ƠN & HỎI ĐÁP / DEMO TRỰC TIẾP
    # --------------------------------------------------------------------------
    s22 = add_blank_slide(
        prs,
        notes="Phần trình bày của Nhóm 9 đến đây là kết thúc. Xin trân trọng cảm ơn quý thầy cô và các bạn đã lắng nghe. Nhóm rất mong nhận được câu hỏi góp ý và xin phép sẵn sàng trình diễn trực tiếp hệ thống RadiNet v2.0!"
    )
    add_flat_card(s22, 1.05, 1.66, 11.23, 4.50, fill_rgb=C_BG_CARD, border_rgb=C_BORDER_DK)
    tbar = s22.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.05), Inches(1.66), Inches(11.23), Inches(0.10))
    disable_shadow(tbar)
    tbar.fill.solid()
    tbar.fill.fore_color.rgb = C_NAVY
    tbar.line.fill.background()

    add_textbox(
        s22, 1.35, 2.08, 10.63, 1.32,
        "CẢM ƠN QUÝ THẦY CÔ VÀ CÁC BẠN\nĐÃ LẮNG NGHE!",
        font_size=35, bold=True, color=C_NAVY
    )

    qa = s22.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(3.25), Inches(3.62), Inches(6.83), Inches(0.56))
    disable_shadow(qa)
    qa.fill.solid()
    qa.fill.fore_color.rgb = C_NAVY_MID
    qa.line.fill.background()
    add_textbox(s22, 3.25, 3.62, 6.83, 0.56,
                "Q & A   •   HỎI ĐÁP & DEMO TRỰC TIẾP HỆ THỐNG RADINET v2.0",
                font_size=14.4, bold=True, color=C_WHITE)

    add_textbox(
        s22, 1.45, 4.50, 10.43, 0.42,
        "Nhóm 9  —  Trần Minh Thuận (24521746)  •  Phan Huỳnh Hưng (24520623)",
        font_size=15.5, bold=True, color=C_SLATE_DK
    )
    add_textbox(
        s22, 1.45, 4.98, 10.43, 0.42,
        "GitHub: github.com/SE363-HVT/urban-flood-monitor   |   HF Checkpoints: RyanWithIT/radinet-v2-ha-checkpoints",
        font_size=12.6, color=C_SLATE
    )
    add_textbox(
        s22, 1.45, 5.42, 10.43, 0.36,
        "Đồ án SE363.R11 – Khoa Công nghệ Phần mềm, Trường ĐH Công nghệ Thông tin (UIT, ĐHQG-HCM)",
        font_size=12.0, italic=True, color=C_MUTED
    )


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    prs = Presentation(str(TEMPLATE_PPTX))
    clear_existing_slides(prs)
    build_slides(prs)
    prs.save(str(OUT_PPTX))
    print(f"[OK] Saved upgraded UIT SE363 Final Defense Slides v2: {OUT_PPTX} ({OUT_PPTX.stat().st_size:,} bytes, {len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
