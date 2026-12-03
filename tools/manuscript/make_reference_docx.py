#!/usr/bin/env python3
"""make_reference_docx.py: write journals/<j>/reference.docx, the pandoc style template, from journal.yaml.

    python tools/manuscript/make_reference_docx.py            # every journal
    python tools/manuscript/make_reference_docx.py nejm jama  # some

Starts from pandoc's own default reference.docx (so every style pandoc uses exists) and sets, from the
journal.yaml `docx:` block: body font and size on every paragraph and character style, black headings at
body size, double spacing on the text styles, margins. The builder still re-applies spacing, margins,
line and page numbers to each built file (docx_post.py), so this file only needs to be right about fonts
and headings. Idea from brain-avm genotype-phenotype analysis/render/builders/build_reference_docx.R
and trinetx-cohort-template manuscript/templates/build_reference_docx.R; rewritten in Python.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

import yaml
from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

HERE = Path(__file__).resolve().parent
JOURNALS = HERE.parent.parent / "journals"


def build(jdir: Path) -> Path:
    cfg = yaml.safe_load((jdir / "journal.yaml").read_text())["docx"]
    font, size, spacing = cfg["font"], cfg["size_pt"], cfg["line_spacing"]
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / "default.docx"
        subprocess.run(["pandoc", "-o", str(base), "--print-default-data-file", "reference.docx"], check=True)
        doc = Document(str(base))  # loaded fully into memory before the folder goes
    for st in doc.styles:
        if st.type not in (WD_STYLE_TYPE.PARAGRAPH, WD_STYLE_TYPE.CHARACTER):
            continue
        st.font.name = font
        rpr = st.element.get_or_add_rPr()
        rf = rpr.find(qn("w:rFonts"))
        if rf is not None:  # drop theme-font links so the named font wins
            for attr in list(rf.attrib):
                if "Theme" in attr:
                    del rf.attrib[attr]
            for slot in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
                rf.set(qn(slot), font)
        if st.type == WD_STYLE_TYPE.PARAGRAPH:
            st.font.size = Pt(size)
            st.font.color.rgb = RGBColor(0, 0, 0)
            if st.name.startswith("Heading") or st.name in ("Title", "Subtitle"):
                st.font.bold = True
                st.font.italic = False
                st.paragraph_format.space_before = Pt(12)
                st.paragraph_format.space_after = Pt(0)
            if st.name in ("Normal", "Body Text", "First Paragraph", "Compact", "Bibliography",
                           "Block Text", "Image Caption", "Table Caption", "Abstract"):
                st.paragraph_format.line_spacing = spacing
                st.paragraph_format.space_after = Pt(0)
    for sec in doc.sections:
        from docx.shared import Inches
        sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Inches(cfg["margins_in"])
    out = jdir / "reference.docx"
    doc.save(str(out))
    return out


def main(argv):
    names = argv or sorted(p.parent.name for p in JOURNALS.glob("*/journal.yaml"))
    for n in names:
        print("wrote", build(JOURNALS / n).relative_to(JOURNALS.parent))


if __name__ == "__main__":
    main(sys.argv[1:])
