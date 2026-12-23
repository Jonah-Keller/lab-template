"""Lollipop and Manhattan plots.

Adapted from the gcSVD figure code, ~/ELab/CADASIL-principal/analysis (2026-12-22): lollipop from
figure2_brain_corroboration/02-scrnaseq/18_figure3_local.R (stem to 0, point size = cells);
manhattan from ukb/04_gwas_mr/03_visualize_gwas.py (capped -log10 P, alternating chromosomes, one
label per 5 Mb locus). Changes: horizontal lollipop, significance as a filled point instead of stars;
chromosome lengths come from the data; colours and sizes come from the profile.
"""
from __future__ import annotations

import numpy as np

from ._common import dot, finish, lw, pal, setup, size_legend, sizes, tint
from .omics import _repel


def lollipop(data, label="label", value="value", size=None, sig=None, alpha=0.05, sort=True,
             size_title="", xlab=None, ylab=None, journal=None, palette=None, title=None, ax=None):
    """One stem per label from 0 to `value`, largest on top. Filled = `sig` < alpha, open = not."""
    ax, prof = setup(ax, journal, height_mm=65)
    d = data.dropna(subset=[label, value])
    d = d.sort_values(value, kind="stable") if sort else d.iloc[::-1]
    up, dn = (palette or [pal(prof, "primary"), pal(prof, "secondary")])[:2]
    v, yy = d[value].to_numpy(float), np.arange(len(d))
    cols = [up if t >= 0 else dn for t in v]
    fill = (d[sig].to_numpy(float) < alpha) if sig else np.ones(len(d), bool)
    smax = dot(prof, 1.0)
    ax.hlines(yy, 0, v, colors=cols, lw=lw(prof, 1.5), zorder=1)
    ax.axvline(0, color="black", lw=lw(prof), zorder=1)
    ax.scatter(v, yy, s=sizes(d[size], smax) if size else dot(prof, 0.7), zorder=3,
               c=[c if f else "white" for c, f in zip(cols, fill)], edgecolors=cols, linewidths=lw(prof, 1.2))
    ax.set_yticks(yy)
    ax.set_yticklabels([str(t) for t in d[label]])
    ax.set_ylim(-0.7, len(d) - 0.3)
    ax.margins(x=0.1)
    if size:
        size_legend(ax, prof, d[size], smax, size_title)
    finish(ax, prof, xlab=xlab, ylab=ylab)
    if title:
        ax.set_title(title, fontsize=prof["title_size"], fontweight="bold",
                     pad=prof["base_size"] * (3.5 if size else 0.8))
    return ax


def _chrom_order(values):
    """1..22 in number order, then X, Y, MT; a leading "chr" is dropped."""
    s = values.astype(str).str.replace("^chr", "", regex=True).str.replace(r"\.0$", "", regex=True)
    rank = {"X": 1001, "Y": 1002, "M": 1003, "MT": 1003}
    key = lambda c: (int(c) if c.isdigit() else rank.get(c.upper(), 2000), c)
    return s, sorted(s.unique(), key=key)


def manhattan(data, chrom="chrom", pos="pos", p="p", label=None, gws=5e-8, suggestive=1e-5, cap=30,
              clump_mb=5, xlab="Chromosome", ylab=None, journal=None, palette=None, title=None, ax=None):
    """-log10 P along the genome; `pos` in base pairs. Dashed line = gws, dotted = suggestive."""
    ax, prof = setup(ax, journal, height_mm=65, layout="double")
    d = data.dropna(subset=[chrom, pos, p]).copy()
    d["_c"], order = _chrom_order(d[chrom])
    length = d.groupby("_c")[pos].max()
    start, at = {}, 0.0
    for c in order:
        start[c], at = at, at + float(length[c])
    d["_x"] = d["_c"].map(start) + d[pos]
    d["_y"] = -np.log10(d[p].astype(float).clip(lower=10.0 ** -cap))
    two = (palette or [pal(prof, "secondary"), tint(pal(prof, "secondary"), 0.45)])[:2]
    parity = d["_c"].map({c: i % 2 for i, c in enumerate(order)}).to_numpy()
    for k in (0, 1):
        g = d[parity == k]
        ax.scatter(g["_x"], g["_y"], s=dot(prof, 0.25), color=two[k], lw=0, rasterized=True, zorder=2)
    for t, ls in ((gws, (0, (4, 2))), (suggestive, (0, (1, 2)))):
        if t:
            ax.axhline(-np.log10(t), color=pal(prof, "neutral"), lw=lw(prof, 0.8), ls=ls, zorder=1)
    ax.set_xlim(-0.01 * at, 1.01 * at)
    ax.set_ylim(0, max(float(d["_y"].max()), -np.log10(gws) if gws else 0) * 1.15)
    ticks, last = [], -np.inf
    for c in order:                                  # leave out names that would touch the previous one
        mid = start[c] + float(length[c]) / 2
        if mid - last >= 0.026 * at:
            ticks.append((mid, c)); last = mid
    ax.set_xticks([t for t, _ in ticks])
    ax.set_xticklabels([c for _, c in ticks])
    finish(ax, prof, xlab=xlab, title=title,
           ylab=ylab or ("\u2212log10 p" if prof.get("p_format") == "jns" else "\u2212log10 P"))
    if label and gws:
        texts = []
        for _, r in top_loci(d, label, p, gws, clump_mb, pos).iterrows():
            texts.append(ax.annotate(str(r[label]), (r["_x"], r["_y"]), xytext=(0, 3), ha="center",
                                     va="bottom", textcoords="offset points", fontsize=prof["base_size"]))
        _repel(ax, texts, up=True)
    return ax


def top_loci(d, label, p, gws, clump_mb, pos):
    """The most significant named hit of each locus: hits within clump_mb of a kept hit are dropped."""
    hits = d[(d[p].astype(float) < gws) & d[label].notna() & (d[label].astype(str).str.strip() != "")]
    kept = []
    for i, r in hits.sort_values(p, key=lambda s: s.astype(float), kind="stable").iterrows():
        if all(r["_c"] != k["_c"] or abs(r[pos] - k[pos]) >= clump_mb * 1e6 for k in kept):
            kept.append(r)
    return hits.loc[[k.name for k in kept]]
