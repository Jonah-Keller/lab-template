"""Synthetic demo data shipped in figlib/demo_data (no real participants).

    from figlib.demo import load_demo
    df = load_demo("survival")
"""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pandas as pd


def demo_dir() -> Path:
    env = os.environ.get("FIGLIB_DEMO_DATA")
    return Path(env) if env else Path(__file__).resolve().parent.parent.parent / "demo_data"


def load_demo(name: str) -> pd.DataFrame:
    """One of: survival, subgroups, continuous, diffexp, balance, ordinal, trajectory,
    propensity, spline, consort."""
    return pd.read_csv(demo_dir() / f"{name}.csv")


def demo_matrix(n_features=20, n_samples=8, seed=42) -> pd.DataFrame:
    """A features x samples matrix for the heatmap demo, built from diffexp.csv: the top
    features by P x 8 synthetic samples, half shifted by each feature's effect (seed 42), each
    row z-scored. Same construction as the R side (the random draws differ between languages)."""
    de = load_demo("diffexp").nsmallest(n_features, "p").set_index("feature")
    rng = np.random.default_rng(seed)
    case = np.r_[np.ones(n_samples // 2), np.zeros(n_samples - n_samples // 2)]
    m = np.outer(de["effect"].to_numpy(), case - 0.5) + rng.normal(0, 0.6, (n_features, n_samples))
    cols = [f"Case {i + 1}" for i in range(int(case.sum()))] + \
           [f"Ctrl {i + 1}" for i in range(n_samples - int(case.sum()))]
    m = (m - m.mean(1, keepdims=True)) / m.std(1, ddof=1, keepdims=True)
    return pd.DataFrame(m, index=de.index, columns=cols)
