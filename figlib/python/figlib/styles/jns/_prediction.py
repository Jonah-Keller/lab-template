"""JNS prediction-model panels: ROC curves and calibration (new panels, not yet in the contract).

Ported 2026-12-03 from
  roc:         ~/NeuroVERT/causal_ml/scripts/generate_manuscript_figures.R (p2a) and
               make_figure2_extval_postop_v4.R (p2a: several cohorts/models, AUC in the legend,
               boxed legend inside the panel, dashed diagonal, equal aspect), with the legend label
               format of ~/NeuroVERT/Frality_Score/analysis/helpers/visualization.R
               (plot_roc_comparison: "<model> (AUC = 0.xxx)")
  calibration: generate_manuscript_figures.R (ps3: deciles of predicted probability as points
               sized by n, LOESS curve, dashed identity line, equal 0-1 axes) and the Frailty
               visualization.R plot_calibration (same design)
Changes: pROC -> an in-house empirical ROC and DeLong AUC variance (the pROC defaults), drawn in
the JNS house theme. The LOESS is fitted to the patient-level outcomes (degree 1, span 0.75, no
robustness iterations; R loess(degree = 1) gives the same curve) instead of to the ten bin means,
and a strip under the panel shows the predictions of patients with (up) and without (down) the
outcome, as in rms::val.prob.
"""
from __future__ import annotations

import numpy as np
from scipy import stats

from ...panels._common import levels
from . import _theme as T


# ---- statistics ------------------------------------------------------------------------------
def roc_curve(y, s):
    """Empirical ROC (higher score = positive): arrays fpr, tpr from (0, 0) to (1, 1)."""
    y, s = np.asarray(y, int), np.asarray(s, float)
    o = np.argsort(-s, kind="mergesort")
    y, s = y[o], s[o]
    last = np.r_[np.diff(s) != 0, True]          # one point per distinct threshold
    tp, fp = np.cumsum(y)[last], np.cumsum(1 - y)[last]
    return np.r_[0, fp / fp[-1]], np.r_[0, tp / tp[-1]]


def auc_delong(y, s, conf=0.95):
    """AUC with the DeLong variance (pROC::ci.auc default): (auc, lower, upper)."""
    y, s = np.asarray(y, int), np.asarray(s, float)
    x, z = s[y == 1], s[y == 0]
    m, n = len(x), len(z)
    r_all = stats.rankdata(np.r_[x, z])
    v10 = (r_all[:m] - stats.rankdata(x)) / n          # P(X > Z) + 0.5 P(X = Z), per positive
    v01 = 1 - (r_all[m:] - stats.rankdata(z)) / m      # per negative
    auc = v10.mean()
    se = np.sqrt(np.var(v10, ddof=1) / m + np.var(v01, ddof=1) / n)
    q = stats.norm.ppf(0.5 + conf / 2)
    return auc, max(0.0, auc - q * se), min(1.0, auc + q * se)


def _curves(data, outcome, score, group):
    """[(label, y, s)]: one curve per score column, or per level of `group` for one score."""
    cols = [score] if isinstance(score, str) else list(score)
    out = []
    for c in cols:
        if group is None:
            d = data[[outcome, c]].dropna()
            out.append((str(c), d[outcome].to_numpy(int), d[c].to_numpy(float)))
        else:
            for g in levels(data[group]):
                d = data.loc[data[group] == g, [outcome, c]].dropna()
                lab = str(g) if len(cols) == 1 else f"{c}, {g}"
                out.append((lab, d[outcome].to_numpy(int), d[c].to_numpy(float)))
    return out


# ---- panels ----------------------------------------------------------------------------------
def roc(data, outcome="outcome", score="score", group=None, ci=False, labels=None, digits=3,
        xlab="1 - Specificity (False Positive Rate)", ylab="Sensitivity (True Positive Rate)",
        journal=None, palette=None, title=None, ax=None):
    """ROC curves with the AUC in the legend.

    score: one column of predicted probabilities / scores, or a list of columns (models compared on
    the same patients). group: a column whose levels get one curve each (cohorts). labels: legend
    names (list in curve order, or dict). ci=True adds the DeLong 95% CI of each AUC to its legend
    label. Higher score = outcome present. Legend boxed inside the lower right, dashed diagonal,
    equal aspect, both axes 0-1.
    """
    ax, prof = T.setup(ax, journal, height_mm=80)
    curves = _curves(data, outcome, score, group)
    cols = T.colors(len(curves), palette if palette is not None else T.ROC_PALETTE)
    ax.plot([0, 1], [0, 1], color=T.REF_GREY, lw=T.LW["diagonal"], ls=(0, (4, 3)), zorder=1)
    for k, ((lab, y, s), c) in enumerate(zip(curves, cols)):
        if isinstance(labels, dict):
            lab = labels.get(lab, lab)
        elif labels is not None:
            lab = list(labels)[k]
        fpr, tpr = roc_curve(y, s)
        a, lo, hi = auc_delong(y, s)
        txt = f"{lab} (AUC = {a:.{digits}f}" + (f", 95% CI {lo:.{digits}f}–{hi:.{digits}f})" if ci else ")")
        ax.plot(fpr, tpr, color=c, lw=T.LW["roc"], label=txt, zorder=3, solid_joinstyle="round")
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.set_aspect("equal")
    T.style(ax, prof, xlab=xlab, ylab=ylab, title=title, grid="both")
    lg = T.legend(ax, prof, where="lower right", frameon=True, fancybox=False, borderpad=0.5,
                  fontsize=T.size(prof, "legend") - 0.5)
    lg.get_frame().set(edgecolor=T.CONNECT_GREY, facecolor="white", linewidth=T.LW["grid"])
    ax._figlib_auc = [auc_delong(y, s) for _, y, s in curves]
    return ax


def _lowess(p, y, grid, frac=0.75):
    from statsmodels.nonparametric.smoothers_lowess import lowess
    return lowess(y, p, frac=frac, it=0, delta=0.0, xvals=grid)


def calibration(data, outcome="outcome", prob="prob", group=None, bins=10, smooth=True, hist=True,
                xlab="Predicted probability", ylab="Observed proportion", journal=None, palette=None,
                title=None, ax=None):
    """Calibration plot.

    Patients are binned on the predicted probability (`bins` equal-width bins on 0-1, as in the
    source); each bin is a point at (mean predicted, observed proportion) sized by its n. smooth=True
    adds a LOESS of the outcome on the prediction (patient level, span 0.75, degree 1). Dashed identity
    line, equal 0-1 axes. hist=True puts a strip under the panel with the predictions of patients with
    the outcome (up) and without it (down). group: a column whose levels get their own points and curve.
    Returns the calibration axes; the strip is `ax._figlib_strip`.
    """
    ax, prof = T.setup(ax, journal, height_mm=85)
    groups = [None] if group is None else levels(data[group])
    if palette is not None:
        pt_cols = ln_cols = T.colors(len(groups), palette)
    elif group is None:
        pt_cols, ln_cols = [T.CAL_POINT], [T.CAL_SMOOTH]
    else:
        pt_cols = ln_cols = T.colors(len(groups), T.ROC_PALETTE)
    edges = np.linspace(0, 1, bins + 1)
    ax.plot([0, 1], [0, 1], color=T.REF_GREY, lw=T.LW["diagonal"], ls=(0, (4, 3)), zorder=1)
    nmax = 1
    pts = []
    for g, pc, lc in zip(groups, pt_cols, ln_cols):
        d = data if g is None else data[data[group] == g]
        d = d[[outcome, prob]].dropna()
        p, y = d[prob].to_numpy(float), d[outcome].to_numpy(float)
        b = np.clip(np.digitize(p, edges[1:-1], right=True), 0, bins - 1)   # cut(include.lowest)
        mp = np.array([p[b == k].mean() for k in range(bins) if (b == k).any()])
        mo = np.array([y[b == k].mean() for k in range(bins) if (b == k).any()])
        nn = np.array([(b == k).sum() for k in range(bins) if (b == k).any()])
        nmax = max(nmax, nn.max())
        pts.append((mp, mo, nn, pc, g))
        if smooth:
            grid = np.linspace(p.min(), p.max(), 100)
            ax.plot(grid, _lowess(p, y, grid), color=lc, lw=T.LW["calib"], zorder=3,
                    label=None if g is None else str(g))
    for mp, mo, nn, pc, g in pts:        # point area ~ n, as scale_size_continuous(range = c(3, 10))
        s = (T.MS["scatter"] + (3.3 * T.MS["scatter"] - T.MS["scatter"]) * np.sqrt(nn / nmax)) ** 2
        ax.scatter(mp, mo, s=s, color=pc, alpha=T.ALPHA["cal_point"], lw=0, zorder=4,
                   label=str(g) if (g is not None and not smooth) else None)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_aspect("equal")
    T.style(ax, prof, xlab=None if hist else xlab, ylab=ylab, title=title, grid="both")
    if group is not None:
        T.legend(ax, prof, where="upper left", frameon=True, fancybox=False).get_frame().set(
            edgecolor=T.CONNECT_GREY, facecolor="white", linewidth=T.LW["grid"])
    if hist:
        ax.tick_params(axis="x", labelbottom=False)
        st = ax.inset_axes([0, -0.24, 1, 0.2])
        d = data[[outcome, prob]].dropna()
        e = np.linspace(0, 1, 51)
        up, _ = np.histogram(d.loc[d[outcome] == 1, prob], e)
        dn, _ = np.histogram(d.loc[d[outcome] == 0, prob], e)
        mids, w = (e[:-1] + e[1:]) / 2, np.diff(e)[0] * 0.9
        st.bar(mids, up, width=w, color=pt_cols[0], lw=0)
        st.bar(mids, -dn, width=w, color=T.REF_GREY, lw=0)
        st.axhline(0, color=T.AXIS_GREY, lw=T.LW["zero"])
        st.set_xlim(0, 1)
        st.set_yticks([])
        T.style(st, prof, xlab=xlab, title=None, grid=None)
        st.spines["left"].set_visible(False)
        ax._figlib_strip = st
    return ax
