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


def cmap(prof, diverging=True):
    """A colormap built from the profile palette (secondary -> white -> primary)."""
    hi = pal(prof, "primary")
    if diverging:
        return LinearSegmentedColormap.from_list(
            f"{prof['name']}_div", [pal(prof, "secondary"), (1, 1, 1), hi])
    return LinearSegmentedColormap.from_list(f"{prof['name']}_seq", [(1, 1, 1), hi])


def finish(ax, prof, xlab=None, ylab=None, title=None, **kw):
    return style_axes(ax, prof, xlab=xlab, ylab=ylab, title=title, **kw)
