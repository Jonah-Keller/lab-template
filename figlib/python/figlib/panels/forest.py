"""Forest plot with text columns (subgroup, n, estimate (95% CI)) and 'Favours' arrows.

Adapted from ~/KundishoraLab/figure-templates/nejm_plots/forest.py (plot_forest: text columns
in axes fraction, striped rows, log axis, 'X Better' arrows) (2026-12-03). Changes: columns come
from a DataFrame, rows with a `group` get a bold header and are indented, the estimate column is
written with fmt_est_ci in the journal style, colours and sizes come from the profile. The
broken-axis option of the original is not carried over.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle
from matplotlib.ticker import FixedLocator, NullLocator
from matplotlib.transforms import ScaledTranslation, blended_transform_factory

from ..fmt import fmt_est_ci
from ._common import finish, lw, pal, setup

_NICE = (0.01, 0.02, 0.05, 0.1, 0.2, 0.25, 0.5, 1, 2, 4, 5, 10, 20, 50, 100)


def _rows(data, label, estimate, lower, upper, n, group):
    rows = []
    if group is None:
        for _, r in data.iterrows():
            rows.append(dict(label=r[label], est=r[estimate], lo=r[lower], hi=r[upper],
                             n=r[n] if n else None, indent=0, header=False))
        return rows
    grp = data[group].fillna("").astype(str)
    for _, r in data[grp == ""].iterrows():
        rows.append(dict(label=r[label], est=r[estimate], lo=r[lower], hi=r[upper],
                         n=r[n] if n else None, indent=0, header=False))
    for g in pd.unique(grp[grp != ""]):
        rows.append(dict(label=g, est=None, lo=None, hi=None, n=None, indent=0, header=True))
        for _, r in data[grp == g].iterrows():
            rows.append(dict(label=r[label], est=r[estimate], lo=r[lower], hi=r[upper],
                             n=r[n] if n else None, indent=1, header=False))
    return rows


def _xlim_ticks(lo, hi, ref, log):
    a, b = min(np.nanmin(lo), ref), max(np.nanmax(hi), ref)
    if log:
        a, b = a / 1.15, b * 1.15
        ticks = [t for t in _NICE if a <= t <= b]
        if len(ticks) > 6:
            ticks = ticks[::2] if ref in ticks[::2] else ticks[1::2]
        return (a, b), ticks
    pad = 0.08 * (b - a or 1)
    from matplotlib.ticker import MaxNLocator
    ticks = MaxNLocator(5).tick_values(a - pad, b + pad)
    return (a - pad, b + pad), [t for t in ticks if a - pad <= t <= b + pad]


def forest(data, label="label", estimate="estimate", lower="lower", upper="upper", n=None, group=None, ref=1, log=True,
           favours=("Favours A", "Favours B"), text_cols=True, xlab="Hazard ratio", ylab=None,
           journal=None, palette=None, title=None, ax=None, digits=2):
    """Subgroup / model forest plot. Returns the axes holding the estimates."""
    ax, prof = setup(ax, journal, height_mm=max(45, 9 + 6 * len(data)), layout="double")
    fs, color = prof["base_size"], (palette[0] if palette else pal(prof, "accent"))
    rows = _rows(data, label, estimate, lower, upper, n, group)
    N = len(rows)
    ys = -np.arange(N, dtype=float)
    ylim = (ys[-1] - 0.7, 1.3 if text_cols else 0.7)
    est = np.array([r["est"] if r["est"] is not None else np.nan for r in rows], float)
    lo_ = np.array([r["lo"] if r["lo"] is not None else np.nan for r in rows], float)
    hi_ = np.array([r["hi"] if r["hi"] is not None else np.nan for r in rows], float)
    xlim, ticks = _xlim_ticks(lo_, hi_, ref, log)

    if text_cols:
        ax.set_axis_off()
        ax.set_xlim(0, 1)
        ax.set_ylim(*ylim)
        has_n = n is not None
        x0, w = (0.40, 0.33) if has_n else (0.33, 0.40)
        dax = ax.inset_axes([x0, 0, w, 1], transform=ax.transAxes)
        tr = blended_transform_factory(ax.transAxes, ax.transData)
        for i, (r, y) in enumerate(zip(rows, ys)):
            if i % 2 == 0:
                ax.add_patch(Rectangle((0, y - 0.5), 1, 1, transform=tr, lw=0, zorder=0,
                                       color=pal(prof, "light_neutral")))
            ax.text(0.01 + 0.025 * r["indent"], y, str(r["label"]), transform=tr, ha="left",
                    va="center", fontsize=fs, fontweight="bold" if r["header"] else "normal")
            if has_n and r["n"] is not None and not pd.isna(r["n"]):
                ax.text(x0 - 0.02, y, f"{int(r['n']):,}", transform=tr, ha="right", va="center",
                        fontsize=fs)
            if r["est"] is not None:
                ax.text(0.995, y, fmt_est_ci(r["est"], r["lo"], r["hi"], digits, prof),
                        transform=tr, ha="right", va="center", fontsize=fs)
        hy = ylim[1] - 0.55
        ax.text(0.01, hy, "Subgroup" if group else "", transform=tr, ha="left", va="center",
                fontsize=fs, fontweight="bold")
        if has_n:
            ax.text(x0 - 0.02, hy, "No.", transform=tr, ha="right", va="center", fontsize=fs,
                    fontweight="bold")
        ax.text(0.995, hy, f"{xlab} (95% CI)", transform=tr, ha="right", va="center",
                fontsize=fs, fontweight="bold")
    else:
        dax = ax
        dax.set_yticks(ys)
        dax.set_yticklabels([("    " * r["indent"]) + str(r["label"]) for r in rows])
        for t, r in zip(dax.get_yticklabels(), rows):
            t.set_fontweight("bold" if r["header"] else "normal")
        dax.tick_params(axis="y", length=0)

    dax.patch.set_visible(False)
    dax.set_ylim(*ylim)
    ok = ~np.isnan(est)
    dax.errorbar(est[ok], ys[ok], xerr=[est[ok] - lo_[ok], hi_[ok] - est[ok]], fmt="s",
                 ms=prof["point_size"] * 2.4, color=color, ecolor=color, elinewidth=lw(prof, 1.6),
                 capsize=0, zorder=3)
    if log:
        dax.set_xscale("log")
    dax.set_xlim(*xlim)
    dax.xaxis.set_major_locator(FixedLocator(ticks))
    dax.xaxis.set_minor_locator(NullLocator())
    dax.set_xticklabels([f"{t:g}" for t in ticks])
    dax.axvline(ref, color="black", lw=lw(prof), zorder=2)
    for side in ("left", "right", "top"):
        dax.spines[side].set_visible(False)
    if text_cols:
        dax.tick_params(axis="y", left=False, labelleft=False)
    finish(dax, prof, xlab=xlab, ylab=ylab, title=title)
    dax.spines["left"].set_visible(False)

    if favours:
        fig = dax.figure

        def down(pts):
            return dax.transAxes + ScaledTranslation(0, -pts / 72, fig.dpi_scale_trans)

        xr = (np.log(ref) - np.log(xlim[0])) / (np.log(xlim[1]) - np.log(xlim[0])) if log \
            else (ref - xlim[0]) / (xlim[1] - xlim[0])
        yoff = fs * 3.9
        for s, e, lab in ((xr - 0.03, 0.02, favours[0]), (xr + 0.03, 0.98, favours[1])):
            dax.annotate("", xy=(e, 0), xycoords=down(yoff), xytext=(s, 0), textcoords=down(yoff),
                         arrowprops=dict(arrowstyle="-|>", lw=lw(prof), color="black",
                                         mutation_scale=fs, shrinkA=0, shrinkB=0))
            dax.text((s + e) / 2, 0, lab, transform=down(yoff + fs * 1.1), ha="center",
                     va="top", fontsize=fs)
    return dax
