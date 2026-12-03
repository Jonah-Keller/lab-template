"""JNS group comparisons, regression scatter, bars with CI and heatmap.

Ported 2026-12-03 from
  boxdot:      ~/NeuroVERT/MMD/code/plots/plot_boxplot.R (plot_boxplot)
  scatter_fit: ~/NeuroVERT/MMD/code/plots/plot_regression.R (plot_regression)
  heatmap:     ~/NeuroVERT/MMD/code/plots/plot_heatmap.R (plot_correlation_heatmap)
  violin:      ~/NeuroVERT/MT_Cost_M1/revision_INR_R1/R/05_figures.R (violin(), and the jittered
               points of the box panel of the same file); MMD has no violin
  bar_ci:      ~/NeuroVERT/MT_Cost_M1/revision_INR_R1/R/05_figures.R (bar_plot: 0.7 bars, white
               edges) and ~/NeuroVERT/causal_ml/scripts/generate_manuscript_figures.R (p1e: alpha
               0.85, bars from zero with 15% headroom); MMD has no bar panel
Changes: ggplot -> matplotlib, the MMD house theme (classic axes, grey93 major grid) for all,
the MMD palette for fills. The INR violin's density bound at zero (cost data) is not carried over.
The LOESS band uses the shared figlib bootstrap helper.
"""
from __future__ import annotations

import numpy as np
from scipy import stats

from ...panels._common import levels
from ...panels.groups import _lm, _loess
from . import _theme as T


def _groups(data, x, y):
    lv = levels(data[x])
    return lv, [data.loc[data[x] == g, y].dropna().to_numpy(float) for g in lv]


def _nrd0(v):
    """R's bw.nrd0 (ggplot geom_violin default bandwidth)."""
    s = np.std(v, ddof=1)
    iqr = np.subtract(*np.percentile(v, [75, 25])) / 1.34
    lo = min(s, iqr) if iqr > 0 else s
    return 0.9 * (lo if lo > 0 else 1.0) * len(v) ** -0.2


def violin(data, x="x", y="y", points=True, box=True, paired_id=None, xlab=None, ylab=None,
           journal=None, palette=None, title=None, ax=None):
    """INR violin: untrimmed Gaussian density (bw.nrd0, tails to 3 bandwidths, every violin the same
    width), filled per group at alpha 0.7; a narrow white box (median, IQR, no outliers) and a black
    mean diamond; jittered grey points (points=True); x labels at 30 degrees."""
    ax, prof = T.setup(ax, journal)
    lv, vals = _groups(data, x, y)
    cols = T.colors(len(lv), palette)
    half = 0.45
    for i, (v, c) in enumerate(zip(vals, cols)):
        if len(v) < 2:
            continue
        h = _nrd0(v)
        grid = np.linspace(v.min() - 3 * h, v.max() + 3 * h, 512)
        dens = stats.gaussian_kde(v, bw_method=h / np.std(v, ddof=1))(grid)
        wv = dens / dens.max() * half
        ax.fill_betweenx(grid, i - wv, i + wv, color=c, alpha=T.ALPHA["violin"], lw=0, zorder=1)
        ax.plot(np.r_[i - wv, (i + wv)[::-1], i - wv[0]], np.r_[grid, grid[::-1], grid[0]], color="black",
                lw=T.LW["violin"], zorder=2)
    if paired_id is not None:
        wide = data.pivot_table(index=paired_id, columns=x, values=y)
        wide = wide[[g for g in lv if g in wide.columns]]
        xs = np.arange(len(lv))
        for _, row in wide.iterrows():
            ax.plot(xs, row.to_numpy(float), color=T.CONNECT_GREY, lw=T.LW["connector"], zorder=2)
    if points:
        rng = np.random.default_rng(42)
        for i, v in enumerate(vals):
            jx = i + rng.uniform(-0.15, 0.15, len(v)) if paired_id is None else np.full(len(v), float(i))
            ax.plot(jx, v, ls="none", marker="o", ms=T.MS["jitter"] * 0.8, color=T.AXIS_GREY, alpha=0.4,
                    mec="none", zorder=3)
    if box:
        bp = ax.boxplot(vals, positions=range(len(lv)), widths=0.15, showfliers=False, patch_artist=True,
                        whis=1.5, zorder=4)
        for k in ("whiskers", "caps", "medians"):
            for ln in bp[k]:
                ln.set(color="black", lw=T.LW["violin"])
        for b in bp["boxes"]:
            b.set(facecolor=(1, 1, 1, T.ALPHA["inner_box"]), edgecolor="black", lw=T.LW["violin"])
        for ln in bp["caps"]:
            ln.set_visible(False)              # geom_boxplot whiskers have no caps
    ax.plot(range(len(lv)), [v.mean() if len(v) else np.nan for v in vals], ls="none", marker="D",
            ms=T.MS["mean"] * 0.75, color="black", zorder=5)
    ax.set_xticks(range(len(lv)))
    ax.set_xticklabels([str(g) for g in lv], rotation=30, ha="right")
    ax.set_xlim(-0.6, len(lv) - 0.4)
    return T.style(ax, prof, xlab=xlab, ylab=ylab if ylab is not None else y, title=title, grid="y")


def boxdot(data, x="x", y="y", xlab=None, ylab=None, journal=None, palette=None, title=None, ax=None):
    """MMD box plot: boxes filled blue at alpha 0.7 with a dark outline (no outliers) and every
    observation as a small dark jittered dot (alpha 0.3, width 0.15)."""
    ax, prof = T.setup(ax, journal)
    lv, vals = _groups(data, x, y)
    fill = (list(palette) if palette is not None else [T.BLUE])
    bp = ax.boxplot(vals, positions=range(len(lv)), widths=0.75, showfliers=False, patch_artist=True,
                    whis=1.5, zorder=2)
    for i, b in enumerate(bp["boxes"]):
        b.set(facecolor=fill[i % len(fill)], alpha=T.ALPHA["box"], edgecolor=T.DARK, lw=T.LW["box"])
    for k in ("whiskers", "medians"):
        for ln in bp[k]:
            ln.set(color=T.DARK, lw=T.LW["box"])
    for ln in bp["caps"]:
        ln.set_visible(False)
    rng = np.random.default_rng(42)
    for i, v in enumerate(vals):
        ax.plot(i + rng.uniform(-0.15, 0.15, len(v)), v, ls="none", marker="o", ms=T.MS["jitter"],
                color=T.DARK, alpha=T.ALPHA["jitter"], mec="none", zorder=3)
    ax.set_xticks(range(len(lv)))
    ax.set_xticklabels([str(g) for g in lv])
    ax.set_xlim(-0.6, len(lv) - 0.4)
    return T.style(ax, prof, xlab=xlab if xlab is not None else x, ylab=ylab if ylab is not None else y,
                   title=title, grid="both")


def scatter_fit(data, x="x", y="y", group=None, method="lm", ci=True, xlab=None, ylab=None,
                journal=None, palette=None, title=None, ax=None):
    """MMD regression scatter: points at alpha 0.5 and a fitted line with an alpha-0.18 band.
    Ungrouped: dark points, magenta line; grouped: the MMD palette for points, line and band.
    method 'lm' = OLS with t-based 95% CI of the mean; 'loess' = lowess with a bootstrap band."""
    if method not in ("lm", "loess"):
        raise ValueError("method must be 'lm' or 'loess'")
    ax, prof = T.setup(ax, journal)
    groups = [None] if group is None else levels(data[group])
    cols = T.colors(len(groups), palette)
    for g, c in zip(groups, cols):
        d = data if g is None else data[data[group] == g]
        d = d[[x, y]].dropna()
        xv, yv = d[x].to_numpy(float), d[y].to_numpy(float)
        pc, lc = (T.DARK, T.MAGENTA) if g is None and palette is None else (c, c)
        ax.plot(xv, yv, ls="none", marker="o", ms=T.MS["scatter"], color=pc, alpha=T.ALPHA["scatter"],
                mec="none", zorder=2, label=None if g is None else str(g))
        grid = np.linspace(xv.min(), xv.max(), 100)
        fit, lo, hi = _lm(xv, yv, grid) if method == "lm" else _loess(xv, yv, grid, ci)
        if ci and lo is not None:
            ax.fill_between(grid, lo, hi, color=lc, alpha=T.ALPHA["ribbon"], lw=0, zorder=1)
        ax.plot(grid, fit, color=lc, lw=T.LW["smooth"], zorder=3)
    T.style(ax, prof, xlab=xlab if xlab is not None else x, ylab=ylab if ylab is not None else y,
            title=title, grid="both")
    if group is not None:
        T.legend(ax, prof, where="right", loc="best")
    return ax


def bar_ci(data, x="x", estimate="estimate", lower="lower", upper="upper", group=None, xlab=None,
           ylab="Estimate", journal=None, palette=None, title=None, ax=None):
    """INR/ASCEND bars: 0.7-wide bars (dodged by `group`) at alpha 0.85 with thin white edges, dark
    error bars (width 0.2), bars from zero with 15% headroom, horizontal grid only. Ungrouped bars
    are the house blue."""
    ax, prof = T.setup(ax, journal)
    xs = levels(data[x])
    groups = [None] if group is None else levels(data[group])
    cols = [T.BLUE] if group is None and palette is None else T.colors(len(groups), palette)
    width = 0.7 / len(groups)
    top = 0.0
    for k, (g, c) in enumerate(zip(groups, cols)):
        d = data if g is None else data[data[group] == g]
        d = d.set_index(x).reindex(xs)
        pos = np.arange(len(xs)) - 0.35 + width * (k + 0.5)
        est, lo, hi = (d[col].to_numpy(float) for col in (estimate, lower, upper))
        ax.bar(pos, est, width=width, color=c, alpha=T.ALPHA["bar"], edgecolor="white", lw=T.LW["bar_edge"],
               label=None if g is None else str(g), zorder=2)
        ax.errorbar(pos, est, yerr=[est - lo, hi - est], fmt="none", ecolor=T.DARK, elinewidth=T.LW["ref"],
                    capsize=width * 0.2 / 0.7 * 12, capthick=T.LW["ref"], zorder=3)
        top = max(top, np.nanmax(hi))
    ax.set_ylim(0, top * 1.15 if top > 0 else None)
    ax.set_xticks(range(len(xs)))
    ax.set_xticklabels([str(v) for v in xs])
    ax.set_xlim(-0.6, len(xs) - 0.4)
    T.style(ax, prof, xlab=xlab, ylab=ylab, title=title, grid="y")
    if group is not None:
        T.legend(ax, prof, where="right", loc="upper right")
    return ax


def _order(m, axis):
    from scipy.cluster.hierarchy import leaves_list, linkage
    a = m if axis == 0 else m.T
    if a.shape[0] < 3:
        return np.arange(a.shape[0])
    return leaves_list(linkage(a, method="complete", metric="euclidean"))   # = hclust(dist(.))


def heatmap(data, cluster_rows=True, cluster_cols=True, diverging=True, legend_title="",
            xlab=None, ylab=None, journal=None, palette=None, title=None, ax=None,
            vmin=None, vmax=None, show_values=None):
    """MMD correlation heatmap generalised to any matrix: tiles with white borders, a magenta-white-
    blue diverging scale centred on 0 (white-blue when diverging=False), column labels at 45 degrees,
    no grid. show_values (default: on when the matrix has at most 144 cells) writes each value with
    2 decimals, white on dark tiles (|v| > 0.6 of the scale limit) and grey20 otherwise."""
    from matplotlib.colors import LinearSegmentedColormap
    ax, prof = T.setup(ax, journal, height_mm=85)
    m = data.copy()
    if cluster_rows:
        m = m.iloc[_order(m.to_numpy(float), 0)]
    if cluster_cols:
        m = m.iloc[:, _order(m.to_numpy(float), 1)]
    v = m.to_numpy(float)
    lim = np.nanmax(np.abs(v))
    if diverging:
        lo_c, hi_c = (list(palette)[:2] if palette is not None else [T.MAGENTA, T.BLUE])
        cm = LinearSegmentedColormap.from_list("jns_div", [lo_c, "white", hi_c])
        vmin, vmax = (-lim if vmin is None else vmin), (lim if vmax is None else vmax)
    else:
        hi_c = (list(palette) if palette is not None else [T.BLUE])[0]
        cm = LinearSegmentedColormap.from_list("jns_seq", ["white", hi_c])
        vmin, vmax = (np.nanmin(v) if vmin is None else vmin), (np.nanmax(v) if vmax is None else vmax)
    im = ax.pcolormesh(v, cmap=cm, vmin=vmin, vmax=vmax, edgecolors="white", linewidth=T.LW["tile"])
    ax.set_xlim(0, v.shape[1])
    ax.set_ylim(0, v.shape[0])
    ax.set_xticks(np.arange(v.shape[1]) + 0.5)
    ax.set_xticklabels([str(c) for c in m.columns], rotation=45, ha="right")
    ax.set_yticks(np.arange(v.shape[0]) + 0.5)
    ax.set_yticklabels([str(r) for r in m.index])
    for s in ax.spines.values():
        s.set_visible(False)
    T.style(ax, prof, xlab=xlab, ylab=ylab, title=title, grid=None)
    ax.tick_params(length=0, labelsize=T.size(prof, "axis_text"))
    if show_values is None:
        show_values = v.size <= 144
    if show_values:
        cut = 0.6 * max(abs(vmin), abs(vmax))
        for i in range(v.shape[0]):
            for j in range(v.shape[1]):
                ax.text(j + 0.5, i + 0.5, f"{v[i, j]:.2f}", ha="center", va="center",
                        fontsize=T.size(prof, "axis_text") - 0.5,
                        color="white" if abs(v[i, j]) > cut else T.TEXT_GREY)
    cb = ax.figure.colorbar(im, ax=ax, fraction=0.05, pad=0.02)
    cb.outline.set_visible(False)
    cb.ax.tick_params(labelsize=T.size(prof, "axis_text"), width=prof["line_width"], length=2)
    cb.set_label(legend_title or "", fontsize=T.size(prof, "legend"))
    ax._figlib_colorbar = cb
    return ax

