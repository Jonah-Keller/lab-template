"""NEJM panels: figlib signatures (docs/FIGURE_API.md section 3) drawn by the vendored nejm_plots kit.

Ported from ~/KundishoraLab/figure-templates/nejm_plots/panels.py (km_panel, forest_panel, grotta_panel,
groups_panel, consort_panel, volcano_panel, point_range_panel) and the plotting blocks they call
(km.plot_km / add_at_risk_table / add_km_pvalue, forest.plot_forest, grotta.plot_grotta / mrs_legend,
groups.plot_groups, scatter.plot_correlation, estimates.plot_point_range / plot_trajectory / band_legend,
consort.Consort), 2026-12-03. Layout defaults follow the papers:
  ~/KundishoraLab/brain-avm/genotype-phenotype/analysis/geno_pheno/composers/fig1_nejm.py (KM arms with no
    band and 5 pt censor ticks, the key stacked top right on a white ground, median drop lines; violins
    with every point and "name / (n=..)" group labels),
  .../fig2_nejm.py (forest column widths, "Better" arrows), and
  ~/NeuroVERT/Catheter_to_Vessel_Ratio/analysis_v3/figures_nejm/make_figures.py (box + points, scatter with
    one fit per group and direct labels, forest row height, Grotta label width).
Changed: each adapter turns figlib's long data frame into the kit's inputs; every drawing call is the kit's.
"""
from __future__ import annotations

import math
import textwrap

import numpy as np
import pandas as pd
from matplotlib.ticker import MaxNLocator

from ...panels._common import levels
from ._kit.assembly import Panel
from ._kit.consort import Consort, ConsortStyle, Exit
from ._kit.estimates import band_legend, dot_legend, plot_point_range, plot_trajectory
from ._kit.forest import ForestRow
from ._kit.grotta import mrs_legend, plot_grotta
from ._kit.km import KMArm, median_survival
from ._kit.panels import consort_panel, forest_panel, groups_panel, km_panel, volcano_panel
from ._kit.scatter import plot_correlation
from ._kit.trajectory import tint
from ._theme import (AXES_H_IN, BOXDOT, COLORS, FOREST_ROW_IN, FOREST_W, GROTTA, INK, CONSORT_EDGE,
                     KM_ARM, KM_KEY, KM_MEDIAN, KM_ORDER, POINT_ORDER, SCATTER, TRAJ_ORDER,
                     VIOLIN, ordinal_colors, render, series_colors, titled)

_SHARED_KM_YLAB = "Survival probability"


def _nice_ticks(lo, hi, n=6):
    return [float(v) for v in MaxNLocator(nbins=n, steps=[1, 2, 2.5, 5, 10]).tick_values(lo, hi)
            if lo - 1e-9 <= v <= hi + 1e-9]


def _groups_dict(data, x, y):
    return {str(g): data.loc[data[x] == g, y].to_numpy(float) for g in levels(data[x])}


# ---- Kaplan-Meier ------------------------------------------------------------------------------
def _km_panel(data, time="time", event="event", group="group", at=None, ci=True, risk_table=True,
              cumulative_events=False, show_p=False, ylab=_SHARED_KM_YLAB, cumulative_incidence=False,
              xlab="Time", palette=None, title=None, medians=False, key="auto"):
    lv = levels(data[group]) if group else ["All"]
    cols = series_colors(palette, lv, KM_ORDER)
    arms = []
    for g in lv:
        d = data[data[group] == g] if group else data
        arms.append(KMArm(str(g), d[time].to_numpy(float), d[event].to_numpy(int), cols[g], ci=ci,
                          **KM_ARM))
    tmax = float(np.nanmax(data[time]))
    xticks = [float(a) for a in at] if at is not None else _nice_ticks(0, tmax)
    if at is None and xticks[-1] < tmax * 0.98:
        xticks.append(xticks[-1] + (xticks[1] - xticks[0]))
    xlim = (0, max(xticks))
    panel = km_panel(arms, xlim=xlim, xticks=xticks, xlabel=xlab,
                     ylabel=None if ylab == _SHARED_KM_YLAB else ylab,
                     cumulative_incidence=cumulative_incidence, at_risk=risk_table,
                     at_risk_at=xticks, cumulative_events=cumulative_events,
                     pvalue="logrank" if show_p else None, legend=None, title=title, label=False)
    base = panel.draw

    def draw(r):
        base(r)
        ax, t = r.axes(), r.theme
        if medians and not cumulative_incidence:
            meds = [(median_survival(f)[0], a.color) for f, a in zip(r.data["fits"], arms)]
            meds = [(m, c) for m, c in meds if np.isfinite(m)]
            if meds:
                ax.plot([0, max(m for m, _ in meds)], [50, 50], color=COLORS["frame"],
                        lw=KM_MEDIAN["guide_lw"], ls=KM_MEDIAN["dash"], zorder=1)
                for m, c in meds:
                    ax.plot([m, m], [0, 50], color=c, lw=KM_MEDIAN["drop_lw"], ls=KM_MEDIAN["dash"],
                            zorder=4)
        if len(arms) > 1 and key:
            loc = key if key != "auto" else ("upper left" if cumulative_incidence else "upper right")
            ax.legend(loc=loc, fontsize=t.small_size, **KM_KEY)
    return Panel(draw, panel.margins, None, title, False)


def km(data, time="time", event="event", group="group", at=None, ci=True, risk_table=True,
       cumulative_events=False, show_p=False, ylab=_SHARED_KM_YLAB, cumulative_incidence=False,
       xlab="Time", journal=None, palette=None, title=None, ax=None, conf=0.95, medians=False,
       key="auto"):
    """NEJM Kaplan-Meier: kit km_panel (step curves in percent, censor ticks, numbers at risk under
    the axis with a bold "No. at Risk" title), the key stacked top right on a white ground.

    ylab: the shared default is replaced by the kit's "Percentage of Patients" (or "Cumulative
    Incidence (%)"), since the axis is in percent. conf: the kit draws 95% limits (log-log); other
    levels are ignored. NEJM-only: medians=True adds the papers' dashed 50% guide and median drop
    lines; key= a legend loc, "auto" (top right; top left for rising curves) or None.
    """
    p = _km_panel(data, time, event, group, at, ci, risk_table, cumulative_events, show_p, ylab,
                  cumulative_incidence, xlab, palette, title, medians, key)
    return render(p, ax, journal=journal, layout="single", axes_h=AXES_H_IN["km"])


# ---- forest ------------------------------------------------------------------------------------
def _forest_rows(data, label, estimate, lower, upper, n, group):
    rows, cur = [], object()
    for _, r in data.iterrows():
        g = r[group] if group else None
        g = None if (g is None or (isinstance(g, float) and math.isnan(g)) or str(g) == "") else g
        if g is not None and g != cur:
            rows.append(ForestRow(str(g), None, None, None, None, 0))
        cur = g if g is not None else object()
        nn = None
        if n and pd.notna(r[n]):
            nn = f"{int(r[n]):,}" if float(r[n]).is_integer() else r[n]
        rows.append(ForestRow(str(r[label]), nn, float(r[estimate]), float(r[lower]),
                              float(r[upper]), 1 if g is not None else 0))
    return rows


def _forest_axis(lo, hi, log, ref):
    if log:
        k = max(1, math.ceil(max(abs(math.log2(lo / ref)), abs(math.log2(hi / ref)))))  # symmetric, as 0.25-4
        a, b = ref * 2.0 ** -k, ref * 2.0 ** k
        ticks = [ref * 2.0 ** j for j in range(-k, k + 1)]
        return (a, b), ticks, [f"{v:g}" for v in ticks]
    ticks = _nice_ticks(min(lo, ref), max(hi, ref), 5)
    ticks = sorted(set(ticks) | {float(ref)})
    lab = [f"{v:g}".replace("-", "−") for v in ticks]
    return (ticks[0], ticks[-1]), ticks, lab


def _forest_panel(data, label="label", estimate="estimate", lower="lower", upper="upper", n=None,
                  group=None, ref=1, log=True, favours=("Favours A", "Favours B"), text_cols=True,
                  xlab="Hazard ratio", title=None, digits=2, widths=None):
    rows = _forest_rows(data, label, estimate, lower, upper, n if text_cols else None, group)
    xlim, xticks, xtl = _forest_axis(float(data[lower].min()), float(data[upper].max()), log, ref)
    w = {**FOREST_W, **(widths or {})}
    head = xlab if "95% CI" in (xlab or "") else f"{(xlab or 'Estimate').title()} (95% CI)"
    d = int(digits)
    est_fmt = f"{{:.{d}f}} ({{:.{d}f}}–{{:.{d}f}})" if text_cols else ""
    if not text_cols:
        w.update(n_w=0.05, est_w=0.1)
    headers = (group and "Subgroup" or "Analysis", "No. of Patients" if n else "", head) if text_cols else None
    return forest_panel(rows, xlim=xlim, xticks=xticks, xticklabels=xtl, log=log, ref=ref,
                        headers=headers, better=tuple(favours) if favours else None, est_fmt=est_fmt,
                        title=title, label=False, **w)


def forest(data, label="label", estimate="estimate", lower="lower", upper="upper", n=None, group=None,
           ref=1, log=True, favours=("Favours A", "Favours B"), text_cols=True, xlab="Hazard ratio",
           ylab=None, journal=None, palette=None, title=None, ax=None, digits=2, widths=None):
    """NEJM forest: kit forest_panel (striped rows, subgroup headers with indented levels, N and
    "estimate (lo–hi)" text columns, black squares, bold "X Better" labels under arrows).

    xlab becomes the estimate column header ("Hazard Ratio (95% CI)"); the axis itself is unlabelled,
    as in the papers. palette and ylab are ignored (NEJM forests are black). NEJM-only: widths=
    {label_w, n_w, est_w} in inches.
    """
    p = _forest_panel(data, label, estimate, lower, upper, n, group, ref, log, favours, text_cols,
                      xlab, title, digits, widths)
    n_rows = len(_forest_rows(data, label, estimate, lower, upper, None, group))
    return render(p, ax, journal=journal, layout="double", axes_h=FOREST_ROW_IN * n_rows + 0.05)


# ---- Grotta ------------------------------------------------------------------------------------
def _grotta_panel(data, group="group", category="category", proportion="proportion",
                  legend_title="Score on the modified Rankin scale", value_labels=True,
                  xlab="Percentage of patients", palette=None, title=None):
    groups = levels(data[group])
    cats = sorted(pd.unique(data[category]))
    tab = (data.pivot_table(index=group, columns=category, values=proportion, aggfunc="sum")
           .reindex(index=groups, columns=cats).fillna(0.0))
    vals = tab.to_numpy(float)
    if vals.sum(axis=1).max() <= 1.0 + 1e-6:
        vals = vals * 100
    cols = list(palette) if palette is not None else ordinal_colors(len(cats))
    dark_from = math.ceil(len(cats) * 4 / 7)        # MRS 4-6 of 7 carry white numbers

    def draw(r):
        t = r.theme
        ax = r.axes()
        plot_grotta(ax, vals, [str(g) for g in groups], colors=cols, bar_height=0.55,
                    value_fmt="{:.1f}" if value_labels else None, dark_from=dark_from,
                    fontsize=t.small_size, label_fontsize=t.label_size,
                    connector_kw=dict(lw=t.axes_lw), xlabel=xlab)
        if legend_title is not None:
            mrs_legend(ax, title=legend_title, colors=cols, labels=[str(c) for c in cats],
                       bbox=(0.5, 1.0), fontsize=t.small_size, title_fontsize=t.small_size,
                       columnspacing=0.9, handlelength=1.0)
    return Panel(draw, lambda t: {"left": GROTTA["label_w"],
                                  "top": t.top + (0.34 if legend_title is not None else 0)},
                 None, title, False)


def grotta(data, group="group", category="category", proportion="proportion",
           legend_title="Score on the modified Rankin scale", value_labels=True,
           xlab="Percentage of patients", ylab=None, journal=None, palette=None, title=None, ax=None):
    """NEJM Grotta bars: kit plot_grotta (slate-blue mRS ramp, dashed connectors between matching
    boundaries, white numbers on the dark segments, bold group labels) with the kit's one-row
    stepped legend above. Proportions summing to 1 are shown as %. ylab is ignored."""
    p = _grotta_panel(data, group, category, proportion, legend_title, value_labels, xlab, palette, title)
    return render(p, ax, journal=journal, layout="double",
                  axes_h=GROTTA["row_in"] * len(levels(data[group])))


# ---- groups: violin and box --------------------------------------------------------------------
def _violin_panel(data, x="x", y="y", points=True, box=True, paired_id=None, xlab=None, ylab=None,
                  palette=None, title=None, show_n=True):
    d = _groups_dict(data, x, y)
    names = list(d)
    lab = {k: (f"{k.replace(' ', chr(10))}\n(n={len(v)})" if show_n else k) for k, v in d.items()}
    vals = {lab[k]: v for k, v in d.items()}
    cols = series_colors(palette, names)
    pid = None
    if paired_id is not None:
        pid = {lab[k]: data.loc[data[x].astype(str) == k, paired_id].tolist() for k in names}
    panel = groups_panel(vals, kind="violin", colors=[cols[k] for k in names], ylabel=ylab,
                         paired_ids=pid, points=points, point_scale=VIOLIN["point_scale"],
                         point_alpha=VIOLIN["point_alpha"], margins={"bottom": VIOLIN["bottom"]},
                         title=title, label=False)
    if xlab:
        base = panel.draw
        panel = Panel(lambda r: (base(r), r.axes().set_xlabel(xlab)), panel.margins, None, title, False)
    return panel


def violin(data, x="x", y="y", points=True, box=True, paired_id=None, xlab=None, ylab=None,
           journal=None, palette=None, title=None, ax=None, show_n=True):
    """NEJM violins (Figure 1 of the genotype-phenotype paper): kit groups_panel(kind="violin"), a
    tinted violin per group with a thick IQR bar and median, every observation sina-jittered on top,
    group labels "name / (n=..)". box is ignored (the kit always draws the IQR bar). paired_id draws
    the kit's grey per-id lines (points then sit unjittered). NEJM-only: show_n."""
    p = _violin_panel(data, x, y, points, box, paired_id, xlab, ylab, palette, title, show_n)
    return render(p, ax, journal=journal, layout="single", axes_h=AXES_H_IN["violin"])


def _boxdot_panel(data, x="x", y="y", xlab=None, ylab=None, palette=None, title=None):
    d = _groups_dict(data, x, y)
    cols = series_colors(palette, list(d))
    rng = np.random.default_rng(42)
    panel = groups_panel(d, kind="box", colors=[cols[k] for k in d], ylabel=ylab, rng=rng,
                         title=title, label=False, **BOXDOT)
    if xlab:
        base = panel.draw
        panel = Panel(lambda r: (base(r), r.axes().set_xlabel(xlab)), panel.margins, None, title, False)
    return panel


def boxdot(data, x="x", y="y", xlab=None, ylab=None, journal=None, palette=None, title=None, ax=None):
    """NEJM box + points (Catheter-to-vessel Figure 1A): kit groups_panel(kind="box"), tinted box with
    a coloured median, 1.5 IQR whiskers, sina-jittered points (seed 42), plain group labels."""
    p = _boxdot_panel(data, x, y, xlab, ylab, palette, title)
    return render(p, ax, journal=journal, layout="single", axes_h=AXES_H_IN["boxdot"])


# ---- scatter with fit --------------------------------------------------------------------------
def _scatter_panel(data, x="x", y="y", group=None, method="lm", ci=True, xlab=None, ylab=None,
                   palette=None, title=None, direct_labels=True):
    if method not in ("lm", "loess"):
        raise ValueError("method must be 'lm' or 'loess'")
    lv = levels(data[group]) if group else [None]
    cols = series_colors(palette, lv) if group else {None: (list(palette)[0] if palette else INK)}

    def draw(r):
        t = r.theme
        ax = r.axes()
        ends = []
        for g in lv:
            d = data[data[group] == g] if group else data
            xx, yy = d[x].to_numpy(float), d[y].to_numpy(float)
            ok = np.isfinite(xx) & np.isfinite(yy)
            xx, yy = xx[ok], yy[ok]
            band = SCATTER["band_alpha"] if ci else 0.0
            plot_correlation(ax, xx, yy, color=cols[g], s=SCATTER["s"] * (1 if group else 1.6),
                             alpha=SCATTER["alpha"], lw=SCATTER["lw"], band_alpha=band,
                             line=(method == "lm"))
            grid = np.linspace(xx.min(), xx.max(), 100)
            if method == "loess":      # the kit has no smoother: the shared lowess (seed 42 bootstrap)
                from ...panels.groups import _loess
                fit, lo, hi = _loess(xx, yy, grid, ci)
                if ci:
                    ax.fill_between(grid, lo, hi, color=tint(cols[g], 0.5), alpha=band, lw=0, zorder=1)
                ax.plot(grid, fit, color=cols[g], lw=SCATTER["lw"], zorder=3)
                ends.append((g, grid[-1], fit[-1]))
            else:
                b, a = np.polyfit(xx, yy, 1)
                ends.append((g, grid[-1], a + b * grid[-1]))
        if group and direct_labels:     # labels at the right end of each fit, in its colour,
            ax.get_ylim()               # pushed apart vertically so close fits keep readable labels
            pt = ax.figure.dpi / 72
            disp = [ax.transData.transform((ex, ey))[1] for _, ex, ey in ends]
            order = np.argsort(disp)[::-1]
            gap, placed = t.small_size * 1.15 * pt, {}
            for i in order:
                y_ = disp[i]
                if placed:
                    y_ = min(y_, min(placed.values()) - gap)
                placed[i] = y_
            for i, (g, ex, ey) in enumerate(ends):
                ax.annotate(str(g), (ex, ey), xytext=(2, (placed[i] - disp[i]) / pt),
                            textcoords="offset points", color=cols[g], fontsize=t.small_size,
                            ha="left", va="center")
        ax.set_xlabel(xlab or "")
        ax.set_ylabel(ylab or "")
    return Panel(draw, {"right": 0.5 if (group and direct_labels) else 0.2}, None, title, False)


def scatter_fit(data, x="x", y="y", group=None, method="lm", ci=True, xlab=None, ylab=None,
                journal=None, palette=None, title=None, ax=None, direct_labels=True):
    """NEJM scatter (Catheter-to-vessel Figure 1B): kit plot_correlation once per group (small points,
    least-squares line with its 95% band in a tint), each fit labelled at its right end instead of a
    legend. method="loess" keeps the kit's point style with the shared lowess line and bootstrap band."""
    p = _scatter_panel(data, x, y, group, method, ci, xlab, ylab, palette, title, direct_labels)
    return render(p, ax, journal=journal, layout="single", axes_h=AXES_H_IN["scatter_fit"])


# ---- estimates (point-range) -------------------------------------------------------------------
def _estimates_panel(data, label="label", estimate="estimate", lower="lower", upper="upper",
                     group=None, ref=None, log=False, xlab="Estimate (95% CI)", ylab=None,
                     palette=None, title=None, wrap=10):
    cats = levels(data[label])
    names = levels(data[group]) if group else ["Estimate"]
    series = {}
    for g in names:
        d = data[data[group] == g] if group else data
        d = d.set_index(label).reindex(cats)
        series[str(g)] = tuple(d[c].to_numpy(float) for c in (estimate, lower, upper))
    cols = series_colors(palette, list(series), POINT_ORDER)

    def draw(r):
        t = r.theme
        ax = r.axes()
        plot_point_range(ax, ["\n".join(textwrap.wrap(str(c), wrap)) or str(c) for c in cats], series,
                         colors=[cols[k] for k in series], offset=0.2, ms=t.font_size * 0.75,
                         capsize=t.font_size * 0.5, lw=t.line_lw * 0.9, zero_line=ref, xpad=0.55)
        if log:
            ax.set_yscale("log")
        ax.set_ylabel(ylab or xlab or "")
        if len(series) > 1:
            dot_legend(ax, list(series), [cols[k] for k in series], ms=t.font_size * 0.7,
                       fontsize=t.small_size)
    return Panel(draw, {"bottom": 0.62, "top": 0.4 if group else 0.26}, None, title, False)


def estimates(data, label="label", estimate="estimate", lower="lower", upper="upper", group=None,
              ref=None, log=False, xlab="Estimate (95% CI)", ylab=None, journal=None, palette=None,
              title=None, ax=None, wrap=10):
    """NEJM point estimates: kit plot_point_range (categories along x, round points with vertical
    capped CIs, bold category labels, dashed reference line at `ref`, series dodged and keyed with
    the kit's dot legend). The estimate axis is vertical, so its title is ylab, else xlab."""
    p = _estimates_panel(data, label, estimate, lower, upper, group, ref, log, xlab, ylab, palette,
                         title, wrap)
    return render(p, ax, journal=journal, layout="single", axes_h=AXES_H_IN["estimates"])


# ---- trajectory --------------------------------------------------------------------------------
def _trajectory_panel(data, time="time", estimate="estimate", lower="lower", upper="upper",
                      group="group", markers=True, xlab="Time", ylab="Estimate (95% CI)", palette=None,
                      title=None):
    lv = levels(data[group]) if group else [None]
    if palette is not None:
        lc = series_colors(palette, lv)
        pairs = {g: (lc[g], tint(lc[g], 0.55)) for g in lv}
    else:
        extra = [COLORS[k] for k in ("orange", "blue", "green", "dark_blue")]
        seq = [(COLORS[a], COLORS[b]) for a, b in TRAJ_ORDER] + [(c, tint(c, 0.55)) for c in extra]
        pairs = {g: seq[i % len(seq)] for i, g in enumerate(lv)}

    def draw(r):
        t = r.theme
        ax = r.axes()
        for g in lv:
            d = (data[data[group] == g] if group else data).sort_values(time)
            plot_trajectory(ax, d[time].to_numpy(float), d[estimate].to_numpy(float),
                            d[lower].to_numpy(float), d[upper].to_numpy(float), color=pairs[g][0],
                            band_color=pairs[g][1], lw=t.line_lw * 1.15, label=str(g))
        ax.set_xlabel(xlab or "")
        ax.set_ylabel(ylab or "")
        if group:
            band_legend(ax, [str(g) for g in lv], [pairs[g][0] for g in lv], [pairs[g][1] for g in lv],
                        loc="upper left", fontsize=t.small_size)
    return Panel(draw, {}, None, title, False)


def trajectory(data, time="time", estimate="estimate", lower="lower", upper="upper", group="group",
               markers=True, xlab="Time", ylab="Estimate (95% CI)", journal=None, palette=None,
               title=None, ax=None):
    """NEJM trajectory: kit plot_trajectory (line over an opaque light band with hairline edges; the
    kit's red / teal pairs) and band_legend. markers is ignored: the kit draws no markers on
    modelled trajectories."""
    p = _trajectory_panel(data, time, estimate, lower, upper, group, markers, xlab, ylab, palette, title)
    return render(p, ax, journal=journal, layout="single", axes_h=AXES_H_IN["trajectory"])


# ---- volcano -----------------------------------------------------------------------------------
def _volcano_panel(data, effect="effect", p="p", label=None, fdr=None, n_label=10,
                   thresholds=(0.05, 1), xlab=None, ylab=None, palette=None, title=None):
    up, down = (list(palette)[:2] if palette is not None else (COLORS["red"], COLORS["teal"]))
    panel = volcano_panel(data[effect].to_numpy(float), data[p].to_numpy(float),
                          data[label].astype(str).tolist() if label else None,
                          fc_thresh=thresholds[1], p_thresh=thresholds[0],
                          padj=data[fdr].to_numpy(float) if fdr else None,
                          label_top=max(0, int(math.ceil(n_label / 2))) if label else 0,
                          up_color=up, down_color=down, italic=True, title=title, label=False)
    base = panel.draw

    def draw(r):
        base(r)
        ax = r.axes()
        if xlab:
            ax.set_xlabel(xlab)
        if ylab:
            ax.set_ylabel(ylab)
    return Panel(draw, panel.margins, None, title, False)


def volcano(data, effect="effect", p="p", label=None, fdr=None, n_label=10, thresholds=(0.05, 1),
            xlab="Effect (log2 fold change)", ylab="-log10 P", journal=None, palette=None, title=None,
            ax=None):
    """NEJM volcano: kit volcano_panel (grey non-significant cloud, red up / teal down, dashed
    threshold guides, the top hits stacked outside each wing with leader lines, italic names).
    n_label is split between the two wings. The shared default xlab/ylab become the kit's labels."""
    xlab = None if xlab == "Effect (log2 fold change)" else xlab
    ylab = None if ylab == "-log10 P" else ylab
    pn = _volcano_panel(data, effect, p, label, fdr, n_label, thresholds, xlab, ylab, palette, title)
    return render(pn, ax, journal=journal, layout="single", axes_h=AXES_H_IN["volcano"])


# ---- CONSORT -----------------------------------------------------------------------------------
def _steps(data, steps):
    from ...panels.outcomes import steps_from_frame
    s = steps if steps is not None else data
    return steps_from_frame(s) if isinstance(s, pd.DataFrame) else list(s)


def _consort_panel(data=None, steps=None, excluded_label="Excluded", title=None):
    pre = []
    for st in _steps(data, steps):
        pre.append(f"{int(st['n']):,} {st['label']}")
        exc = list(st.get("excluded") or [])
        if exc:
            tot = sum(int(e["n"]) for e in exc)
            pre.append(Exit(f"{tot:,} {excluded_label}", [(f"{int(e['n']):,}", str(e["reason"]))
                                                          for e in exc]))
    style = ConsortStyle(size=7.5 * 0.96, edge=CONSORT_EDGE)
    return consort_panel(pre, style=style, title=title, label=False)


def consort(data=None, steps=None, excluded_label="Excluded", xlab=None, ylab=None, journal=None,
            palette=None, title=None, ax=None):
    """NEJM CONSORT: kit Consort (count-first box text, a central trunk, exclusion boxes to the right
    with hanging count columns, thin grey rules). With a new figure, its height is the diagram's
    measured height. xlab, ylab and palette are ignored."""
    p = _consort_panel(data, steps, excluded_label, title)
    return render(p, ax, journal=journal, layout="single", axes_h=2.0)


PANEL_BUILDERS = {"km": _km_panel, "forest": _forest_panel, "grotta": _grotta_panel,
                  "violin": _violin_panel, "boxdot": _boxdot_panel, "scatter_fit": _scatter_panel,
                  "estimates": _estimates_panel, "trajectory": _trajectory_panel,
                  "volcano": _volcano_panel, "consort": _consort_panel}


def panel(name, *args, title=None, letter=None, margins=None, **kw):
    """The kit Panel for a figlib panel, to place in a kit Composite row (exemplars):

        fig = Composite(width="nejm", theme=theme())
        fig.row([panel("km", surv, title="Overall Survival"), panel("violin", cont, x="group", y="y")])

    letter: None for the Composite's next letter, False for none, or a string (named so that a panel's
    own `label=` column argument passes through).
    """
    from dataclasses import replace
    p = PANEL_BUILDERS[name](*args, title=title, **kw)
    if margins:
        base = p.margins
        p = replace(p, margins=lambda t: {**(base(t) if callable(base) else base), **margins})
    return replace(p, label=letter)


__all__ = ["km", "forest", "grotta", "violin", "boxdot", "scatter_fit", "estimates", "trajectory",
           "volcano", "consort", "panel", "titled"]
