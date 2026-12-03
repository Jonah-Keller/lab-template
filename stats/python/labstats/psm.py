"""Propensity scores, 1:1 matching, IPTW weights and covariate balance.

Adapted from ~/ELab/gcSVD_public_staging/analysis/helpers/psm_matching.py
(2026-12-03): greedy 1:1 nearest-neighbour matching without replacement,
caliper 0.2 SD, seeded order. Changed: the PS model is statsmodels Logit
(no scikit-learn penalty shrinking the PS), the caliper is on the logit of
the PS (Austin 2011), matched sets get a `subclass` id for clustered SEs,
and balance handles binary covariates and weights.

R twin: stats/R/psm.R, which wraps MatchIt (prefer it when R is an option:
MatchIt has optimal and full matching, which this file does not).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.api as sm

from .table_one import smd

__all__ = ["propensity_scores", "match_nearest", "iptw_weights", "balance_table"]


def propensity_scores(df: pd.DataFrame, treat: str, covariates) -> pd.Series:
    """P(treat=1 | covariates) from a main-effects logistic model.

    Rows with a missing covariate get NaN (impute first if that matters;
    see PLAYBOOK "Missing data").
    """
    d = df[[treat, *covariates]].dropna()
    X = sm.add_constant(d[list(covariates)].astype(float), has_constant="add")
    fit = sm.Logit(d[treat].astype(int), X).fit(disp=0)
    ps = pd.Series(np.nan, index=df.index)
    ps.loc[d.index] = fit.predict(X)
    return ps


def match_nearest(df: pd.DataFrame, treat: str, ps: str = "ps", caliper: float = 0.2,
                  seed: int = 42) -> pd.DataFrame:
    """1:1 greedy nearest-neighbour matching on logit(ps), without replacement.

    caliper is in SDs of logit(ps). Returns the matched rows with a
    `subclass` column (pair id). Unmatched treated units are dropped: report
    how many (the estimand moves toward ATT-in-the-matchable).
    """
    d = df[df[ps].notna()].copy()
    d["_lps"] = np.log(d[ps] / (1 - d[ps]))
    cal = caliper * d["_lps"].std()
    t = d[d[treat] == 1]
    c = d[d[treat] == 0]
    rng = np.random.default_rng(seed)
    t = t.iloc[rng.permutation(len(t))]
    c_lps = c["_lps"].to_numpy()
    c_idx = c.index.to_numpy()
    used = np.zeros(len(c), dtype=bool)
    pairs = []
    for i, v in zip(t.index, t["_lps"].to_numpy()):
        dist = np.abs(c_lps - v)
        dist[used] = np.inf
        j = int(np.argmin(dist))
        if dist[j] <= cal:
            used[j] = True
            pairs.append((i, c_idx[j]))
    rows = []
    for k, (i, j) in enumerate(pairs):
        rows += [(i, k), (j, k)]
    if not rows:
        return d.iloc[0:0].drop(columns="_lps").assign(subclass=pd.Series(dtype=int))
    sub = pd.Series({i: k for i, k in rows}, name="subclass")
    out = df.loc[sub.index].copy()
    out["subclass"] = sub
    return out


def iptw_weights(df: pd.DataFrame, treat: str, ps: str = "ps", estimand: str = "ATE",
                 stabilized: bool = True, trim: tuple | None = None) -> pd.Series:
    """Inverse-probability-of-treatment weights.

    ATE: 1/ps for treated, 1/(1-ps) for controls (stabilized by the marginal
    treatment probability). ATT: 1 for treated, ps/(1-ps) for controls.
    trim=(0.01, 0.99) truncates the PS first. Always report the weight
    distribution (max weight, effective sample size).
    """
    p = df[ps].clip(*trim) if trim else df[ps]
    z = df[treat].astype(int)
    if estimand == "ATE":
        w = np.where(z == 1, 1 / p, 1 / (1 - p))
        if stabilized:
            pt = z.mean()
            w = w * np.where(z == 1, pt, 1 - pt)
    elif estimand == "ATT":
        w = np.where(z == 1, 1.0, p / (1 - p))
    else:
        raise ValueError("estimand must be ATE or ATT")
    return pd.Series(w, index=df.index, name="w")


def balance_table(df: pd.DataFrame, treat: str, covariates, weights: str | None = None,
                  threshold: float = 0.1) -> pd.DataFrame:
    """SMD per covariate (treated minus control), weighted if `weights` is given.

    Binary 0/1 covariates use the proportion formula. |SMD| < 0.1 is the
    usual balance target. Feed `before`/`after` columns to figlib `love`.
    """
    t = df[df[treat] == 1]
    c = df[df[treat] == 0]
    rows = []
    for v in covariates:
        x = pd.to_numeric(df[v], errors="coerce")
        binary = set(x.dropna().unique()) <= {0, 1}
        wt = t[weights] if weights else None
        wc = c[weights] if weights else None
        s = smd(pd.to_numeric(t[v], errors="coerce"), pd.to_numeric(c[v], errors="coerce"),
                binary=binary, wa=wt, wb=wc)
        rows.append({"covariate": v, "smd": s, "balanced": bool(abs(s) < threshold) if np.isfinite(s) else False})
    return pd.DataFrame(rows)
