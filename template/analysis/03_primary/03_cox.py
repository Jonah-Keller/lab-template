"""03 primary analysis: Cox model, treated vs reference, as declared in study.yaml.

Reads:  data/processed/analysis_cohort.csv
Writes: results/03_primary/cox_models.csv (Table 2), stats manifest `primary`
The primary family is declared in study.yaml (testing.families.primary) before this runs.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))  # noqa: E401,E702
import pandas as pd

from lib.paths import data_path, seed_everything, stage_results, study
# lib.paths puts vendor/stats and vendor/figlib on the import path: import it first
from labstats.cox import cox_table
from labstats.manifest import est_ci, p_value, write_stats
from labstats.multiplicity import require_family

cfg = study()
seed_everything()
require_family("primary", cfg)
out = stage_results(__file__)
o, cov = cfg["outcome"], cfg["covariates"]

d = pd.read_csv(data_path("processed", "analysis_cohort.csv"))
models = {"Unadjusted": [], "Minimally adjusted": cov["minimal"], "Fully adjusted": cov[cfg["primary_model"]["covariates"]]}
tab = cox_table(d, o["time"], o["event"], "treated", models)
tab.to_csv(out / "cox_models.csv", index=False)

prim = tab.set_index("model").loc["Fully adjusted"]
crude = tab.set_index("model").loc["Unadjusted"]
write_stats("primary", {
    "n": int(prim.n),
    "events": int(prim.events),
    "hr": est_ci(prim.hr, prim.lower, prim.upper),
    "p": p_value(prim.p),
    "crude_hr": est_ci(crude.hr, crude.lower, crude.upper),
    "ph_p": p_value(prim.ph_p),
}, source=__file__)
print(tab[["model", "n", "events", "hr", "lower", "upper", "p", "ph_p"]].round(3).to_string(index=False))
if prim.ph_p < 0.05:
    print("WARNING: proportional-hazards check P<0.05 for the exposure. See stats/PLAYBOOK.md section 5.")
