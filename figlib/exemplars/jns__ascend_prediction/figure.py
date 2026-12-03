"""JNS exemplar: the ASCEND prediction-model figure (ROC + calibration, development and validation).

Re-creates the layout of the ASCEND JNS paper's Figure 2 composer
(~/NeuroVERT/causal_ml/scripts/make_figure2_extval_postop_v4.R: (A | B) / (C | D), tags A-D)
with figlib's JNS panels. The paper's panels B-C (predicted-probability densities) are replaced by
calibration panels; predicted probabilities are simulated here (seed 42), not taken from the paper.

    .venv/bin/python figlib/exemplars/jns__ascend_prediction/figure.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

import figlib
from figlib.styles import jns

HERE = Path(__file__).resolve().parent


def simulate(seed=42):
    """Three synthetic cohorts: outcome, a model probability, an integer point score and a weaker
    two-variable reference model."""
    rng = np.random.default_rng(seed)
    rows = []
    for cohort, n, shift in (("Development (holdout)", 400, 0.0), ("Validation cohort 1", 300, 0.3),
                             ("Validation cohort 2", 200, -0.2)):
        x1, x2 = rng.normal(size=n), rng.normal(size=n)
        lp = -0.3 + 1.2 * x1 + 0.8 * x2 + shift
        y = rng.binomial(1, 1 / (1 + np.exp(-lp)))
        model = 1 / (1 + np.exp(-(-0.3 + 1.1 * x1 + 0.75 * x2 + rng.normal(0, 0.4, n))))
        score = np.clip(np.round(2 + 1.2 * x1 + 0.8 * x2), 0, 6)
        ref = 1 / (1 + np.exp(-(-0.3 + 0.9 * x1)))
        rows.append(pd.DataFrame(dict(cohort=cohort, outcome=y, model=model, score=score, reference=ref)))
    return pd.concat(rows, ignore_index=True)


d = simulate()
dev = d[d["cohort"] == "Development (holdout)"]

figlib.use_journal("jns")
fig, axes = figlib.figure("double", height_mm=175, nrows=2, ncols=2)
jns.roc(dev, score=["model", "score", "reference"], ci=True,
        labels=["Model", "Point score", "Reference model"], ax=axes[0])          # A
jns.calibration(dev, prob="model", ax=axes[1])                                  # B
jns.roc(d, score="score", group="cohort", ax=axes[2])                           # C
jns.calibration(d, prob="model", group="cohort", hist=False, ax=axes[3])        # D
figlib.tag_panels(fig, axes)
figlib.save(fig, HERE / "figure_py", close=True)
