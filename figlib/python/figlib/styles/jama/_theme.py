"""JAMA house style: the palette and sizes of the lab's JAMA papers, and shared drawing helpers.

Ported from ~/NeuroVERT/glp1-sah-v10/analysis/jama/jama_templates.py (JAMA dict, FONT_STACK,
_text_width_in, _wrap, _jama_n, _nice_step, _fmt_tick), 2026-12-03.
Changes: colours are module constants (to move into the `jama` block of figlib/journals.yaml as
`house:`; a `house:` mapping in the profile overrides them already); the font comes from the
journal profile instead of the paper's Myriad Pro stack; text sizes are the profile base size
with the paper's relative offsets (the paper drew at 8.4-9.5 pt on a 7-inch canvas).
"""
from __future__ import annotations

import numpy as np
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import text_to_path

from ..._profile import _font, colors

# ---- palette (glp1 jama_templates.JAMA, trinetx figure_helpers.R, NfL forest/RCS, CTE-BU letter)
HOUSE = dict(
    slate="#3D4D59",        # first-named arm, forest markers, after-matching dots
    orange="#D9963A",       # comparator arm
    blue="#3BA9E1",         # KM zoom-inset accent
    red="#E2232A",          # table top rule (tables only; kept for completeness)
    grid="#DCDCDC",         # KM horizontal gridlines
    box_fill="#E8EDF3",     # CONSORT boxes
    box_edge="#8E9BA8",
    connector="#9AA3AC",    # CONSORT arrows and lines
    ci="#8A8A8A",           # forest CI lines
    rowline="#D5D5D5",      # forest row rules
    rule="#222222",         # forest header rule
    null="#555555",         # forest null line
    legend_edge="#333333",  # KM boxed legend
    threshold="#B8860B",    # Love plot 0.1 line
    before="#666666",       # Love plot before-matching circle edge
    segment="#CCCCCC",      # Love plot before-after connector
    ygrid="#EEEEEE",        # Love plot row grid
    fit="#262626",          # research-letter pooled fit line (matplotlib "0.15")
    spline="#2B4C7E",       # NfL RCS curve, band and rug
    spline_null="#8C8C8C",  # NfL RCS null line (R grey55)
)

# ---- sizes (points unless noted; the paper's own constants) -------------------------------
SIZES = dict(
    km_lw=1.8, km_band_alpha=0.13, km_grid_lw=0.8, km_tick_len=3.5, km_legend_handle_lw=3.0,
    km_risk_row=1.9,          # risk-table row spacing, x base font size
    axis_lw=0.8,
    forest_ms=5.2, forest_ci_lw=1.0, forest_null_lw=0.9, forest_rule_lw=0.9, forest_row_lw=0.7,
    forest_major_tick=7.0, forest_minor_tick=4.0,
    consort_lw=0.9, consort_pad_in=0.09, consort_gap_in=0.17, consort_line=1.38,
    love_s=14, love_lw=0.8, love_seg_lw=0.7, love_grid_lw=0.5,
    density_lw=1.0, density_alpha=0.35,
    scatter_alpha=0.75, fit_band_alpha=0.18, group_band_alpha=0.14,
    spline_lw=1.9, spline_band_alpha=0.12, spline_null_lw=1.0, spline_rug_alpha=0.06,
    spline_rug_s=1.5,
)


def house(prof) -> dict:
    """HOUSE colours, overridden by a `house:` mapping in the jama profile when present."""
    return {**HOUSE, **(prof.get("house") or {})}


def arm_colors(prof, palette, levels):
    """{level: colour}: slate and orange for the first two arms (the papers' assignment), then the
    profile palette; a `palette` argument (list or dict) wins."""
    if palette is not None:
        return colors(prof, palette, levels)
    h = house(prof)
    seq = [h["slate"], h["orange"]] + [c for c in colors(prof) if c not in (h["slate"], h["orange"])]
    return {lv: seq[i % len(seq)] for i, lv in enumerate(levels)}


def style_open(ax, prof, fs=None, tick_len=3.5):
    """The papers' axes: top/right spines off, outward ticks 3.5 pt, 0.8 pt lines, black text."""
    fs = fs or prof["base_size"]
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_linewidth(SIZES["axis_lw"])
    ax.tick_params(direction="out", length=tick_len, width=SIZES["axis_lw"], labelsize=fs)
    ax.grid(False)
    ax.xaxis.label.set_size(fs)
    ax.yaxis.label.set_size(fs)
    return ax


def font_props(prof, size, weight="normal"):
    return FontProperties(family=[_font(prof), "DejaVu Sans"], weight=weight, size=size)


def text_width_in(prof, s, size, weight="normal"):
    if not s:
        return 0.0
    w, _, _ = text_to_path.get_text_width_height_descent(s, font_props(prof, size, weight),
                                                         ismath=False)
    return w / 72.0


def wrap(prof, s, width_in, size, weight="normal"):
    out = []
    for para in str(s).split("\n"):
        line = ""
        for w in para.split(" "):
            trial = (line + " " + w).strip()
            if line and text_width_in(prof, trial, size, weight) > width_in:
                out.append(line)
                line = w
            else:
                line = trial
        out.append(line)
    return out


def jama_n(x, sep=" "):
    """JAMA figure numbers: plain up to 4 digits, thin-space thousands from 5 digits."""
    v = int(round(float(x)))
    return str(v) if abs(v) < 10000 else f"{v:,}".replace(",", sep)


def nice_step(raw):
    if raw <= 0:
        return 1.0
    mag = 10 ** np.floor(np.log10(raw))
    for m in (1, 2, 2.5, 5, 10):
        if raw <= m * mag:
            return m * mag
    return 10 * mag


def fmt_tick(v):
    return f"{float(v):g}"


def log_ticks(lo, hi):
    """Forest ticks on a log axis: the papers' 0.5/0.7/1/1.5/2 ladder, widened to the data."""
    ladder = [0.1, 0.2, 0.25, 0.5, 0.7, 1, 1.5, 2, 3, 4, 5, 10, 20]
    t = [v for v in ladder if lo <= v <= hi]
    if len(t) > 6:
        t = [v for v in t if v in (0.1, 0.25, 0.5, 1, 2, 4, 10, 20)]
    return t or [1]
