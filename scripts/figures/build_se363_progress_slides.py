#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/figures/build_se363_progress_slides.py
--------------------------------------------------------------------------------
Builds the concise, large-font, easy-to-present 8-slide UIT SE363.R11 Progress
Report deck on top of the official UIT Blue PowerPoint template:
  Input:  D:\\SE363_RAWDATA\\A. UIT Slide Mau Blue.pptx
  Output: D:\\SE363_RAWDATA\\documents\\se363_final_report\\SE363.R11_Nhom9_Slide_BaoCaoTienDo_RadiNet.pptx

Focus:
  - System engineering (5-layer Big Data + Multimodal AI + GIS Dashboard) is
    100% complete and running stably.
  - Current active workstream: standardizing the Vietnamese Flood ASTE dataset
    & 4-round blind IAA protocol to international paper standards, then
    retraining & hot-swapping the updated weights into the ready AI service.
"""

from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT_DIR = Path(__file__).resolve().parents[2]
TEMPLATE_PPTX = ROOT_DIR / "A. UIT Slide Mau Blue.pptx"
OUT_DIR = ROOT_DIR / "documents" / "se363_final_report"
FIG_DIR = OUT_DIR / "figures"
OUT_PPTX = OUT_DIR / "SE363.R11_Nhom9_Slide_BaoCaoTienDo_RadiNet.pptx"

# Consistent Academic UIT Steel-Navy & Neutral Slate Palette
C_NAVY = RGBColor(0x1E, 0x3A, 0x5F)
C_NAVY_MID = RGBColor(0x36, 0x5B, 0x85)
C_SLATE_DK = RGBColor(0x1E, 0x29, 0x3B)
C_SLATE = RGBColor(0x33, 0x41, 0x55)
C_MUTED = RGBColor(0x64, 0x74, 0x8B)
C_BG_TINT = RGBColor(0xF1, 0xF5, 0xF9)
C_BG_CARD = RGBColor(0xF8, 0xFA, 0xFC)
C_BG_ICE = RGBColor(0xEE, 0xF2, 0xF6)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
C_BORDER_DK = RGBColor(0x94, 0xA3, 0xB8)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_SAGE = RGBColor(0x2F, 0x5D, 0x50)
C_OCHRE = RGBColor(0x8C, 0x62, 0x26)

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
                bold: bool = False, color=C_SLATE_DK, align=PP_ALIGN.CENTER):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = FONT_MAIN
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.color.rgb = color
    return tb


def add_header(slide, title: str, subtitle: str = "", section_tag: str = ""):
    y_top = 1.12
    x_title = 0.54
    w_title = 12.25
    if section_tag:
        tag = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.54), Inches(y_top + 0.04), Inches(2.00), Inches(0.32))
        disable_shadow(tag)
        tag.fill.solid()
        tag.fill.fore_color.rgb = C_BG_ICE
        tag.line.color.rgb = C_NAVY
        tag.line.width = Pt(1.0)
        add_textbox(slide, 0.54, y_top + 0.04, 2.00, 0.32, section_tag, font_size=10.5, bold=True, color=C_NAVY)
        x_title = 2.68
        w_title = 10.12

    add_textbox(slide, x_title, y_top - 0.02, w_title, 0.44, title, font_size=22.0, bold=True, color=C_NAVY, align=PP_ALIGN.LEFT)

    if subtitle:
        add_textbox(slide, 0.54, y_top + 0.43, 12.25, 0.28, subtitle, font_size=12.5, bold=False, color=C_MUTED, align=PP_ALIGN.LEFT)
        y_line = y_top + 0.74
    else:
        y_line = y_top + 0.48

    rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.54), Inches(y_line), Inches(12.26), Inches(0.022))
    disable_shadow(rule)
    rule.fill.solid()
    rule.fill.fore_color.rgb = C_NAVY
    rule.line.fill.background()
    return y_line + 0.14


def add_flat_card(slide, x, y, w, h, title: str = "", fill_rgb=C_WHITE,
                  border_rgb=C_BORDER, header_fill=None, left_accent=None, title_size: float = 15.0):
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

    cx = x + (0.22 if left_accent else 0.18)
    cw = w - (0.38 if left_accent else 0.34)
    cy = y + 0.14

    if header_fill and title:
        hdr = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.46))
        disable_shadow(hdr)
        hdr.fill.solid()
        hdr.fill.fore_color.rgb = header_fill
        hdr.line.fill.background()
        htf = hdr.text_frame
        htf.word_wrap = True
        htf.vertical_anchor = MSO_ANCHOR.MIDDLE
        htf.margin_left = htf.margin_right = Inches(0.14)
        hp = htf.paragraphs[0]
        hp.alignment = PP_ALIGN.CENTER
        hr = hp.add_run()
        hr.text = title
        hr.font.name = FONT_MAIN
        hr.font.size = Pt(title_size)
        hr.font.bold = True
        hr.font.color.rgb = C_WHITE if header_fill in (C_NAVY, C_SLATE_DK, C_NAVY_MID, C_SAGE, C_OCHRE) else C_NAVY
        cy = y + 0.56
    elif title:
        tb = slide.shapes.add_textbox(Inches(cx), Inches(y + 0.12), Inches(cw), Inches(0.38))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = title
        r.font.name = FONT_MAIN
        r.font.size = Pt(title_size)
        r.font.bold = True
        r.font.color.rgb = left_accent if left_accent else C_NAVY
        cy = y + 0.54

    return cx, cy, cw, (y + h - cy - 0.10)


def add_bullets(slide, x, y, w, h, items: list[tuple[str, str]], font_size: float = 13.8,
                bullet_color=C_NAVY, space_after: float = 10.0):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)

    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.20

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


def add_bottom_strip(slide, y: float, items: list[tuple[str, str]]):
    n = len(items)
    gap = 0.20
    total_w = 12.26
    w = (total_w - gap * (n - 1)) / n
    for i, (k, v) in enumerate(items):
        x = 0.54 + i * (w + gap)
        box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.56))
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
        r1.font.size = Pt(13.2)
        r1.font.bold = True
        r1.font.color.rgb = C_NAVY
        r2 = p.add_run()
        r2.text = v
        r2.font.name = FONT_MAIN
        r2.font.size = Pt(12.0)
        r2.font.color.rgb = C_SLATE


def build_progress_slides(prs: Presentation):
    # --------------------------------------------------------------------------
    # SLIDE 1: TRANG BÌA BÁO CÁO TIẾN ĐỘ
    # --------------------------------------------------------------------------
    s1 = add_blank_slide(
        prs,
        notes="Kính chào thầy Đỗ Trọng Hợp và thầy Nguyễn Ngọc Quí. Nhóm 9 xin báo cáo ngắn gọn tiến độ đồ án SE363.R11 – Hệ thống RadiNet. Hiện phần hệ thống Big Data, AI và bản đồ đã hoàn thiện 100% và chạy ổn định; nhóm đang tập trung chuẩn hóa quy trình gán nhãn dữ liệu theo chuẩn bài báo quốc tế."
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
        font_size=27.0, bold=True, color=C_NAVY
    )
    add_textbox(
        s1, 0.95, 3.56, 11.43, 0.44,
        "Hệ thống Kỹ thuật Hoàn thiện 100%  •  Đang Chuẩn hóa Bộ Dữ liệu AI Chuẩn Bài báo Quốc tế",
        font_size=14.5, bold=False, color=C_NAVY_MID
    )

    add_flat_card(s1, 0.90, 4.24, 11.53, 2.18, fill_rgb=C_BG_CARD, border_rgb=C_BORDER_DK)
    add_bullets(
        s1, 1.12, 4.48, 5.70, 1.78,
        [
            ("Khoa: ", "Công nghệ Phần mềm – UIT, ĐHQG-HCM"),
            ("Môn học: ", "SE363.R11 – Phát triển ứng dụng dữ liệu lớn"),
            ("GVHD: ", "TS. Đỗ Trọng Hợp, ThS. Nguyễn Ngọc Quí"),
            ("Tiến độ tổng thể: ", "~90% (Hệ thống xong • Đang chốt Dataset chuẩn)"),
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
    # SLIDE 2: TỔNG QUAN TIẾN ĐỘ DỰ ÁN (~90%)
    # --------------------------------------------------------------------------
    s2 = add_blank_slide(
        prs,
        notes="Nhìn tổng thể 6 hạng mục chính của đồ án: toàn bộ 4 hạng mục kỹ thuật từ thu thập, Kafka, PySpark, Delta Lake, bản đồ ngoại tuyến, AI 2 nhánh đến giao diện web và kiểm thử chịu tải đều đã đạt 100%. Nhóm chỉ còn hoàn thiện quy trình chuẩn hóa tập dữ liệu chuẩn khoa học để phục vụ viết paper và cập nhật lại trọng số AI."
    )
    y = add_header(s2, "Tổng quan Tiến độ Thực hiện Đồ án (~90%)", section_tag="TIẾN ĐỘ CHUNG",
                   subtitle="Toàn bộ 5 tầng hệ thống đã hoàn tất vận hành ổn định; tập trung hoàn thiện chuẩn hóa Dataset cho bài báo")

    rows = [
        ("1. Tầng Thu thập & Hàng đợi", "5 nguồn miễn phí (16 luồng) + Apify Pool + Kafka 4.3.1 KRaft + DLQ/Spool", 100, "Hoàn thành", C_SAGE),
        ("2. Xử lý Luồng, Lakehouse & GIS", "PySpark + Delta Lake chống trùng + Bản đồ OSM ngoại tuyến (88.012 đường)", 100, "Hoàn thành", C_SAGE),
        ("3. Dịch vụ AI 2 Nhánh & Chống tin giả", "PhoBERT + CLIP + PhoWhisper + BARTpho (4/4 active) + Xác thực 3 tầng", 100, "Hoàn thành", C_SAGE),
        ("4. Giao diện 7 Phân hệ & Kiểm thử", "Bản đồ 4 lớp màu + 122 CSGT + Redis Failover + 70/70 test & chịu tải", 100, "Hoàn thành", C_SAGE),
        ("5. Chuẩn hóa Dataset Chuẩn Paper", "Tiêu chí Anti-Greedy v2.1 + 4 vòng gán nhãn mù song song 2 người (IAA)", 60, "Đang thực hiện", C_OCHRE),
        ("6. Huấn luyện lại AI & Cắm nóng", "Tinh chỉnh lại PhoBERT/BARTpho trên bộ Gold mới & nạp trực tiếp cổng 8001", 20, "Kế hoạch 2 tuần", C_NAVY_MID),
    ]

    row_h = 0.62
    gap_y = 0.08
    for i, (name, desc, pct, status, col) in enumerate(rows):
        ry = y + 0.04 + i * (row_h + gap_y)
        bg = C_WHITE if i % 2 == 0 else C_BG_CARD
        add_flat_card(s2, 0.54, ry, 12.26, row_h, fill_rgb=bg, border_rgb=C_BORDER, left_accent=col)
        add_textbox(s2, 0.72, ry + 0.04, 3.60, 0.28, name, font_size=13.0, bold=True, color=C_SLATE_DK, align=PP_ALIGN.LEFT)
        add_textbox(s2, 0.72, ry + 0.31, 6.75, 0.26, desc, font_size=11.0, bold=False, color=C_SLATE, align=PP_ALIGN.LEFT)

        # Progress bar
        bx, bw = 7.62, 2.80
        trk = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(bx), Inches(ry + 0.21), Inches(bw), Inches(0.20))
        disable_shadow(trk)
        trk.fill.solid()
        trk.fill.fore_color.rgb = C_BG_TINT
        trk.line.color.rgb = C_BORDER
        trk.line.width = Pt(0.6)
        fil = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(bx), Inches(ry + 0.21), Inches(bw * (pct / 100.0)), Inches(0.20))
        disable_shadow(fil)
        fil.fill.solid()
        fil.fill.fore_color.rgb = col
        fil.line.fill.background()

        add_textbox(s2, 10.50, ry + 0.14, 0.72, 0.34, f"{pct}%", font_size=12.5, bold=True, color=col, align=PP_ALIGN.RIGHT)
        pill = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(11.30), Inches(ry + 0.15), Inches(1.36), Inches(0.32))
        disable_shadow(pill)
        pill.fill.solid()
        pill.fill.fore_color.rgb = col
        pill.line.fill.background()
        add_textbox(s2, 11.30, ry + 0.15, 1.36, 0.32, status, font_size=10.5, bold=True, color=C_WHITE)

    add_bottom_strip(s2, y + 4.30, [
        ("4 / 4 Tầng Kỹ thuật", "Vận hành thực tế 100%"),
        ("Mục tiêu 2 tuần", "Chốt Dataset Gold & AI mới"),
        ("Sẵn sàng Demo", "Live & Mô phỏng 3.818 tin"),
    ])

    # --------------------------------------------------------------------------
    # SLIDE 3: PHẦN HỆ THỐNG ĐÃ HOÀN THIỆN & KIỂM CHỨNG
    # --------------------------------------------------------------------------
    s3 = add_blank_slide(
        prs,
        notes="Đây là tóm tắt các kết quả kỹ thuật mà hệ thống RadiNet đã hoàn tất và kiểm chứng thực tế trên cụm Docker: kiến trúc 5 tầng thông suốt, 4 mô hình AI đều hoạt động thật nội bộ, bản đồ ngoại tuyến sai số 0 mét và chịu tải 0 bản ghi trùng."
    )
    y = add_header(s3, "Phần Hệ thống Đã Hoàn thiện & Kiểm chứng (100%)", section_tag="ĐÃ HOÀN THÀNH",
                   subtitle="Đường ống Big Data 5 tầng, dịch vụ AI 4 mô hình và giao diện điều hành đã chạy ổn định trên Docker")

    cards = [
        ("1. Đường ống Big Data Bền vững", C_NAVY, [
            ("Thu thập & Hàng đợi: ", "5 nguồn miễn phí (16 luồng) + Mô phỏng 3.818 tin đổ qua Kafka KRaft."),
            ("Chống mất & chống trùng: ", "PySpark Checkpoint + Delta Lake đạt 0 bản ghi trùng qua test tải 1.530 sự kiện."),
            ("Đọc nhanh & Dự phòng: ", "Redis đọc bản đồ 2,8 ms; mất Redis tự chuyển tệp dự phòng trong 98,7 ms."),
        ]),
        ("2. Bản đồ Ngoại tuyến & AI Đa phương thức", C_NAVY_MID, [
            ("Định vị ngoại tuyến (47,4 MB): ", "Phủ 88.012 đường, 168 phường/xã mới (NQ 1685) & 122 điểm CSGT, sai số 0 m."),
            ("AI 2 nhánh hoạt động 4/4: ", "PhoBERT (~35 ms) cho chữ; CLIP + PhoWhisper + BARTpho cho ảnh/video."),
            ("Chống tin giả 3 tầng: ", "40% AI + 35% mưa thực tế / 39 điểm triều cường + 25% đồng thuận cộng đồng."),
        ]),
    ]
    w2, g2 = 6.00, 0.26
    for idx, (ttl, col, buls) in enumerate(cards):
        cx = 0.54 + idx * (w2 + g2)
        tx, ty, tw, th = add_flat_card(s3, cx, y + 0.08, w2, 3.74, title=ttl,
                                       fill_rgb=C_BG_CARD if idx == 0 else C_WHITE,
                                       border_rgb=C_BORDER, header_fill=col, title_size=15.0)
        add_bullets(s3, tx, ty + 0.08, tw, th, buls, font_size=13.5, bullet_color=col, space_after=11.0)

    add_bottom_strip(s3, y + 4.02, [
        ("4 / 4 Mô hình AI", "Nạp nội bộ ~5s, chạy thật"),
        ("0 Bản ghi trùng", "Tải cao & phục hồi 100%"),
        ("70 / 70 Kiểm thử", "Toàn bộ test tự động đạt"),
    ])

    # --------------------------------------------------------------------------
    # SLIDE 4: MINH CHỨNG GIAO DIỆN VẬN HÀNH THỰC TẾ
    # --------------------------------------------------------------------------
    s4 = add_blank_slide(
        prs,
        notes="Đây là ảnh chụp mới nhất của giao diện RadiNet đang chạy thật: toàn bộ icon đã chuẩn hóa sang vector chuyên nghiệp, dòng tin hiển thị trực tiếp bộ ba AI PhoBERT trích từ văn bản và bản đồ phân biệt rõ 4 lớp màu đỏ, tím, xanh dương và vàng cam."
    )
    y = add_header(s4, "Minh chứng Hệ thống Đang Vận hành Thực tế", section_tag="DEMO HIỆN TẠI",
                   subtitle="Giao diện điều hành 7 phân hệ (bản chuẩn hóa icon Lucide, 4 lớp màu bản đồ & AI PhoBERT chạy thật)")

    add_picture_fitted(s4, FIG_DIR / "fig_se363_06_dashboard_ui.png", 0.54, y + 0.04, 8.58, 4.62, border=True)

    callouts = [
        ("1. Đã Chạy Thông suốt", "Kafka KRaft, PySpark, Redis và 4/4 mô hình AI đều đã kết nối xanh ONLINE."),
        ("2. Bộ ba AI Trích trực tiếp", "PhoBERT bóc đúng cụm địa điểm & mức ngập ngay trên thẻ tin và popup bản đồ."),
        ("3. Rõ ràng 4 Lớp màu", "Tách bạch điểm tuyến đường (đỏ), phường/xã (tím), Cổng 1022 (xanh) & 122 CSGT (vàng)."),
    ]
    for i, (ct, cd) in enumerate(callouts):
        cy = y + 0.08 + i * 1.54
        accent = C_NAVY if i % 2 == 0 else C_NAVY_MID
        tx, ty, tw, th = add_flat_card(s4, 9.30, cy, 3.50, 1.38, title=ct, fill_rgb=C_BG_CARD,
                                       border_rgb=C_BORDER, left_accent=accent, title_size=13.5)
        add_textbox(s4, tx, ty - 0.02, tw, 0.72, cd, font_size=12.0, color=C_SLATE, align=PP_ALIGN.LEFT)

    # --------------------------------------------------------------------------
    # SLIDE 5: TRỌNG TÂM ĐANG HOÀN THIỆN — CHUẨN HÓA DATASET CHUẨN PAPER
    # --------------------------------------------------------------------------
    s5 = add_blank_slide(
        prs,
        notes="Lý do nhóm tiếp tục hoàn thiện thêm quy trình bộ dữ liệu: vì nhóm định hướng phát triển đồ án thành bài báo khoa học chất lượng cao. Do đó, nhóm đang chuẩn hóa lại quy trình gán nhãn theo đúng phương pháp đối sánh với 4 bài báo quốc tế, sử dụng cỡ mẫu chuẩn N=100 mỗi vòng và đo độ đồng thuận mù giữa 2 người gán nhãn."
    )
    y = add_header(s5, "Trọng tâm Đang Hoàn thiện: Chuẩn hóa Bộ Dữ liệu AI", section_tag="ĐANG TRIỂN KHAI",
                   subtitle="Nâng chuẩn quy trình gán nhãn dữ liệu ngập tiếng Việt đáp ứng tiêu chuẩn công bố bài báo quốc tế")

    tx, ty, tw, th = add_flat_card(
        s5, 0.54, y + 0.08, 6.00, 3.74,
        title="Vì sao Cần Chuẩn hóa lại Quy trình Dataset?",
        fill_rgb=C_BG_CARD, border_rgb=C_BORDER, header_fill=C_NAVY, title_size=15.0
    )
    add_bullets(s5, tx, ty + 0.08, tw, th, [
        ("Định hướng bài báo khoa học: ", "Cần bằng chứng khoa học rõ ràng về quy trình gán nhãn và độ đồng thuận người gán (IAA)."),
        ("Chuẩn hóa ranh giới cụm từ: ", "Khắc phục tình trạng cắt cụm quá dài bằng bộ quy tắc Anti-Greedy v2.1 neo chặt địa điểm."),
        ("Tách sạch tin nhiễu thực tế: ", "Quy định rõ các câu hỏi chung chung / không ngập trả nhãn rỗng để giảm báo động giả."),
        ("Đối sánh 4 bài báo quốc tế: ", "Tham chiếu trực tiếp UIT-ViSD4SA, Vi-AbSQA, Polish-ASTE và EmoGRACE."),
    ], font_size=13.2, space_after=9.0)

    tx2, ty2, tw2, th2 = add_flat_card(
        s5, 6.80, y + 0.08, 6.00, 3.74,
        title="Quy trình Gán nhãn Mù 4 Vòng (Đang Thực hiện)",
        fill_rgb=C_WHITE, border_rgb=C_BORDER, header_fill=C_OCHRE, title_size=15.0
    )
    add_bullets(s5, tx2, ty2 + 0.08, tw2, th2, [
        ("Gán nhãn mù song song 2 người: ", "2 thành viên gán độc lập cùng tập mẫu, hoàn toàn không thấy nhãn của nhau."),
        ("Cỡ mẫu chuẩn hóa đều nhau: ", "Mỗi vòng kiểm định chọn đồng nhất N = 100 câu theo góp ý của giảng viên hướng dẫn."),
        ("Đo đồng thuận khách quan: ", "Tính đồng thuận chặt theo cụm từ (Pairwise Span-F1) và hệ số thống kê (Cohen's κ)."),
        ("Cổng dừng & Hậu kiểm: ", "Đạt ngưỡng IAA ở vòng R4 và hậu kiểm chéo chuyên gia 200 câu (< 5% sửa lỗi)."),
    ], font_size=13.2, bullet_color=C_OCHRE, space_after=9.0)

    add_bottom_strip(s5, y + 4.02, [
        ("Anti-Greedy v2.1", "Quy tắc gán nhãn chuẩn hóa"),
        ("N = 100 / vòng", "Cỡ mẫu cân bằng 4 vòng"),
        ("4 Bài báo gốc", "Đối chiếu trực tiếp chuẩn quốc tế"),
    ])

    # --------------------------------------------------------------------------
    # SLIDE 6: HẠ TẦNG & CÔNG CỤ HỖ TRỢ CHUẨN HÓA DATASET ĐÃ SẴN SÀNG
    # --------------------------------------------------------------------------
    s6 = add_blank_slide(
        prs,
        notes="Để đẩy nhanh quá trình gán nhãn trong 2 tuần tới mà vẫn đảm bảo chặt chẽ, nhóm đã viết sẵn toàn bộ công cụ tự động: chia hàng đợi gán nhãn mù riêng cho 2 người, công cụ tính tự động độ đồng thuận IAA sau từng vòng và bộ kiểm toán chống rò rỉ dữ liệu."
    )
    y = add_header(s6, "Công cụ Chuẩn hóa & Kiểm toán Dataset Đã Sẵn sàng", section_tag="HẠ TẦNG DỮ LIỆU",
                   subtitle="Tự động hóa khâu phân chia mẫu, đo đồng thuận và kiểm tra chất lượng để đảm bảo tiến độ 2 tuần")

    cols = [
        ("1. Hàng đợi Mù 2 Người", "Phân tách Độc lập", C_NAVY, [
            ("Thư mục riêng từng vòng: ", "Tự động xuất mẫu cho 2 người gán độc lập theo từng vòng kiểm định."),
            ("Ưu tiên mẫu khó: ", "Lọc sẵn 1.432 mẫu ưu tiên cần rà soát ranh giới ngập & câu nhiễu."),
            ("Giảm sai sót thao tác: ", "Kiểm tra định dạng nhãn tự động trước khi đưa vào tính điểm."),
        ]),
        ("2. Tự động Đo Đồng thuận", "Đánh giá IAA Nhanh", C_NAVY_MID, [
            ("Chấm điểm sau mỗi vòng: ", "Tự động tính tỷ lệ khớp tuyệt đối bộ ba và phân tích lỗi lệch ranh giới."),
            ("Xuất danh sách bất đồng: ", "Tách riêng các câu 2 người gán khác nhau để họp thống nhất trọng tài."),
            ("Lưu vết lịch sử minh bạch: ", "Ghi nhận đầy đủ tiến trình cải thiện độ đồng thuận qua 4 vòng."),
        ]),
        ("3. Kiểm toán Chống Rò rỉ", "Đảm bảo Công bằng", C_SAGE, [
            ("Tập kiểm tra 100% câu thật: ", "Không đưa câu tăng cường vào tập đánh giá mô hình."),
            ("Khử trùng lặp xuyên tập: ", "Loại bỏ hoàn toàn cặp câu gần trùng giữa tập học và tập kiểm tra."),
            ("Sẵn sàng cắm nóng AI: ", "Định dạng xuất khớp sẵn với kịch bản huấn luyện PhoBERT & BARTpho."),
        ]),
    ]
    w3, g3 = 3.94, 0.22
    for idx, (ttl, sub, col, buls) in enumerate(cols):
        cx = 0.54 + idx * (w3 + g3)
        tx, ty, tw, th = add_flat_card(s6, cx, y + 0.08, w3, 3.74, title=ttl,
                                       fill_rgb=C_WHITE if idx == 1 else C_BG_CARD,
                                       border_rgb=C_BORDER, header_fill=col, title_size=14.8)
        add_textbox(s6, tx, ty - 0.04, tw, 0.28, sub, font_size=11.5, bold=True, color=C_MUTED, align=PP_ALIGN.LEFT)
        add_bullets(s6, tx, ty + 0.28, tw, th - 0.28, buls, font_size=12.8, bullet_color=col, space_after=9.0)

    add_bottom_strip(s6, y + 4.02, [
        ("1.432 Mẫu ưu tiên", "Sẵn hàng đợi chuẩn hóa"),
        ("Tự động đo IAA", "Tính điểm & tách bất đồng"),
        ("Cắm nóng AI", "Không cần sửa pipeline"),
    ])

    # --------------------------------------------------------------------------
    # SLIDE 7: KẾ HOẠCH HOÀN THIỆN TRONG 2 TUẦN TỚI
    # --------------------------------------------------------------------------
    s7 = add_blank_slide(
        prs,
        notes="Nhóm đã lên lộ trình rõ ràng cho 2 tuần tiếp theo gồm 4 mốc chính: chốt bộ dữ liệu chuẩn trong tuần 1, huấn luyện và đánh giá lại mô hình AI đầu tuần 2, nạp trực tiếp trọng số mới vào hệ thống RadiNet mà không cần sửa pipeline, và hoàn thiện báo cáo cùng bài báo nghiên cứu."
    )
    y = add_header(s7, "Kế hoạch Hoàn thiện Trong 2 Tuần Tới", section_tag="LỘ TRÌNH",
                   subtitle="4 mốc triển khai rõ ràng để hoàn tất chuẩn hóa Dataset, nâng cấp mô hình AI và nghiệm thu cuối kỳ")

    steps = [
        ("MỐC 1 • NGÀY 1 – 5", "Hoàn tất Gán nhãn Mù\n& Chốt Bộ Gold", C_NAVY,
         "• Hoàn thành 4 vòng gán nhãn mù (N = 100/vòng) và trọng tài ca bất đồng.\n"
         "• Đạt ngưỡng đồng thuận mục tiêu và kiểm toán sạch chống rò rỉ dữ liệu."),
        ("MỐC 2 • NGÀY 6 – 9", "Huấn luyện lại AI\n& Đối sánh Hiệu năng", C_NAVY_MID,
         "• Tinh chỉnh lại PhoBERT và BARTpho trên bộ dữ liệu Gold chuẩn hóa mới.\n"
         "• Lập bảng so sánh định lượng trước/sau nâng chuẩn Dataset."),
        ("MỐC 3 • NGÀY 10 – 12", "Cập nhật Trọng số\nvào Hệ thống RadiNet", C_SAGE,
         "• Thay trực tiếp file trọng số mới vào AI Microservice cổng 8001.\n"
         "• Chạy lại toàn bộ 70+ kiểm thử tự động & kiểm chứng trên Dashboard."),
        ("MỐC 4 • NGÀY 13 – 14", "Hoàn thiện Báo cáo\n& Nghiệm thu Đợt cuối", C_NAVY,
         "• Cập nhật số liệu AI mới nhất vào Báo cáo đồ án và Slide cuối cùng.\n"
         "• Đóng gói bản thảo bài báo khoa học & sẵn sàng bảo vệ trực tuyến."),
    ]
    cw4, g4 = 2.91, 0.21
    for i, (tag, ttl, col, body) in enumerate(steps):
        cx = 0.54 + i * (cw4 + g4)
        add_flat_card(s7, cx, y + 0.14, cw4, 3.84, fill_rgb=C_WHITE if i % 2 == 1 else C_BG_CARD, border_rgb=C_BORDER)
        hdr = s7.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(cx), Inches(y + 0.14), Inches(cw4), Inches(0.42))
        disable_shadow(hdr)
        hdr.fill.solid()
        hdr.fill.fore_color.rgb = col
        hdr.line.fill.background()
        add_textbox(s7, cx, y + 0.14, cw4, 0.42, tag, font_size=11.0, bold=True, color=C_WHITE)

        add_textbox(s7, cx + 0.14, y + 0.68, cw4 - 0.28, 0.80, ttl, font_size=14.5, bold=True, color=C_NAVY, align=PP_ALIGN.LEFT)
        add_textbox(s7, cx + 0.14, y + 1.56, cw4 - 0.28, 2.28, body, font_size=12.4, bold=False, color=C_SLATE, align=PP_ALIGN.LEFT)

    add_bottom_strip(s7, y + 4.14, [
        ("Rủi ro thấp", "Hệ thống Big Data & Demo đã chạy ổn định 100%"),
        ("Mục tiêu chính", "Nâng độ chính xác AI nhờ Dataset chuẩn hóa khoa học"),
    ])

    # --------------------------------------------------------------------------
    # SLIDE 8: CẢM ƠN & HỎI ĐÁP
    # --------------------------------------------------------------------------
    s8 = add_blank_slide(
        prs,
        notes="Phần báo cáo tiến độ của Nhóm 9 đến đây là kết thúc. Nhóm rất mong nhận được ý kiến góp ý của thầy về quy trình chuẩn hóa dữ liệu và xin phép demo trực tiếp hệ thống hiện tại!"
    )
    add_flat_card(s8, 1.15, 1.72, 11.03, 4.38, fill_rgb=C_BG_CARD, border_rgb=C_BORDER_DK)
    tbar = s8.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.15), Inches(1.72), Inches(11.03), Inches(0.10))
    disable_shadow(tbar)
    tbar.fill.solid()
    tbar.fill.fore_color.rgb = C_NAVY
    tbar.line.fill.background()

    add_textbox(
        s8, 1.45, 2.15, 10.43, 1.35,
        "CẢM ƠN THẦY VÀ CÁC BẠN\nĐÃ LẮNG NGHE!",
        font_size=36, bold=True, color=C_NAVY
    )

    qa = s8.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(3.20), Inches(3.72), Inches(6.93), Inches(0.58))
    disable_shadow(qa)
    qa.fill.solid()
    qa.fill.fore_color.rgb = C_NAVY_MID
    qa.line.fill.background()
    add_textbox(s8, 3.20, 3.72, 6.93, 0.58,
                "Q & A   •   GÓP Ý TIẾN ĐỘ & DEMO HỆ THỐNG HIỆN TẠI",
                font_size=14.8, bold=True, color=C_WHITE)

    add_textbox(
        s8, 1.65, 4.62, 10.03, 0.45,
        "Nhóm 9  —  Trần Minh Thuận (24521746)  •  Phan Huỳnh Hưng (24520623)",
        font_size=15.5, bold=True, color=C_SLATE_DK
    )
    add_textbox(
        s8, 1.65, 5.14, 10.03, 0.42,
        "Báo cáo Tiến độ SE363.R11 – Khoa Công nghệ Phần mềm, UIT  |  github.com/SE363-HVT/urban-flood-monitor",
        font_size=12.6, bold=False, color=C_SLATE
    )


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    prs = Presentation(str(TEMPLATE_PPTX))
    clear_existing_slides(prs)
    build_progress_slides(prs)
    prs.save(str(OUT_PPTX))
    print(f"[OK] SAVED_PROGRESS_PPTX={OUT_PPTX} ({OUT_PPTX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
