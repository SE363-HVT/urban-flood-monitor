#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
scripts/figures/build_se363_docx_report_v2.py
--------------------------------------------------------------------------------
Builds the upgraded, honors-grade UIT SE363 Final Course Project Report (v2.0)
directly from the official UIT Word template:
  Input:  D:\SE363_RAWDATA\Template_Do_An_Mon_Hoc_VN (3).docx
  Output: D:\SE363_RAWDATA\documents\se363_final_report\SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.docx

Upgrades in this release:
  - 11 large-font, dedicated, single-topic figures (un-merged, zero cramped 3-in-1 collages),
    including the new 4-Stage Dataset Standardization Flowchart (Hinh 3).
  - Elevated UIT thesis typography: Heading 1 navy bottom rules, Heading 2 steel-blue
    left accent bars, clean callout boxes (concrete Vietnamese ASTE example, LogReg formula,
    1-command demo box, key scientific findings box), larger legible tables (9.0-9.8pt)
    with zero mid-word/mid-number wraps, and smooth natural pagination (~32-34 pages).
  - Every table caption ("Bảng X.") strictly BELOW its table; every figure caption ("Hình X.")
    strictly BELOW its figure.
  - 100% grounded in verified locked metrics across Stage 1, Phase A, Phase B & Task C1.
"""
import json
import re
from pathlib import Path

import docx
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

ROOT_DIR = Path(__file__).resolve().parents[2]
TEMPLATE_PATH = ROOT_DIR / "Template_Do_An_Mon_Hoc_VN (3).docx"
OUT_DIR = ROOT_DIR / "documents" / "se363_final_report"
FIG_V2 = OUT_DIR / "figures_v2"
FIG_V1 = OUT_DIR / "figures"
IAA_FIG = ROOT_DIR / "data" / "audit" / "iaa_4rounds" / "iaa_4rounds_learning_curve.png"
OUT_DOCX = OUT_DIR / "SE363.R11_Nhom9_BaoCaoDoAn_RadiNet_v2.docx"

UIT_NAVY = RGBColor(0x1E, 0x3A, 0x5F)
UIT_BLUE = RGBColor(0x36, 0x5B, 0x85)
DARK_TEXT = RGBColor(0x1A, 0x20, 0x2C)
MUTED_TEXT = RGBColor(0x47, 0x55, 0x69)


# ==============================================================================
# XML / STYLING HELPERS
# ==============================================================================
def add_field(paragraph, instr_text: str, default_text: str = "",
              font_name: str = "Times New Roman", font_size: float = 11.5,
              bold: bool = False, italic: bool = False, color: RGBColor = UIT_NAVY):
    def _mk_run(text: str | None = None):
        r = paragraph.add_run(text if text is not None else "")
        r.font.name = font_name
        r.font.size = Pt(font_size)
        r.bold = bold
        r.italic = italic
        r.font.color.rgb = color
        return r

    r_begin = _mk_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    r_begin._r.append(fld_begin)

    r_instr = _mk_run()
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {instr_text} "
    r_instr._r.append(instr)

    r_sep = _mk_run()
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    r_sep._r.append(fld_sep)

    _mk_run(default_text)

    r_end = _mk_run()
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    r_end._r.append(fld_end)


def set_paragraph_border(p, bottom=None, left=None):
    pPr = p._p.get_or_add_pPr()
    existing = pPr.find(qn("w:pBdr"))
    if existing is not None:
        pPr.remove(existing)
    parts = []
    if bottom:
        sz, col, sp = bottom
        parts.append(f'<w:bottom w:val="single" w:sz="{sz}" w:space="{sp}" w:color="{col}"/>')
    if left:
        sz, col, sp = left
        parts.append(f'<w:left w:val="single" w:sz="{sz}" w:space="{sp}" w:color="{col}"/>')
    pPr.append(parse_xml(f'<w:pBdr {nsdecls("w")}>{"".join(parts)}</w:pBdr>'))


def set_cell_shading(cell, hex_color: str):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:shd")):
        tcPr.remove(old)
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))


def set_cell_margins(cell, top=55, bottom=55, left=80, right=80):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:tcMar")):
        tcPr.remove(old)
    tcPr.append(parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'  <w:top w:w="{top}" w:type="dxa"/>'
        f'  <w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'  <w:left w:w="{left}" w:type="dxa"/>'
        f'  <w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    ))


def set_table_borders(table, border_color="CBD5E1", strong_color="1E3A5F"):
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="10" w:space="0" w:color="{strong_color}"/>'
        f'  <w:bottom w:val="single" w:sz="10" w:space="0" w:color="{strong_color}"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
        f'  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        f'  <w:left w:val="none"/>'
        f'  <w:right w:val="none"/>'
        f'</w:tblBorders>'
    ))


def prevent_row_split(row):
    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))


def set_repeat_header(row):
    row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))


def set_update_fields_on_open(doc):
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        el = OxmlElement("w:updateFields")
        el.set(qn("w:val"), "true")
        settings.append(el)


def _append_formatted_runs(p, text: str, base_size: float = 13.0):
    def _soft_break_code(code_str: str) -> str:
        if len(code_str) < 16:
            return code_str
        return code_str.replace("/", "/\u200b").replace("_", "_\u200b")

    def _emit(chunk: str, bold: bool = False, italic: bool = False):
        for st in re.split(r"(`[^`]+`)", chunk):
            if not st:
                continue
            if st.startswith("`") and st.endswith("`") and len(st) > 2:
                r = p.add_run(_soft_break_code(st[1:-1]))
                r.font.name = "Consolas"
                r.font.size = Pt(max(base_size - 2.0, 8.8))
                r.bold = bold
                r.italic = italic
                r.font.color.rgb = UIT_NAVY
            else:
                r = p.add_run(st)
                r.font.name = "Times New Roman"
                r.font.size = Pt(base_size)
                r.bold = bold
                r.italic = italic
                r.font.color.rgb = DARK_TEXT

    for tok in re.split(r"(\*\*.*?\*\*|\*[^*\n]+?\*|`[^`]+`)", text):
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
            _emit(tok[2:-2], bold=True, italic=False)
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
            _emit(tok[1:-1], bold=False, italic=True)
        else:
            _emit(tok, bold=False, italic=False)


def add_h1(doc, text: str, page_break_before: bool = False, with_rule: bool = True):
    p = doc.add_paragraph(style="Heading 1")
    p.paragraph_format.page_break_before = page_break_before
    p.paragraph_format.space_before = Pt(14 if not page_break_before else 4)
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.keep_with_next = True
    if with_rule:
        set_paragraph_border(p, bottom=("12", "1E3A5F", "5"))
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(16)
    r.bold = True
    r.font.color.rgb = UIT_NAVY
    return p


def add_h2(doc, text: str):
    p = doc.add_paragraph(style="Heading 2")
    p.paragraph_format.space_before = Pt(13)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.keep_with_next = True
    set_paragraph_border(p, left=("18", "365B85", "7"))
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(14.5)
    r.bold = True
    r.font.color.rgb = UIT_NAVY
    return p


def add_h3(doc, text: str):
    p = doc.add_paragraph(style="Heading 3")
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.18
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(13.5)
    r.bold = True
    r.font.color.rgb = UIT_BLUE
    return p


def add_body(doc, text: str, first_line_indent: float = 0.35, space_after: float = 6.0,
             line_spacing: float = 1.28, keep_with_next: bool = False):
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Inches(first_line_indent)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    p.paragraph_format.keep_with_next = keep_with_next
    _append_formatted_runs(p, text, base_size=13.0)
    return p


def add_bullet(doc, lead_bold: str, body_text: str):
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Inches(0.32)
    p.paragraph_format.first_line_indent = Inches(-0.18)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4.5)
    p.paragraph_format.line_spacing = 1.25

    rb = p.add_run("•  ")
    rb.font.name = "Times New Roman"
    rb.font.size = Pt(13)
    rb.bold = True
    rb.font.color.rgb = UIT_NAVY
    if lead_bold:
        rl = p.add_run(lead_bold)
        rl.font.name = "Times New Roman"
        rl.font.size = Pt(13)
        rl.bold = True
        rl.font.color.rgb = DARK_TEXT
    _append_formatted_runs(p, body_text, base_size=13.0)
    return p


def add_callout(doc, title: str, lines: list[str], is_code: bool = False, accent_hex: str = "1E3A5F"):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    cell = tbl.cell(0, 0)
    cell.width = Inches(6.27)
    set_cell_shading(cell, "F8FAFC" if is_code else "F1F5F9")
    set_cell_margins(cell, top=105, bottom=105, left=160, right=140)
    prevent_row_split(tbl.rows[0])

    cell._tc.get_or_add_tcPr().append(parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'  <w:left w:val="single" w:sz="24" w:space="0" w:color="{accent_hex}"/>'
        f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'</w:tcBorders>'
    ))

    p0 = cell.paragraphs[0]
    p0.paragraph_format.space_before = Pt(0)
    p0.paragraph_format.space_after = Pt(4)
    p0.paragraph_format.line_spacing = 1.18
    rt = p0.add_run(title)
    rt.font.name = "Times New Roman"
    rt.font.size = Pt(12.0)
    rt.bold = True
    rt.font.color.rgb = UIT_NAVY

    for idx, line in enumerate(lines):
        p = cell.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2.5 if idx < len(lines) - 1 else 0)
        p.paragraph_format.line_spacing = 1.18
        if is_code:
            r = p.add_run(line)
            r.font.name = "Consolas"
            r.font.size = Pt(9.5)
            r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            _append_formatted_runs(p, line, base_size=11.8)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(5)


def add_figure(doc, img_path: Path, seq_num: int, caption_text: str, width_in: float = 6.26):
    """Embed crisp figure with caption strictly BELOW the image."""
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(4)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Inches(width_in))

    p_cap = doc.add_paragraph(style="Caption")
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(2)
    p_cap.paragraph_format.space_after = Pt(10)
    p_cap.paragraph_format.line_spacing = 1.16

    r1 = p_cap.add_run("Hình ")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(11.5)
    r1.bold = True
    r1.italic = True
    r1.font.color.rgb = UIT_NAVY
    add_field(p_cap, r"SEQ Hình \* ARABIC", str(seq_num),
              font_name="Times New Roman", font_size=11.5, bold=True, italic=True)
    r2 = p_cap.add_run(f". {caption_text}")
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(11.5)
    r2.italic = True
    r2.font.color.rgb = DARK_TEXT


def add_styled_table(doc, seq_num: int, caption_text: str, headers: list[str],
                     rows: list[list[str]], col_widths_in: list[float],
                     aligns: list[int] | None = None, font_size: float = 9.5,
                     page_break_before: bool = False, cell_pad_v: int = 52,
                     highlight_rows: set[int] | None = None, keep_together: bool = False):
    """Honors-grade academic table with dynamic SEQ Bảng caption strictly BELOW the table."""
    if page_break_before:
        p_br = doc.add_paragraph()
        p_br.paragraph_format.space_before = Pt(0)
        p_br.paragraph_format.space_after = Pt(0)
        p_br.add_run().add_break(docx.enum.text.WD_BREAK.PAGE)
    else:
        sp = doc.add_paragraph()
        sp.paragraph_format.space_before = Pt(6)
        sp.paragraph_format.space_after = Pt(0)
        sp.paragraph_format.line_spacing = 1.0
        sp.paragraph_format.keep_with_next = True

    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl)

    hdr_row = tbl.rows[0]
    set_repeat_header(hdr_row)
    prevent_row_split(hdr_row)
    for j, h_text in enumerate(headers):
        cell = hdr_row.cells[j]
        cell.width = Inches(col_widths_in[j])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, "1E3A5F")
        set_cell_margins(cell, top=70, bottom=70, left=75, right=75)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.10
        p.paragraph_format.keep_with_next = True
        r = p.add_run(h_text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(font_size)
        r.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    hl = highlight_rows or set()
    for i, r_data in enumerate(rows):
        row = tbl.rows[i + 1]
        prevent_row_split(row)
        is_last = (i == len(rows) - 1)
        bg = "E6F0F6" if i in hl else ("F8FAFC" if i % 2 == 1 else "FFFFFF")
        for j, val in enumerate(r_data):
            cell = row.cells[j]
            cell.width = Inches(col_widths_in[j])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=cell_pad_v, bottom=cell_pad_v, left=75, right=75)
            p = cell.paragraphs[0]
            p.alignment = aligns[j] if (aligns and j < len(aligns)) else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.14
            if is_last or keep_together:
                p.paragraph_format.keep_with_next = True
            _append_formatted_runs(p, val, base_size=font_size)

    # Caption strictly BELOW the table
    p_cap = doc.add_paragraph(style="Caption")
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(5)
    p_cap.paragraph_format.space_after = Pt(10)
    p_cap.paragraph_format.line_spacing = 1.16

    r1 = p_cap.add_run("Bảng ")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(11.5)
    r1.bold = True
    r1.italic = True
    r1.font.color.rgb = UIT_NAVY
    add_field(p_cap, r"SEQ Bảng \* ARABIC", str(seq_num),
              font_name="Times New Roman", font_size=11.5, bold=True, italic=True)
    r2 = p_cap.add_run(f". {caption_text}")
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(11.5)
    r2.italic = True
    r2.font.color.rgb = DARK_TEXT


def add_reference(doc, num: int, ref_text: str):
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Inches(0.42)
    p.paragraph_format.first_line_indent = Inches(-0.42)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(5.0)
    p.paragraph_format.line_spacing = 1.20
    r_num = p.add_run(f"[{num}]\t")
    r_num.font.name = "Times New Roman"
    r_num.font.size = Pt(12)
    r_num.bold = True
    r_num.font.color.rgb = UIT_NAVY
    _append_formatted_runs(p, ref_text, base_size=12.0)


# ==============================================================================
# COVER PAGE & FRONT MATTER
# ==============================================================================
def update_cover_and_front_matter(doc):
    set_update_fields_on_open(doc)
    sec = doc.sections[0]
    sec.different_first_page_header_footer = True

    hdr = sec.header
    if hdr.paragraphs:
        hp = hdr.paragraphs[0]
        hp.text = ""
        r = hp.add_run("Báo cáo Đồ án SE363.R11 — Hệ thống Giám sát Ngập lụt Đô thị RadiNet (Bản v2.0)\tNhóm 9")
        r.font.name = "Times New Roman"
        r.font.size = Pt(10.5)
        r.italic = True
        r.font.color.rgb = MUTED_TEXT

    ftr = sec.footer
    if "PAGE" not in ftr._element.xml:
        fp = ftr.paragraphs[0] if ftr.paragraphs else ftr.add_paragraph()
        fp.text = ""
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r_pre = fp.add_run("Trang ")
        r_pre.font.name = "Times New Roman"
        r_pre.font.size = Pt(10.5)
        r_pre.font.color.rgb = MUTED_TEXT
        add_field(fp, "PAGE", "1", font_name="Times New Roman", font_size=10.5)

    def _set_p_runs(p, parts):
        p.text = ""
        for txt, bold, italic, size_pt, color in parts:
            r = p.add_run(txt)
            r.font.name = "Times New Roman"
            if size_pt is not None:
                r.font.size = Pt(size_pt)
            if bold is not None:
                r.bold = bold
            if italic is not None:
                r.italic = italic
            if color is not None:
                r.font.color.rgb = color

    _set_p_runs(doc.paragraphs[0], [("TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN, ĐHQG-HCM", True, False, 13.5, UIT_NAVY)])
    _set_p_runs(doc.paragraphs[1], [("KHOA CÔNG NGHỆ PHẦN MỀM", True, False, 15.0, UIT_NAVY)])
    _set_p_runs(doc.paragraphs[5], [("BÁO CÁO ĐỒ ÁN MÔN HỌC", True, False, 18.0, UIT_NAVY)])
    p6 = doc.paragraphs[6]
    p6.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p6.paragraph_format.space_before = Pt(8)
    p6.paragraph_format.space_after = Pt(8)
    p6.paragraph_format.line_spacing = 1.25
    _set_p_runs(p6, [
        ("ĐỀ TÀI:\n", True, False, 15.0, DARK_TEXT),
        ("HỆ THỐNG GIÁM SÁT VÀ CẢNH BÁO NGẬP LỤT ĐÔ THỊ\n"
         "THỜI GIAN THỰC TRÊN NỀN TẢNG DỮ LIỆU LỚN\n"
         "VÀ AI ĐA PHƯƠNG THỨC (RADINET)", True, False, 15.0, UIT_NAVY),
    ])
    for idx in (7, 8, 9):
        doc.paragraphs[idx].paragraph_format.space_before = Pt(0)
        doc.paragraphs[idx].paragraph_format.space_after = Pt(2)
    _set_p_runs(doc.paragraphs[10], [
        ("Môn học: ", True, False, 13.0, DARK_TEXT),
        ("SE363.R11 – Phát triển ứng dụng trên nền tảng dữ liệu lớn", False, False, 13.0, DARK_TEXT),
    ])
    _set_p_runs(doc.paragraphs[11], [
        ("Giảng viên hướng dẫn: ", True, False, 13.0, DARK_TEXT),
        ("TS. Đỗ Trọng Hợp, ThS. Nguyễn Ngọc Quí", False, False, 13.0, DARK_TEXT),
    ])
    _set_p_runs(doc.paragraphs[12], [("Thực hiện bởi nhóm 9, bao gồm:", True, False, 13.0, DARK_TEXT)])
    _set_p_runs(doc.paragraphs[13], [("Trần Minh Thuận\t24521746", False, False, 13.0, DARK_TEXT)])
    _set_p_runs(doc.paragraphs[14], [("Phan Huỳnh Hưng\t24520623", False, False, 13.0, DARK_TEXT)])
    _set_p_runs(doc.paragraphs[16], [
        ("Thời gian thực hiện: ", True, False, 13.0, DARK_TEXT),
        ("09/2026 – 12/2026 (Bản hoàn thiện chốt 30/12/2026)", False, False, 13.0, DARK_TEXT),
    ])
    p15_el = doc.paragraphs[15]._element
    p15_el.getparent().remove(p15_el)

    body = doc.element.body
    children = list(body)
    sdt_idx = next(i for i, ch in enumerate(children) if ch.tag.endswith("}sdt"))
    for ch in children[sdt_idx + 1:]:
        if not ch.tag.endswith("}sectPr"):
            body.remove(ch)

    if "table of figures" in doc.styles:
        tof_st = doc.styles["table of figures"]
        tof_st.font.name = "Times New Roman"
        tof_st.font.size = Pt(11.0)
        tof_st.paragraph_format.space_before = Pt(0)
        tof_st.paragraph_format.space_after = Pt(2.5)
        tof_st.paragraph_format.line_spacing = 1.12

    add_h1(doc, "DANH SÁCH HÌNH, BẢNG", page_break_before=True, with_rule=True)

    p_lh = doc.add_paragraph()
    p_lh.paragraph_format.space_before = Pt(4)
    p_lh.paragraph_format.space_after = Pt(4)
    r_lh = p_lh.add_run("Danh sách Hình")
    r_lh.font.name = "Times New Roman"
    r_lh.font.size = Pt(13.0)
    r_lh.bold = True
    r_lh.font.color.rgb = UIT_NAVY
    p_tof_h = doc.add_paragraph(style="table of figures")
    p_tof_h.paragraph_format.space_after = Pt(8)
    add_field(p_tof_h, 'TOC \\h \\z \\c "Hình"', "(Cập nhật tự động qua Word)", font_size=11.0, italic=True)

    p_lb = doc.add_paragraph()
    p_lb.paragraph_format.space_before = Pt(8)
    p_lb.paragraph_format.space_after = Pt(4)
    r_lb = p_lb.add_run("Danh sách Bảng")
    r_lb.font.name = "Times New Roman"
    r_lb.font.size = Pt(13.0)
    r_lb.bold = True
    r_lb.font.color.rgb = UIT_NAVY
    p_tof_b = doc.add_paragraph(style="table of figures")
    p_tof_b.paragraph_format.space_after = Pt(8)
    add_field(p_tof_b, 'TOC \\h \\z \\c "Bảng"', "(Cập nhật tự động qua Word)", font_size=11.0, italic=True)


# ==============================================================================
# BODY CONTENT (HONORS-GRADE, 11 LARGE FIGURES, 12 CLEAN TABLES, ZERO CRAMPING)
# ==============================================================================
def write_report_body(doc):
    # ------------------------------------------------------------------
    # TÓM TẮT
    # ------------------------------------------------------------------
    add_h1(doc, "TÓM TẮT", page_break_before=True, with_rule=True)
    add_body(
        doc,
        "Ngập lụt đô thị do mưa lớn cục bộ kết hợp triều cường là bài toán dân sinh cấp thiết tại Thành phố Hồ Chí Minh "
        "và vùng đô thị mở rộng. Do mạng lưới cảm biến thủy văn vật lý có chi phí đầu tư cao và độ phủ còn thưa, việc khai "
        "thác dòng tin phản ánh từ người dân, cơ quan báo chí và mạng xã hội là hướng tiếp cận giàu tiềm năng nhưng đối mặt "
        "nhiều thách thức về độ tin cậy tin báo, định vị địa danh trùng tên và độ trễ xử lý. Trong khuôn khổ đồ án môn học "
        "**SE363 – Phát triển ứng dụng trên nền tảng dữ liệu lớn**, nhóm 9 đã thiết kế, triển khai và kiểm định toàn diện "
        "hệ thống **RadiNet** — nền tảng giám sát ngập lụt đô thị thời gian thực kết hợp Big Data Streaming và AI đa phương thức.",
        space_after=3.5, line_spacing=1.10,
    )
    add_body(
        doc,
        "Hệ thống gồm **5 tầng tách biệt luồng ghi – đọc (CQRS)**: (1) Thu nạp đa nguồn song song 16 luồng miễn phí (<24 giờ) "
        "từ Cổng 1022 TP.HCM, VOV Giao Thông, 5 báo điện tử RSS, YouTube, Google News, bể 9 tài khoản Apify và chế độ mô phỏng "
        "3.818 sự kiện sạch; (2) Hàng đợi **Apache Kafka 4.3.1 (Pure KRaft)** kèm Dead-Letter Queue và Atomic Local Spool; "
        "(3) Xử lý luồng **PySpark 4.2.0** kết hợp **Delta Lake 4.4.1** (ACID MERGE chống trùng, tổng hợp 1 giờ Watermark 24h), "
        "bộ định vị **OSM SQLite ngoại tuyến** phủ 88.012 đoạn đường và 168 đơn vị hành chính theo Nghị quyết 1685/NQ-UBTVQH15 "
        "trên cả 3 vùng (TP.HCM cũ, Bình Dương cũ, Bà Rịa – Vũng Tàu cũ), dịch vụ **AI đa phương thức 2 nhánh** chạy cặp trọng "
        "số vận hành `HA1 AllSyn` (PhoBERT-base-v2 Fast Path và CLIP + PhoWhisper + BARTpho-syllable Slow Path bất đồng bộ) "
        "cùng **Động cơ Veracity hiệu chuẩn bằng Hồi quy Logistic**; (4) Kho nóng **Redis 7.2** có failover JSON dưới 100 ms; "
        "và (5) **Giao diện điều hành GIS 7 phân hệ** trên Leaflet và Apache ECharts.",
        space_after=3.5, line_spacing=1.10,
    )
    add_body(
        doc,
        "Tiếp thu đầy đủ 5 góp ý ngày 22/12/2026 của Giảng viên hướng dẫn, nhóm đã hoàn tất toàn bộ quy trình chuẩn hóa "
        "bộ dữ liệu **RadiNet v2.0 Clean** (**12.749 câu / 16.627 bộ ba**, gồm **6.880 câu thật sạch / 9.509 bộ ba**): "
        "đạt độ đồng thuận hai người chấm độc lập (Thuận và Hưng) qua 4 vòng Pilot tới **85,80% Triplet Strict F1** "
        "(92,61% IoU-50 ở vòng chốt R4, 85,39% trên tập test), hậu kiểm độc lập Expert QC 200 câu đạt **2,50% lỗi xác nhận** "
        "(<5%) và giảm dấu phẩy phi thập phân trong cụm mô tả từ **13,09% xuống 0,28%**. Trên bộ kiểm tra khóa duy nhất "
        "688 câu thật (959 bộ ba), **PhoBERT-base-v2 (AllSyn)** đạt **49,67% Strict F1** (**66,73% IoU-50**), vượt BiLSTM-CRF "
        "(44,04%), Gemma-26B 5-shot (23,43%) và Heuristic (18,56%). Kiểm định hệ thống mở rộng đạt **90,00%** đúng cấp địa danh "
        "trên 150 bài ngẫu nhiên độc lập (Wilson 95% CI: 84,16–93,85%, triệt tiêu **28 → 0 ca nhảy xa >1,5 km**), **95,43% F1** "
        "với Veracity Hồi quy Logistic 5-fold CV (giảm 26 báo nhầm) và **86,96% F1** trên tập mới độc lập Lượt 3. Ở chuỗi thực "
        "nghiệm chuyên sâu Đợt B, nhóm chứng minh tác động vượt trội của dữ liệu gán tay (`H1 − H3 = +10,56` điểm ở PhoBERT và "
        "`+13,17` điểm ở BARTpho, `p_Holm = 0,0000`), đối chiếu 6 phương pháp làm giàu `M0–M6` (`KS < 0,25`), phân tích giảm "
        "lỗi `E1–E6` (−11,47% / −7,99%) và kiểm tra chéo trên SemEval `14res/16res` (72,50% / 70,02%).",
        space_after=3.5, line_spacing=1.10,
    )

    # ------------------------------------------------------------------
    # CHƯƠNG I. TỔNG QUAN
    # ------------------------------------------------------------------
    add_h1(doc, "Chương I. TỔNG QUAN", page_break_before=True)
    add_h2(doc, "1. Giới thiệu đề tài")

    add_h3(doc, "1.1. Bối cảnh và Bài toán thực tiễn")
    add_body(
        doc,
        "Thành phố Hồ Chí Minh và vùng đô thị mở rộng (gồm khu vực TP.HCM cũ, Bình Dương cũ và Bà Rịa – Vũng Tàu cũ sau sáp "
        "nhập hành chính theo Nghị quyết 1685/NQ-UBTVQH15) thường xuyên chịu tác động kép của mưa cực đoan và triều cường hệ "
        "thống sông Sài Gòn – Đồng Nai. Hệ thống trạm đo mực nước tự động vật lý có chi phí đầu tư, bảo trì cao nên mật độ phủ "
        "thưa, chưa theo sát được diễn biến ngập cục bộ theo từng tuyến đường. Trong khi đó, người dân, cơ quan báo chí, VOV Giao "
        "Thông và Cổng 1022 TP.HCM cập nhật thông tin kèm ảnh và video chỉ vài phút sau khi ngập xảy ra. Để chuyển hóa nguồn "
        "“cảm biến xã hội” này thành bản đồ cảnh báo tin cậy, hệ thống cần giải quyết đồng thời bốn thách thức kỹ thuật:"
    )
    add_bullet(doc, "Chống tin giả, ẩn dụ và clip ngập cũ (Veracity): ",
               "Mạng xã hội chứa nhiều tin rao vặt bất động sản, tin dự báo/chính sách, cách nói ẩn dụ (“bánh mì ngập nhân”) "
               "và video ngập cũ đăng lại. Cần cơ chế phân biệt bằng chứng ngập thực tế kết hợp học trọng số từ dữ liệu thay "
               "vì đặt trọng số cảm tính.")
    add_bullet(doc, "Định vị địa danh trùng tên trên 3 cụm Đại đô thị TP.HCM: ",
               "Các dịch vụ định vị trực tuyến bị giới hạn tốc độ và hay nhầm đường trùng tên giữa ba khu vực (ví dụ đường "
               "Trần Hưng Đạo hay Lê Hồng Phong có mặt ở cả trung tâm TP.HCM lẫn Vũng Tàu cách nhau hơn 60 km). Cần chỉ mục bản "
               "đồ ngoại tuyến phân vùng rõ 168 đơn vị hành chính mới và giữ sai số tim đường bằng 0 m.")
    add_bullet(doc, "Độ tin cậy luồng dữ liệu lớn (Streaming Reliability): ",
               "Khi mưa lớn gây tăng lưu lượng đột biến, đường ống phải đảm bảo không mất tin khi hàng đợi trục trặc, không "
               "ghi trùng khi khởi động lại từ checkpoint, và xử lý được tin đến muộn theo thời gian sự kiện (event-time).")
    add_bullet(doc, "Chuẩn hóa dữ liệu AI ASTE tiếng Việt sạch và nhất quán: ",
               "Các cụm mô tả ngập trong tiếng Việt thường dài, nhiều mệnh đề phụ; nếu ranh giới nhãn không thống nhất thì độ "
               "đồng thuận giữa người gán thấp và khó đánh giá khách quan các mô hình AI.")

    add_h3(doc, "1.2. Mục tiêu, Phạm vi và Đáp ứng Góp ý Giảng viên")
    add_body(
        doc,
        "Đề tài xây dựng trọn vẹn hệ thống **RadiNet** phủ **168 đơn vị hành chính cấp xã** (113 Phường, 54 Xã, 1 Đặc khu; "
        "102 thuộc TP.HCM cũ, 36 Bình Dương cũ và 30 Bà Rịa – Vũng Tàu cũ) cùng **122 điểm thường ngập CSGT PC08** (83 điểm "
        "ngập mưa, 39 điểm triều cường). Đặc biệt, bản hoàn thiện ngày 30/12/2026 đáp ứng đầy đủ cả **5 góp ý trọng tâm của "
        "Giảng viên hướng dẫn ngày 22/12/2026**: (1) hoàn tất Pilot IAA 4 vòng hai người độc lập kèm hậu kiểm Expert QC dưới "
        "5% và lưu đủ minh chứng; (2) lập một bảng kết quả ASTE chính duy nhất trên bộ khóa sạch RadiNet v2.0 Clean; (3) bổ "
        "sung mô hình tuần tự cổ điển **BiLSTM-CRF** và tổ hợp **Ensemble PhoBERT + BARTpho**; (4) chạy bảng **Ablation 6 cấu "
        "hình** kèm F1 riêng cho POS, NEU, NEG và chuỗi thực nghiệm đối chứng M0–M6, H1–H6; (5) mở rộng kiểm định định vị lên "
        "200 + 150 mẫu kèm khoảng tin cậy Wilson 95% và học trọng số Veracity bằng Hồi quy Logistic kiểm định chéo 5 phần."
    )

    add_h3(doc, "1.3. Liên hệ với nội dung môn học SE363 (Mô hình 5V)")
    add_body(
        doc,
        "RadiNet hiện thực hóa trực diện **5V của Dữ liệu lớn**: (1) **Volume** — tích lũy bản ghi đa nguồn trong Delta "
        "Lakehouse (tải kiểm thử hơn 10.000 dòng), CSDL đường OSM 47,4 MB (88.012 đoạn đường) và kho ngữ liệu ASTE 12.749 câu; "
        "(2) **Velocity** — xử lý luồng Kafka KRaft → PySpark Structured Streaming với độ trễ đầu–cuối khoảng 19 giây và phục vụ "
        "API bản đồ 2,77 ms; (3) **Variety** — hợp nhất JSON có cấu trúc (1022, Open-Meteo, GIS), bán cấu trúc (RSS, bài viết "
        "MXH) và phi cấu trúc (ảnh, âm thanh/video); (4) **Veracity** — động cơ xác thực 3 tầng hiệu chuẩn bằng Hồi quy Logistic "
        "(F1 95,43% trên 200 mẫu, 86,96% trên tập mới độc lập Lượt 3); và (5) **Value** — cung cấp bản đồ cảnh báo ngập theo "
        "tuyến đường và phường/xã phục vụ người dân và cơ quan điều hành."
    )

    add_h2(doc, "2. Cơ sở lý thuyết và Phương pháp Đánh giá")
    add_bullet(doc, "Apache Kafka 4.3.1 (Pure KRaft Mode): ",
               "Nền tảng truyền phát sự kiện phân tán dùng đồng thuận Raft nội tại thay thế ZooKeeper, giảm tiêu thụ RAM trên "
               "container và bảo toàn thứ tự bản tin trên từng phân vùng theo khóa định danh nguồn.")
    add_bullet(doc, "PySpark 4.2.0 Structured Streaming & Delta Lake 4.4.1: ",
               "Xử lý vi lô có lưu checkpoint kết hợp **Event-Time Watermark 24 giờ** để gom chính xác tin đến trễ, đồng thời "
               "dùng nhật ký giao dịch ACID (`_delta_log`) và lệnh `MERGE INTO` theo mã băm SHA-256 bảo đảm tính bất biến "
               "chống trùng lặp ở kiến trúc Lakehouse (Bronze / Silver / Gold Parquet).")
    add_bullet(doc, "Redis 7.2 & Mẫu kiến trúc CQRS: ",
               "Tách biệt hoàn toàn đường ghi phân tích nặng (Delta Lake) khỏi đường đọc thời gian thực (`GEO`, `ZSET`, TTL 24h), "
               "kết hợp cơ chế dò socket TCP 80 ms tự động chuyển sang tệp dự phòng JSON khi Redis gián đoạn.")
    add_bullet(doc, "Bài toán ASTE & Các họ kiến trúc AI: ",
               "**ASTE** (*Aspect–Sentiment Triplet Extraction*) trích xuất bộ ba `(Địa điểm, Cụm mô tả, Sắc thái)` với 3 lớp "
               "**NEG** (ngập/bất lợi), **NEU** (dự báo/trung tính), **POS** (nước rút/giải pháp), và nhãn rỗng `[]` cho câu "
               "ngoài phạm vi. Nhóm đánh giá cả mô hình tuần tự cổ điển (**BiLSTM-CRF**), bộ gắn thẻ span (**PhoBERT-base-v2**, "
               "**XLM-R-base**), mô hình sinh văn bản (**BARTpho-syllable**, **ViT5-base**, **mT5-base**), mô hình ngôn ngữ lớn "
               "(**Gemma-26B**, **Qwen3-4B**) cùng nhận diện ảnh (**CLIP ViT-B/32**) và giọng nói (**PhoWhisper-base**).")
    add_bullet(doc, "Thước đo đánh giá & Kiểm định thống kê chuẩn NCKH: ",
               "Mọi đánh giá ASTE báo cáo **Triplet Strict F1** trước tiên (khớp tuyệt đối vị trí địa điểm, vị trí cụm mô tả "
               "và sắc thái), kèm **IoU-50 F1** (giao trên hợp ≥ 50%) và F1 riêng từng lớp NEG / NEU / POS. Độ đồng thuận giữa "
               "hai người gán dùng **Cohen’s κ** (phân loại) và **Pairwise F1** (đoạn văn bản). Kiểm định chênh lệch mô hình sử "
               "dụng **Paired Bootstrap 10.000 lượt** (seed = 42, Koehn 2004) có hiệu chỉnh đa kiểm định **Holm–Bonferroni**; "
               "tỷ lệ định vị và QC báo kèm **khoảng tin cậy Wilson 95%**; và độ bám sát phân bố độ dài cụm mô tả của dữ liệu "
               "tăng cường được kiểm soát bằng thống kê **Kolmogorov–Smirnov** (`KS < 0,25`).")

    # ------------------------------------------------------------------
    # CHƯƠNG II. THIẾT KẾ HỆ THỐNG VÀ CHUẨN HÓA DỮ LIỆU
    # ------------------------------------------------------------------
    add_h1(doc, "Chương II. THIẾT KẾ HỆ THỐNG VÀ CHUẨN HÓA DỮ LIỆU", page_break_before=True)

    add_h2(doc, "1. Kiến trúc tổng thể 5 tầng")
    add_body(
        doc,
        "RadiNet được tổ chức thành **5 tầng xử lý khớp nối lỏng** kết hợp 4 khối phụ trợ (Chế độ mô phỏng và Local Spool, "
        "Dịch vụ AI 2 nhánh HA1 AllSyn, Delta Lakehouse và Cơ chế Failover). Thiết kế này bảo đảm khi có trục trặc cục bộ "
        "(mất kết nối Kafka, quá tải AI, giới hạn API thời tiết hoặc dừng Redis), toàn bộ hệ thống vẫn vận hành liên tục "
        "và không làm mất sự kiện.",
        keep_with_next=True,
    )
    add_figure(
        doc,
        FIG_V2 / "fig_v2_01_architecture.png",
        seq_num=1,
        caption_text="Kiến trúc tổng thể 5 tầng hệ thống RadiNet v2.0 tích hợp Big Data Streaming và AI Đa phương thức.",
        width_in=6.26,
    )
    add_styled_table(
        doc,
        seq_num=1,
        caption_text="Tổng hợp ngăn xếp công nghệ, cổng dịch vụ và vai trò từng phân hệ trong RadiNet v2.0.",
        headers=["Tầng / Phân hệ", "Công nghệ & Phiên bản", "Cổng / Lưu trữ", "Vai trò kỹ thuật chính"],
        rows=[
            ["**Tầng 1 – Thu nạp**", "Python ThreadPool (16 luồng), yt-dlp, Google News, Apify Pool", "HTTP/HTTPS, _ingress_spool",
             "Cào 5 nguồn miễn phí (<24h), 9 key Apify, mô phỏng 3.818 sự kiện, Atomic Spool."],
            ["**Tầng 2 – Hàng đợi**", "**Apache Kafka 4.3.1** (Pure KRaft), Kafka-UI", ":9092 (Ext), :29092, :8080 (UI)",
             "Đệm sự kiện phân tán (3 topics: live, sim, dlq), lưu giữ 24h, không cần ZooKeeper."],
            ["**Tầng 3a – Luồng**", "**PySpark 4.2.0** Structured Streaming", "Checkpoint cục bộ (foreachBatch)",
             "Đọc Kafka vi lô (120 tin/lô), định vị OSM, gọi AI :8001, Veracity LogReg & gom cụm."],
            ["**Tầng 3b – Lakehouse**", "**Delta Lake 4.4.1**, Snappy Parquet, DuckDB", "data/lakehouse (Bronze/Silver/Delta)",
             "Giao dịch ACID MERGE theo SHA-256, tổng hợp 1 giờ (Watermark 24h), nén 64 MB."],
            ["**Tầng 3c – AI Service**", "FastAPI + Uvicorn, PyTorch, **HA1 AllSyn** (PhoBERT, BARTpho, CLIP, PhoWhisper)", ":8001 (/api/v1/predict-*)",
             "Fast Path PhoBERT (25–39 ms) & Slow Path đa phương tiện chạy nền (0,106s / 4,949s)."],
            ["**Tầng 3d – GIS Offline**", "SQLite 3 (osm_named_roads.sqlite3, 47,4 MB), NQ 1685", "CSDL đường phố ngoại tuyến",
             "88.012 đoạn đường (18,63 ms), 168 ĐVHC 3 vùng TP.HCM, chiếu ≤ 1,5 km (0 nhảy xa)."],
            ["**Tầng 4 – Kho nóng**", "**Redis 7.2-alpine** + Local JSON Failover", ":6379 (256 MB LRU) & JSON dự phòng",
             "Chỉ mục GEO / ZSET / TTL 24h; đọc 2,77–7,25 ms; tự chuyển JSON 98,65 ms (nhanh 70×)."],
            ["**Tầng 5 – Dashboard**", "Python ThreadingTCPServer, **Leaflet 1.9.4**, **ECharts 5.5.0**", ":8050 (12 GET / 11 POST APIs)",
             "Giao diện điều hành 7 phân hệ, tách cảnh báo confirmed / danh sách chờ, phím tắt 1–7."],
        ],
        col_widths_in=[1.18, 1.84, 1.32, 1.93],
        font_size=9.5,
        cell_pad_v=52,
        keep_together=True,
    )

    add_h2(doc, "2. Thiết kế Tầng Thu nạp Đa nguồn và Hàng đợi Kafka")
    add_body(
        doc,
        "Phân hệ thu nạp (`live_free_crawler.py`) vận hành với chi phí 0 đồng bằng 16 luồng song song, lọc độ tươi dưới "
        "24 giờ (chia 3 mốc <2h, 2–4h, 4–24h) trên 5 nhóm nguồn: **Cổng 1022 TP.HCM** (đăng nhập OAuth2 SSO, đọc địa chỉ "
        "có cấu trúc), **VOV Giao Thông** (4 kênh tin trực tiếp), **5 kênh Báo điện tử RSS** (VnExpress, Tuổi Trẻ, Thanh Niên), "
        "**YouTube Videos & Shorts** (8 luồng `yt-dlp` kèm bộ đếm hạn mức SQLite), và **Google News RSS** (có bộ ngắt mạch "
        "Circuit Breaker 180s/900s). Khi cần cào sâu Facebook và TikTok, bộ quản lý `apify_pool.py` xoay vòng tự động qua "
        "**9 tài khoản miễn phí** (tổng hạn mức 45 USD). Song song, `simulation_replayer.py` cung cấp **3.818 sự kiện lịch sử "
        "sạch** phục vụ trình diễn ngoại tuyến. Mọi bản tin được chuẩn hóa theo mã định danh thống nhất qua `social_producer.py`; "
        "tin sai định dạng được cách ly sang hàng đợi lỗi DLQ, còn khi Kafka tạm ngưng kết nối, producer bật **Atomic Local "
        "Spool** (ghi đĩa an toàn) và tự động nạp bù ngay khi dịch vụ khôi phục."
    )

    add_h2(doc, "3. Thiết kế Tầng Xử lý Luồng PySpark, Định vị 3 Vùng và Gom cụm")
    add_h3(doc, "3.1. Xử lý vi lô PySpark, Delta ACID MERGE và Watermark 24 giờ")
    add_body(
        doc,
        "Đường ống xử lý luồng (`structured_flood_stream.py`) chạy trên **PySpark 4.2.0** với phần mở rộng Delta Lake. "
        "Mỗi vi lô đọc tối đa 120 bản ghi từ Kafka (`social.live.raw` hoặc `social.sim.raw`), tạo khóa bất biến **SHA-256 "
        "`report_version`** (loại trừ trường thời gian thu thập), định vị OSM, gọi dịch vụ AI `:8001`, chấm Veracity hiệu "
        "chuẩn, ghi tầng Bronze/Silver JSONL và thực thi **Delta Lake ACID `MERGE`** bảo đảm **0 bản ghi trùng**. Luồng "
        "tổng hợp theo giờ áp dụng cửa sổ 1 giờ UTC với **Watermark 24 giờ** (rút từ độ trễ thu nạp thực tế: trung vị 412,1 "
        "phút, cực đại 813,5 phút), kết hợp tác vụ nén Snappy Parquet 64 MB."
    )
    add_styled_table(
        doc,
        seq_num=2,
        caption_text="Lược đồ chuẩn hóa REPORT_SCHEMA (12 trường) lưu trữ trên bảng Delta Lake của RadiNet.",
        headers=["STT", "Tên trường", "Kiểu dữ liệu", "Mô tả ý nghĩa & Vai trò trong Lakehouse"],
        rows=[
            ["1", "`report_id`", "String", "Mã định danh duy nhất của báo cáo sự cố sau chuẩn hóa (`canonical_id`)."],
            ["2", "`report_version`", "String", "Khóa băm **SHA-256** theo nội dung chuẩn hóa; khóa chống trùng cho Delta MERGE."],
            ["3", "`event_date`", "String", "Ngày xảy ra sự kiện (YYYY-MM-DD, UTC); khóa phân vùng thư mục bảng Delta."],
            ["4", "`event_time_utc`", "Timestamp", "Mốc thời gian sự kiện (event-time) dùng cho cửa sổ tổng hợp và Watermark 24h."],
            ["5", "`ingested_at_utc`", "Timestamp", "Thời điểm hệ thống tiếp nhận vào đường ống (đo độ trễ thu nạp thực tế)."],
            ["6", "`platform`", "String", "Nguồn dữ liệu (1022, vov, vnexpress, tuoitre, youtube, tiktok, facebook)."],
            ["7", "`location_name`", "String", "Tên tuyến đường / địa điểm cụ thể sau khi đối chiếu với 88.012 đoạn đường OSM."],
            ["8", "`ward_name`", "String", "Tên Phường / Xã / Đặc khu chuẩn hóa theo Nghị quyết 1685/NQ-UBTVQH15."],
            ["9", "`lat` / `lon`", "Double (×2)", "Tọa độ đã chiếu về tim đường OSM (≤ 1,5 km quanh điểm neo) hoặc tâm phường."],
            ["10", "`polarity`", "String", "Cực tính mức độ ngập từ AI ASTE (NEG: ngập nặng, NEU: cảnh báo, POS: đã rút)."],
            ["11", "`veracity_tier`", "String", "Hạng tin cậy (confirmed, suspect, unverified, rejected)."],
            ["12", "`veracity_score`", "Double", "Xác suất tin cậy hiệu chuẩn từ mô hình Logistic Regression 5-fold CV."],
        ],
        col_widths_in=[0.44, 1.40, 1.05, 3.38],
        aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT],
        font_size=9.5,
        cell_pad_v=48,
        keep_together=True,
    )

    add_h3(doc, "3.2. Nâng cấp Bộ định vị OSM 3 Vùng TP.HCM và Gom cụm Chống rò rỉ")
    add_body(
        doc,
        "CSDL ngoại tuyến `osm_named_roads.sqlite3` (**47,4 MB**, biên dịch từ bản đồ Việt Nam OpenStreetMap) gồm **88.012 "
        "đoạn đường có tên** (35.349 tên đường duy nhất) và **402 đa giác hành chính**. Qua kiểm định mở rộng Đợt A (T-A1), "
        "nhóm đã tích hợp trực tiếp **6 cải tiến gốc** vào `road_geometry.py` và `gazetteer.py`: (1) ràng buộc chiếu tim "
        "đường OSM trong bán kính **`≤ 1,5 km`** quanh điểm neo kết hợp phân vùng nội bộ đủ **3 cụm TP.HCM cũ / Bình Dương "
        "cũ / Bà Rịa – Vũng Tàu cũ** (không chặn địa bàn sáp nhập mà phân giải đúng vùng cho các đường trùng tên như Trần Hưng "
        "Đạo, Lê Hồng Phong, CMT8 — triệt tiêu **`28 → 0` ca nhảy xa 2–129 km**); (2) tự động khóa **54 từ khóa phường/xã trùng "
        "tên** cách nhau trên 3 km và tách danh mục quận cũ khỏi phường mới; (3) loại giới từ “ở/tại” khỏi mẫu trích đường "
        "(diệt lỗi *“Đường Ở”*); (4) bảo toàn điểm nóng địa danh đã xác thực (Chợ Thủ Đức, Hầm chui An Phú); (5) giải mã "
        "hashtag viết liền có căn cứ địa giới (như `#hunglongbinhchanh → Xã Hưng Long`); và (6) tách ngữ cảnh ẩn dụ như “như "
        "miền Tây” hay cụm vùng rộng “Nam Bộ”."
    )
    add_body(
        doc,
        "Ở khâu gom cụm không–thời gian (`spatio_temporal_clusterer.py`, bán kính **400 m**, cửa sổ **45 phút**), nhóm đã bổ "
        "sung hai nâng cấp quan trọng: (i) **chỉ hiển thị cụm `confirmed`** lên bản đồ cảnh báo chính, tách riêng danh sách "
        "chờ (`review`) và chặn hoàn toàn cụm `rejected` (giảm từ `30 → 0` cụm bị bác bỏ lọt lên bản đồ); và (ii) **cấm rò rỉ "
        "thời gian tương lai** khi tính đồng thuận trong Spark (sửa từ `33/97` liên kết dùng bài đăng sau xuống còn **`0/80`**)."
    )

    add_h2(doc, "4. Dịch vụ AI 2 Nhánh (HA1 AllSyn) và Động cơ Veracity Hiệu chuẩn")
    add_body(
        doc,
        "Dịch vụ AI (`ai_microservice.py`, cổng `:8001`) được nâng cấp toàn diện trong Đợt A và Task C1 với cặp trọng số "
        "**`HA1 AllSyn`** huấn luyện trên RadiNet v2.0 Clean (phiên bản khóa `a602095b`, tự động tải từ HuggingFace về thư "
        "mục cục bộ), kèm cơ chế xử lý đa phương tiện bất đồng bộ và động cơ Veracity hiệu chuẩn bằng Hồi quy Logistic:",
        keep_with_next=True,
    )
    add_figure(
        doc,
        FIG_V2 / "fig_v2_02_ai_dual_path.png",
        seq_num=2,
        caption_text="Kiến trúc dịch vụ AI đa phương thức 2 nhánh HA1 AllSyn (:8001) và Động cơ Veracity hiệu chuẩn bằng Hồi quy Logistic.",
        width_in=6.26,
    )
    add_bullet(doc, "Nhánh 1 – Fast Path (PhoBERT-base-v2 HA1 AllSyn, 24,7–39,4 ms CPU): ",
               "Nạp trọng số epoch 22 huấn luyện trên tập toàn phần 11.373 câu, đạt **49,67% Strict F1** và **79,98% Aspect F1** "
               "trên 688 câu test thật sạch; đã kiểm chứng khớp tuyệt đối 688/688 dự đoán trên tập dev và 0/16 sai lệch qua API.")
    add_bullet(doc, "Nhánh 2 – Slow Path Bất đồng bộ (CLIP + PhoWhisper + BARTpho HA1 AllSyn): ",
               "Giải quyết triệt để điểm nghẽn timeout 3,5 giây của phiên bản cũ bằng mô-đun nền `media_enrichment.py`: "
               "hệ thống ghi ngay bản ghi văn bản đầu tiên trong **0,106 giây**, sau đó chạy nền CLIP ViT-B/32, PhoWhisper-base "
               "(zero-disk) và BARTpho-syllable (epoch 25, 4 beams, cho phép lặp địa danh) rồi cập nhật bổ sung trong **4,949 giây** "
               "mà không làm nghẽn luồng streaming.")
    add_bullet(doc, "Tách bằng chứng nội dung & Hiệu chuẩn Veracity bằng Hồi quy Logistic (T-A2): ",
               "Trong bản cũ, việc gắn điểm nội dung cứng theo sự tồn tại của bộ ba ASTE (0,85 nếu có bộ ba) gây ra 82 báo "
               "nhầm trên 200 tin. Nhóm đã tách riêng mô-đun chấm bằng chứng ngữ nghĩa (`incident_score.py`, chặn rao vặt BĐS, "
               "lịch sử 1975, lễ hội, dự báo, câu hỏi, ẩn dụ và clip cũ lệch ngày) và tích hợp trực tiếp mô hình **Hồi quy "
               "Logistic kiểm định chéo 5 phần** (`calibrated_logistic_cv5_v2`) vào `VeracityChecker`:")
    add_callout(
        doc,
        "Mô hình Xác suất Veracity Hiệu chuẩn (5-fold Stratified CV, N = 200 tin thật/giả)",
        [
            "**P(ngập thật) = σ(10,6235 · C_content + 2,4999 · W_weather + 2,1210 · K_consensus − 8,2233)**",
            "• **C_content** (tỷ trọng chuẩn hóa 83,7%): Điểm bằng chứng ngập ngữ nghĩa độc lập với bộ ba ASTE; khóa cứng `rejected` khi `C_content ≤ 0,20`.",
            "• **W_weather** (9,9%): Lượng mưa thực/lịch sử Open-Meteo (LRU cache + chống gọi trùng) kết hợp 39 điểm triều cường CSGT (≤ 800 m).",
            "• **K_consensus** (6,4%): Đồng thuận báo cáo độc lập đến trước trong bán kính 500 m / 60 phút (0% rò rỉ tương lai).",
            "• **Quy tắc phát cảnh báo vận hành:** Yêu cầu `C_content > 0,45`, sau đó xác nhận (`confirmed`) khi xác suất làm tròn ≥ 0,75 hoặc có ≥ 3 báo cáo đồng thuận.",
        ],
        is_code=False,
    )

    add_h2(doc, "5. Thiết kế Tầng Phục vụ Redis, Failover và REST API")
    add_body(
        doc,
        "Đầu ra sau PySpark đẩy vào **Redis 7.2** qua ba khóa chuẩn (`flood:geo:index`, `flood:timeline:zset`, `flood:event:{id}` "
        "với TTL 24h và giới hạn 256 MB LRU). Máy chủ Dashboard sử dụng **Snapshot Cache 2 giây** (phản hồi 2,77 ms) kèm "
        "**dò socket TCP 80 ms** và làm nguội 5 giây để chuyển sang đọc tệp nguyên tử `live_stream_state.json` trong "
        "**98,65 ms** khi tắt Redis — nhanh hơn **70 lần** so với 6,9 giây treo socket trước tối ưu."
    )
    add_styled_table(
        doc,
        seq_num=3,
        caption_text="Danh mục các điểm cuối REST API chính phục vụ giao diện điều hành (:8050) và dịch vụ AI (:8001).",
        headers=["Phương thức & Đường dẫn", "Cổng", "Chức năng phục vụ chính"],
        rows=[
            ["`GET /api/realtime-heatmap`", ":8050", "Trả cụm cảnh báo confirmed (0 rejected lọt), tách riêng danh sách chờ (cache 2s)."],
            ["`GET /api/csgt-hotspots`", ":8050", "Cung cấp 122 điểm cảnh báo ngập chính thức của CSGT PC08 (83 mưa, 39 triều)."],
            ["`GET /api/metrics/admin-wards` & `/time-series`", ":8050", "Xếp hạng mật độ ngập theo 168 ĐVHC (NQ 1685) và chuỗi 6 giờ NEG/NEU/POS."],
            ["`GET /api/metrics/system-health` & `/live-feed`", ":8050", "Nhịp tim Kafka, Redis, AI :8001, SHA-256 OSM và dòng tin hiện trường."],
            ["`GET/POST /api/apify-pool/*`", ":8050", "Quản trị 9 tài khoản Apify (kiểm tra hạn mức, Auto-Rotate / Manual Pin)."],
            ["`POST /api/trigger-poll`, `/toggle-mode`", ":8050", "Kích hoạt cào 16 luồng miễn phí hoặc chuyển đổi Live / Simulation từ UI."],
            ["`POST /api/v1/predict-{fast,slow,multimodal}`", ":8001", "Suy luận ASTE 2 nhánh HA1 AllSyn và kiểm tra sức khỏe /health (`ha1_revision`)."],
        ],
        col_widths_in=[2.45, 0.62, 3.20],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT],
        font_size=9.5,
        cell_pad_v=50,
        keep_together=True,
    )

    add_h2(doc, "6. Chuẩn hóa Bộ dữ liệu RadiNet v2.0 Clean (Giai đoạn [0]–[7], [9])")
    add_body(
        doc,
        "Nhằm khắc phục triệt để hai vấn đề được Giảng viên chỉ ra ngày 22/12/2026 (mức đồng thuận biên cụm mô tả thấp ở mốc "
        "chẩn đoán nền `31,16%` Strict F1 và tình trạng cụm mô tả dài kéo lấn qua dấu phẩy), nhóm đã triển khai trọn vẹn quy "
        "trình chuẩn hóa 4 giai đoạn theo chuẩn quốc tế, minh họa tường minh ở Hình 3:",
        keep_with_next=True,
    )
    add_figure(
        doc,
        FIG_V2 / "fig_v2_03_dataset_pipeline.png",
        seq_num=3,
        caption_text="Quy trình 4 giai đoạn chuẩn hóa và kiểm định chất lượng bộ dữ liệu ASTE RadiNet v2.0 Clean (Stage-0 → 4 vòng Pilot IAA → Chuẩn hóa mục tiêu GĐ [6] → Expert QC & Khóa Master v2.0).",
        width_in=6.26,
    )
    add_body(
        doc,
        "Cụ thể, quy trình đi qua bốn chặng khép kín: **(I) Chẩn đoán nền Stage-0** (200 câu do Trần Minh Thuận tái kiểm mù, "
        "xác định 2,50% Schema Drift và 13,09% cụm mô tả dính dấu phẩy, bóc sạch 5.457 hashtag provenance); **(II) Vòng lặp "
        "đồng thuận mù 4 vòng** giữa hai người gán độc lập (**Trần Minh Thuận** và **Phan Huỳnh Hưng**) trên **400 câu thật** "
        "(100 câu/vòng, loại trừ 200 câu Stage-0; R1–R3 không chạm tập test; mọi câu lệch đều có biên bản phân xử và đáp án "
        "vàng; khóa cứng cẩm nang Anti-Greedy `v2.3-final` trước R4); **(III) Chuẩn hóa mục tiêu GĐ [6]** trên 1.432 câu thật "
        "gắn cờ (chấm kép 100% `test_118` và `dev_146`, chuẩn hóa 1.168 câu `train` và vá đủ 5/5 ca drift Stage-0); và "
        "**(IV) Hậu kiểm độc lập Expert QC 200 câu `train`** (GĐ [7], Phan Huỳnh Hưng kiểm duyệt) trước khi đóng băng bộ dữ "
        "liệu **RadiNet v2.0 Clean** gồm 12.749 câu."
    )
    add_callout(
        doc,
        "Ví dụ minh họa trực quan quy tắc Anti-Greedy (v1 cũ vs. v2.0 Clean · Cẩm nang v2.3-final)",
        [
            "• **Câu thực tế:** *\"Chiều nay mưa lớn làm đường Nguyễn Hữu Cảnh ngập sâu nửa bánh xe, nhiều xe chết máy kéo dài.\"*",
            "• **Bản v1 (dính dấu phẩy, quá dài):** `(Nguyễn Hữu Cảnh, ngập sâu nửa bánh xe, nhiều xe chết máy kéo dài, NEG)` — 1 cụm dài 11 từ vắt qua dấu phẩy khiến 2 người gán dễ cắt khác biên.",
            "• **Bản v2.0 Clean (Anti-Greedy v2.3-final):** Tách rạch ròi 2 cụm gọn theo ranh giới dấu phẩy: `(Nguyễn Hữu Cảnh, ngập sâu nửa bánh xe, NEG)` và `(Nguyễn Hữu Cảnh, nhiều xe chết máy, NEG)`.",
            "• **Câu ngoài phạm vi (Empty Gate):** *\"Dự báo chiều mai TP.HCM có khả năng mưa rào và dông rải rác.\"* → Nhãn rỗng `[]` (chưa có hiện tượng ngập thực tế).",
        ],
        is_code=False,
        accent_hex="2F5D50",
    )
    add_figure(
        doc,
        FIG_V2 / "fig_v2_04_dataset_stats.png",
        seq_num=4,
        caption_text="Cơ cấu 12.749 câu theo nguồn dữ liệu, phân bố cực tính NEG/NEU/POS và mức cải thiện chất lượng nhãn trên 6.880 câu thật (v1 → v2.0 Clean).",
        width_in=6.26,
    )
    add_styled_table(
        doc,
        seq_num=4,
        caption_text="Tổng hợp đầy đủ 7/7 chỉ số đồng thuận gán nhãn (IAA) từ Stage-0 qua 4 vòng Pilot (Thuận vs. Hưng), chấm kép GĐ [6] và cổng chứng nhận mục tiêu (nêu Triplet Strict F1 trước tiên). (*) Stage-0 đo Opinion Relaxed 81,15% và Polarity κ Relaxed 0,9048 trước khi tách riêng ngưỡng IoU≥0,5 từ vòng R1.",
        headers=["Vòng / Giai đoạn", "Cẩm nang", "N", "Triplet Strict", "Triplet IoU50", "Opinion Strict", "Opinion IoU50", "Aspect Strict", "Empty κ", "Pol κ (IoU50)"],
        rows=[
            ["Stage-0 (Thuận tái kiểm 1 người)", "v1.0", "200", "31,16%", "49,32%", "39,91%", "—*", "70,52%", "0,7436", "0,9048*"],
            ["Pilot R1 (Thuận vs. Hưng)", "v2.1", "100", "84,29%", "90,58%", "89,36%", "92,91%", "93,10%", "0,9357", "0,9668"],
            ["Pilot R2 (Thuận vs. Hưng)", "v2.2", "100", "85,71%", "91,69%", "86,19%", "93,72%", "99,12%", "0,9572", "1,0000"],
            ["Pilot R3 (Thuận vs. Hưng)", "v2.3", "100", "83,04%", "91,81%", "87,59%", "92,70%", "95,02%", "1,0000", "0,9851"],
            ["**Pilot R4 — Khóa cẩm nang**", "**v2.3-final**", "**100**", "**85,80%**", "**92,61%**", "**88,11%**", "**94,41%**", "**96,27%**", "**0,9280**", "**0,9578**"],
            ["TB 4 vòng Pilot (R1–R4)", "v2.1→v2.3f", "400", "84,71%", "91,67%", "87,81%", "93,44%", "95,88%", "0,9552", "0,9774"],
            ["GĐ [6] Chấm kép test_118", "v2.3-final", "118", "87,03%", "92,47%", "89,62%", "94,81%", "97,01%", "1,0000", "0,9714"],
            ["GĐ [6] Chấm kép dev_146", "v2.3-final", "146", "85,28%", "88,96%", "86,59%", "90,80%", "97,31%", "1,0000", "0,9579"],
            ["**Cổng chứng nhận mục tiêu**", "—", "—", "**≥ 65%**", "**≥ 75%**", "**≥ 70%**", "**≥ 80%**", "**≥ 85%**", "**≥ 0,80**", "**≥ 0,85**"],
        ],
        col_widths_in=[1.43, 0.63, 0.34, 0.56, 0.56, 0.56, 0.56, 0.56, 0.52, 0.55],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.CENTER] * 9,
        font_size=8.3,
        page_break_before=True,
        cell_pad_v=44,
        highlight_rows={4, 8},
        keep_together=True,
    )
    add_body(
        doc,
        "Ở vòng chốt `R4`, phân rã theo tập chia đạt kết quả đồng đều giữa `train` (n = 60: **86,14%**), `dev` (n = 15: "
        "**85,25%**) và `test` chưa thấy (n = 25: **85,39% Strict F1**, **94,38% IoU-50**), vượt xa toàn bộ 7/7 cổng mục tiêu. "
        "Tách biệt với bảng IAA mù ở trên, bước hậu kiểm **Expert QC độc lập 200 câu `train`** (GĐ [7], Hưng kiểm duyệt) ghi "
        "nhận tỷ lệ đề xuất sửa thô **6/200 = 3,00%** (Wilson 95% CI: 1,38–6,39%) và tỷ lệ lỗi xác nhận sau phân xử "
        "**5/200 = 2,50%** (CI: 1,07–5,72%, đạt chuẩn `< 5,0%`). Toàn bộ 6 bộ dữ liệu đóng băng `aste_frozen_v2_*` dùng chung "
        "duy nhất `dev = 688` (954 bộ ba) và `test = 688` (959 bộ ba), đạt **0 cặp gần trùng** xuyên tập và **0 lỗi chỉ số**.",
        keep_with_next=True,
    )
    add_figure(
        doc,
        IAA_FIG,
        seq_num=5,
        caption_text="Đường cong học tập IAA qua 4 vòng Pilot (Thuận & Hưng, N = 400) và kiểm chứng tổng quát hóa R4 trên Train/Dev/Test.",
        width_in=6.26,
    )

    # ------------------------------------------------------------------
    # CHƯƠNG III. TRIỂN KHAI VÀ ĐÁNH GIÁ THỰC NGHIỆM
    # ------------------------------------------------------------------
    add_h1(doc, "Chương III. TRIỂN KHAI VÀ ĐÁNH GIÁ THỰC NGHIỆM", page_break_before=True)

    add_h2(doc, "1. Môi trường Triển khai, Khởi chạy 1-Lệnh và Giao diện 7 Phân hệ")
    add_body(
        doc,
        "Cụm hạ tầng lõi được đóng gói trong `bigdata/docker-compose.yml` gồm 3 container (`se363-kafka-kraft` 1,5 GB, "
        "`se363-kafka-ui` 512 MB và `se363-redis-serving` 256 MB), phối hợp cùng bộ điều phối 1 lệnh `run_streaming_pipeline.py` "
        "(và menu tương tác `run_demo.ps1`). Giao diện web điều hành (cổng `:8050`) chia thành **7 phân hệ** chuyển nhanh "
        "bằng phím tắt `1–7`, hiển thị đồng thời dòng tin đa nguồn, bộ ba AI PhoBERT HA1, xác suất Veracity hiệu chuẩn và "
        "4 lớp màu bản đồ (tuyến đường, khu vực phường/xã, Cổng 1022 và 122 điểm CSGT PC08)."
    )
    add_callout(
        doc,
        "Lệnh khởi chạy nhanh hệ thống RadiNet v2.0 (Live Mode & Simulation Mode kèm AI HA1 AllSyn)",
        [
            "# 1. Khởi động cụm Docker (Kafka 4.3.1 KRaft :9092, Kafka-UI :8080, Redis 7.2 :6379)",
            "docker compose -f bigdata/docker-compose.yml up -d",
            "# 2. Khởi chạy chế độ Thực tế + AI 4/4 mô hình HA1 AllSyn (:8001) + Dashboard (:8050)",
            ".\\run_demo.ps1 live-ai",
            "# 3. Hoặc chế độ Mô phỏng trình diễn (3.818 sự kiện sạch; PySpark nạp bản đồ sau ~45 giây)",
            ".\\run_demo.ps1 sim-ai",
        ],
        is_code=True,
    )
    add_figure(
        doc,
        FIG_V1 / "fig_se363_06_dashboard_ui.png",
        seq_num=6,
        caption_text="Ảnh chụp vận hành thực tế trên Giao diện điều hành GIS 7 phân hệ RadiNet (:8050) kèm bộ ba AI PhoBERT và 4 lớp màu bản đồ.",
        width_in=6.26,
    )

    add_h2(doc, "2. Kiểm thử Big Data, Định vị Mở rộng (T-A1), Veracity (T-A2) và Task C1")
    add_body(
        doc,
        "Hệ thống đã vượt qua đồng thời các kịch bản kiểm thử chịu tải Big Data, phục hồi Crash-Replay, kiểm định mở rộng "
        "định vị (T-A1), học trọng số Veracity (T-A2 / bản chốt v8), toàn luồng Docker với cặp checkpoint `HA1 AllSyn` "
        "(Task C1), cũng như kiểm chứng chạy trực tiếp toàn trình ngày 30/12/2026 trên cụm Docker thật. Hình 7 trình bày kết "
        "quả đo độ trễ phản hồi các tầng và kịch bản chịu tải; Bảng 5 tổng hợp đầy đủ các hạng mục kiểm thử kỹ thuật.",
        keep_with_next=True,
    )
    add_figure(
        doc,
        FIG_V2 / "fig_v2_05_system_latency.png",
        seq_num=7,
        caption_text="Kết quả đo tốc độ phản hồi các tầng (ms), tối ưu chuyển dự phòng JSON nhanh hơn 70 lần và kịch bản chịu tải Big Data / Demo 30/12.",
        width_in=6.26,
    )
    add_styled_table(
        doc,
        seq_num=5,
        caption_text="Tổng hợp kết quả đo kiểm kỹ thuật toàn diện trên hạ tầng Big Data và dịch vụ AI HA1 AllSyn.",
        headers=["Hạng mục kiểm thử", "Kịch bản đo kiểm thực tế", "Kết quả đo được", "Đánh giá"],
        rows=[
            ["**Tải Burst cao (#1)**", "10 ev/s × 120s + 30 burst, 3 phân vùng Kafka, Merge Delta ~10K dòng",
             "**1.230 / 1.230** duy nhất (**0 trùng**); lô TB **10,87 s**; P95 sink **16,99 s**", "**ĐẠT**"],
            ["**Tải bền bỉ (#2)**", "5 ev/s × 300s + 30 burst (5 phút liên tục, 20 micro-batches)",
             "**1.530 / 1.530** duy nhất (**0 trùng**); giải phóng hàng đợi sau **25,69 s**", "**ĐẠT**"],
            ["**Crash-Replay & Failover**", "Tiêm lỗi ngắt đột ngột (os._exit 71/72) + tắt/bật lại Redis",
             "**0 mất / 0 lặp** trên Raw, Silver, Delta và Heatmap; Failover JSON **98,65 ms** (nhanh **70×**)", "**PASS 100%**"],
            ["**Độ trễ API & OSM**", "Đo API bản đồ (Cache / Redis) và tra cứu 88.012 đoạn đường OSM",
             "Cache **2,77 ms**; Redis **7,25 ms**; OSM **18,63 ms** (P95 39,11 ms); PhoBERT **24,7–39,4 ms**", "**ĐẠT**"],
            ["**Toàn luồng HA1 (Task C1)**", "Phát lại 400 bài Đợt A qua Kafka → Spark → AI (HA1) → Delta → Redis → API",
             "**355/355 bài qua AI (0 fallback)**; định vị **194/200**; xác nhận **98,48% F1**; **193** cảnh báo + **9** chờ; **0/80** rò tương lai; media nền **0,106s / 4,949s**", "**PASS 100%**"],
            ["**Kiểm thử Demo 30/12**", "Chạy trực tiếp chế độ mô phỏng kèm AI trên Docker thật",
             "AI `:8001` 4/4 active (`a602095b`, nạp 6,73s); PySpark nạp Redis sau **47,1 s** (**335** cụm confirmed, **0** rejected lọt, 1.047 keys); 6/6 API `:8050` 200 OK", "**PASS 100%**"],
            ["**Kiểm thử tự động**", "Bộ unittest toàn hệ thống (30/12/2026) & `verify_ha1`",
             "**153 đạt / 1 bỏ qua (154 test), 0 lỗi**; `verify_ha1` đạt **0/16** sai lệch dev", "**PASS 100%**"],
        ],
        col_widths_in=[1.26, 1.85, 2.48, 0.68],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER],
        font_size=9.1,
        cell_pad_v=46,
        highlight_rows={4, 5},
        keep_together=True,
    )

    add_body(
        doc,
        "Tiếp theo, Hình 8, Bảng 6 và Bảng 7 trình bày chi tiết kết quả kiểm định mở rộng **Định vị 3 vùng TP.HCM (Task T-A1)** "
        "và **Xác thực chống tin giả hiệu chuẩn bằng Hồi quy Logistic (Task T-A2 / hệ thống bản chốt v8)**, phân biệt rạch ròi "
        "giữa tập dùng sửa lỗi và tập mới độc lập chưa từng xem:",
        keep_with_next=True,
    )
    add_figure(
        doc,
        FIG_V2 / "fig_v2_06_geo_veracity.png",
        seq_num=8,
        caption_text="Kết quả kiểm định mở rộng Định vị 3 cụm TP.HCM (Task T-A1) và hiệu năng Xác thực chống tin giả Hồi quy Logistic (Task T-A2 / bản chốt v8).",
        width_in=6.26,
    )
    add_styled_table(
        doc,
        seq_num=6,
        caption_text="Kết quả kiểm định Định vị mở rộng (Task T-A1 · Góp ý 3.4) trên bộ phát triển, mẫu ngẫu nhiên độc lập và câu mẫu 168 ĐVHC.",
        headers=["Phép kiểm định (đúng cấp = đúng mức chi tiết bài đăng cung cấp)", "Đúng", "Sai", "Tổng mẫu", "Tỷ lệ đúng", "Wilson 95% CI"],
        rows=[
            ["Đúng cấp địa danh · Bộ phát triển (60 báo chí + 140 MXH)", "194", "6", "200", "**97,00%**", "93,61–98,62%"],
            ["**Đúng cấp địa danh · Mẫu ngẫu nhiên độc lập (từ 1.210 bài ngắn)**", "**135**", "**15**", "**150**", "**90,00%**", "**84,16–93,85%**"],
            ["Đúng tên đường · Trong 23 bài có tên đường thuộc mẫu 150 bài", "20", "3", "23", "86,96%", "67,87–95,46%"],
            ["Chiếu lên tim đường OSM ≤ 1 m · Trong mẫu 150 bài", "24", "0", "24", "100,00%", "86,20–100,00%"],
            ["Nhận đúng tên và cấp hành chính · Câu mẫu 168 ĐVHC chuẩn", "150", "0", "150", "100,00%", "97,50–100,00%"],
            ["Số ca nhảy tọa độ xa > 1,5 km trên toàn CSDL điểm ngập (3 vùng)", "—", "0", "Toàn DB", "**28 → 0 ca**", "Triệt tiêu 100%"],
        ],
        col_widths_in=[2.58, 0.55, 0.45, 0.74, 0.85, 1.10],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.CENTER] * 5,
        font_size=9.2,
        cell_pad_v=46,
        highlight_rows={1, 5},
        keep_together=True,
    )
    add_styled_table(
        doc,
        seq_num=7,
        caption_text="So sánh trọng số Veracity (Task T-A2 · Góp ý 3.5) và kết quả kiểm thử toàn hệ thống bản chốt v8 (mỗi hàng cộng đủ: Đúng ngập + Đúng không ngập + Báo nhầm + Bỏ sót = Tổng chấm).",
        headers=["Phép đo / Tập dữ liệu (chỉ tính cảnh báo khi confirmed)", "Đúng ngập", "Đúng không ngập", "Báo nhầm (FP)", "Bỏ sót (FN)", "Tổng chấm", "F1 (%)"],
        rows=[
            ["T-A2 (5-fold CV, ngưỡng 0,50) · Trọng số đặt tay 0,40/0,35/0,25", "99", "71", "29", "1", "200", "86,84%"],
            ["**T-A2 (5-fold CV, ngưỡng 0,50) · Hồi quy Logistic (ROC-AUC 0,9826)**", "**94**", "**97**", "**3**", "**6**", "**200**", "**95,43%**"],
            ["Hệ thống bản chốt v8 · Bộ gốc 200 bài (qua Kafka & Spark)", "97", "100", "0", "3", "200", "98,48%"],
            ["Hệ thống bản chốt v8 · Gộp Lượt 1 & 2 (251/320 đủ nhãn)", "116", "112", "1", "22", "251", "90,98%"],
            ["↳ Theo nguồn: Báo (80) / FB (82) / TikTok (84) / YT (5)", "51 / 34\n30 / 1", "27 / 42\n40 / 3", "0 / 1\n0 / 0", "2 / 5\n14 / 1", "251", "98,1 / 91,9\n81,1 / 66,7"],
            ["**Hệ thống bản chốt v8 · Lượt 3 mới độc lập (69/84 đủ nhãn)**", "**30**", "**30**", "**5**", "**4**", "**69**", "**86,96%**"],
        ],
        col_widths_in=[2.25, 0.72, 0.78, 0.62, 0.56, 0.52, 0.82],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.CENTER] * 6,
        font_size=8.9,
        cell_pad_v=44,
        highlight_rows={1, 5},
        keep_together=True,
    )
    add_body(
        doc,
        "So với trọng số đặt tay ở cùng ngưỡng `0,50`, Hồi quy Logistic **giảm 26 lần báo nhầm** (`29 → 3` FP) và nâng F1 "
        "từ **86,84% lên 95,43%** (Brier Score `0,0347`). Trên cùng 189 bài Lượt 1, bản chốt `v8` đạt **91,75% F1**, tăng "
        "**+12,54 điểm** so với bản trước vá ngày 28/12 (79,21%, Paired Bootstrap 95% CI: [+7,56; +18,10]). Quan trọng hơn, "
        "trên **Lượt 3 độc lập** gồm 84 bài khóa riêng trước khi đo (69 bài đủ nhãn tham chiếu, 15 bài thiếu ngữ cảnh), hệ "
        "thống đạt **86,96% F1** (30 đúng ngập, 30 đúng không ngập, 5 báo nhầm, 4 bỏ sót)."
    )

    add_h2(doc, "3. Đánh giá Mô hình ASTE trên Bộ khóa Duy nhất RadiNet v2.0 Clean (Đợt A)")
    add_body(
        doc,
        "Thực hiện nghiêm túc góp ý #2, #3 và #4 của Giảng viên, nhóm **loại bỏ hoàn toàn các con số đo trên tập chia cũ không "
        "tương thích** và đánh giá toàn bộ các họ mô hình trên cùng một tập kiểm tra khóa duy nhất **`test = 688` câu thật sạch** "
        "(**959 bộ ba chuẩn**: 761 NEG, 132 NEU, 66 POS; 61 câu rỗng; cùng `seed = 42`, chọn trọng số trên `dev = 688`). "
        "Hình 9 trực quan hóa tương quan Strict F1 và IoU-50 của 10 cấu hình tiêu biểu; Bảng 8 và Bảng 9 trình bày đầy đủ "
        "17 dòng kết quả chính và 12 dòng Ablation theo từng sắc thái.",
        keep_with_next=True,
    )
    add_figure(
        doc,
        FIG_V2 / "fig_v2_07_dotA_main_aste.png",
        seq_num=9,
        caption_text="So sánh hiệu năng Strict F1 (thanh đậm) và IoU-50 F1 (thanh nhạt) của 10 mô hình ASTE trên bộ khóa duy nhất RadiNet v2.0 Clean (test = 688 câu).",
        width_in=6.26,
    )

    # Load locked JSONs dynamically to guarantee 100.00% data integrity
    ha_audit = json.loads((ROOT_DIR / "results/v2_experiments/doi_chieu_H_A_ebbd30a.json").read_text(encoding="utf-8"))
    ha_scores = json.loads((ROOT_DIR / "results/v2_experiments/phase_b/ha_scores.json").read_text(encoding="utf-8"))
    t5 = json.loads((ROOT_DIR / "results/v2_experiments/phase_b/benchmark_h1_h6/summary.json").read_text(encoding="utf-8"))
    t5_audit = json.loads((ROOT_DIR / "results/v2_experiments/phase_b/h24_v1/audit_table5.json").read_text(encoding="utf-8"))

    def fmt(v: float) -> str:
        return f"{v:.2f}".replace(".", ",")

    MAIN_SPECS = [
        ("Heuristic Baseline (luật từ điển)", "Real-only (5.504)", "results/v2_experiments/main_table/heuristic_real_only_test_pred.txt"),
        ("Gemma-26B (0-shot LLM)", "Không huấn luyện", "results/v2_experiments/main_table/gemma_26b_zs0_test_pred.txt"),
        ("Gemma-26B (5-shot LLM)", "Không huấn luyện", "results/v2_experiments/main_table/gemma_26b_fs5_test_pred.txt"),
        ("BiLSTM-CRF (tuần tự cổ điển)", "Real-only (5.504)", "results/v2_experiments/classic_and_ensemble/bilstm_crf_real_only_test_pred.txt"),
        ("BiLSTM-CRF (tuần tự cổ điển)", "Real+AllSyn (11.373)", "results/v2_experiments/classic_and_ensemble/bilstm_crf_allsyn_test_pred.txt"),
        ("BARTpho-syllable (Seq2Seq)", "Real-only (5.504)", "results/v2_experiments/main_table/bartpho_syllable_real_only_test_pred.txt"),
        ("**BARTpho-syllable (Slow Path :8001)**", "**Real+AllSyn (11.373)**", "results/v2_experiments/main_table/bartpho_syllable_allsyn_test_pred.txt"),
        ("mT5-base (đa ngữ Seq2Seq)", "Real-only (5.504)", "results/v2_experiments/main_table/mt5_base_real_only_test_pred.txt"),
        ("mT5-base (đa ngữ Seq2Seq)", "Real+AllSyn (11.373)", "results/v2_experiments/main_table/mt5_base_allsyn_test_pred.txt"),
        ("XLM-R-base (đa ngữ Encoder)", "Real-only (5.504)", "results/v2_experiments/main_table/xlmr_base_real_only_test_pred.txt"),
        ("XLM-R-base (đa ngữ Encoder)", "Real+AllSyn (11.373)", "results/v2_experiments/main_table/xlmr_base_allsyn_test_pred.txt"),
        ("ViT5-base (tiếng Việt Seq2Seq)", "Real-only (5.504)", "results/v2_experiments/main_table/vit5_base_real_only_test_pred.txt"),
        ("ViT5-base (tiếng Việt Seq2Seq)", "Real+AllSyn (11.373)", "results/v2_experiments/main_table/vit5_base_allsyn_test_pred.txt"),
        ("PhoBERT-base-v2 (Span-ASTE)", "Real-only (5.504)", "results/v2_experiments/main_table/phobert_base_v2_real_only_test_pred.txt"),
        ("**PhoBERT-base-v2 (Fast Path :8001)**", "**Real+AllSyn (11.373)**", "results/v2_experiments/main_table/phobert_base_v2_allsyn_test_pred.txt"),
        ("Ensemble PhoBERT+BARTpho (Union)", "Real+AllSyn (11.373)", "results/v2_experiments/classic_and_ensemble/ensemble_phobert_bartpho_allsyn_test_pred.txt"),
        ("Ensemble PhoBERT+BARTpho (IoU-Vote)", "Real+AllSyn (11.373)", "results/v2_experiments/classic_and_ensemble/ensemble_phobert_bartpho_allsyn_iou_voting_test_pred.txt"),
    ]
    t8_rows = []
    for name, dcol, key in MAIN_SPECS:
        tb = ha_audit["test"][key]["table"]
        sf = f"**{fmt(tb[0])}**" if "phobert_base_v2_allsyn" in key or "bartpho_syllable_allsyn" in key else fmt(tb[0])
        t8_rows.append([name, dcol, sf, fmt(tb[3]), fmt(tb[4]), fmt(tb[5]), fmt(tb[7]), fmt(tb[9]), fmt(tb[8])])

    add_styled_table(
        doc,
        seq_num=8,
        caption_text="Bảng kết quả chính duy nhất trên bộ khóa RadiNet v2.0 Clean (test = 688 câu thật sạch, 959 bộ ba chuẩn; đơn vị %).",
        headers=["Mô hình (Kiến trúc)", "Dữ liệu train", "Strict", "IoU-50", "Aspect", "Opinion", "NEG", "NEU", "POS"],
        rows=t8_rows,
        col_widths_in=[1.84, 1.07, 0.52, 0.52, 0.50, 0.52, 0.44, 0.43, 0.43],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.CENTER] * 7,
        font_size=8.6,
        cell_pad_v=36,
        highlight_rows={6, 14},
    )

    dev_lookup = {(x["model"], x["variant"]): x["dev"]["strict"]["f1"] for x in ha_scores}
    ABL_SPECS = [
        ("real_only", "Real-only", "5.504"),
        ("ablation_cda", "+CDA", "6.390"),
        ("ablation_expert", "+Expert", "7.987"),
        ("ablation_phase4", "+Phase 4", "8.004"),
        ("real_plus_v3syn", "+v3Syn", "8.873"),
        ("allsyn", "+AllSyn", "11.373"),
    ]
    t9_rows = []
    for mkey, mlabel in [("phobert_base_v2", "PhoBERT"), ("bartpho_syllable", "BARTpho")]:
        for var, vlabel, ntr in ABL_SPECS:
            tb = ha_audit["test"][f"results/v2_experiments/ablation_6dirs/{mkey}_{var}_test_pred.txt"]["table"]
            t9_rows.append([mlabel, vlabel, ntr, fmt(dev_lookup[(mkey, var)]), f"**{fmt(tb[0])}**", fmt(tb[3]), fmt(tb[7]), fmt(tb[9]), fmt(tb[8])])

    add_styled_table(
        doc,
        seq_num=9,
        caption_text="Bảng Ablation 6 cấu hình dữ liệu Đợt A trên PhoBERT-base-v2 và BARTpho-syllable kèm F1 riêng cho NEG, NEU, POS (%).",
        headers=["Mô hình", "Cấu hình", "Train", "Dev F1", "Test Strict", "Test IoU-50", "NEG F1", "NEU F1", "POS F1"],
        rows=t9_rows,
        col_widths_in=[0.74, 0.85, 0.56, 0.62, 0.72, 0.76, 0.68, 0.67, 0.67],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.CENTER] * 7,
        font_size=8.9,
        cell_pad_v=40,
        highlight_rows={2, 5, 11},
        keep_together=True,
    )
    add_body(
        doc,
        "Kết quả Đợt A khẳng định: (1) **PhoBERT-base-v2 (AllSyn)** đạt **49,67% Strict F1** (**+3,80 điểm** so với Real-only, "
        "Bootstrap CI 95% `[+0,66; +7,10]`, `p = 0,0158`), vượt **+5,63 điểm** so với BiLSTM-CRF (44,04%) và **+26,24 điểm** "
        "so với Gemma-26B 5-shot (23,43%); (2) **Ensemble PhoBERT + BARTpho** nâng độ chính xác (Precision 50,38% ở Union-Rerank, "
        "57,94% ở IoU-Voting) nhưng không vượt PhoBERT đơn lẻ về Strict F1 (49,47% vs. 49,67%); và (3) đối chiếu 18 trọng số "
        "Đợt A trên dev cho thấy PhoBERT Expert (52,01% dev, 39,10% POS test) và BARTpho Phase4 (45,93% dev) có khoảng tin "
        "cậy Bootstrap chênh lệch so với AllSyn đều chứa `0` (`[−1,38; +4,10]` và `[−1,87; +3,24]`), trong khi BARTpho AllSyn "
        "cao nhất họ BARTpho trên test (42,80%) — do đó cặp **`HA1 AllSyn`** được giữ ổn định làm checkpoint vận hành chính thức."
    )

    add_h2(doc, "4. Chuỗi Thực nghiệm Chuyên sâu Đợt B (Bước 2.1 → 2.4)")
    add_body(
        doc,
        "Tiếp nối Đợt A, nhóm thực hiện trọn bộ 4 bước thực nghiệm Đợt B phục vụ định hướng nghiên cứu khoa học: **(2.1)** phân "
        "tích lỗi nền trên 8 hệ thống Real-only (cho thấy lỗi **E1** chiếm 47,06%–68,81% tổng lỗi, câu dài ≥ 40 token giảm "
        "5,8–10,7 điểm và lớp POS yếu nhất 18,27%–30,00%); **(2.2)** benchmark 6 phương pháp làm giàu bảo toàn span **M0–M6** "
        "thỏa `KS < 0,25` trên 11/11 tập dữ liệu; **(2.3)** phân tích đối chứng giảm lỗi **E1–E6** và kiểm tra chéo mã huấn "
        "luyện trên chuẩn tiếng Anh **SemEval 14res/16res**; và **(2.4)** đối chứng định lượng giá trị dữ liệu gán tay với gán "
        "nhãn bằng mô hình ngôn ngữ cục bộ (**H1–H6**)."
    )

    add_styled_table(
        doc,
        seq_num=10,
        caption_text="Kết quả Benchmark 6 phương pháp làm giàu bảo toàn span M0–M6 (Bước 2.2 · Bảng 6 Paper; đơn vị % trên test = 688 câu).",
        headers=["Mô hình", "Phương pháp (KS < 0,25)", "Dev F1", "Test P", "Test R", "Test Strict", "Δ vs. M0", "Test POS"],
        rows=[
            ["PhoBERT", "M0 · Dữ liệu thật (5.504)", "50,62", "43,36", "48,70", "45,87", "—", "30,00"],
            ["PhoBERT", "M1 · Expert lọc (KS 0,2368)", "49,41", "43,81", "51,30", "47,26", "+1,39", "29,33"],
            ["PhoBERT", "M2 · Ngắn 2–6 tok (KS 0,1959)", "48,84", "46,90", "49,74", "48,28", "+2,41", "**33,82**"],
            ["PhoBERT", "M3 · Entity Swap + MLM (KS 0,1799)", "50,68", "46,40", "51,09", "48,64", "+2,76", "32,00"],
            ["PhoBERT", "M4 · Label-to-Text (KS 0,1214)", "49,95", "47,10", "50,89", "**48,92**", "**+3,05***", "31,43"],
            ["PhoBERT", "M5 · Sinh kiểm soát (KS 0,1904)", "49,40", "47,91", "49,11", "48,51", "+2,63", "30,40"],
            ["**PhoBERT**", "**M6 · Top 3, 30% (chọn Dev, KS 0,1411)**", "**51,99**", "**48,66**", "**47,24**", "**47,94**", "**+2,06**", "25,00"],
            ["BARTpho", "M0 · Dữ liệu thật (5.504)", "40,96", "39,98", "39,31", "39,64", "—", "18,54"],
            ["BARTpho", "M1 · Expert lọc", "41,00", "39,47", "37,33", "38,37", "−1,27", "23,12"],
            ["BARTpho", "M2 · Ngắn 2–6 tok", "42,91", "42,94", "39,00", "40,87", "+1,23", "25,85"],
            ["BARTpho", "M3 · Entity Swap + MLM", "41,45", "41,46", "39,73", "40,58", "+0,93", "**28,81***"],
            ["BARTpho", "M4 · Label-to-Text", "42,53", "42,04", "40,77", "41,40", "+1,76", "16,46"],
            ["BARTpho", "M5 · Sinh kiểm soát", "46,32", "**43,87**", "40,67", "**42,21**", "**+2,57**", "20,83"],
            ["**BARTpho**", "**M6 · Top 2, 50% (chọn Dev, KS 0,1432)**", "**46,61**", "**43,44**", "**40,77**", "**42,07**", "**+2,42**", "18,57"],
        ],
        col_widths_in=[0.74, 2.24, 0.54, 0.54, 0.54, 0.62, 0.54, 0.51],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.CENTER] * 6,
        font_size=8.7,
        cell_pad_v=36,
        highlight_rows={6, 13},
        keep_together=True,
    )
    add_body(
        doc,
        "Ba phép kiểm soát chất lượng dữ liệu tăng cường được đo độc lập: (1) duyệt 500 mẫu M1–M5 đạt **493/500 (98,6%)** "
        "chấp nhận của người phụ trách dữ liệu (`468/500 = 93,6%` kết hợp lọc tự động; 2.396 câu bổ sung phân biệt); (2) chấm "
        "mù riêng 100 ứng viên M6 trước lọc đạt **98/100 (98,0%)** (2 câu bị loại đã thay thế từ nguồn dự phòng); và (3) tỷ lệ "
        "qua lọc tự động M6 là **9.028/9.331 (96,75%)**. Trong 10 lượt M1–M5, 9/10 lượt vượt M0 (PhoBERT M4 +3,05, `p = 0,0380` "
        "/ `p_Holm = 0,3800`; BARTpho M3 tăng POS +10,27, `p = 0,0186` / `p_Holm = 0,1860`). Nhóm chọn M6 nghiêm ngặt theo Dev F1 "
        "và ghi nhận trung thực điểm test quan sát sau đánh giá của M4 (48,92%) và M5 (42,21%)."
    )

    add_styled_table(
        doc,
        seq_num=11,
        caption_text="Phân tích lỗi đối chứng E1–E6 trước (M0) và sau tăng cường (M6) trên 688 câu test (Bước 2.3 · Bảng 7 Paper).",
        headers=["Mã và nhóm lỗi nguyên tử", "Pho M0", "Pho M6", "Thay đổi", "BART M0", "BART M6", "Thay đổi"],
        rows=[
            ["**E1** · Sai địa điểm, thiếu hoặc thừa bộ ba", "389", "309", "**−80**", "431", "382", "**−49**"],
            ["**E2** · Lệch nhẹ cụm mô tả (IoU ≥ 0,5, đúng nhãn)", "128", "111", "−17", "101", "110", "+9"],
            ["**E3** · Lệch nhiều cụm mô tả (0 < IoU < 0,5)", "111", "104", "−7", "143", "132", "−11"],
            ["**E4** · Ghép sai cặp Địa điểm ↔ Cụm mô tả", "13", "11", "−2", "9", "11", "+2"],
            ["**E5** · Nhầm loại nhãn (NEG / NEU / POS)", "12", "14", "+2", "31", "32", "+1"],
            ["**E6** · Một bên không có bộ ba []", "114", "130", "+16", "73", "58", "−15"],
            ["**Tổng sự kiện lỗi (tổng 6 hạng)**", "**767**", "**679**", "**−88 (−11,47%)**", "**788**", "**725**", "**−63 (−7,99%)**"],
        ],
        col_widths_in=[2.33, 0.56, 0.56, 0.84, 0.58, 0.58, 0.82],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.CENTER] * 6,
        font_size=9.0,
        cell_pad_v=44,
        highlight_rows={6},
        keep_together=True,
    )
    add_figure(
        doc,
        FIG_V2 / "fig_v2_08_hinh2_errors.png",
        seq_num=10,
        caption_text="So sánh Strict F1 (%) giữa M0 và M6 theo độ dài cụm mô tả (1–2, 3–4, 5–7, 8+ token) và dấu phẩy trong câu (Hình 2 Paper).",
        width_in=6.24,
    )
    add_body(
        doc,
        "Trên nhóm bài báo chí (316 câu), M6 giúp Strict F1 tăng rõ từ `42,72% → 46,98%` (PhoBERT) và `41,27% → 46,14%` "
        "(BARTpho). Đồng thời, phép kiểm tra chéo **English Sanity Check trên SemEval `14res` / `16res`** bằng chính mã huấn "
        "luyện của nhóm cho kết quả: **XLM-R-base** đạt **`72,50%`** (14res) và **`70,02%`** (16res); **mT5-base** đạt "
        "**`72,05%`** và **`68,03%`** — nằm đúng miền tham chiếu công bố quốc tế (Span-ASTE Dual Encoder LREC-COLING 2024: "
        "71,85% / 70,26%)."
    )

    add_body(
        doc,
        "Cuối cùng, ở **Bước 2.4 (`H1–H6`)**, nhóm truy vết toàn bộ 2.500 bản ghi Phase 1 (500) và Phase 2 (2.000) theo ID nguồn, "
        "xác định chính xác **1.960 dòng ID thuộc `train`** (1.955 văn bản phân biệt, trong đó 79 văn bản cũng xuất hiện ở H2 "
        "dưới ID khác; phần còn lại 3.544 dòng; 265 dev và 275 test giữ nguyên). Gán nhãn tự động trên 1.960 câu chạy cục bộ "
        "bằng **Qwen3-4B-Instruct-2507 Q4_K_M** (RTX 3050 6 GB, **2.517 yêu cầu**, **1.483.025 tổng token**, **834,675 giây**, "
        "**0 đồng phí API**): tầng kiểm chứng nâng độ khớp nhãn trên train từ 17,44% (H5) lên 19,44% (H6, +2,00 điểm, "
        "`p = 0,0002`), Polarity κ `0,6958 → 0,7640`, vi phạm quy tắc `77 → 0`. Hình 11 và Bảng 12 trình bày kết quả 12 lượt "
        "huấn luyện GPU và kiểm định Paired Bootstrap:",
        keep_with_next=True,
    )
    add_figure(
        doc,
        FIG_V2 / "fig_v2_09_dotB_h1_h6.png",
        seq_num=11,
        caption_text="Thực nghiệm đối chứng dữ liệu gán tay vs. gán nhãn bằng LLM cục bộ Qwen3-4B (H1–H6 · Bảng 5 Paper): huấn luyện đối chứng trên 1.960 ID (1.955 văn bản) và đánh giá trên 688 câu test thật (Paired Bootstrap 10.000 lượt, Holm m=5).",
        width_in=6.26,
    )

    t12_rows = []
    for row in t5["table5"]:
        mkey = row["model_key"]
        br = row["branch"]
        ml = "PhoBERT" if mkey == "phobert_base_v2" else "BARTpho"
        un = "—"
        adj = "—"
        if mkey == "bartpho_syllable":
            ar = t5_audit["runs"][f"bartpho_syllable_{br.lower()}"]
            un = str(ar["unaligned_test"])
            adj = fmt(ar["strict_if_unaligned_counted_as_fp"])
        t12_rows.append([ml, f"**{br}**", f"{row['train_rows']:,}".replace(",", "."), fmt(row["dev_Strict_F1"]),
                         f"**{fmt(row['test_Strict_F1'])}**", fmt(row["test_IoU_50_F1"]), fmt(row["test_POS_F1"]), un, adj])

    add_styled_table(
        doc,
        seq_num=12,
        caption_text="Thực nghiệm đối chứng dữ liệu gán tay vs. gán nhãn bằng LLM cục bộ H1–H6 trên 688 câu test (Bước 2.4 · Bảng 5 Paper; đơn vị %).",
        headers=["Mô hình", "Nhánh", "Train", "Dev F1", "Test Strict", "IoU-50", "POS F1", "BART chưa ánh xạ", "F1 tính thêm lỗi"],
        rows=t12_rows,
        col_widths_in=[0.70, 0.48, 0.56, 0.58, 0.68, 0.58, 0.56, 1.05, 1.08],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER] + [WD_ALIGN_PARAGRAPH.CENTER] * 7,
        font_size=8.8,
        cell_pad_v=38,
        highlight_rows={0, 3, 6, 9},
        keep_together=True,
    )
    add_body(
        doc,
        "**Kiểm định Paired Bootstrap 10.000 lượt (`seed = 42`, hiệu chỉnh Holm `m = 5` trong mỗi mô hình):** Khi giữ nguyên kích "
        "thước 5.504 câu và thay nhãn người của 1.960 câu bằng nhãn LLM đã kiểm chứng (`H1 → H3`), Strict F1 giảm mạnh "
        "**10,56 điểm ở PhoBERT** (`H1 − H3 = +10,56`, CI `[+6,69; +14,41]`, `p_Holm = 0,0000`) và **13,17 điểm ở BARTpho** "
        "(`H1 − H3 = +13,17`, CI `[+9,31; +16,99]`, `p_Holm = 0,0000`). Trên cùng 1.960 câu, nhãn người vượt nhãn LLM thô tới "
        "`H4 − H5 = +13,22` (PhoBERT) và `+17,55` (BARTpho, đều `p_Holm = 0,0000`, tức 0/10.000 lượt hai đuôi). Trái lại, tầng "
        "Verifier chưa tạo mức tăng có ý nghĩa sau huấn luyện (`H6 − H5 = +0,74` ở PhoBERT, `p_Holm = 0,5200`; `−1,12` ở BARTpho, "
        "`p_Holm = 0,4480`). Phép kiểm tra độ nhạy phụ tính thêm **161 lượt dự đoán chưa ánh xạ** của BARTpho (trên tổng 6 nhánh, "
        "bên cạnh 5.147 bộ ba ánh xạ thành công) làm F1 giảm 0,22–0,55 điểm nhưng bảo toàn nguyên thứ hạng cả 6 nhánh."
    )
    add_callout(
        doc,
        "Tổng hợp 4 Phát hiện Khoa học Chính từ Chuỗi Thực nghiệm Đợt A và Đợt B",
        [
            "• **1. Hiệu quả vượt trội của mô hình chuyên biệt gọn nhẹ:** PhoBERT-base-v2 AllSyn (135M) đạt 49,67% Strict F1 (66,73% IoU-50), vượt Gemma-26B 5-shot (+26,24 điểm) và BiLSTM-CRF (+5,63 điểm), phù hợp suy luận CPU 25–39 ms.",
            "• **2. Dữ liệu tăng cường cải thiện mạnh lớp hiếm và giảm lỗi thực chất:** 9/10 lượt M1–M5 vượt M0; M6 cắt giảm tổng lỗi −11,47% (PhoBERT) và −7,99% (BARTpho), giảm mạnh nhất ở lỗi E1 (−80 / −49).",
            "• **3. Giá trị không thể thay thế của quy trình chuẩn hóa gán tay:** Thay 1.960 câu nhãn người bằng nhãn LLM+Verifier cục bộ (H1 → H3) làm sụt −10,56 đến −13,17 điểm Strict F1 (`p_Holm = 0,0000`); thậm chí trộn nhãn LLM nhiễu còn kém hơn bỏ hẳn 1.960 câu (`H3 < H2`).",
            "• **4. Định vị mở rộng 3 vùng & Veracity hiệu chuẩn vận hành ổn định:** Triệt tiêu 28 → 0 ca nhảy tọa độ xa (90,00% mẫu độc lập), giảm 29 → 3 báo nhầm bằng Hồi quy Logistic (95,43% CV; 86,96% Lượt 3 độc lập) và 0/80 rò rỉ tương lai.",
        ],
        is_code=False,
        accent_hex="1E3A5F",
    )

    # ------------------------------------------------------------------
    # CHƯƠNG IV. KẾT LUẬN
    # ------------------------------------------------------------------
    add_h1(doc, "Chương IV. KẾT LUẬN, HẠN CHẾ VÀ HƯỚNG PHÁT TRIỂN", page_break_before=True)

    add_h2(doc, "1. Kết quả đạt được")
    add_bullet(doc, "Hoàn chỉnh hệ thống Big Data 5 tầng vận hành ổn định: ",
               "Vận hành thông suốt từ thu nạp 16 luồng miễn phí → Kafka 4.3.1 KRaft → PySpark 4.2.0 → Delta Lake 4.4.1 ACID "
               "→ Redis 7.2 → Dashboard GIS 7 phân hệ; đạt 0 bản ghi trùng trên tải Burst (1.230) và Sustained (1.530), phục hồi "
               "Crash-Replay 100%, Failover JSON 98,65 ms (nhanh 70×), Live Demo Docker 30/12 (335 cụm confirmed, 0 rejected) "
               "và kiểm thử tự động 153 đạt / 1 bỏ qua (154 test).")
    add_bullet(doc, "Nâng cấp định vị 3 vùng TP.HCM và Xác thực Veracity hiệu chuẩn: ",
               "Triệt tiêu `28 → 0` ca nhảy xa > 1,5 km xuyên đủ TP.HCM cũ, Bình Dương cũ và Bà Rịa – Vũng Tàu cũ (90,00% đúng "
               "cấp trên 150 bài ngẫu nhiên, CI 84,16–93,85%); Hồi quy Logistic giảm 26 báo nhầm (F1 86,84% → 95,43%), bản chốt "
               "v8 đạt 86,96% F1 trên tập mới độc lập Lượt 3.")
    add_bullet(doc, "Đóng băng bộ dữ liệu sạch RadiNet v2.0 Clean chuẩn kiểm toán: ",
               "Hoàn tất quy trình 4 giai đoạn gồm Pilot IAA 4 vòng hai người độc lập (R4 Strict F1 85,80%, test 85,39%), "
               "chấm kép GĐ [6] (test_118 87,03%, dev_146 85,28%), Expert QC 2,50% (<5%), đưa dấu phẩy phi thập phân từ 13,09% "
               "xuống 0,28%, 0 rò rỉ xuyên tập và 0 lỗi chỉ số trên 12.749 bản ghi.")
    add_bullet(doc, "Tích hợp checkpoint HA1 AllSyn & hoàn tất chuỗi benchmark Đợt A–B: ",
               "Vận hành thật HA1 AllSyn (355/355 bài qua AI, 0 fallback, luồng đa phương tiện bất đồng bộ 0,106s / 4,949s); "
               "cung cấp một bảng ASTE chính duy nhất (PhoBERT 49,67%, BiLSTM-CRF 44,04%, Ensemble 49,47%), bảng Ablation 6 "
               "nhánh, benchmark M0–M6, phân tích lỗi E1–E6, SemEval 72,50%/70,02% và bằng chứng định lượng vai trò dữ liệu "
               "gán tay (`H1 − H3 = +10,56 / +13,17`).")

    add_h2(doc, "2. Hạn chế hiện tại (Ghi nhận trung thực)")
    add_bullet(doc, "Chênh lệch giữa cải thiện nhãn đầu vào và hiệu quả sau huấn luyện: ",
               "Trong Bước 2.4, bộ kiểm chứng cải thiện nhãn H6 trên train (+2,00 điểm) nhưng chưa tạo mức tăng F1 có ý nghĩa "
               "sau huấn luyện (H6 − H5). Tương tự, M6 chọn từ dev (47,94% / 42,07%) thấp hơn điểm test quan sát sau đánh giá "
               "của M4 (48,92%) và M5 (42,21%), và lớp POS vẫn là lớp khó nhất do cỡ mẫu test nhỏ (66 bộ ba).")
    add_bullet(doc, "Độ phủ vị trí trên nền tảng video ngắn và phạm vi đo đa phương tiện: ",
               "Trên tập mở rộng v8, TikTok có tỷ lệ bỏ sót cao hơn báo chí (81,08% vs. 98,08%) do nhiều chú thích video không "
               "ghi tên địa điểm cụ thể; luồng xử lý video/âm thanh mới kiểm chứng vận chuyển và cập nhật bất đồng bộ "
               "(0,106s / 4,949s), chưa có tập gán nhãn riêng để báo cáo độ chính xác phân loại ngập trên video.")
    add_bullet(doc, "Lưu trữ trọng số nhánh đối chứng Bước 2.4: ",
               "12 tệp trọng số nhánh đối chứng H1–H6 đã được giải phóng khỏi đĩa máy chủ GPU sau khi lưu mã SHA-256; tuy "
               "toàn bộ Bảng 5 và 70 kiểm định tái lập được đầy đủ từ 24 tệp dự đoán đã khóa (và không ảnh hưởng cặp vận hành "
               "HA1 AllSyn), việc chạy suy luận trực tiếp trên đúng trọng số cũ của nhánh đối chứng đòi hỏi huấn luyện lại.")

    add_h2(doc, "3. Hướng phát triển")
    add_bullet(doc, "Mở rộng hạ tầng GPU cho luồng video & xây dựng tập chuẩn đa phương tiện: ",
               "Triển khai worker GPU riêng cho CLIP + PhoWhisper + BARTpho và xây dựng tập gán nhãn video/ảnh thực tế tại "
               "TP.HCM để định lượng chính xác mức cải thiện Recall cho nguồn TikTok và YouTube.")
    add_bullet(doc, "Tích hợp camera giao thông và dự báo ngập ngắn hạn (30–60 phút): ",
               "Kết nối ảnh chụp định kỳ từ mạng lưới camera giao thông kết hợp dữ liệu radar mưa để mở rộng RadiNet từ giám "
               "sát ngập tức thời sang cảnh báo sớm nguy cơ ngập.")
    add_bullet(doc, "Hoàn thiện hồ sơ phát hành mở và bài báo nghiên cứu khoa học (Task C3): ",
               "Hoàn thiện Datasheet for Datasets, Data Statement v2, Protocol Changelog, rà soát ẩn danh đăng ký Zenodo DOI "
               "và soạn thảo bản thảo bài báo NCKH trên nền toàn bộ 8 Bảng và 2 Hình đã khóa sau khi nhận phê duyệt của Giảng viên.")

    # ------------------------------------------------------------------
    # NGUỒN THAM KHẢO
    # ------------------------------------------------------------------
    add_h1(doc, "NGUỒN THAM KHẢO", page_break_before=True)
    refs = [
        'Apache Software Foundation, "Apache Kafka 4.3 Documentation – KRaft Consensus Protocol," 2025. [Online]. Available: https://kafka.apache.org/documentation/',
        'M. Armbrust et al., "Structured Streaming: A Declarative API for Real-Time Applications in Apache Spark," in *Proc. ACM SIGMOD*, 2018, pp. 601–613.',
        'M. Armbrust et al., "Delta Lake: High-Performance ACID Table Storage over Cloud Object Stores," *Proc. VLDB Endowment*, vol. 13, no. 12, pp. 3411–3424, 2020.',
        'Redis Ltd., "Redis 7.2 Documentation – Geospatial Indexes, Sorted Sets and Eviction Policies," 2024. [Online]. Available: https://redis.io/docs/',
        'D. Q. Nguyen and A. T. Nguyen, "PhoBERT: Pre-trained language models for Vietnamese," in *Findings of EMNLP 2020*, pp. 1037–1042.',
        'N. L. Tran, D. M. Le, and D. Q. Nguyen, "BARTpho: Pre-trained Sequence-to-Sequence Models for Vietnamese," in *Proc. Interspeech 2022*, pp. 1461–1465.',
        'A. Radford et al., "Learning Transferable Visual Models From Natural Language Supervision (CLIP)," in *Proc. ICML 2021*, pp. 8748–8763.',
        'T. T. Le et al., "PhoWhisper: Automatic Speech Recognition for Vietnamese," in *Proc. ICLR Tiny Papers*, 2024.',
        'L. Xue et al., "mT5: A Massively Multilingual Pre-trained Text-to-Text Transformer," in *Proc. NAACL-HLT 2021*, pp. 483–498.',
        'A. Conneau et al., "Unsupervised Cross-lingual Representation Learning at Scale (XLM-RoBERTa)," in *Proc. ACL 2020*, pp. 8440–8451.',
        'L. Xu et al., "Position-Aware Tagging for Aspect Sentiment Triplet Extraction (ASTE-Data-V2)," in *Proc. EMNLP 2020*, pp. 2339–2349.',
        'P. Koehn, "Statistical Significance Tests for Machine Translation Evaluation (Paired Bootstrap Resampling)," in *Proc. EMNLP 2004*, pp. 388–395.',
        'S. Holm, "A Simple Sequentially Rejective Multiple Test Procedure," *Scandinavian Journal of Statistics*, vol. 6, no. 2, pp. 65–70, 1979.',
        'OpenStreetMap Contributors & Geofabrik, "Vietnam OpenStreetMap Extract (vietnam-261121.osm.pbf)," 2026; và Ủy ban Thường vụ Quốc hội, "Nghị quyết 1685/NQ-UBTVQH15 về sắp xếp ĐVHC cấp xã," 2025.',
        'Open-Meteo Weather Archive API (https://open-meteo.com/) và kho mã nguồn đồ án RadiNet: https://github.com/SE363-HVT/urban-flood-monitor',
    ]
    for idx, ref in enumerate(refs, start=1):
        add_reference(doc, idx, ref)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = docx.Document(str(TEMPLATE_PATH))
    update_cover_and_front_matter(doc)
    write_report_body(doc)
    doc.save(str(OUT_DOCX))
    print(f"[OK] Saved upgraded UIT SE363 Final Report v2: {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
