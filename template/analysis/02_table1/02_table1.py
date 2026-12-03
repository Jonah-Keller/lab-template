"""02 Table 1: baseline characteristics by exposure, with standardized differences.

Reads:  data/processed/analysis_cohort.csv
Writes: results/02_table1/table1.csv (aggregate, small cells masked), stats manifest section `baseline`
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))  # noqa: E401,E702
import pandas as pd

from lib.paths import data_path, stage_results, study
# lib.paths puts vendor/stats and vendor/figlib on the import path: import it first
from labstats.manifest import value, write_stats
from labstats.table_one import table_one

cfg = study()
out = stage_results(__file__)
cov = cfg["covariates"]
d = pd.read_csv(data_path("processed", "analysis_cohort.csv"))
d["arm"] = d["treated"].map({1: cfg["exposure"]["label"], 0: cfg["exposure"]["reference_label"]})

t1 = table_one(d, "arm", continuous=cov.get("continuous", []), categorical=cov.get("categorical", []),
               nonnormal=cov.get("nonnormal", []), labels=cov.get("labels", {}),
               min_cell=cfg["privacy"]["min_cell"])
t1.to_csv(out / "table1.csv", index=False)

smds = pd.to_numeric(t1["smd"], errors="coerce")
stats = {"baseline_max_smd": value(float(smds.max()), digits=2),
         "baseline_n_imbalanced": int((smds >= 0.1).sum())}
for v in cov.get("continuous", []):  # e.g. age_mean, cited by the journal skeleton
    stats[f"{v}_mean"] = value(float(d[v].mean()), digits=1)
write_stats("baseline", stats, source=__file__, prefix=False)
print(f"table 1: {len(t1)} rows, max SMD {smds.max():.2f} -> results/02_table1/table1.csv")
