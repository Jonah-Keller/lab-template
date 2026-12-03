"""NEJM exemplar: the Catheter-to-vessel NEJM figures (Figures 1, 2 and S4) on figlib's demo data.

Adapted from ~/NeuroVERT/Catheter_to_Vessel_Ratio/analysis_v3/figures_nejm/make_figures.py
(figure1: Theme.nejm(top=0.26, label_weight="normal"), box + points (5 columns) beside a scatter with
one fit per group and direct labels (7 columns) at 2.2 in; figure2: a forest at 0.165 in per row with
label / N / estimate columns 2.55 / 0.75 / 1.3 in; figure_s4_grotta: Grotta bars at 0.9 in with 1.15 in
of group labels), 2026-12-03, all on one page. Generic labels and synthetic data only.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import figlib  # noqa: E402
from figlib.demo import load_demo  # noqa: E402
from figlib.styles.nejm import Composite, panel, theme  # noqa: E402

HERE = Path(__file__).resolve().parent
cont, sg, ordinal = load_demo("continuous"), load_demo("subgroups"), load_demo("ordinal")

fig = Composite(width="nejm", theme=theme(label_weight="normal"))
fig.row([(panel("boxdot", cont, x="group", y="y", ylab="Relative sizing (%)", title="Relative Sizing"), 5),
         (panel("scatter_fit", cont, x="x", y="y", group="group", xlab="Diameter (mm)", ylab="Outer diameter (mm)",
                title="Outer Diameter vs. Diameter"), 7)], height=2.2)
rows = len(sg) + sg["group"].nunique()
fig.row([panel("forest", sg, n="n", group="group", xlab="Odds ratio", favours=("Group B Better", "Group A Better"),
               widths=dict(label_w=2.55, n_w=0.75, est_w=1.3), title="Group A vs. Group B: Worse Outcome")],
        height=0.165 * rows + 0.05)
fig.row([panel("grotta", ordinal, legend_title="Score on the Modified Rankin Scale at 90 Days",
               xlab="Percentage of Patients", title="90-Day Score by Group")], height=0.9)
figlib.save(fig.render(), HERE / "figure_py", journal="nejm", close=True)
