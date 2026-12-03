"""Nature Medicine exemplar: a survival figure in the gbm-testosterone style (forest | KM side by side).

Re-creates the main survival composite composed by ~/NeuroVERT/gbm-testosterone/analysis/figures/fig2/
e_survival/05_main_composite.R (forest with the pooled diamond beside a two-group KM, widths 1 : 1.05,
183 mm x 85 mm) on figlib's synthetic demo data, with the Nature a / b tags.

    .venv/bin/python figlib/exemplars/nature__gbm-testosterone/figure.py
"""
from pathlib import Path

import figlib
from figlib import panels
from figlib.demo import load_demo

HERE = Path(__file__).resolve().parent

figlib.use_journal("nature")
fig, axes = figlib.figure("double", height_mm=85, nrows=1, ncols=2, width_ratios=[1, 1.05])

panels.forest(load_demo("subgroups"), label="label", estimate="estimate", lower="lower", upper="upper",
              group="group", xlab="Hazard ratio (log scale)", title="Subgroups", journal="nature",
              ax=axes[0])
panels.km(load_demo("survival"), time="time", event="event", group="group",
          xlab="Months from randomization", ylab="Overall survival probability", title="All patients",
          journal="nature", ax=axes[1])

figlib.tag_panels(fig, axes)
figlib.save(fig, HERE / "figure_py", close=True)
