"""Nature exemplar: an omics figure in the gotham style (volcano, heatmap, boxes, composition).

Re-creates the layout of a gotham main figure as assembled by ~/KundishoraLab/brain-avm/gotham/scripts/
07_manuscript_figures/_composites/assemble.py from its panel producers (Fig3/render_fig3b_volcano.py,
Fig2/render_fig2c_paired_boxes.py, the _nam.py stacked composition) plus the BioMe-library heatmap, on
figlib's synthetic demo data. Two rows on the 183-mm double column: a wide volcano beside a heatmap,
then box + dots beside a stacked composition.

    .venv/bin/python figlib/exemplars/nature__gotham/figure.py
"""
from pathlib import Path

import figlib
from figlib import panels
from figlib.demo import demo_matrix, load_demo

HERE = Path(__file__).resolve().parent

figlib.use_journal("nature")
fig, axes = figlib.figure("double", height_mm=130, nrows=2, ncols=2, width_ratios=[1.25, 1])

# a: differential expression, labels in two columns with dotted leaders (_nam.volcano)
panels.volcano(load_demo("diffexp"), effect="effect", p="p", label="feature", n_label=12,
               xlab="log2 fold change", ylab="-log10 P", journal="nature", ax=axes[0])
# b: top features x samples, clustered, z-scored (panel_heatmap)
panels.heatmap(demo_matrix(), legend_title="z score", journal="nature", ax=axes[1])
# c: one value per sample by group, filled boxes with every point (_nam.boxplot + strip)
panels.boxdot(load_demo("continuous"), x="group", y="y", ylab="Module score", journal="nature", ax=axes[2])
# d: composition per group with connecting bands (_nam.stacked_bar)
panels.grotta(load_demo("ordinal"), group="group", category="category", proportion="proportion",
              legend_title="Class", xlab="Share of cells (%)", journal="nature", ax=axes[3])

figlib.tag_panels(fig, axes)
figlib.save(fig, HERE / "figure_py", close=True)
