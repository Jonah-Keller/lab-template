"""NEJM-only extras: broken y axis and the 'Difference at ...' bracket.

Adapted from ~/KundishoraLab/figure-templates/nejm_plots/style.py (add_y_break, auto_y_break)
and nejm_plots/estimates.py (add_difference_bracket) (2026-12-03). Colours and sizes come from
the active profile (or `journal=`).

    from figlib.nejm import add_y_break, add_difference_bracket
    ax.set_ylim(0, 100); add_y_break(ax, 0, 80)       # 0 // 80 85 90 95 100
"""
from __future__ import annotations

import numpy as np
from matplotlib.path import Path
from matplotlib.ticker import MaxNLocator
from matplotlib.transforms import ScaledTranslation, blended_transform_factory

from ._profile import resolve

_SLASH = Path([(-1, -0.75), (1, 0.05), (-1, -0.05), (1, 0.75)],
              [Path.MOVETO, Path.LINETO, Path.MOVETO, Path.LINETO])
_GAP = Path([(0, -1), (0, 1)], [Path.MOVETO, Path.LINETO])


def add_y_break(ax, lo, hi, gap_frac=0.10, mark=True, mark_size=8, upper_scale=1.0,
                journal=None):
    """Collapse (lo, hi) on the y axis and draw a '//' on the spine. Set ylim first.
    upper_scale < 1 compresses the segment above the break."""
    prof = resolve(journal)
    y0, y1 = ax.get_ylim()
    k = upper_scale
    gap = gap_frac * ((y1 - hi) * k + (lo - y0)) / (1 - gap_frac)

    def fwd(y):
        y = np.asarray(y, float)
        return np.where(y <= lo, y, np.where(y >= hi, lo + gap + (y - hi) * k,
                                             lo + (y - lo) / (hi - lo) * gap))

    def inv(z):
        z = np.asarray(z, float)
        return np.where(z <= lo, z, np.where(z >= lo + gap, hi + (z - lo - gap) / k,
                                             lo + (z - lo) / gap * (hi - lo)))

    ax.set_yscale("function", functions=(fwd, inv))
    ax.set_ylim(y0, y1)
    if mark:
        mid = lo + 0.5 * (hi - lo)
        tr = blended_transform_factory(ax.transAxes, ax.transData)
        ax.plot([0], [mid], transform=tr, marker=_GAP, ms=mark_size * 0.55, mew=4, color="white",
                clip_on=False, zorder=6)
        ax.plot([0], [mid], transform=tr, marker=_SLASH, ms=mark_size, mew=prof["line_width"],
                color="black", clip_on=False, zorder=7)
    return fwd, inv


def auto_y_break(ax, values, nbins=5, pad_top=0.03, gap_frac=0.14, mark_size=8, journal=None):
    """Nice y ticks covering `values`; if they sit far above 0, show a 0 // break so the axis
    still starts at zero (NEJM convention). Returns the ticks."""
    v = np.asarray(values, float)
    v = v[np.isfinite(v)]
    lo, hi = np.percentile(v, [0.5, 99.5])
    ticks = MaxNLocator(nbins=nbins, steps=[1, 2, 2.5, 5, 10]).tick_values(lo, hi)
    step = ticks[1] - ticks[0]
    ticks = ticks[ticks <= hi + step]
    first = ticks[ticks <= lo].max() if (ticks <= lo).any() else ticks[0] - step
    ticks = ticks[ticks >= first]
    top = max(ticks[-1], hi * (1 + pad_top))
    if first > 0 and first > 1.5 * step:
        ax.set_ylim(0, top)
        add_y_break(ax, 0, first, gap_frac=gap_frac, mark_size=mark_size, journal=journal)
        ticks = np.r_[0, ticks]
    else:
        if first > 0:
            ticks = np.r_[np.arange(0, first, step), ticks]
        ax.set_ylim(min(0, first), top)
    ax.set_yticks(ticks)
    return ticks


def add_difference_bracket(ax, x0, x1, text, y=0.08, tick=3.5, pad=3, journal=None):
    """Horizontal bracket over [x0, x1] (data units) at height y (axes fraction), label above,
    e.g. 'Difference at 12 mo, 4.1 points (95% CI, 1.2 to 7.0)' built with figlib.fmt_est_ci."""
    prof = resolve(journal)
    color, lw = prof["palette"]["neutral"], prof["line_width"] * 1.5
    tr = blended_transform_factory(ax.transData, ax.transAxes)
    ax.plot([x0, x1], [y, y], transform=tr, color=color, lw=lw, clip_on=False, zorder=4)
    ax.plot([x0, x1], [y, y], transform=tr, ls="none", marker="|", ms=tick * 2, mew=lw,
            color=color, clip_on=False, zorder=4)
    up = tr + ScaledTranslation(0, (tick + pad) / 72, ax.figure.dpi_scale_trans)
    return ax.text((x0 + x1) / 2, y, text, transform=up, ha="center", va="bottom",
                   fontsize=prof["base_size"])


__all__ = ["add_y_break", "auto_y_break", "add_difference_bracket"]
