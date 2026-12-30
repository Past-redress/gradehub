#!/usr/bin/env python3
"""Reusable helpers for building the course-design report from the school template."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable, Sequence

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


WEST_FONT = "Times New Roman"
BODY_EAST_FONT = "宋体"
HEADING_EAST_FONT = "黑体"
CODE_FONT = "Consolas"
BLACK = RGBColor(0, 0, 0)
INLINE_CODE_COLOR = RGBColor(0x1F, 0x4E, 0x9A)


def _set_east_asia(element, font_name: str) -> None:
    rpr = element.get_or_add_rPr()
    rfonts = rpr.get_or_add_rFonts()
    rfonts.set(qn("w:eastAsia"), font_name)


def _style_fonts(style, east: str, western: str, size: float, bold: bool = False) -> None:
    style.font.name = western
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = BLACK
    _set_east_asia(style.element, east)


def _run_fonts(run, east: str, western: str, size: float, bold: bool | None = None) -> None:
    run.font.name = western
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    _set_east_asia(run._element, east)


def _shade_paragraph(paragraph, fill: str) -> None:
    ppr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    ppr.append(shd)


def _shade_cell(cell, fill: str) -> None:
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcpr.append(shd)


def _set_cant_split(row) -> None:
    trpr = row._tr.get_or_add_trPr()
    node = OxmlElement("w:cantSplit")
    trpr.append(node)


def _mark_header_row(row) -> None:
    trpr = row._tr.get_or_add_trPr()
    node = OxmlElement("w:tblHeader")
    node.set(qn("w:val"), "true")
    trpr.append(node)


def _set_cell_width(cell, width_cm: float) -> None:
    cell.width = Cm(width_cm)
    tcpr = cell._tc.get_or_add_tcPr()
    tcw = tcpr.find(qn("w:tcW"))
    if tcw is None:
        tcw = OxmlElement("w:tcW")
        tcpr.append(tcw)
    tcw.set(qn("w:w"), str(int(Cm(width_cm).emu / 635)))
    tcw.set(qn("w:type"), "dxa")


RICH_TOKEN = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`)")


class ReportBuilder:
    """Works on a copy of the provided template; the original is never saved over."""

    def __init__(self, template: str | Path):
        self.doc = Document(str(template))
        self._remove_old_toc_and_placeholders()
        self._fill_cover_title()
        self._create_styles()

    # ------------------------------------------------------------------ setup
    def _fill_cover_title(self) -> None:
        table = self.doc.tables[0]
        cell = table.cell(1, 1)
        cell.text = "大学成绩管理系统"
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in paragraph.runs:
            _run_fonts(run, BODY_EAST_FONT, WEST_FONT, 16)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    def _remove_old_toc_and_placeholders(self) -> None:
        body = self.doc.element.body
        children = list(body)
        if len(children) < 60:
            raise RuntimeError("模板结构与预期不一致，未找到正文内容区")
        # The template has a fixed 138-element body: p10 is 目录 title, p50 the
        # section-break paragraph, and p137 the final section properties.
        toc_title = children[10]
        if "目" not in "".join(toc_title.itertext()):
            raise RuntimeError("模板结构与预期不一致，未找到目录标题")
        self.toc_title = toc_title
        self.section_break = children[50]
        # Remove the old contents rows but keep the page-break paragraph.
        for element in children[11:50]:
            body.remove(element)
        # Remove all body placeholders after the section-break paragraph while
        # keeping the final w:sectPr (the section-2 page setup/footer).
        children_after = list(body)
        break_index = children_after.index(self.section_break)
        for element in list(children_after[break_index + 1 :]):
            if element.tag == qn("w:sectPr"):
                continue
            body.remove(element)

    def _create_styles(self) -> None:
        styles = self.doc.styles

        def paragraph_style(
            name: str,
            *,
            east: str,
            western: str,
            size: float,
            bold: bool = False,
            align=WD_ALIGN_PARAGRAPH.JUSTIFY,
            first_line: float = 24,
            line: float = 20,
            before: float = 0,
            after: float = 0,
            keep_next: bool = False,
            left: float = 0,
            right: float = 0,
        ):
            style = styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
            style.base_style = styles["Normal"]
            _style_fonts(style, east, western, size, bold=bold)
            fmt = style.paragraph_format
            fmt.alignment = align
            fmt.first_line_indent = Pt(first_line) if first_line else None
            fmt.left_indent = Pt(left) if left else None
            fmt.right_indent = Pt(right) if right else None
            fmt.line_spacing = Pt(line)
            fmt.space_before = Pt(before)
            fmt.space_after = Pt(after)
            fmt.keep_with_next = keep_next
            fmt.widow_control = True
            style.quick_style = True
            return style

        paragraph_style("ReportBody", east=BODY_EAST_FONT, western=WEST_FONT, size=12)
        paragraph_style(
            "ReportBullet",
            east=BODY_EAST_FONT,
            western=WEST_FONT,
            size=12,
            first_line=0,
            left=24,
        )
        paragraph_style(
            "ReportH1",
            east=HEADING_EAST_FONT,
            western=WEST_FONT,
            size=14,
            bold=True,
            align=WD_ALIGN_PARAGRAPH.LEFT,
            first_line=0,
            line=22,
            before=10,
            after=8,
            keep_next=True,
        )
        paragraph_style(
            "ReportH2",
            east=HEADING_EAST_FONT,
            western=WEST_FONT,
            size=12,
            bold=True,
            align=WD_ALIGN_PARAGRAPH.LEFT,
            first_line=0,
            line=20,
            before=10,
            after=4,
            keep_next=True,
        )
        paragraph_style(
            "ReportH3",
            east=HEADING_EAST_FONT,
            western=WEST_FONT,
            size=11,
            bold=True,
            align=WD_ALIGN_PARAGRAPH.LEFT,
            first_line=0,
            line=18,
            before=7,
            after=3,
            keep_next=True,
        )
        paragraph_style(
            "ReportTOC",
            east=HEADING_EAST_FONT,
            western=WEST_FONT,
            size=12,
            first_line=0,
            line=20,
            before=0,
            after=0,
            align=WD_ALIGN_PARAGRAPH.LEFT,
        )
        paragraph_style(
            "ReportCaption",
            east=BODY_EAST_FONT,
            western=WEST_FONT,
            size=10.5,
            first_line=0,
            line=15,
            before=3,
            after=6,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            keep_next=False,
        )
        paragraph_style(
            "ReportTableCaption",
            east=BODY_EAST_FONT,
            western=WEST_FONT,
            size=10.5,
            first_line=0,
            line=15,
            before=8,
            after=3,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            keep_next=True,
        )
        image_style = paragraph_style(
            "ReportImage",
            east=BODY_EAST_FONT,
            western=WEST_FONT,
            size=10.5,
            first_line=0,
            line=15,
            before=4,
            after=0,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            keep_next=True,
        )
        # An exact 15 pt line height clips inline pictures; let image lines size
        # themselves to the picture.
        image_style.paragraph_format.line_spacing = 1.0
        code_style = paragraph_style(
            "ReportCode",
            east=BODY_EAST_FONT,
            western=CODE_FONT,
            size=8.5,
            first_line=0,
            line=11,
            before=0,
            after=0,
            align=WD_ALIGN_PARAGRAPH.LEFT,
            left=8,
            right=4,
        )
        code_style.element.get_or_add_pPr()
        # Keep code lines together where possible without forcing huge blocks.
        code_style.paragraph_format.widow_control = False

    # -------------------------------------------------------------------- TOC
    def add_toc(self, entries: Sequence[tuple[str, int], ...], page_map: dict[str, str | int]) -> None:
        section = self.doc.sections[0]
        usable_width = section.page_width - section.left_margin - section.right_margin
        for title, level in entries:
            paragraph = self.doc.add_paragraph(style="ReportTOC")
            paragraph.paragraph_format.left_indent = Pt(0 if level == 1 else (18 if level == 2 else 36))
            paragraph.paragraph_format.tab_stops.add_tab_stop(usable_width, WD_TAB_ALIGNMENT.RIGHT)
            paragraph.add_run(title)
            paragraph.add_run("\t")
            page = page_map.get(title, "1") if page_map else "1"
            paragraph.add_run(str(page))
            self.section_break.addprevious(paragraph._p)

    # ---------------------------------------------------------------- headings
    def h1(self, text: str, *, new_page: bool = True) -> None:
        paragraph = self.doc.add_paragraph(style="ReportH1", text=text)
        if new_page:
            paragraph.paragraph_format.page_break_before = True

    def h2(self, text: str) -> None:
        self.doc.add_paragraph(style="ReportH2", text=text)

    def h3(self, text: str) -> None:
        self.doc.add_paragraph(style="ReportH3", text=text)

    # ------------------------------------------------------------------- text
    def _add_rich_text(self, paragraph, text: str, size: float = 12, bold: bool = False) -> None:
        for part in RICH_TOKEN.split(text):
            if not part:
                continue
            if part.startswith("**") and part.endswith("**") and len(part) > 4:
                run = paragraph.add_run(part[2:-2])
                _run_fonts(run, BODY_EAST_FONT, WEST_FONT, size, bold=True)
            elif part.startswith("`") and part.endswith("`") and len(part) > 2:
                run = paragraph.add_run(part[1:-1])
                _run_fonts(run, BODY_EAST_FONT, CODE_FONT, size - 1.5, bold=bold)
                run.font.color.rgb = INLINE_CODE_COLOR
            else:
                run = paragraph.add_run(part)
                _run_fonts(run, BODY_EAST_FONT, WEST_FONT, size, bold=bold)

    def p(self, text: str = "") -> None:
        paragraph = self.doc.add_paragraph(style="ReportBody")
        self._add_rich_text(paragraph, text)

    def bullet(self, text: str, *, level: int = 0) -> None:
        paragraph = self.doc.add_paragraph(style="ReportBullet")
        paragraph.paragraph_format.left_indent = Pt(24 + 24 * level)
        mark = paragraph.add_run("• ")
        _run_fonts(mark, BODY_EAST_FONT, WEST_FONT, 12)
        self._add_rich_text(paragraph, text)

    def new_page(self) -> None:
        paragraph = self.doc.add_paragraph(style="ReportBody")
        paragraph.paragraph_format.first_line_indent = None
        paragraph.add_run().add_break(WD_BREAK.PAGE)

    def caption(self, text: str) -> None:
        self.doc.add_paragraph(style="ReportCaption", text=text)

    def table_caption(self, text: str) -> None:
        self.doc.add_paragraph(style="ReportTableCaption", text=text)

    # ----------------------------------------------------------------- images
    def image(self, path: str | Path, width_cm: float, caption: str) -> None:
        paragraph = self.doc.add_paragraph(style="ReportImage")
        run = paragraph.add_run()
        run.add_picture(str(path), width=Cm(width_cm))
        self.caption(caption)

    # ------------------------------------------------------------------ tables
    def table(
        self,
        *,
        caption: str,
        headers: Sequence[str],
        rows: Iterable[Sequence[str]],
        widths: Sequence[float],
        font_size: float = 9.0,
        aligns: Sequence[str] | None = None,
    ) -> None:
        self.table_caption(caption)
        rows = list(rows)
        table = self.doc.add_table(rows=1 + len(rows), cols=len(headers))
        table.style = None
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        tbl_pr = table._tbl.tblPr
        tbl_pr.append(OxmlElement("w:tblLayout"))
        tbl_pr[-1].set(qn("w:type"), "fixed")
        borders = OxmlElement("w:tblBorders")
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            item = OxmlElement(f"w:{edge}")
            item.set(qn("w:val"), "single")
            item.set(qn("w:sz"), "4")
            item.set(qn("w:space"), "0")
            item.set(qn("w:color"), "BFBFBF")
            borders.append(item)
        tbl_pr.append(borders)
        aligns = list(aligns or ["left"] * len(headers))

        def fill_cell(cell, value: str, *, bold: bool, align: str, header: bool) -> None:
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            paragraph = cell.paragraphs[0]
            paragraph.alignment = {
                "left": WD_ALIGN_PARAGRAPH.LEFT,
                "center": WD_ALIGN_PARAGRAPH.CENTER,
                "right": WD_ALIGN_PARAGRAPH.RIGHT,
            }.get(align, WD_ALIGN_PARAGRAPH.LEFT)
            fmt = paragraph.paragraph_format
            fmt.first_line_indent = None
            fmt.space_before = Pt(0)
            fmt.space_after = Pt(0)
            fmt.line_spacing = 1.0
            run = paragraph.add_run(value)
            _run_fonts(run, BODY_EAST_FONT, WEST_FONT, font_size, bold=bold)
            if header:
                _shade_cell(cell, "E8EEF8")

        header_row = table.rows[0]
        _mark_header_row(header_row)
        _set_cant_split(header_row)
        for col, text in enumerate(headers):
            cell = header_row.cells[col]
            fill_cell(cell, text, bold=True, align="center", header=True)
            _set_cell_width(cell, widths[col])
        for row_index, values in enumerate(rows, start=1):
            row = table.rows[row_index]
            _set_cant_split(row)
            for col, value in enumerate(values):
                cell = row.cells[col]
                fill_cell(cell, str(value), bold=False, align=aligns[col], header=False)
                _set_cell_width(cell, widths[col])
                if row_index % 2 == 0:
                    _shade_cell(cell, "F7F9FC")

    # -------------------------------------------------------------------- code
    def code(self, text: str, *, font_size: float = 8.5) -> None:
        for line in text.strip("\n").splitlines():
            paragraph = self.doc.add_paragraph(style="ReportCode")
            _shade_paragraph(paragraph, "F4F6F9")
            paragraph.paragraph_format.keep_with_next = False
            run = paragraph.add_run(line if line else " ")
            _run_fonts(run, BODY_EAST_FONT, CODE_FONT, font_size)

    # -------------------------------------------------------------------- save
    def save(self, path: str | Path) -> None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.doc.save(str(path))
