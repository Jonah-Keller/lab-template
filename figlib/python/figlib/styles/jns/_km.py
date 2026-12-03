"""JNS Kaplan-Meier panel with a strata-coloured numbers-at-risk table.

Ported from ~/NeuroVERT/MMD/code/plots/plot_km.R (plot_km: survminer::ggsurvplot with
conf.int = FALSE, censor = FALSE, risk.table.col = "strata", legend = "bottom", percent y axis
from a data-driven floor, theme_cleantable risk table with its title removed), 2026-12-03.
Changes: survminer -> matplotlib; the estimator is the shared figlib Kaplan-Meier (Greenwood,
log-log limits; figlib.panels.kaplan_meier); the table is drawn under the axes in points so it
holds at any panel height. `ci` is accepted and ignored (the source draws no band).
"""
from __future__ import annotations

import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, MaxNLocator
from matplotlib.transforms import ScaledTranslation, blended_transform_factory

from ...fmt import fmt_p
from ...panels._common import levels
from ...panels.km import _truncate, kaplan_meier, logrank_test
from . import _theme as T


def _ylim(curves, cumulative_incidence):
    """Source: floor(min S * 20) / 20 - 0.05, never below 0 (mirrored for 1 - S)."""
    if cumulative_incidence:
        m = max(float(np.max(c)) for c in curves)
        return 0.0, min(1.0, np.ceil(m * 20) / 20 + 0.05)
    m = min(float(np.min(c)) for c in curves)
    return max(0.0, np.floor(m * 20) / 20 - 0.05), 1.0


def km(data, time="time", event="event", group="group", at=None, ci=True, risk_table=True, cumulative_events=False,
       show_p=False, ylab="Survival probability", cumulative_incidence=False, xlab="Time",
       journal=None, palette=None, title=None, ax=None, conf=0.95):
    """MMD Kaplan-Meier: step curves in the MMD palette, no CI band and no censor marks, y axis in
    percent (one decimal) starting just under the lowest curve, legend (no title) under the x-axis title, and a
    risk table without a title whose row labels and counts take each stratum's colour.
    show_p writes the log-rank p in the JNS format at the top right (the source shows none)."""
    ax, prof = T.setup(ax, journal, height_mm=85 if risk_table else 65)
    if cumulative_incidence and ylab == "Survival probability":
        ylab = "Cumulative incidence"
    groups = levels(data[group])
    cols = dict(zip(groups, T.colors(len(groups), palette)))
    tmax = float(data[time].max())
    if at is None:
        at = MaxNLocator(nbins=7, steps=[1, 2, 2.5, 5, 10], integer=True).tick_values(0, tmax)
        at = [a for a in at if 0 <= a <= tmax * 1.02]
    at = list(at)
    xmax = at[-1] if at[-1] >= tmax * 0.9 else tmax
    fits, curves = [], []
    for g in groups:
        sub = data[data[group] == g]
        f = _truncate(kaplan_meier(sub[time], sub[event], conf, str(g)), xmax)
        yv = 1 - f.s if cumulative_incidence else f.s
        ax.step(f.t, yv, where="post", color=cols[g], lw=T.LW["km"], label=str(g), zorder=3)
        fits.append(f)
        curves.append(yv)
    ax.set_xlim(0, xmax)
    ax.set_xticks(at)
    ax.set_ylim(*_ylim(curves, cumulative_incidence))
    ax.margins(0)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{100 * v:.1f}%"))
    T.style(ax, prof, xlab=xlab, ylab=ylab, title=title, grid="both")
    hs = [Line2D([], [], color=cols[g], lw=T.LW["km"] * 1.3) for g in groups]
    T.legend(ax, prof, hs, [str(g) for g in groups], where="bottom", ncol=len(groups))
    if show_p and len(fits) > 1:
        ax.text(0.97, 0.97 if not cumulative_incidence else 0.03, fmt_p(logrank_test(fits)[1], prof),
                transform=ax.transAxes, ha="right", va="top" if not cumulative_incidence else "bottom",
                fontsize=T.size(prof, "annot"))
    if risk_table:
        _risk_table(ax, prof, fits, at, cumulative_events, [cols[g] for g in groups])
    ax._figlib_fits = fits
    return ax


def _risk_table(ax, prof, fits, at, cumulative_events, colours):
    """theme_cleantable: no axes, no title; label and counts of each row in the stratum colour."""
    fig, fs = ax.figure, T.size(prof, "annot")
    row_h = fs * 1.5
    top = prof["base_size"] * 5.4               # under the x-axis title and the legend
    tr = blended_transform_factory(ax.transData, ax.transAxes)

    def off(pts, dx=0.0):
        return ScaledTranslation(dx / 72, -pts / 72, fig.dpi_scale_trans)

    for i, (f, c) in enumerate(zip(fits, colours)):
        y = top + i * row_h
        ax.text(0, 0, f.label, transform=ax.transAxes + off(y, -(fs + 4)), ha="right", va="center",
                fontsize=fs, color=c, clip_on=False)
        for a, n_, e_ in zip(at, f.at_risk(at), f.cum_events(at)):
            ax.text(a, 0, f"{n_} ({e_})" if cumulative_events else f"{n_}", transform=tr + off(y),
                    ha="center", va="center", fontsize=fs, color=c, clip_on=False)
