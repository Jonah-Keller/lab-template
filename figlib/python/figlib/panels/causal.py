"""Propensity-score panels (love plot, mirror histogram) and the dose-response spline.

Written new for figlib (2026-12-03). Equivalent R panels exist in ~/NeuroVERT/MMD/code
(plot_love, plot_ps_mirror, plot_rcs_spline); they were not ported; the spline band follows ~/KundishoraLab/figure-templates/nejm_plots/estimates.py
(plot_trajectory).
"""
from __future__ import annotations

import numpy as np

from ._common import finish, legend, lw, marker_area, pal, setup


def love(data, covariate="covariate", smd_before="smd_before", smd_after="smd_after",
         threshold=0.1, absolute=True, labels=("Before matching", "After matching"), xlab="Absolute standardized mean difference",
         ylab=None, journal=None, palette=None, title=None, ax=None):
    """Covariate balance: |SMD| before (open) and after (filled), sorted by imbalance before."""
    ax, prof = setup(ax, journal, height_mm=max(40, 12 + 5 * len(data)))
    cb, ca = (palette or [pal(prof, "neutral"), pal(prof, "primary")])[:2]
    d = data.copy()
    f = np.abs if absolute else (lambda v: v)
    d["_b"], d["_a"] = f(d[smd_before].astype(float)), f(d[smd_after].astype(float))
    d = d.sort_values("_b", ascending=True)
    y = np.arange(len(d))
    ax.hlines(y, 0, 1, transform=ax.get_yaxis_transform(), color=pal(prof, "light_neutral"),
              lw=lw(prof), zorder=0)
    ax.scatter(d["_b"], y, s=marker_area(prof), facecolor="white", edgecolor=cb, lw=lw(prof, 1.4),
               zorder=3, label=labels[0])
    ax.scatter(d["_a"], y, s=marker_area(prof), color=ca, lw=0, zorder=4, label=labels[1])
    for t in ([threshold] if absolute else [-threshold, threshold]):
        ax.axvline(t, color="black", lw=lw(prof), ls=(0, (3, 2)), zorder=1)
    ax.axvline(0, color="black", lw=lw(prof), zorder=1)
    ax.set_yticks(y)
    ax.set_yticklabels(d[covariate].astype(str))
    ax.set_ylim(-0.6, len(d) - 0.4)
    ax.tick_params(axis="y", length=0)
    if absolute:
        ax.set_xlim(left=0)
    finish(ax, prof, xlab=xlab, ylab=ylab, title=title)
    legend(ax, prof, loc="lower right")
    return ax


def ps_mirror(data, ps="ps", treatment="treatment", labels=None, bins=40, xlab="Propensity score",
              ylab="No. of patients", journal=None, palette=None, title=None, ax=None):
    """Mirror histogram: treated above the axis, control below (counts, labels absolute)."""
    ax, prof = setup(ax, journal)
    ct, cc = (palette or [pal(prof, "primary"), pal(prof, "secondary")])[:2]
    edges = np.linspace(0, 1, bins + 1)
    t = data[treatment].astype(bool)
    names = labels or ("Treated", "Control")
    h1, _ = np.histogram(data.loc[t, ps], edges)
    h0, _ = np.histogram(data.loc[~t, ps], edges)
    w = np.diff(edges)
    ax.bar(edges[:-1], h1, width=w, align="edge", color=ct, lw=0, label=names[0])
    ax.bar(edges[:-1], -h0, width=w, align="edge", color=cc, lw=0, label=names[1])
    ax.axhline(0, color="black", lw=lw(prof))
    ax.set_xlim(0, 1)
    m = max(h1.max(), h0.max()) * 1.1
    ax.set_ylim(-m, m)
    ax.yaxis.set_major_formatter(lambda v, _: f"{abs(v):g}")
    finish(ax, prof, xlab=xlab, ylab=ylab, title=title)
    legend(ax, prof, loc="upper right")
    return ax


def spline(data, x="x", estimate="estimate", lower="lower", upper="upper", ref=None, hist=None,
           null=1, log=False,
           xlab=None, ylab="Hazard ratio (95% CI)", journal=None, palette=None, title=None,
           ax=None):
    """Dose-response curve with a 95% band (e.g. from a restricted cubic spline model).
    ref: the reference x (marked with a point at `null`); hist: raw x values (array or a column
    of `data`) drawn as a small histogram along the bottom; null: horizontal reference line."""
    ax, prof = setup(ax, journal)
    c = (palette or [pal(prof, "primary")])[0]
    d = data.sort_values(x)
    xv = d[x].to_numpy(float)
    ax.fill_between(xv, d[lower], d[upper], color=c, alpha=prof["ci_alpha"], lw=0, zorder=1)
    ax.plot(xv, d[estimate], color=c, lw=lw(prof, 2.2), zorder=3)
    if null is not None:
        ax.axhline(null, color="black", lw=lw(prof), ls=(0, (3, 2)), zorder=2)
    if log:
        ax.set_yscale("log")
    if ref is not None:
        ax.plot([ref], [null if null is not None else np.interp(ref, xv, d[estimate])], "o",
                ms=prof["point_size"] * 2.2, mfc="white", mec="black", mew=lw(prof), zorder=4)
    if hist is not None:
        raw = data[hist].to_numpy(float) if isinstance(hist, str) else np.asarray(hist, float)
        hx = ax.twinx()
        hx.hist(raw, bins=30, color=pal(prof, "light_neutral"), edgecolor=pal(prof, "neutral"),
                lw=lw(prof, 0.4), zorder=0)
        hx.set_ylim(0, np.histogram(raw, 30)[0].max() * 5)
        hx.set_axis_off()
        ax.set_zorder(hx.get_zorder() + 1)
        ax.patch.set_visible(False)
    ax.set_xlim(xv.min(), xv.max())
    return finish(ax, prof, xlab=xlab if xlab is not None else x, ylab=ylab, title=title)
