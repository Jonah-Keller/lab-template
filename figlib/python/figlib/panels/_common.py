"""Shared plumbing for panels: profile resolution, a default axes, sizes in points."""
from __future__ import annotations

import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, to_rgb

from .._profile import colors, pal, resolve, style_axes, legend  # noqa: F401 (re-export)
from ..layout import figure


def setup(ax, journal, height_mm=70, layout="single"):
    """(ax, profile). Without `ax`, a single-column figure is made for the panel."""
    prof = resolve(journal)
    if ax is None:
        _, ax = figure(layout=layout, height_mm=height_mm, nrows=1, ncols=1, journal=prof)
    return ax, prof


def levels(series: pd.Series):
    """Group levels in order of first appearance (categoricals keep their order)."""
    if isinstance(series.dtype, pd.CategoricalDtype):
        return [c for c in series.cat.categories if c in set(series)]
    return list(pd.unique(series.dropna()))


def marker_area(prof, scale=1.0):
    """scatter `s` (pt^2) from the profile's point_size (a diameter in pt)."""
    return (prof["point_size"] * 2.2 * scale) ** 2


def lw(prof, scale=1.0):
    return prof["line_width"] * scale


def jitter(n, width, seed=42):
    return np.random.default_rng(seed).uniform(-width, width, n)


def tint(color, f):
    """Blend a colour toward white by fraction f (0 = colour, 1 = white)."""
    r, g, b = to_rgb(color)
    return (r + (1 - r) * f, g + (1 - g) * f, b + (1 - b) * f)


def shade(color, f):
    """Blend a colour toward black by fraction f."""
    return tuple(c * (1 - f) for c in to_rgb(color))


def cat_colors(prof, lvls, palette=None):
    """level -> colour for any number of levels: the five profile colours, then lighter, then
    darker versions of them (FIGURE_API.md section 3)."""
    if palette is not None:
        return colors(prof, palette, lvls)
    base = colors(prof)
    seq = base + [tint(c, 0.45) for c in base] + [shade(c, 0.4) for c in base]
    return {lv: seq[i % len(seq)] for i, lv in enumerate(lvls)}


def sizes(values, smax, vmax=None):
    """Marker areas proportional to `values` (0 to smax points^2)."""
    v = np.nan_to_num(np.asarray(values, float))
    vmax = float(np.max(v)) if vmax is None else vmax
    return smax * np.clip(v, 0, None) / (vmax or 1)


def dot(prof, f):
    """Marker area for a dot whose diameter is `f` times the text size."""
    return (f * prof["base_size"]) ** 2


def point_cmap(prof, signed, palette=None):
    """Colours for points on white paper: the low end is a visible tint, not white."""
    if palette is not None:
        return palette
    if signed:
        return cmap(prof)
    hi = pal(prof, "primary")
    return LinearSegmentedColormap.from_list(f"{prof['name']}_pts", [tint(hi, 0.75), hi])


def size_breaks(values, n=3):
    from matplotlib.ticker import MaxNLocator
    top = float(np.nanmax(np.asarray(values, float)))
    b = [t for t in MaxNLocator(n).tick_values(0, top) if 0 < t <= top]
    return b or [top]


def size_legend(ax, prof, values, smax, title=""):
    """Horizontal size key above the axes."""
    b = size_breaks(values)
    top = float(np.nanmax(np.asarray(values, float)))
    h = [ax.scatter([], [], s=smax * t / top, color=pal(prof, "neutral"), lw=0) for t in b]
    leg = legend(ax, prof, h, [f"{t:g}" for t in b], loc="lower left", bbox_to_anchor=(0, 1.0),
                 ncol=len(b), title=title or None, columnspacing=1.0, handletextpad=0.3,
                 borderaxespad=0.2)
    leg.get_title().set_fontsize(prof["base_size"])
    leg._legend_box.align = "left"
    return leg


def colorbar(ax, prof, mappable, title=""):
    cb = ax.figure.colorbar(mappable, ax=ax, fraction=0.05, shrink=0.5, aspect=12, pad=0.02)
    cb.outline.set_linewidth(lw(prof))
    cb.ax.tick_params(labelsize=prof["base_size"], width=lw(prof), length=2)
    if title:
        cb.set_label(title, fontsize=prof["base_size"])
    ax._figlib_colorbar = cb
    return cb


def masked(n, min_cell):
    """(printed text, drawn value) for a count, hiding 1..min_cell-1."""
    if min_cell and 0 < n < min_cell:
        return f"<{min_cell}", min_cell
    return f"{int(n):,}", n


def blank(ax):
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)


def cmap(prof, diverging=True):
    """A colormap built from the profile palette (secondary -> white -> primary)."""
    hi = pal(prof, "primary")
    if diverging:
        return LinearSegmentedColormap.from_list(
            f"{prof['name']}_div", [pal(prof, "secondary"), (1, 1, 1), hi])
    return LinearSegmentedColormap.from_list(f"{prof['name']}_seq", [(1, 1, 1), hi])


def finish(ax, prof, xlab=None, ylab=None, title=None, **kw):
    return style_axes(ax, prof, xlab=xlab, ylab=ylab, title=title, **kw)
