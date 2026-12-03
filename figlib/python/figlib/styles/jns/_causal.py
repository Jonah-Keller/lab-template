"""JNS forest, love plot, propensity-score mirror histogram and spline curve.

Ported 2026-12-03 from
  forest:    ~/NeuroVERT/MMD/code/plots/plot_forest.R (plot_forest)
  love:      ~/NeuroVERT/MMD/code/plots/plot_love.R (plot_love)
  ps_mirror: ~/NeuroVERT/MMD/code/plots/plot_ps_mirror.R (plot_ps_mirror)
  spline:    ~/NeuroVERT/MMD/code/plots/plot_rcs_spline.R (plot_rcs_spline, drawing part)
Changes: ggplot -> matplotlib with the same geometry (diamond on a dark horizontal whisker and a
right-hand "est (lo–hi)" column; |SMD| dots joined by a grey connector; treated-above /
control-below bars at 95% of the bin width; ribbon + line + raw-x rug). The spline panel draws a
curve already estimated (the source fits rms::cph itself; figlib panels take estimates).
"""
from __future__ import annotations

import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter
from matplotlib.transforms import blended_transform_factory

from . import _theme as T


def forest(data, label="label", estimate="estimate", lower="lower", upper="upper", n=None, group=None, ref=1,
           log=True, favours=("Favours A", "Favours B"), text_cols=True, xlab="Hazard ratio", ylab=None,
           journal=None, palette=None, title=None, ax=None, digits=2):
    """MMD forest: rows in data order top to bottom, dark diamonds on horizontal whiskers, dashed
    grey reference line, vertical grid only, and an "est (lo–hi)" text column to the right
    (text_cols=False drops it). The source draws no "Favours" annotation, no n column and no
    group headers, so `favours`, `n` and `group` are accepted and ignored."""
    ax, prof = T.setup(ax, journal, height_mm=max(40, 10 + 6 * len(data)),
                       layout="double" if text_cols else "single")
    col = (list(palette) if palette is not None else [T.DARK])[0]
    d = data.reset_index(drop=True)
    y = np.arange(len(d))[::-1].astype(float)
    est, lo, hi = (d[c].to_numpy(float) for c in (estimate, lower, upper))
    ax.axvline(ref, color=T.REF_GREY, lw=T.LW["ref"], ls=(0, (4, 3)), zorder=1)
    ax.hlines(y, lo, hi, color=col, lw=T.LW["errorbar"], zorder=2)
    cap = 0.1                                   # geom_errorbarh(height = 0.2)
    ax.vlines(np.r_[lo, hi], np.r_[y, y] - cap, np.r_[y, y] + cap, color=col, lw=T.LW["errorbar"], zorder=2)
    ax.plot(est, y, ls="none", marker="D", ms=T.MS["diamond"] * 0.75, color=col, mec=col, zorder=3)
    if log:
        ax.set_xscale("log")
        ax.xaxis.set_major_locator(LogLocator(base=10, subs=(1.0, 2.0, 5.0)))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
        ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_yticks(y)
    ax.set_yticklabels(d[label].astype(str))
    ax.set_ylim(-0.6, len(d) - 0.4)
    ax.tick_params(axis="y", length=0)
    T.style(ax, prof, xlab=xlab, ylab=ylab, title=title, grid="x")
    if text_cols:
        tr = blended_transform_factory(ax.transAxes, ax.transData)
        for yi, e, a, b in zip(y, est, lo, hi):
            ax.text(1.04, yi, f"{e:.{digits}f} ({a:.{digits}f}–{b:.{digits}f})", transform=tr,
                    ha="left", va="center", fontsize=T.size(prof, "annot"), clip_on=False)
    return ax


def love(data, covariate="covariate", smd_before="smd_before", smd_after="smd_after",
         threshold=0.1, absolute=True, labels=("Before matching", "After matching"),
         xlab="Absolute standardized mean difference", ylab=None, journal=None, palette=None, title=None,
         ax=None):
    """MMD love plot: rows sorted so the largest |SMD| is on top, a solid grey line at 0 and a dashed
    one at `threshold`, a grey connector per covariate, filled dots coloured by stage (after = dark,
    before = blue, as the source's factor order gives), legend at the bottom, vertical grid only."""
    ax, prof = T.setup(ax, journal, height_mm=max(40, 14 + 5 * len(data)))
    c_before, c_after = (list(palette)[:2] if palette is not None else [T.BLUE, T.DARK])
    d = data.copy()
    f = np.abs if absolute else (lambda v: v)
    b, a = f(d[smd_before].to_numpy(float)), f(d[smd_after].to_numpy(float))
    order = np.argsort(np.maximum(np.abs(b), np.abs(a)))          # smallest at the bottom
    b, a = b[order], a[order]
    names = d[covariate].astype(str).to_numpy()[order]
    y = np.arange(len(d), dtype=float)
    ax.axvline(0, color=T.ZERO_GREY, lw=T.LW["zero"], zorder=1)
    for t in ([threshold] if absolute else [-threshold, threshold]):
        ax.axvline(t, color=T.THRESH_GREY, lw=T.LW["threshold"], ls=(0, (4, 3)), zorder=1)
    ax.hlines(y, np.minimum(a, b), np.maximum(a, b), color=T.CONNECT_GREY, lw=T.LW["connector"], zorder=2)
    ax.plot(b, y, ls="none", marker="o", ms=T.MS["love"], color=c_before, mec="none", zorder=3)
    ax.plot(a, y, ls="none", marker="o", ms=T.MS["love"], color=c_after, mec="none", zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels(names)
    ax.set_ylim(-0.7, len(d) - 0.3)
    ax.tick_params(axis="y", length=0)
    if absolute:
        ax.set_xlim(left=0 - 0.02 * max(b.max(), a.max(), threshold))
    T.style(ax, prof, xlab=xlab, ylab=ylab, title=title, grid="x")
    hs = [Line2D([], [], ls="none", marker="o", ms=T.MS["love"], color=c, mec="none") for c in (c_before, c_after)]
    T.legend(ax, prof, hs, list(labels), where="bottom")
    return ax


def ps_mirror(data, ps="ps", treatment="treatment", labels=None, bins=40, xlab="Propensity score",
              ylab="No. of patients", journal=None, palette=None, title=None, ax=None):
    """MMD mirror histogram: `bins` equal bins over the observed range, treated counts above zero
    and control counts below (axis labels absolute), bars 95% of the bin width, a grey30 baseline,
    legend on top. Control is magenta and treated blue, as in the source."""
    ax, prof = T.setup(ax, journal)
    lab_c, lab_t = (list(labels) if labels is not None else ["Control", "Treated"])
    c_c, c_t = (list(palette)[:2] if palette is not None else [T.MAGENTA, T.BLUE])
    tr = data[treatment]
    if tr.dtype.kind not in "biuf":
        lv = list(dict.fromkeys(tr.dropna()))
        tr = tr.map({lv[0]: 0, lv[-1]: 1})
    v = data[ps].to_numpy(float)
    g = tr.to_numpy(float)
    ok = np.isfinite(v) & np.isfinite(g)
    v, g = v[ok], g[ok]
    edges = np.linspace(v.min(), v.max(), bins + 1)
    mids, w = (edges[:-1] + edges[1:]) / 2, np.diff(edges)[0] * 0.95
    ct, _ = np.histogram(v[g == 1], edges)
    cc, _ = np.histogram(v[g == 0], edges)
    ax.bar(mids, ct, width=w, color=c_t, lw=0, label=lab_t, zorder=2)
    ax.bar(mids, -cc, width=w, color=c_c, lw=0, label=lab_c, zorder=2)
    ax.axhline(0, color=T.AXIS_GREY, lw=T.LW["ref"], zorder=3)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda yv, _: f"{abs(yv):g}"))
    T.style(ax, prof, xlab=xlab, ylab=ylab, title=title, grid="both")
    h, lab = ax.get_legend_handles_labels()
    T.legend(ax, prof, h[::-1], lab[::-1], where="top")        # source legend order: control, treated
    return ax


def spline(data, x="x", estimate="estimate", lower="lower", upper="upper", ref=None, hist=None,
           null=1, log=False,
           xlab=None, ylab="Hazard ratio (95% CI)", journal=None, palette=None, title=None,
           ax=None):
    """MMD spline: blue 95% ribbon (alpha 0.18) under a blue line, a dashed grey reference line at
    `null`, and the raw exposure as a grey rug along the x axis. `hist` (raw x values, array or a
    column of `data`) is drawn as that rug rather than a histogram; `ref` marks the reference x
    with an open point on the reference line."""
    ax, prof = T.setup(ax, journal)
    c = (list(palette) if palette is not None else [T.BLUE])[0]
    d = data.sort_values(x)
    xv = d[x].to_numpy(float)
    ax.fill_between(xv, d[lower], d[upper], color=c, alpha=T.ALPHA["ribbon"], lw=0, zorder=1)
    ax.plot(xv, d[estimate], color=c, lw=T.LW["curve"], zorder=3)
    if null is not None:
        ax.axhline(null, color=T.REF_GREY, lw=T.LW["ref"], ls=(0, (4, 3)), zorder=2)
    if log:
        ax.set_yscale("log")
    if ref is not None:
        yref = null if null is not None else np.interp(ref, xv, d[estimate])
        ax.plot([ref], [yref], "o", ms=T.MS["love"], mfc="white", mec="black", mew=T.LW["ref"], zorder=4)
    if hist is not None:
        raw = data[hist].to_numpy(float) if isinstance(hist, str) else np.asarray(hist, float)
        raw = raw[np.isfinite(raw)]
        tr = blended_transform_factory(ax.transData, ax.transAxes)
        ax.vlines(raw, 0, 0.02, transform=tr, color=T.RUG_GREY, alpha=0.3, lw=T.LW["zero"], zorder=2)
    ax.set_xlim(xv.min(), xv.max())
    return T.style(ax, prof, xlab=xlab if xlab is not None else x, ylab=ylab, title=title, grid="both")
