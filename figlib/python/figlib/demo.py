"""Synthetic demo data shipped in figlib/demo_data (no real participants).

    from figlib.demo import load_demo
    df = load_demo("survival")
"""
from __future__ import annotations

import os
from pathlib import Path

import pandas as pd


def demo_dir() -> Path:
    env = os.environ.get("FIGLIB_DEMO_DATA")
    return Path(env) if env else Path(__file__).resolve().parent.parent.parent / "demo_data"


def load_demo(name: str) -> pd.DataFrame:
    """One of: survival, subgroups, continuous, diffexp, balance, ordinal, trajectory,
    propensity, spline, consort, prediction, group_means, heatmap."""
    return pd.read_csv(demo_dir() / f"{name}.csv")


def demo_matrix() -> pd.DataFrame:
    """The heatmap demo matrix (features x samples, row z-scores) from heatmap.csv, written by
    make_demo_data.py so R and Python draw the same values."""
    return pd.read_csv(demo_dir() / "heatmap.csv", index_col=0)
