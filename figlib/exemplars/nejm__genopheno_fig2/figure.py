"""NEJM exemplar: the genotype-phenotype Figure 2 layout on figlib's demo data.

Adapted from ~/KundishoraLab/brain-avm/genotype-phenotype/analysis/geno_pheno/composers/fig2_nejm.py
(main(): Theme.nejm(top=0.26), Composite(width="nejm"); row 1 the full-width forest at 1.7 in with
label / N / estimate columns 1.45 / 0.5 / 1.05 in and "Better" arrows; row 2 a Kaplan-Meier by score
(6.5 of 12 columns) beside a lookup grid of cumulative incidence at reference times (5.5 columns)),
2026-12-03. Generic labels and synthetic data only; no results of the paper are drawn.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

import figlib  # noqa: E402
from figlib.demo import load_demo  # noqa: E402
from figlib.styles.nejm import MRS_COLORS, Composite, panel, theme  # noqa: E402
from figlib.styles.nejm._kit import kaplan_meier  # noqa: E402
from figlib.styles.nejm._kit.panels import custom_panel  # noqa: E402

HERE = Path(__file__).resolve().parent
sg, surv = load_demo("subgroups"), load_demo("survival")

# a three-level score from the synthetic covariates (0, 1 or 2 of: age >= 65, female)
surv = surv.assign(score=((surv["age"] >= 65).astype(int) + surv["female"].astype(int)))
surv["Score"] = "Score " + surv["score"].astype(str)
levels = sorted(surv["Score"].unique())
times = (12, 24, 36)


def lookup(ax):                  # panel C of the paper: 1 - KM at reference times, one row per score
    t = theme()
    grid = np.array([[100 * (1 - kaplan_meier(d["time"], d["event"]).survival_at([x])[0]) for x in times]
                     for _, d in surv.groupby("Score")])
    cmap = LinearSegmentedColormap.from_list("lookup", MRS_COLORS)
    ax.imshow(grid, cmap=cmap, vmin=0, vmax=max(grid.max(), 1), aspect="auto")
    for (i, j), v in np.ndenumerate(grid):
        ax.text(j, i, f"{v:.0f}%", ha="center", va="center", fontsize=t.small_size,
                color="white" if v > grid.max() * 0.6 else "black")
    ax.set_xticks(range(len(times)))
    ax.set_xticklabels([str(x) for x in times])
    ax.set_yticks(range(len(levels)))
    ax.set_yticklabels(levels)
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_xlabel("Time (mo)")


fig = Composite(width="nejm", theme=theme())
fig.row([panel("forest", sg, n="n", group="group", xlab="Hazard ratio",
               favours=("Treatment Better", "Control Better"), title="Treatment Effect by Subgroup")],
        height=1.7)
fig.row([(panel("km", surv, group="Score", ci=False, xlab="Time (mo)", title="Time to Event by Score"), 6.5),
         (custom_panel(lookup, margins={"left": 0.75}, title="Cumulative Incidence by Score"), 5.5)],
        height=1.5)
figlib.save(fig.render(), HERE / "figure_py", journal="nejm", close=True)
