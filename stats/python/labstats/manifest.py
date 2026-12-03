"""The stats manifest: the only place a manuscript number comes from.

`results/stats_manifest.yaml` is read by tools/manuscript/build_manuscript.py
(`{{ stat("key") }}` in the manuscript). Its entry forms are the builder's:

    n_analysed: 812                                  -> "812" (thousands separator)
    primary_hr: {est: 0.78, lo: 0.66, hi: 0.92}      -> journal estimate + CI via figlib.fmt
    primary_p: {value: 0.0031, type: p}              -> journal P style
    age_mean: {value: 62.37, digits: 1}              -> "62.4"
    treated_n_pct: {n: 200, pct: 50.0, text: "200 (50.0%)"}   -> text verbatim; parts via stat(key, "pct")
    masked: {text: "<11"}                            -> verbatim (small-cell suppressed)

Each producer owns a *section*: write_stats("primary", {"hr": est_ci(...)}) writes
the key `primary_hr` and records in `_producers.primary` which script wrote which
keys, so rerunning a producer replaces exactly its own keys and nothing else.

    from labstats.manifest import write_stats, est_ci, p_value, value, n_pct, stat_text
R twin: stats/R/manifest.R (same function names, same file).
"""

from __future__ import annotations

import math
import re
from pathlib import Path

import yaml

__all__ = ["est_ci", "p_value", "value", "n_pct", "stat_text", "write_stats", "read_stats", "manifest_path"]

_KEY = re.compile(r"^[a-z][a-z0-9_]*$")


def _num(v):
    if hasattr(v, "item"):
        v = v.item()
    if isinstance(v, float):
        return None if math.isnan(v) else float(f"{v:.6g}")
    return v


def est_ci(est, lo, hi, digits: int | None = None) -> dict:
    """Estimate with 95% CI; the builder formats it in the journal's style."""
    e = {"est": _num(est), "lo": _num(lo), "hi": _num(hi)}
    if digits is not None:
        e["digits"] = digits
    return e


def p_value(p) -> dict:
    return {"value": _num(p), "type": "p"}


def value(v, digits: int | None = None) -> dict:
    e = {"value": _num(v)}
    if digits is not None:
        e["digits"] = digits
    return e


def n_pct(n: int, total: int, digits: int = 1, min_cell: int | None = None) -> dict:
    """Count with percentage. Masked to {"text": "<min_cell"} when 0 < n < min_cell."""
    if min_cell and 0 < n < min_cell:
        return {"text": f"<{min_cell}"}
    pct = 100 * n / total if total else float("nan")
    return {"n": int(n), "pct": _num(round(pct, digits)), "text": f"{int(n):,} ({pct:.{digits}f}%)"}


def stat_text(s: str) -> dict:
    return {"text": str(s)}


def _find_root(start: Path) -> Path:
    for d in [start, *start.parents]:
        if (d / "config" / "study.yaml").exists():
            return d
    raise FileNotFoundError("No config/study.yaml above " + str(start))


def manifest_path(root: Path | None = None) -> Path:
    root = root or _find_root(Path.cwd().resolve())
    return root / "results" / "stats_manifest.yaml"


def read_stats(path: Path | None = None) -> dict:
    path = path or manifest_path()
    if not path.exists():
        return {}
    with open(path) as fh:
        return yaml.safe_load(fh) or {}


def write_stats(section: str, values: dict, source: str, path: Path | None = None,
                prefix: bool = True) -> Path:
    """Replace this section's keys in the manifest; keep everything else.

    Keys are written as `<section>_<key>` unless prefix=False (for the plain keys a
    journal skeleton cites, e.g. `n_participants`). Either way the section owns them.
    """
    if not _KEY.match(section):
        raise ValueError(f"section '{section}': lowercase letters, digits, underscores")
    path = path or manifest_path(_find_root(Path(source).resolve().parent))
    root = path.parent.parent
    data = read_stats(path)
    producers = data.pop("_producers", {}) or {}
    for old in (producers.get(section) or {}).get("keys", []):
        data.pop(old, None)
    owner = {k: sec for sec, v in producers.items() if sec != section for k in (v or {}).get("keys", [])}
    keys = []
    for k, v in values.items():
        full = f"{section}_{k}" if prefix else k
        if not _KEY.match(full):
            raise ValueError(f"key '{full}': lowercase letters, digits, underscores")
        if full in owner:
            raise ValueError(f"key '{full}' is already written by section '{owner[full]}'")
        data[full] = _num(v) if not isinstance(v, dict) else v
        keys.append(full)
    producers[section] = {"source": _relative(source, root), "keys": keys}
    out = {"_producers": dict(sorted(producers.items()))} | dict(sorted(data.items()))
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".yaml.tmp")
    with open(tmp, "w") as fh:
        fh.write("# Written by the analysis producers (labstats.write_stats). Do not edit by hand.\n")
        yaml.safe_dump(out, fh, sort_keys=False, allow_unicode=True, width=100, default_flow_style=None)
    tmp.replace(path)
    return path


def _relative(source: str, root: Path) -> str:
    try:
        return str(Path(source).resolve().relative_to(root.resolve()))
    except ValueError:
        return Path(source).name
