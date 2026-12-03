"""A batch of regressions with BH inside a declared family.

Adapted in idea from ~/ELab/thromboinflammation/Analysis/scripts/helpers/
python/general/helper_regression.py `run_multiple_regressions` (2026-12-03):
one spec per (outcome, exposure, adjustment set), a tidy summary, then FDR.
Rewritten on statsmodels formulas so it covers linear, logistic, Poisson,
negative binomial and ordinal (proportional odds) models, with the effect on
the scale the reader expects (beta, OR, IRR, common OR).

R twin: stats/R/regression_batch.R.

    specs = [{"outcome": "sbp", "exposure": "treated", "covariates": ["age"], "model": "ols"},
             {"outcome": "mrs_90", "exposure": "treated", "covariates": ["age"], "model": "ordinal"}]
    tab = run_batch(df, specs, family="secondary_outcomes", study=study)
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.miscmodels.ordinal_model import OrderedModel

from .multiplicity import bh, require_family

__all__ = ["fit_one", "run_batch"]

_EXP = {"ols": False, "logit": True, "poisson": True, "negbin": True, "ordinal": True}
_LABEL = {"ols": "beta", "logit": "OR", "poisson": "IRR", "negbin": "IRR", "ordinal": "common OR"}


def _q(v: str) -> str:
    return v if v.isidentifier() else f"Q('{v}')"


def fit_one(df: pd.DataFrame, outcome: str, exposure: str, covariates=(), model: str = "ols",
            offset: str | None = None) -> dict:
    cols = [outcome, exposure, *covariates] + ([offset] if offset else [])
    d = df[cols].dropna()
    rhs = " + ".join(_q(c) for c in [exposure, *covariates])
    f = f"{_q(outcome)} ~ {rhs}"
    off = np.log(d[offset]) if offset else None
    if model == "ols":
        fit = smf.ols(f, d).fit()
    elif model == "logit":
        fit = smf.logit(f, d).fit(disp=0)
    elif model == "poisson":
        fit = smf.poisson(f, d, offset=off).fit(disp=0)
    elif model == "negbin":
        fit = smf.negativebinomial(f, d, offset=off).fit(disp=0)
    elif model == "ordinal":
        X = d[[exposure, *covariates]].astype(float)
        fit = OrderedModel(d[outcome].astype(int), X, distr="logit").fit(method="bfgs", disp=0)
    else:
        raise ValueError(f"unknown model '{model}'")
    term = exposure if model == "ordinal" else _q(exposure)
    b = float(fit.params[term])
    lo, hi = (float(x) for x in fit.conf_int().loc[term])
    p = float(fit.pvalues[term])
    if _EXP[model]:
        b, lo, hi = np.exp(b), np.exp(lo), np.exp(hi)
    return dict(outcome=outcome, exposure=exposure, model=model, effect=_LABEL[model],
                n=len(d), estimate=b, lower=lo, upper=hi, p=p, covariates=", ".join(covariates))


def run_batch(df: pd.DataFrame, specs, family: str, study: dict | None = None) -> pd.DataFrame:
    """Fit every spec, then BH across the batch as ONE declared family.

    If `study` is given the family must be declared in study.yaml
    (testing.families) and its method is used; otherwise BH is applied.
    """
    method = "bh"
    if study is not None:
        method = require_family(family, study).get("method", "bh")
    tab = pd.DataFrame([fit_one(df, **s) for s in specs])
    tab["family"] = family
    if method == "bh":
        tab["q"] = bh(tab["p"])
    elif method == "bonferroni":
        tab["q"] = np.minimum(tab["p"] * tab["p"].notna().sum(), 1.0)
    else:
        tab["q"] = np.nan
    return tab
