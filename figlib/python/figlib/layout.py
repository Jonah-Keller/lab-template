"""Figures on a millimetre grid, panel tags and the one save function.

Adapted from ~/KundishoraLab/pten-organoid/analysis/lib/nam.py (slot, mm_axes, save) and
~/KundishoraLab/brain-avm/avm-spatial-tx/scripts/utils/style/_theme.py (fig_mm: constrained
layout so ticks, tables and legends fit inside the declared box) (2026-12-03).
"""
from __future__ import annotations

import string
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.transforms import ScaledTranslation

from ._profile import MM, mpl, rc_params, resolve


def _width_mm(prof, layout) -> float:
    if isinstance(layout, (int, float)):
        return float(layout)
    if layout not in prof["widths_mm"]:
        raise ValueError(f"layout must be one of {list(prof['widths_mm'])} or a width in mm")
    return float(prof["widths_mm"][layout])


def figure(layout="double", height_mm=120, nrows=1, ncols=None, journal=None,
           width_ratios=None, height_ratios=None, pad_mm=1.0):
    """A figure exactly one journal column ('single'), two ('double') or `layout` mm wide.

    Returns (fig, axes): one Axes when the grid is 1 x 1, otherwise a flat array of Axes in
    reading order (axes[0], axes[1], ...). ncols defaults to 1 for single, 2 for double.
    """
    prof = resolve(journal)
    width = _width_mm(prof, layout)
    if height_mm > prof["max_height_mm"]:
        warnings.warn(f"height {height_mm} mm exceeds {prof['name']} maximum "
                      f"{prof['max_height_mm']} mm")
    if ncols is None:
        ncols = 1 if layout == "single" else 2
    with mpl.rc_context(rc_params(prof)):
        fig, axes = plt.subplots(nrows, ncols, figsize=(width * MM, height_mm * MM),
                                 layout="constrained", squeeze=False,
                                 gridspec_kw={"width_ratios": width_ratios,
                                              "height_ratios": height_ratios})
    fig.get_layout_engine().set(w_pad=pad_mm * MM, h_pad=pad_mm * MM, wspace=0.04, hspace=0.04)
    fig._figlib_journal = prof["name"]
    axes = axes.ravel()
    return fig, (axes[0] if axes.size == 1 else axes)


def tag_panels(fig, axes, journal=None, labels=None, start=0):
    """Bold panel letters (A, B, C or a, b, c from the profile) at each panel's top-left,
    aligned to the left edge of everything the panel draws (tick labels, tables)."""
    prof = resolve(journal or getattr(fig, "_figlib_journal", None))
    axes = list(np.atleast_1d(axes))
    if labels is None:
        letters = string.ascii_uppercase if prof["tag_case"] == "upper" else string.ascii_lowercase
        labels = letters[start:start + len(axes)]
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    out = []
    for ax, lab in zip(axes, labels):
        tb = ax.get_tightbbox(renderer)
        ab = ax.get_window_extent(renderer)
        x_frac = (tb.x0 - ab.x0) / ab.width if ab.width else 0
        y_frac = (tb.y1 - ab.y0) / ab.height if ab.height else 1
        y_frac = max(y_frac, 1.0)
        tr = ax.transAxes + ScaledTranslation(0, 2 / 72, fig.dpi_scale_trans)
        out.append(ax.text(x_frac, y_frac, lab, transform=tr, ha="left", va="bottom",
                           fontsize=prof["tag_size"], fontweight="bold", clip_on=False))
    return out


def save(fig, path, journal=None, formats=None, dpi=None, close=False):
    """Write `path`.<fmt> for each format in the profile's save_formats (pdf + png at 600 dpi).

    The only place figures hit disk. PDFs embed TrueType fonts (pdf.fonttype 42).
    Returns the list of written paths.
    """
    prof = resolve(journal or getattr(fig, "_figlib_journal", None))
    path = Path(path)
    if path.suffix.lower() in (".pdf", ".png", ".svg", ".tiff", ".tif", ".eps"):
        formats = formats or [path.suffix[1:]]
        path = path.with_suffix("")
    formats = formats or prof.get("save_formats", ["pdf", "png"])
    path.parent.mkdir(parents=True, exist_ok=True)
    written = []
    with mpl.rc_context({"pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none"}):
        for ext in formats:
            out = path.with_suffix(f".{ext}")
            fig.savefig(out, dpi=dpi or prof.get("dpi", 600), facecolor="white")
            written.append(out)
    if close:
        plt.close(fig)
    return written
