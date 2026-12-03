"""JNS house theme: the lab's neurosurgery-journal look in matplotlib.

Ported from ~/NeuroVERT/MMD/code/config/*_style.R (the theme function and PALETTE), 2026-12-03.
Changes: ggplot theme_classic + light grey major grid re-expressed as matplotlib axes styling;
type sizes keep the source's offsets from the base size but scale from the journal's base size
(8 pt) instead of the source's 10-11 pt; ggplot linewidths are converted to points and scaled
by the same ratio (8/11). ROC_PALETTE borrows the ASCEND JNS paper's colours
(~/NeuroVERT/causal_ml/scripts/helpers/shared_theme.R).

The constants below are the style. Colours and sizes that belong to the journal rather than to
one panel are candidates for the `jns` block of figlib/journals.yaml (see the port report).
"""
from __future__ import annotations

from matplotlib.transforms import ScaledTranslation

from ..._profile import resolve, style_axes
from ...layout import figure

# ---- palette (MMD PALETTE: dark -> gold -> blue -> magenta) ----------------------------------
PALETTE = ["#1A1A1A", "#E6A817", "#56B4E9", "#CC0066"]
DARK, GOLD, BLUE, MAGENTA = PALETTE
ACCENT_NEUTRAL = "#555555"   # residual / reference accents
REF_GREY = "#7F7F7F"         # ggplot grey50: dashed reference lines
ZERO_GREY = "#999999"        # grey60: solid zero line (love plot)
THRESH_GREY = "#666666"      # grey40: dashed threshold line (love plot)
CONNECT_GREY = "#CCCCCC"     # grey80: connectors (love plot, paired points)
AXIS_GREY = "#4D4D4D"        # grey30: mirror-histogram baseline, jittered points
RUG_GREY = "#999999"         # grey60: spline rug
GRID_GREY = "#EDEDED"        # grey93: major grid
TEXT_GREY = "#333333"        # grey20: heatmap cell values on light tiles
# ASCEND (prediction-model paper) series colours: ROC curves, calibration points and LOESS
ROC_PALETTE = ["#0072B2", "#D55E00", "#2CA02C", "#7B3294", "#7F7F7F"]
CAL_POINT, CAL_SMOOTH = "#0072B2", "#D55E00"

# ---- type: source offsets from base 11 (title -1, axis title -1.5, axis text -2), as ratios --
TEXT_RATIO = dict(title=10 / 11, axis_title=9.5 / 11, axis_text=9 / 11, legend=9 / 11,
                  annot=9 / 11)

# ---- line widths (pt) and marker sizes (pt), source ggplot values x 2.13 pt x 8/11 ----------
LW = dict(ref=0.6, errorbar=0.9, zero=0.45, threshold=0.6, connector=0.45, curve=1.4,
          smooth=1.25, box=0.6, violin=0.45, km=1.55, roc=2.0, diagonal=0.75, calib=1.5,
          grid=0.4, tile=0.45, bar_edge=0.3)
MS = dict(diamond=6.0, love=4.5, scatter=3.2, jitter=2.0, mean=3.8)
ALPHA = dict(ribbon=0.18, scatter=0.5, box=0.7, jitter=0.3, violin=0.7, bar=0.85,
             inner_box=0.8, cal_point=0.8)


def size(prof, key):
    return round(prof["base_size"] * TEXT_RATIO[key], 1)


def colors(n, palette=None):
    pal = list(palette) if palette is not None else PALETTE
    return [pal[i % len(pal)] for i in range(n)]


def setup(ax, journal, height_mm=70, layout="single"):
    prof = resolve(journal)
    if ax is None:
        _, ax = figure(layout=layout, height_mm=height_mm, nrows=1, ncols=1, journal=prof)
    return ax, prof


def style(ax, prof, xlab=None, ylab=None, title=None, grid="both"):
    """theme_classic + grey93 major grid (grid = 'both', 'x', 'y' or None), plain title."""
    style_axes(ax, prof, xlab=xlab, ylab=ylab)
    ax.tick_params(labelsize=size(prof, "axis_text"))
    ax.xaxis.label.set_size(size(prof, "axis_title"))
    ax.yaxis.label.set_size(size(prof, "axis_title"))
    if grid:
        ax.set_axisbelow(True)
        if grid in ("both", "x"):
            ax.grid(True, axis="x", which="major", color=GRID_GREY, lw=LW["grid"])
        if grid in ("both", "y"):
            ax.grid(True, axis="y", which="major", color=GRID_GREY, lw=LW["grid"])
    if title:
        ax.set_title(title, fontsize=size(prof, "title"), fontweight="normal", loc="left")
    return ax


def legend(ax, prof, handles=None, labels=None, where="bottom", ncol=None, **kw):
    """Legend as in the source: bottom (love, KM) or top (PS mirror), no title, no frame."""
    kw.setdefault("frameon", False)
    kw.setdefault("fontsize", size(prof, "legend"))
    kw.setdefault("handlelength", 1.4)
    if where in ("bottom", "top"):
        n = len(labels) if labels is not None else len(ax.get_legend_handles_labels()[1])
        kw.setdefault("ncol", ncol or max(n, 1))
        kw.setdefault("loc", "upper center" if where == "bottom" else "lower center")
        # bottom: just under the x-axis title (offset in points, so it holds at any height)
        drop = -(prof["base_size"] * 2.9) / 72 if where == "bottom" else 0.0
        kw.setdefault("bbox_to_anchor", (0.5, 0.0 if where == "bottom" else 1.0))
        kw.setdefault("bbox_transform", ax.transAxes + ScaledTranslation(
            0, drop, ax.figure.dpi_scale_trans))
        kw.setdefault("borderaxespad", 0.2)
    else:
        kw.setdefault("loc", where)
    if handles is None:
        return ax.legend(**kw)
    return ax.legend(handles, labels, **kw)
