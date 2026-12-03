"""NEJM exemplar: the genotype-phenotype Figure 1 layout on figlib's demo data.

Adapted from ~/KundishoraLab/brain-avm/genotype-phenotype/analysis/geno_pheno/composers/fig1_nejm.py
(main(): Theme.nejm(top=0.26), Composite(width="nejm"), four rows of two panels at 1.15 / 1.05 / 1.05 /
1.25 in), 2026-12-03. Generic labels and synthetic data only; no results of the paper are drawn.
Panels: A category counts (custom bar), B values by group (violin), C time to event (KM, no band,
median drop lines), D distribution by group (density), E time to a second event (KM, censor ticks,
CI band), F rate by group (point estimates), G and H outcome against age (scatter with fits).
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import figlib  # noqa: E402
from figlib.demo import load_demo  # noqa: E402
from figlib.styles.nejm import COLORS, Composite, panel, theme  # noqa: E402
from figlib.styles.nejm._kit.panels import custom_panel  # noqa: E402

HERE = Path(__file__).resolve().parent
surv, cont = load_demo("survival"), load_demo("continuous")
groups = list(pd.unique(cont["group"]))
cols = [COLORS[k] for k in ("teal", "orange", "red")]


def counts(ax):                       # panel B of the paper: horizontal bars with "n (%)" beside them
    t = theme()
    n = cont["group"].value_counts().reindex(groups).to_numpy()
    y = np.arange(len(groups))[::-1]
    ax.barh(y, n, color=cols, height=0.7, zorder=2)
    for yy, v in zip(y, n):
        ax.text(v + n.sum() * 0.012, yy, f"{v} ({100 * v / n.sum():.1f}%)", va="center", ha="left",
                fontsize=t.small_size)
    ax.set_yticks(y)
    ax.set_yticklabels(groups)
    ax.set_xlabel(f"No. of Participants (N={n.sum()})")
    ax.set_xlim(0, n.max() * 1.35)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)


def density(ax):                      # panel E of the paper: a KDE line per group, key top right
    from scipy.stats import gaussian_kde
    grid = np.linspace(cont["x"].min(), cont["x"].max(), 200)
    for g, c in zip(groups, cols):
        v = cont.loc[cont["group"] == g, "x"]
        ax.plot(grid, gaussian_kde(v)(grid), color=c, lw=theme().line_lw, label=g)
    ax.set_xlabel("Age (yr)")
    ax.set_ylabel("Density")
    ax.set_ylim(0, ax.get_ylim()[1] * 1.15)        # headroom: the top tick stays clear of the title
    ax.legend(loc="upper right", frameon=False, handlelength=1.1, handletextpad=0.5, labelspacing=0.25)


rate = (surv.groupby("group").agg(events=("event", "sum"), py=("time", "sum")).reset_index())
rate["estimate"] = 100 * rate["events"] / rate["py"]
se = np.sqrt(rate["events"]) / rate["py"] * 100
rate["lower"], rate["upper"] = rate["estimate"] - 1.96 * se, rate["estimate"] + 1.96 * se

fig = Composite(width="nejm", theme=theme())
fig.row([custom_panel(counts, margins={"left": 1.0}, title="Participants by Group"),
         panel("violin", cont, x="group", y="y", ylab="Score", title="Score by Group")], height=1.15)
fig.row([panel("km", surv, ci=False, medians=True, xlab="Time (mo)", title="Time to First Event"),
         custom_panel(density, margins={"right": 0.2}, title="Age Distribution by Group")], height=1.05)
fig.row([panel("km", surv, cumulative_incidence=True, xlab="Time (mo)", title="Time to Second Event"),
         panel("estimates", rate, label="group", ylab="Events/100 Person-Mo",
               title="Event Rate")], height=1.05)
fig.row([panel("scatter_fit", cont, x="x", y="y", group="group", xlab="Age (yr)", ylab="Score",
               title="Score and Age"),
         panel("scatter_fit", cont, x="x", y="y", method="loess", xlab="Age (yr)", ylab="Score",
               title="Score and Age, Pooled")], height=1.25)
figlib.save(fig.render(), HERE / "figure_py", journal="nejm", close=True)
