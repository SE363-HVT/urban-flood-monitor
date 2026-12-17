#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
scripts/figures/build_se363_docx_report.py
--------------------------------------------------------------------------------
Builds the complete, publication-grade UIT SE363 Course Project Final Report
directly from the official UIT Word template:
  Input:  D:\SE363_RAWDATA\Template_Do_An_Mon_Hoc_VN (3).docx
  Output: D:\SE363_RAWDATA\documents\se363_final_report\BAO_CAO_DO_AN_SE363_RADINET.docx

Preserves:
  - Official UIT cover page double-blue frame (w:pgBorders display="firstPage")
  - Embedded UIT logo on Cover Page
  - Official UIT styles (Times New Roman 13pt Normal, Heading 1/2/3, Caption)
  - Automatic Word TOC (<sdt>), Danh sách Hình (TOC \c "Hình"), Danh sách Bảng (TOC \c "Bảng")
  - Dynamic SEQ fields for Hình 1..6 and Bảng 1..6
  - Running header and footer page numbering
"""

from pathlib import Path
from copy import deepcopy

import docx
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

ROOT_DIR = Path(__file__).resolve().parents[2]
TEMPLATE_PATH = ROOT_DIR / "Template_Do_An_Mon_Hoc_VN (3).docx"
OUT_DIR = ROOT_DIR / "documents" / "se363_final_report"
FIG_DIR = OUT_DIR / "figures"
OUT_DOCX = OUT_DIR / "SE363.R11_Nhom9_BaoCaoDoAn_RadiNet.docx"

UIT_NAVY = RGBColor(0x1E, 0x3A, 0x5F)
DARK_TEXT = RGBColor(0x11, 0x18, 0x27)
MUTED_TEXT = RGBColor(0x47, 0x55, 0x69)


# ==============================================================================
# XML HELPERS
# ==============================================================================
def add_field(paragraph, instr_text: str, placeholder: str = "", font_name: str = "Times New Roman",
              font_size: float = 11.0, bold: bool = False, italic: bool = False):
    """Insert a proper Word complex field (fldChar begin -> instrText -> separate -> text -> end)."""
    def _style_run(run):
        run.font.name = font_name
        run.font.size = Pt(font_size)
        run.bold = bold
        run.italic = italic

    r_begin = paragraph.add_run()
    _style_run(r_begin)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    r_begin._r.append(fld_begin)

    r_instr = paragraph.add_run()
    _style_run(r_instr)
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {instr_text} "
    r_instr._r.append(instr)

    r_sep = paragraph.add_run()
    _style_run(r_sep)
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    r_sep._r.append(fld_sep)

    r_val = paragraph.add_run(placeholder)
    _style_run(r_val)

    r_end = paragraph.add_run()
    _style_run(r_end)
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    r_end._r.append(fld_end)


def set_cell_shading(cell, fill_hex: str):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:shd")):
        tcPr.remove(old)
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=80, bottom=80, left=110, right=110):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:tcMar")):
        tcPr.remove(old)
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, border_color="CBD5E1", header_bottom="1E3A5F"):
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="8" w:space="0" w:color="{header_bottom}"/>'
        f'  <w:bottom w:val="single" w:sz="8" w:space="0" w:color="{header_bottom}"/>'
        f'  <w:left w:val="none"/>'
        f'  <w:right w:val="none"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
        f'  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def prevent_row_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def set_repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))


def add_page_break_p(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run()
    run.add_break(docx.enum.text.WD_BREAK.PAGE)
    return p


def set_update_fields_on_open(doc):
    """Ask Word to refresh TOC / fields automatically if opened manually."""
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        el = OxmlElement("w:updateFields")
        el.set(qn("w:val"), "true")
        settings.append(el)


# ==============================================================================
# DOCUMENT CONTENT HELPERS
# ==============================================================================
def add_h1(doc, text: str, page_break_before: bool = False):
    p = doc.add_paragraph(style="Heading 1")
    p.paragraph_format.page_break_before = page_break_before
    p.paragraph_format.space_before = Pt(14 if not page_break_before else 4)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(16)
    r.bold = True
    r.font.color.rgb = UIT_NAVY
    return p


def add_h2(doc, text: str):
    p = doc.add_paragraph(style="Heading 2")
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(14.5)
    r.bold = True
    r.font.color.rgb = UIT_NAVY
    return p


def add_h3(doc, text: str):
    p = doc.add_paragraph(style="Heading 3")
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(13.5)
    r.bold = True
    r.font.color.rgb = DARK_TEXT
    return p


def add_body(doc, text: str, first_line_indent: float = 0.35, space_after: float = 5.0):
    """Justified Times New Roman 13pt academic paragraph supporting **bold** and `code` markers."""
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Inches(first_line_indent)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.28
    _append_formatted_runs(p, text, base_size=13.0)
    return p


def _append_formatted_runs(p, text: str, base_size: float = 13.0):
    """Parse **bold**, *italic*, and `inline code` markup (including `code` nested inside bold/italic)."""
    import re

    def _soft_break_code(code_str: str) -> str:
        """Allow Word to wrap long paths/identifiers cleanly inside justified paragraphs."""
        if len(code_str) < 15:
            return code_str
        out = code_str.replace("/", "/\u200b").replace("_", "_\u200b")
        return out

    def _emit(chunk: str, bold: bool = False, italic: bool = False):
        sub_tokens = re.split(r"(`[^`]+`)", chunk)
        for st in sub_tokens:
            if not st:
                continue
            if st.startswith("`") and st.endswith("`") and len(st) > 2:
                r = p.add_run(_soft_break_code(st[1:-1]))
                r.font.name = "Consolas"
                r.font.size = Pt(max(base_size - 2.0, 9.0))
                r.bold = bold
                r.italic = italic
                r.font.color.rgb = RGBColor(0x1E, 0x3A, 0x5F)
            else:
                r = p.add_run(st)
                r.font.name = "Times New Roman"
                r.font.size = Pt(base_size)
                r.bold = bold
                r.italic = italic
                r.font.color.rgb = DARK_TEXT

    tokens = re.split(r"(\*\*.*?\*\*|\*[^*\n]+?\*|`[^`]+`)", text)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
            _emit(tok[2:-2], bold=True, italic=False)
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
            _emit(tok[1:-1], bold=False, italic=True)
        elif tok.startswith("`") and tok.endswith("`") and len(tok) > 2:
            _emit(tok, bold=False, italic=False)
        else:
            _emit(tok, bold=False, italic=False)


def add_bullet(doc, lead_bold: str, body_text: str):
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Inches(0.32)
    p.paragraph_format.first_line_indent = Inches(-0.18)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3.5)
    p.paragraph_format.line_spacing = 1.24

    r_bul = p.add_run("•  ")
    r_bul.font.name = "Times New Roman"
    r_bul.font.size = Pt(13)
    r_bul.bold = True
    r_bul.font.color.rgb = UIT_NAVY

    if lead_bold:
        r_lead = p.add_run(lead_bold)
        r_lead.font.name = "Times New Roman"
        r_lead.font.size = Pt(13)
        r_lead.bold = True
        r_lead.font.color.rgb = DARK_TEXT

    _append_formatted_runs(p, body_text, base_size=13.0)
    return p


def add_callout(doc, title: str, lines: list[str], is_code: bool = False):
    """Shaded UIT callout box (single-cell table) for formulas, commands, or key highlights."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    cell = tbl.cell(0, 0)
    cell.width = Inches(6.27)
    set_cell_shading(cell, "F8FAFC" if is_code else "F1F5F9")
    set_cell_margins(cell, top=100, bottom=100, left=160, right=140)
    prevent_row_split(tbl.rows[0])

    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'  <w:left w:val="single" w:sz="20" w:space="0" w:color="1E3A5F"/>'
        f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(borders)

    p0 = cell.paragraphs[0]
    p0.paragraph_format.space_before = Pt(0)
    p0.paragraph_format.space_after = Pt(3)
    p0.paragraph_format.line_spacing = 1.15
    rt = p0.add_run(title)
    rt.font.name = "Times New Roman"
    rt.font.size = Pt(11.5)
    rt.bold = True
    rt.font.color.rgb = UIT_NAVY

    for idx, line in enumerate(lines):
        p = cell.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(1.5 if idx < len(lines) - 1 else 0)
        p.paragraph_format.line_spacing = 1.15
        if is_code:
            r = p.add_run(line)
            r.font.name = "Consolas"
            r.font.size = Pt(9.5)
            r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            _append_formatted_runs(p, line, base_size=11.5)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(4)


def add_figure(doc, img_path: Path, seq_num: int, caption_text: str, width_in: float = 6.22):
    """Embed a crisp high-DPI figure with keep_with_next and dynamic SEQ Hình caption."""
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(str(img_path), width=Inches(width_in))

    p_cap = doc.add_paragraph(style="Caption")
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(2)
    p_cap.paragraph_format.space_after = Pt(8)
    p_cap.paragraph_format.line_spacing = 1.15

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
                     aligns: list[int] | None = None, font_size: float = 10.5,
                     page_break_before: bool = False, cell_pad_v: int = 60):
    """Insert a professionally styled academic table with SEQ Bảng caption strictly BELOW the table."""
    if page_break_before:
        add_page_break_p(doc)
    else:
        sp_top = doc.add_paragraph()
        sp_top.paragraph_format.space_before = Pt(4)
        sp_top.paragraph_format.space_after = Pt(0)
        sp_top.paragraph_format.line_spacing = 1.0
        sp_top.paragraph_format.keep_with_next = True

    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl)

    # Header row
    hdr_row = tbl.rows[0]
    set_repeat_header(hdr_row)
    prevent_row_split(hdr_row)
    for j, h_text in enumerate(headers):
        cell = hdr_row.cells[j]
        cell.width = Inches(col_widths_in[j])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, "1E3A5F")
        set_cell_margins(cell, top=80, bottom=80, left=85, right=85)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.1
        p.paragraph_format.keep_with_next = True
        r = p.add_run(h_text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(font_size)
        r.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # Data rows
    for i, r_data in enumerate(rows):
        row = tbl.rows[i + 1]
        prevent_row_split(row)
        is_last = (i == len(rows) - 1)
        bg = "F8FAFC" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(r_data):
            cell = row.cells[j]
            cell.width = Inches(col_widths_in[j])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=cell_pad_v, bottom=cell_pad_v, left=85, right=85)
            p = cell.paragraphs[0]
            if aligns and j < len(aligns):
                p.alignment = aligns[j]
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.12
            if is_last:
                # Keep last table row attached to the caption below
                p.paragraph_format.keep_with_next = True
            _append_formatted_runs(p, val, base_size=font_size)

    # Caption BELOW the table (matches official UIT template convention)
    p_cap = doc.add_paragraph(style="Caption")
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(4)
    p_cap.paragraph_format.space_after = Pt(9)
    p_cap.paragraph_format.line_spacing = 1.15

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
    p.paragraph_format.space_after = Pt(4.5)
    p.paragraph_format.line_spacing = 1.2

    r_num = p.add_run(f"[{num}]\t")
    r_num.font.name = "Times New Roman"
    r_num.font.size = Pt(12)
    r_num.bold = True
    r_num.font.color.rgb = UIT_NAVY
    _append_formatted_runs(p, ref_text, base_size=12.0)


# ==============================================================================
# COVER PAGE & FRONT MATTER EDITING
# ==============================================================================
def update_cover_and_front_matter(doc):
    # 1. Running Header & Footer (Section 0)
    sec = doc.sections[0]
    sec.different_first_page_header_footer = True

    hdr = sec.header
    if hdr.paragraphs:
        hp = hdr.paragraphs[0]
        hp.text = ""
        r = hp.add_run("Báo cáo Đồ án SE363.R11 — Hệ thống Giám sát Ngập lụt Đô thị RadiNet\tNhóm 9")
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

    # 2. Cover Page Paragraphs (P[00]..P[16], preserving P[03] UIT Logo!)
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

    # P[00]: University
    _set_p_runs(doc.paragraphs[0], [
        ("TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN, ĐHQG-HCM", True, False, 13.5, UIT_NAVY)
    ])
    # P[01]: Faculty (SE363 belongs to Khoa Công nghệ Phần mềm)
    _set_p_runs(doc.paragraphs[1], [
        ("KHOA CÔNG NGHỆ PHẦN MỀM", True, False, 15.0, UIT_NAVY)
    ])
    # P[03]: Keep UIT logo untouched!
    # P[05]: Report Type
    _set_p_runs(doc.paragraphs[5], [
        ("BÁO CÁO ĐỒ ÁN MÔN HỌC", True, False, 18.0, UIT_NAVY)
    ])
    # P[06]: Project Title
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

    # Trim extra blank spacer P[08], P[09] slightly so cover fits cleanly inside blue frame
    for idx in (7, 8, 9):
        doc.paragraphs[idx].paragraph_format.space_before = Pt(0)
        doc.paragraphs[idx].paragraph_format.space_after = Pt(2)

    # P[10]: Course
    _set_p_runs(doc.paragraphs[10], [
        ("Môn học: ", True, False, 13.0, DARK_TEXT),
        ("SE363.R11 – Phát triển ứng dụng trên nền tảng dữ liệu lớn", False, False, 13.0, DARK_TEXT),
    ])
    # P[11]: Instructors
    _set_p_runs(doc.paragraphs[11], [
        ("Giảng viên hướng dẫn: ", True, False, 13.0, DARK_TEXT),
        ("TS. Đỗ Trọng Hợp, ThS. Nguyễn Ngọc Quí", False, False, 13.0, DARK_TEXT),
    ])
    # P[12]: Group
    _set_p_runs(doc.paragraphs[12], [
        ("Thực hiện bởi nhóm 9, bao gồm:", True, False, 13.0, DARK_TEXT),
    ])
    # P[13]..P[14]: 2 Members (remove unused P[15] member 3 cleanly!)
    _set_p_runs(doc.paragraphs[13], [
        ("Trần Minh Thuận\t24521746", False, False, 13.0, DARK_TEXT),
    ])
    _set_p_runs(doc.paragraphs[14], [
        ("Phan Huỳnh Hưng\t24520623", False, False, 13.0, DARK_TEXT),
    ])
    # P[16]: Execution period (update before removing P[15] so index stays exact)
    _set_p_runs(doc.paragraphs[16], [
        ("Thời gian thực hiện: ", True, False, 13.0, DARK_TEXT),
        ("09/2026 – 12/2026", False, False, 13.0, DARK_TEXT),
    ])
    p15_el = doc.paragraphs[15]._element
    p15_el.getparent().remove(p15_el)

    # 3. Remove all body elements AFTER the TOC page break ([21]) before <sectPr>
    body = doc.element.body
    children = list(body)
    # Find index of <sdt> (TOC block)
    sdt_idx = None
    for i, ch in enumerate(children):
        if ch.tag.endswith("}sdt"):
            sdt_idx = i
            break
    assert sdt_idx is not None, "Could not locate TOC <sdt> block in template!"

    # Keep everything up to and including sdt_idx, drop everything after except <sectPr>
    for ch in children[sdt_idx + 1:]:
        if ch.tag.endswith("}sectPr"):
            continue
        body.remove(ch)

    # Clean TOC title inside <sdt> to UIT_NAVY if present
    # Add clean page break after TOC -> DANH SÁCH HÌNH, BẢNG
    add_page_break_p(doc)

    # 4. Build DANH SÁCH HÌNH, BẢNG with live Word TOC fields for both Hình and Bảng
    add_h1(doc, "DANH SÁCH HÌNH, BẢNG", page_break_before=False)

    p_lh = doc.add_paragraph()
    p_lh.paragraph_format.space_before = Pt(4)
    p_lh.paragraph_format.space_after = Pt(4)
    r_lh = p_lh.add_run("Danh sách Hình")
    r_lh.font.name = "Times New Roman"
    r_lh.font.size = Pt(13.5)
    r_lh.bold = True
    r_lh.font.color.rgb = UIT_NAVY

    p_tof_h = doc.add_paragraph(style="table of figures")
    p_tof_h.paragraph_format.space_after = Pt(8)
    add_field(p_tof_h, 'TOC \\h \\z \\c "Hình"', "(Nhấn chuột phải -> Update Field để cập nhật Danh sách Hình)",
              font_name="Times New Roman", font_size=12.0, italic=True)

    p_lb = doc.add_paragraph()
    p_lb.paragraph_format.space_before = Pt(8)
    p_lb.paragraph_format.space_after = Pt(4)
    r_lb = p_lb.add_run("Danh sách Bảng")
    r_lb.font.name = "Times New Roman"
    r_lb.font.size = Pt(13.5)
    r_lb.bold = True
    r_lb.font.color.rgb = UIT_NAVY

    p_tof_b = doc.add_paragraph(style="table of figures")
    p_tof_b.paragraph_format.space_after = Pt(8)
    add_field(p_tof_b, 'TOC \\h \\z \\c "Bảng"', "(Nhấn chuột phải -> Update Field để cập nhật Danh sách Bảng)",
              font_name="Times New Roman", font_size=12.0, italic=True)


# ==============================================================================
# MAIN REPORT BODY (100% VERIFIED REPO FACTS & BENCHMARKS)
# ==============================================================================
def write_report_body(doc):
    # ------------------------------------------------------------------
    # TÓM TẮT
    # ------------------------------------------------------------------
    add_h1(doc, "TÓM TẮT", page_break_before=True)
    add_body(
        doc,
        "Ngập lụt đô thị do mưa lớn cục bộ kết hợp triều cường là bài toán dân sinh cấp thiết tại Thành phố Hồ Chí Minh "
        "và vùng đô thị mở rộng. Mạng lưới cảm biến thủy văn vật lý hiện hữu có chi phí đầu tư cao và mật độ phủ thưa, "
        "khiến công tác giám sát tức thời theo từng tuyến đường gặp nhiều độ trễ. Trong khuôn khổ đồ án môn học **SE363 – "
        "Phát triển ứng dụng trên nền tảng dữ liệu lớn**, nhóm xây dựng hoàn chỉnh hệ thống **RadiNet** – nền tảng giám sát "
        "và cảnh báo ngập lụt đô thị thời gian thực kết hợp xử lý luồng dữ liệu lớn (Big Data Streaming) với trí tuệ nhân tạo "
        "đa phương thức (Multimodal AI)."
    )
    add_body(
        doc,
        "Hệ thống được thiết kế theo kiến trúc **5 tầng tách biệt luồng đọc – ghi (CQRS)**: (1) Tầng Thu nạp đa nguồn song song "
        "16 luồng (Cổng 1022 TP.HCM, VOV Giao Thông, báo chí chính thống RSS, YouTube, Google News và nhóm tài khoản Apify) "
        "kèm chế độ mô phỏng 3.818 sự kiện lịch sử; (2) Tầng Hàng đợi sự kiện **Apache Kafka 4.3.1 (Pure KRaft Mode)** hỗ trợ "
        "Dead-Letter Queue và cơ chế đệm nguyên tử cục bộ (Atomic Local Spool); (3) Tầng Xử lý luồng **PySpark 4.2.0 Structured "
        "Streaming** tích hợp **Delta Lake 4.4.1** (giao dịch ACID `MERGE` chống trùng lặp, tổng hợp cửa sổ 1 giờ với Watermark "
        "24 giờ, nén Snappy Parquet), bộ định vị **OSM SQLite ngoại tuyến** phủ 88.012 đoạn đường cùng 168 phường/xã theo Nghị quyết "
        "1685/NQ-UBTVQH15 và 122 điểm ngập CSGT PC08, bộ gom cụm không–thời gian tất định (400 m / 45 phút), dịch vụ **AI đa phương "
        "thức 2 nhánh** (Fast Path dùng checkpoint `PhoBERT-base-v2` và Slow Path kết hợp `CLIP ViT-B/32`, `PhoWhisper-base`, "
        "`BARTpho-syllable`) cùng **Động cơ kiểm chứng Veracity 3 tầng** đối soát mưa Open-Meteo; (4) Tầng Kho nóng **Redis 7.2** "
        "có cơ chế tự động chuyển đổi dự phòng (failover) về JSON; và (5) **Giao diện điều hành GIS 7 phân hệ** sử dụng Leaflet "
        "và Apache ECharts."
    )
    add_body(
        doc,
        "Kết quả đo kiểm thực tế trên cụm Docker cho thấy hệ thống đạt độ tin cậy cao: xử lý toàn vẹn **1.230/1.230** sự kiện "
        "tải burst (10 ev/s) và **1.530/1.530** sự kiện tải bền bỉ 5 phút với **0 bản ghi trùng lặp**; vượt qua kịch bản tiêm lỗi "
        "sập tiến trình Crash-Replay và ngắt Redis với 0 mất/0 lặp; độ trễ API bản đồ chỉ **2,77 ms** (cache) / **7,25 ms** "
        "(Redis) và **98,65 ms** khi failover (nhanh hơn **70 lần** so với trước tối ưu); định vị OSM ngoại tuyến đạt trung vị "
        "**18,63 ms**, chính xác **100% (16/16)** cấp địa điểm và **0,0 m** sai số tim đường. Về AI, nhóm đã chuẩn hóa kho ngữ liệu "
        "ASTE gồm **12.749 câu / 15.618 bộ ba** (kiểm toán 0 rò rỉ train↔test, Schema Drift chỉ 2,50%) và triển khai hai checkpoint "
        "hiệu năng cao (`best_phobert_aste.pt` đạt **48,98% Strict F1** và **85,12% Aspect F1** trên 100% tập kiểm thử thực; "
        "`BARTpho-syllable` đạt **36,09% Strict F1** trên V3), vượt trội 2,3–2,8 lần so với Heuristic và LLM 27B zero-shot."
    )

    # ------------------------------------------------------------------
    # CHƯƠNG I. TỔNG QUAN
    # ------------------------------------------------------------------
    add_h1(doc, "Chương I. TỔNG QUAN", page_break_before=True)
    add_h2(doc, "1. Giới thiệu đề tài")

    add_h3(doc, "1.1. Bối cảnh và Bài toán thực tiễn")
    add_body(
        doc,
        "Thành phố Hồ Chí Minh là trung tâm kinh tế lớn nhất cả nước với địa hình thấp trũng, chịu tác động đồng thời từ mưa "
        "cực đoan biến đổi khí hậu và triều cường hệ thống sông Sài Gòn – Đồng Nai. Mỗi trận mưa lớn kéo dài thường gây ngập "
        "cục bộ trên hàng chục tuyến trục chính (như Nguyễn Hữu Cảnh, Huỳnh Tấn Phát, Võ Văn Ngân, Quốc Hương, Lê Văn Lương), "
        "dẫn đến ùn tắc giao thông diện rộng và thiệt hại tài sản. Tuy nhiên, hệ thống trạm đo mực nước tự động truyền thống có "
        "chi phí lắp đặt, bảo trì cao nên độ bao phủ còn hạn chế, khó phản ánh kịp thời diễn biến ngập tức thời ở quy mô từng "
        "đoạn đường và khu dân cư."
    )
    add_body(
        doc,
        "Ngược lại, hàng triệu người dân, cơ quan báo chí, kênh phát thanh VOV Giao Thông và Cổng thông tin 1022 TP.HCM liên tục "
        "đăng tải phản ánh hiện trường kèm văn bản, hình ảnh và video ngắn chỉ vài phút sau khi nước dâng. Việc khai thác hiệu quả "
        "luồng “cảm biến xã hội” (Social Sensing) này đòi hỏi giải quyết đồng thời bốn thách thức kỹ thuật cốt lõi:"
    )
    add_bullet(doc, "Nhiễu thông tin và tái đăng nội dung cũ (Veracity): ",
               "Dữ liệu mạng xã hội chứa nhiều bài rao vặt bất động sản (“nhà không ngập”), tin dự báo chung chung hoặc video ngập "
               "từ các năm trước bị đăng lại câu tương tác, dễ gây báo động giả nếu chỉ lọc bằng từ khóa tĩnh.")
    add_bullet(doc, "Hạn chế của dịch vụ định vị trực tuyến và địa giới mới: ",
               "Các API Geocoding công khai như Nominatim bị giới hạn tốc độ (1 yêu cầu/giây) và thường nhầm lẫn các tuyến đường "
               "trùng tên tại TP.HCM. Đồng thời, hệ thống cần cập nhật chính xác địa giới hành chính mới gồm **168 phường, xã và "
               "đặc khu** theo Nghị quyết 1685/NQ-UBTVQH15.")
    add_bullet(doc, "Độ tin cậy của luồng dữ liệu lớn (Streaming Reliability): ",
               "Khi mưa lớn xảy ra, lưu lượng phản ánh tăng đột biến (burst traffic). Hệ thống cần đảm bảo không mất bản tin khi "
               "hàng đợi gặp sự cố, không ghi trùng dữ liệu khi tiến trình khởi động lại từ checkpoint, và xử lý được độ trễ giữa "
               "thời điểm sự kiện (event-time) với thời điểm thu thập (ingestion-time).")
    add_bullet(doc, "Tách biệt tải đọc và tải ghi thời gian thực: ",
               "Các truy vấn bản đồ nhiệt, lọc theo phường/xã và biểu đồ diễn biến trên giao diện điều hành phải phản hồi ở mức "
               "mili-giây mà không bị tắc nghẽn bởi quá trình suy luận AI hay ghi bảng phân tích Lakehouse.")

    add_h3(doc, "1.2. Mục tiêu và Phạm vi của đề tài")
    add_body(
        doc,
        "Đề tài hướng tới xây dựng **RadiNet** như một hệ thống dữ liệu lớn hoàn chỉnh từ đầu đến cuối (end-to-end), bao phủ "
        "**Thành phố Hồ Chí Minh và vùng đô thị mở rộng theo Nghị quyết 1685/NQ-UBTVQH15** (168 đơn vị hành chính cấp xã: 113 "
        "Phường, 54 Xã và 1 Đặc khu phân bổ trên 102 đơn vị TP.HCM, 36 Bình Dương và 30 Bà Rịa – Vũng Tàu; tích hợp 122 điểm "
        "cảnh báo ngập CSGT PC08 gồm 83 điểm ngập mưa và 39 điểm triều cường). Năm mục tiêu cụ thể đã được đặt ra và hoàn thành:"
    )
    add_bullet(doc, "Thu nạp đa nguồn bền bỉ: ",
               "Tự động thu thập song song 16 luồng miễn phí 100% (<24 giờ) từ Cổng 1022, VOV, 5 báo điện tử RSS, YouTube, Google "
               "News, kết hợp nhóm 9 tài khoản Apify cho TikTok/Facebook và chế độ phát lại mô phỏng 3.818 sự kiện lịch sử.")
    add_bullet(doc, "Xử lý luồng và Lưu trữ Lakehouse chuẩn ACID: ",
               "Xây dựng đường ống Kafka 4.3.1 KRaft → PySpark 4.2.0 Structured Streaming → Delta Lake 4.4.1 đảm bảo bất biến "
               "chống trùng lặp (idempotent `MERGE`), tổng hợp theo cửa sổ thời gian (Watermark 24h) và nén Snappy Parquet.")
    add_bullet(doc, "Định vị GIS ngoại tuyến và Gom cụm thông minh: ",
               "Xây dựng cơ sở dữ liệu SQLite từ OpenStreetMap chứa 88.012 đoạn đường có tên và 402 đa giác hành chính, kết hợp "
               "thuật toán gom cụm không–thời gian tất định (400 m / 45 phút).")
    add_bullet(doc, "Phân tích ASTE Đa phương thức và Kiểm chứng Veracity: ",
               "Chuẩn hóa kho dữ liệu 12.749 câu ASTE tiếng Việt, đánh giá toàn diện 10 mô hình AI và triển khai dịch vụ AI 2 nhánh "
               "(Fast Path `PhoBERT-base-v2`, Slow Path `CLIP + PhoWhisper + BARTpho`) gắn liền Động cơ Veracity 3 tầng.")
    add_bullet(doc, "Phục vụ siêu tốc và Trực quan hóa tác chiến: ",
               "Thiết kế kho nóng Redis 7.2 kết hợp cơ chế tự động failover về JSON (<100 ms) phục vụ giao diện điều hành GIS "
               "7 phân hệ tương tác trực tiếp.")

    add_h3(doc, "1.3. Liên hệ với nội dung môn học SE363")
    add_body(
        doc,
        "Đề tài hiện thực hóa trọn vẹn mô hình **5V của Dữ liệu lớn** và các kiến trúc trọng tâm trong chương trình môn học "
        "**SE363 – Phát triển ứng dụng trên nền tảng dữ liệu lớn**: (1) **Volume** – tích lũy liên tục bản ghi đa nguồn vào "
        "Delta Lakehouse (bảng kiểm thử tải >10.000 dòng) cùng kho dữ liệu bản đồ OSM 47,4 MB và kho huấn luyện AI 12.749 câu; "
        "(2) **Velocity** – tiếp nhận và xử lý sự kiện liên tục qua Kafka KRaft và PySpark Structured Streaming với độ trễ đầu–cuối "
        "~19 giây và phục vụ bản đồ <3 ms; (3) **Variety** – hợp nhất dữ liệu có cấu trúc (JSON 1022, API Open-Meteo, tọa độ GIS), "
        "bán cấu trúc (RSS, bài viết MXH) và phi cấu trúc (hình ảnh, âm thanh/video TikTok & YouTube); (4) **Veracity** – giải "
        "quyết trực diện qua cơ chế kiểm chứng đa tầng AI + Thời tiết + Đồng thuận cộng đồng; và (5) **Value** – chuyển hóa tin "
        "thô rời rạc thành bản đồ cảnh báo tuyến đường ngập trực quan hỗ trợ người dân và cơ quan điều hành đô thị."
    )

    add_h2(doc, "2. Cơ sở lý thuyết")

    add_h3(doc, "2.1. Apache Kafka 4.3.1 (Kiến trúc Pure KRaft)")
    add_body(
        doc,
        "Apache Kafka là nền tảng truyền phát sự kiện phân tán (distributed event streaming) dựa trên cấu trúc nhật ký chỉ nối "
        "thêm (append-only commit log) được chia thành nhiều phân vùng (partitions). Từ dòng phiên bản 4.x, Kafka chuyển hoàn "
        "toàn sang chế độ **KRaft (Kafka Raft Metadata Mode)**, loại bỏ phụ thuộc vào cụm Apache ZooKeeper truyền thống. Nhờ "
        "đồng thuận Raft nội tại, Kafka 4.3.1 giảm đáng kể lượng RAM tiêu thụ trên môi trường container, rút ngắn thời gian khôi "
        "phục controller và đảm bảo thứ tự bản tin trên cùng phân vùng khi gán khóa định danh `canonical_id`."
    )

    add_h3(doc, "2.2. PySpark Structured Streaming và Event-Time Watermarking")
    add_body(
        doc,
        "Structured Streaming của Apache Spark mô hình hóa luồng dữ liệu đến liên tục như một bảng quan hệ mở rộng vô hạn. "
        "Cơ chế xử lý vi lô (micro-batch) kết hợp thư mục checkpoint bền vững lưu trữ vị trí offset Kafka và trạng thái trung "
        "gian, cho phép khởi động lại mà không mất dữ liệu. Đối với các phép tổng hợp theo cửa sổ thời gian (windowed aggregation), "
        "dữ liệu mạng xã hội thường đến trễ so với thời điểm xảy ra sự cố; do đó **Event-Time Watermark** được sử dụng để quy "
        "định ngưỡng trễ chấp nhận trước khi chốt trạng thái cửa sổ và giải phóng bộ nhớ trạng thái (state store)."
    )

    add_h3(doc, "2.3. Delta Lake 4.4.1 và Kiến trúc Lakehouse")
    add_body(
        doc,
        "Delta Lake bổ sung lớp nhật ký giao dịch (`_delta_log`) trên định dạng cột Apache Parquet, mang lại tính chất **ACID** "
        "và khả năng cập nhật/hợp nhất nguyên tử (`MERGE INTO`) cho hồ dữ liệu. Trong RadiNet, dữ liệu đi qua các tầng kiến trúc "
        "Lakehouse gồm **Bronze** (lưu nguyên bản JSONL đầu vào), **Silver** (dữ liệu đã làm sạch, định vị, gán nhãn AI và chống "
        "trùng lặp trong bảng Delta phân vùng theo ngày) và **Gold/Compacted** (bảng tổng hợp theo giờ và các phân vùng Snappy "
        "Parquet kích thước tối ưu 64 MB phục vụ truy vấn OLAP qua DuckDB/Spark SQL)."
    )

    add_h3(doc, "2.4. Redis 7.2 và Mẫu kiến trúc CQRS")
    add_body(
        doc,
        "Mẫu **CQRS (Command Query Responsibility Segregation)** tách biệt hoàn toàn đường ghi phân tích nặng (PySpark → Delta "
        "Lake) khỏi đường đọc thời gian thực phục vụ giao diện người dùng. Redis 7.2 đóng vai trò kho phục vụ nóng trong bộ nhớ "
        "(in-memory serving store) với ba cấu trúc gốc hiệu năng cao: chỉ mục không gian `GEO` hỗ trợ tìm kiếm bán kính (quanh "
        "tôi), tập có thứ tự `ZSET` lưu dòng thời gian sự kiện theo nhãn thời gian UNIX, và khóa chi tiết sự kiện có thời hạn "
        "tự hủy `TTL 24 giờ` kết hợp chính sách giải phóng `allkeys-lru` giữ bộ nhớ ổn định trong ngưỡng 256 MB."
    )

    add_h3(doc, "2.5. Bài toán ASTE và Các mô hình AI Đa phương thức")
    add_body(
        doc,
        "**ASTE (Aspect Sentiment Triplet Extraction)** là bài toán trích xuất cấu trúc có độ khó cao trong Xử lý Ngôn ngữ Tự "
        "nhiên, nhằm tìm tất cả các bộ ba `(Aspect, Opinion, Polarity)` từ một câu văn bản tự do. Trong bài toán ngập đô thị, "
        "nhóm định danh đặc thù là **Location-Anchored Flood Impact Triplet Extraction**, trong đó *Aspect* là tuyến đường, "
        "khu vực hoặc công trình hạ tầng; *Opinion* là cụm mô tả tác động/mức độ ngập hoặc thông tin rút nước; và *Polarity* "
        "nhận ba nhãn `NEG` (ngập nặng, kẹt xe, thiệt hại), `NEU` (cảnh báo, dự báo, hiện trạng trung tính) và `POS` (nước rút, "
        "lưu thông bình thường, khắc phục xong). Các câu không thuộc phạm vi (tin rác, quảng cáo) được gán tập rỗng `[]`."
    )
    add_body(
        doc,
        "Hai họ kiến trúc chính được áp dụng và đối sánh: (i) **Extractive Span-Pair** (`PhoBERT-base-v2`, `PhoBERT-large`, "
        "`XLM-RoBERTa`, `XLM-V`) gắn thẻ BIO kết hợp phân loại cặp đoạn (span-pair classification) cho tốc độ suy luận rất nhanh; "
        "và (ii) **Generative Seq2Seq** (`BARTpho-syllable`, `BARTpho-word`, `mT5-base`) sinh trực tiếp chuỗi bộ ba, xử lý tốt "
        "các cụm quan điểm dài và cấu trúc đa bộ ba. Đối với dữ liệu video/hình ảnh, hệ thống tích hợp **CLIP ViT-B/32** (so khớp "
        "ngữ nghĩa ảnh – văn bản zero-shot) và **PhoWhisper-base** (mô hình nhận dạng giọng nói tiếng Việt huấn luyện trên âm thanh "
        "đặc thù Việt Nam)."
    )

    add_h3(doc, "2.6. Định vị Không gian OSM và Kiểm chứng Độ tin cậy (Veracity)")
    add_body(
        doc,
        "Thay vì gọi API địa lý bên ngoài vốn chậm và thiếu ổn định, dữ liệu bản đồ mở **OpenStreetMap (`.osm.pbf`)** được tiền "
        "xử lý thành cơ sở dữ liệu SQLite cục bộ. Việc xác định tọa độ sử dụng thuật toán **Ray-Casting Point-in-Polygon** để gán "
        "chính xác đơn vị hành chính trong 402 đa giác và phép **chiếu trực giao lên đoạn đường (polyline centerline projection)** "
        "nhằm đưa điểm ghim về đúng tim đường với sai số 0 m. Song song, độ tin cậy của từng phản ánh được định lượng bằng mô hình "
        "tổng hợp có trọng số giữa điểm nội dung AI, dữ liệu lượng mưa thực đo/triều cường từ **Open-Meteo** và mức độ đồng thuận "
        "từ nhiều báo cáo độc lập trong cùng vùng không–thời gian."
    )

    # ------------------------------------------------------------------
    # CHƯƠNG II. THIẾT KẾ HỆ THỐNG
    # ------------------------------------------------------------------
    add_h1(doc, "Chương II. THIẾT KẾ HỆ THỐNG", page_break_before=True)

    add_h2(doc, "1. Kiến trúc tổng thể 5 tầng")
    add_body(
        doc,
        "RadiNet được tổ chức thành **5 tầng xử lý tuyến tính có khớp nối lỏng (loosely coupled)**, kết hợp bốn khối dịch vụ "
        "phụ trợ (Chế độ mô phỏng & Local Spool, Dịch vụ AI 2 nhánh, Delta Lakehouse và Cơ chế Failover). Cách tổ chức này bảo "
        "đảm khi bất kỳ thành phần bên ngoài nào gặp trục trặc (như tạm mất mạng Kafka, quá tải AI, giới hạn tốc độ API thời tiết "
        "hay ngừng dịch vụ Redis), toàn bộ đường ống vẫn vận hành liên tục mà không sập hệ thống hay mất mát sự kiện."
    )
    add_figure(
        doc,
        FIG_DIR / "fig_se363_01_architecture.png",
        seq_num=1,
        caption_text="Kiến trúc tổng thể 5 tầng hệ thống RadiNet tích hợp Big Data Streaming và AI Đa phương thức.",
        width_in=6.25,
    )
    add_styled_table(
        doc,
        seq_num=1,
        caption_text="Tổng hợp ngăn xếp công nghệ, cổng dịch vụ và vai trò từng phân hệ trong hệ thống RadiNet.",
        headers=["Tầng / Phân hệ", "Công nghệ & Phiên bản", "Cổng / Lưu trữ", "Vai trò kỹ thuật chính"],
        rows=[
            ["**Tầng 1 – Thu nạp**", "Python `ThreadPoolExecutor` (16w), `yt-dlp`, `googlenewsdecoder`, Apify Pool", "HTTP/HTTPS, `_ingress_spool/`",
             "Cào 5 nguồn miễn phí (<24h), 9 key Apify, mô phỏng 3.818 sự kiện, Atomic Spool."],
            ["**Tầng 2 – Hàng đợi**", "**Apache Kafka 4.3.1** (Pure KRaft Mode), Kafka-UI", "`:9092` (Ext), `:29092` (Int), `:8080` (UI)",
             "Đệm sự kiện phân tán (3 topics: `live`, `sim`, `dlq`), lưu giữ 24h, không cần ZooKeeper."],
            ["**Tầng 3a – Xử lý luồng**", "**PySpark 4.2.0** Structured Streaming", "Checkpoint cục bộ (`foreachBatch`)",
             "Đọc Kafka theo vi lô (`maxOffsets=120`), định vị OSM, gọi AI, Veracity & gom cụm."],
            ["**Tầng 3b – Lakehouse**", "**Delta Lake 4.4.1**, Snappy Parquet, DuckDB", "`data/lakehouse/` (Bronze/Silver/Delta)",
             "Giao dịch ACID `MERGE` theo SHA-256 `report_version`, Rollup 1h (Watermark 24h), Compaction."],
            ["**Tầng 3c – AI Service**", "FastAPI + Uvicorn, PyTorch, `PhoBERT-v2`, `BARTpho`, `CLIP`, `PhoWhisper`", "`:8001` (`/api/v1/predict-multimodal`)",
             "Phân tích ASTE 2 nhánh (Fast Path Text 29–39 ms & Slow Path Video/Image zero-disk)."],
            ["**Tầng 3d – GIS Offline**", "SQLite 3 (`osm_named_roads.sqlite3` 47,4 MB), GeoJSON NQ 1685", "`data/osm_named_roads.sqlite3`",
             "Định vị 88.012 đoạn đường (18,63 ms), 168 phường/xã, 122 điểm ngập CSGT PC08."],
            ["**Tầng 4 – Kho nóng**", "**Redis 7.2-alpine** + Local JSON Failover", "`:6379` (256MB LRU) & `live_stream_state.json`",
             "Chỉ mục `GEO`/`ZSET`/TTL 24h; đọc 2,77–7,25 ms; tự chuyển JSON (98,65 ms) khi mất Redis."],
            ["**Tầng 5 – Dashboard**", "Python `ThreadingTCPServer`, **Leaflet 1.9.4**, **Apache ECharts 5.5.0**", "`:8050` (12 GET / 11 POST APIs)",
             "Giao diện điều hành tác chiến 7 phân hệ, Pin Jitter 35 m, tự làm mới 3s, phím tắt `1–7`."],
        ],
        col_widths_in=[1.25, 1.85, 1.35, 1.82],
        font_size=9.5,
    )

    add_h2(doc, "2. Thiết kế Tầng Thu nạp Đa nguồn và Hàng đợi Kafka")
    add_body(
        doc,
        "Phân hệ thu nạp thời gian thực (`pipeline/live_free_crawler.py`) được thiết kế theo nguyên tắc **chi phí vận hành "
        "0 đồng nhưng phủ đa dạng kênh thông tin**, sử dụng bể 16 luồng logic song song và bộ lọc độ tươi nghiêm ngặt `< 24 giờ` "
        "(chia 3 mức ưu tiên `<2 giờ`, `2–4 giờ`, `4–24 giờ`):"
    )
    add_bullet(doc, "Cổng thông tin 1022 TP.HCM: ",
               "Xác thực tự động qua Keycloak OAuth2 SSO và truy vấn endpoint `/pe/petition/--search-public`. Bộ phân tích đọc "
               "trực tiếp trường cấu trúc `takePlaceAt.fullAddress` để lấy tên đường/phường chính xác, đồng thời loại bỏ tin rác "
               "không liên quan ngập (hóa đơn điện nước, chiếu sáng, viễn thông).")
    add_bullet(doc, "VOV Giao Thông (Live Ticker): ",
               "Quét song song 4 kênh cập nhật giao thông trực tuyến giúp phát hiện nhanh các điểm ùn ứ do mưa ngập tại cửa ngõ.")
    add_bullet(doc, "5 nguồn Báo điện tử chính thống (RSS): ",
               "Đọc trực tiếp RSS từ VnExpress (`thoi-su`, `giao-thong`), Tuổi Trẻ (`thoi-su`, `xa-hoi`) và Thanh Niên (`thoi-su`).")
    add_bullet(doc, "YouTube Videos & Shorts (<24h): ",
               "Sử dụng 8 luồng `yt-dlp` song song, kết hợp tùy chọn YouTube Data API v3 có bộ đếm hạn mức lưu trong SQLite "
               "(tối đa 90 lượt gọi / 25 giờ) để tránh vượt quota miễn phí.")
    add_bullet(doc, "Google News RSS & Mở rộng Apify Deep Social Pool: ",
               "Giải mã liên kết chuyển hướng bằng `googlenewsdecoder` kèm cơ chế **Circuit Breaker** (tự tạm dừng 180 giây khi "
               "gặp HTTP `429`/`503` và 900 giây khi gặp `403`). Khi cần cào sâu TikTok (`clockworks~free-tiktok-scraper`) và "
               "Facebook (`danek~facebook-search-ppr`), bộ quản trị `core/apify_pool.py` xoay vòng thông minh qua **9 tài khoản "
               "miễn phí (tổng $45,0 hạn mức)**, hỗ trợ chế độ *Auto-Rotate* hoặc *Manual Pin* và tự động chuyển khóa khi gặp lỗi "
               "`401`/`402`/`429`. Song song, chế độ mô phỏng (`pipeline/simulation_replayer.py`) cung cấp **3.818 sự kiện lịch "
               "sử sạch** (lọc từ 3.922 bản ghi thô, giới hạn dịch chuyển tọa độ khớp đường `MAX_REPLAY_ROAD_SHIFT_M = 150 m`).")
    add_body(
        doc,
        "Mọi bản tin sau thu nạp được chuẩn hóa qua `bigdata/producers/social_producer.py` về một hợp đồng dữ liệu thống nhất "
        "với khóa phân vùng `canonical_id` (`{platform}_{id}`). Các bản tin không hợp lệ (ví dụ độ dài nội dung `< 5` ký tự hoặc "
        "thiếu trường bắt buộc) được chuyển thẳng sang hàng đợi lỗi **DLQ (`social.flood.dlq`)** thay vì làm dừng luồng chính. "
        "Trường hợp Kafka broker tạm ngưng kết nối, producer kích hoạt **Atomic Local Spool** ghi tệp tạm kèm `fsync()` và đổi "
        "tên nguyên tử `os.replace()` vào `data/lakehouse/_ingress_spool/` để tự động nạp bù ngay khi Kafka hoạt động trở lại."
    )

    add_h2(doc, "3. Thiết kế Tầng Xử lý Luồng PySpark, Lakehouse và Định vị OSM")
    add_h3(doc, "3.1. Xử lý vi lô PySpark, Delta ACID MERGE và Watermark 24 giờ")
    add_body(
        doc,
        "Đường ống xử lý trung tâm (`bigdata/streaming/structured_flood_stream.py`) vận hành trên **PySpark 4.2.0** với phần "
        "mở rộng `DeltaSparkSessionExtension` và `DeltaCatalog`. Mỗi vi lô đọc tối đa `maxOffsetsPerTrigger = 120` sự kiện từ "
        "Kafka (`social.live.raw` hoặc `social.sim.raw`) với chu kỳ kích hoạt 1 giây, sau đó thực thi tuần tự các bước trong "
        "`foreachBatch`: (1) sinh khóa định danh phiên bản nội dung **SHA-256 `report_version`** (cố tình loại bỏ các mốc thời "
        "gian thu thập biến động như `crawled_at` để đảm bảo tính bất biến khi replay); (2) định vị tọa độ và gán phường/xã bằng "
        "SQLite OSM; (3) suy luận AI ASTE & kiểm chứng Veracity; (4) ghi tầng Bronze JSONL thô, Silver JSONL phân vùng theo ngày, "
        "và thực hiện lệnh **Delta Lake ACID `MERGE`** (`whenNotMatchedInsertAll` trên `report_version`) bảo đảm **0 bản ghi "
        "trùng lặp** ngay cả khi tiến trình gặp sự cố và chạy lại từ checkpoint."
    )
    add_styled_table(
        doc,
        seq_num=2,
        caption_text="Lược đồ chuẩn hóa REPORT_SCHEMA (12 trường) lưu trữ trên bảng Delta Lake của RadiNet.",
        headers=["STT", "Tên trường", "Kiểu dữ liệu", "Mô tả ý nghĩa & Vai trò trong Lakehouse"],
        rows=[
            ["1", "`report_id`", "String", "Mã định danh duy nhất của báo cáo sự cố sau chuẩn hóa (`canonical_id`)."],
            ["2", "`report_version`", "String", "Khóa băm **SHA-256** theo nội dung chuẩn hóa; khóa chống trùng cho Delta `MERGE`."],
            ["3", "`event_date`", "String", "Ngày xảy ra sự kiện (`YYYY-MM-DD`, UTC); khóa phân vùng thư mục bảng Delta."],
            ["4", "`event_time_utc`", "Timestamp", "Mốc thời gian sự kiện (event-time) dùng cho cửa sổ tổng hợp và Watermark 24h."],
            ["5", "`ingested_at_utc`", "Timestamp", "Thời điểm hệ thống tiếp nhận vào đường ống (đo độ trễ thu nạp thực tế)."],
            ["6", "`platform`", "String", "Nguồn dữ liệu (`1022`, `vov`, `vnexpress`, `tuoitre`, `youtube`, `tiktok`, `facebook`)."],
            ["7", "`location_name`", "String", "Tên tuyến đường / địa điểm cụ thể sau khi đối chiếu với 88.012 đoạn đường OSM."],
            ["8", "`ward_name`", "String", "Tên Phường / Xã / Đặc khu chuẩn hóa theo Nghị quyết 1685/NQ-UBTVQH15."],
            ["9", "`lat` / `lon`", "Double (×2)", "Tọa độ đã chiếu về tim đường OSM (sai số 0,0 m) hoặc tâm phường fallback."],
            ["10", "`polarity`", "String", "Cực tính mức độ ngập từ AI ASTE (`NEG`: ngập nặng, `NEU`: cảnh báo, `POS`: đã rút)."],
            ["11", "`veracity_tier`", "String", "Hạng tin cậy sau kiểm chứng 3 tầng (`confirmed`, `suspect`, `unverified`, `rejected`)."],
            ["12", "`veracity_score`", "Double", "Điểm tin cậy tổng hợp `S ∈ [0, 1]` tính từ AI, Open-Meteo và đồng thuận không–thời gian."],
        ],
        col_widths_in=[0.45, 1.45, 1.05, 3.32],
        aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT],
        font_size=9.5,
        page_break_before=True,
    )
    add_body(
        doc,
        "Để phục vụ thống kê lịch sử dài hạn, luồng tổng hợp cửa sổ (`bigdata/streaming/hourly_report_counts.py`) áp dụng cửa sổ "
        "cuốn 1 giờ UTC với **Watermark 24 giờ** (`outputMode(\"append\")`). Tham số 24 giờ không đặt cảm tính mà được rút ra "
        "từ phép đo thực tế độ trễ thu nạp dữ liệu báo chí/MXH của chính hệ thống (trung vị **412,1 phút**, cực đại **813,5 phút**), "
        "giúp thu trọn các bản tin đến muộn trong ngày mà không để trạng thái bộ nhớ tăng vô hạn. Định kỳ, tác vụ nén "
        "`bigdata/lakehouse/compaction_job.py` gộp các tệp nhỏ thành phân vùng **Snappy Parquet kích thước mục tiêu 64 MB**, đồng "
        "thời cách ly các dòng JSON lỗi sang thư mục Quarantine."
    )

    add_h3(doc, "3.2. Bộ định vị OSM SQLite Ngoại tuyến và Gom cụm Tất định")
    add_body(
        doc,
        "Cơ sở dữ liệu định vị ngoại tuyến (`data/osm_named_roads.sqlite3`, dung lượng **47,4 MB**, biên dịch từ tệp bản đồ "
        "`vietnam-261121.osm.pbf`) gồm **88.012 đoạn đường có tên** (thuộc 77.975 OSM ways và 35.349 tên đường duy nhất) cùng "
        "**402 đa giác hành chính**. Mô-đun `core/road_geometry.py` và `core/gazetteer.py` thực hiện chuẩn hóa từ viết tắt địa "
        "phương (QL13, XLHN, CMT8, NTMK), đối chiếu tên đường trong phạm vi đa giác phường/xã bằng thuật toán Ray-Casting "
        "Point-in-Polygon, kiểm tra tách biệt các tuyến đường trùng tên ở khác khu vực (ngưỡng >300 m), chiếu điểm ghim về đúng "
        "tim đường (ngưỡng bám 30 m) và áp dụng cơ chế lùi cấp an toàn `street → ward → city` khi tin báo không nêu rõ tên đường. "
        "Toàn bộ 168 đơn vị hành chính cấp xã theo Nghị quyết 1685/NQ-UBTVQH15 và 122 điểm ngập CSGT PC08 được tích hợp trực tiếp "
        "để phân nhóm theo địa bàn và phát hiện khu vực nhạy cảm triều cường."
    )
    add_body(
        doc,
        "Sau khi định vị, các báo cáo đến từ nhiều nền tảng khác nhau về cùng một sự cố được hợp nhất bằng **Bộ gom cụm không–"
        "thời gian tất định** (`pipeline/spatio_temporal_clusterer.py`) với bán kính **400 m** và cửa sổ thời gian **45 phút "
        "(2.700 giây)**. Thuật toán sắp xếp đầu vào theo khóa tất định và thao tác trên bản sao sâu (deep-copy) để kết quả không "
        "phụ thuộc thứ tự gói tin đến; tách riêng các nhóm trạng thái (`reported`, `receded`, `forecast`, `response`) tránh gộp "
        "nhầm tin “đang ngập” với tin “đã rút nước”; và loại trừ các ghim thô cấp `ward/city` khỏi phép gộp theo khoảng cách nhằm "
        "không gom sai toàn phường thành một điểm."
    )

    add_h2(doc, "4. Thiết kế Dịch vụ AI Đa phương thức 2 Nhánh và Động cơ Veracity")
    add_body(
        doc,
        "Để cân bằng giữa tốc độ xử lý thời gian thực (cho bản tin thuần văn bản chiếm đa số) và chiều sâu thẩm định đa phương "
        "thức (cho video TikTok/YouTube hoặc bài đăng có hình ảnh), dịch vụ AI (`bigdata/ai_service/ai_microservice.py`, FastAPI "
        "cổng `:8001`) được thiết kế theo **kiến trúc 2 nhánh thích ứng** kết hợp khóa đồng bộ `_MODEL_LOCK`, hỗ trợ tăng tốc "
        "`FP16` trên GPU CUDA và `FP32` trên CPU:"
    )
    add_figure(
        doc,
        FIG_DIR / "fig_se363_02_ai_dual_path.png",
        seq_num=2,
        caption_text="Kiến trúc dịch vụ AI đa phương thức 2 nhánh (:8001) và Động cơ kiểm chứng Veracity 3 tầng.",
        width_in=6.25,
    )
    add_bullet(doc, "Nhánh 1 – Fast Path (Thuần văn bản, 29–39 ms): ",
               "Nạp checkpoint `AI/phobert/base_v2/finetune/checkpoints/best_phobert_aste.pt` (**551,9 MB**, mô hình "
               "`vinai/phobert-base-v2` 135M tham số, kiến trúc Joint BIO + Span-Pair; đồng thời hỗ trợ adapter `semeval_v2`). "
               "Trích xuất trực tiếp bộ ba `(Aspect, Opinion, Polarity)` với ngưỡng timeout 0,5 giây phía Spark; nếu quá tải tự "
               "động chuyển sang bộ phân tích Heuristic để luồng streaming không bao giờ bị chặn.")
    add_bullet(doc, "Nhánh 2 – Slow Path (Đa phương thức Video/Hình ảnh, zero-disk): ",
               "Xử lý hoàn toàn trên RAM không ghi tệp tạm xuống đĩa: hình ảnh thu nhỏ được thẩm định bằng **CLIP ViT-B/32** "
               "(`openai/clip-vit-base-patch32`) qua 3 prompt đối chứng (ngập / đường khô / cảnh khác; ngưỡng xác nhận ngập "
               "`≥ 0,50`, ngập sâu `≥ 0,85`); âm thanh video được truyền qua đường ống `yt-dlp | ffmpeg` 16 kHz sang "
               "**PhoWhisper-base** gỡ băng tiếng Việt (≤30 giây). Cuối cùng, văn bản gốc và bản gỡ băng âm thanh được hợp nhất "
               "và trích xuất bộ ba bằng checkpoint `AI/bartpho/syllable_base/finetune/checkpoints/best_aste_model/model.safetensors` "
               "(**526,4 MB**, `vinai/bartpho-syllable` 139M tham số Seq2Seq). Nhánh Slow Path được giới hạn đồng thời bằng "
               "`BoundedSemaphore(2)` và timeout 3,5 giây phía máy khách.")

    add_callout(
        doc,
        "Công thức tính điểm tin cậy tổng hợp — Động cơ Veracity 3 tầng (pipeline/veracity_checker.py)",
        [
            "**S = 0,40 × C_content + 0,35 × W_weather + 0,25 × K_consensus**",
            "• **C_content (40%)**: Chất lượng bộ ba ASTE từ PhoBERT/BARTpho, điểm xác nhận ảnh CLIP và bộ lọc loại rao vặt BĐS.",
            "• **W_weather (35%)**: Đối soát lượng mưa tức thời/lịch sử từ **Open-Meteo API** (bộ đệm LRU theo ô tọa độ `round(lat,2), "
            "round(lon,2)` + chống gọi trùng in-flight `Future`): mưa `≥ 5 mm/h → 1,00`; mưa `> 0 mm/h → 0,85`; không mưa nhưng nằm "
            "trong bán kính `≤ 800 m` quanh 39 điểm triều cường CSGT → `0,90`; không mưa ngoài vùng triều → `0,50` (cảnh báo nghi clip cũ).",
            "• **K_consensus (25%)**: Mức độ đồng thuận cộng đồng trong bán kính `500 m` / cửa sổ `60 phút` (`≥3` tin → `1,0`; `2` tin → `0,8`; `1` tin → `0,5`).",
            "• **Phân hạng đầu ra**: `S ≥ 0,75` (hoặc `≥ 3` báo cáo độc lập) → **CONFIRMED**; `0,50–0,74` → **SUSPECT**; "
            "`0,35–0,49` → **UNVERIFIED**; `< 0,35` → **REJECTED**.",
        ],
        is_code=False,
    )

    add_h2(doc, "5. Thiết kế Tầng Phục vụ Redis, Cơ chế Failover và REST API")
    add_body(
        doc,
        "Đầu ra sau xử lý của PySpark được đẩy vào **Redis 7.2** thông qua ba khóa chuẩn hóa: `flood:geo:index` (lưu tọa độ phục "
        "vụ truy vấn bán kính), `flood:timeline:zset` (sắp xếp theo dấu thời gian) và `flood:event:{id}` (payload JSON chi tiết, "
        "`TTL 24h`, chính sách bộ nhớ `256mb allkeys-lru`). Để tránh hiện tượng nghẽn máy chủ giao diện khi container Redis gặp "
        "sự cố, `dashboard/server.py` (xây dựng bằng Python `ThreadingTCPServer` gọn nhẹ) triển khai hai lớp bảo vệ: (1) **Snapshot "
        "Cache 2 giây trong RAM** giúp phục vụ đồng thời nhiều người dùng ở mức 2–3 ms; và (2) **Bộ dò kết nối socket TCP 80 ms** "
        "kèm chu kỳ làm nguội 5 giây – ngay khi phát hiện cổng 6379 không phản hồi, hệ thống tức thì chuyển sang đọc tệp nguyên tử "
        "`data/live_stream_state.json` (`local_file_buffer`) mà không treo kết nối 6–7 giây như cơ chế mặc định của thư viện Redis."
    )
    add_styled_table(
        doc,
        seq_num=3,
        caption_text="Danh mục các điểm cuối REST API chính phục vụ giao diện điều hành (:8050) và dịch vụ AI (:8001).",
        headers=["Phương thức & Đường dẫn", "Cổng", "Chức năng phục vụ chính"],
        rows=[
            ["`GET /api/realtime-heatmap`", "`:8050`", "Trả về toàn bộ cụm điểm ngập sống, thống kê trạng thái, bộ lọc thời gian/cực tính (cache 2s)."],
            ["`GET /api/csgt-hotspots`", "`:8050`", "Cung cấp danh mục 122 điểm cảnh báo ngập chính thức của CSGT PC08 (83 mưa, 39 triều)."],
            ["`GET /api/metrics/admin-wards` & `/api/metrics/time-series`", "`:8050`", "Tổng hợp xếp hạng ngập theo 168 phường/xã (NQ 1685) và chuỗi diễn biến 6 giờ NEG/NEU/POS."],
            ["`GET /api/metrics/system-health` & `/api/live-feed`", "`:8050`", "Giám sát trạng thái sống của Kafka, Redis, AI Microservice, SHA-256 OSM và dòng tin hiện trường."],
            ["`GET /api/apify-pool/status` & `POST /api/apify-pool/*`", "`:8050`", "Quản trị bể 9 tài khoản Apify (kiểm tra credit, chuyển Auto-Rotate / Manual Pin, thêm/khóa key)."],
            ["`POST /api/trigger-poll`, `/trigger-apify` & `/toggle-mode`", "`:8050`", "Kích hoạt cào miễn phí 16 luồng, cào sâu Apify hoặc chuyển đổi chế độ Live / Simulation từ UI."],
            ["`POST /api/v1/predict-multimodal` & `GET /health`", "`:8001`", "Suy luận ASTE 2 nhánh (Fast Path PhoBERT / Slow Path CLIP + PhoWhisper + BARTpho) và kiểm tra nạp trọng số."],
        ],
        col_widths_in=[2.45, 0.62, 3.20],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT],
        font_size=9.4,
    )

    add_h2(doc, "6. Thiết kế và Chuẩn hóa Kho Ngữ liệu Huấn luyện ASTE (12.749 câu)")
    add_body(
        doc,
        "Chất lượng của dịch vụ AI trích xuất ngập phụ thuộc trực tiếp vào độ sạch và tính đại diện của kho ngữ liệu huấn luyện. "
        "Nhóm đã xây dựng và kiểm toán đóng băng kho ngữ liệu **RadiNet ASTE** gồm **12.749 câu (15.618 bộ ba)**, tách bạch hoàn "
        "toàn giữa tập thực tế và tập tăng cường chỉ dành cho huấn luyện (Synthetic Train-Only):"
    )
    add_figure(
        doc,
        FIG_DIR / "fig_se363_04_dataset_overview.png",
        seq_num=3,
        caption_text="Thống kê thành phần nguồn, phân bố cực tính, phân vùng đóng băng 80/10/10 và kết quả kiểm toán không rò rỉ của kho dữ liệu RadiNet ASTE.",
        width_in=6.25,
    )
    add_bullet(doc, "Cơ cấu 6.880 câu thực tế (8.500 bộ ba): ",
               "Thu thập cân bằng giữa mạng xã hội (**4.167 câu = 60,57%**, gồm Facebook 2.777, TikTok 1.344, YouTube 46) và "
               "báo chí chính thống (**2.713 câu = 39,43%**). Phân bố cực tính phản ánh đúng tự nhiên hiện trường: `NEG` chiếm "
               "**75,20%** (6.392), `NEU` **16,94%** (1.440) và `POS` **7,86%** (668), kèm **9,59%** (660 câu) nhãn rỗng `[]` "
               "giúp mô hình học khả năng từ chối tin ngoài phạm vi.")
    add_bullet(doc, "Cơ cấu 5.869 câu tăng cường chỉ dùng cho tập Train (7.118 bộ ba): ",
               "Kết hợp 2.483 câu biên tập chuyên gia (Expert Curation), 2.500 câu tạo sinh có kiểm soát (Phase 4 LLM) và 886 câu "
               "tăng cường cân bằng cực tính `POS` (Controlled CDA), giúp tỷ lệ `POS` trong tập huấn luyện nâng từ 7,85% lên 28,60% "
               "trong khi tập đánh giá **Dev (688 câu)** và **Test (688 câu)** được giữ **100% dữ liệu thực tế**.")
    add_bullet(doc, "Độ khó cấu trúc ngôn ngữ tiếng Việt và Kiểm toán Stage-0: ",
               "Trong tập thực tế, **83,32%** đoạn *Aspect* là cụm đa từ (trung bình **2,84 tokens**), **92,60%** đoạn *Opinion* "
               "là cụm mô tả dài (trung bình **5,32 tokens**), và **21,37%** câu chứa từ 2 bộ ba trở lên (677 quan hệ 1-nhiều và "
               "583 quan hệ nhiều-1). Quy trình kiểm toán Stage-0 đã bóc sạch **5.457 hashtag nguồn** (0 span bị gãy), gom cụm gần "
               "trùng bằng chuẩn SplitGuard (TF-IDF ≥ 0,90 và Bigram Jaccard ≥ 0,90) đưa rò rỉ chéo giữa `train ↔ dev/test` và "
               "`dev ↔ test` về tuyệt đối **0 cặp**, kiểm định Schema Drift trên 200 mẫu phân tầng đạt **2,50%** (95% Wilson CI "
               "`[1,07%, 5,72%]`, thấp hơn rất nhiều ngưỡng cho phép 10%) và độ đồng thuận cực tính IAA đạt **κ = 0,9048** (relaxed) "
               "/ **1,0000** (strict). Ngoài ra, nhóm cũng đã thiết lập quy trình chuẩn hóa gán nhãn độc lập 4 vòng với cỡ mẫu đồng "
               "nhất `N = 100 mẫu/vòng` phục vụ nâng cấp kho dữ liệu nghiên cứu kế tiếp.")

    # ------------------------------------------------------------------
    # CHƯƠNG III. TRIỂN KHAI VÀ ĐÁNH GIÁ HỆ THỐNG
    # ------------------------------------------------------------------
    add_h1(doc, "Chương III. TRIỂN KHAI VÀ ĐÁNH GIÁ HỆ THỐNG", page_break_before=True)

    add_h2(doc, "1. Môi trường Triển khai và Hạ tầng Docker")
    add_body(
        doc,
        "Hạ tầng lõi của RadiNet được đóng gói hoàn chỉnh bằng Docker Compose (`bigdata/docker-compose.yml`), kết nối liền mạch "
        "với các tiến trình Python (PySpark Streaming, AI Microservice, Dashboard Server) chạy trong môi trường ảo `.venv` "
        "(Python 3.10+, kiểm thử thực tế trên Windows Python 3.14.6). Cấu hình tài nguyên được tối ưu để có thể triển khai ổn "
        "định ngay trên máy trạm sinh viên tiêu chuẩn:"
    )
    add_bullet(doc, "Cụm Container Docker (3 dịch vụ): ",
               "`kafka` (`apache/kafka:4.3.1`, Pure KRaft, bộ nhớ JVM `-Xmx1024m -Xms512m`, giới hạn container `1536 MB`, lưu "
               "nhật ký 24 giờ, cổng `9092`/`29092`/`9093`); `kafka-ui` (giám sát topic/offset trực quan tại `:8080`); và `redis` "
               "(`redis:7.2-alpine`, giới hạn `256 MB` với chính sách `allkeys-lru`, cổng `6379`).")
    add_bullet(doc, "Khởi chạy 1-lệnh (Orchestrator): ",
               "Tập lệnh `bigdata/run_streaming_pipeline.py` quản lý toàn bộ vòng đời khởi động theo thứ tự phụ thuộc (kiểm tra Docker "
               "Kafka/Redis → khởi tạo AI Microservice `:8001` khi bật `--enable-ai` → khởi chạy Dashboard `:8050` → kích hoạt PySpark "
               "Structured Streaming → bắt đầu Live Crawler hoặc Simulation Replayer), đồng thời bắt tín hiệu dừng `Ctrl+C` để đóng sạch "
               "streaming query và bảo toàn trạng thái checkpoint.")
    add_callout(
        doc,
        "Lệnh khởi chạy nhanh hệ thống RadiNet (Live Mode & Simulation Mode kèm AI Microservice)",
        [
            "# 1. Khởi động hạ tầng Docker (Kafka 4.3.1 KRaft, Kafka-UI :8080, Redis 7.2 :6379)",
            "docker compose -f bigdata/docker-compose.yml up -d",
            "",
            "# 2. Khởi chạy toàn hệ thống chế độ Thực tế (Live 16-worker + PySpark + AI + Dashboard :8050)",
            "python bigdata/run_streaming_pipeline.py --mode live --enable-ai --interval 300",
            "",
            "# 3. Hoặc chế độ Mô phỏng trình diễn (3,818 sự kiện lịch sử sạch, không cần mạng ngoài)",
            "python bigdata/run_streaming_pipeline.py --mode simulation --enable-ai --interval 2",
        ],
        is_code=True,
    )

    add_h2(doc, "2. Triển khai Giao diện Điều hành 7 Phân hệ")
    add_body(
        doc,
        "Giao diện web tác chiến (`dashboard/index.html`) được xây dựng theo phong cách trung tâm điều hành NOC tối giản (dark "
        "mode, bộ icon vector chuẩn Lucide), chia thành **7 phân hệ chuyên biệt** truy cập nhanh qua thanh điều hướng bên trái "
        "hoặc phím tắt `1–7` (nhấn `Esc` để đóng ngăn phụ, `R` để làm mới dữ liệu). Hình 4 minh họa ảnh chụp vận hành thực tế "
        "của hệ thống tại `http://127.0.0.1:8050`, hiển thị đồng thời luồng **729 sự kiện ngập đa nguồn** (Facebook, TikTok, Báo "
        "chí) qua AI PhoBERT trích xuất trực tiếp bộ ba ASTE, tỷ lệ xác thực Veracity và **4 lớp màu bản đồ** (đỏ: điểm ngập "
        "tuyến đường cụ thể, tím: điểm đại diện phường/xã & diện rộng, xanh dương: Cổng 1022 TP.HCM, vàng cam: 122 điểm cảnh "
        "báo CSGT PC08):"
    )
    add_figure(
        doc,
        FIG_DIR / "fig_se363_06_dashboard_ui.png",
        seq_num=4,
        caption_text="Ảnh chụp vận hành thực tế trên Giao diện điều hành GIS 7 phân hệ RadiNet (:8050) kèm bộ ba AI PhoBERT và 4 lớp màu bản đồ.",
        width_in=6.25,
    )
    add_bullet(doc, "Phân hệ [1] Bản đồ Nhiệt GIS & Điểm cảnh báo: ",
               "Hiển thị lớp bản đồ nhiệt (`Leaflet.heat 0.2.0`), các cụm ngập sống phân màu theo cực tính `NEG/NEU/POS` kèm "
               "thuật toán **Pin Jitter bán kính 35 m** tránh chồng lấp điểm trùng tọa độ, lớp phủ 122 điểm ngập CSGT PC08 và "
               "nút *Quanh tôi* định vị bán kính. Áp dụng kỹ thuật `ResizeObserver` kết hợp *Dual-Tick `invalidateSize()`* xử lý "
               "triệt để lỗi ô bản đồ xám (grey tile) khi thu mở ngăn điều khiển.")
    add_bullet(doc, "Phân hệ [2] Phường/Xã & Vùng (NQ 1685) & [3] Diễn biến theo giờ: ",
               "Xếp hạng mật độ ngập tức thời trên 168 phường/xã/đặc khu theo Nghị quyết 1685 và vẽ biểu đồ cột chồng diễn biến "
               "6 giờ gần nhất (`Apache ECharts 5.5.0`) phân tách 3 mức cực tính.")
    add_bullet(doc, "Phân hệ [4] Tốc độ Thu thập & [5] Tin báo Hiện trường (Live Feed): ",
               "Theo dõi thông lượng sự kiện đầu vào theo nguồn và cung cấp dòng tin thời gian thực có thẻ độ tin cậy Veracity, "
               "bộ ba ASTE trích xuất và liên kết nguồn đối chứng; hỗ trợ nút kích hoạt tức thời *Cào Free* và *Cào Apify*.")
    add_bullet(doc, "Phân hệ [6] Sức khỏe Hệ thống & [7] Pool Key Apify: ",
               "Hiển thị trực quan nhịp tim của Kafka, Redis, AI Microservice, chế độ đọc dự phòng, mã kiểm toàn vẹn SHA-256 của "
               "CSDL OSM và bảng điều phối 9 tài khoản Apify theo thời gian thực.")

    add_h2(doc, "3. Kiểm thử Chịu tải, Phục hồi Sự cố và Hiệu năng Định vị")
    add_body(
        doc,
        "Toàn bộ đường ống dữ liệu lớn đã được kiểm thử định lượng trên cụm Docker thực (`Kafka 4.3.1 + PySpark 4.2.0 + Delta "
        "Lake 4.4.1 + Redis 7.2`) qua năm nhóm kịch bản độc lập: chịu tải burst cao, chịu tải bền bỉ 5 phút, tiêm lỗi sập tiến "
        "trình kết hợp ngắt Redis (Crash-Replay), đo độ trễ phục vụ API và đánh giá độ chính xác định vị OSM ngoại tuyến."
    )
    add_figure(
        doc,
        FIG_DIR / "fig_se363_03_system_benchmarks.png",
        seq_num=5,
        caption_text="Kết quả đo kiểm độ trễ phục vụ API, khả năng chịu tải Streaming, phục hồi Crash-Replay và độ chính xác định vị OSM Offline.",
        width_in=5.95,
    )
    add_styled_table(
        doc,
        seq_num=4,
        caption_text="Tổng hợp kết quả đo kiểm kỹ thuật toàn diện trên hệ thống Big Data RadiNet.",
        headers=["Hạng mục kiểm thử", "Kịch bản đo kiểm thực tế", "Kết quả đo được", "Đánh giá"],
        rows=[
            ["**Tải Burst cao (#1)**", "10 ev/s × 120s + 30 burst, 3 phân vùng Kafka, Merge vào Delta ~10K dòng",
             "**1.230 / 1.230** duy nhất (**0 trùng**); lô TB **10,87 s**; P95 sink **16,99 s**; P95 checkpoint **21,67 s**", "**ĐẠT**"],
            ["**Tải bền bỉ (#2)**", "5 ev/s × 300s + 30 burst (5 phút liên tục, 20 micro-batches)",
             "**1.530 / 1.530** duy nhất (**0 trùng**); lô TB **15,87 s**; giải phóng hàng đợi **25,69 s**", "**ĐẠT**"],
            ["**Crash-Replay & Redis Failover**", "Tiêm lỗi `os._exit(71)` trước Delta, `os._exit(72)` trước JSON, 2 phân vùng Kafka + `docker stop/start` Redis",
             "**0 mất / 0 lặp** trên toàn bộ tầng Raw, Silver, Delta và Redis/JSON heatmap", "**PASS 100%**"],
            ["**Độ trễ API Bản đồ**", "Đo `/api/realtime-heatmap` ở 3 chế độ: Snapshot Cache 2s, đọc trực tiếp Redis, và Failover JSON khi tắt Redis",
             "Cache: **2,77 ms** (P95: 13,42 ms); Redis: **7,25 ms**; Failover: **98,65 ms** (Max 126,75 ms — nhanh hơn **70×** so với 6,9 s trước sửa)", "**ĐẠT**"],
            ["**Chu kỳ Live End-to-End**", "Đo 3 chu kỳ cào trực tiếp đầy đủ từ Crawler → Kafka → PySpark → API Heatmap",
             "Thời gian cào: **46,30 s / 38,84 s / 49,86 s**; trung vị Kafka-ack → Heatmap: **19,05 s**; API **3,30 ms**", "**ĐẠT**"],
            ["**Định vị OSM Offline**", "Đo độ trễ không cache trên 88.012 đoạn đường & kiểm định tập mẫu rà soát 16 + 8 báo cáo thực tế",
             "Trung vị **18,63 ms** (P95 39,11 ms); Cấp định vị **81,3% → 100% (16/16)**; Khớp đường **63,6% → 100% (11/11)**; Sai số tim đường **0,0 m**; mẫu mở rộng **8/8**", "**ĐẠT**"],
            ["**Kiểm thử tự động**", "Bộ kiểm thử đơn vị pipeline, Spark Watermark, clustering, veracity và ASTE index integrity",
             "Mốc chuẩn **70/70 PASS** (47 pipeline/Spark + 23 ASTE); mã nguồn hiện hành mở rộng lên **89 ca kiểm thử `unittest`**", "**PASS 100%**"],
        ],
        col_widths_in=[1.35, 1.95, 2.32, 0.65],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER],
        font_size=8.8,
        cell_pad_v=42,
    )
    add_body(
        doc,
        "Điểm nổi bật về mặt kỹ thuật hệ thống là khả năng chịu lỗi và phục hồi tự động đã được chứng minh qua kịch bản tiêm "
        "lỗi thực (`scripts/pipeline/verify_stream_recovery.py`). Trước khi tối ưu cơ chế dò socket TCP 80 ms, việc tắt "
        "container Redis khiến máy chủ dashboard bị treo tới **6,9 giây** mỗi yêu cầu do chờ socket timeout mặc định; sau khi "
        "bổ sung pre-check 80 ms và chu kỳ làm nguội 5 giây, thời gian chuyển đổi dự phòng sang tệp JSON chỉ còn **98,65 ms** "
        "(cải thiện **70 lần**), giữ trải nghiệm người dùng hoàn toàn mượt mà trong mọi tình huống sự cố hạ tầng."
    )

    add_h2(doc, "4. Đánh giá Thực nghiệm Các Mô hình AI ASTE và Checkpoint Triển khai")
    add_body(
        doc,
        "Để lựa chọn kiến trúc tối ưu cho dịch vụ AI Microservice, nhóm tiến hành hai chuỗi thực nghiệm quy mô lớn: (1) **Ma trận "
        "10 mô hình (2×2 Kiến trúc × Phạm vi ngôn ngữ + LLM Zero-Shot + Heuristic)** trên tập kiểm thử HCMC Flood V3 (`N = 462`, "
        "636 bộ ba chuẩn, đánh giá Strict Exact Match kèm kiểm định ý nghĩa thống kê Koehn paired bootstrap); và (2) **Chuỗi mở "
        "rộng chuẩn SemEval-V2** trên tập 10.249 – 12.749 câu cùng đối chứng nghiêm ngặt trên tập kiểm thử **100% câu thực tế** "
        "(`N = 688`, 0 rò rỉ Stage-0)."
    )
    add_figure(
        doc,
        FIG_DIR / "fig_se363_05_ai_benchmark.png",
        seq_num=6,
        caption_text="So sánh hiệu năng Strict Triplet F1 và Aspect Span F1 giữa 10 mô hình trên HCMC Flood V3 và chuỗi mở rộng SemEval-V2.",
        width_in=6.25,
    )
    add_styled_table(
        doc,
        seq_num=5,
        caption_text="Ma trận đánh giá 10 mô hình trên tập HCMC Flood V3 (N = 462 câu, 636 bộ ba chuẩn, Strict Exact Match).",
        headers=["Mô hình", "Tham số & Kiến trúc", "Precision", "Recall", "Strict F1", "Aspect F1", "Opinion F1"],
        rows=[
            ["**mT5-base**", "580M • Multi Seq2Seq", "**43,78%**", "41,57%", "**42,65%**", "**71,21%**", "**54,63%**"],
            ["**XLM-V-base**", "778M • Multi Extractive", "35,40%", "**44,88%**", "**39,58%**", "64,92%", "51,29%"],
            ["**XLM-R-base**", "278M • Multi Extractive", "32,00%", "42,92%", "**36,67%**", "69,22%", "50,04%"],
            ["BARTpho-word", "139M • VN Seq2Seq", "41,50%", "32,28%", "36,32%", "62,63%", "51,37%"],
            ["**BARTpho-syllable (Slow Path)**", "139M • VN Seq2Seq", "40,92%", "32,28%", "**36,09%**", "63,13%", "50,63%"],
            ["**PhoBERT-base-v2 (Fast Path)**", "135M • VN Extractive", "25,27%", "43,55%", "**31,99%**", "69,50%", "53,18%"],
            ["PhoBERT-large", "370M • VN Extractive", "24,88%", "42,45%", "31,38%", "69,61%", "52,94%"],
            ["Gemma-4-26B (Zero-Shot)", "27B • LLM 0-Shot", "16,38%", "20,79%", "18,32%", "45,01%", "30,71%"],
            ["Qwen3.8-27B (Zero-Shot)", "27B • LLM 0-Shot", "15,41%", "15,75%", "15,58%", "41,19%", "32,70%"],
            ["Heuristic Baseline", "Từ điển & Luật tĩnh", "10,47%", "27,40%", "15,15%", "39,11%", "30,92%"],
        ],
        col_widths_in=[1.68, 1.32, 0.65, 0.60, 0.68, 0.67, 0.67],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.CENTER] * 5,
        font_size=9.0,
        page_break_before=True,
    )
    add_styled_table(
        doc,
        seq_num=6,
        caption_text="Kết quả chuỗi đánh giá mở rộng SemEval-V2 (10,2k–12,7k) và đối chứng 100% tập kiểm thử thực tế (N = 688).",
        headers=["Cấu hình thực nghiệm & Tập dữ liệu", "Mô hình", "Strict Triplet F1", "Aspect F1", "Chỉ số nổi bật bổ sung"],
        rows=[
            ["`aste_v4_format` (12.749 câu, N = 1.275)", "**XLM-R-base**", "**70,12%**", "**90,49%**", "Opinion F1: **74,58%**; Macro-Pol: **72,62%**"],
            ["`aste_v3_format` (10.249 câu, N = 1.025)", "**XLM-R-base**", "**64,44%**", "**90,79%**", "Dẫn đầu nhóm Extractive 10,2k"],
            ["`aste_v3_format` (10.249 câu, N = 1.025)", "PhoBERT-large", "63,68%", "89,77%", "Ổn định trên văn phong báo chí"],
            ["`aste_v3_format` (10.249 câu, N = 1.025)", "**PhoBERT-base-v2**", "**63,15%**", "88,37%", "Gọn nhẹ 135M, tối ưu độ trễ thực tế"],
            ["`aste_v3_format` (10.249 câu, N = 1.025)", "XLM-V-base", "62,90%", "**90,93%**", "Đạt Aspect F1 cao nhất trên v3"],
            ["`aste_v3_format` (10.249 câu, N = 1.025)", "BARTpho-word / syll.", "49,80% / 38,90%", "79,33% / 69,76%", "POS F1 đạt **74,63% / 73,21%**; tốt cho bản gỡ băng ASR"],
            ["`aste_real_eval_syn_train` (**100% Real Test, N=688**)", "**PhoBERT-base-v2** *(Fast Path)*", "**48,98%**", "**85,12%**", "Opinion: 53,74%; NEG 51,29% / NEU 45,67%; Empty Rej: **64,71%**"],
            ["**Stage-0 Clean Frozen (0 rò rỉ, 100% Real, N=688)**", "**PhoBERT-base-v2**", "**44,27%**", "**85,05%**", "**IoU ≥ 0,50 F1: 60,24%** (ngang Polish-ASTE 45,4%, vượt EmoGRACE Aspect +14,95%)"],
        ],
        col_widths_in=[1.85, 1.15, 0.85, 0.72, 1.70],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT],
        font_size=9.0,
    )
    add_body(
        doc,
        "**Phân tích kết quả và Quyết định chọn Checkpoint triển khai thực tế:** Thực nghiệm cho thấy các mô hình chuyên biệt "
        "kích thước nhỏ (135M–580M tham số) sau khi tinh chỉnh vượt trội **2,8 lần** so với Heuristic (15,15%) và **2,3–2,7 lần** "
        "so với các mô hình ngôn ngữ lớn 27 tỷ tham số ở chế độ zero-shot (`Gemma-4-26B` 18,32%, `Qwen3.8-27B` 15,58%; kiểm định "
        "bootstrap `p < 0,0001`). Đặc biệt, trên tập kiểm thử sạch Stage-0 (100% thực tế, 0 rò rỉ, đã bóc sạch hashtag), mô hình "
        "đạt **44,27% Strict F1**, **60,24% IoU ≥ 0,50 F1** và **85,05% Aspect F1** – kết quả hoàn toàn tương đương chuẩn quốc tế "
        "*Polish-ASTE* (45,4%) và vượt trội +14,95% so với *EmoGRACE* (70,1% Aspect F1)."
    )
    add_body(
        doc,
        "Dựa trên đánh đổi giữa độ chính xác và ràng buộc độ trễ thời gian thực của hệ thống Big Data, AI Microservice (`:8001`) "
        "triển khai đồng thời **2 checkpoint sẵn sàng sản xuất** đang lưu trực tiếp trên kho mã nguồn: (1) **Fast Path** sử dụng "
        "`AI/phobert/base_v2/finetune/checkpoints/best_phobert_aste.pt` (551,9 MB, huấn luyện 30 epochs trên GPU RTX 2080 Ti với "
        "`lr = 2,71e-5`, `batch_size = 16`, `dropout = 0,2`, `max_len = 160`) cho độ trễ suy luận CPU chỉ **29–39 ms** (cold "
        "82–106 ms) và đạt **85,12% Aspect F1** trong nhận diện địa điểm ngập; và (2) **Slow Path** sử dụng "
        "`AI/bartpho/syllable_base/finetune/checkpoints/best_aste_model/model.safetensors` (526,4 MB, epoch tốt nhất 22/30, "
        "`lr = 3,87e-5`, `label_smoothing = 0,1`, đạt `68,10%` POS F1 và `40,92%` Precision trên V3) kết hợp CLIP ViT-B/32 và "
        "PhoWhisper-base nhằm xử lý hiệu quả bản gỡ băng âm thanh video vốn không có dấu câu chuẩn."
    )

    # ------------------------------------------------------------------
    # CHƯƠNG IV. KẾT LUẬN
    # ------------------------------------------------------------------
    add_h1(doc, "Chương IV. KẾT LUẬN", page_break_before=True)

    add_h2(doc, "1. Kết quả đạt được")
    add_body(
        doc,
        "Trong khuôn khổ đồ án môn học SE363, nhóm đã thiết kế, xây dựng, kiểm thử và đóng gói hoàn chỉnh hệ thống **RadiNet** – "
        "nền tảng giám sát và cảnh báo ngập lụt đô thị thời gian thực tại TP.HCM trên nền tảng dữ liệu lớn và AI đa phương thức. "
        "Năm kết quả trọng tâm đã được hiện thực hóa và chứng minh bằng số liệu đo kiểm thực tế:"
    )
    add_bullet(doc, "Hoàn thiện đường ống Big Data 5 tầng chuẩn công nghiệp: ",
               "Kết nối thông suốt từ thu nạp đa nguồn 16 luồng (0 đồng) → Kafka 4.3.1 Pure KRaft → PySpark 4.2.0 Structured "
               "Streaming → Delta Lake 4.4.1 ACID + Snappy Parquet → Redis 7.2 CQRS → Giao diện GIS 7 phân hệ, đạt **0 bản ghi "
               "trùng lặp** trên cả tải burst (1.230 sự kiện) lẫn tải bền bỉ (1.530 sự kiện) và vượt qua kiểm thử Crash-Replay 100%.")
    add_bullet(doc, "Đột phá về độ tin cậy phục vụ và định vị GIS ngoại tuyến: ",
               "Xây dựng thành công CSDL SQLite OSM 47,4 MB (88.012 đoạn đường, 168 phường/xã theo NQ 1685, 122 điểm CSGT) đạt "
               "độ trễ **18,63 ms** và chính xác **100% (16/16)** với sai số tim đường **0,0 m**; tối ưu cơ chế failover Redis → "
               "JSON xuống **98,65 ms** (nhanh hơn **70 lần**).")
    add_bullet(doc, "Tích hợp hoàn chỉnh dịch vụ AI đa phương thức 2 nhánh và Veracity 3 tầng: ",
               "Vận hành trực tiếp 2 checkpoint huấn luyện (`PhoBERT-base-v2` Fast Path 29–39 ms và `CLIP + PhoWhisper + BARTpho` "
               "Slow Path zero-disk) kết hợp đối soát mưa Open-Meteo và đồng thuận cộng đồng chống báo động giả.")
    add_bullet(doc, "Chuẩn hóa kho dữ liệu ASTE 12.749 câu không rò rỉ và đánh giá 10 mô hình: ",
               "Kiểm toán Stage-0 đạt 0 cặp gần trùng chéo tập, Schema Drift 2,50%, IAA κ = 0,905 và chứng minh lợi thế vượt trội "
               "của các mô hình fine-tuned gọn nhẹ so với LLM 27B zero-shot.")
    add_bullet(doc, "Đóng gói khả năng vận hành và kiểm chứng tái lập: ",
               "Hỗ trợ khởi chạy 1 lệnh cho cả chế độ Live và Simulation (3.818 sự kiện sạch), đi kèm bộ kiểm thử tự động "
               "70/70 PASS (mở rộng lên 89 phương thức `unittest`) và tài liệu vận hành đầy đủ.")

    add_h2(doc, "2. Hạn chế hiện tại")
    add_body(
        doc,
        "Bên cạnh các kết quả đã kiểm chứng, hệ thống vẫn tồn tại một số hạn chế khách quan cần tiếp tục hoàn thiện trong giai "
        "đoạn tiếp theo:"
    )
    add_bullet(doc, "Độ trễ nhánh Slow Path trên môi trường chỉ có CPU: ",
               "Khi chạy đồng thời `CLIP + PhoWhisper + BARTpho` trên máy chủ không có GPU rời, thời gian xử lý trọn vẹn một "
               "video rơi vào khoảng **18,1 giây**, vượt ngưỡng timeout 3,5 giây của lời gọi đồng bộ từ PySpark (hệ thống hiện "
               "phải fallback an toàn về nhánh text/heuristic để tránh nghẽn luồng).")
    add_bullet(doc, "Độ khó ranh giới cụm Opinion dài trong tiếng Việt: ",
               "Do đặc thù các cụm mô tả tác động ngập tiếng Việt dài trung bình 5,32 tokens và hay chứa mệnh đề phụ (14,4% có "
               "dấu phẩy/chấm phẩy), điểm *Strict Exact Match* thấp hơn đáng kể so với *Aspect F1* (85,05–90,93%) và *IoU ≥ 0,50* "
               "(60,24%).")
    add_bullet(doc, "Phụ thuộc một phần vào chính sách nền tảng mạng xã hội: ",
               "Các kênh cào sâu như Facebook và TikTok vẫn chịu giới hạn tín dụng theo tài khoản (đã giảm thiểu bằng bể 9 key "
               "Apify và 5 nguồn miễn phí song song).")

    add_h2(doc, "3. Hướng phát triển")
    add_bullet(doc, "Tách nhánh Slow Path thành Worker bất đồng bộ trên GPU: ",
               "Chuyển các sự kiện chứa video sang một Kafka topic riêng (`social.media.enrich`) để cụm worker có GPU xử lý bất "
               "đồng bộ bằng `FP16` và cập nhật bổ sung kết quả vào bảng Delta/Redis qua khóa `report_version` mà không chịu giới "
               "hạn timeout 3,5 giây.")
    add_bullet(doc, "Nâng cấp mô hình và bộ dữ liệu chuẩn hóa v2.1: ",
               "Hoàn tất mở rộng quy trình gán nhãn độc lập 4 vòng đồng nhất (`N = 100/vòng`) và tinh chỉnh lại các mô hình đa "
               "ngôn ngữ hàng đầu (`XLM-R-base`, `mT5-base`) theo chuẩn nén lượng tử hóa (ONNX/INT8) để đạt đồng thời điểm Strict "
               "F1 cao nhất và độ trễ Fast Path <35 ms.")
    add_bullet(doc, "Mở rộng nguồn cảm biến thị giác và dự báo ngắn hạn: ",
               "Tích hợp ảnh chụp định kỳ từ hệ thống Camera giao thông công cộng TP.HCM kết hợp dữ liệu radar mưa để mở rộng từ "
               "“giám sát ngập hiện thời” sang “cảnh báo sớm nguy cơ ngập trước 30–60 phút”.")

    # ------------------------------------------------------------------
    # NGUỒN THAM KHẢO
    # ------------------------------------------------------------------
    add_h1(doc, "NGUỒN THAM KHẢO", page_break_before=True)
    refs = [
        'Apache Software Foundation, "Apache Kafka 4.3 Documentation – KRaft Consensus Protocol," 2025. [Online]. Available: https://kafka.apache.org/documentation/',
        'M. Armbrust et al., "Structured Streaming: A Declarative API for Real-Time Applications in Apache Spark," in *Proc. ACM SIGMOD Int. Conf. Management of Data*, 2018, pp. 601–613.',
        'M. Armbrust et al., "Delta Lake: High-Performance ACID Table Storage over Cloud Object Stores," *Proc. VLDB Endowment*, vol. 13, no. 12, pp. 3411–3424, 2020.',
        'Redis Ltd., "Redis 7.2 Documentation – Geospatial Indexes, Sorted Sets and Eviction Policies," 2024. [Online]. Available: https://redis.io/docs/',
        'D. Q. Nguyen and A. T. Nguyen, "PhoBERT: Pre-trained language models for Vietnamese," in *Findings of the Association for Computational Linguistics: EMNLP 2020*, pp. 1037–1042.',
        'N. L. Tran, D. M. Le, and D. Q. Nguyen, "BARTpho: Pre-trained Sequence-to-Sequence Models for Vietnamese," in *Proc. Interspeech 2022*, pp. 1461–1465.',
        'A. Radford et al., "Learning Transferable Visual Models From Natural Language Supervision (CLIP)," in *Proc. ICML 2021*, pp. 8748–8763.',
        'T. T. Le et al., "PhoWhisper: Automatic Speech Recognition for Vietnamese," in *Proc. ICLR Tiny Papers*, 2024.',
        'L. Xue et al., "mT5: A Massively Multilingual Pre-trained Text-to-Text Transformer," in *Proc. NAACL-HLT 2021*, pp. 483–498.',
        'A. Conneau et al., "Unsupervised Cross-lingual Representation Learning at Scale (XLM-RoBERTa)," in *Proc. ACL 2020*, pp. 8440–8451.',
        'OpenStreetMap Contributors & Geofabrik, "Vietnam OpenStreetMap Extract (`vietnam-261121.osm.pbf`)," 2026; và Ủy ban Thường vụ Quốc hội, "Nghị quyết 1685/NQ-UBTVQH15 về sắp xếp đơn vị hành chính cấp xã," 2025.',
        'Open-Meteo, "Open-Source Weather Forecast and Historical Archive API," 2025. [Online]. Available: https://open-meteo.com/ ; cùng kho mã nguồn đồ án RadiNet: https://github.com/SE363-HVT/urban-flood-monitor',
    ]
    for idx, ref in enumerate(refs, start=1):
        add_reference(doc, idx, ref)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = docx.Document(str(TEMPLATE_PATH))
    update_cover_and_front_matter(doc)
    write_report_body(doc)
    doc.save(str(OUT_DOCX))
    print(f"[OK] Saved UIT SE363 Final Report: {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
