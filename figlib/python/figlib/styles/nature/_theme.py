"""Nature / Nature Medicine house constants and axis styling for the nature panels.

Ported 2026-12-03 from:
  ~/NeuroVERT/gbm-testosterone/analysis/figures/helpers/figure_style_nm.R (theme_nm: 7 pt Arial,
      0.35 axis lines, 2 pt ticks, no grid, bold 8 pt lower-case tags), palette.R (five hue families,
      white-to-hue ramps), fig2_style.R (theme_fig2_nm grey-92 grid for the raincloud)
  ~/ELab/UKB_Optho/analysis/helpers/ukb_theme.R (theme_ukb_nature: black text, axis text base - 1)
  ~/ELab/BioMe-APOE-Tau/analysis/lib/theme.R (structural greys, CI_ALPHA 0.18, LINE_LWD 0.7 mm,
      horizontal grey-93 grid)
  ~/KundishoraLab/brain-avm/avm-spatial-tx/scripts/utils/style/_theme.py (gotham contrast pair
      magenta #c51b8a / blue #2c7fb8, NA grey, annotation grey, tick 6 pt / label 7 pt)
Changed: hue families are named by colour only (the paper's gene/drug assignments are dropped);
sizes are fixed at the one Nature profile (7 pt body, 6 pt ticks) instead of each paper's own.

The constants below are the style itself. The ones marked [journals.yaml] belong in the `nature`
block of figlib/journals.yaml and should move there once that file is open for edits.
"""
from __future__ import annotations

import numpy as np
from matplotlib.colors import LinearSegmentedColormap, to_hex

# ---- type and lines (pt) -------------------------------------------------------------------
FONT = "Arial"              # [journals.yaml] font
BASE_PT = 7.0               # [journals.yaml] base_size: axis titles, legend, on-panel text
TICK_PT = 6.0               # [journals.yaml] tick_size (new key): theme_ukb_nature ax_size, gotham TICK_PT
TITLE_PT = 7.0              # [journals.yaml] title_size: bold, left
TAG_PT = 8.0                # [journals.yaml] tag_size: bold lower-case a, b, c


def gg(linewidth):
    """A ggplot2 linewidth in pt (linewidth x .pt x 0.75: R's lwd 1 is 1/96 inch)."""
    return linewidth * 72.27 / 25.4 * 0.75


AXIS_LW_PT = gg(0.35)       # [journals.yaml] line_width 0.75: theme_nm axis.line 0.35
TICK_LEN_PT = 2.0           # theme_nm axis.ticks.length
CI_ALPHA = 0.18             # [journals.yaml] ci_alpha (BioMe CI_ALPHA; one alpha everywhere)
KM_CI_ALPHA = 0.12          # km_panel.R conf.int.alpha (the KM's own, lighter band)
LINE_PT = gg(0.7)           # BioMe LINE_LWD 0.7: curves and fitted lines

# ---- structural greys (never encode a variable) --------------------------------------------
GREY_DARK = "#262626"       # theme_nm text / axis
GREY_MID = "#4D4D4D"        # theme_nm subtitle, risk-strip title
GREY_LIGHT = "#BDBDBD"
RULE = "#999999"            # null line under the data (BioMe RULE)
ANNOTATION = "#555555"      # leader lines, structural marks (gotham ANNOTATION_COLOR)
GRIDCOL = "#EDEDED"         # horizontal grid, behind the data (BioMe GRIDCOL)
GRID92 = "#EBEBEB"          # theme_fig2_nm major grid (grey92)
NS_GREY = "#CCCCCC"         # non-significant points (gotham nonsig)
NA_GREY = "#C8C8C8"         # [journals.yaml] palette.neutral (gotham NA_COLOR)
SEGMENT = "#B9B9B9"
THRESH = "#888888"          # dotted volcano thresholds (_scrna.py)
GREY25, GREY40, GREY45, GREY50, GREY75, GREY80 = "#404040", "#666666", "#737373", "#7F7F7F", "#BFBFBF", "#CCCCCC"
PINK_MID = "#F5B8D5"        # middle stop of gotham SEQ_MAGENTA         # dumbbell connector (BioMe panel_dumbbell)

# ---- colour ------------------------------------------------------------------------------
UP = "#C51B8A"              # [journals.yaml] palette.primary  (gotham AVM magenta, BioMe Female)
DOWN = "#2C7FB8"            # [journals.yaml] palette.secondary (gotham control blue)
ORANGE = "#E66101"          # [journals.yaml] palette.tertiary  (BioMe PuOr orange)
PURPLE = "#5E3C99"          # [journals.yaml] palette.quaternary (BioMe PuOr purple)
TEAL = "#1B7F79"            # [journals.yaml] palette.accent (gotham venous substate teal)
SLATE = "#4A6B8E"           # love-plot "after" point (gbm-testosterone FOREST_BLUE)
REF_AMBER = "#B8860B"       # love-plot threshold line (gbm-testosterone 05_efigures.R)
BOX_BORDER = "#595959"      # CONSORT box border (08_efig1_consort.R)
ARROW = "#404040"           # CONSORT arrows

# palette.R: five hue families, light -> dark
MAGENTA = ["#F3D0E1", "#E799C1", "#DA5BA2", "#AA457E", "#792F58", "#471833", "#1B0511"]
OLIVE = ["#FAF178", "#D2CA57", "#AAA345", "#878135", "#625E25", "#3D3A14", "#1B1A05"]
GREEN = ["#94F9BB", "#58D58E", "#45AA71", "#348557", "#235E3D", "#113722", "#04140A"]
INDIGO = ["#B9C0E2", "#8E99D0", "#6974C0", "#454CAA", "#292E6C", "#101234"]
GREY = ["#EDEFF0", "#E6E8F4", "#C2C9CC", "#9BA3A8", "#7B8285", "#595F61", "#383B3D", "#191B1C"]
FAMILY_CORE = [MAGENTA[3], OLIVE[2], GREEN[2], INDIGO[3], GREY[4]]   # categorical: core of each family
CATEGORICAL = [UP, DOWN, ORANGE, PURPLE, TEAL]                      # omics / general panels
DIVERGING = [DOWN, "#F5F5F5", UP]   # gotham DIV_CONDITION: blue -> neutral -> magenta


def ramp(family=MAGENTA, n=100):
    """White -> family ramp (palette.R ramp_*: values near 0 render white)."""
    cm = LinearSegmentedColormap.from_list("nat_ramp", ["#FFFFFF", *family])
    return [to_hex(cm(i / (n - 1))) for i in range(n)]


def km_palette(k, family=MAGENTA):
    """km_panel.R km_palette: K groups at evenly spaced positions 20..90 of the ramp, light = first."""
    r = ramp(family, 100)
    return [r[int(round(i)) - 1] for i in np.linspace(20, 90, k)]


def group_colors(levels, palette=None, base=None):
    """{level: colour}: `palette` (list or dict) wins, else `base` (default the family cores)."""
    if isinstance(palette, dict):
        fallback = iter(base or FAMILY_CORE)
        return {lv: palette.get(lv) or next(fallback) for lv in levels}
    seq = list(palette) if palette is not None else list(base or FAMILY_CORE)
    return {lv: seq[i % len(seq)] for i, lv in enumerate(levels)}


def style(ax, xlab=None, ylab=None, title=None, grid=None, title_loc="left"):
    """theme_nm on one axes: open L axes in dark grey, 6 pt ticks, 7 pt titles, no grid
    (grid='y' = BioMe horizontal grey-93 grid; grid='both' = theme_fig2_nm grey-92 grid)."""
    for side, sp in ax.spines.items():
        sp.set_visible(side in ("left", "bottom"))
        sp.set_linewidth(AXIS_LW_PT)
        sp.set_color(GREY_DARK)
    ax.tick_params(labelsize=TICK_PT, width=AXIS_LW_PT, length=TICK_LEN_PT, color=GREY_DARK,
                   labelcolor="black", pad=1.5)
    ax.grid(False)
    if grid in ("y", "both"):
        ax.yaxis.grid(True, color=GRIDCOL if grid == "y" else GRID92, lw=0.4, zorder=0)
    if grid == "both":
        ax.xaxis.grid(True, color=GRID92, lw=0.4, zorder=0)
    ax.set_axisbelow(True)
    if xlab is not None:
        ax.set_xlabel(xlab, fontsize=BASE_PT, color="black", labelpad=2)
    if ylab is not None:
        ax.set_ylabel(ylab, fontsize=BASE_PT, color="black", labelpad=2)
    if title:
        ax.set_title(title, fontsize=TITLE_PT, fontweight="bold", loc=title_loc, pad=3)
    return ax


def legend(ax, handles=None, labels=None, **kw):
    kw.setdefault("frameon", False)
    kw.setdefault("fontsize", TICK_PT)
    kw.setdefault("handlelength", 1.2)
    kw.setdefault("handletextpad", 0.4)
    kw.setdefault("borderaxespad", 0.2)
    if handles is None:
        return ax.legend(**kw)
    return ax.legend(handles, labels, **kw)


def top_legend(ax, handles, labels, ncol=None):
    """BioMe legend.position = 'top', justification left, horizontal."""
    return legend(ax, handles, labels, loc="lower left", bbox_to_anchor=(0, 1.0),
                  ncol=ncol or len(labels), columnspacing=0.9)
