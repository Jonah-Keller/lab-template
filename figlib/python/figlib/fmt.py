"""Journal-style number formatting for manuscript text (and the few panels that print text).

fmt_p adapted from ~/KundishoraLab/figure-templates/nejm_plots/forest.py (format_p_cell,
half-up rounding) and km.py (format_p) (2026-12-03).

Rules (see docs/FIGURE_API.md section 5):
  P:  below 0.001 -> threshold; below 0.01 -> three decimals; otherwise two; above 0.99 ->
      ">0.99" (matches the R side; rounding is half-up).
      nejm "P<0.001 / P=0.04", jama "P < .001 / P = .04", jns "p < 0.001 / p = 0.04",
      nature "P < 0.001 / P = 0.04".
  Estimate + CI: nejm "1.23 (0.98 to 1.54)", jama "1.23 (95% CI, 0.98-1.54)",
      jns/nature "1.23 (95% CI 0.98–1.54)". If either bound is negative the range is written
      with " to " in every style (a dash next to a minus sign is ambiguous).
  n (%): "45 (12.3%)", thousands with commas.
"""
from __future__ import annotations

import decimal
import math

from ._profile import resolve

_P_STYLE = {   # (letter, spaced, leading zero)
    "nejm": ("P", False, True),
    "jama": ("P", True, False),
    "jns": ("p", True, True),
    "nature": ("P", True, True),
}


def _round_half_up(x: float, places: int) -> decimal.Decimal:
    q = decimal.Decimal(1).scaleb(-places)
    return decimal.Decimal(repr(float(x))).quantize(q, rounding=decimal.ROUND_HALF_UP)


def _p_number(p: float) -> tuple[str, str]:
    """(comparator, number) before journal styling."""
    if p < 0.001:
        return "<", "0.001"
    if p > 0.99:
        return ">", "0.99"
    return "=", str(_round_half_up(p, 3 if p < 0.01 else 2))


def fmt_p(p, journal=None) -> str:
    """A P value in the journal's style, e.g. fmt_p(0.0004, "jama") -> 'P < .001'."""
    if p is None or (isinstance(p, float) and math.isnan(p)):
        return ""
    style = resolve(journal).get("p_format", "nejm")
    letter, spaced, lead = _P_STYLE[style]
    comp, num = _p_number(float(p))
    if not lead and num.startswith("0."):
        num = num[1:]
    sep = " " if spaced else ""
    return f"{letter}{sep}{comp}{sep}{num}"


def _num(x, digits):
    return f"{float(x):.{digits}f}"


def fmt_est_ci(est, lo, hi, digits=2, journal=None) -> str:
    """Estimate with its 95% CI in the journal's style."""
    style = resolve(journal).get("est_ci_format", "nejm")
    e, a, b = _num(est, digits), _num(lo, digits), _num(hi, digits)
    negative = float(lo) < 0 or float(hi) < 0
    if style == "nejm":
        return f"{e} ({a} to {b})"
    if style == "jama":
        return f"{e} (95% CI, {a} to {b})" if negative else f"{e} (95% CI, {a}-{b})"
    return f"{e} (95% CI {a} to {b})" if negative else f"{e} (95% CI {a}–{b})"


def fmt_n_pct(n, total, digits=1) -> str:
    """'45 (12.3%)'; thousands separated with commas."""
    pct = 100 * float(n) / float(total) if total else float("nan")
    return f"{int(n):,} ({pct:.{digits}f}%)"
