"""Kaplan-Meier panel with confidence band, censor ticks and a numbers-at-risk table.

Adapted from ~/KundishoraLab/figure-templates/nejm_plots/km.py (kaplan_meier with Greenwood
variance and log(-log) limits, logrank_test, plot_km, add_at_risk_table) (2026-12-03).
Changes: the journal profile drives colours, line widths and type sizes; survival is on the
0-1 scale; the table sits under the axes with row labels right-aligned to the y axis.
"""
from __future__ import annotations

import copy
from dataclasses import dataclass

import numpy as np
from matplotlib.ticker import MaxNLocator
from matplotlib.transforms import ScaledTranslation, blended_transform_factory
from scipy import stats

from ..fmt import fmt_p
from ._common import colors, finish, legend, levels, lw, setup


@dataclass
class KMFit:
    t: np.ndarray
    s: np.ndarray
    lo: np.ndarray
    hi: np.ndarray
    censor_t: np.ndarray
    censor_s: np.ndarray
    time: np.ndarray
    event: np.ndarray
    label: str = ""

    def at_risk(self, at):
        return np.array([(self.time >= a).sum() for a in at])

    def cum_events(self, at):
        return np.array([((self.time <= a) & (self.event == 1)).sum() for a in at])

    def survival_at(self, at):
        idx = np.searchsorted(self.t, np.asarray(at, float), side="right") - 1
        return self.s[np.clip(idx, 0, None)]


def kaplan_meier(time, event, conf=0.95, label="") -> KMFit:
    """Product-limit estimate, Greenwood variance, log(-log) confidence limits."""
    time = np.asarray(time, float)
    event = np.asarray(event).astype(int)
    z = stats.norm.ppf(0.5 + conf / 2)
    ts, ss, los, his = [0.0], [1.0], [1.0], [1.0]
    s, gw = 1.0, 0.0
    for t in np.unique(time[event == 1]):
        n = (time >= t).sum()
        d = ((time == t) & (event == 1)).sum()
        s *= 1 - d / n
        gw = gw + d / (n * (n - d)) if n > d else np.inf
        if 0 < s < 1 and np.isfinite(gw):
            se = np.sqrt(gw) / abs(np.log(s))
            lo, hi = s ** np.exp(z * se), s ** np.exp(-z * se)
        elif s <= 0:
            lo = hi = 0.0
        else:
            lo = hi = s
        ts.append(t); ss.append(s); los.append(lo); his.append(hi)
    if time.max() > ts[-1]:
        ts.append(time.max()); ss.append(ss[-1]); los.append(los[-1]); his.append(his[-1])
    fit = KMFit(np.array(ts), np.array(ss), np.array(los), np.array(his),
                np.array([]), np.array([]), time, event, label)
    ct = np.sort(time[event == 0])
    fit.censor_t, fit.censor_s = ct, fit.survival_at(ct)
    return fit


def logrank_test(fits):
    """k-group log-rank test. Returns (chi2, p)."""
    times = np.concatenate([f.time for f in fits])
    events = np.concatenate([f.event for f in fits])
    k = len(fits)
    U, V = np.zeros(k), np.zeros((k, k))
    for t in np.unique(times[events == 1]):
        n_g = np.array([(f.time >= t).sum() for f in fits], float)
        d_g = np.array([((f.time == t) & (f.event == 1)).sum() for f in fits], float)
        n, d = n_g.sum(), d_g.sum()
        if n < 2:
            continue
        U += d_g - d * n_g / n
        V += d * (n - d) / (n - 1) / n ** 2 * (np.diag(n_g) * n - np.outer(n_g, n_g))
    chi2 = float(U[:-1] @ np.linalg.pinv(V[:-1, :-1]) @ U[:-1])
    return chi2, float(stats.chi2.sf(chi2, k - 1))


def _truncate(f: KMFit, xmax):
    if f.t[-1] <= xmax:
        return f
    k = np.searchsorted(f.t, xmax, side="right")
    g = copy.copy(f)
    g.t = np.r_[f.t[:k], xmax]
    g.s, g.lo, g.hi = (np.r_[a[:k], a[k - 1]] for a in (f.s, f.lo, f.hi))
    m = f.censor_t <= xmax
    g.censor_t, g.censor_s = f.censor_t[m], f.censor_s[m]
    return g


def _risk_table(ax, prof, fits, at, cumulative_events, palette_map):
    fig, fs = ax.figure, prof["base_size"]
    row_h = fs * 1.45
    top = fs * 3.6                      # below tick labels and the x-axis title
    tr = blended_transform_factory(ax.transData, ax.transAxes)

    lab_dx = -(fs * 1.3 + 4)            # clear of a centred count at x = 0

    def off(pts, dx=0.0):
        return ScaledTranslation(dx / 72, -pts / 72, fig.dpi_scale_trans)

    title = "No. at risk (cumulative events)" if cumulative_events else "No. at risk"
    ax.text(0, 0, title, transform=ax.transAxes + off(top, lab_dx), ha="right", va="center",
            fontsize=fs, fontweight="bold", clip_on=False)
    for i, f in enumerate(fits):
        y = top + (i + 1) * row_h
        ax.text(0, 0, f.label, transform=ax.transAxes + off(y, lab_dx), ha="right", va="center",
                fontsize=fs, color=palette_map[f.label], clip_on=False)
        for a, n_, e_ in zip(at, f.at_risk(at), f.cum_events(at)):
            ax.text(a, 0, f"{n_} ({e_})" if cumulative_events else f"{n_}",
                    transform=tr + off(y), ha="center", va="center", fontsize=fs, clip_on=False)


def km(data, time="time", event="event", group="group", at=None, ci=True, risk_table=True, cumulative_events=False,
       show_p=False, ylab="Survival probability", cumulative_incidence=False, xlab="Time",
       journal=None, palette=None, title=None, ax=None, conf=0.95):
    """Kaplan-Meier curves by `group` with an optional numbers-at-risk table.

    cumulative_incidence=True draws 1 - S(t) (overstates incidence under competing risks).
    show_p=True writes the log-rank P in the journal format (the NEJM convention).
    """
    ax, prof = setup(ax, journal, height_mm=80 if risk_table else 65)
    if cumulative_incidence and ylab == "Survival probability":
        ylab = "Cumulative incidence"
    groups = levels(data[group])
    cmap_ = colors(prof, palette, groups)
    tmax = float(data[time].max())
    if at is None:
        at = MaxNLocator(nbins=6, steps=[1, 2, 2.5, 5, 10], integer=True).tick_values(0, tmax)
        at = [a for a in at if 0 <= a <= tmax * 1.02]
    at = list(at)
    xmax = max(at[-1], 0) if at[-1] >= tmax * 0.9 else tmax
    fits = []
    for g in groups:
        sub = data[data[group] == g]
        f = _truncate(kaplan_meier(sub[time], sub[event], conf, str(g)), xmax)
        tf = (lambda v: 1 - v) if cumulative_incidence else (lambda v: v)
        c = cmap_[g]
        if ci:
            ax.fill_between(f.t, tf(f.lo), tf(f.hi), step="post", color=c,
                            alpha=prof["ci_alpha"], lw=0, zorder=1)
        ax.step(f.t, tf(f.s), where="post", color=c, lw=lw(prof, 2.2), label=str(g), zorder=3)
        if len(f.censor_t):
            ax.plot(f.censor_t, tf(f.censor_s), ls="none", marker="|", ms=prof["point_size"] * 2.5,
                    mew=lw(prof, 1.2), color=c, zorder=4)
        fits.append(f)
    ax.set_xlim(0, xmax)
    ax.set_xticks(at)
    ax.set_ylim(0, 1.0)
    ax.set_yticks(np.linspace(0, 1, 6))
    ax.margins(x=0)
    finish(ax, prof, xlab=xlab, ylab=ylab, title=title)
    legend(ax, prof, loc="upper right" if cumulative_incidence else "lower left")
    if show_p and len(fits) > 1:
        ax.text(0.97, 0.97 if not cumulative_incidence else 0.03,
                fmt_p(logrank_test(fits)[1], prof), transform=ax.transAxes, ha="right",
                va="top" if not cumulative_incidence else "bottom", fontsize=prof["base_size"])
    if risk_table:
        _risk_table(ax, prof, fits, at, cumulative_events, {f.label: cmap_[g] for f, g in zip(fits, groups)})
    ax._figlib_fits = fits
    return ax
