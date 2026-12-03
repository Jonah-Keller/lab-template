"""JAMA exemplar: the glp1-sah main cumulative-incidence figure (Figure 2), panels A and B.

Re-creates km_figure() from ~/NeuroVERT/glp1-sah-v10/analysis/producers/01_figures_jama.py on
figlib's synthetic demo data: one cumulative-incidence panel per main comparison, stacked in a
full-width figure (the paper: 7 inches wide, 4.3 inches per panel), each with the letter in its
bold title, the boxed arm legend, a corner annotation (the paper's HR text and log-rank P; here
the log-rank P only) and the number-at-risk table.

    .venv/bin/python figlib/exemplars/jama__glp1_sah/figure.py   # -> figure_py.pdf / .png
"""
from pathlib import Path

import figlib
from figlib import panels
from figlib.demo import load_demo

HERE = Path(__file__).resolve().parent
ARMS = {"Treatment": "Exposed", "Control": "Comparator"}     # generic first-named / comparator

figlib.use_journal("jama")
surv = load_demo("survival").assign(group=lambda d: d["group"].map(ARMS))
comparisons = [("A", "Primary comparison", surv),
               ("B", "Comparison restricted to age 65 years or older", surv[surv["age"] >= 65])]

# the paper's canvas: one 4.3-inch (109 mm) band per comparison, full JAMA width
fig, axes = figlib.figure("double", height_mm=105 * len(comparisons), nrows=len(comparisons),
                          ncols=1)
for ax, (letter, label, d) in zip(axes, comparisons):
    panels.km(d, time="time", event="event", group="group", at=[0, 12, 24, 36, 48, 60],
              cumulative_incidence=True, show_p=True, xlab="Time since index, mo",
              ylab="Cumulative incidence of the outcome, %", title=f"{letter}   {label}", ax=ax)

figlib.save(fig, HERE / "figure_py", close=True)
