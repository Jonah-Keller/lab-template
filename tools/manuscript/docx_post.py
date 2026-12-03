"""docx_post.py: page setup applied to every .docx the manuscript builder writes.

Provenance (copied, not imported, so a generated project needs no labkit install):
  set_margins, enable_line_numbers, add_page_numbers, set_body_font
      <- ~/labkit/python/labkit/docx_journal.py (labkit commit 950dfa3, 2026-10-14, sha256 7c97fb69b6),
         itself consolidated from KundishoraLab/hht/hht_plasma_proteomics/analysis/helpers/docx_formatter.py.
         Changes: enable_line_numbers skips a section that already has numbering; font size and
         margins are arguments; set_body_font also sets the East-Asian font slot so Word honours it.
  highlight_placeholders
      <- labkit docx_journal._highlight_ref_placeholders, generalised from "[REF]" to any marker.
New here: set_line_spacing (NEJM requires every paragraph double-spaced, table cells included;
  the rule and its enforcement come from brain-avm genotype-phenotype analysis/submission/NEJM_STYLE.md).

If labkit's copy changes, re-copy rather than editing both.
"""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt


def set_margins(doc, inches: float = 1.0) -> None:
    for section in doc.sections:
        section.top_margin = section.bottom_margin = Inches(inches)
        section.left_margin = section.right_margin = Inches(inches)


def enable_line_numbers(doc) -> None:
    """Continuous line numbers in every section (sectPr/lnNumType)."""
    for section in doc.sections:
        sectPr = section._sectPr
        if sectPr.find(qn("w:lnNumType")) is not None:
            continue
        ln = OxmlElement("w:lnNumType")
        ln.set(qn("w:countBy"), "1")
        ln.set(qn("w:restart"), "continuous")
        ln.set(qn("w:start"), "1")
        ln.set(qn("w:distance"), "360")  # about 0.25 inch from the text
        # schema order: lnNumType sits before pgNumType/cols/docGrid; insert early to stay valid
        anchor = None
        for tag in ("w:pgNumType", "w:cols", "w:formProt", "w:vAlign", "w:noEndnote",
                    "w:titlePg", "w:textDirection", "w:bidi", "w:rtlGutter", "w:docGrid"):
            anchor = sectPr.find(qn(tag))
            if anchor is not None:
                break
        if anchor is not None:
            anchor.addprevious(ln)
        else:
            sectPr.append(ln)


def add_page_numbers(doc, font: str = "Arial", size_pt: float = 10) -> None:
    """Centred PAGE field in the footer of each section."""
    for section in doc.sections:
        footer = section.footer
        para = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
        para.clear()
        para.alignment = 1  # centre
        run = para.add_run()
        run.font.name = font
        run.font.size = Pt(size_pt)
        for kind, text in (("begin", None), (None, "PAGE"), ("separate", None), ("end", None)):
            if text:
                el = OxmlElement("w:instrText")
                el.text = text
            else:
                el = OxmlElement("w:fldChar")
                el.set(qn("w:fldCharType"), kind)
            run._r.append(el)


def _all_paragraphs(doc):
    yield from doc.paragraphs
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                yield from cell.paragraphs


def set_body_font(doc, font: str = "Arial", size_pt: float = 12) -> None:
    """Normal style and every run without an explicit font take the journal font."""
    style = doc.styles["Normal"]
    style.font.name = font
    style.font.size = Pt(size_pt)
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for slot in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(slot), font)
    for para in _all_paragraphs(doc):
        for run in para.runs:
            if run.font.name is None:
                run.font.name = font


def set_line_spacing(doc, spacing: float) -> None:
    """Every paragraph, table cells included, at the given line spacing (2.0 = double)."""
    for para in _all_paragraphs(doc):
        para.paragraph_format.line_spacing = spacing


def highlight_placeholders(doc, marker: str = "{{") -> int:
    """Yellow-highlight every run containing `marker`; returns the number of runs marked."""
    n = 0
    for para in _all_paragraphs(doc):
        for run in para.runs:
            if marker in run.text:
                run.font.highlight_color = WD_COLOR_INDEX.YELLOW
                n += 1
    return n


def postprocess(path: Path, *, font: str, size_pt: float, line_spacing: float, margins_in: float,
                line_numbers: bool, page_numbers: bool) -> int:
    """Apply the journal page setup to one built .docx in place; returns placeholder runs marked."""
    doc = Document(str(path))
    set_margins(doc, margins_in)
    set_body_font(doc, font, size_pt)
    set_line_spacing(doc, line_spacing)
    if line_numbers:
        enable_line_numbers(doc)
    if page_numbers:
        add_page_numbers(doc, font=font)
    n = highlight_placeholders(doc)
    doc.save(str(path))
    return n
