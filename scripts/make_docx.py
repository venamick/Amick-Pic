# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Amick Pic contributors
# -*- coding: utf-8 -*-
"""Build the Amick Pic review report DOCX from report_source.md."""
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "scripts" / "report_source.md"
OUT = ROOT / "deliverables" / "AmickPic-方案评估报告.docx"

EA_FONT = "Microsoft YaHei"
LATIN_FONT = "Calibri"
CODE_FONT = "Consolas"
ACCENT = RGBColor(0x2F, 0x6F, 0xED)
DARK = RGBColor(0x1F, 0x3A, 0x5F)
TEXT = RGBColor(0x1F, 0x23, 0x28)
SUB = RGBColor(0x5B, 0x65, 0x73)
MUTED = RGBColor(0x8A, 0x94, 0xA3)
BORDER = "D9DFE7"
HEADER_FILL = "E8F0FF"
CODE_FILL = "F4F6F8"


def set_run_font(run, name=LATIN_FONT, eastasia=EA_FONT, size=None, bold=None, color=None, italic=None):
    run.font.name = name
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:eastAsia"), eastasia)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def shade(paragraph_or_cell, fill):
    el = paragraph_or_cell._element
    pPr = el.get_or_add_pPr() if hasattr(el, "get_or_add_pPr") else el.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    pPr.append(shd)


def cell_shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def set_cell_margins(table, top=40, bottom=40, left=70, right=70):
    tblPr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for tag, val in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        node = OxmlElement(f"w:{tag}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        mar.append(node)
    tblPr.append(mar)


def set_table_borders(table, color=BORDER, sz=4):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        node = OxmlElement(f"w:{edge}")
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), str(sz))
        node.set(qn("w:space"), "0")
        node.set(qn("w:color"), color)
        borders.append(node)
    tblPr.append(borders)


def repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    node = OxmlElement("w:tblHeader")
    node.set(qn("w:val"), "true")
    trPr.append(node)


def cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    node = OxmlElement("w:cantSplit")
    node.set(qn("w:val"), "true")
    trPr.append(node)


def add_hyperlink(paragraph, url, text):
    part = paragraph.part
    r_id = part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    new_run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), LATIN_FONT)
    rFonts.set(qn("w:hAnsi"), LATIN_FONT)
    rFonts.set(qn("w:eastAsia"), EA_FONT)
    rPr.append(rFonts)
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "2F6FED")
    rPr.append(color)
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rPr.append(u)
    new_run.append(rPr)
    t = OxmlElement("w:t")
    t.text = text
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


INLINE_RE = re.compile(r"(\*\*.+?\*\*|`.+?`|\[[^\]]+\]\([^)]+\)|https?://[^\s<)]+)")


def add_inline(paragraph, text, size=10.5, color=TEXT, bold=False):
    pos = 0
    for m in INLINE_RE.finditer(text):
        if m.start() > pos:
            run = paragraph.add_run(text[pos:m.start()])
            set_run_font(run, size=size, bold=bold, color=color)
        token = m.group(0)
        if token.startswith("**") and token.endswith("**"):
            run = paragraph.add_run(token[2:-2])
            set_run_font(run, size=size, bold=True, color=color)
        elif token.startswith("`") and token.endswith("`"):
            run = paragraph.add_run(token[1:-1])
            set_run_font(run, name=CODE_FONT, size=size - 1, color=RGBColor(0x9A, 0x2E, 0x4A))
        elif token.startswith("[") and "](" in token:
            mm = re.match(r"\[([^\]]+)\]\(([^)]+)\)", token)
            add_hyperlink(paragraph, mm.group(2), mm.group(1))
        elif token.startswith("http"):
            add_hyperlink(paragraph, token, token)
        pos = m.end()
    if pos < len(text):
        run = paragraph.add_run(text[pos:])
        set_run_font(run, size=size, bold=bold, color=color)


def add_body(doc, text):
    p = doc.add_paragraph(style="Body Text")
    add_inline(p, text, 10.5, TEXT)


def add_bullet(doc, text, level=0):
    style = "List Bullet" if level == 0 else "List Bullet 2"
    try:
        p = doc.add_paragraph(style=style)
    except KeyError:
        p = doc.add_paragraph(style="Body Text")
        p.paragraph_format.left_indent = Cm(0.74 + 0.6 * level)
    add_inline(p, text, 10.5, TEXT)


def add_number(doc, text, n):
    # Manual numbering avoids Word continuing numbering across unrelated lists.
    p = doc.add_paragraph(style="Body Text")
    p.paragraph_format.left_indent = Cm(0.74)
    p.paragraph_format.first_line_indent = Cm(-0.4)
    p.paragraph_format.space_after = Pt(3)
    run = p.add_run(f"{n}. ")
    set_run_font(run, size=10.5, color=TEXT, bold=True)
    add_inline(p, text, 10.5, TEXT)


def add_code(doc, lines):
    p = doc.add_paragraph()
    p.style = doc.styles["Body Text"]
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.left_indent = Cm(0.2)
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.0
    shade(p, CODE_FILL)
    for i, line in enumerate(lines):
        run = p.add_run(line)
        set_run_font(run, name=CODE_FONT, eastasia=EA_FONT, size=8.5, color=RGBColor(0x24, 0x29, 0x2F))
        if i < len(lines) - 1:
            run.add_break()


def parse_table(lines, start):
    rows = []
    i = start
    while i < len(lines) and lines[i].strip().startswith("|"):
        line = lines[i].strip()
        if not re.match(r"^\|?[\s:\-|]+\|?$", line):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            rows.append(cells)
        i += 1
    return rows, i


def add_table(doc, rows):
    if not rows:
        return
    cols = max(len(r) for r in rows)
    table = doc.add_table(rows=len(rows), cols=cols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    set_table_borders(table)
    set_cell_margins(table)
    font_size = 8.5 if cols <= 6 else 8.0
    for r_idx, row in enumerate(rows):
        tr = table.rows[r_idx]
        cant_split(tr)
        if r_idx == 0:
            repeat_header(tr)
        for c_idx in range(cols):
            cell = tr.cells[c_idx]
            text = row[c_idx] if c_idx < len(row) else ""
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.05
            p.paragraph_format.first_line_indent = Cm(0)
            add_inline(p, text, font_size, TEXT, bold=(r_idx == 0))
            if r_idx == 0:
                cell_shade(cell, HEADER_FILL)
    return table


def add_hr(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(6)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), BORDER)
    pBdr.append(bottom)
    pPr.append(pBdr)


def add_image(doc, path, alt, width_cm=16.4):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run()
    run.add_picture(str(path), width=Cm(width_cm))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.first_line_indent = Cm(0)
    cap.paragraph_format.space_after = Pt(8)
    r = cap.add_run(alt)
    set_run_font(r, size=9, color=MUTED, italic=True)


def add_field(paragraph, instr, placeholder="1", size=9, color=MUTED):
    run = paragraph.add_run()
    fld = OxmlElement("w:fldChar")
    fld.set(qn("w:fldCharType"), "begin")
    run._r.append(fld)

    run = paragraph.add_run()
    instr_el = OxmlElement("w:instrText")
    instr_el.set(qn("xml:space"), "preserve")
    instr_el.text = f" {instr} "
    run._r.append(instr_el)

    run = paragraph.add_run()
    fld = OxmlElement("w:fldChar")
    fld.set(qn("w:fldCharType"), "separate")
    run._r.append(fld)

    run = paragraph.add_run(placeholder)
    set_run_font(run, size=size, color=color)

    run = paragraph.add_run()
    fld = OxmlElement("w:fldChar")
    fld.set(qn("w:fldCharType"), "end")
    run._r.append(fld)


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run("第 ")
    set_run_font(run, size=9, color=MUTED)
    add_field(p, "PAGE", "1")
    run = p.add_run(" 页 / 共 ")
    set_run_font(run, size=9, color=MUTED)
    add_field(p, "NUMPAGES", "1")
    run = p.add_run(" 页")
    set_run_font(run, size=9, color=MUTED)


def add_header(section, title="Amick Pic 方案评估报告", version="v1.7"):
    header = section.header
    p = header.paragraphs[0]
    p.paragraph_format.first_line_indent = Cm(0)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(f"{title}  ·  {version}")
    set_run_font(run, size=8.5, color=MUTED)
    run = p.add_run("\t内部评审")
    set_run_font(run, size=8.5, color=MUTED)
    pPr = p._p.get_or_add_pPr()
    tabs = OxmlElement("w:tabs")
    tab = OxmlElement("w:tab")
    tab.set(qn("w:val"), "right")
    tab.set(qn("w:pos"), "9360")
    tabs.append(tab)
    pPr.append(tabs)
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "4")
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), BORDER)
    pBdr.append(bottom)
    pPr.append(pBdr)


def setup_styles(doc):
    normal = doc.styles["Normal"]
    normal.font.name = LATIN_FONT
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = TEXT
    rPr = normal.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:eastAsia"), EA_FONT)

    body = doc.styles["Body Text"]
    body.font.name = LATIN_FONT
    body.font.size = Pt(10.5)
    body.paragraph_format.line_spacing = 1.5
    body.paragraph_format.space_after = Pt(5)
    body.paragraph_format.first_line_indent = Cm(0.74)

    h1 = doc.styles["Heading 1"]
    h1.font.name = EA_FONT
    h1.font.size = Pt(18)
    h1.font.bold = True
    h1.font.color.rgb = DARK
    h1.paragraph_format.space_before = Pt(6)
    h1.paragraph_format.space_after = Pt(10)
    h1.paragraph_format.page_break_before = False
    h1.paragraph_format.keep_with_next = True

    h2 = doc.styles["Heading 2"]
    h2.font.name = EA_FONT
    h2.font.size = Pt(14)
    h2.font.bold = True
    h2.font.color.rgb = ACCENT
    h2.paragraph_format.space_before = Pt(12)
    h2.paragraph_format.space_after = Pt(5)
    h2.paragraph_format.keep_with_next = True

    h3 = doc.styles["Heading 3"]
    h3.font.name = EA_FONT
    h3.font.size = Pt(11.5)
    h3.font.bold = True
    h3.font.color.rgb = TEXT
    h3.paragraph_format.space_before = Pt(8)
    h3.paragraph_format.space_after = Pt(3)
    h3.paragraph_format.keep_with_next = True

    for style_name in ("List Bullet", "List Bullet 2", "List Number"):
        try:
            st = doc.styles[style_name]
            st.font.name = LATIN_FONT
            st.font.size = Pt(10.5)
            st.paragraph_format.space_after = Pt(2)
            st.paragraph_format.line_spacing = 1.3
        except KeyError:
            pass


def add_cover(doc):
    for _ in range(4):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run("AMICK PIC  ·  方案评估")
    set_run_font(r, size=10, color=ACCENT, bold=True)

    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(8)
    r = p.add_run("Amick Pic")
    set_run_font(r, size=36, color=DARK, bold=True)

    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run("跨平台图片查看与格式转换工具")
    set_run_font(r, size=20, color=TEXT, bold=True)

    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(4)
    r = p.add_run("需求分析 · 设计方案 · 测试计划 · 风险评估")
    set_run_font(r, size=12, color=SUB)

    add_hr(doc)

    meta = [
        ("文档编号", "AMP-REV-001"),
        ("版本", "v1.7（M5 发布）"),
        ("日期", "2026-12-16"),
        ("状态", "0.1.0 Windows standard 无签名预发布包通过发布检查"),
        ("适用读者", "产品负责人、技术负责人、研发、测试、DevOps、法务/财务"),
    ]
    table = doc.add_table(rows=len(meta), cols=2)
    table.autofit = True
    set_table_borders(table, "FFFFFF", 0)
    set_cell_margins(table, 30, 30, 40, 40)
    for i, (k, v) in enumerate(meta):
        for j, text in enumerate((k, v)):
            cell = table.rows[i].cells[j]
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.first_line_indent = Cm(0)
            r = p.add_run(text)
            set_run_font(r, size=10, color=SUB if j == 0 else TEXT, bold=(j == 0))
    doc.add_paragraph()
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run("本文件为方案评审稿，不含可编译实现。文中性能/体积为工程估算，需在 M0 技术验证中复核。")
    set_run_font(r, size=9, color=MUTED, italic=True)
    doc.add_page_break()


def add_control_page(doc):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run("文档控制")
    set_run_font(r, size=18, color=DARK, bold=True)

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run("修订记录")
    set_run_font(r, size=12, color=ACCENT, bold=True)
    rows = [["版本", "日期", "变更", "作者"],
            ["v0.9", "2026-12-10", "初稿：闭源商业 + Qt5 假设", "项目组"],
            ["v1.0", "2026-12-10", "更新：开源 Apache-2.0/CLA、Qt6.8、矢量、专利构建开关、v1.x 扩展", "项目组"],
            ["v1.1", "2026-12-10", "性能优先；专利/版权改由构建选项；历史版本不收回、新版本可加闭源功能", "项目组"],
            ["v1.2", "2026-12-15", "决定 GPLv3+CLA；README 历史版本承诺；暂不签名；M0 构建预设；仓库治理落地", "项目组"],
            ["v1.3", "2026-12-15", "M0 关闭；full 不随官方二进制；macOS/Linux CI 保留不执行；M1 功能基线编码", "项目组"],
            ["v1.4", "2026-12-15", "M2 Alpha：单张转换、SVG 尺寸、JPEG EXIF/ICC 往返", "项目组"],
            ["v1.5", "2026-12-15", "M3 Beta：批量/队列、CLI 批量、预设、JSON/CSV 报告", "项目组"],
            ["v1.6", "2026-12-16", "M4 RC：standard portable ZIP、Inno 安装器、无签名 SHA-256、文件关联脚本", "项目组"],
            ["v1.7", "2026-12-16", "M5：release notes、SBOM/notices、release check、最终包校验", "项目组"]]
    add_table(doc, rows)

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run("阅读说明")
    set_run_font(r, size=12, color=ACCENT, bold=True)
    for text in [
        "本报告是方案评审的合订本；详细论证、接口草图、完整测试用例见同目录 Markdown 文档包。",
        "需求编号 FR-*、非功能需求 NFR-*、测试用例 TC-*、风险 R-* 与文档包一致。",
        "许可证/专利部分为工程初筛，不构成法律意见；发布前需法务确认。",
        "性能/体积数字为估算或目标值，M0 必须用真实语料与目标机复核。",
    ]:
        add_bullet(doc, text)

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run("配套文件")
    set_run_font(r, size=12, color=ACCENT, bold=True)
    rows = [
        ["文件", "用途"],
        ["docs/01-需求分析说明书.md", "完整 SRS、功能/非功能需求、验收标准"],
        ["docs/02-概要设计说明书.md", "架构、模块、线程、codec、部署"],
        ["docs/03-详细设计说明书.md", "接口、状态机、错误码、CLI、UI 类树"],
        ["docs/04-技术选型与依赖评估.md", "Qt6、许可证、专利开关、打包、CI"],
        ["docs/06-测试计划与测试用例.md", "测试策略、环境、用例、发布门槛"],
        ["docs/09-格式支持矩阵.md / .csv", "光栅/矢量/专利风险/构建开关"],
        ["docs/12-开源治理与许可证策略.md", "GPLv3+CLA、历史版本承诺、构建选项"],
        ["docs/13-性能设计与基准计划.md", "性能预算、热路径、基准与回归"],
        ["deliverables/AmickPic-测试用例与追踪表.xlsx", "可执行用例、追踪、风险"],
    ]
    add_table(doc, rows)
    doc.add_page_break()


def add_toc(doc):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run("目录")
    set_run_font(r, size=18, color=DARK, bold=True)
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run("（页码由 Word 自动生成；本表为章节导航）")
    set_run_font(r, size=9, color=MUTED, italic=True)
    rows = [
        ["章节", "内容"],
        ["执行摘要", "结论、三个修正前提、关键数字、已关闭/待确认事项"],
        ["1 产品与范围", "定位、用户、做/不做、功能/非功能需求、验收"],
        ["2 技术方案", "架构、模块、流水线、线程、codec、元数据/色彩、部署"],
        ["3 技术选型与许可证", "Qt6、GPLv3/CLA、专利开关、打包、体积"],
        ["4 UI/UX", "主窗口、布局、流程、快捷键、无障碍"],
        ["5 测试与验收", "策略、环境、用例覆盖、性能/安全/兼容、门槛"],
        ["6 项目计划与风险", "阶段、里程碑、工作量、Top 风险、质量门禁"],
        ["7 竞品与定位", "竞品对比、差异化、SWOT"],
        ["8 格式支持矩阵", "Tier A/B、能力边界"],
        ["9 评审结论", "检查表、待确认问题、建议决议"],
        ["附录 A", "参考资料"],
    ]
    add_table(doc, rows)
    doc.add_page_break()


def build():
    doc = Document()
    setup_styles(doc)
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(2.2)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)
    section.header_distance = Cm(1.0)
    section.footer_distance = Cm(1.0)
    section.different_first_page_header_footer = True
    add_header(section)
    add_page_number_footer(section)

    add_cover(doc)
    add_control_page(doc)
    add_toc(doc)

    lines = SRC.read_text(encoding="utf-8").splitlines()
    i = 0
    number_counter = 0
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s:
            number_counter = 0
            i += 1
            continue
        if s.startswith("```"):
            i += 1
            code = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i])
                i += 1
            i += 1
            add_code(doc, code)
            continue
        m = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", s)
        if m:
            alt, rel = m.group(1), m.group(2)
            path = (SRC.parent / rel).resolve()
            if path.exists():
                add_image(doc, path, alt)
            i += 1
            continue
        if s.startswith("|"):
            rows, i = parse_table(lines, i)
            add_table(doc, rows)
            continue
        if s.startswith("### "):
            doc.add_heading(s[4:], level=3)
            i += 1
            continue
        if s.startswith("## "):
            doc.add_heading(s[3:], level=2)
            i += 1
            continue
        if s.startswith("# "):
            doc.add_heading(s[2:], level=1)
            i += 1
            continue
        if s.startswith("> "):
            p = doc.add_paragraph(style="Body Text")
            p.paragraph_format.left_indent = Cm(0.6)
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(4)
            add_inline(p, s[2:], 10, SUB)
            i += 1
            continue
        if s in ("---", "***"):
            add_hr(doc)
            i += 1
            continue
        if s.startswith("- [ ] "):
            add_bullet(doc, "☐ " + s[6:])
            i += 1
            continue
        if s.startswith("- ") or s.startswith("* "):
            add_bullet(doc, s[2:])
            i += 1
            continue
        if re.match(r"^\d+\.\s+", s):
            number_counter += 1
            add_number(doc, re.sub(r"^\d+\.\s+", "", s), number_counter)
            i += 1
            continue
        number_counter = 0
        add_body(doc, s)
        i += 1

    # Signature page
    doc.add_page_break()
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run("评审签字")
    set_run_font(r, size=18, color=DARK, bold=True)
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run("总体结论：☐ 通过　　☐ 有条件通过　　☐ 不通过")
    set_run_font(r, size=11, color=TEXT)
    rows = [
        ["角色", "姓名", "日期", "结论/意见"],
        ["产品负责人", "", "", ""],
        ["技术负责人", "", "", ""],
        ["测试负责人", "", "", ""],
        ["法务/合规", "", "", ""],
        ["项目负责人", "", "", ""],
    ]
    add_table(doc, rows)
    doc.add_paragraph()
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run("必须关闭的条件（Owner / Due）：")
    set_run_font(r, size=11, color=TEXT, bold=True)
    for idx in range(1, 4):
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.left_indent = Cm(0.4)
        r = p.add_run(f"{idx}. ____________________________________________________________")
        set_run_font(r, size=10, color=SUB)

    settings = doc.settings.element
    update = OxmlElement("w:updateFields")
    update.set(qn("w:val"), "true")
    settings.append(update)

    doc.core_properties.title = "Amick Pic 方案评估报告"
    doc.core_properties.subject = "跨平台图片查看与格式转换工具：需求、设计、测试与风险"
    doc.core_properties.author = "Amick Pic 项目组"
    doc.core_properties.comments = "v1.7；2026-12-16；M5：0.1.0 预发布包、SBOM/notices、发布检查"
    OUT.parent.mkdir(exist_ok=True)
    doc.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    build()

