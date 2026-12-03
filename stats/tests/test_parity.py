"""Checks for labstats: BH against statsmodels, and Python against R on demo data.

    python stats/tests/test_parity.py        # from the template root (or vendor/ in a project)

Prints a line per check and exits non-zero on a failure. R checks are skipped
when Rscript is not on PATH. Known, documented difference: the Schoenfeld PH
test p differs between lifelines and survival::cox.zph (different variance
estimators); HRs, CIs, Table 1 and regression estimates must agree.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
STATS = HERE.parent
sys.path.insert(0, str(STATS / "python"))

from labstats.cox import cox_table  # noqa: E402
from labstats.multiplicity import bh  # noqa: E402

fails = 0


def check(name, ok):
    global fails
    print(("ok   " if ok else "FAIL ") + name)
    fails += 0 if ok else 1


from statsmodels.stats.multitest import multipletests  # noqa: E402

rng = np.random.default_rng(42)
worst = max(float(np.abs(bh(p) - multipletests(p, method="fdr_bh")[1]).max())
            for p in (rng.random(n) for n in (1, 5, 50, 5000)))
check(f"bh matches statsmodels (max |delta| {worst:.1e})", worst < 1e-12)
holed = np.array([0.001, 0.02, np.nan, 0.3])
check("bh keeps NaN in place", np.isnan(bh(holed)[2]) and np.allclose(bh(holed)[[0, 1, 3]], bh(holed[[0, 1, 3]])))

# figlib sits beside stats both in the template and in a project's vendor/.
demo = STATS.parent / "figlib" / "demo_data" / "survival.csv"
if not demo.exists() or not shutil.which("Rscript"):
    print("skip R parity (no Rscript or no figlib demo data)")
else:
    d = pd.read_csv(demo)
    d["treated"] = (d["group"] == "Treatment").astype(int)
    py = cox_table(d, "time", "event", "treated", {"adj": ["age", "female"]}).iloc[0]
    r_code = f"""
    source("{STATS / 'R' / 'load.R'}")
    d <- read.csv("{demo}"); d$treated <- as.integer(d$group == "Treatment")
    r <- fit_cox(d, "time", "event", "treated", c("age", "female"))
    cat(jsonlite::toJSON(r[c("hr","lower","upper")], auto_unbox = TRUE, digits = 10))
    """
    out = subprocess.run(["Rscript", "-e", r_code], capture_output=True, text=True)
    try:
        r = json.loads(out.stdout.strip().splitlines()[-1])
        delta = max(abs(py[k] - r[k]) for k in ("hr", "lower", "upper"))
        check(f"Cox HR/CI Python vs R (max |delta| {delta:.1e})", delta < 1e-4)
    except Exception:
        check("Cox R run: " + out.stderr[-300:], False)

sys.exit(1 if fails else 0)
