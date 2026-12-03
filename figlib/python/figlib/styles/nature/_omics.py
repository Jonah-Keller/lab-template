"""Nature-family omics and general panels: volcano, heatmap, trajectory, dumbbell, scatter_fit, boxdot,
bar_ci, grotta (stacked composition).

Ported 2026-12-03 from:
  volcano     ~/KundishoraLab/brain-avm/gotham/scripts/07_manuscript_figures/_helpers/_nam.py (volcano:
              labels in two columns with dotted leaders, direction titles in the top corners) with the
              point colouring and dotted threshold lines of
              ~/KundishoraLab/brain-avm/avm-spatial-tx/scripts/utils/style/_scrna.py (volcano)
              (used by gotham Fig3/render_fig3b_volcano.py)
  heatmap     ~/ELab/Faeron/vendor/biome-lib/panels.R (panel_heatmap: white tile borders, symmetric
              limits, no axis lines, 35-degree column labels, slim colourbar) with the gotham
              DIV_CONDITION blue -> neutral -> magenta map
  trajectory  ~/ELab/Faeron/vendor/biome-lib/panels.R (panel_trajectory: ribbon at CI_ALPHA, 0.7 line,
              horizontal grey-93 grid, legend top-left)
  dumbbell    ~/ELab/Faeron/vendor/biome-lib/panels.R (panel_dumbbell: #B9B9B9 connector, 2.1 points)
  scatter_fit ~/ELab/Faeron/vendor/biome-lib/panels.R (panel_scatter_fit: 1.2 points, 0.4 lm line,
              legend top) and ~/ELab/UKB_Optho/analysis/manuscript/figure_helpers.R
              (build_temporal_slope_scatter: dashed zero rules)
  boxdot      gotham _helpers/_nam.py (boxplot + strip: filled thin boxes, black median, no caps, no
              fliers, black strip points) as used by Fig2/render_fig2c_paired_boxes.py
  bar_ci      ~/ELab/UKB_Optho/analysis/manuscript/figure_helpers.R (build_auc_bar_with_ci: dodged
              bars 0.7 wide, 0.2 error-bar caps, legend right)
  grotta      gotham _helpers/_nam.py (stacked_bar with translucent connecting bands) and
              avm-spatial-tx/scripts/utils/style/_stacked_bar.py (legend right, no numbers on bars)
What changed: no gene / protein / cohort names, no counts printed on the panel, 7 pt / 6 pt type.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Polygon

from ...panels._common import levels, setup
from ...panels.groups import _lm, _loess
from . import _theme as T


def _colors(levels_, palette, base=None):
    return T.group_colors(levels_, palette, base or T.CATEGORICAL)


# ---- volcano -------------------------------------------------------------------------------
def volcano(data, effect="effect", p="p", label=None, fdr=None, n_label=10, thresholds=(0.05, 1),
            xlab="Effect (log2 fold change)", ylab="-log10 P", journal=None, palette=None, title=None,
            ax=None, direction_labels=("Down", "Up")):
    """gotham volcano: significant points in magenta (up) / blue (down), the rest light grey, dotted
    threshold lines, a symmetric x axis, the top labels stacked in a column at each side with dotted
    leader lines, and the direction names in the top corners. `palette` = (up, down)."""
    ax, prof = setup(ax, journal, height_mm=70)
    up_c, dn_c = (list(palette.values()) if isinstance(palette, dict) else list(palette))[:2] if palette \
        else (T.UP, T.DOWN)
    d = data.copy()
    pv = d[fdr if fdr else p].astype(float)
    nonzero = d[p][d[p] > 0]
    floor = float(nonzero.min()) * 0.5 if len(nonzero) else 1e-300
    d["_nlp"] = -np.log10(d[p].astype(float).clip(lower=floor))
    e = d[effect].astype(float)
    sig = (pv < thresholds[0]) & (e.abs() >= thresholds[1])
    up, dn = sig & (e > 0), sig & (e < 0)
    ax.scatter(e[~sig], d.loc[~sig, "_nlp"], s=1.4, c=T.NS_GREY, alpha=0.5, lw=0, rasterized=True)
    ax.scatter(e[up], d.loc[up, "_nlp"], s=2.4, c=up_c, alpha=0.85, lw=0, rasterized=True)
    ax.scatter(e[dn], d.loc[dn, "_nlp"], s=2.4, c=dn_c, alpha=0.85, lw=0, rasterized=True)
    sym = float(e.abs().max()) * 1.25
    xlim, ylim = (-sym, sym), (0, float(d["_nlp"].max()) * 1.12)
    ax.set_xlim(*xlim); ax.set_ylim(*ylim)
    if fdr is None:
        ax.axhline(-np.log10(thresholds[0]), color=T.THRESH, lw=0.4, ls=":", zorder=0)
    for v in (-thresholds[1], thresholds[1]):
        ax.axvline(v, color=T.THRESH, lw=0.4, ls=":", zorder=0)
    if label is not None and n_label:
        k = max(1, int(np.ceil(n_label / 2)))
        for side, mask, c in ((-1, dn, dn_c), (1, up, up_c)):
            top = d[mask].sort_values("_nlp", ascending=False).head(k)
            if top.empty:
                continue
            ys = np.linspace(ylim[1] * 0.85, ylim[1] * 0.05, len(top))
            x_text, x_from = side * sym * 0.98, side * sym * 0.72
            for (_, r), yt in zip(top.iterrows(), ys):
                ax.text(x_text, yt, str(r[label]), ha="left" if side < 0 else "right", va="center",
                        fontsize=T.TICK_PT * 0.9, color=c, zorder=4)
                ax.plot([x_from, r[effect]], [yt, r["_nlp"]], ls=(0, (1, 1)), lw=0.4, c=T.ANNOTATION,
                        zorder=1, gid="nature_volcano_leader")
    if direction_labels:
        ax.text(xlim[0] * 0.98, ylim[1] * 0.96, direction_labels[0], color=dn_c, fontsize=T.TICK_PT, ha="left")
        ax.text(xlim[1] * 0.98, ylim[1] * 0.96, direction_labels[1], color=up_c, fontsize=T.TICK_PT, ha="right")
    T.style(ax, xlab=xlab, ylab=ylab, title=title)
    return ax


# ---- heatmap -------------------------------------------------------------------------------
def _order(m, axis):
    from scipy.cluster.hierarchy import leaves_list, linkage
    x = m if axis == 0 else m.T
    if x.shape[0] < 3:
        return np.arange(x.shape[0])
    return leaves_list(linkage(np.nan_to_num(x), method="average", metric="euclidean"))


def heatmap(data, cluster_rows=True, cluster_cols=True, diverging=True, legend_title="", xlab=None,
            ylab=None, journal=None, palette=None, title=None, ax=None, vmin=None, vmax=None):
    """BioMe panel_heatmap: tiles with white 0.6 borders, limits symmetric about 0 (diverging) or
    0..max (sequential), no axis lines or ticks, 35-degree column labels, a slim colourbar on the right.
    Colours: gotham blue -> neutral -> magenta (diverging) or white -> magenta (sequential);
    `palette` = the list of colour stops."""
    ax, prof = setup(ax, journal, height_mm=85)
    m = data.to_numpy(float)
    ri = _order(m, 0) if cluster_rows else np.arange(m.shape[0])
    ci = _order(m, 1) if cluster_cols else np.arange(m.shape[1])
    m = m[np.ix_(ri, ci)]
    lim = float(np.nanmax(np.abs(m)))
    lo, hi = (-lim, lim) if diverging else (0, lim)
    lo, hi = vmin if vmin is not None else lo, vmax if vmax is not None else hi
    stops = list(palette) if palette else (T.DIVERGING if diverging else ["white", T.PINK_MID, T.UP])
    cm = LinearSegmentedColormap.from_list("nature_heat", stops).with_extremes(bad=T.GRID92)
    mesh = ax.pcolormesh(np.ma.masked_invalid(m), cmap=cm, vmin=lo, vmax=hi, edgecolors="white",
                         linewidth=T.gg(0.6))
    mesh.set_gid("nature_heatmap_tiles")
    ax.set_xticks(np.arange(m.shape[1]) + 0.5)
    ax.set_xticklabels([str(c) for c in data.columns[ci]], rotation=35, ha="right", rotation_mode="anchor")
    ax.set_yticks(np.arange(m.shape[0]) + 0.5)
    ax.set_yticklabels([str(r) for r in data.index[ri]])
    ax.invert_yaxis()
    ax.set_aspect("equal")
    T.style(ax, xlab=xlab, ylab=ylab, title=title)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0, labelsize=T.TICK_PT)
    cb = ax.figure.colorbar(mesh, ax=ax, fraction=0.05, shrink=0.45, aspect=10, pad=0.02)
    cb.outline.set_visible(False)
    cb.ax.tick_params(labelsize=T.TICK_PT, length=1.5, width=T.AXIS_LW_PT)
    cb.set_label(legend_title or "", fontsize=T.TICK_PT)
    return ax


# ---- trajectory ----------------------------------------------------------------------------
def trajectory(data, time="time", estimate="estimate", lower="lower", upper="upper", group="group",
               markers=True, xlab="Time", ylab="Estimate (95% CI)", journal=None, palette=None, title=None,
               ax=None):
    """BioMe panel_trajectory: a line per group (0.7) over its band (alpha 0.18, no outline), horizontal
    grey-93 grid, legend top-left in one row. `markers` is ignored (the design draws no points)."""
    ax, prof = setup(ax, journal, height_mm=65)
    gl = levels(data[group]) if group else [None]
    cols = _colors(gl, palette)
    for g in gl:
        sub = (data if g is None else data[data[group] == g]).sort_values(time)
        ax.fill_between(sub[time], sub[lower], sub[upper], color=cols[g], alpha=T.CI_ALPHA, lw=0, zorder=1)
        ax.plot(sub[time], sub[estimate], color=cols[g], lw=T.LINE_PT, zorder=2, label=g)
    T.style(ax, xlab=xlab, ylab=ylab, title=title, grid="y")
    if group:
        T.top_legend(ax, [Line2D([], [], color=cols[g], lw=T.LINE_PT) for g in gl], [str(g) for g in gl])
    return ax


# ---- dumbbell ------------------------------------------------------------------------------
def dumbbell(data, label="label", value_a="value_a", value_b="value_b", labels=None, xlab="Value",
             ylab=None, journal=None, palette=None, title=None, ax=None, null=None):
    """BioMe panel_dumbbell: a grey (#B9B9B9) connector, the two ends as 2.1 points in the orange /
    purple pair, rows top-down in data order, legend top-left, optional null line (`null=`)."""
    ax, prof = setup(ax, journal, height_mm=max(40, 10 + 6 * len(data)))
    names = list(labels or (value_a, value_b))
    ca, cb_ = (list(palette)[:2] if palette else [T.ORANGE, T.PURPLE])
    y = np.arange(len(data))[::-1]
    if null is not None:
        ax.axvline(null, color=T.RULE, lw=T.gg(0.35), zorder=0)
    for yi, a, b in zip(y, data[value_a], data[value_b]):
        ax.plot([a, b], [yi, yi], color=T.SEGMENT, lw=T.gg(0.9), zorder=1, solid_capstyle="butt",
                gid="nature_dumbbell_segment")
    s = (2.1 * 1.9) ** 2
    ax.scatter(data[value_a], y, s=s, color=ca, lw=0, zorder=2)
    ax.scatter(data[value_b], y, s=s, color=cb_, lw=0, zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels(data[label].astype(str))
    ax.set_ylim(-0.7, len(data) - 0.3)
    T.style(ax, xlab=xlab, ylab=ylab, title=title, grid="y")
    h = [Line2D([], [], marker="o", ls="", color=c, ms=4) for c in (ca, cb_)]
    T.top_legend(ax, h, names)
    return ax


# ---- scatter with fit ----------------------------------------------------------------------
def scatter_fit(data, x="x", y="y", group=None, method="lm", ci=True, xlab=None, ylab=None, journal=None,
                palette=None, title=None, ax=None):
    """BioMe panel_scatter_fit: solid 1.2 points, a 0.4 fitted line per colour group, the CI band at
    CI_ALPHA (ci=True), legend on top, horizontal grey-93 grid. Fits come from the shared OLS /
    lowess helpers (figlib.panels.groups), so the statistics match the shared panel."""
    if method not in ("lm", "loess"):
        raise ValueError("method must be 'lm' or 'loess'")
    ax, prof = setup(ax, journal, height_mm=65)
    gl = levels(data[group]) if group else [None]
    cols = _colors(gl, palette)
    for g in gl:
        sub = (data if g is None else data[data[group] == g]).dropna(subset=[x, y])
        xv, yv = sub[x].to_numpy(float), sub[y].to_numpy(float)
        ax.scatter(xv, yv, s=(1.2 * 1.6) ** 2, color=cols[g], lw=0, zorder=2)
        grid = np.linspace(xv.min(), xv.max(), 100)
        fit, lo, hi = _lm(xv, yv, grid) if method == "lm" else _loess(xv, yv, grid, ci)
        if ci and lo is not None:
            ax.fill_between(grid, lo, hi, color=cols[g], alpha=T.CI_ALPHA, lw=0, zorder=1)
        ax.plot(grid, fit, color=cols[g], lw=T.gg(0.4) * 1.5, zorder=3)
    T.style(ax, xlab=xlab if xlab is not None else x, ylab=ylab if ylab is not None else y, title=title,
            grid="y")
    if group:
        T.top_legend(ax, [Line2D([], [], marker="o", ls="", color=cols[g], ms=3.5) for g in gl],
                     [str(g) for g in gl])
    return ax


# ---- box + dots ----------------------------------------------------------------------------
def boxdot(data, x="x", y="y", xlab=None, ylab=None, journal=None, palette=None, title=None, ax=None):
    """gotham box (Figure 1h style): boxes filled in the group colour (reference blue, then magenta),
    thin 0.5 lines, black median, no caps, no fliers, width 0.65; every observation as a small black
    jittered point."""
    ax, prof = setup(ax, journal, height_mm=65)
    xs = levels(data[x])
    cols = _colors(xs, palette, [T.DOWN, T.UP, T.ORANGE, T.PURPLE, T.TEAL])
    vals = [data.loc[data[x] == g, y].dropna().to_numpy(float) for g in xs]
    pos = np.arange(len(xs))
    bp = ax.boxplot(vals, positions=pos, widths=0.65, patch_artist=True, whis=1.5, showfliers=False,
                    medianprops=dict(color="black", lw=0.6), whiskerprops=dict(lw=0.5),
                    capprops=dict(lw=0, alpha=0), boxprops=dict(lw=0.5))
    for patch, g in zip(bp["boxes"], xs):
        patch.set_facecolor(cols[g]); patch.set_gid("nature_box")
    rng = np.random.default_rng(0)
    for v, p_ in zip(vals, pos):
        ax.scatter(p_ + rng.uniform(-0.12, 0.12, len(v)), v, s=2.5, c="black", lw=0, zorder=3)
    ax.set_xticks(pos)
    ax.set_xticklabels([str(g) for g in xs])
    ax.set_xlim(-0.6, len(xs) - 0.4)
    T.style(ax, xlab=xlab, ylab=ylab, title=title)
    return ax


# ---- bars with CI --------------------------------------------------------------------------
def bar_ci(data, x="x", estimate="estimate", lower="lower", upper="upper", group=None, xlab=None,
           ylab="Estimate", journal=None, palette=None, title=None, ax=None):
    """UKB_Optho bar with CI (build_auc_bar_with_ci): bars 0.7 wide dodged within 0.8, no outline,
    black 0.4 error bars with 0.2 caps, the fill legend to the right."""
    ax, prof = setup(ax, journal, height_mm=65)
    xs = levels(data[x])
    gl = levels(data[group]) if group else [None]
    cols = _colors(gl, palette)
    k = len(gl)
    bw = 0.7 / k if k > 1 else 0.7
    for j, g in enumerate(gl):
        sub = data if g is None else data[data[group] == g]
        sub = sub.set_index(x).reindex(xs)
        off = (j - (k - 1) / 2) * (0.8 / k) if k > 1 else 0
        pos = np.arange(len(xs)) + off
        est = sub[estimate].to_numpy(float)
        ax.bar(pos, est, width=bw, color=cols[g], lw=0, label=None if g is None else str(g), zorder=2,
               gid="nature_bar")
        err = np.vstack([est - sub[lower].to_numpy(float), sub[upper].to_numpy(float) - est])
        ax.errorbar(pos, est, yerr=err, fmt="none", ecolor="black", elinewidth=T.gg(0.4),
                    capsize=0.2 * bw / 0.7 * 10, capthick=T.gg(0.4), zorder=3)
    ax.set_xticks(np.arange(len(xs)))
    ax.set_xticklabels([str(v) for v in xs])
    T.style(ax, xlab=xlab, ylab=ylab, title=title)
    if group:
        T.legend(ax, [Patch(color=cols[g]) for g in gl], [str(g) for g in gl], loc="upper left",
                 bbox_to_anchor=(1.01, 1.0), handlelength=0.9)
    return ax


# ---- stacked composition (grotta) ----------------------------------------------------------
def grotta(data, group="group", category="category", proportion="proportion",
           legend_title="Score on the modified Rankin scale", value_labels=True,
           xlab="Percentage of patients", ylab=None, journal=None, palette=None, title=None, ax=None):
    """gotham stacked composition: one 100% bar per group (width 0.8, no outline), categories stacked
    bottom-up in order on a white-to-indigo ramp, translucent bands (alpha 0.35) with a dashed edge
    joining each category between neighbouring bars, ticks at 0, 50, 100, legend to the right.
    value_labels is ignored: the house rule puts no numbers on the bars (they go in the sidecar).
    xlab labels the percentage axis, which is vertical in this design."""
    ax, prof = setup(ax, journal, height_mm=60)
    gl, cats = levels(data[group]), levels(data[category])
    wide = data.pivot_table(index=group, columns=category, values=proportion, aggfunc="sum").reindex(
        index=gl, columns=cats).fillna(0)
    wide = wide.div(wide.sum(axis=1), axis=0)
    if palette:
        cols = T.group_colors(cats, palette)
    else:
        r = T.ramp(T.INDIGO, 100)
        cols = {c: r[int(round(i)) - 1] for c, i in zip(cats, np.linspace(15, 100, len(cats)))}
    width, xs, spans = 0.8, np.arange(len(gl)), {}
    for i, g in enumerate(gl):
        b = 0.0
        for c in cats:
            v = float(wide.loc[g, c])
            ax.bar(i, v, bottom=b, width=width, color=cols[c], lw=0, zorder=2)
            spans[(g, c)] = (b, b + v); b += v
    for i in range(len(gl) - 1):
        for c in cats:
            (a0, a1), (b0, b1) = spans[(gl[i], c)], spans[(gl[i + 1], c)]
            xl, xr = xs[i] + width / 2, xs[i + 1] - width / 2
            ax.add_patch(Polygon([[xl, a0], [xr, b0], [xr, b1], [xl, a1]], fc=cols[c], alpha=0.35, lw=0,
                                 gid="nature_connect_band"))
            ax.plot([xl, xr], [a0, b0], ls=(0, (2, 1.5)), lw=0.4, c=T.ANNOTATION)
    ax.set_xticks(xs)
    ax.set_xticklabels([str(g) for g in gl])
    ax.set_xlim(-0.6, len(gl) - 0.4)
    ax.set_ylim(0, 1.02)
    ax.set_yticks([0, 0.5, 1.0])
    ax.set_yticklabels(["0", "50", "100"])
    T.style(ax, xlab=ylab, ylab=xlab, title=title)
    h = [Patch(color=cols[c]) for c in reversed(cats)]
    leg = T.legend(ax, h, [str(c) for c in reversed(cats)], loc="upper left", bbox_to_anchor=(1.02, 1.0),
                   labelspacing=0.25, handlelength=0.9)
    if legend_title:
        leg.set_title(legend_title, prop={"size": T.TICK_PT})
        leg._legend_box.align = "left"
    return ax
