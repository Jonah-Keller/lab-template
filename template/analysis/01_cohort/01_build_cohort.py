"""01 cohort: apply the inclusion rules in config/study.yaml, count every exclusion.

Reads:  data.raw_file (study.yaml)
Writes: data/processed/analysis_cohort.csv  (patient level: stays in data/, gitignored)
        results/01_cohort/consort.csv        (aggregate counts, figlib consort format)
        stats manifest section `cohort`: plain keys the journal skeleton cites
        (n_participants, followup_median) plus n_source, n_excluded_<i>, n_treated, ...
Prints aggregate counts only, never rows.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))  # noqa: E401,E702
import pandas as pd
from lifelines import KaplanMeierFitter

from lib.paths import data_path, path, seed_everything, stage_results, study
# lib.paths puts vendor/stats and vendor/figlib on the import path: import it first
from labstats.manifest import n_pct, stat_text, write_stats
from labstats.suppression import mask_count

cfg = study()
seed_everything()
out = stage_results(__file__)
min_cell = cfg["privacy"]["min_cell"]

raw = pd.read_csv(path(cfg["data"]["raw_file"]))
d = raw.copy()
steps = [{"step": 1, "label": "Patients in source data", "n": len(d), "reason": "", "excluded": ""}]
stats = {"n_source": len(d)}
for i, rule in enumerate(cfg["cohort"]["inclusion"], start=1):
    keep = d.query(rule["expr"])
    dropped = len(d) - len(keep)
    steps.append({"step": 1, "label": "", "n": "", "reason": f"Not meeting: {rule['label']}", "excluded": dropped})
    stats[f"n_excluded_{i}"] = stat_text(mask_count(dropped, min_cell))
    d = keep

exp = cfg["exposure"]
d["treated"] = (d[exp["column"]] == exp["treated_level"]).astype(int)
steps.append({"step": 2, "label": "Analysed", "n": len(d), "reason": "", "excluded": ""})

pd.DataFrame(steps).to_csv(out / "consort.csv", index=False)
data_path("processed").mkdir(parents=True, exist_ok=True)
d.to_csv(data_path("processed", "analysis_cohort.csv"), index=False)

n, nt = len(d), int(d.treated.sum())
# median follow-up by reverse Kaplan-Meier (censoring as the event)
o = cfg["outcome"]
rkm = KaplanMeierFitter().fit(d[o["time"]], 1 - d[o["event"]])
q1, q3 = (float(rkm.percentile(p)) for p in (0.75, 0.25))
fu = f"{rkm.median_survival_time_:.1f} {o['time_unit']} (IQR, {q1:.1f} to {q3:.1f})"
stats |= {
    "n_participants": n,
    "followup_median": stat_text(fu),
    "n_treated": n_pct(nt, n, min_cell=min_cell),
    "n_reference": n_pct(n - nt, n, min_cell=min_cell),
    "n_events": n_pct(int(d[cfg["outcome"]["event"]].sum()), n, min_cell=min_cell),
}
write_stats("cohort", stats, source=__file__, prefix=False)
print(f"cohort: {len(raw):,} in source -> {n:,} analysed ({nt:,} {exp['label']}, {n - nt:,} {exp['reference_label']})")
