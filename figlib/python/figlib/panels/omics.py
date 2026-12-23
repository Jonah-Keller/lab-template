"""Volcano and clustered heatmap.

volcano adapted from ~/KundishoraLab/figure-templates/figkit/plots/volcano.py (data-derived P
floor, symmetric x axis, labels placed last) and nejm_plots/scatter.py (plot_volcano); heatmap
from figkit/plots/heatmap.py (5th/95th percentile limits, NaN shown grey, symmetric diverging
scale) (2026-12-03). Changes: colours come from the profile; clustering with scipy; labels are
offset by rank instead of adjustText (not a dependency).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ._common import cmap, finish, lw, marker_area, pal, setup


def volcano(data, effect="effect", p="p", label=None, fdr=None, n_label=10, thresholds=(0.05, 1),
            xlab="Effect (log2 fold change)", ylab="-log10 P", journal=None, palette=None,
            title=None, ax=None):
    """Effect vs -log10 P. A point is significant when its P (or `fdr` column, if given) is below
    thresholds[0] and |effect| >= thresholds[1]. The n_label most significant are labelled
    from the `label` column."""
    ax, prof = setup(ax, journal)
    up_c, dn_c = (palette or [pal(prof, "primary"), pal(prof, "secondary")])[:2]
    d = data.dropna(subset=[effect, p]).copy()
    nonzero = d.loc[d[p] > 0, p]
    floor = float(nonzero.min()) * 0.5 if len(nonzero) else 1e-300
    d["_y"] = -np.log10(d[p].clip(lower=floor))
    q = d[fdr] if fdr else d[p]
    sig = (q < thresholds[0]) & (d[effect].abs() >= thresholds[1])
    up, dn = sig & (d[effect] > 0), sig & (d[effect] < 0)
    s = marker_area(prof, 0.55)
    ax.scatter(d.loc[~sig, effect], d.loc[~sig, "_y"], s=s, color=pal(prof, "neutral"), lw=0,
               alpha=0.5, rasterized=True, zorder=1)
    ax.scatter(d.loc[up, effect], d.loc[up, "_y"], s=s, color=up_c, lw=0, rasterized=True, zorder=2)
    ax.scatter(d.loc[dn, effect], d.loc[dn, "_y"], s=s, color=dn_c, lw=0, rasterized=True, zorder=2)
    ref = dict(color=pal(prof, "neutral"), lw=lw(prof, 0.8), ls=(0, (2, 2)), zorder=0)
    if fdr is None:
        ax.axhline(-np.log10(thresholds[0]), **ref)
    ax.axvline(thresholds[1], **ref)
    ax.axvline(-thresholds[1], **ref)
    m = float(np.nanmax(np.abs(d[effect]))) * 1.08
    ax.set_xlim(-m, m)
    ax.set_ylim(0, float(d["_y"].max()) * 1.08)
    if label and n_label:
        d["_score"] = d[effect].abs() * d["_y"]
        top = d[sig].nlargest(n_label, "_score").sort_values("_y", ascending=False)
        texts = []
        for _, r in top.iterrows():
            right = r[effect] > 0
            if abs(r[effect]) > 0.6 * m:            # extreme points: label toward the centre
                right = not right
            texts.append(ax.annotate(str(r[label]), (r[effect], r["_y"]),
                                     xytext=(3 if right else -3, 0), textcoords="offset points",
                                     ha="left" if right else "right", va="center",
                                     fontsize=prof["base_size"] * 0.85,
                                     color=up_c if r[effect] > 0 else dn_c))
        _repel(ax, texts)
    return finish(ax, prof, xlab=xlab, ylab=ylab, title=title)


def _repel(ax, texts, max_iter=30, up=False):
    """Nudge labels down, or up (in points), until no two overlap; enough for a dozen labels."""
    fig = ax.figure
    r = fig.canvas.get_renderer()
    placed = []
    for t in texts:
        for _ in range(max_iter):
            bb = t.get_window_extent(r)
            hit = next((p for p in placed if bb.overlaps(p)), None)
            if hit is None:
                break
            dx, dy = t.get_position()
            shift = hit.y1 - bb.y0 + 1 if up else -(bb.y1 - hit.y0 + 1)
            t.set_position((dx, dy + shift * 72 / fig.dpi))
        placed.append(t.get_window_extent(r))


def _order(m, axis):
    from scipy.cluster.hierarchy import leaves_list, linkage
    a = m if axis == 0 else m.T
    if a.shape[0] < 3:
        return np.arange(a.shape[0])
    filled = np.where(np.isfinite(a), a, np.nanmean(a))
    return leaves_list(linkage(filled, method="average", metric="euclidean"))


def heatmap(data, cluster_rows=True, cluster_cols=True, diverging=True, legend_title="",
            xlab=None, ylab=None, journal=None, palette=None, title=None, ax=None,
            vmin=None, vmax=None):
    """A rows x columns matrix (DataFrame; index and columns become labels). `data` is the
    matrix. diverging=True centres the scale on 0 (secondary - white - primary)."""
    ax, prof = setup(ax, journal, height_mm=80)
    df = pd.DataFrame(data).astype(float)
    arr = df.to_numpy()
    r = _order(arr, 0) if cluster_rows else np.arange(arr.shape[0])
    c = _order(arr, 1) if cluster_cols else np.arange(arr.shape[1])
    df = df.iloc[r, c]
    arr = df.to_numpy()
    if vmin is None or vmax is None:
        lo, hi = np.nanpercentile(arr, [5, 95])
        if diverging:
            lim = max(abs(lo), abs(hi))
            lo, hi = -lim, lim
        vmin = lo if vmin is None else vmin
        vmax = hi if vmax is None else vmax
    cm = cmap(prof, diverging) if palette is None else palette
    if hasattr(cm, "with_extremes"):
        cm = cm.with_extremes(bad=pal(prof, "light_neutral"))
    im = ax.imshow(np.ma.masked_invalid(arr), cmap=cm, vmin=vmin, vmax=vmax, aspect="auto",
                   interpolation="none", rasterized=arr.size > 5000)
    fs = prof["base_size"]
    ax.set_xticks(range(df.shape[1]))
    ax.set_xticklabels([str(v) for v in df.columns], rotation=90, fontsize=fs * 0.85)
    ax.set_yticks(range(df.shape[0]))
    ax.set_yticklabels([str(v) for v in df.index], fontsize=fs * 0.85)
    finish(ax, prof, xlab=xlab, ylab=ylab, title=title, open_axes=False)
    ax.tick_params(length=0, labelsize=fs * 0.85)
    for sp in ax.spines.values():
        sp.set_visible(False)
    cb = ax.figure.colorbar(im, ax=ax, fraction=0.05, shrink=0.5, aspect=12, pad=0.02)
    cb.outline.set_linewidth(lw(prof))
    cb.ax.tick_params(labelsize=fs, width=lw(prof), length=2)
    if legend_title:
        cb.set_label(legend_title, fontsize=fs)
    ax._figlib_colorbar = cb
    return ax
