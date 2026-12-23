"""Dot plot, embedding and spatial map: the single-cell and pathway panels.

Adapted from the gcSVD figure code, ~/ELab/CADASIL-principal/analysis (2026-12-22): dotplot from
figure1_signature/11-principal/53_fig2_scrna_slots.py (gene x cell type, size = % expressing,
colour = log fold change) and helpers/pathway_dotplot.py (numeric x); embedding from
helpers/umap_style.py (grey layer first, 10th-90th percentile colour limits). spatial_map draws the
cell fields of 11-principal/minerva/34ag_orion_tissue_fields.py. Changes: colours and sizes come from
the profile; contract arguments; no reading or saving.
"""
from __future__ import annotations

import matplotlib.patheffects as pe
import numpy as np
import pandas as pd
from matplotlib.colors import Normalize

from ._common import (blank, cat_colors, cmap, colorbar, dot, finish, legend, levels, lw, pal, point_cmap,
                      setup, size_legend, sizes, tint)


def dotplot(data, x="x", y="y", size="size", color="color", sig=None, alpha=0.05, diverging=True,
            size_title="", color_title="", xlab=None, ylab=None, journal=None, palette=None,
            title=None, ax=None):
    """Dots at x (groups, or a number such as fold enrichment) by y (genes, pathways); area = `size`,
    colour = `color`. Dots with `sig` < alpha get a dark outline."""
    ax, prof = setup(ax, journal, height_mm=80)
    d = data.dropna(subset=[x, y, size, color])
    ylv = levels(d[y])
    yy = d[y].map({v: len(ylv) - 1 - i for i, v in enumerate(ylv)}).to_numpy(float)
    numeric = pd.api.types.is_numeric_dtype(d[x])
    fs = prof["base_size"]
    if numeric:
        xx = d[x].to_numpy(float)
        ax.margins(x=0.12)
    else:
        xlv = levels(d[x])
        xx = d[x].map({v: i for i, v in enumerate(xlv)}).to_numpy(float)
        ax.set_xlim(-0.6, len(xlv) - 0.4)
        ax.set_xticks(range(len(xlv)))
        ax.set_xticklabels([str(v) for v in xlv], rotation=45, ha="right", rotation_mode="anchor")
    c = d[color].to_numpy(float)
    m = float(np.max(np.abs(c))) or 1.0
    norm = Normalize(-m, m) if diverging else Normalize(min(0.0, float(c.min())), float(c.max()) or 1.0)
    smax = dot(prof, 1.1)
    out = (d[sig].to_numpy(float) < alpha) if sig else np.zeros(len(d), bool)
    sc = ax.scatter(xx, yy, s=sizes(d[size], smax), c=c, norm=norm,
                    cmap=cmap(prof, diverging) if palette is None else palette,
                    edgecolors=["black" if o else pal(prof, "light_neutral") for o in out],
                    linewidths=np.where(out, lw(prof, 1.2), lw(prof, 0.5)), zorder=3)
    ax.set_ylim(-0.6, len(ylv) - 0.4)
    ax.set_yticks(range(len(ylv)))
    ax.set_yticklabels([str(v) for v in ylv[::-1]])
    size_legend(ax, prof, d[size], smax, size_title)
    colorbar(ax, prof, sc, color_title)
    finish(ax, prof, xlab=xlab, ylab=ylab)
    if title:
        ax.set_title(title, fontsize=prof["title_size"], fontweight="bold", pad=fs * 3.5)
    return ax


def _points(ax, prof, d, x, y, color, size, palette, label, color_title, default):
    """Shared layer: grey cells first, then the coloured ones."""
    s = size if size is not None else default
    kw = dict(s=s, lw=0, rasterized=True)
    grey = tint(pal(prof, "neutral"), 0.6)
    if color is None:
        ax.scatter(d[x], d[y], color=pal(prof, "neutral"), **kw)
        return
    if pd.api.types.is_numeric_dtype(d[color]):
        v = d[color].to_numpy(float)
        signed = np.nanmin(v) < 0
        on = np.isfinite(v) & (signed | (v > 0))
        ax.scatter(d.loc[~on, x], d.loc[~on, y], color=grey, zorder=1, **kw)
        if not on.any():
            return
        if signed:
            m = float(np.quantile(np.abs(v[on]), 0.9)) or 1.0
            norm = Normalize(-m, m, clip=True)
        else:
            lo, hi = np.quantile(v[on], [0.1, 0.9])
            norm = Normalize(lo, hi if hi > lo else lo + 1e-9, clip=True)
        o = np.flatnonzero(on)[np.argsort(np.abs(v[on]), kind="stable")]       # highest values on top
        sc = ax.scatter(d[x].to_numpy()[o], d[y].to_numpy()[o], c=v[o], norm=norm, zorder=2,
                        cmap=point_cmap(prof, signed, palette), **kw)
        colorbar(ax, prof, sc, color_title)
        return
    lv = levels(d[color])
    cols = cat_colors(prof, lv, palette)
    miss = d[color].isna()
    ax.scatter(d.loc[miss, x], d.loc[miss, y], color=grey, zorder=1, **kw)
    ok = d[~miss]
    o = np.random.default_rng(42).permutation(len(ok))          # no group is always drawn on top
    ax.scatter(ok[x].to_numpy()[o], ok[y].to_numpy()[o], c=[cols[v] for v in ok[color].to_numpy()[o]],
               zorder=2, **kw)
    if label:
        for v in lv:
            g = ok[ok[color] == v]
            ax.text(g[x].median(), g[y].median(), str(v), ha="center", va="center", zorder=4,
                    fontsize=prof["base_size"], path_effects=[pe.withStroke(linewidth=2, foreground="white")])
    else:
        h = [ax.scatter([], [], s=dot(prof, 0.7), color=cols[v], lw=0) for v in lv]
        leg = legend(ax, prof, h, [str(v) for v in lv], loc="center left", bbox_to_anchor=(1.0, 0.5),
                     title=color_title or None, handletextpad=0.3)
        leg.get_title().set_fontsize(prof["base_size"])


def embedding(data, x="umap1", y="umap2", color=None, label=True, point_size=None, color_title="",
              xlab="UMAP 1", ylab="UMAP 2", journal=None, palette=None, title=None, ax=None):
    """Cells in two dimensions, coloured by a group or a number. point_size is an area in pt^2."""
    ax, prof = setup(ax, journal, height_mm=75)
    d = data.dropna(subset=[x, y])
    _points(ax, prof, d, x, y, color, point_size, palette, label, color_title, dot(prof, 0.2))
    ax.set_aspect("equal")
    blank(ax)
    return finish(ax, prof, xlab=xlab, ylab=ylab, title=title, open_axes=False)


def spatial_map(data, x="x", y="y", color=None, scale_bar=None, unit="\u00b5m", flip_y=True,
                point_size=None, color_title="", xlab=None, ylab=None, journal=None, palette=None,
                title=None, ax=None):
    """Cells at their tissue position, x and y on one scale. scale_bar is a length in units of x."""
    ax, prof = setup(ax, journal, height_mm=80)
    d = data.dropna(subset=[x, y])
    _points(ax, prof, d, x, y, color, point_size, palette, False, color_title, dot(prof, 0.3))
    x0, x1, y0, y1 = d[x].min(), d[x].max(), d[y].min(), d[y].max()
    pad = 0.02 * max(x1 - x0, y1 - y0)
    lo, hi = y0 - pad, y1 + pad
    if scale_bar:
        down = 1 if flip_y else -1                   # the side of the map that ends up below it
        yb = (y1 if flip_y else y0) + down * 2.5 * pad
        ax.plot([x0, x0 + scale_bar], [yb, yb], color="black", lw=lw(prof, 2.5), solid_capstyle="butt")
        ax.text(x0 + scale_bar + pad, yb, f"{scale_bar:g} {unit}", ha="left", va="center",
                fontsize=prof["base_size"])
        lo, hi = min(lo, yb - 1.5 * pad), max(hi, yb + 1.5 * pad)
    ax.set_xlim(x0 - pad, x1 + pad)
    ax.set_ylim((hi, lo) if flip_y else (lo, hi))
    ax.set_aspect("equal")
    blank(ax)
    return finish(ax, prof, xlab=xlab, ylab=ylab, title=title, open_axes=False)
