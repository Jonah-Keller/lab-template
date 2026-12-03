# JNS exemplar: propensity-matched cohort figure (MMD style)

**Source composer:** the MMD project's plot set, `~/NeuroVERT/MMD/code/plots/plot_love.R`,
`plot_ps_mirror.R` and `plot_forest.R`, called from `analysis/02_example_analysis/manuscript.Rmd`.
MMD has no single multi-panel PSM composer, so this script assembles the three panels the way the
manuscript uses them: A balance (love plot), B propensity-score overlap (mirror histogram),
C subgroup hazard ratios in the matched cohort (forest, full width).

Data: figlib's synthetic demo files (`balance.csv`, `propensity.csv`, `subgroups.csv`). No study
numbers or labels from the paper.

    .venv/bin/python figlib/exemplars/jns__mmd_psm/figure.py   # -> figure_py.pdf / .png
    Rscript figlib/exemplars/jns__mmd_psm/figure.R             # -> figure_r.pdf / .png
