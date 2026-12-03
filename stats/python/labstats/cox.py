"""Cox proportional hazards: one tidy row per (model, exposure).

Adapted from ~/ELab/gcSVD_public_staging/analysis/helpers/ukb_cox.py (2026-12-03)
(`fit_cox_ph`: complete cases, positive follow-up, minimum-events guard) and
~/NeuroVERT/MMD/code/utils/modeling.R `compute_cox_table` (the unadjusted /
minimally adjusted / fully adjusted triple). Wraps lifelines.CoxPHFitter.
R twin: stats/R/cox.R (survival::coxph); both use Efron ties.

Every row carries the proportional-hazards check (Schoenfeld residual test
for the exposure) so a PH violation is seen, not assumed away.
"""

from __future__ import annotations

import logging
import warnings

import numpy as np
import pandas as pd
from lifelines import CoxPHFitter
from lifelines.statistics import proportional_hazard_test

log = logging.getLogger(__name__)

__all__ = ["fit_cox", "cox_table"]

_COLS = ["model", "exposure", "n", "events", "hr", "lower", "upper", "p", "ph_p", "concordance"]


def fit_cox(df: pd.DataFrame, time: str, event: str, exposure: str, covariates=(),
            weights: str | None = None, cluster: str | None = None, strata=None,
            min_events: int = 10) -> dict:
    """Fit one Cox model; return the exposure's HR row as a dict.

    weights: column of IPTW/matching weights (robust SE used automatically).
    cluster: column identifying matched sets for a robust (sandwich) SE.
    """
    covariates = [c for c in covariates if c != exposure]
    cols = [time, event, exposure, *covariates]
    extra = [c for c in (weights, cluster) if c] + list(strata or [])
    d = df[cols + extra].dropna()
    d = d[d[time] > 0]
    out = dict(exposure=exposure, n=len(d), events=int(d[event].sum()),
               hr=np.nan, lower=np.nan, upper=np.nan, p=np.nan, ph_p=np.nan, concordance=np.nan)
    if out["events"] < min_events:
        log.warning("fit_cox: %d events < min_events=%d; not fitted", out["events"], min_events)
        return out
    cph = CoxPHFitter()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        cph.fit(d, duration_col=time, event_col=event, weights_col=weights,
                cluster_col=cluster, strata=strata, robust=bool(weights or cluster))
    s = cph.summary.loc[exposure]
    out.update(hr=float(s["exp(coef)"]), lower=float(s["exp(coef) lower 95%"]),
               upper=float(s["exp(coef) upper 95%"]), p=float(s["p"]),
               concordance=float(cph.concordance_index_))
    if not weights and not cluster:
        try:
            ph = proportional_hazard_test(cph, d, time_transform="rank")
            out["ph_p"] = float(ph.summary.loc[exposure, "p"])
        except Exception as exc:  # PH test can fail on tiny strata; report, do not hide
            log.warning("PH test failed: %s", exc)
    return out


def cox_table(df: pd.DataFrame, time: str, event: str, exposure: str, models: dict, **kw) -> pd.DataFrame:
    """Fit one model per entry of `models` ({name: [covariates]}) and stack them.

    Typical: {"Unadjusted": [], "Age and sex": ["age", "female"],
              "Fully adjusted": config covariates}.
    Each model uses its own complete cases; n is reported per row so a
    shrinking analysis set is visible.
    """
    rows = [{"model": name, **fit_cox(df, time, event, exposure, cov, **kw)} for name, cov in models.items()]
    return pd.DataFrame(rows)[_COLS]
