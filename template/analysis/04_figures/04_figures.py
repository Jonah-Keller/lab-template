"""04 figures: Figure 1 (cohort flow) and Figure 2 (Kaplan-Meier), through figlib only.

Reads:  results/01_cohort/consort.csv, data/processed/analysis_cohort.csv
Writes: results/04_figures/fig1_consort.{pdf,png}, fig2_km.{pdf,png}
Figures are registered in manuscript/registry.yaml (fig_consort, fig_km).
Statistics go in the caption (from the manifest), not on the panel.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))  # noqa: E401,E702
import pandas as pd

from lib.paths import data_path, path, require_figlib, stage_results, study

fl = require_figlib()  # exits cleanly with a message if figlib is not vendored yet
cfg = study()
out = stage_results(__file__)

# Figure 1: cohort flow, from the counts stage 01 wrote
steps = fl.panels.outcomes.steps_from_frame(pd.read_csv(path("results", "01_cohort", "consort.csv")))
fig, ax = fl.figure(layout="single", height_mm=110)
fl.panels.consort(steps=steps, ax=ax)
fl.save(fig, out / "fig1_consort")

# Figure 2: Kaplan-Meier with at-risk table
d = pd.read_csv(data_path("processed", "analysis_cohort.csv"))
d["arm"] = d["treated"].map({1: cfg["exposure"]["label"], 0: cfg["exposure"]["reference_label"]})
fig, ax = fl.figure(layout="single", height_mm=90)
fl.panels.km(d, time=cfg["outcome"]["time"], event=cfg["outcome"]["event"], group="arm", ax=ax,
             xlab=f"Time since cohort entry ({cfg['outcome']['time_unit']})")
fl.save(fig, out / "fig2_km")
print("figures: results/04_figures/fig1_consort, fig2_km (pdf + png)")
