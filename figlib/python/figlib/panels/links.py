"""Network, UpSet and Sankey plots.

Adapted from the gcSVD figure code, ~/ELab/CADASIL-principal/analysis/figure1_signature (2026-12-22):
network from 03-biological-annotation/ppi_helpers/ppi_network_plots.py (circular network, link width =
score); upset from 11-principal/90_ismms_run_cohort_upset.py; sankey from
03-biological-annotation/10_tf_hierarchy.py (_draw_ribbon). Changes: one axes per panel, so they compose;
any number of Sankey stages; small counts can be masked (min_cell); colours come from the profile.
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from matplotlib.collections import LineCollection
from matplotlib.colors import Normalize

from ._common import (blank, cat_colors, cmap, colorbar, dot, finish, legend, levels, lw, masked,
                      pal, setup, sizes, tint)


def network(data, source="source", target="target", weight=None, nodes=None, node="node",
            node_color=None, node_size=None, layout="circle", color_title="", xlab=None, ylab=None,
            journal=None, palette=None, title=None, ax=None):
    """Links between named nodes. `nodes` (one row per node) sets the order, colour, size and, with
    layout="xy", the position."""
    ax, prof = setup(ax, journal, height_mm=90)
    e = data.dropna(subset=[source, target])
    if nodes is None:
        nodes = pd.DataFrame({node: pd.unique(e[[source, target]].to_numpy().ravel())})
    ids = nodes[node].tolist()
    unknown = set(e[source]) | set(e[target])
    unknown -= set(ids)
    if unknown:
        raise ValueError(f"network: {len(unknown)} linked node(s) are not in `nodes`")
    n = len(ids)
    if layout == "circle":
        a = np.pi / 2 - 2 * np.pi * np.arange(n) / n            # clockwise from the top
        xy = np.c_[np.cos(a), np.sin(a)]
    elif layout == "xy":
        xy = nodes[["x", "y"]].to_numpy(float)
        xy = (xy - (xy.max(0) + xy.min(0)) / 2) / (np.ptp(xy, axis=0).max() / 2 or 1)
    else:
        raise ValueError('network: layout must be "circle" or "xy"')
    at = dict(zip(ids, xy))
    w = e[weight].to_numpy(float) if weight else np.ones(len(e))
    ax.add_collection(LineCollection([(at[s], at[t]) for s, t in zip(e[source], e[target])],
                                     linewidths=lw(prof) * (0.5 + 2 * w / (w.max() if len(w) else 1)),
                                     colors=[pal(prof, "neutral")], alpha=0.45, zorder=1))
    if node_size:
        sz = nodes[node_size].to_numpy(float)
    else:
        links = pd.concat([e[source], e[target]]).value_counts()
        sz = nodes[node].map(links).fillna(0).to_numpy(float)
    smax = dot(prof, 1.3)
    area = np.maximum(sizes(sz, smax), 0.12 * smax)
    kw = dict(s=area, edgecolors="white", linewidths=lw(prof), zorder=2)
    if node_color is None:
        ax.scatter(xy[:, 0], xy[:, 1], color=(list(palette) if palette else [pal(prof, "primary")])[0], **kw)
    elif pd.api.types.is_numeric_dtype(nodes[node_color]):
        v = nodes[node_color].to_numpy(float)
        m = float(np.nanmax(np.abs(v))) or 1.0
        sc = ax.scatter(xy[:, 0], xy[:, 1], c=v, norm=Normalize(-m, m),
                        cmap=cmap(prof) if palette is None else palette, **kw)
        colorbar(ax, prof, sc, color_title)
    else:
        lv = levels(nodes[node_color])
        cols = cat_colors(prof, lv, palette)
        ax.scatter(xy[:, 0], xy[:, 1], c=[cols.get(v, pal(prof, "neutral")) for v in nodes[node_color]], **kw)
        h = [ax.scatter([], [], s=dot(prof, 0.7), color=cols[v], lw=0) for v in lv]
        leg = legend(ax, prof, h, [str(v) for v in lv], loc="upper center", bbox_to_anchor=(0.5, 0.0),
                     ncol=min(3, len(lv)), title=color_title or None, handletextpad=0.3, columnspacing=1.0)
        leg.get_title().set_fontsize(prof["base_size"])
    fs = prof["base_size"] * 0.9
    for name, (px, py), s in zip(ids, xy, area):
        gap = np.sqrt(s) / 2 + 2
        if layout == "circle":
            ang = np.degrees(np.arctan2(py, px))
            left = px < -1e-9
            ax.annotate(str(name), (px, py), xytext=(gap * px, gap * py), textcoords="offset points",
                        rotation=ang + 180 if left else ang, rotation_mode="anchor", va="center",
                        ha="right" if left else "left", fontsize=fs)
        else:
            ax.annotate(str(name), (px, py), xytext=(0, gap), textcoords="offset points", ha="center",
                        va="bottom", fontsize=fs)
    lim = 1.4 if layout == "circle" else 1.15
    ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim)
    ax.set_aspect("equal")
    blank(ax)
    return finish(ax, prof, xlab=xlab, ylab=ylab, title=title, open_axes=False)


def _combinations(data, sets):
    """Rows per exact combination of sets, largest first (ties in set order)."""
    m = data[sets].fillna(0).astype(int).clip(0, 1)
    c = m[m.sum(axis=1) > 0].value_counts().rename("n").reset_index()
    return c.sort_values(["n"] + sets, ascending=False, kind="stable").reset_index(drop=True)


def upset(data, sets=None, n_max=15, min_cell=None, xlab=None, ylab="Count", journal=None, palette=None,
          title=None, ax=None):
    """Bars = rows in exactly that combination of sets; dots below show the combination."""
    ax, prof = setup(ax, journal, height_mm=80, layout="double")
    if sets is None:
        sets = [c for c in data.columns if data[c].dropna().isin([0, 1]).all()]
    sets = list(sets)
    c = _combinations(data, sets)
    if len(c) > n_max:
        warnings.warn(f"upset: {len(c) - n_max} smaller combinations are not shown (n_max={n_max})")
        c = c.head(n_max)
    text, drawn = zip(*[masked(n, min_cell) for n in c["n"]])
    col = (list(palette) if palette else [pal(prof, "primary")])[0]
    top, k = max(drawn), len(c)
    step = 0.13 * top                                          # height of one set row
    row = {s: -step * (i + 0.9) for i, s in enumerate(sets)}
    hidden = [t.startswith("<") for t in text]
    ax.bar(range(k), drawn, width=0.65, lw=0, color=[tint(col, 0.6) if h else col for h in hidden], zorder=2)
    fs = prof["base_size"]
    for i, (t, v) in enumerate(zip(text, drawn)):
        ax.annotate(t, (i, v), xytext=(0, 1.5), textcoords="offset points", ha="center", va="bottom", fontsize=fs)
    s = dot(prof, 0.7)
    for i, r in c.iterrows():
        on = [row[v] for v in sets if r[v]]
        off = [row[v] for v in sets if not r[v]]
        ax.scatter([i] * len(off), off, s=s, color=pal(prof, "light_neutral"), lw=0, zorder=2)
        ax.scatter([i] * len(on), on, s=s, color="black", lw=0, zorder=3)
        if len(on) > 1:
            ax.plot([i, i], [min(on), max(on)], color="black", lw=lw(prof, 1.5), zorder=3)
    from matplotlib.ticker import MaxNLocator
    ticks = [t for t in MaxNLocator(4, integer=True).tick_values(0, top) if 0 <= t <= top]
    finish(ax, prof, xlab=xlab, title=title)
    ax.set_yticks(ticks + [row[v] for v in sets])
    ax.set_yticklabels([f"{int(t):,}" for t in ticks] + [str(v) for v in sets])
    for tick in ax.yaxis.get_major_ticks()[len(ticks):]:
        tick.tick1line.set_visible(False)
    ax.set_xticks([])
    ax.set_xlim(-0.7, k - 0.3)
    ax.set_ylim(-step * (len(sets) + 0.4), top * 1.12)
    ax.spines["bottom"].set_visible(False)
    ax.spines["left"].set_bounds(0, top)
    if ylab:
        ax.set_ylabel(ylab, fontsize=fs, y=(top / 2 + step * (len(sets) + 0.4)) / (top * 1.12 + step * (len(sets) + 0.4)))
    return ax


def sankey(data, stages=("source", "target"), value="value", show_n=True, min_cell=None, xlab=None,
           ylab=None, journal=None, palette=None, title=None, ax=None):
    """Flows between consecutive `stages`; ribbons take the colour of the group they leave."""
    ax, prof = setup(ax, journal, height_mm=70)
    stages = list(stages)
    if len(stages) < 2:
        raise ValueError("sankey: give at least two stages")
    d = data.dropna(subset=stages + [value])
    lv = {s: levels(d[s]) for s in stages}
    cols = cat_colors(prof, list(dict.fromkeys(v for s in stages for v in lv[s])), palette)
    links = []
    for a, b in zip(stages, stages[1:]):
        t = d.groupby([a, b], sort=False, observed=True)[value].sum()
        links.append({(u, v): masked(t[(u, v)], min_cell)[1] for u in lv[a] for v in lv[b]
                      if (u, v) in t.index and t[(u, v)] > 0})
    height = {}
    for i, s in enumerate(stages):
        for v in lv[s]:
            out = sum(h for (u, _), h in links[i].items() if u == v) if i < len(links) else 0
            into = sum(h for (_, w), h in links[i - 1].items() if w == v) if i else 0
            height[i, v] = max(out, into)
    total = max(sum(height[i, v] for v in lv[s]) for i, s in enumerate(stages))
    gap, wide = 0.06 * total, 0.05
    top, tallest = {}, max(sum(height[i, v] for v in lv[s]) + gap * (len(lv[s]) - 1) for i, s in enumerate(stages))
    fs = prof["base_size"]
    for i, s in enumerate(stages):
        y = tallest - (tallest - sum(height[i, v] for v in lv[s]) - gap * (len(lv[s]) - 1)) / 2
        n_of = d.groupby(s, observed=True)[value].sum()
        for v in lv[s]:
            h = height[i, v]
            top[i, v] = y
            ax.fill_between([i - wide, i + wide], y - h, y, color=cols[v], lw=0, zorder=3)
            txt = f"{v}\n{masked(n_of[v], min_cell)[0]}" if show_n else str(v)
            left = i == 0
            ax.text(i - wide - 0.03 if left else i + wide + 0.03, y - h / 2, txt, va="center",
                    ha="right" if left else "left", fontsize=fs, linespacing=1.1, zorder=4)
            y -= h + gap
        ax.text(i, tallest + 0.03 * total, s, ha="center", va="bottom", fontsize=fs, fontweight="bold")
    t = np.linspace(0, 1, 60)
    ease = 3 * t ** 2 - 2 * t ** 3
    for i, link in enumerate(links):
        used_l = {v: top[i, v] for v in lv[stages[i]]}
        used_r = {v: top[i + 1, v] for v in lv[stages[i + 1]]}
        for (u, v), h in link.items():
            y = used_l[u] + (used_r[v] - used_l[u]) * ease
            ax.fill_between(i + wide + t * (1 - 2 * wide), y - h, y, color=cols[u], alpha=0.35, lw=0, zorder=1)
            used_l[u] -= h
            used_r[v] -= h
    ax.set_xlim(-0.45, len(stages) - 1 + 0.45)
    ax.set_ylim(-0.02 * total, tallest + 0.12 * total)
    blank(ax)
    return finish(ax, prof, xlab=xlab, ylab=ylab, title=title, open_axes=False)
