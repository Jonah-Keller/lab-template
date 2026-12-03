"""JNS exemplar: a propensity-matched cohort figure in the MMD style (love + PS mirror + forest).

Re-creates the PSM figure the MMD project builds from its plot set (~/NeuroVERT/MMD/code/plots/
plot_love.R, plot_ps_mirror.R, plot_forest.R, called from analysis/02_example_analysis/
manuscript.Rmd), on figlib's synthetic demo data.

    .venv/bin/python figlib/exemplars/jns__mmd_psm/figure.py
"""
from pathlib import Path

import figlib
from figlib import panels
from figlib.demo import load_demo

HERE = Path(__file__).resolve().parent

figlib.use_journal("jns")
fig, axes = figlib.figure("double", height_mm=150, nrows=2, ncols=2, height_ratios=[1, 1])
gs = axes[0].get_gridspec()
for a in axes[2:]:
    a.remove()
ax_forest = fig.add_subplot(gs[1, :])

# A: covariate balance before and after matching
panels.love(load_demo("balance"), covariate="covariate", smd_before="smd_before",
            smd_after="smd_after", journal="jns", ax=axes[0])
# B: propensity-score overlap, treated above / control below
panels.ps_mirror(load_demo("propensity"), ps="ps", treatment="treatment", journal="jns", ax=axes[1])
# C: matched-cohort hazard ratios by subgroup
panels.forest(load_demo("subgroups"), label="label", estimate="estimate", lower="lower",
              upper="upper", xlab="Hazard ratio (95% CI)", journal="jns", ax=ax_forest)

figlib.tag_panels(fig, [axes[0], axes[1], ax_forest])
figlib.save(fig, HERE / "figure_py", close=True)
