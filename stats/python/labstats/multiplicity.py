"""Benjamini-Hochberg, once, with the family named.

Adapted from ~/KundishoraLab/pten-organoid/analysis/lib/stats.py (2026-12-03).
Added: `require_family`, which refuses a family that `config/study.yaml`
did not declare before fitting.

    from labstats.multiplicity import bh, bh_by, require_family

    require_family("secondary_outcomes", study)      # raises if undeclared
    tidy["q"] = bh(tidy.p)                           # one family, the whole vector
    tidy["q"] = bh_by(tidy, "p", ["outcome_group"])  # one family per group

Why BH is written out here and not called from statsmodels: NaN handling.
`statsmodels.multipletests` errors on NaN; this version drops a non-finite p
from n, adjusts around it and writes NaN back in its own slot, so one missing
p never turns a whole family into NaN. Agreement with statsmodels is checked
in `stats/tests/test_parity.py`.

The family is the part that is not arithmetic. Correcting 20 secondary
outcomes together and correcting the three you liked are different claims.
So `bh_by` takes the grouping keys explicitly, and `require_family` makes you
write the family into `config/study.yaml` before any model is fitted.
"""

from __future__ import annotations

import numpy as np

__all__ = ["bh", "bh_by", "require_family"]


def bh(p) -> np.ndarray:
    """Benjamini-Hochberg over one family. NaN in, NaN out, in that position."""
    p = np.asarray(p, dtype=float)
    q = np.full(p.shape, np.nan)
    ok = np.isfinite(p)
    n = int(ok.sum())
    if n == 0:
        return q
    v = p[ok]
    order = np.argsort(v, kind="mergesort")
    # Step-up: p * n / rank, then a running minimum from the largest p down,
    # so q is monotone in p.
    stepped = np.minimum.accumulate((v[order] * n / (np.arange(n) + 1))[::-1])[::-1]
    back = np.empty(n)
    back[order] = np.clip(stepped, 0.0, 1.0)
    q[ok] = back
    return q


def bh_by(frame, p_col: str, by) -> np.ndarray:
    """BH within each group of `by`, returned in `frame`'s row order.

    `by` is required. `[]` means "one family, and I looked".
    """
    by = [by] if isinstance(by, str) else list(by)
    if not by:
        return bh(frame[p_col].to_numpy())
    q = np.full(len(frame), np.nan)
    for _, idx in frame.groupby(by, sort=False, dropna=False).indices.items():
        q[idx] = bh(frame[p_col].to_numpy()[idx])
    return q


def require_family(name: str, study: dict) -> dict:
    """Return the declared testing family `name` from study.yaml or raise.

    A family is declared under `testing.families.<name>` with at least
    `method` (bh | bonferroni | none) and `members` (what is in it).
    Declaring it before fitting is the point: it cannot be chosen after
    seeing which p values are small.
    """
    fams = ((study or {}).get("testing") or {}).get("families") or {}
    if name not in fams:
        raise KeyError(
            f"Testing family '{name}' is not declared in config/study.yaml "
            f"(testing.families). Declare it, with its members, before fitting. "
            f"Declared: {sorted(fams)}"
        )
    return fams[name]
