"""05 supplement: sensitivity ladder, E-value and subgroup interactions.

Reads:  data/processed/analysis_cohort.csv, study.yaml (sensitivity.ladder, subgroups)
Writes: results/05_supplement/sensitivity_ladder.csv (full), sensitivity_table.csv (display), subgroups.csv,
        stats manifest `sensitivity`
Families: `sensitivity` (not adjusted: robustness, not new claims) and
`subgroups` (interaction P values, BH), both declared in study.yaml.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))  # noqa: E401,E702
import pandas as pd

from lib.paths import data_path, seed_everything, stage_results, study
# lib.paths puts vendor/stats and vendor/figlib on the import path: import it first
from labstats.cox import fit_cox
from labstats.manifest import est_ci, p_value, read_stats, value, write_stats
from labstats.multiplicity import bh, require_family
from labstats.sensitivity import evalue, run_cox_ladder

cfg = study()
seed = seed_everything()
require_family("sensitivity", cfg)
sub_family = require_family("subgroups", cfg)
out = stage_results(__file__)
o = cfg["outcome"]
d = pd.read_csv(data_path("processed", "analysis_cohort.csv"))

# Ladder
lad = run_cox_ladder(d, o["time"], o["event"], "treated", cfg["sensitivity"]["ladder"], seed=seed)
lad.to_csv(out / "sensitivity_ladder.csv", index=False)
try:  # journal-style estimate + CI for the display table
    import figlib
    figlib.use_journal(cfg["journal"])
    est_ci_text = figlib.fmt_est_ci
except Exception:
    def est_ci_text(e, lo, hi):
        return f"{e:.2f} ({lo:.2f} to {hi:.2f})"
pd.DataFrame({"Analysis": lad["description"], "Patients, n": lad["n"], "Events, n": lad["events"],
              "Hazard ratio (95% CI)": [est_ci_text(*x) for x in zip(lad.hr, lad.lower, lad.upper)]}
             ).to_csv(out / "sensitivity_table.csv", index=False)

# E-value for the primary estimate (stage 03 wrote it to the manifest)
prim = read_stats()["primary_hr"]
hr, lo, hi = prim["est"], prim["lo"], prim["hi"]
ev = evalue(hr, lo, hi, measure=cfg["sensitivity"]["evalue"]["measure"],
            rare=cfg["sensitivity"]["evalue"]["rare_outcome"])

# Subgroups: exposure x subgroup interaction, one model per subgroup
rows = []
for sg in cfg.get("subgroups", []):
    x = d[sg["column"]]
    d["_sg"] = (x >= sg["cut"]).astype(int) if "cut" in sg else x.astype(int)
    d["_int"] = d["treated"] * d["_sg"]
    inter = fit_cox(d, o["time"], o["event"], "_int", ["treated", "_sg"])
    for lvl, lab in sg["levels"].items():
        r = fit_cox(d[d["_sg"] == int(lvl)], o["time"], o["event"], "treated")
        rows.append({"subgroup": sg["label"], "name": sg["name"], "level": lab, **{k: r[k] for k in ("n", "events", "hr", "lower", "upper")},
                     "p_interaction": inter["p"]})
sub = pd.DataFrame(rows)
pint = sub.drop_duplicates("name")[["name", "p_interaction"]].copy()
pint["q_interaction"] = bh(pint["p_interaction"]) if sub_family.get("method") == "bh" else pint["p_interaction"]
sub = sub.merge(pint[["name", "q_interaction"]], on="name")
sub.to_csv(out / "subgroups.csv", index=False)

stats = {f"{r.level.lower()}_hr": est_ci(r.hr, r.lower, r.upper) for r in lad.itertuples()}
stats |= {
    "evalue_point": value(ev["evalue_point"], digits=2),
    "evalue_ci": value(ev["evalue_ci"], digits=2),
    "hr_min": value(lad.hr.min(), digits=2),
    "hr_max": value(lad.hr.max(), digits=2),
}
for r in pint.itertuples():
    stats[f"p_interaction_{r.name}"] = p_value(r.p_interaction)
write_stats("sensitivity", stats, source=__file__)
print(lad[["level", "description", "n", "hr", "lower", "upper"]].round(3).to_string(index=False))
print(f"E-value {ev['evalue_point']:.2f} (CI limit {ev['evalue_ci']:.2f}); subgroups -> results/05_supplement/subgroups.csv")
