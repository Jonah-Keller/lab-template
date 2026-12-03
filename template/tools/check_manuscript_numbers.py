#!/usr/bin/env python3
"""Flag numbers typed into the manuscript instead of cited from the stats manifest.

    python tools/check_manuscript_numbers.py            # all of manuscript/source/*.md
    python tools/check_manuscript_numbers.py FILE.md    # one file

Every statistic in the paper comes from results/stats_manifest.yaml through
`{{ stat("key") }}`. This lint finds the patterns that are almost
always statistics: percentages, P values, HR/OR/RR/CI expressions, "n = 123",
decimal numbers and counts with thousands separators, outside `{{ ... }}`,
HTML comments and code. It also checks that every cited key exists.

Allowed without a flag: years (1900-2099), small integers written as words or
in references/headings, numbers inside citations [1-3], and anything on a line
ending with `<!-- ok-number -->` (use sparingly: e.g. "version 4.3").
Exit 1 when anything is flagged (REGENERATE.sh reports it; the PostToolUse
hook shows it to Claude after a manuscript edit).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "manuscript" / "source"
MANIFEST = ROOT / "results" / "stats_manifest.yaml"

TOKEN = re.compile(r"\{\{.*?\}\}", re.S)
COMMENT = re.compile(r"<!--.*?-->", re.S)
CODE = re.compile(r"`[^`]*`")
CITE = re.compile(r"\[[\d,\s\-–]+\]|\[@[^\]]+\]")
STAT_CALL = re.compile(r"""\{\{\s*stat\(\s*["']([^"']+)["']\s*(?:,\s*["'][^"']*["']\s*)?\)\s*\}\}""")

PATTERNS = [
    ("percentage", re.compile(r"\b(?!95\s?%\s?(?:CI|confidence))\d+(?:\.\d+)?\s?%")),
    ("P value", re.compile(r"\b[Pp]\s?[<=>≤≥]\s?0?\.\d+")),
    ("ratio/CI", re.compile(r"\b(?:a?HR|OR|RR|IRR|CI|SMD)\b[^.;\n]{0,25}?\d+\.\d+")),
    ("n =", re.compile(r"\b[nN]\s?=\s?\d")),
    ("decimal", re.compile(r"(?<![\w.])\d+\.\d+(?![\w.])")),
    ("count with comma", re.compile(r"\b\d{1,3}(?:,\d{3})+\b")),
]


def scrub(text: str) -> str:
    """Blank out what may legitimately hold digits, keeping line numbers."""
    def blank(m):
        return re.sub(r"[^\n]", " ", m.group(0))
    for rx in (TOKEN, COMMENT, CODE, CITE):
        text = rx.sub(blank, text)
    return text


def manifest_keys() -> set[str] | None:
    if not MANIFEST.exists():
        return None
    import yaml
    data = yaml.safe_load(MANIFEST.read_text()) or {}
    return {k for k in data if not str(k).startswith("_")}


def check(path: Path, keys: set[str] | None) -> list[str]:
    raw = path.read_text()
    problems = []
    in_refs = False
    for i, (orig, line) in enumerate(zip(raw.splitlines(), scrub(raw).splitlines()), start=1):
        if re.match(r"^#+\s*(References|Bibliography)", orig, re.I):
            in_refs = True
        if in_refs or orig.rstrip().endswith("<!-- ok-number -->") or orig.lstrip().startswith("#"):
            continue
        for name, rx in PATTERNS:
            for m in rx.finditer(line):
                problems.append(f"{path.relative_to(ROOT)}:{i}: typed {name} '{m.group(0).strip()}' "
                                f"-> cite it: {{{{ stat(\"key\") }}}}")
                break
    if keys is not None:
        live = COMMENT.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), raw)  # guidance comments are not built
        for m in STAT_CALL.finditer(live):
            if m.group(1) not in keys:
                line = live[: m.start()].count("\n") + 1
                problems.append(f"{path.relative_to(ROOT)}:{line}: stat('{m.group(1)}') is not in "
                                f"results/stats_manifest.yaml (run the producer, or fix the key)")
    return problems


def main(argv: list[str]) -> int:
    files = [Path(a).resolve() for a in argv] or sorted(SRC.rglob("*.md"))
    files = [f for f in files if f.suffix == ".md" and f.exists()]
    keys = manifest_keys()
    problems = [p for f in files for p in check(f, keys)]
    for p in problems:
        print(p)
    print(f"check_manuscript_numbers: {len(files)} file(s), {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
