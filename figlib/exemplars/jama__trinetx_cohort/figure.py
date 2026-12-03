"""JAMA exemplar: the TriNetX cohort template's cumulative-incidence figure (fig_km).

Re-creates ~/NeuroVERT/trinetx-cohort-template/analysis/producers/02_fig_km.R on figlib's
synthetic demo data with the Python JAMA panels: one cumulative-incidence panel with its
number-at-risk table per matched comparison, titled "<exposure> vs <comparator>", stacked in one
full-width column, height min(9.5 in, 3.1 in per comparison). The Python JAMA KM follows the
lab's Python house style (glp1-sah jama_templates.py), so the arms are keyed by a boxed legend
as well as the title.

    .venv/bin/python figlib/exemplars/jama__trinetx_cohort/figure.py   # -> figure_py.pdf / .png
"""
from pathlib import Path

import figlib
from figlib import panels
from figlib.demo import load_demo

HERE = Path(__file__).resolve().parent

figlib.use_journal("jama")
surv = load_demo("survival")
spec = [surv.assign(group=surv["group"].map({"Treatment": "Exposed A", "Control": "Comparator"})),
        surv[surv["female"] == 1].assign(
            group=lambda d: d["group"].map({"Treatment": "Exposed B", "Control": "Comparator"}))]

fig, axes = figlib.figure("double", height_mm=min(9.5, 3.1 * len(spec)) * 25.4, nrows=len(spec),
                          ncols=1)
for ax, d in zip(axes, spec):
    arms = list(dict.fromkeys(d["group"]))
    panels.km(d, time="time", event="event", group="group", at=[0, 12, 24, 36, 48, 60],
              cumulative_incidence=True, xlab="Months since index", title=" vs ".join(arms), ax=ax)

figlib.save(fig, HERE / "figure_py", close=True)
