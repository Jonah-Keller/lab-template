"""Table 1: baseline characteristics by group, with standardized differences.

Written for the template (2026-12-03); the R twin is stats/R/table_one.R and
returns the same columns. Pattern follows ~/NeuroVERT/MMD/code/tables/table_one.R
(overall column, nonnormal -> median [IQR], categorical -> n (%)).

Why not the `tableone` PyPI package: it is not in the lab environment and its
output layout differs from R's. If you install it, it is a fine alternative.

Table 1 reports standardized mean differences (SMD), not P values, for
baseline balance (STROBE item 14; CONSORT discourages baseline tests in RCTs).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .suppression import mask_count

__all__ = ["table_one", "smd"]


def smd(a, b, binary: bool = False, wa=None, wb=None) -> float:
    """Standardized mean difference (Austin 2009). Weighted if weights given."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    wa = np.ones_like(a) if wa is None else np.asarray(wa, dtype=float)
    wb = np.ones_like(b) if wb is None else np.asarray(wb, dtype=float)
    ka, kb = np.isfinite(a), np.isfinite(b)
    a, wa, b, wb = a[ka], wa[ka], b[kb], wb[kb]
    if len(a) < 2 or len(b) < 2:
        return np.nan
    ma, mb = np.average(a, weights=wa), np.average(b, weights=wb)
    if binary:
        va, vb = ma * (1 - ma), mb * (1 - mb)
    else:
        va = np.average((a - ma) ** 2, weights=wa)
        vb = np.average((b - mb) ** 2, weights=wb)
    pooled = np.sqrt((va + vb) / 2)
    return float((ma - mb) / pooled) if pooled > 1e-12 else 0.0


def _cont(x: pd.Series, nonnormal: bool, digits: int) -> str:
    x = pd.to_numeric(x, errors="coerce").dropna()
    if x.empty:
        return ""
    if nonnormal:
        q1, med, q3 = np.percentile(x, [25, 50, 75])
        return f"{med:.{digits}f} [{q1:.{digits}f}, {q3:.{digits}f}]"
    return f"{x.mean():.{digits}f} ({x.std(ddof=1):.{digits}f})"


def _cat(x: pd.Series, level, min_cell: int, digits: int = 1) -> str:
    n = int((x == level).sum())
    tot = int(x.notna().sum())
    if tot == 0:
        return ""
    if 0 < n < min_cell:
        return mask_count(n, min_cell)
    return f"{n:,} ({100 * n / tot:.{digits}f})"


def table_one(df: pd.DataFrame, group: str, continuous=(), categorical=(), nonnormal=(),
              labels: dict | None = None, min_cell: int = 11, digits: int = 1,
              overall: bool = True) -> pd.DataFrame:
    """Return a tidy Table 1.

    Columns: variable, level, Overall (optional), one per group level, smd.
    SMD is reported for two-group comparisons; for >2 groups it is the max
    pairwise |SMD| against the first level. Counts 1..min_cell-1 are masked.
    """
    labels = labels or {}
    levels = [lv for lv in pd.unique(df[group].dropna())]
    levels = sorted(levels, key=str)
    cols = (["Overall"] if overall else []) + [str(lv) for lv in levels]
    subsets = ({"Overall": df} if overall else {}) | {str(lv): df[df[group] == lv] for lv in levels}
    rows = [{"variable": "N", "level": "",
             **{c: mask_count(len(s), min_cell) for c, s in subsets.items()}, "smd": ""}]

    def _smd(var, binary, level=None):
        vals = []
        ref = df[df[group] == levels[0]][var]
        for lv in levels[1:]:
            oth = df[df[group] == lv][var]
            if level is not None:
                vals.append(smd((oth == level).astype(float)[oth.notna()],
                                (ref == level).astype(float)[ref.notna()], binary=True))
            else:
                vals.append(smd(pd.to_numeric(oth, errors="coerce"),
                                pd.to_numeric(ref, errors="coerce"), binary=binary))
        vals = [abs(v) for v in vals if np.isfinite(v)]
        return f"{max(vals):.2f}" if vals else ""

    for v in continuous:
        nn = v in nonnormal
        lab = labels.get(v, v) + (", median [IQR]" if nn else ", mean (SD)")
        rows.append({"variable": lab, "level": "",
                     **{c: _cont(s[v], nn, digits) for c, s in subsets.items()},
                     "smd": _smd(v, False)})
    for v in categorical:
        lvls = sorted(pd.unique(df[v].dropna()), key=str)
        binary01 = set(map(str, lvls)) <= {"0", "1", "0.0", "1.0"}
        show = [lv for lv in lvls if str(lv) in ("1", "1.0")] if binary01 else lvls
        for lv in show:
            rows.append({"variable": labels.get(v, v) + ", n (%)",
                         "level": "" if binary01 else str(lv),
                         **{c: _cat(s[v], lv, min_cell) for c, s in subsets.items()},
                         "smd": _smd(v, True, level=lv)})
        miss = int(df[v].isna().sum())
        if miss:
            rows.append({"variable": labels.get(v, v) + ", missing", "level": "",
                         **{c: mask_count(int(s[v].isna().sum()), min_cell) for c, s in subsets.items()},
                         "smd": ""})
    return pd.DataFrame(rows, columns=["variable", "level", *cols, "smd"])
