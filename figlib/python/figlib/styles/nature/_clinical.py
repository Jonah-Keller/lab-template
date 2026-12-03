"""Nature Medicine clinical panels: km, forest, love, consort, violin (raincloud).

Ported 2026-12-03 (R -> Python, same look as the R versions in figlib/R/R/style_nature_clinical.R):
  km      ~/NeuroVERT/gbm-testosterone/analysis/figures/helpers/km_panel.R (km_panel_draw,
          km_risk_strip; ggsurvplot call of fig2/e_survival/05_main_composite.R)
  forest  .../helpers/forest_panel.R (forest_panel) and 05_main_composite.R (p_forest)
  love    .../figures/fig1/05_efigures.R (love_panel)
  consort .../figures/fig1/08_efig1_consort.R (box registry, rounded boxes, side-arm exclusions)
  violin  .../helpers/fig2_style.R (fig2_raincloud_layers, theme_fig2_nm) as used by
          fig2/b_in_gbm_raincloud/01_main.R (build_panel)
What changed: cohort / gene / drug names and the paper's numbers are gone; row order, group levels
and axis limits come from the data; text is set at the one Nature profile (7 pt, 6 pt ticks).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from matplotlib.transforms import ScaledTranslation, blended_transform_factory
from matplotlib.ticker import MaxNLocator

from ...panels._common import levels, setup
from ...panels.km import _truncate, kaplan_meier
from ...panels.outcomes import steps_from_frame
from . import _theme as T


# ---- Kaplan-Meier --------------------------------------------------------------------------
def _risk_strip(ax, fits, at, cols, cumulative_events):
    """km_risk_strip: 'Number at risk' in mid grey, one row per group (last group on top), dark-grey
    counts, and a short line in the curve's colour keying each row, left of the panel."""
    fig = ax.figure
    tr = blended_transform_factory(ax.transData, ax.transAxes)

    def off(pts, dx=0.0):
        return ScaledTranslation(dx / 72, -pts / 72, fig.dpi_scale_trans)

    top, row_h = T.BASE_PT * 3.4, T.BASE_PT * 1.35
    title = "Number at risk (cumulative events)" if cumulative_events else "Number at risk"
    ax.text(0, 0, title, transform=ax.transAxes + off(top, -T.BASE_PT * 6.5), ha="left", va="center",
            fontsize=T.BASE_PT, color=T.GREY_MID, clip_on=False)
    for i, f in enumerate(reversed(fits)):
        y = top + (i + 1) * row_h
        ax.annotate("", xy=(0, 0), xycoords=ax.transAxes + off(y, -T.BASE_PT * 0.9),
                    xytext=(0, 0), textcoords=ax.transAxes + off(y, -T.BASE_PT * 3.0),
                    arrowprops=dict(arrowstyle="-", color=cols[f.label], lw=T.gg(1.1),
                                    shrinkA=0, shrinkB=0), annotation_clip=False).set_gid("nature_risk_key")
        ax.text(0, 0, f.label, transform=ax.transAxes + off(y, -T.BASE_PT * 3.4), ha="right",
                va="center", fontsize=T.BASE_PT, color=T.GREY_DARK, clip_on=False)
        for a, n_, e_ in zip(at, f.at_risk(at), f.cum_events(at)):
            ax.text(a, 0, f"{n_} ({e_})" if cumulative_events else f"{n_}", transform=tr + off(y),
                    ha="center", va="center", fontsize=T.BASE_PT, color=T.GREY_DARK, clip_on=False,
                    gid="nature_risk_count")


def km(data, time="time", event="event", group="group", at=None, ci=True, risk_table=True,
       cumulative_events=False, show_p=False, ylab="Survival probability", cumulative_incidence=False,
       xlab="Time", journal=None, palette=None, title=None, ax=None, conf=0.95, legend_title=None):
    """Nature Medicine KM (km_panel.R): survminer look with no censor ticks, a light 0.12 CI band, curves
    from the white-to-magenta ramp (K groups at ramp positions 20..90, light = first level), legend on
    top with an optional title, and the 'Number at risk' strip keyed by short coloured lines.
    show_p is ignored (Nature puts P in the legend, not on the panel)."""
    ax, prof = setup(ax, journal, height_mm=80 if risk_table else 62)
    if cumulative_incidence and ylab == "Survival probability":
        ylab = "Cumulative incidence"
    groups = [str(g) for g in levels(data[group])]
    cols = T.group_colors(groups, palette, T.km_palette(len(groups)))
    tmax = float(data[time].max())
    if at is None:
        at = MaxNLocator(nbins=6, steps=[1, 2, 2.5, 5, 10], integer=True).tick_values(0, tmax)
        at = [a for a in at if 0 <= a <= tmax * 1.02]
    at = list(at)
    xmax = at[-1] if at[-1] >= tmax * 0.9 else tmax
    tf = (lambda v: 1 - v) if cumulative_incidence else (lambda v: v)
    fits = []
    for g in groups:
        sub = data[data[group].astype(str) == g]
        f = _truncate(kaplan_meier(sub[time], sub[event], conf, g), xmax)
        if ci:
            ax.fill_between(f.t, tf(f.lo), tf(f.hi), step="post", color=cols[g], alpha=T.KM_CI_ALPHA,
                            lw=0, zorder=1)
        ax.step(f.t, tf(f.s), where="post", color=cols[g], lw=T.gg(1.0), label=g, zorder=3)
        fits.append(f)
    ax.set_xlim(0, xmax)
    ax.set_xticks(at)
    ax.set_ylim(0, 1.0)
    ax.set_yticks(np.linspace(0, 1, 5))
    T.style(ax, xlab=xlab, ylab=ylab, title=title)
    h = [Line2D([], [], color=cols[g], lw=T.gg(1.0)) for g in groups]
    leg = T.top_legend(ax, h, groups)
    if legend_title:
        leg.set_title(legend_title, prop={"size": T.TICK_PT})
    if risk_table:
        _risk_strip(ax, fits, at, cols, cumulative_events)
    ax._figlib_fits = fits
    return ax


# ---- forest --------------------------------------------------------------------------------
_FOREST_BREAKS = (0.25, 0.5, 0.75, 1, 1.25, 1.5, 2, 3, 4)


def _is_summary(data, label, group):
    lab = data[label].astype(str)
    s = lab.str.match(r"(?i)^(overall|pooled|meta|all)\b")
    if group is not None:
        s = s | data[group].isna() | (data[group].astype(str).str.strip() == "")
    return s.to_numpy()


def forest(data, label="label", estimate="estimate", lower="lower", upper="upper", n=None, group=None,
           ref=1, log=True, favours=("Favours A", "Favours B"), text_cols=True, xlab="Hazard ratio",
           ylab=None, journal=None, palette=None, title=None, ax=None, digits=2, summary=None):
    """Nature Medicine forest (forest_panel.R): one colour, circles (size 2.6) with 0.22-high whisker
    caps, the summary row as a larger diamond, a dashed grey reference line, log axis with breaks
    0.5, 0.75, 1, 1.25, 1.5, 2 (widened to the data), no text columns and no 'Favours' labels.
    favours, text_cols, n and digits are ignored by this design. `group` is used only to find summary
    rows (rows with no group); `summary` (a boolean column) overrides that. `palette[0]` sets the colour."""
    d = data[np.isfinite(data[estimate].astype(float))].reset_index(drop=True)
    ax, prof = setup(ax, journal, height_mm=max(40, 10 + 5.5 * len(d)), layout="single")
    col = (list(palette.values()) if isinstance(palette, dict) else list(palette))[0] if palette else T.MAGENTA[3]
    summ = d[summary].astype(bool).to_numpy() if summary else _is_summary(d, label, group)
    ys = np.arange(len(d))[::-1]
    est, lo, hi = (d[c].astype(float).to_numpy() for c in (estimate, lower, upper))
    ax.axvline(ref, color=T.GREY50, ls=(0, (3, 3)), lw=T.gg(0.4), zorder=1)
    cap = 0.11
    for y, e, a, b, s in zip(ys, est, lo, hi, summ):
        ax.plot([a, b], [y, y], color=col, lw=T.gg(0.6), zorder=2, solid_capstyle="butt")
        for v in (a, b):
            ax.plot([v, v], [y - cap, y + cap], color=col, lw=T.gg(0.6), zorder=2)
        ax.scatter([e], [y], marker="D" if s else "o", s=(4.2 * 1.6 if s else 2.6 * 2.2) ** 2 / (2.0 if s else 1.0),
                   color=col, edgecolors=col, lw=0.4, zorder=3, gid="nature_forest_summary" if s else None)
    if log:
        ax.set_xscale("log")
        x_lo, x_hi = min(0.5, np.nanmin(lo)), max(2.0, np.nanmax(hi))
        ax.set_xlim(x_lo * 0.97, x_hi * 1.03)
        br = [b for b in _FOREST_BREAKS if x_lo <= b <= x_hi]
        ax.set_xticks(br)
        ax.set_xticklabels([f"{b:g}" for b in br])
        ax.minorticks_off()
    ax.set_yticks(ys)
    ax.set_yticklabels(d[label].astype(str))
    ax.set_ylim(-0.6, len(d) - 0.4)
    T.style(ax, xlab=xlab, ylab=ylab, title=title)
    ax.tick_params(axis="y", labelsize=T.BASE_PT)
    return ax


# ---- love plot -----------------------------------------------------------------------------
def love(data, covariate="covariate", smd_before="smd_before", smd_after="smd_after", threshold=0.1,
         absolute=True, labels=("Before matching", "After matching"),
         xlab="Absolute standardized mean difference", ylab=None, journal=None, palette=None, title=None,
         ax=None):
    """Love plot of 05_efigures.R love_panel: rows sorted by the before-matching SMD, a grey-80 segment
    from after to before, open grey circles (before) and filled slate circles (after), a dashed amber
    threshold line, x from 0. `palette` = (before, after) colours."""
    d = data[[covariate, smd_before, smd_after]].copy()
    if absolute:
        d[smd_before], d[smd_after] = d[smd_before].abs(), d[smd_after].abs()
    d = d.dropna(subset=[smd_before]).sort_values(smd_before).reset_index(drop=True)
    ax, prof = setup(ax, journal, height_mm=max(40, 12 + 5 * len(d)))
    c_before, c_after = (list(palette)[:2] if palette else [T.GREY45, T.SLATE])
    y = np.arange(len(d))
    ax.axvline(threshold, color=T.REF_AMBER, ls=(0, (2, 2)), lw=T.gg(0.4), zorder=1)
    if not absolute:
        ax.axvline(-threshold, color=T.REF_AMBER, ls=(0, (2, 2)), lw=T.gg(0.4), zorder=1)
        ax.axvline(0, color=T.RULE, lw=T.gg(0.3), zorder=1)
    for yi, a, b in zip(y, d[smd_after], d[smd_before]):
        ax.plot([a, b], [yi, yi], color=T.GREY80, lw=T.gg(0.3), zorder=1)
    ms = (1.6 * 2.2) ** 2
    ax.scatter(d[smd_before], y, s=ms, facecolor="white", edgecolor=c_before, lw=0.6, zorder=2,
               label=labels[0])
    ax.scatter(d[smd_after], y, s=ms, color=c_after, lw=0, zorder=3, label=labels[1])
    if absolute:
        ax.set_xlim(0, max(0.45, float(d[smd_before].max()) * 1.05))
    ax.set_yticks(y)
    ax.set_yticklabels(d[covariate].astype(str))
    ax.set_ylim(-0.7, len(d) - 0.3)
    T.style(ax, xlab=xlab, ylab=ylab, title=title)
    T.legend(ax, loc="lower right")
    return ax


# ---- CONSORT -------------------------------------------------------------------------------
def _box(ax, cx, cy, w, h, lines, border, lw):
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle="round,pad=0,rounding_size=2.2",
                                fc=T.GREY[0], ec=border, lw=lw, zorder=1, gid="nature_consort_box",
                                mutation_aspect=1))
    sp = 4.2
    y0 = cy + (len(lines) - 1) * sp / 2
    for i, (txt, weight, size) in enumerate(lines):
        ax.text(cx, y0 - i * sp, txt, ha="center", va="center", fontsize=size, fontweight=weight,
                color="black", zorder=2)


def _arrow(ax, x0, y0, x1, y1, head=True):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>,head_length=3,head_width=1.6"
                                 if head else "-", color=T.ARROW, lw=T.gg(0.5), shrinkA=0, shrinkB=0,
                                 mutation_scale=1, zorder=0))


def consort(data=None, steps=None, excluded_label="Excluded", xlab=None, ylab=None, journal=None,
            palette=None, title=None, ax=None):
    """CONSORT flow of 08_efig1_consort.R: explicit boxes on a 0-100 canvas, rounded corners, a pale
    fill with a thin grey border, bold first line and bold 'n = ' line, side-arm exclusion boxes to the
    right of the spine, closed arrowheads, the final cohort outlined in the accent colour.
    `palette[0]` sets the accent."""
    if steps is None:
        steps = steps_from_frame(data) if isinstance(data, pd.DataFrame) else data
    ax, prof = setup(ax, journal, height_mm=90)
    accent = (list(palette)[0] if palette else T.SLATE)
    k = len(steps)
    gap = 100 / max(k, 1)
    ys = [100 - gap * (i + 0.5) for i in range(k)]
    bh = min(16.0, gap * 0.55)
    for i, (st, cy) in enumerate(zip(steps, ys)):
        last = i == k - 1
        lines = [(str(st["label"]), "bold", T.BASE_PT), (f"n = {int(st['n']):,}", "bold", T.BASE_PT)]
        _box(ax, 33, cy, 56, bh, lines, accent if last else T.BOX_BORDER, T.gg(1.4 if last else 0.8))
        if not last:
            _arrow(ax, 33, cy - bh / 2, 33, ys[i + 1] + bh / 2)
            exc = st.get("excluded") or []
            if exc:
                ey = (cy + ys[i + 1]) / 2
                elines = [(excluded_label, "bold", T.TICK_PT)] + [
                    (f"{e['reason']} (n = {int(e['n']):,})", "normal", T.TICK_PT) for e in exc]
                eh = 3.6 + 3.9 * len(elines)
                _arrow(ax, 33, ey, 66, ey)
                _box(ax, 83, ey, 34, eh, [(t, w, s) for t, w, s in elines], T.BOX_BORDER, T.gg(0.8))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=T.TITLE_PT, fontweight="bold", loc="left")
    return ax


# ---- raincloud (violin) --------------------------------------------------------------------
def violin(data, x="x", y="y", points=True, box=True, paired_id=None, xlab=None, ylab=None, journal=None,
           palette=None, title=None, ax=None):
    """Raincloud of fig2_style.R fig2_raincloud_layers: width-scaled trimmed violin (alpha 0.45, grey-25
    outline), a slim white box (width 0.10, no outliers), grey-40 jittered points (alpha 0.35), the
    theme_fig2_nm grey-92 grid, 45-degree group labels and a centred bold title.
    paired_id joins each id's points with a thin grey line (not in the source; drawn under the points)."""
    ax, prof = setup(ax, journal, height_mm=65)
    xs = levels(data[x])
    cols = T.group_colors(xs, palette, T.FAMILY_CORE)
    vals = [data.loc[data[x] == g, y].dropna().to_numpy(float) for g in xs]
    pos = np.arange(len(xs))
    vp = ax.violinplot([v for v in vals], positions=pos, widths=0.9, showextrema=False)
    for body, g in zip(vp["bodies"], xs):
        body.set_facecolor(cols[g]); body.set_alpha(0.45)
        body.set_edgecolor(T.GREY25); body.set_linewidth(T.gg(0.3))
        body.set_gid("nature_raincloud_violin")
    if box:
        ax.boxplot(vals, positions=pos, widths=0.10, patch_artist=True, showfliers=False,
                   medianprops=dict(color="black", lw=T.gg(0.3)), whiskerprops=dict(lw=T.gg(0.3)),
                   capprops=dict(lw=0), boxprops=dict(lw=T.gg(0.3), facecolor="white", edgecolor="black"))
    rng = np.random.default_rng(42)
    jit = {g: rng.uniform(-0.10, 0.10, len(v)) for g, v in zip(xs, vals)}
    if paired_id is not None:
        wide = data.pivot_table(index=paired_id, columns=x, values=y, aggfunc="first")
        for _, r in wide.iterrows():
            ax.plot(pos, [r.get(g, np.nan) for g in xs], color=T.GREY75, lw=0.3, alpha=0.5, zorder=1)
    if points:
        for p_, g, v in zip(pos, xs, vals):
            ax.scatter(p_ + jit[g], v, s=(0.35 * 2.2) ** 2 * 2, color=T.GREY40, alpha=0.35, lw=0, zorder=3)
    ax.set_xticks(pos)
    ax.set_xticklabels([str(g) for g in xs], rotation=45, ha="right", rotation_mode="anchor")
    T.style(ax, xlab=xlab, ylab=ylab, grid="both", title=None)
    for sp in ax.spines.values():
        sp.set_color("black")
    if title:
        ax.set_title(title, fontsize=T.TITLE_PT + 0.5, fontweight="bold", loc="center", pad=3)
    return ax
