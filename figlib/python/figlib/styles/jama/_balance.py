"""JAMA covariate balance (Love plot) and propensity-score distribution panels.

love: ported from ~/NeuroVERT/glp1-sah-v10/analysis/jama/jama_templates.py (love_panel),
2026-12-03 (the R twin is trinetx-cohort-template figure_helpers.R love_plot). Changes: columns
from a DataFrame; sizes follow the profile font. Kept: rows sorted by imbalance before matching,
dashed dark-gold 0.1 line, grey connector from after to before, open grey circles before and
slate dots after, faint row grid, no y ticks, x from just left of 0, no legend (the papers name
the markers in the caption; legend=True adds one).

ps_mirror: ported from the same file (density_panel), 2026-12-03. The lab's JAMA papers did not
draw a mirror histogram: they overlaid each arm's percentage distribution, before matching as a
dashed step outline and after matching filled at 35%. That design is kept, so this panel is an
overlay, not a mirror. Changes: binned here from patient-level scores (`bins` on [0, 1]); with
`matched` (a boolean column) the filled distribution is the matched subset, otherwise it is the
whole sample and the dashed outline is omitted.
"""
from __future__ import annotations

import numpy as np

from ..._profile import resolve
from ...layout import figure
from ._theme import SIZES, arm_colors, house, style_open


def love(data, covariate="covariate", smd_before="smd_before", smd_after="smd_after",
         threshold=0.1, absolute=True, labels=("Before matching", "After matching"),
         xlab="Absolute standardized mean difference", ylab=None, journal=None, palette=None,
         title=None, ax=None, legend=False):
    prof = resolve(journal)
    if ax is None:
        _, ax = figure(layout="single", height_mm=max(40, 12 + 5 * len(data)), nrows=1, ncols=1,
                       journal=prof)
    h, fs = house(prof), prof["base_size"]
    color = palette[0] if palette else h["slate"]
    f = np.abs if absolute else (lambda v: v)
    before = f(data[smd_before].to_numpy(float))
    after = f(data[smd_after].to_numpy(float))
    order = np.argsort(before, kind="stable")
    labs = [str(data[covariate].iloc[i]) for i in order]
    before, after = before[order], after[order]
    y = np.arange(len(labs))
    if threshold is not None:
        ax.axvline(threshold, ls=(0, (3, 2)), color=h["threshold"], lw=SIZES["love_lw"], zorder=1)
        if not absolute:
            ax.axvline(-threshold, ls=(0, (3, 2)), color=h["threshold"], lw=SIZES["love_lw"],
                       zorder=1)
    ax.hlines(y, after, before, color=h["segment"], lw=SIZES["love_seg_lw"], zorder=2)
    ax.scatter(before, y, s=SIZES["love_s"], facecolor="white", edgecolor=h["before"],
               lw=SIZES["love_lw"], zorder=3, label=labels[0])
    ax.scatter(after, y, s=SIZES["love_s"], color=color, zorder=4, label=labels[1])
    ax.set_yticks(y)
    ax.set_yticklabels(labs, fontsize=fs - 1)
    xmax = max(0.3, float(np.nanmax(np.abs(before))) * 1.08)
    ax.set_xlim(-0.03 * xmax if absolute else -xmax, xmax)
    style_open(ax, prof, fs, 3)
    ax.tick_params(axis="x", labelsize=fs - 0.5)
    ax.tick_params(axis="y", length=0, labelsize=fs - 1)
    ax.grid(axis="y", color=h["ygrid"], lw=SIZES["love_grid_lw"], zorder=0)
    ax.set_axisbelow(True)
    ax.set_xlabel(xlab, fontsize=fs)
    if ylab:
        ax.set_ylabel(ylab, fontsize=fs)
    if title:
        ax.set_title(title, fontsize=fs + 0.5, fontweight="bold", loc="left")
    if legend:
        ax.legend(loc="lower right", frameon=False, fontsize=fs - 1, handletextpad=0.3)
    return ax


def ps_mirror(data, ps="ps", treatment="treatment", labels=None, bins=40, xlab="Propensity score",
              ylab="No. of patients", journal=None, palette=None, title=None, ax=None,
              matched=None):
    """Propensity-score distributions as percentages of each arm (overlay; see module notes).
    `ylab` keeps its contract default but the JAMA axis is "Patients, %" unless you pass another."""
    prof = resolve(journal)
    if ax is None:
        _, ax = figure(layout="single", height_mm=60, nrows=1, ncols=1, journal=prof)
    fs = prof["base_size"]
    if ylab == "No. of patients":
        ylab = "Patients, %"
    names = list(labels or ("Treated", "Control"))
    cols = arm_colors(prof, palette, names)
    t = data[treatment].astype(bool).to_numpy()
    score = data[ps].to_numpy(float)
    edges = np.linspace(0, 1, bins + 1)
    mid = (edges[:-1] + edges[1:]) / 2

    def pct(mask):
        hcount, _ = np.histogram(score[mask], edges)
        s = hcount.sum()
        return hcount / s * 100 if s else hcount.astype(float)

    m = data[matched].astype(bool).to_numpy() if matched else np.ones(len(data), bool)
    for arm, name in ((t, names[0]), (~t, names[1])):
        c = cols[name]
        if matched:
            ax.step(mid, pct(arm), where="mid", color=c, lw=SIZES["density_lw"], ls=(0, (3, 2)),
                    label=f"{name}, before")
        ax.fill_between(mid, pct(arm & m), step="mid", color=c, alpha=SIZES["density_alpha"], lw=0,
                        label=f"{name}, after" if matched else name)
    w = edges[1] - edges[0]
    lo = max(0.0, score.min() - w)
    hi = min(1.0, score.max() + w)
    ax.set_xlim(lo, hi)
    ax.set_ylim(bottom=0)
    style_open(ax, prof, fs - 0.5, 3)
    ax.set_xlabel(xlab, fontsize=fs)
    ax.set_ylabel(ylab, fontsize=fs)
    if title:
        ax.set_title(title, fontsize=fs + 0.5, fontweight="bold", loc="left")
    ax.legend(fontsize=fs - 1.5, frameon=False, loc="best")
    return ax
