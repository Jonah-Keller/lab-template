"""JAMA forest plot (text table left, log-axis forest right) and grouped estimates plot.

forest: ported from ~/NeuroVERT/glp1-sah-v10/analysis/jama/jama_templates.py (forest_plot) and
~/NeuroVERT/glp1-sah-v10/analysis/producers/01_figures_jama.py (forest_figure: x limits 0.92 x
lowest CI / 1.08 x highest, "Events/No." extra columns), 2026-12-03. Changes: rows come from a
DataFrame (`group` gives the bold section rows, as the paper's kind="section"); columns sit at
the paper's positions as fractions of the panel width instead of inches; the estimate column uses
`digits`. Kept: bold headers over a dark rule, light rules between rows (none before a section
or a `pair` row), grey CI lines with slate squares (open squares for `hollow` rows), the dotted
null line running up into the header, bold "Favors" labels either side of it in the header row,
inward major/minor log ticks, no y axis. No row striping and no marker scaling: the paper has
neither.

estimates: ported from ~/NeuroVERT/trinetx-cohort-template/analysis/helpers/figure_helpers.R
(jama_grouped_forest), 2026-12-03 (R only; this is the Python port). Kept: one row per label,
series dodged by 0.55 and coloured by `group`, filled squares, capless whiskers, dashed null line,
light major grid, legend on top without a title.
"""
from __future__ import annotations

import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, MaxNLocator, NullFormatter, NullLocator
from matplotlib.transforms import blended_transform_factory

from ..._profile import resolve
from ...layout import figure
from ...panels._common import levels
from ...panels.forest import _rows
from ._theme import SIZES, arm_colors, fmt_tick, house, log_ticks, style_open

_ABBR = {"hazard ratio": "HR", "odds ratio": "OR", "risk ratio": "RR", "relative risk": "RR",
         "incidence rate ratio": "IRR"}


def _est_header(xlab):
    x = (xlab or "").lower()
    for k, v in _ABBR.items():
        if x.startswith(k):
            return f"{v} (95% CI)"
    return "Estimate (95% CI)"


def _est_text(e, lo, hi, d):
    sep = " to " if (lo < 0 or hi < 0) else "-"
    return f"{e:.{d}f} ({lo:.{d}f}{sep}{hi:.{d}f})"


def _xlim(lo, hi, ref, log):
    if log:
        a, b = min(np.nanmin(lo), ref) * 0.92, max(np.nanmax(hi), ref) * 1.08
        t = log_ticks(a, b)
        return (min(a, t[0]), max(b, t[-1])), t
    a, b = min(np.nanmin(lo), ref), max(np.nanmax(hi), ref)
    pad = 0.08 * ((b - a) or 1)
    t = [v for v in MaxNLocator(5).tick_values(a - pad, b + pad) if a - pad <= v <= b + pad]
    return (a - pad, b + pad), t


def forest(data, label="label", estimate="estimate", lower="lower", upper="upper", n=None,
           group=None, ref=1, log=True, favours=("Favours A", "Favours B"), text_cols=True,
           xlab="Hazard ratio", ylab=None, journal=None, palette=None, title=None, ax=None,
           digits=2, label_header=None, est_header=None, hollow=None):
    """Table-plus-forest in the lab's JAMA style. Returns the forest Axes.

    JAMA-only arguments: label_header (default "Subgroup" with `group`, else "Comparison"),
    est_header (default from xlab, e.g. "HR (95% CI)"), hollow (a boolean column: open squares,
    as the paper's second measure). `ylab` is ignored (the forest has no y axis).
    """
    prof = resolve(journal)
    rows = _rows(data, label, estimate, lower, upper, n, group)
    if hollow is not None:                  # same row order as _rows: ungrouped first, then groups
        if group is None:
            idx = list(data.index)
        else:
            grp = data[group].fillna("").astype(str)
            idx = list(data.index[grp == ""]) + [i for g in grp[grp != ""].unique()
                                                 for i in data.index[grp == g]]
        hv = iter(data.loc[idx, hollow].astype(bool).tolist())
        for r in rows:
            r["hollow"] = False if r["header"] else next(hv, False)
    N = len(rows)
    if ax is None:
        _, ax = figure(layout="double", height_mm=max(45, 22 + 6.6 * N), nrows=1, ncols=1,
                       journal=prof)
    h, fs = house(prof), prof["base_size"]
    mc = palette[0] if palette else h["slate"]
    head = 1.77 if favours else 1.0          # header height in rows (paper: 0.46 in / 0.26 in)
    ylim = (N - 0.5 + 0.25, -0.5 - head)
    est = np.array([np.nan if r["est"] is None else r["est"] for r in rows], float)
    lo_ = np.array([np.nan if r["lo"] is None else r["lo"] for r in rows], float)
    hi_ = np.array([np.nan if r["hi"] is None else r["hi"] for r in rows], float)
    if favours:                              # room for both Favors labels around the null
        pad = [ref / 1.25, ref * 1.25] if log else [ref - 0.1 * (np.nanmax(hi_) - np.nanmin(lo_)),
                                                     ref + 0.1 * (np.nanmax(hi_) - np.nanmin(lo_))]
        lo_x, hi_x = np.append(lo_, pad), np.append(hi_, pad)
    else:
        lo_x, hi_x = lo_, hi_
    xlim, ticks = _xlim(lo_x, hi_x, ref, log)
    has_n = n is not None

    if text_cols:
        ax.set_axis_off()
        ax.set_xlim(0, 1)
        ax.set_ylim(*ylim)
        px0, px1 = (0.68, 0.98) if has_n else (0.65, 0.97)
        est_x, n_x, tx0 = (0.46 if has_n else 0.48), 0.42, 0.017
        tx1 = px0 - 0.017
        dax = ax.inset_axes([px0, 0, px1 - px0, 1], transform=ax.transAxes)
        tr = blended_transform_factory(ax.transAxes, ax.transData)
        lh = label_header if label_header is not None else ("Subgroup" if group else "Comparison")
        ax.text(tx0, -0.62, lh, transform=tr, fontsize=fs, fontweight="bold", va="bottom")
        if has_n:
            ax.text(n_x, -0.62, "No.", transform=tr, fontsize=fs, fontweight="bold",
                    va="bottom", ha="right")
        ax.text(est_x, -0.62, est_header or _est_header(xlab), transform=tr, fontsize=fs,
                fontweight="bold", va="bottom")
        ax.plot([tx0, tx1], [-0.5, -0.5], transform=tr, color=h["rule"],
                lw=SIZES["forest_rule_lw"], clip_on=False)
        for i, r in enumerate(rows):
            ind = 0.0 if (r["header"] or not r["indent"]) else 0.13 / 7.0
            ax.text(tx0 + ind, i, str(r["label"]), transform=tr, fontsize=fs, va="center",
                    fontweight="bold" if r["header"] else "normal")
            if not r["header"]:
                ax.text(est_x, i, _est_text(r["est"], r["lo"], r["hi"], digits), transform=tr,
                        fontsize=fs, va="center")
                if has_n and r["n"] is not None and not np.isnan(float(r["n"])):
                    ax.text(n_x, i, f"{int(r['n']):,}", transform=tr, fontsize=fs, va="center",
                            ha="right")
            if i < N - 1 and not rows[i + 1]["header"] and not rows[i + 1].get("pair"):
                ax.plot([tx0, tx1], [i + 0.5, i + 0.5], transform=tr, color=h["rowline"],
                        lw=SIZES["forest_row_lw"], clip_on=False)
        dax.patch.set_visible(False)
    else:
        dax = ax
        dax.set_yticks(range(N))
        dax.set_yticklabels([("   " if (r["indent"] and not r["header"]) else "") + str(r["label"])
                             for r in rows])
        for t, r in zip(dax.get_yticklabels(), rows):
            t.set_fontweight("bold" if r["header"] else "normal")

    dax.set_ylim(*ylim)
    if log:
        dax.set_xscale("log")
    dax.set_xlim(*xlim)
    dax.xaxis.set_major_locator(FixedLocator(ticks))
    dax.set_xticklabels([fmt_tick(t) for t in ticks])
    if log:
        minor = [m * d for d in (0.1, 1, 10) for m in range(1, 10)]
        minor = [m for m in minor if xlim[0] < m < xlim[1] and m not in ticks]
        dax.xaxis.set_minor_locator(FixedLocator(minor))
        dax.xaxis.set_minor_formatter(NullFormatter())
    else:
        dax.xaxis.set_minor_locator(NullLocator())
    dax.tick_params(axis="x", which="major", direction="in", length=SIZES["forest_major_tick"],
                    width=SIZES["axis_lw"], labelsize=fs, pad=5)
    dax.tick_params(axis="x", which="minor", direction="in", length=SIZES["forest_minor_tick"],
                    width=0.6)
    dax.tick_params(axis="y", length=0, labelleft=not text_cols, labelsize=fs)
    for s in ("top", "right", "left"):
        dax.spines[s].set_visible(False)
    dax.spines["bottom"].set_linewidth(SIZES["axis_lw"])
    dax.grid(False)
    dax.set_xlabel(xlab, fontsize=fs, labelpad=6)

    for i, r in enumerate(rows):
        if r["header"] or r["est"] is None:
            continue
        lo, hi = max(r["lo"], xlim[0]), min(r["hi"], xlim[1])
        dax.plot([lo, hi], [i, i], color=h["ci"], lw=SIZES["forest_ci_lw"], zorder=2,
                 solid_capstyle="butt")
        dax.plot(r["est"], i, marker="s", ms=SIZES["forest_ms"], color=mc, zorder=3,
                 markerfacecolor="white" if r.get("hollow") else mc, markeredgewidth=1.0)
    dax.plot([ref, ref], [-0.5 - head + 0.3, N - 0.5 + 0.25], ls=(0, (1, 1.6)), color=h["null"],
             lw=SIZES["forest_null_lw"], clip_on=False, zorder=1)
    if favours:
        hy = -0.5 - head * 0.5
        if log:
            xl, xr = ref / 1.06, ref * 1.06
        else:
            d = 0.02 * (xlim[1] - xlim[0])
            xl, xr = ref - d, ref + d
        dax.text(xl, hy, favours[0], ha="right", va="center", fontsize=fs - 0.5,
                 fontweight="bold", linespacing=1.15)
        dax.text(xr, hy, favours[1], ha="left", va="center", fontsize=fs - 0.5,
                 fontweight="bold", linespacing=1.15)
    if title:
        (ax if text_cols else dax).set_title(title, loc="left", fontsize=fs + 1,
                                             fontweight="bold")
    return dax


def estimates(data, label="label", estimate="estimate", lower="lower", upper="upper", group=None,
              ref=None, log=False, xlab="Estimate (95% CI)", ylab=None, journal=None,
              palette=None, title=None, ax=None, dodge=0.55):
    """Grouped dot-whisker (one row per label, series coloured and dodged by `group`).
    With log=True and no `ref`, the null line is drawn at 1, as in the paper."""
    prof = resolve(journal)
    labs = levels(data[label])
    if ax is None:
        _, ax = figure(layout="single", height_mm=max(40, 14 + 7 * len(labs)), nrows=1, ncols=1,
                       journal=prof)
    h, fs = house(prof), prof["base_size"]
    k = fs / 11.0                                      # the paper drew at base_size 11
    groups = levels(data[group]) if group else [None]
    cols = arm_colors(prof, palette, groups)
    ypos = {lab: i for i, lab in enumerate(labs)}
    ref = 1 if (ref is None and log) else ref
    if ref is not None:
        ax.axvline(ref, color="black", lw=0.64, ls=(0, (2, 2)), zorder=1)
    for j, g in enumerate(groups):
        sub = data if g is None else data[data[group] == g]
        off = 0 if len(groups) == 1 else (j - (len(groups) - 1) / 2) * dodge / len(groups)
        y = np.array([ypos[v] for v in sub[label]], float) + off
        e = sub[estimate].to_numpy(float)
        ax.hlines(y, sub[lower].to_numpy(float), sub[upper].to_numpy(float), color=cols[g],
                  lw=1.17, zorder=2)
        ax.plot(e, y, ls="none", marker="s", ms=4.9 * k * 1.25, color=cols[g], zorder=3,
                label=None if g is None else str(g))
    if log:
        ax.set_xscale("log")
        lo_, hi_ = min(data[lower].min(), ref), max(data[upper].max(), ref)
        t = log_ticks(lo_ * 0.95, hi_ * 1.05)
        ax.set_xlim(min(lo_, t[0]) * 0.95, max(hi_, t[-1]) * 1.05)
        ax.xaxis.set_major_locator(FixedLocator(t))
        ax.xaxis.set_minor_locator(NullLocator())
        ax.set_xticklabels([fmt_tick(v) for v in t])
    ax.set_yticks(range(len(labs)))
    ax.set_yticklabels([str(v) for v in labs])
    ax.set_ylim(len(labs) - 0.5, -0.5)
    style_open(ax, prof, fs, 5.1)
    ax.grid(True, which="major", color=h["ygrid"], lw=0.64, zorder=0)
    ax.set_axisbelow(True)
    ax.set_xlabel(xlab, fontsize=fs)
    if ylab:
        ax.set_ylabel(ylab, fontsize=fs)
    if group:
        hs = [Line2D([], [], ls="none", marker="s", ms=4.9 * k * 1.25, color=cols[g])
              for g in groups]
        ax.legend(hs, [str(g) for g in groups], loc="lower center", bbox_to_anchor=(0.5, 1.0),
                  ncol=len(groups), frameon=False, fontsize=fs, handletextpad=0.3,
                  columnspacing=1.2, borderaxespad=0.2)
    if title:
        ax.set_title(title, loc="left", fontsize=fs, fontweight="bold",
                     pad=fs * 2.2 if group else 4)
    return ax
