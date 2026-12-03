"""Point estimates (dot-whisker), dumbbell and bar-with-CI panels.

estimates adapted from ~/KundishoraLab/figure-templates/nejm_plots/estimates.py
(plot_point_range); dumbbell written new (figkit R has fk_dumbbell);
bar_ci from nejm_plots/timecourse.py (plot_bar_points) (2026-12-03).
"""
from __future__ import annotations

import numpy as np

from ._common import colors, finish, legend, levels, lw, marker_area, pal, setup


def _dodge(k, n, width=0.6):
    return 0.0 if n == 1 else (k - (n - 1) / 2) * width / n


def estimates(data, label="label", estimate="estimate", lower="lower", upper="upper", group=None, ref=None, log=False,
              xlab="Estimate (95% CI)", ylab=None, journal=None, palette=None, title=None,
              ax=None):
    """Horizontal dot-whisker plot; one row per label, series dodged by `group`.
    ref draws a vertical reference line (e.g. 0 for differences, 1 for ratios)."""
    ax, prof = setup(ax, journal, height_mm=max(40, 10 + 6 * data[label].nunique()))
    labs = levels(data[label])
    ypos = {lv: -i for i, lv in enumerate(labs)}
    gl = levels(data[group]) if group else [None]
    cmap_ = colors(prof, palette, gl) if group else {None: (palette or [pal(prof, "accent")])[0]}
    for k, g in enumerate(gl):
        sub = data if g is None else data[data[group] == g]
        y = np.array([ypos[v] for v in sub[label]]) + _dodge(k, len(gl))
        e, lo, hi = (sub[c].to_numpy(float) for c in (estimate, lower, upper))
        ax.errorbar(e, y, xerr=[e - lo, hi - e], fmt="o", ms=prof["point_size"] * 2.2,
                    color=cmap_[g], elinewidth=lw(prof, 1.6), capsize=0, label=g, zorder=3)
    if ref is not None:
        ax.axvline(ref, color=pal(prof, "neutral"), lw=lw(prof), ls="--", zorder=1)
    if log:
        ax.set_xscale("log")
    ax.set_yticks(list(ypos.values()))
    ax.set_yticklabels([str(v) for v in labs])
    ax.set_ylim(-len(labs) + 0.4, 0.6)
    ax.tick_params(axis="y", length=0)
    finish(ax, prof, xlab=xlab, ylab=ylab, title=title)
    if group:
        legend(ax, prof, loc="best")
    return ax


def dumbbell(data, label="label", value_a="value_a", value_b="value_b", labels=None, xlab="Value", ylab=None,
             journal=None, palette=None, title=None, ax=None):
    """Two values per row joined by a line (before/after, two groups)."""
    ax, prof = setup(ax, journal, height_mm=max(40, 10 + 6 * len(data)))
    names = labels or (value_a, value_b)
    ca, cb = (palette or [pal(prof, "neutral"), pal(prof, "primary")])[:2]
    y = -np.arange(len(data), dtype=float)
    a, b = data[value_a].to_numpy(float), data[value_b].to_numpy(float)
    ax.hlines(y, np.minimum(a, b), np.maximum(a, b), color=pal(prof, "neutral"), lw=lw(prof, 2),
              zorder=1)
    ax.scatter(a, y, s=marker_area(prof, 1.2), color=ca, zorder=3, label=names[0], lw=0)
    ax.scatter(b, y, s=marker_area(prof, 1.2), color=cb, zorder=3, label=names[1], lw=0)
    ax.set_yticks(y)
    ax.set_yticklabels(data[label].astype(str))
    ax.set_ylim(y[-1] - 0.6, 0.6)
    ax.tick_params(axis="y", length=0)
    finish(ax, prof, xlab=xlab, ylab=ylab, title=title)
    legend(ax, prof, loc="lower right", ncol=2, bbox_to_anchor=(1, 1), borderaxespad=0.2)
    return ax


def bar_ci(data, x="x", estimate="estimate", lower="lower", upper="upper", group=None, xlab=None, ylab="Estimate",
           journal=None, palette=None, title=None, ax=None):
    """Bars with 95% CI error bars; bars dodged by `group`."""
    ax, prof = setup(ax, journal)
    xs = levels(data[x])
    gl = levels(data[group]) if group else [None]
    cmap_ = colors(prof, palette, gl) if group else {None: (palette or [pal(prof, "primary")])[0]}
    width = 0.7 / len(gl)
    for k, g in enumerate(gl):
        sub = data if g is None else data[data[group] == g]
        pos = np.array([xs.index(v) for v in sub[x]]) + _dodge(k, len(gl), 0.7)
        e, lo, hi = (sub[c].to_numpy(float) for c in (estimate, lower, upper))
        ax.bar(pos, e, width=width * 0.92, color=cmap_[g], lw=0, label=g, zorder=2)
        ax.errorbar(pos, e, yerr=[e - lo, hi - e], fmt="none", ecolor="black",
                    elinewidth=lw(prof, 1.2), capsize=prof["point_size"] * 1.5,
                    capthick=lw(prof, 1.2), zorder=3)
    ax.set_xticks(range(len(xs)))
    ax.set_xticklabels([str(v) for v in xs])
    ax.axhline(0, color="black", lw=lw(prof))
    finish(ax, prof, xlab=xlab, ylab=ylab, title=title)
    ax.tick_params(axis="x", length=0)
    if group:
        legend(ax, prof, loc="best")
    return ax


__all__ = ["estimates", "dumbbell", "bar_ci"]
