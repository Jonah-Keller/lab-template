"""NEJM theme constants and the bridge from a figlib Axes to the vendored kit's Panel/Region.

Ported from ~/KundishoraLab/figure-templates/nejm_plots/style.py (COLORS, MRS_COLORS) and
assembly.py (Theme.nejm, Composite._margins, Composite.render panel titles), with the layout
choices of ~/KundishoraLab/brain-avm/genotype-phenotype/analysis/geno_pheno/composers/fig1_nejm.py,
fig2_nejm.py (Theme.nejm(top=0.26), KM key in the top-right corner on a white ground) and
~/NeuroVERT/Catheter_to_Vessel_Ratio/analysis_v3/figures_nejm/make_figures.py, 2026-12-03.
Changed: the constants are written out here (they move to the nejm block of journals.yaml later);
the kit's panels draw onto an Axes figlib hands in, instead of only inside a kit Composite.
"""
from __future__ import annotations

from dataclasses import replace

import matplotlib as mpl
import numpy as np
from matplotlib.colors import LinearSegmentedColormap, to_hex

from ..._profile import MM, resolve
from ...layout import figure
from ._kit.assembly import Panel, Region, Theme

# ---- palette (nejm_plots/style.py COLORS; working copy 2026-11-25) --------------------------
COLORS = {
    "orange": "#EE9F2F",      # KM arm 1 (treatment)
    "blue": "#5D84C6",        # KM arm 2 (control)
    "dark_blue": "#2D6C9C",   # point-range series 1
    "green": "#4C9A6A",       # third series colour
    "light_blue": "#6FA8D3",  # point-range series 2
    "red": "#D9654B",         # trajectory line 1
    "red_band": "#F1B39F",
    "teal": "#2F6A89",        # trajectory line 2
    "teal_band": "#9EBFD3",
    "frame": "#8C8C8C",       # composite rules, 50% guide
    "shade": "#EFEFEF",       # forest stripes
    "bracket": "#8A8A8A",
}
INK = "#333333"               # plot_correlation's default point/line colour
CONSORT_EDGE = "#4D4D4D"      # ConsortStyle.edge
# Modified Rankin Scale 0..6, light to dark slate blue (style.py MRS_COLORS)
MRS_COLORS = ["#E3EBEF", "#C4D3DC", "#B5C8D4", "#A4BAC8", "#7C9BAF", "#446B83", "#234A5E"]

# series order per panel family, as the kit's makers default them
KM_ORDER = ("orange", "blue", "teal", "red", "green", "dark_blue")
GROUP_ORDER = ("teal", "orange", "red", "blue", "green", "dark_blue")   # groups_panel
POINT_ORDER = ("dark_blue", "light_blue", "orange", "teal", "red")       # point_range_panel
TRAJ_ORDER = (("red", "red_band"), ("teal", "teal_band"))                # trajectory pairs

# ---- sizes (assembly.Theme.nejm; top=0.26 as both papers' composites) -------------------------
THEME = dict(font_size=8, label_size=8, small_size=7.5, title_size=8.6, panel_label_size=9.2,
             panel_label_case="upper", frames=True, left=0.62, top=0.26, bottom=0.42,
             gutter=0.14, outer=0.06, axes_lw=0.9, line_lw=1.4)
NEJM_WIDTH_IN = 7.1           # assembly.WIDTHS["nejm"]: the composite width both papers use

# ---- paper layout choices ---------------------------------------------------------------------
KM_ARM = dict(censor_marker="|", censor_size=5, censor_mew=0.8, ci_alpha=0.2)   # fig1 _arms
KM_KEY = dict(frameon=True, facecolor="white", edgecolor="none", framealpha=1.0, fancybox=False,
              borderpad=0.15, handlelength=0.9, handletextpad=0.4, labelspacing=0.15,
              borderaxespad=0.2)                                               # fig_style.key_in_corner
KM_MEDIAN = dict(guide_lw=0.6, drop_lw=0.8, dash=(0, (2, 2)))                  # fig1 panel_d drop lines
FOREST_W = dict(label_w=1.45, n_w=0.5, est_w=1.05)                             # fig2 panel_forest
FOREST_ROW_IN = 0.165                                                          # Catheter: in per row
GROTTA = dict(label_w=1.15, row_in=0.45)                                       # Catheter S4 (0.9 in, 2 rows)
VIOLIN = dict(point_scale=2.4, point_alpha=0.6, bottom=0.62)                   # fig1 panel_c
BOXDOT = dict(box_width=0.5, point_size=5, point_alpha=0.55, label_weight="normal")  # Catheter Fig 1A
SCATTER = dict(s=5, alpha=0.5, lw=1.3, band_alpha=0.25)                        # Catheter Fig 1B
AXES_H_IN = dict(km=1.05, violin=1.15, boxdot=1.6, scatter_fit=1.6, estimates=1.3,
                 trajectory=1.25, volcano=1.6)                                 # composite row heights


def theme(**kw) -> Theme:
    """The kit's NEJM Theme with the papers' constants."""
    return Theme.nejm(**{**THEME, **kw})


def color(name):
    return COLORS[name]


def series_colors(palette, levels, order=GROUP_ORDER):
    """Colour per level: `palette` (list or {level: colour}) wins, else the kit's order."""
    levels = list(levels)
    base = [COLORS[k] for k in order]
    if isinstance(palette, dict):
        out = {lv: palette.get(lv) for lv in levels}
        it = iter(base)
        return {lv: c or next(it) for lv, c in out.items()}
    seq = list(palette) if palette is not None else base
    return {lv: seq[i % len(seq)] for i, lv in enumerate(levels)}


def ordinal_colors(k):
    """MRS_COLORS for 7 categories; otherwise the same light-to-dark ramp resampled to k."""
    if k == len(MRS_COLORS):
        return list(MRS_COLORS)
    ramp = LinearSegmentedColormap.from_list("mrs", MRS_COLORS)
    return [to_hex(ramp(i / max(k - 1, 1))) for i in range(k)]


def margins(panel: Panel, t: Theme) -> dict:
    """assembly.Composite._margins, verbatim in effect."""
    pm = panel.margins(t) if callable(panel.margins) else (panel.margins or {})
    m = {k: max(getattr(t, k), pm.get(k, 0.0)) for k in ("left", "right", "top", "bottom")}
    if panel.title:
        m["top"] = max(m["top"], t.top + t.title_height)
    for k in ("left", "right", "top", "bottom"):
        if pm.get(k + "!") is not None:
            m[k] = pm[k + "!"]
    return m


def _box_of(ax):
    W, H = ax.figure.get_size_inches()
    p = ax.get_position()
    return (p.x0 * W, (1 - p.y1) * H, p.width * W, p.height * H)


def render(panel: Panel, ax=None, *, journal=None, layout="single", axes_h=1.2):
    """Draw a kit Panel onto `ax` (or a new figlib figure) and return the main Axes.

    With no `ax`, or an `ax` alone on its figure, the axes box is placed with the kit's margins
    (as a kit Composite would); the figure height follows `axes_h` (or the diagram's measure)
    when figlib made the figure. An `ax` among other axes keeps its position.
    """
    prof = resolve(journal)
    t = theme()
    m = margins(panel, t)
    made = ax is None
    if made:
        h_in = axes_h + m["top"] + m["bottom"] + 2 * t.outer
        _, ax = figure(layout=layout, height_mm=h_in / MM, nrows=1, ncols=1, journal=prof)
    fig = ax.figure
    alone = len([a for a in fig.axes if a.get_label() != "<colorbar>"]) == 1
    if alone:
        fig.set_layout_engine("none")
        W, H = fig.get_size_inches()
        if made and panel.measure is not None:
            H = panel.measure(t, W - m["left"] - m["right"] - 2 * t.outer) \
                + m["top"] + m["bottom"] + 2 * t.outer
            fig.set_size_inches(W, H)
        x0, y0 = t.outer + m["left"], t.outer + m["top"]
        w, h = W - x0 - t.outer - m["right"], H - y0 - t.outer - m["bottom"]
        ax.set_position([x0 / W, 1 - (y0 + h) / H, w / W, h / H])
    elif fig.get_layout_engine() is not None:
        fig.get_layout_engine().execute(fig)

    box = _box_of(ax)
    cell = (box[0] - m["left"], box[1] - m["top"], box[2] + m["left"] + m["right"],
            box[3] + m["top"] + m["bottom"])
    region = Region(fig, t, cell, box)
    region._ax = ax
    with mpl.rc_context():
        t.apply()
        font = mpl.rcParams["font.sans-serif"][0]
        ax.tick_params(labelsize=t.font_size, width=t.axes_lw, length=t.tick_len, pad=2.0,
                       labelfontfamily=font)
        for sp in ax.spines.values():
            sp.set_linewidth(t.axes_lw)
        ax.set_facecolor("none")
        panel.draw(region)
        if panel.title:      # Composite.render: semibold title at the cell's top-left
            ax.text(region.axes_fraction_x(0.02), 1 + (m["top"] - 0.035) / box[3], panel.title,
                    transform=ax.transAxes, fontsize=t.title_size, fontweight="semibold",
                    ha="left", va="top", clip_on=False)
    ax._figlib_nejm = {"region": region, "data": region.data, "theme": t}
    return ax


def titled(panel: Panel, title):
    return replace(panel, title=title or None, label=False)
