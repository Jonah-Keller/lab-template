"""Sensitivity ladder and E-values.

Adapted from ~/ELab/gcSVD_public_staging/analysis/helpers/sensitivity_ladder.py
(2026-12-03): the idea of one question run through progressively stricter
adjustment levels (unadjusted -> adjusted -> matched), one standard table.
Generalised: the levels come from config/study.yaml (`sensitivity.ladder`),
and IPTW is a level method alongside regression adjustment and PSM.

E-value: VanderWeele & Ding, Ann Intern Med 2017. R twin uses the EValue
package when installed and this same formula otherwise.
"""

from __future__ import annotations

import math

import pandas as pd

from .cox import fit_cox
from .psm import iptw_weights, match_nearest, propensity_scores

__all__ = ["run_cox_ladder", "evalue"]


def run_cox_ladder(df: pd.DataFrame, time: str, event: str, exposure: str, levels, seed: int = 42) -> pd.DataFrame:
    """Run the Cox model through each ladder level.

    Each level: {name, description, method: adjust|psm|iptw, covariates: [...]}.
    - adjust: covariates enter the Cox model.
    - psm:    1:1 PS match on covariates, Cox on the matched set, SE clustered on pair.
    - iptw:   stabilized ATE weights from covariates, weighted Cox, robust SE.
    """
    rows = []
    for lv in levels:
        cov = list(lv.get("covariates") or [])
        method = lv.get("method", "adjust")
        if method == "adjust":
            r = fit_cox(df, time, event, exposure, cov)
        elif method == "psm":
            d = df.dropna(subset=cov).copy()
            d["ps"] = propensity_scores(d, exposure, cov)
            m = match_nearest(d, exposure, "ps", seed=seed)
            r = fit_cox(m, time, event, exposure, cluster="subclass")
        elif method == "iptw":
            d = df.dropna(subset=cov).copy()
            d["ps"] = propensity_scores(d, exposure, cov)
            d["w"] = iptw_weights(d, exposure, "ps")
            r = fit_cox(d, time, event, exposure, weights="w")
        else:
            raise ValueError(f"unknown ladder method '{method}'")
        rows.append({"level": lv["name"], "description": lv.get("description", ""), "method": method, **r})
    return pd.DataFrame(rows)


def evalue(est: float, lower: float | None = None, upper: float | None = None,
           measure: str = "RR", rare: bool = True) -> dict:
    """E-value for the point estimate and for the CI limit closest to the null.

    measure: RR, OR or HR. OR and HR are converted to RR unless the outcome is
    rare (<15% by end of follow-up), when they approximate RR directly.
    """
    def to_rr(x):
        if x is None:
            return None
        if measure == "RR" or rare:
            return x
        if measure == "OR":
            return math.sqrt(x)
        if measure == "HR":
            return (1 - 0.5 ** math.sqrt(x)) / (1 - 0.5 ** math.sqrt(1 / x))
        raise ValueError("measure must be RR, OR or HR")

    def e(rr):
        rr = 1 / rr if rr < 1 else rr
        return rr + math.sqrt(rr * (rr - 1))

    rr, lo, hi = to_rr(est), to_rr(lower), to_rr(upper)
    out = {"evalue_point": e(rr), "evalue_ci": None}
    if lo is not None and hi is not None:
        if lo <= 1 <= hi:
            out["evalue_ci"] = 1.0
        else:
            out["evalue_ci"] = e(lo if rr > 1 else hi)
    return out
