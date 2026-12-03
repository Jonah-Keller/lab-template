"""JAMA research-letter scatter with a regression line, and the restricted cubic spline panel.

scatter_fit: ported from ~/ELab/CTE-BU/analysis/letter_figure.py (panel_a, panel_b, line_band,
top_legend), 2026-12-03. Changes: x and y columns are generic; the log x axis of the letter is
optional (`logx`); group colours are the JAMA arm colours (the letter borrowed the NEJM kit's).
Kept: points at 75% opacity without edges, one pooled OLS line with its 95% confidence band in
near-black when the points are coloured by group (panel A), or one line and lighter band per group
without points (`per_group=True`, panel B), legend centred above the axes without a frame.
method="loess" uses figlib's shared lowess helper (the letter only used OLS).

spline: ported from ~/ELab/NfL_Ophthalmic_UKB/analysis/ukb/13_nfl_ophthalmic_outcomes/
01_nfl_ophthalmic.Rmd (rcs_plots chunk: ggplot of rms::Predict), 2026-12-03 (R only; Python port).
Changes: takes a precomputed curve (estimate, lower, upper) instead of fitting rms::cph here.
Kept: navy line with a 12% band, dashed grey null line, the raw exposure values as a faint rug of
dots just under the band, light major grid on the classic axes. `ref` is ignored (the paper
marks no reference point; say it in the axis label, e.g. "vs median").
"""
from __future__ import annotations

import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, NullLocator

from ..._profile import resolve
from ...layout import figure
from ...panels._common import levels
from ...panels.groups import _lm, _loess
from ._theme import SIZES, arm_colors, fmt_tick, house, style_open


def _fit(x, y, method, ci, logx):
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = np.isfinite(x) & np.isfinite(y) & ((x > 0) if logx else True)
    x, y = x[ok], y[ok]
    if logx:
        grid = np.logspace(np.log10(x.min()), np.log10(x.max()), 100)
        xs, gs = np.log10(x), np.log10(grid)
    else:
        grid = np.linspace(x.min(), x.max(), 100)
        xs, gs = x, grid
    if method == "lm":
        fit, lo, hi = _lm(xs, y, gs)
    else:
        fit, lo, hi = _loess(xs, y, gs, ci)
    return grid, fit, lo, hi


def scatter_fit(data, x="x", y="y", group=None, method="lm", ci=True, xlab=None, ylab=None,
                journal=None, palette=None, title=None, ax=None, per_group=False, logx=False,
                xticks=None):
    """Research-letter scatter. JAMA-only: per_group (one fit per group, no points), logx,
    xticks (fixed major ticks, e.g. on the log axis)."""
    if method not in ("lm", "loess"):
        raise ValueError("method must be 'lm' or 'loess'")
    prof = resolve(journal)
    if ax is None:
        _, ax = figure(layout="single", height_mm=65, nrows=1, ncols=1, journal=prof)
    h, fs = house(prof), prof["base_size"]
    ms = prof["point_size"] * 2.2
    groups = levels(data[group]) if group else [None]
    cols = arm_colors(prof, palette, groups)
    handles = []
    if per_group and group:
        for g in groups:
            s = data[data[group] == g]
            grid, fit, lo, hi = _fit(s[x], s[y], method, ci, logx)
            if ci and lo is not None:
                ax.fill_between(grid, lo, hi, color=cols[g], alpha=SIZES["group_band_alpha"], lw=0)
            ax.plot(grid, fit, color=cols[g], lw=prof["line_width"] * 2)
            handles.append(Line2D([], [], color=cols[g], lw=prof["line_width"] * 2, label=str(g)))
    else:
        for g in groups:
            s = data if g is None else data[data[group] == g]
            ax.scatter(s[x], s[y], s=ms ** 2, color=cols[g], alpha=SIZES["scatter_alpha"], lw=0,
                       zorder=2)
            if g is not None:
                handles.append(Line2D([], [], ls="", marker="o", ms=4, color=cols[g], label=str(g)))
        grid, fit, lo, hi = _fit(data[x], data[y], method, ci, logx)
        fc = h["fit"] if group else cols[None]
        if ci and lo is not None:
            ax.fill_between(grid, lo, hi, color=fc, alpha=SIZES["fit_band_alpha"], lw=0, zorder=1)
        ax.plot(grid, fit, color=fc, lw=prof["line_width"] * 2, zorder=3)
    if logx:
        ax.set_xscale("log")
        if xticks is not None:
            ax.xaxis.set_major_locator(FixedLocator(xticks))
            ax.xaxis.set_minor_locator(NullLocator())
            ax.set_xticklabels([fmt_tick(v) for v in xticks])
    elif xticks is not None:
        ax.set_xticks(xticks)
    lo_, hi_ = ax.get_ylim()
    ax.set_yticks([v for v in ax.get_yticks() if lo_ <= v <= hi_])   # no tick label outside the axes
    ax.set_ylim(lo_, hi_)
    style_open(ax, prof, fs, 3)
    ax.set_xlabel(xlab if xlab is not None else x, fontsize=fs)
    ax.set_ylabel(ylab if ylab is not None else y, fontsize=fs)
    if handles:
        ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 1.0),
                  ncol=len(handles), frameon=False, borderaxespad=0.2, columnspacing=1.0,
                  handletextpad=0.4, fontsize=fs)
    if title:
        ax.set_title(title, loc="left", fontsize=fs, fontweight="bold",
                     pad=fs * 2.2 if handles else 4)
    return ax


def spline(data, x="x", estimate="estimate", lower="lower", upper="upper", ref=None, hist=None,
           null=1, log=False, xlab=None, ylab="Hazard ratio (95% CI)", journal=None, palette=None,
           title=None, ax=None):
    prof = resolve(journal)
    if ax is None:
        _, ax = figure(layout="single", height_mm=60, nrows=1, ncols=1, journal=prof)
    h, fs = house(prof), prof["base_size"]
    c = palette[0] if palette else h["spline"]
    d = data.sort_values(x)
    xv = d[x].to_numpy(float)
    lo, hi = d[lower].to_numpy(float), d[upper].to_numpy(float)
    ax.fill_between(xv, lo, hi, color=c, alpha=SIZES["spline_band_alpha"], lw=0, zorder=1)
    ax.plot(xv, d[estimate].to_numpy(float), color=c, lw=SIZES["spline_lw"], zorder=3)
    if null is not None:
        ax.axhline(null, ls=(0, (4, 4)), color=h["spline_null"], lw=SIZES["spline_null_lw"],
                   zorder=2)
    if log:
        ax.set_yscale("log")
    if hist is not None:
        raw = np.asarray(data[hist] if isinstance(hist, str) else hist, float)
        raw = raw[np.isfinite(raw) & (raw >= xv.min()) & (raw <= xv.max())]
        span = np.nanmax(hi - lo)
        y_rug = (np.nanmin(lo) / (1 + 0.18 * span / max(np.nanmin(lo), 1e-9))) if log \
            else np.nanmin(lo) - span * 0.18
        ax.scatter(raw, np.full(raw.shape, y_rug), s=SIZES["spline_rug_s"], color=c,
                   alpha=SIZES["spline_rug_alpha"], lw=0, zorder=2, clip_on=False)
    ax.set_xlim(xv.min(), xv.max())
    style_open(ax, prof, fs, 3)
    ax.grid(True, which="major", color=h["ygrid"], lw=SIZES["love_grid_lw"], zorder=0)
    ax.set_axisbelow(True)
    ax.set_xlabel(xlab if xlab is not None else x, fontsize=fs)
    ax.set_ylabel(ylab, fontsize=fs)
    if title:
        ax.set_title(title, loc="left", fontsize=fs, fontweight="bold")
    return ax
