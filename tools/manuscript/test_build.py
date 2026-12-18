#!/usr/bin/env python3
"""End-to-end test of the manuscript builder on the example project, for every journal.

    python tools/manuscript/test_build.py        # or: python -m pytest tools/manuscript/test_build.py

Each journal: copy example_project to a temp folder, --init that journal's templates, build, then open
the four .docx files and check the journal-specific number style, labels, references, embedded
figures and page setup. Also checks the two ways a build must fail: a missing manifest key, and
unfilled placeholders under --final.
"""
from __future__ import annotations

import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from docx import Document

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_manuscript as bm  # noqa: E402

EXAMPLE = HERE / "example_project"
EXPECT = {   # journal: (P value as printed, supplementary-figure label, estimate+CI as printed)
    "nejm": ("P=0.003", "Figure S1", "0.66 to 0.92"),
    "jama": ("P = .003", "eFigure 1", "0.66-0.92"),
    "jns": ("p = 0.003", "Figure S1", "0.66–0.92"),
    "nature": ("P = 0.003", "Extended Data Fig. 1", "0.66–0.92"),
    "natneuro": ("P = 0.003", "Extended Data Fig. 1", "0.66–0.92"),
}
DOCS = ("main_text", "main_materials", "supplementary", "cover_letter")


def _text(path: Path) -> str:
    d = Document(str(path))
    parts = [p.text for p in d.paragraphs]
    parts += [c.text for t in d.tables for r in t.rows for c in r.cells]
    return "\n".join(parts).replace("\xa0", " ")  # pandoc puts a no-break space after "Dr."


def _has_image(path: Path) -> bool:
    with zipfile.ZipFile(path) as z:
        return any(n.startswith("word/media/") for n in z.namelist())


def _line_numbers(path: Path) -> bool:
    with zipfile.ZipFile(path) as z:
        return b"lnNumType" in z.read("word/document.xml")


def _project(tmp: Path) -> Path:
    p = tmp / "project"
    shutil.copytree(EXAMPLE, p)
    return p


def build_one(journal: str, tmp: Path) -> dict:
    p = _project(tmp)
    res = bm.main(["--project", str(p), "--journal", journal, "--init"])
    sub = p / "manuscript" / "submission"
    for d in DOCS:
        assert (sub / f"{d}.docx").exists(), f"{journal}: {d}.docx not written"
    pv, slabel, est = EXPECT[journal]
    main = _text(sub / "main_text.docx")
    assert "12,345" in main, f"{journal}: manifest integer not filled"
    assert pv in main, f"{journal}: P value not in journal style ({pv!r})"
    assert est in main, f"{journal}: estimate+CI not in journal style ({est!r})"
    assert slabel in main, f"{journal}: supplementary label {slabel!r} missing"
    assert "{{ stat" not in main and "[MISSING" not in main, f"{journal}: unresolved token"
    assert "J Ex Med" in main or "Journal of Example Medicine" in main, f"{journal}: bibliography missing"
    assert _line_numbers(sub / "main_text.docx"), f"{journal}: main text lacks line numbers"
    assert not _line_numbers(sub / "cover_letter.docx"), f"{journal}: cover letter has line numbers"
    assert _has_image(sub / "supplementary.docx"), f"{journal}: supplementary figure not embedded"
    if journal != "jns":   # JNS figures are uploaded as separate files
        assert _has_image(sub / "main_materials.docx"), f"{journal}: main figure not embedded"
    letter = _text(sub / "cover_letter.docx")
    assert "Dear Dr. Editor" in letter and "Sincerely" in letter, f"{journal}: cover letter shape"
    assert (sub / "supplementary_tables").is_dir(), f"{journal}: supplementary_tables/ missing"
    assert res["counts"]["abstract"] > 0 and res["counts"]["references"] == 2, f"{journal}: counts {res['counts']}"
    return res


def test_all_journals():
    with tempfile.TemporaryDirectory() as tmp:
        for j in EXPECT:
            jt = Path(tmp) / j
            jt.mkdir()
            build_one(j, jt)


def test_missing_key_fails_loudly():
    with tempfile.TemporaryDirectory() as tmp:
        p = _project(Path(tmp))
        bm.main(["--project", str(p), "--journal", "nejm", "--init"])
        src = p / "manuscript" / "source" / "main_text.md"
        src.write_text(src.read_text() + '\n\nAn extra {{ stat("no_such_key") }} and {{ fig("no_such_fig") }}.\n')
        try:
            bm.main(["--project", str(p)])
        except SystemExit as e:
            msg = str(e)
            assert "no_such_key" in msg and "no_such_fig" in msg, msg
        else:
            raise AssertionError("build passed with a missing manifest key")


def test_final_refuses_placeholders():
    with tempfile.TemporaryDirectory() as tmp:
        p = _project(Path(tmp))
        try:
            bm.main(["--project", str(p), "--journal", "jama", "--init", "--final"])
        except SystemExit as e:
            assert "placeholders" in str(e), str(e)
        else:
            raise AssertionError("--final passed with {{PLACEHOLDERS}} left in the templates")


if __name__ == "__main__":
    failed = 0
    for name, fn in [(k, v) for k, v in globals().items() if k.startswith("test_")]:
        try:
            fn()
            print(f"PASS {name}")
        except (AssertionError, SystemExit, Exception) as e:  # noqa: BLE001
            failed += 1
            print(f"FAIL {name}: {e}")
    print("all passed" if not failed else f"{failed} failed")
    sys.exit(1 if failed else 0)
