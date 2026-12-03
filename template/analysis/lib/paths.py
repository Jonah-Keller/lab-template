"""Project paths, study config and vendored libraries, without absolute paths.

Every analysis script starts with:

    import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
    from lib.paths import ROOT, study, data_path, stage_results, require_figlib

The project root is found by walking up from this file to the folder holding
config/study.yaml, so the code runs from any working directory and on any
machine. R twin: analysis/lib/paths.R.
"""

from __future__ import annotations

import random
import sys
from functools import lru_cache
from pathlib import Path

import yaml


def _find_root() -> Path:
    here = Path(__file__).resolve()
    for d in here.parents:
        if (d / "config" / "study.yaml").exists():
            return d
    raise FileNotFoundError("config/study.yaml not found above " + str(here))


ROOT = _find_root()
VENDOR = ROOT / "vendor"

# vendored Python packages (labstats, figlib) become importable
for _p in (VENDOR / "stats" / "python", VENDOR / "figlib" / "python"):
    if _p.is_dir() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))


@lru_cache(maxsize=1)
def study() -> dict:
    """config/study.yaml as a dict (the single source of truth)."""
    with open(ROOT / "config" / "study.yaml") as fh:
        return yaml.safe_load(fh)


def path(*parts) -> Path:
    """A path inside the project."""
    return ROOT.joinpath(*parts)


def data_path(kind: str, *parts) -> Path:
    """data/raw (read-only), data/interim or data/processed."""
    if kind not in {"raw", "interim", "processed"}:
        raise ValueError("kind is raw, interim or processed")
    return ROOT.joinpath("data", kind, *parts)


def stage_results(script: str) -> Path:
    """results/<stage>/ for the calling script (results mirror analysis)."""
    stage = Path(script).resolve().parent.name
    out = ROOT / "results" / stage
    out.mkdir(parents=True, exist_ok=True)
    return out


def seed_everything(seed: int | None = None) -> int:
    seed = study().get("seed", 42) if seed is None else seed
    random.seed(seed)
    try:
        import numpy as np
        np.random.seed(seed)
    except ImportError:
        pass
    return seed


def have_figlib() -> bool:
    try:
        import figlib  # noqa: F401
        return True
    except Exception:
        return False


def require_figlib():
    """Import figlib and activate the study's journal, or exit cleanly with a message."""
    try:
        import figlib
    except Exception as exc:
        print(f"SKIP: figlib is not available in vendor/figlib ({exc}). "
              "Run `copier update --trust` or `bash vendor/sync.sh <template> <journal>`.")
        sys.exit(0)
    figlib.use_journal(study()["journal"])
    return figlib

