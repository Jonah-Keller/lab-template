"""Small-cell suppression for anything that leaves the analysis machine.

Data-use agreements set the threshold: All of Us masks counts under 20,
Epic Cosmos and TriNetX mask 1-10, CMS masks 1-10. The project threshold is
`privacy.min_cell` in config/study.yaml. Zero is not masked (it discloses
nothing about an individual); 1 .. min_cell-1 is shown as "<min_cell".

Mirrors stats/R/suppression.R.
"""

from __future__ import annotations

import pandas as pd

__all__ = ["mask_count", "suppress_small"]


def mask_count(n, min_cell: int) -> str:
    if n is None or pd.isna(n):
        return ""
    n = int(n)
    return f"<{min_cell}" if 0 < n < min_cell else f"{n:,}"


def suppress_small(df: pd.DataFrame, count_cols, min_cell: int) -> tuple[pd.DataFrame, int]:
    """Return (copy with masked count columns as strings, number of cells masked).

    Masking a cell can still be undone by subtraction from a total; when a row
    or column has exactly one masked cell, check whether the total gives it
    away and mask a second cell or the total (complementary suppression).
    This helper reports the count so the caller can decide.
    """
    out = df.copy()
    masked = 0
    for c in [count_cols] if isinstance(count_cols, str) else count_cols:
        vals = pd.to_numeric(out[c], errors="coerce")
        masked += int(((vals > 0) & (vals < min_cell)).sum())
        out[c] = [mask_count(v, min_cell) for v in vals]
    return out, masked
