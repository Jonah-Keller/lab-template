"""Trajectories over time, Grotta (ordinal) bars and the CONSORT / cohort flow diagram.

trajectory adapted from ~/KundishoraLab/figure-templates/nejm_plots/estimates.py
(plot_trajectory); grotta from nejm_plots/grotta.py (plot_grotta, mrs_legend: stacked bars,
dashed connectors, white labels on dark segments); consort is a compact rewrite of the idea in
nejm_plots/consort.py (main column with exclusion boxes to the side) (2026-12-03).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, to_hex
from matplotlib.patches import Patch

from ._common import colors, finish, legend, levels, lw, pal, setup


def trajectory(data, time="time", estimate="estimate", lower="lower", upper="upper",
               group="group", markers=True, xlab="Time",
               ylab="Estimate (95% CI)", journal=None, palette=None, title=None, ax=None):
    """Mean (or model estimate) over time with a 95% CI band, one line per group."""
    ax, prof = setup(ax, journal)
    gl = levels(data[group])
    cmap_ = colors(prof, palette, gl)
    for g in gl:
        d = data[data[group] == g].sort_values(time)
        c = cmap_[g]
        ax.fill_between(d[time], d[lower], d[upper], color=c, alpha=prof["ci_alpha"], lw=0)
        ax.plot(d[time], d[estimate], color=c, lw=lw(prof, 2.2), label=str(g),
                marker="o" if markers else None, ms=prof["point_size"] * 1.8)
    ax.set_xticks(sorted(pd.unique(data[time])))
    finish(ax, prof, xlab=xlab, ylab=ylab, title=title)
    legend(ax, prof, loc="best")
    return ax


def grotta_colors(prof, k):
    """k colours from light_neutral to accent (a sequential ramp from the profile)."""
    ramp = LinearSegmentedColormap.from_list("grotta", [pal(prof, "light_neutral"),
                                                        pal(prof, "accent")])
    return [to_hex(ramp(i / max(k - 1, 1))) for i in range(k)]


def grotta(data, group="group", category="category", proportion="proportion",
           legend_title="Score on the modified Rankin scale",
           value_labels=True, xlab="Percentage of patients", ylab=None, journal=None,
           palette=None, title=None, ax=None):
    """Stacked horizontal bars of an ordinal outcome by group (first group on top), with dashed
    connectors between matching category boundaries. Proportions summing to 1 are shown as %."""
    ax, prof = setup(ax, journal, height_mm=50)
    gl, cats = levels(data[group]), sorted(pd.unique(data[category]))
    wide = data.pivot_table(index=group, columns=category, values=proportion, aggfunc="sum")
    wide = wide.reindex(index=gl, columns=cats).fillna(0).to_numpy(float)
    if np.allclose(wide.sum(1), 1, atol=0.05):
        wide = wide * 100
    cols = list(palette) if palette else grotta_colors(prof, len(cats))
    G, K = wide.shape
    ys = np.arange(G)[::-1].astype(float)
    cum = np.cumsum(wide, axis=1)
    left = cum - wide
    h = 0.6
    fs = prof["base_size"]
    for g in range(G):
        for k in range(K):
            ax.barh(ys[g], wide[g, k], left=left[g, k], height=h, color=cols[k], lw=0, zorder=2)
            if value_labels and wide[g, k] >= 4:
                ax.text(left[g, k] + wide[g, k] / 2, ys[g], f"{wide[g, k]:.0f}", ha="center",
                        va="center", fontsize=fs * 0.9, zorder=3,
                        color="white" if k >= K * 0.55 else "black")
    for g in range(G - 1):
        y_top, y_bot = ys[g] - h / 2, ys[g + 1] + h / 2
        for k in range(K - 1):
            ax.plot([cum[g, k], cum[g + 1, k]], [y_top, y_bot], color="black", lw=lw(prof),
                    ls=(0, (3, 2)), zorder=1)
    ax.set_yticks(ys)
    ax.set_yticklabels([str(v) for v in gl])
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, 100)
    ax.set_ylim(ys[-1] - 0.6, ys[0] + 0.6)
    ax.set_xticks(range(0, 101, 20))
    finish(ax, prof, xlab=xlab, ylab=ylab, title=title)
    ax.spines["left"].set_visible(False)
    handles = [Patch(color=c, lw=0) for c in cols]
    leg = legend(ax, prof, handles, [str(c) for c in cats], title=legend_title, ncol=K,
                 loc="lower center", bbox_to_anchor=(0.5, 1.0), handlelength=1.2,
                 columnspacing=1.0, handletextpad=0.4)
    leg.get_title().set_fontweight("bold")
    return ax


def steps_from_frame(df: pd.DataFrame) -> list:
    """consort.csv (step, label, n, reason, excluded) -> [{label, n, excluded: [{reason, n}]}]."""
    out = []
    for _, d in df.groupby("step", sort=True):
        main = d[d["label"].notna() & (d["label"].astype(str) != "")].iloc[0]
        exc = d[d["reason"].notna() & (d["reason"].astype(str) != "")]
        out.append({"label": main["label"], "n": int(main["n"]),
                    "excluded": [{"reason": r, "n": int(n)} for r, n in zip(exc["reason"], exc["excluded"])]})
    return out


def consort(data=None, steps=None, excluded_label="Excluded", xlab=None, ylab=None,
            journal=None, palette=None, title=None, ax=None):
    """CONSORT / cohort flow. `steps` (or `data`) is a list of {label, n, excluded: [{reason, n}]}
    or a DataFrame in the consort.csv long format."""
    steps = steps if steps is not None else data
    if isinstance(steps, pd.DataFrame):
        steps = steps_from_frame(steps)
    ax, prof = setup(ax, journal, height_mm=20 + 22 * len(steps))
    ax.set_axis_off()
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    fs, ec = prof["base_size"], "black"
    box = dict(boxstyle="square,pad=0.5", fc="white", ec=ec, lw=lw(prof))
    xbox = dict(boxstyle="square,pad=0.5", fc=pal(prof, "light_neutral"), ec=ec, lw=lw(prof))
    n = len(steps)
    ys = np.linspace(0.92, 0.08, n) if n > 1 else [0.5]
    xm, xe = 0.30, 0.62
    arrow = dict(arrowstyle="-|>", lw=lw(prof), color=ec, mutation_scale=fs, shrinkA=0, shrinkB=0)
    mains = [ax.text(xm, y, f"{s['label']}\n(n={int(s['n']):,})", ha="center", va="center",
                     fontsize=fs, bbox=box, zorder=3) for s, y in zip(steps, ys)]
    for i in range(n - 1):
        ax.annotate("", xy=(0.5, 1), xycoords=mains[i + 1], xytext=(0.5, 0),
                    textcoords=mains[i], arrowprops=arrow)
        exc = steps[i].get("excluded") or []
        if exc:
            tot = sum(int(e["n"]) for e in exc)
            lines = [f"{excluded_label} (n={tot:,})"]
            lines += [f"  {e['reason']} (n={int(e['n']):,})" for e in exc] if len(exc) > 1 else \
                [f"  {exc[0]['reason']}"]
            ym = (ys[i] + ys[i + 1]) / 2
            t = ax.text(xe, ym, "\n".join(lines), ha="left", va="center", fontsize=fs, bbox=xbox,
                        zorder=3)
            ax.annotate("", xy=(0, 0.5), xycoords=t, xytext=(xm, ym), textcoords="data",
                        arrowprops=arrow)
    if title:
        ax.set_title(title, fontsize=prof["title_size"], fontweight="bold")
    return ax
