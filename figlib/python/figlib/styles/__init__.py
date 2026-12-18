"""Per-journal panel implementations, ported from the figure code of real papers.

figlib/styles/<journal>/__init__.py exports functions named like the panels (forest, km, ...) with the
same signature, plus SOURCES = {"forest": "<path of the paper's figure code>", ...}. Calling
figlib.panels.forest(..., journal="jama") uses the JAMA version when one exists and the shared layout
otherwise. figlib.panels.style_source() lists which panels have a journal version and where it came from.
"""
from __future__ import annotations

import importlib

JOURNALS = ("nejm", "jama", "jns", "nature", "natneuro")


def module(journal: str):
    try:
        return importlib.import_module(f"{__name__}.{journal.lower()}")
    except ModuleNotFoundError as e:
        if e.name and e.name.endswith(journal.lower()):
            return None
        raise


def impl(panel: str, journal: str):
    m = module(journal)
    return getattr(m, panel, None) if m is not None else None


def source(panel: str, journal: str) -> str:
    m = module(journal)
    return (getattr(m, "SOURCES", {}) or {}).get(panel, "") if m is not None else ""
