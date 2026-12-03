"""JAMA Kaplan-Meier / cumulative-incidence panel with a boxed legend and a number-at-risk table.

Ported from ~/NeuroVERT/glp1-sah-v10/analysis/jama/jama_templates.py (km_panel), 2026-12-03.
Changes: draws into one Axes from patient-level data instead of a figure rectangle from exported
step curves; the estimator is figlib's shared kaplan_meier (product limit, Greenwood variance,
log(-log) limits, as the paper's exported curves); survival is drawn when
cumulative_incidence=False (the paper only drew 1 - S); the risk table is positioned in points
under the x axis so it follows the axes when a figure is composed. Kept from the paper: percent
scale, step lines 1.8 pt with mitred joins, 13% CI bands, light horizontal gridlines at every
y tick, outward 3.5 pt ticks, boxed one-row legend above the plot, optional zoom inset with the
blue accent, left-aligned "No. at risk" block in plain black with JAMA number spacing.
cumulative_events=True adds a second "Cumulative events" block in the same layout (the paper
had none, and "n (events)" pairs do not fit a JAMA single column).
"""
from __future__ import annotations

import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
from matplotlib.transforms import ScaledTranslation, blended_transform_factory

from ..._profile import resolve
from ...fmt import fmt_p
from ...layout import figure
from ...panels._common import levels
from ...panels.km import _truncate, kaplan_meier, logrank_test
from ._theme import SIZES, arm_colors, fmt_tick, house, jama_n, nice_step, style_open, text_width_in


def km(data, time="time", event="event", group="group", at=None, ci=True, risk_table=True,
       cumulative_events=False, show_p=False, ylab="Survival probability",
       cumulative_incidence=False, xlab="Time", journal=None, palette=None, title=None, ax=None,
       conf=0.95, annotation=None, inset=False, inset_ylim=None, risk_label="No. at risk"):
    """Kaplan-Meier curves in the lab's JAMA style (percent scale, boxed legend, risk table).

    JAMA-only arguments: annotation (text in the upper-left corner, e.g. the HR), inset (zoom
    inset of the lower y range, blue accent), inset_ylim, risk_label. show_p adds the log-rank
    P to the annotation in JAMA format.
    """
    prof = resolve(journal)
    if ax is None:
        _, ax = figure(layout="single", height_mm=90 if risk_table else 70, nrows=1, ncols=1,
                       journal=prof)
    h, fs = house(prof), prof["base_size"]
    if ylab == "Survival probability":
        ylab = "Cumulative incidence, %" if cumulative_incidence else "Survival, %"
    groups = levels(data[group])
    cols = arm_colors(prof, palette, groups)
    tmax = float(data[time].max())
    if at is None:
        at = MaxNLocator(nbins=6, steps=[1, 2, 2.5, 5, 10], integer=True).tick_values(0, tmax)
        at = [a for a in at if 0 <= a <= tmax * 1.02]
    at = list(at)
    xmax = at[-1] if at[-1] >= tmax * 0.9 else tmax

    def tf(v):
        return (1 - np.asarray(v)) * 100 if cumulative_incidence else np.asarray(v) * 100

    fits, curves, ymax = [], [], 0.0
    for g in groups:
        sub = data[data[group] == g]
        f = _truncate(kaplan_meier(sub[time], sub[event], conf, str(g)), xmax)
        y = tf(f.s)
        ax.step(f.t, y, where="post", color=cols[g], lw=SIZES["km_lw"], solid_joinstyle="miter",
                zorder=3)
        if ci:
            lo, hi = (tf(f.hi), tf(f.lo)) if cumulative_incidence else (tf(f.lo), tf(f.hi))
            ax.fill_between(f.t, lo, hi, step="post", color=cols[g], alpha=SIZES["km_band_alpha"],
                            lw=0, zorder=2)
            ymax = max(ymax, float(np.nanmax(hi)))
        ymax = max(ymax, float(np.nanmax(y)))
        fits.append(f)
        curves.append((g, f.t, y))

    if cumulative_incidence:
        step = nice_step(ymax * 1.12 / 5)
        top = np.ceil(ymax * 1.12 / step) * step
        yticks = np.round(np.arange(0, top + step / 2, step), 6)
    else:
        top, yticks = 100.0, np.arange(0, 101, 20)
    ax.set_xlim(0, xmax)
    ax.set_ylim(0, top)
    ax.set_xticks(at)
    ax.set_xticklabels([fmt_tick(a) for a in at])
    ax.set_yticks(yticks)
    ax.set_yticklabels([fmt_tick(v) for v in yticks])
    for yv in yticks[1:]:
        ax.axhline(yv, color=h["grid"], lw=SIZES["km_grid_lw"], zorder=0)
    style_open(ax, prof, fs, SIZES["km_tick_len"])
    ax.set_xlabel(xlab, fontsize=fs, labelpad=4)
    ax.set_ylabel(ylab, fontsize=fs, labelpad=6)

    note = [annotation] if annotation else []
    if show_p and len(fits) > 1:
        note.append(f"Log-rank {fmt_p(logrank_test(fits)[1], prof)}")
    if note:
        y_note, va = (0.95, "top") if cumulative_incidence else (0.05, "bottom")
        ax.text(0.03, y_note, "\n".join(note), transform=ax.transAxes, ha="left", va=va,
                fontsize=fs - 0.5, linespacing=1.3)

    if inset:
        iy = inset_ylim or (0, top / 4)
        ax.plot([0, 0], iy, transform=ax.get_yaxis_transform(), color=h["blue"], lw=1.6,
                clip_on=False, zorder=5)
        ins = ax.inset_axes([0.52, 0.55, 0.38, 0.36])
        for g, t, y in curves:
            ins.step(t, y, where="post", color=cols[g], lw=SIZES["km_lw"], solid_joinstyle="miter")
        ins.set_xlim(0, xmax)
        ins.set_ylim(*iy)
        ins.set_xticks(at)
        style_open(ins, prof, fs - 1.5, 3)
        ins.spines["left"].set_color(h["blue"])
        ins.spines["left"].set_linewidth(1.3)
        ins.tick_params(axis="y", colors=h["blue"])

    handles = [Line2D([], [], color=cols[g], lw=SIZES["km_legend_handle_lw"]) for g in groups]
    leg = ax.legend(handles, [str(g) for g in groups], ncol=len(groups), loc="lower left",
                    bbox_to_anchor=(0, 1.02), frameon=True, fancybox=False,
                    edgecolor=h["legend_edge"], fontsize=fs, handlelength=2.6, columnspacing=2.0,
                    borderpad=0.5, borderaxespad=0)
    leg.get_frame().set_linewidth(SIZES["axis_lw"])
    if title:
        ax.set_title(title, loc="left", fontsize=fs + 1, fontweight="bold", pad=fs * 3.2)

    if risk_table:
        _risk_table(ax, prof, fits, at, cumulative_events, risk_label)
    ax._figlib_fits = fits
    return ax


def _risk_table(ax, prof, fits, at, cumulative_events, risk_label):
    """Left-aligned block under the x axis: bold title, arm names, counts centred on the ticks."""
    fig, fs = ax.figure, prof["base_size"]
    small = fs - 0.5
    top = fs * 4.3                                  # below tick labels and the x-axis title
    row = fs * SIZES["km_risk_row"]
    names = [f.label for f in fits]
    blocks = [(risk_label, lambda f: f.at_risk(at))]
    if cumulative_events:                 # a second block: the counts do not fit side by side
        blocks.append(("Cumulative events", lambda f: f.cum_events(at)))
    # the block starts left of the y-axis title, as in the paper's panel-left column
    lab_w = max([text_width_in(prof, b[0], fs, "bold") for b in blocks] +
                [text_width_in(prof, n, small) for n in names]) * 72
    left = -(max(lab_w * 0.55, fs * 4.5) + fs * 2.5)

    def off(pts, dx=0.0):
        return ScaledTranslation(dx / 72, -pts / 72, fig.dpi_scale_trans)

    tr = blended_transform_factory(ax.transData, ax.transAxes)
    y = top
    for label, counts in blocks:
        ax.text(0, 0, label, transform=ax.transAxes + off(y, left), ha="left", va="center",
                fontsize=fs, fontweight="bold", clip_on=False)
        for f in fits:
            y += row
            ax.text(0, 0, f.label, transform=ax.transAxes + off(y, left), ha="left",
                    va="center", fontsize=small, clip_on=False)
            for a, n_ in zip(at, counts(f)):
                ax.text(a, 0, jama_n(n_), transform=tr + off(y), ha="center", va="center",
                        fontsize=small, clip_on=False)
        y += row
