"""Group comparisons (violin, box + dots) and scatter with a fitted line.

violin/boxdot adapted from ~/KundishoraLab/figure-templates/nejm_plots/groups.py (plot_groups,
sina offsets) and timecourse.py (plot_violin_outline); scatter_fit from nejm_plots/scatter.py
(plot_correlation: OLS line with a t-based confidence band) (2026-12-03). No statistics are
written on the panel (contract rule); use figlib.fmt_p in the caption instead.
"""
from __future__ import annotations

import numpy as np
from scipy import stats

from ._common import colors, finish, jitter, legend, levels, lw, marker_area, pal, setup, tint


def _groups(data, x, y):
    xs = levels(data[x])
    return xs, [data.loc[data[x] == g, y].dropna().to_numpy(float) for g in xs]


def violin(data, x="x", y="y", points=True, box=True, paired_id=None, xlab=None, ylab=None,
           journal=None, palette=None, title=None, ax=None):
    """Violin per group with an inner box (median, IQR) and jittered points.
    paired_id joins the points of the same id across groups with thin lines."""
    ax, prof = setup(ax, journal)
    xs, vals = _groups(data, x, y)
    cmap_ = colors(prof, palette, xs)
    parts = ax.violinplot(vals, positions=range(len(xs)), widths=0.75, showextrema=False)
    for body, g in zip(parts["bodies"], xs):
        body.set_facecolor(tint(cmap_[g], 0.55))
        body.set_edgecolor(cmap_[g])
        body.set_linewidth(lw(prof))
        body.set_alpha(1)
    if box:
        bp = ax.boxplot(vals, positions=range(len(xs)), widths=0.14, showfliers=False,
                        patch_artist=True, whis=(0, 100) if not points else 1.5, zorder=3)
        for patch in bp["boxes"]:
            patch.set(facecolor="white", edgecolor="black", linewidth=lw(prof))
        for k in ("whiskers", "caps", "medians"):
            for ln in bp[k]:
                ln.set(color="black", linewidth=lw(prof, 1.4 if k == "medians" else 1))
    xoff = {}
    if points:
        for i, (g, v) in enumerate(zip(xs, vals)):
            sub = data.loc[data[x] == g].dropna(subset=[y])
            jx = i + 0.22 + jitter(len(v), 0.06, seed=42 + i) if box else i + jitter(len(v), 0.12)
            ax.scatter(jx, v, s=marker_area(prof, 0.6), color=cmap_[g], lw=0, alpha=0.75, zorder=4)
            if paired_id:
                xoff[g] = dict(zip(sub[paired_id], zip(jx, v)))
    if paired_id and points and len(xs) > 1:
        for pid in set.intersection(*(set(d) for d in xoff.values())):
            pts = [xoff[g][pid] for g in xs]
            ax.plot([p[0] for p in pts], [p[1] for p in pts], color=pal(prof, "neutral"),
                    lw=lw(prof, 0.5), alpha=0.5, zorder=2)
    ax.set_xticks(range(len(xs)))
    ax.set_xticklabels([str(g) for g in xs])
    finish(ax, prof, xlab=xlab, ylab=ylab if ylab is not None else y, title=title)
    ax.tick_params(axis="x", length=0)
    return ax


def boxdot(data, x="x", y="y", xlab=None, ylab=None, journal=None, palette=None, title=None, ax=None):
    """Open box (median, IQR, 1.5 IQR whiskers) with every observation as a dot."""
    ax, prof = setup(ax, journal)
    xs, vals = _groups(data, x, y)
    cmap_ = colors(prof, palette, xs)
    bp = ax.boxplot(vals, positions=range(len(xs)), widths=0.55, showfliers=False,
                    patch_artist=True, zorder=2)
    for patch, g in zip(bp["boxes"], xs):
        patch.set(facecolor="none", edgecolor=cmap_[g], linewidth=lw(prof, 1.4))
    for k in ("whiskers", "caps", "medians"):
        for i, ln in enumerate(bp[k]):
            g = xs[i // 2] if k != "medians" else xs[i]
            ln.set(color=cmap_[g], linewidth=lw(prof, 1.8 if k == "medians" else 1.4))
    for i, (g, v) in enumerate(zip(xs, vals)):
        ax.scatter(i + jitter(len(v), 0.16, seed=42 + i), v, s=marker_area(prof, 0.6),
                   color=cmap_[g], alpha=0.6, lw=0, zorder=3)
    ax.set_xticks(range(len(xs)))
    ax.set_xticklabels([str(g) for g in xs])
    finish(ax, prof, xlab=xlab, ylab=ylab if ylab is not None else y, title=title)
    ax.tick_params(axis="x", length=0)
    return ax


def _lm(x, y, grid, conf=0.95):
    n = len(x)
    b, a = np.polyfit(x, y, 1)
    fit = a + b * grid
    resid = y - (a + b * x)
    s = np.sqrt(resid @ resid / (n - 2))
    se = s * np.sqrt(1 / n + (grid - x.mean()) ** 2 / ((x - x.mean()) ** 2).sum())
    t = stats.t.ppf(0.5 + conf / 2, n - 2)
    return fit, fit - t * se, fit + t * se


def _loess(x, y, grid, ci, n_boot=200, frac=0.6, seed=42):
    from statsmodels.nonparametric.smoothers_lowess import lowess

    def one(xx, yy):
        return lowess(yy, xx, frac=frac, xvals=grid)
    fit = one(x, y)
    if not ci:
        return fit, None, None
    rng = np.random.default_rng(seed)
    boots = []
    for _ in range(n_boot):
        i = rng.integers(0, len(x), len(x))
        boots.append(one(x[i], y[i]))
    lo, hi = np.nanpercentile(np.array(boots), [2.5, 97.5], axis=0)
    return fit, lo, hi


def scatter_fit(data, x="x", y="y", group=None, method="lm", ci=True, xlab=None, ylab=None,
                journal=None, palette=None, title=None, ax=None):
    """Scatter with a fitted line (method 'lm' = OLS with t-based 95% CI of the mean;
    'loess' = statsmodels lowess with a bootstrap 95% band, seed 42)."""
    if method not in ("lm", "loess"):
        raise ValueError("method must be 'lm' or 'loess'")
    ax, prof = setup(ax, journal)
    gl = levels(data[group]) if group else [None]
    cmap_ = colors(prof, palette, gl) if group else {None: (palette or [pal(prof, "primary")])[0]}
    for g in gl:
        sub = (data if g is None else data[data[group] == g]).dropna(subset=[x, y])
        xv, yv = sub[x].to_numpy(float), sub[y].to_numpy(float)
        c = cmap_[g]
        ax.scatter(xv, yv, s=marker_area(prof, 0.7), color=c, alpha=0.65, lw=0, zorder=2,
                   label=g)
        grid = np.linspace(xv.min(), xv.max(), 100)
        fit, lo, hi = _lm(xv, yv, grid) if method == "lm" else _loess(xv, yv, grid, ci)
        if ci and lo is not None:
            ax.fill_between(grid, lo, hi, color=c, alpha=prof["ci_alpha"], lw=0, zorder=1)
        ax.plot(grid, fit, color=c, lw=lw(prof, 2), zorder=3)
    finish(ax, prof, xlab=xlab if xlab is not None else x, ylab=ylab if ylab is not None else y,
           title=title)
    if group:
        legend(ax, prof, loc="best")
    return ax
