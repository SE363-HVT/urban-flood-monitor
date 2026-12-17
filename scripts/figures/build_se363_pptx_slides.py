#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/figures/build_se363_pptx_slides.py
--------------------------------------------------------------------------------
Builds a concise, large-font, easy-to-present, jargon-free 15-slide UIT SE363.R11
presentation directly on top of the official UIT Blue PowerPoint template:
  Input:  D:\\SE363_RAWDATA\\A. UIT Slide Mau Blue.pptx
  Output: D:\\SE363_RAWDATA\\documents\\se363_final_report\\SLIDE_BAO_CAO_SE363_RADINET.pptx
          (falls back to SLIDE_BAO_CAO_SE363_RADINET_15SLIDES.pptx if locked in PowerPoint)

Key upgrades:
  - Exactly 15 slides (dedicated Benchmark slide #13, separate Conclusion #14,
    dedicated Closing Thank-You slide #15).
  - Large classroom-legible font sizes (13.5–15pt body, 15.5–16.5pt headers, 22pt titles).
  - Complete, connected vector flowchart on Slide 7 + projection benchmark chart on Slide 13.
  - Plain Vietnamese (zero code symbols/functions), no Trưởng nhóm/Thành viên labels.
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
OUT_PPTX_PRIMARY = OUT_DIR / "SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet.pptx"
OUT_PPTX_FALLBACK = OUT_DIR / "SE363.R11_Nhom9_Slide_BaoCaoCuoiKy_RadiNet_new.pptx"

# Understated Academic UIT Steel-Navy & Neutral Slate Palette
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
C_BRICK = RGBColor(0x8E, 0x2C, 0x2C)

FONT_MAIN = "Segoe UI"


# ==============================================================================
# HELPERS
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


def add_header(slide, title: str, section_tag: str = "", subtitle: str = "") -> float:
    y0 = 1.13
    if section_tag:
        pill = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.54), Inches(y0 + 0.03), Inches(1.88), Inches(0.30))
        disable_shadow(pill)
        pill.fill.solid()
        pill.fill.fore_color.rgb = C_BG_ICE
        pill.line.color.rgb = C_NAVY
        pill.line.width = Pt(0.9)
        tf = pill.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = tf.margin_right = Inches(0.06)
        tf.margin_top = tf.margin_bottom = Inches(0)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = section_tag.upper()
        r.font.name = FONT_MAIN
        r.font.size = Pt(10.0)
        r.font.bold = True
        r.font.color.rgb = C_NAVY
        tx, tw = 2.55, 10.25
    else:
        tx, tw = 0.54, 12.26

    tb = slide.shapes.add_textbox(Inches(tx), Inches(y0 - 0.05), Inches(tw), Inches(0.45))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title
    r.font.name = FONT_MAIN
    r.font.size = Pt(22.5)
    r.font.bold = True
    r.font.color.rgb = C_NAVY

    if subtitle:
        sb = slide.shapes.add_textbox(Inches(0.54), Inches(y0 + 0.39), Inches(12.26), Inches(0.28))
        stf = sb.text_frame
        stf.word_wrap = True
        stf.margin_left = stf.margin_right = stf.margin_top = stf.margin_bottom = Inches(0)
        sp = stf.paragraphs[0]
        sr = sp.add_run()
        sr.text = subtitle
        sr.font.name = FONT_MAIN
        sr.font.size = Pt(12.5)
        sr.font.color.rgb = C_MUTED
        rule_y = y0 + 0.70
    else:
        rule_y = y0 + 0.45

    rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.54), Inches(rule_y), Inches(12.26), Inches(0.025))
    disable_shadow(rule)
    rule.fill.solid()
    rule.fill.fore_color.rgb = C_NAVY
    rule.line.fill.background()
    return rule_y + 0.14


def add_flat_card(slide, x, y, w, h, title: str = "", fill_rgb=C_WHITE,
                  border_rgb=C_BORDER, left_accent=None, header_fill=None, title_size=15.5):
    box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    disable_shadow(box)
    box.fill.solid()
    box.fill.fore_color.rgb = fill_rgb
    box.line.color.rgb = border_rgb
    box.line.width = Pt(1.0)

    cx, cy, cw = x + 0.20, y + 0.14, w - 0.40

    if left_accent is not None:
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(0.08), Inches(h))
        disable_shadow(bar)
        bar.fill.solid()
        bar.fill.fore_color.rgb = left_accent
        bar.line.fill.background()
        cx, cw = x + 0.24, w - 0.42

    if header_fill is not None and title:
        hdr = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.46))
        disable_shadow(hdr)
        hdr.fill.solid()
        hdr.fill.fore_color.rgb = header_fill
        hdr.line.color.rgb = header_fill
        htf = hdr.text_frame
        htf.vertical_anchor = MSO_ANCHOR.MIDDLE
        htf.margin_left = Inches(0.18)
        htf.margin_right = Inches(0.14)
        hp = htf.paragraphs[0]
        hr = hp.add_run()
        hr.text = title
        hr.font.name = FONT_MAIN
        hr.font.size = Pt(title_size)
        hr.font.bold = True
        hr.font.color.rgb = C_WHITE if header_fill in (C_NAVY, C_SLATE_DK, C_NAVY_MID) else C_NAVY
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


def add_bullets(slide, x, y, w, h, items: list[tuple[str, str]], font_size: float = 14.0,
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


def add_arrow_down(slide, x, y, w=0.24, h=0.18, color=C_NAVY):
    arr = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    disable_shadow(arr)
    arr.fill.solid()
    arr.fill.fore_color.rgb = color
    arr.line.fill.background()


def add_picture_fitted(slide, img_path: Path, box_x: float, box_y: float, box_w: float, box_h: float,
                       border: bool = False):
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
        box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.58))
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
        r1.font.size = Pt(13.5)
        r1.font.bold = True
        r1.font.color.rgb = C_NAVY
        r2 = p.add_run()
        r2.text = v
        r2.font.name = FONT_MAIN
        r2.font.size = Pt(12.0)
        r2.font.color.rgb = C_SLATE


# ==============================================================================
# BUILD ALL 15 LARGE-FONT, EASY-TO-PRESENT SLIDES
# ==============================================================================
def build_slides(prs: Presentation):
    # --------------------------------------------------------------------------
    # SLIDE 1: TRANG BÌA (NO TRƯỞNG NHÓM / THÀNH VIÊN)
    # --------------------------------------------------------------------------
    s1 = add_blank_slide(
        prs,
        notes="Kính chào thầy và các bạn. Hôm nay Nhóm 9 (Trần Minh Thuận và Phan Huỳnh Hưng) xin trình bày đồ án môn SE363.R11: Hệ thống RadiNet – giám sát và cảnh báo ngập lụt đô thị thời gian thực tại TP.HCM."
    )
    badge = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(2.35), Inches(1.44), Inches(8.63), Inches(0.46))
    disable_shadow(badge)
    badge.fill.solid()
    badge.fill.fore_color.rgb = C_NAVY
    badge.line.fill.background()
    add_textbox(s1, 2.35, 1.44, 8.63, 0.46,
                "ĐỒ ÁN MÔN HỌC SE363.R11  •  PHÁT TRIỂN ỨNG DỤNG TRÊN NỀN TẢNG DỮ LIỆU LỚN",
                font_size=13.0, bold=True, color=C_WHITE)

    add_textbox(
        s1, 0.65, 2.05, 12.03, 1.46,
        "HỆ THỐNG GIÁM SÁT & CẢNH BÁO NGẬP LỤT ĐÔ THỊ\nTHỜI GIAN THỰC TRÊN NỀN TẢNG DỮ LIỆU LỚN (RADINET)",
        font_size=27.5, bold=True, color=C_NAVY
    )
    add_textbox(
        s1, 0.95, 3.55, 11.43, 0.46,
        "Thu thập đa nguồn  •  Xử lý luồng thời gian thực  •  AI đa phương thức  •  Bản đồ cảnh báo TP.HCM",
        font_size=14.5, bold=False, color=C_NAVY_MID
    )

    add_flat_card(s1, 0.90, 4.24, 11.53, 2.18, fill_rgb=C_BG_CARD, border_rgb=C_BORDER_DK)
    add_bullets(
        s1, 1.12, 4.48, 5.70, 1.78,
        [
            ("Khoa: ", "Công nghệ Phần mềm – UIT, ĐHQG-HCM"),
            ("Môn học: ", "SE363.R11 – Phát triển ứng dụng dữ liệu lớn"),
            ("GVHD: ", "TS. Đỗ Trọng Hợp, ThS. Nguyễn Ngọc Quí"),
            ("Phạm vi: ", "TP.HCM & Vùng mở rộng (168 phường/xã mới)"),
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
    # SLIDE 2: NỘI DUNG TRÌNH BÀY
    # --------------------------------------------------------------------------
    s2 = add_blank_slide(
        prs,
        notes="Bài trình bày của nhóm gồm 5 phần chính: Đặt vấn đề, Kiến trúc 5 tầng, AI nhận diện & chống tin giả, Giao diện thực tế cùng kết quả kiểm thử, và cuối cùng là Kết luận."
    )
    y = add_header(s2, "Nội dung Trình bày", section_tag="MỤC LỤC",
                   subtitle="5 phần trọng tâm trong buổi báo cáo đồ án RadiNet")

    agenda = [
        ("01", "Đặt vấn đề &\nMục tiêu", "Thực trạng ngập TP.HCM và 4 bài toán cần giải quyết."),
        ("02", "Kiến trúc\nHệ thống 5 Tầng", "Luồng dữ liệu từ thu thập, xử lý, định vị đến bản đồ."),
        ("03", "AI Nhận diện &\nChống Tin giả", "Phân tích chữ, ảnh/video và đối chiếu lượng mưa thực."),
        ("04", "Demo Giao diện\n& Kiểm thử", "Giao diện vận hành thật, kịch bản tải và đo hiệu năng."),
        ("05", "Kết luận &\nHướng mở rộng", "Thành quả chính, hạn chế hiện tại và kế hoạch tới."),
    ]
    cw, gap = 2.29, 0.20
    for idx, (num, ttl, desc) in enumerate(agenda):
        cx = 0.54 + idx * (cw + gap)
        add_flat_card(s2, cx, y + 0.26, cw, 3.96, fill_rgb=C_WHITE, border_rgb=C_BORDER)
        nb = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(cx), Inches(y + 0.26), Inches(cw), Inches(0.72))
        disable_shadow(nb)
        nb.fill.solid()
        nb.fill.fore_color.rgb = C_NAVY if idx % 2 == 0 else C_NAVY_MID
        nb.line.fill.background()
        add_textbox(s2, cx, y + 0.26, cw, 0.72, num, font_size=24, bold=True, color=C_WHITE)

        add_textbox(s2, cx + 0.14, y + 1.18, cw - 0.28, 0.92, ttl,
                    font_size=16.5, bold=True, color=C_SLATE_DK, align=PP_ALIGN.LEFT)
        add_textbox(s2, cx + 0.14, y + 2.24, cw - 0.28, 1.72, desc,
                    font_size=13.5, bold=False, color=C_SLATE, align=PP_ALIGN.LEFT)

    # --------------------------------------------------------------------------
    # SLIDE 3: ĐẶT VẤN ĐỀ & 4 BÀI TOÁN CỐT LÕI
    # --------------------------------------------------------------------------
    s3 = add_blank_slide(
        prs,
        notes="Tại TP.HCM, ngập cục bộ xảy ra rất nhanh khi mưa lớn gặp triều cường, trong khi cảm biến vật lý đắt tiền và thưa. Ngược lại, người dân và báo chí cập nhật liên tục. Nhóm giải quyết 4 thách thức thực tế để biến dòng tin đó thành bản đồ cảnh báo tin cậy."
    )
    y = add_header(s3, "Đặt vấn đề & 4 Bài toán Cốt lõi", section_tag="PHẦN 1 • TỔNG QUAN",
                   subtitle="Biến dòng tin rời rạc từ người dân, báo chí và mạng xã hội thành bản đồ cảnh báo đáng tin cậy")

    items_s3 = [
        ("01. Lọc tin nhiễu & video ngập cũ", [
            ("Vấn đề: ", "Nhiều bài rao vặt nhà đất và clip ngập cũ đăng lại gây báo động giả."),
            ("Giải pháp: ", "AI đọc nội dung kết hợp đối chiếu lượng mưa thực và số người cùng báo."),
        ]),
        ("02. Định vị đường phố nhanh & chuẩn", [
            ("Vấn đề: ", "Dịch vụ bản đồ công khai giới hạn lượt gọi, hay nhầm đường trùng tên."),
            ("Giải pháp: ", "Bản đồ đường phố ngoại tuyến (88.012 đường, 168 phường/xã mới)."),
        ]),
        ("03. Lưu lượng tăng vọt khi mưa lớn", [
            ("Vấn đề: ", "Tin đổ về dồn dập dễ bị mất hoặc ghi trùng khi tiến trình khởi động lại."),
            ("Giải pháp: ", "Hàng đợi Kafka kết hợp lưu trữ lịch sử chống trùng lặp tự động."),
        ]),
        ("04. Bản đồ mở nhanh, không gián đoạn", [
            ("Vấn đề: ", "Người xem cần tải bản đồ mượt ngay cả khi hệ thống đang xử lý nặng."),
            ("Giải pháp: ", "Tách kho đọc nhanh trên RAM và tự chuyển dự phòng khi gặp sự cố."),
        ]),
    ]
    coords = [(0.54, y + 0.06), (6.78, y + 0.06), (0.54, y + 2.38), (6.78, y + 2.38)]
    for idx, ((ttl, buls), (cx, cy)) in enumerate(zip(items_s3, coords)):
        accent = C_NAVY if idx in (0, 2) else C_NAVY_MID
        tx, ty, tw, th = add_flat_card(s3, cx, cy, 6.02, 2.14, title=ttl, fill_rgb=C_BG_CARD,
                                       border_rgb=C_BORDER, left_accent=accent, title_size=15.5)
        add_bullets(s3, tx, ty + 0.04, tw, th, buls, font_size=13.8, bullet_color=accent, space_after=8.0)

    # --------------------------------------------------------------------------
    # SLIDE 4: TỔNG QUAN KIẾN TRÚC HỆ THỐNG 5 TẦNG
    # --------------------------------------------------------------------------
    s4 = add_blank_slide(
        prs,
        notes="Đây là bức tranh tổng thể 5 tầng của RadiNet. Dữ liệu đi từ trên xuống dưới: thu thập đa nguồn, đi qua hàng đợi Kafka, qua tầng xử lý PySpark để định vị và chấm điểm AI, lưu lịch sử vào Delta Lake, đồng thời đẩy tin mới sang Redis để bản đồ 7 phân hệ hiển thị mượt mà."
    )
    y = add_header(s4, "Tổng quan Kiến trúc Hệ thống 5 Tầng", section_tag="PHẦN 2 • KIẾN TRÚC",
                   subtitle="Tách biệt đường xử lý – lưu lịch sử với đường đọc bản đồ thời gian thực")

    tiers = [
        ("TẦNG 1", "Thu thập Đa nguồn", "Cổng 1022 • VOV • 5 Báo điện tử • YouTube • TikTok/Facebook (16 luồng) + Mô phỏng 3.818 sự kiện", C_BG_ICE),
        ("TẦNG 2", "Hàng đợi Dữ liệu", "Apache Kafka (Docker) — Giữ an toàn tin khi tải cao, tách tin lỗi & lưu tạm ổ cứng khi mất mạng", C_WHITE),
        ("TẦNG 3", "Xử lý Luồng, AI & GIS", "PySpark + Delta Lake — Định vị ngoại tuyến • AI 2 nhánh • Kiểm chứng tin giả • Gom nhóm & Lưu lịch sử", C_BG_ICE),
        ("TẦNG 4", "Kho Đọc Nhanh", "Redis trên RAM (giữ tin 24 giờ gần nhất) — Phản hồi 2,8 ms, tự chuyển dự phòng khi mất kết nối", C_WHITE),
        ("TẦNG 5", "Bản đồ Điều hành", "Giao diện Web 7 phân hệ — Bản đồ nhiệt • 168 Phường/Xã • 122 điểm CSGT • Diễn biến 6h • Làm mới 3s", C_NAVY),
    ]
    th_h = 0.72
    gap_y = 0.21
    for idx, (tag, name, desc, bg) in enumerate(tiers):
        ty = y + 0.04 + idx * (th_h + gap_y)
        is_last = (idx == 4)
        box = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.54), Inches(ty), Inches(12.26), Inches(th_h))
        disable_shadow(box)
        box.fill.solid()
        box.fill.fore_color.rgb = bg
        box.line.color.rgb = C_NAVY if is_last else C_BORDER_DK
        box.line.width = Pt(1.2 if idx in (2, 4) else 0.9)

        lb = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.54), Inches(ty), Inches(2.75), Inches(th_h))
        disable_shadow(lb)
        lb.fill.solid()
        lb.fill.fore_color.rgb = C_NAVY if idx in (0, 2, 4) else C_NAVY_MID
        lb.line.fill.background()
        add_textbox(s4, 0.62, ty + 0.04, 2.58, 0.24, tag, font_size=10.0, bold=True, color=C_BORDER)
        add_textbox(s4, 0.62, ty + 0.27, 2.58, 0.38, name, font_size=14.0, bold=True, color=C_WHITE)

        add_textbox(s4, 3.48, ty + 0.04, 9.15, th_h - 0.08, desc,
                    font_size=13.2, bold=is_last, color=C_WHITE if is_last else C_SLATE_DK,
                    align=PP_ALIGN.LEFT)
        if idx < 4:
            add_arrow_down(s4, 6.55, ty + th_h + 0.02, w=0.22, h=0.17, color=C_NAVY)

    # --------------------------------------------------------------------------
    # SLIDE 5: TẦNG 1 & 2 — THU THẬP ĐA NGUỒN & HÀNG ĐỢI KAFKA
    # --------------------------------------------------------------------------
    s5 = add_blank_slide(
        prs,
        notes="Ở Tầng 1, hệ thống cào tự động 5 nguồn hoàn toàn miễn phí lọc trong 24 giờ, kết hợp xoay vòng 9 tài khoản cho TikTok và Facebook. Ở Tầng 2, Kafka đóng vai trò bộ đệm an toàn để không bao giờ thất lạc tin khi lưu lượng tăng vọt."
    )
    y = add_header(s5, "Tầng 1 & 2: Thu thập Đa nguồn & Hàng đợi Dữ liệu", section_tag="PHẦN 2 • THU THẬP",
                   subtitle="Kết hợp nguồn tin chính thống miễn phí với mạng xã hội, giữ an toàn mọi bản tin đầu vào")

    tx, ty, tw, th = add_flat_card(
        s5, 0.54, y + 0.06, 6.00, 3.78,
        title="Tầng 1 — Thu thập Tin Đa nguồn",
        fill_rgb=C_BG_CARD, border_rgb=C_BORDER, header_fill=C_NAVY, title_size=15.5
    )
    add_bullets(s5, tx, ty + 0.04, tw, th, [
        ("5 kênh miễn phí (<24 giờ): ", "Cổng 1022 TP.HCM, VOV Giao Thông, 5 báo điện tử, YouTube và Google News."),
        ("Mở rộng MXH: ", "Xoay vòng tự động 9 tài khoản miễn phí cho TikTok & Facebook khi cần cào sâu."),
        ("Chế độ Mô phỏng: ", "Phát lại 3.818 sự kiện lịch sử sạch để demo và kiểm thử chủ động."),
        ("Lọc rác sớm: ", "Loại tin hóa đơn điện nước, bài quá ngắn ngay trước khi đưa vào luồng."),
    ], font_size=13.8, space_after=10.0)

    tx2, ty2, tw2, th2 = add_flat_card(
        s5, 6.80, y + 0.06, 6.00, 3.78,
        title="Tầng 2 — Hàng đợi Sự kiện (Apache Kafka)",
        fill_rgb=C_WHITE, border_rgb=C_BORDER, header_fill=C_NAVY_MID, title_size=15.5
    )
    add_bullets(s5, tx2, ty2 + 0.04, tw2, th2, [
        ("Chạy gọn trên Docker: ", "Phiên bản Kafka mới không cần dịch vụ trung gian, tiết kiệm RAM máy trạm."),
        ("Tách 3 luồng riêng: ", "Luồng tin trực tiếp, luồng mô phỏng và luồng cách ly tin lỗi định dạng."),
        ("Lưu giữ 24 giờ: ", "Dễ dàng đọc lại bản tin nếu bộ xử lý phía sau khởi động lại hoặc bảo trì."),
        ("Lưu tạm khi mất mạng: ", "Tự ghi ra ổ cứng nếu hàng đợi ngắt và nạp bù ngay khi kết nối lại."),
    ], font_size=13.8, bullet_color=C_NAVY_MID, space_after=10.0)

    add_bottom_strip(s5, y + 4.02, [
        ("5 Nguồn miễn phí", "Chạy 16 luồng (<24h)"),
        ("3.818 Sự kiện sạch", "Sẵn sàng Mô phỏng"),
        ("0 Mất bản tin", "Cách ly lỗi + Lưu tạm"),
    ])

    # --------------------------------------------------------------------------
    # SLIDE 6: TẦNG 3 — XỬ LÝ LUỒNG, LƯU TRỮ & ĐỊNH VỊ NGOẠI TUYẾN
    # --------------------------------------------------------------------------
    s6 = add_blank_slide(
        prs,
        notes="Tầng 3 đảm nhận 3 công việc cốt lõi: xử lý luồng và chống trùng lịch sử bằng PySpark kết hợp Delta Lake; định vị chính xác trên bản đồ đường phố cài sẵn ngoại tuyến; và gom các tin cùng khu vực lại thành một điểm ngập gọn gàng."
    )
    y = add_header(s6, "Tầng 3: Xử lý Luồng, Lưu trữ & Định vị Ngoại tuyến", section_tag="PHẦN 2 • XỬ LÝ LÕI",
                   subtitle="Đảm bảo dữ liệu lịch sử không trùng lặp và tọa độ chính xác đến từng tuyến đường TP.HCM")

    cols_s6 = [
        ("1. Luồng & Chống trùng", "PySpark + Delta Lake", C_NAVY, [
            ("Xử lý liên tục: ", "Đọc từng lô tin mới và lưu điểm đánh dấu tránh mất tin khi khởi động lại."),
            ("Chống trùng tuyệt đối: ", "Đối chiếu mã nội dung duy nhất → bảng lịch sử luôn đạt 0 bản ghi trùng."),
            ("Thống kê theo giờ: ", "Chấp nhận tin đến trễ 24h để tổng hợp lịch sử chính xác và nén gọn."),
        ]),
        ("2. Định vị Ngoại tuyến", "OpenStreetMap (47,4 MB)", C_NAVY_MID, [
            ("Chạy trực tiếp trên máy: ", "Chứa 88.012 đoạn đường, không bị giới hạn 1 lượt/giây như dịch vụ online."),
            ("Địa giới mới NQ 1685: ", "Cập nhật đủ 168 phường/xã mới và 122 điểm thường ngập của CSGT."),
            ("Chuẩn tim đường: ", "Phân biệt đường trùng tên khác quận, gắn ghim đúng tim đường (sai số 0 m)."),
        ]),
        ("3. Gom nhóm Điểm ngập", "Bán kính 400 m / 45 phút", C_NAVY, [
            ("Gộp tin đa nguồn: ", "Hợp nhất báo cáo từ 1022, báo chí và MXH về cùng một điểm ngập."),
            ("Tách biệt trạng thái: ", "Không gộp nhầm tin 'đang ngập' với tin 'đã rút' hay 'dự báo'."),
            ("Kết quả ổn định: ", "Điểm cụm không bị nhảy vị trí dù thứ tự tin đến khác nhau."),
        ]),
    ]
    w3, g3 = 3.94, 0.22
    for idx, (ttl, sub, col, buls) in enumerate(cols_s6):
        cx = 0.54 + idx * (w3 + g3)
        tx, ty, tw, th = add_flat_card(s6, cx, y + 0.06, w3, 3.78, title=ttl,
                                       fill_rgb=C_WHITE if idx == 1 else C_BG_CARD,
                                       border_rgb=C_BORDER, header_fill=col, title_size=15.0)
        add_textbox(s6, tx, ty - 0.04, tw, 0.28, sub, font_size=11.5, bold=True, color=C_MUTED, align=PP_ALIGN.LEFT)
        add_bullets(s6, tx, ty + 0.28, tw, th - 0.28, buls, font_size=12.8, bullet_color=col, space_after=8.0)

    add_bottom_strip(s6, y + 4.02, [
        ("88.012 Đường", "Định vị trong 18,6 ms"),
        ("168 Phường/Xã", "Chuẩn NQ 1685 + 122 CSGT"),
        ("0 Bản ghi trùng", "Chống trùng tự động"),
    ])

    # --------------------------------------------------------------------------
    # SLIDE 7: DỊCH VỤ AI ĐA PHƯƠNG THỨC 2 NHÁNH (COMPLETE CONNECTED VECTOR DIAGRAM)
    # --------------------------------------------------------------------------
    s7 = add_blank_slide(
        prs,
        notes="Sơ đồ này thể hiện luồng AI 2 nhánh hoàn chỉnh của RadiNet. Tin chỉ có chữ đi lên Nhánh 1 qua mô hình PhoBERT rất nhanh, chỉ 30 đến 40 mili-giây. Tin có ảnh hoặc video đi xuống Nhánh 2: CLIP kiểm tra ảnh, PhoWhisper chuyển tiếng nói thành chữ, rồi BARTpho tổng hợp lại. Cả hai nhánh đều hội tụ ra kết quả chuẩn để đưa sang bước kiểm chứng tin giả."
    )
    y = add_header(s7, "Dịch vụ AI Đa phương thức 2 Nhánh", section_tag="PHẦN 3 • DỊCH VỤ AI",
                   subtitle="Luồng xử lý hoàn chỉnh: tách riêng nhánh văn bản siêu nhanh và nhánh thẩm định ảnh / video")
    add_picture_fitted(s7, FIG_DIR / "fig_slide_07_ai_flow.png", 0.52, y - 0.02, 12.30, 4.74, border=False)

    # --------------------------------------------------------------------------
    # SLIDE 8: CƠ CHẾ KIỂM CHỨNG CHỐNG TIN GIẢ 3 TẦNG
    # --------------------------------------------------------------------------
    s8 = add_blank_slide(
        prs,
        notes="Kết quả từ AI sẽ đi tiếp sang bước chấm điểm tin cậy 3 tầng để chống tin giả và clip cũ: 40% dựa vào nội dung và ảnh AI, 35% đối chiếu lượng mưa hoặc điểm triều cường thực tế, và 25% dựa vào số nguồn độc lập cùng báo trong bán kính 500 mét."
    )
    y = add_header(s8, "Cơ chế Kiểm chứng Chống Tin giả 3 Tầng", section_tag="PHẦN 3 • ĐỘ TIN CẬY",
                   subtitle="Chấm điểm tin cậy theo 3 tiêu chí độc lập để hạn chế tối đa báo động giả và video ngập cũ")

    bar_y = y + 0.06
    total_w = 12.26
    segs = [
        (0.40, "40%  Nội dung & Ảnh AI", C_NAVY),
        (0.35, "35%  Mưa & Triều cường Thực tế", C_NAVY_MID),
        (0.25, "25%  Đồng thuận Cộng đồng", C_SLATE),
    ]
    cur_x = 0.54
    for ratio, label, col in segs:
        sw = total_w * ratio
        b = s8.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(cur_x), Inches(bar_y), Inches(sw), Inches(0.48))
        disable_shadow(b)
        b.fill.solid()
        b.fill.fore_color.rgb = col
        b.line.color.rgb = C_WHITE
        b.line.width = Pt(1.5)
        add_textbox(s8, cur_x, bar_y, sw, 0.48, label, font_size=13.0, bold=True, color=C_WHITE)
        cur_x += sw

    cards_s8 = [
        ("Tầng 1 — Nội dung AI (40%)", [
            ("Độ rõ thông tin: ", "Đánh giá địa điểm và mức ngập do AI trích xuất."),
            ("Xác nhận ảnh: ", "Điểm kiểm chứng cảnh ngập từ ảnh (CLIP)."),
            ("Lọc tin nhiễu: ", "Hạ điểm bài rao vặt nhà đất, câu hỏi chung chung."),
        ], C_NAVY),
        ("Tầng 2 — Thời tiết Thực (35%)", [
            ("Đối chiếu mưa: ", "Kiểm tra lượng mưa thực tế tại đúng tọa độ."),
            ("Hiểu triều cường: ", "Trời khô nhưng gần 39 điểm triều vẫn giữ điểm cao."),
            ("Cảnh báo clip cũ: ", "Trời khô ngoài vùng triều → tự động hạ điểm."),
        ], C_NAVY_MID),
        ("Tầng 3 — Cộng đồng (25%)", [
            ("Kiểm tra chéo: ", "Đếm tin độc lập trong bán kính 500 m / 60 phút."),
            ("Tăng độ tin cậy: ", "1 tin (0,5) → 2 tin (0,8) → ≥ 3 tin (1,0)."),
            ("Xác nhận nhanh: ", "Có từ 3 nguồn cùng báo tự nâng mức 'Đã xác nhận'."),
        ], C_SLATE),
    ]
    w3, g3 = 3.94, 0.22
    for idx, (ttl, buls, col) in enumerate(cards_s8):
        cx = 0.54 + idx * (w3 + g3)
        tx, ty, tw, th = add_flat_card(s8, cx, bar_y + 0.64, w3, 3.00, title=ttl,
                                       fill_rgb=C_BG_CARD, border_rgb=C_BORDER, left_accent=col, title_size=14.2)
        add_bullets(s8, tx, ty + 0.04, tw, th, buls, font_size=12.8, bullet_color=col, space_after=8.0)

    tiers_out = [
        ("≥ 75% (hoặc ≥ 3 tin)", "Đã xác nhận", C_SAGE),
        ("50% – 74%", "Cần theo dõi thêm", C_OCHRE),
        ("35% – 49%", "Chưa kiểm chứng", C_MUTED),
        ("< 35%", "Loại bỏ (Tin nhiễu)", C_BRICK),
    ]
    tw4, g4 = 2.93, 0.18
    for i, (rng, lbl, col) in enumerate(tiers_out):
        ox = 0.54 + i * (tw4 + g4)
        ob = s8.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(ox), Inches(y + 3.98), Inches(tw4), Inches(0.64))
        disable_shadow(ob)
        ob.fill.solid()
        ob.fill.fore_color.rgb = C_WHITE
        ob.line.color.rgb = col
        ob.line.width = Pt(1.5)
        add_textbox(s8, ox, y + 4.02, tw4, 0.26, rng, font_size=11.5, bold=True, color=col)
        add_textbox(s8, ox, y + 4.29, tw4, 0.30, lbl, font_size=13.0, bold=True, color=C_SLATE_DK)

    # --------------------------------------------------------------------------
    # SLIDE 9: KHO DỮ LIỆU & KẾT QUẢ THỬ NGHIỆM AI
    # --------------------------------------------------------------------------
    s9 = add_blank_slide(
        prs,
        notes="Nhóm xây dựng bộ dữ liệu 12.749 câu về ngập lụt TP.HCM, giữ 100% câu thực tế trong tập kiểm tra và lọc sạch trùng lặp. Kết quả thử nghiệm cho thấy các mô hình gọn nhẹ sau khi huấn luyện vượt trội gần 3 lần so với cách lọc từ khóa và cả LLM 27 tỷ tham số không tinh chỉnh."
    )
    y = add_header(s9, "Dữ liệu Huấn luyện & Kết quả Thử nghiệm AI", section_tag="PHẦN 3 • KẾT QUẢ AI",
                   subtitle="Mô hình gọn nhẹ được huấn luyện chuyên biệt vượt trội 2,3–2,8 lần so với từ khóa và LLM 27B")

    tx, ty, tw, th = add_flat_card(
        s9, 0.54, y + 0.06, 4.98, 3.78,
        title="Kho Dữ liệu Ngập (12.749 câu)",
        fill_rgb=C_BG_CARD, border_rgb=C_BORDER, header_fill=C_NAVY, title_size=15.0
    )
    add_bullets(s9, tx, ty + 0.06, tw, th, [
        ("6.880 câu thực tế: ", "60,6% mạng xã hội và 39,4% báo chí chính thống."),
        ("5.869 câu tăng cường: ", "Chỉ dùng lúc học để bổ sung tin 'nước đã rút'."),
        ("688 câu kiểm tra sạch: ", "100% câu thật, đã loại sạch câu trùng giữa tập học và kiểm tra."),
        ("Độ tin cậy nhãn cao: ", "Sai lệch chỉ 2,5%; đồng thuận gán nhãn > 90%."),
    ], font_size=13.2, space_after=9.0)

    add_flat_card(
        s9, 5.74, y + 0.06, 7.06, 3.78,
        title="So sánh Độ chính xác Trích xuất (F1 % — So khớp chính xác)",
        fill_rgb=C_WHITE, border_rgb=C_BORDER, header_fill=C_NAVY_MID, title_size=14.5
    )
    bars = [
        ("Lọc từ khóa truyền thống", 15.15, "15,2%", C_BORDER_DK),
        ("LLM 27B không huấn luyện", 18.32, "15,6% – 18,3%", C_BORDER_DK),
        ("PhoBERT (Nhánh Nhanh triển khai)", 31.99, "32,0%  (Test thực: 49,0%)", C_NAVY),
        ("BARTpho (Nhánh Video triển khai)", 36.09, "36,1%", C_NAVY),
        ("mT5-base (Cao nhất / 10 mô hình)", 42.65, "42,7%  (XLM-R v4: 70,1%)", C_NAVY_MID),
    ]
    max_bar_w = 6.56
    for idx, (lbl, val, val_txt, col) in enumerate(bars):
        by = y + 0.68 + idx * 0.60
        add_textbox(s9, 5.96, by, 3.95, 0.26, lbl, font_size=12.0,
                    bold=(col == C_NAVY), color=C_SLATE_DK, align=PP_ALIGN.LEFT)
        add_textbox(s9, 9.85, by, 2.70, 0.26, val_txt, font_size=11.8,
                    bold=True, color=col if col != C_BORDER_DK else C_MUTED, align=PP_ALIGN.RIGHT)
        trk = s9.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(5.96), Inches(by + 0.28), Inches(max_bar_w), Inches(0.20))
        disable_shadow(trk)
        trk.fill.solid()
        trk.fill.fore_color.rgb = C_BG_TINT
        trk.line.color.rgb = C_BORDER
        trk.line.width = Pt(0.5)
        fw = max_bar_w * (val / 48.0)
        fil = s9.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(5.96), Inches(by + 0.28), Inches(fw), Inches(0.20))
        disable_shadow(fil)
        fil.fill.solid()
        fil.fill.fore_color.rgb = col
        fil.line.fill.background()

    add_bottom_strip(s9, y + 4.02, [
        ("Vượt ~2,8×", "So với từ khóa & LLM 27B"),
        ("85,1% Địa điểm", "PhoBERT chạy ~30–40 ms"),
        ("2 Mô hình thực", "PhoBERT + BARTpho"),
    ])

    # --------------------------------------------------------------------------
    # SLIDE 10: TẦNG 4 & 5 — KHO ĐỌC NHANH & GIAO DIỆN 7 PHÂN HỆ
    # --------------------------------------------------------------------------
    s10 = add_blank_slide(
        prs,
        notes="Ở hai tầng cuối cùng, nhóm dùng Redis lưu các sự kiện 24 giờ trên RAM giúp bản đồ phản hồi chỉ 2,8 mili-giây. Khi Redis ngừng, hệ thống tự chuyển sang tệp dự phòng trong chưa tới 0,1 giây. Phía trên là giao diện điều hành 7 phân hệ rất trực quan."
    )
    y = add_header(s10, "Tầng 4 & 5: Kho Đọc Nhanh & Giao diện 7 Phân hệ", section_tag="PHẦN 2 • HIỂN THỊ",
                   subtitle="Phản hồi bản đồ ở mức mili-giây và đảm bảo không gián đoạn khi gặp sự cố")

    tx, ty, tw, th = add_flat_card(
        s10, 0.54, y + 0.06, 5.95, 3.78,
        title="Tầng 4 — Kho Đọc Nhanh (Redis) & Dự phòng",
        fill_rgb=C_BG_CARD, border_rgb=C_BORDER, header_fill=C_NAVY, title_size=15.0
    )
    add_bullets(s10, tx, ty + 0.06, tw, th, [
        ("Lưu tin 24 giờ trên RAM: ", "Hỗ trợ tìm kiếm 'Quanh tôi' và lọc điểm ngập mới nhất tức thì."),
        ("Bộ nhớ đệm 2 giây: ", "Nhiều người xem cùng lúc vẫn phản hồi trung bình chỉ 2,8 ms."),
        ("Tự chuyển dự phòng: ", "Khi Redis tắt, tự phát hiện trong 80 ms và chuyển sang tệp dự phòng trong 99 ms."),
        ("Nhanh hơn 70 lần: ", "Hết hẳn lỗi treo trang 6,9 giây khi mất kết nối kho đệm."),
    ], font_size=13.5, space_after=9.0)

    tx2, ty2, tw2, th2 = add_flat_card(
        s10, 6.75, y + 0.06, 6.05, 3.78,
        title="Tầng 5 — Giao diện Điều hành 7 Phân hệ",
        fill_rgb=C_WHITE, border_rgb=C_BORDER, header_fill=C_NAVY_MID, title_size=15.0
    )
    add_bullets(s10, tx2, ty2 + 0.06, tw2, th2, [
        ("1. Bản đồ Nhiệt & 2. 168 Phường/Xã: ", "Điểm ngập sống, 122 điểm CSGT và xếp hạng theo địa giới mới."),
        ("3. Diễn biến 6 giờ & 4. Tốc độ thu thập: ", "Biểu đồ xu hướng ngập nặng / đã rút và lưu lượng từng nguồn."),
        ("5. Dòng tin Hiện trường: ", "Xem nội dung tin, kết quả AI, điểm tin cậy và mở nguồn gốc."),
        ("6. Sức khỏe HT & 7. Quản lý Tài khoản: ", "Theo dõi trạng thái dịch vụ và xoay vòng 9 tài khoản thu thập."),
    ], font_size=13.5, bullet_color=C_NAVY_MID, space_after=9.0)

    add_bottom_strip(s10, y + 4.02, [
        ("2,8 ms", "Tải dữ liệu bản đồ"),
        ("Nhanh hơn 70×", "Dự phòng khi mất Redis"),
        ("Phím tắt 1 – 7", "7 màn hình • Làm mới 3s"),
    ])

    # --------------------------------------------------------------------------
    # SLIDE 11: GIAO DIỆN VẬN HÀNH THỰC TẾ (UPDATED LUCIDE UI SCREENSHOT)
    # --------------------------------------------------------------------------
    s11 = add_blank_slide(
        prs,
        notes="Đây là ảnh chụp thật giao diện vận hành RadiNet với bộ icon chuẩn. Cột bên trái hiển thị dòng tin đa nguồn kèm kết quả AI PhoBERT trích trực tiếp từ văn bản và tỷ lệ xác thực. Bên phải là bản đồ nhiệt hiển thị rõ 4 lớp màu: điểm tuyến đường màu đỏ, khu vực phường/xã màu tím, Cổng 1022 màu xanh dương và 122 điểm CSGT màu vàng."
    )
    y = add_header(s11, "Giao diện Vận hành Thực tế (Hệ thống RadiNet)", section_tag="PHẦN 4 • DEMO THỰC TẾ",
                   subtitle="Ảnh chụp hệ thống đang chạy thật: hiển thị dòng tin đa nguồn, bộ ba AI PhoBERT và 4 lớp màu bản đồ")

    add_picture_fitted(s11, FIG_DIR / "fig_se363_06_dashboard_ui.png", 0.54, y + 0.02, 8.55, 4.66, border=True)

    callouts = [
        ("1. Dòng tin Đa nguồn", "Hiển thị tức thời các sự cố từ Facebook, TikTok, Báo chí và Cổng 1022 TP.HCM."),
        ("2. Bộ ba AI & Tin cậy", "Mỗi thẻ đều gắn địa điểm, mức ngập do PhoBERT trích trực tiếp và điểm xác thực."),
        ("3. Bản đồ 4 Lớp màu", "Phân biệt rõ điểm tuyến đường (đỏ), khu vực phường/xã (tím), 1022 (xanh) và 122 CSGT (vàng)."),
        ("4. Điều khiển Dễ dàng", "Nút cào tin tức thời, định vị 'Quanh tôi', làm mới 3s và chuyển nhanh Live / Mô phỏng."),
    ]
    for i, (ct, cd) in enumerate(callouts):
        cy = y + 0.04 + i * 1.17
        accent = C_NAVY if i % 2 == 0 else C_NAVY_MID
        tx, ty, tw, th = add_flat_card(s11, 9.28, cy, 3.52, 1.06, title=ct, fill_rgb=C_BG_CARD,
                                       border_rgb=C_BORDER, left_accent=accent, title_size=13.0)
        add_textbox(s11, tx, ty - 0.04, tw, 0.54, cd, font_size=11.4, color=C_SLATE, align=PP_ALIGN.LEFT)

    # --------------------------------------------------------------------------
    # SLIDE 12: KỊCH BẢN KIỂM THỬ CHỊU TẢI & PHỤC HỒI SỰ CỐ
    # --------------------------------------------------------------------------
    s12 = add_blank_slide(
        prs,
        notes="Nhóm không chỉ chạy thử vài mẫu lẻ mà kiểm thử qua 4 kịch bản thực tế trên cụm Docker: tải cao 10 tin/giây, tải bền bỉ 5 phút, tắt đột ngột tiến trình và tắt Redis giữa chừng, cùng 70 bài kiểm thử tự động — tất cả đều đạt 0 bản ghi trùng và phục hồi 100%."
    )
    y = add_header(s12, "Kịch bản Kiểm thử Chịu tải & Phục hồi Sự cố", section_tag="PHẦN 4 • KIỂM THỬ",
                   subtitle="Kiểm chứng độ ổn định thực tế trên cụm Docker (Kafka • PySpark • Delta Lake • Redis)")

    kpis = [
        ("1.230 / 1.230 (0 trùng)", "KỊCH BẢN 1 — TẢI ĐỘT BIẾN CAO", C_NAVY,
         "• Đẩy liên tục 10 sự kiện/giây trong 2 phút kèm 30 tin dồn.\n"
         "• Xử lý trọn vẹn vào bảng lịch sử ~10.000 dòng, 0 bản ghi trùng."),
        ("1.530 / 1.530 (0 trùng)", "KỊCH BẢN 2 — TẢI BỀN BỈ 5 PHÚT", C_NAVY_MID,
         "• Chạy liên tục 5 sự kiện/giây suốt 5 phút qua 20 lô xử lý.\n"
         "• Hệ thống ổn định, giải phóng hết hàng đợi sau 25,7 giây."),
        ("Phục hồi 100% (0 mất)", "KỊCH BẢN 3 — TẮT ĐỘT NGỘT & NGẮT REDIS", C_NAVY_MID,
         "• Chủ động ngắt tiến trình xử lý giữa chừng và tắt/bật lại Redis.\n"
         "• Sau khởi động lại, dữ liệu gốc, lịch sử và bản đồ khớp tuyệt đối."),
        ("70 / 70 Đạt (89 bài)", "KỊCH BẢN 4 — KIỂM THỬ TỰ ĐỘNG", C_NAVY,
         "• Kiểm tra tự động toàn bộ luồng xử lý, gom nhóm, chống tin giả và dữ liệu AI.\n"
         "• Luồng trực tiếp từ lúc thu thập đến bản đồ chỉ mất trung vị 19 giây."),
    ]
    pos4 = [(0.54, y + 0.06), (6.78, y + 0.06), (0.54, y + 2.38), (6.78, y + 2.38)]
    for (big, tag, col, desc), (kx, ky) in zip(kpis, pos4):
        add_flat_card(s12, kx, ky, 6.02, 2.14, fill_rgb=C_BG_CARD, border_rgb=C_BORDER, left_accent=col)
        add_textbox(s12, kx + 0.24, ky + 0.12, 5.55, 0.26, tag, font_size=10.5, bold=True, color=C_MUTED, align=PP_ALIGN.LEFT)
        add_textbox(s12, kx + 0.24, ky + 0.38, 5.55, 0.46, big, font_size=21.5, bold=True, color=col, align=PP_ALIGN.LEFT)
        add_textbox(s12, kx + 0.24, ky + 0.90, 5.55, 1.12, desc, font_size=12.8, color=C_SLATE, align=PP_ALIGN.LEFT)

    # --------------------------------------------------------------------------
    # SLIDE 13 (NEW): BIỂU ĐỒ HIỆU NĂNG HỆ THỐNG — TỐC ĐỘ & ĐỊNH VỊ
    # --------------------------------------------------------------------------
    s13 = add_blank_slide(
        prs,
        notes="Slide này trực quan hóa 2 kết quả đo hiệu năng nổi bật nhất. Bên trái là tốc độ phản hồi: tải bản đồ chỉ 2,8 mili-giây và tự chuyển dự phòng khi mất Redis nhanh hơn 70 lần so với trước khi tối ưu. Bên phải là độ chính xác định vị tăng lên 100% với sai số tim đường bằng 0 mét."
    )
    y = add_header(s13, "Đo Hiệu năng — Tốc độ Phản hồi & Độ chính xác Định vị", section_tag="PHẦN 4 • BENCHMARK",
                   subtitle="So sánh trực quan tốc độ xử lý từng tầng và cải thiện độ chính xác trước – sau tối ưu")
    add_picture_fitted(s13, FIG_DIR / "fig_slide_13_perf_chart.png", 0.52, y - 0.02, 12.30, 4.74, border=False)

    # --------------------------------------------------------------------------
    # SLIDE 14 (SEPARATE): KẾT LUẬN & HƯỚNG PHÁT TRIỂN
    # --------------------------------------------------------------------------
    s14 = add_blank_slide(
        prs,
        notes="Tóm lại, Nhóm 9 đã hoàn chỉnh toàn bộ hệ thống RadiNet 5 tầng, đạt đủ độ tin cậy, tốc độ và độ chính xác định vị. Trong thời gian tới, nhóm dự kiến chạy xử lý video trên máy chủ GPU riêng và kết nối thêm camera giao thông để dự báo ngập sớm."
    )
    y = add_header(s14, "Kết luận & Hướng Phát triển", section_tag="PHẦN 5 • TỔNG KẾT",
                   subtitle="Tổng kết những thành quả chính đạt được và định hướng mở rộng tiếp theo")

    tx1, ty1, tw1, th1 = add_flat_card(
        s14, 0.54, y + 0.08, 6.00, 4.44,
        title="Thành tựu Chính Đạt được",
        fill_rgb=C_BG_CARD, border_rgb=C_BORDER, header_fill=C_NAVY, title_size=16.0
    )
    add_bullets(s14, tx1, ty1 + 0.12, tw1, th1, [
        ("Hoàn chỉnh hệ thống Big Data 5 tầng: ", "Chạy ổn định trên Docker, đạt 0 bản ghi trùng lặp và phục hồi 100% khi sự cố."),
        ("Bản đồ đường phố ngoại tuyến chuẩn xác: ", "Phủ 88.012 đường, 168 phường/xã mới & 122 điểm CSGT với sai số 0 m."),
        ("Phản hồi bản đồ tức thời: ", "Đọc bản đồ chỉ 2,8 ms; tự chuyển dự phòng nhanh hơn 70 lần khi mất Redis."),
        ("AI đa phương thức & chống tin giả: ", "Xử lý cả chữ lẫn ảnh/video, đối chiếu mưa thực và hiển thị trên 7 phân hệ."),
    ], font_size=13.8, bullet_color=C_NAVY, space_after=12.0)

    tx2, ty2, tw2, th2 = add_flat_card(
        s14, 6.80, y + 0.08, 6.00, 4.44,
        title="Hạn chế & Hướng Phát triển",
        fill_rgb=C_WHITE, border_rgb=C_BORDER, header_fill=C_NAVY_MID, title_size=16.0
    )
    add_bullets(s14, tx2, ty2 + 0.12, tw2, th2, [
        ("Tăng tốc xử lý video bằng GPU: ", "Hiện chạy video trên CPU mất ~18 giây → tách xử lý video chạy nền trên máy chủ có GPU riêng."),
        ("Nâng cấp độ chính xác AI: ", "Tiếp tục mở rộng chuẩn hóa bộ dữ liệu và tối ưu các mô hình AI gọn nhẹ hơn."),
        ("Đa dạng nguồn dữ liệu mở: ", "Giảm phụ thuộc chính sách mạng xã hội, bổ sung thêm nguồn tin địa phương."),
        ("Dự báo ngập sớm 30–60 phút: ", "Tích hợp thêm camera giao thông TP.HCM kết hợp dữ liệu radar mưa."),
    ], font_size=13.8, bullet_color=C_NAVY_MID, space_after=12.0)

    # --------------------------------------------------------------------------
    # SLIDE 15 (DEDICATED SEPARATE THANK YOU SLIDE)
    # --------------------------------------------------------------------------
    s15 = add_blank_slide(
        prs,
        notes="Phần trình bày của Nhóm 9 đến đây là kết thúc. Xin trân trọng cảm ơn thầy và các bạn đã lắng nghe. Nhóm rất mong nhận được câu hỏi, góp ý và xin phép sẵn sàng demo trực tiếp hệ thống!"
    )
    add_flat_card(s15, 1.15, 1.72, 11.03, 4.38, fill_rgb=C_BG_CARD, border_rgb=C_BORDER_DK)

    # Top accent bar on thank-you card
    tbar = s15.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.15), Inches(1.72), Inches(11.03), Inches(0.10))
    disable_shadow(tbar)
    tbar.fill.solid()
    tbar.fill.fore_color.rgb = C_NAVY
    tbar.line.fill.background()

    add_textbox(
        s15, 1.45, 2.15, 10.43, 1.35,
        "CẢM ƠN THẦY VÀ CÁC BẠN\nĐÃ LẮNG NGHE!",
        font_size=36, bold=True, color=C_NAVY
    )

    qa = s15.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(3.45), Inches(3.72), Inches(6.43), Inches(0.58))
    disable_shadow(qa)
    qa.fill.solid()
    qa.fill.fore_color.rgb = C_NAVY_MID
    qa.line.fill.background()
    add_textbox(s15, 3.45, 3.72, 6.43, 0.58,
                "Q & A   •   HỎI ĐÁP & DEMO TRỰC TIẾP HỆ THỐNG",
                font_size=15.0, bold=True, color=C_WHITE)

    add_textbox(
        s15, 1.65, 4.62, 10.03, 0.45,
        "Nhóm 9  —  Trần Minh Thuận (24521746)  •  Phan Huỳnh Hưng (24520623)",
        font_size=15.5, bold=True, color=C_SLATE_DK
    )
    add_textbox(
        s15, 1.65, 5.14, 10.03, 0.42,
        "Đồ án SE363.R11 – Khoa Công nghệ Phần mềm, UIT  |  github.com/SE363-HVT/urban-flood-monitor",
        font_size=13.0, bold=False, color=C_SLATE
    )


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    prs = Presentation(str(TEMPLATE_PPTX))
    clear_existing_slides(prs)
    build_slides(prs)
    try:
        prs.save(str(OUT_PPTX_PRIMARY))
        print(f"[OK] SAVED_PPTX={OUT_PPTX_PRIMARY} ({OUT_PPTX_PRIMARY.stat().st_size:,} bytes)")
    except PermissionError:
        prs.save(str(OUT_PPTX_FALLBACK))
        print(f"[LOCKED_FALLBACK] SAVED_PPTX={OUT_PPTX_FALLBACK} ({OUT_PPTX_FALLBACK.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
