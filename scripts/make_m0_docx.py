# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Amick Pic contributors
# -*- coding: utf-8 -*-
"""Build the M0 validation report DOCX from docs/15-M0技术验证报告.md."""
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_docx as md

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs" / "15-M0技术验证报告.md"
OUT = ROOT / "deliverables" / "AmickPic-M0技术验证报告.docx"


def build():
    doc = Document()
    md.setup_styles(doc)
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
    md.add_header(section, "Amick Pic M0 技术验证报告", "v1.3")
    md.add_page_number_footer(section)

    # Cover
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(150)
    p.paragraph_format.space_after = Pt(12)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("M0 技术验证报告")
    md.set_run_font(r, size=30, color=md.DARK, bold=True)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Amick Pic · 跨平台图片查看与格式转换工具")
    md.set_run_font(r, size=13, color=md.SUB)
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(30)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("执行环境：Windows 10 · Qt 6.8.3 / MSVC 2022")
    md.set_run_font(r, size=11, color=md.TEXT)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("2026-12-15 · 内部评审 · v1.3")
    md.set_run_font(r, size=10, color=md.MUTED)
    doc.add_page_break()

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
            md.add_code(doc, code)
            continue
        if s.startswith("|"):
            rows, i = md.parse_table(lines, i)
            md.add_table(doc, rows)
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
            md.add_inline(p, s[2:], 10, md.SUB)
            i += 1
            continue
        if s in ("---", "***"):
            md.add_hr(doc)
            i += 1
            continue
        if s.startswith("- [ ] "):
            md.add_bullet(doc, "☐ " + s[6:])
            i += 1
            continue
        if s.startswith("- ") or s.startswith("* "):
            md.add_bullet(doc, s[2:])
            i += 1
            continue
        if re.match(r"^\d+\.\s+", s):
            number_counter += 1
            md.add_number(doc, re.sub(r"^\d+\.\s+", "", s), number_counter)
            i += 1
            continue
        number_counter = 0
        md.add_body(doc, s)
        i += 1

    # 结论签字页（不再强制换页，避免内容刚好满页时产生空白页）
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run("验证结论")
    md.set_run_font(r, size=18, color=md.DARK, bold=True)
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run("总体结论：☐ 通过　　☐ 部分通过　　☐ 不通过")
    md.set_run_font(r, size=11, color=md.TEXT)
    md.add_table(doc, [
        ["角色", "姓名", "日期", "结论/意见"],
        ["技术负责人", "", "", ""],
        ["测试负责人", "", "", ""],
        ["产品负责人", "", "", ""],
        ["项目负责人", "", "", ""],
    ])
    doc.add_paragraph()
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run("进入 M1 前必须关闭：")
    md.set_run_font(r, size=11, color=md.TEXT, bold=True)
    for idx, text in enumerate([
        "Qt 6.8.3 三平台 CI 实际跑通（Windows 已通过）",
        "参考硬件性能/GUI 启动/取消延迟/8h soak",
        "黄金图/130 用例自动化、团队与维护者确认",
        "full 官方分发与 HEVC 专利益务确认",
    ], 1):
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.left_indent = Cm(0.4)
        r = p.add_run(f"{idx}. {text}")
        md.set_run_font(r, size=10, color=md.SUB)

    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    settings = doc.settings.element
    update = OxmlElement("w:updateFields")
    update.set(qn("w:val"), "true")
    settings.append(update)

    doc.core_properties.title = "Amick Pic M0 技术验证报告"
    doc.core_properties.subject = "M0 技术验证执行结果"
    doc.core_properties.author = "Amick Pic 项目组"
    doc.core_properties.comments = "v1.3；2026-12-15；M0 关闭 + M1 功能基线编码"
    OUT.parent.mkdir(exist_ok=True)
    doc.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    build()

