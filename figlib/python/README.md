# figlib (Python)

Publication figures for NEJM, JAMA, JNS and Nature with one-line calls. Sizes, fonts and colours come from `figlib/journals.yaml`. The function names and arguments are set by `docs/FIGURE_API.md`, and the R package (`fl_*`) uses the same ones.

## Install

```bash
uv pip install --python .venv/bin/python -e figlib/python --config-settings editable_mode=compat
```

(`compat` mode keeps `import figlib` working from the repo root, where the `figlib/` folder would otherwise shadow the package.)

## Quick start

```python
import figlib, pandas as pd
from figlib import panels
figlib.use_journal("nejm")                                   # or jama, jns, nature, natneuro
fig, axes = figlib.figure("double", height_mm=80)            # two panels side by side, mm exact
panels.km(pd.read_csv("figlib/demo_data/survival.csv"), ax=axes[0])
panels.forest(pd.read_csv("figlib/demo_data/subgroups.csv"), n="n", group="group", ax=axes[1])
figlib.tag_panels(fig, axes); figlib.save(fig, "results/04_figures/fig2")   # pdf + png (600 dpi)
```

Column arguments default to the contract names (`time="time"`, `estimate="estimate"` and so on), so data with those column names needs no arguments. Every panel takes `journal=None, palette=None, xlab, ylab, title=None, ax=None` and returns the Axes. Panels never print statistics. Put them in the caption with `fmt_p`, `fmt_est_ci` and `fmt_n_pct`, which follow the journal's style:

```python
figlib.fmt_p(0.0004, "jama")            # 'P < .001'
figlib.fmt_est_ci(1.23, 0.98, 1.54)     # NEJM '1.23 (0.98 to 1.54)'
figlib.fmt_n_pct(45, 366)               # '45 (12.3%)'
```

## Panels

| Panel | One-line call (demo data) |
|---|---|
| Forest | `panels.forest(subgroups, n="n", group="group", favours=("Treatment better", "Control better"))` |
| Kaplan-Meier + at-risk | `panels.km(survival)`; options `show_p=True`, `cumulative_incidence=True`, `cumulative_events=True` |
| Violin + box + points | `panels.violin(continuous, x="group", y="y", paired_id="id")` |
| Box + dots | `panels.boxdot(continuous, x="group", y="y")` |
| Scatter + fit + CI | `panels.scatter_fit(continuous, group="group", method="lm")` (or `"loess"`) |
| Bar with CI | `panels.bar_ci(trajectory, x="time", group="group")` |
| Dot-whisker estimates | `panels.estimates(subgroups, ref=1)` |
| Dumbbell | `panels.dumbbell(balance, label="covariate", value_a="smd_before", value_b="smd_after")` |
| Volcano | `panels.volcano(diffexp, label="feature", thresholds=(0.05, 1))` |
| Heatmap | `panels.heatmap(matrix_df)` (rows x columns DataFrame; clustered, diverging) |
| Love plot | `panels.love(balance, threshold=0.1)` |
| PS mirror histogram | `panels.ps_mirror(propensity)` |
| Spline dose-response | `panels.spline(spline_df, ref=40, hist=raw_x)` |
| Trajectory | `panels.trajectory(trajectory)` |
| Grotta bars | `panels.grotta(ordinal)` |
| CONSORT flow | `panels.consort(consort_df)` or `panels.consort(steps=[{"label": ..., "n": ..., "excluded": [...]}])` |
| Dot plot | `panels.dotplot(markers, "cell_type", "gene", "pct", "log2fc", sig="fdr")` |
| Embedding (UMAP) | `panels.embedding(cells, color="cell_type")` |
| Spatial map | `panels.spatial_map(cells, "x_um", "y_um", "expression", scale_bar=200)` |
| Lollipop | `panels.lollipop(enrichment, "term", "nes", size="n_genes", sig="fdr")` |
| Network | `panels.network(edges, weight="score", nodes=nodes, node_color="module")` |
| UpSet | `panels.upset(membership, sets=[...], min_cell=11)` |
| Sankey | `panels.sankey(flow, ["source", "imaging", "status"], "n", min_cell=11)` |
| Manhattan | `panels.manhattan(gwas, label="gene")` |

NEJM-only extras: `from figlib.nejm import add_y_break, auto_y_break, add_difference_bracket`.

Demo data: `from figlib.demo import load_demo, demo_matrix`. Worked calls: `from figlib.examples import draw; draw("km", journal="nature")` (the calls live in `figlib/demo_data/examples.yaml`, shared with R).

## Gallery and tests

```bash
.venv/bin/python figlib/python/make_gallery.py      # figlib/gallery/python/<journal>/<panel>.png + index.html
.venv/bin/python -m pytest -q figlib/python/tests
```

`make_gallery.py` also reports any panel whose content spills outside the figure box.

## Where the code came from

Adapted from `~/KundishoraLab/figure-templates/nejm_plots` (KM, forest, grotta, trajectory, y-axis break, difference bracket, groups), `figure-templates/figkit` (volcano, heatmap) and `pten-organoid/analysis/lib/nam.py` (mm layout, save). Each file's header names its source.
