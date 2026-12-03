# JAMA exemplar: main cumulative-incidence figure (glp1-sah style)

**Source composer:** `~/NeuroVERT/glp1-sah-v10/analysis/producers/01_figures_jama.py`, `km_figure()`
(Figure 2, panels A and B), which draws each panel with `km_panel()` from
`~/NeuroVERT/glp1-sah-v10/analysis/jama/jama_templates.py`.

The layout: one cumulative-incidence panel per main comparison, stacked in a full-width figure
(the paper used 7 inches wide and 4.3 inches per panel). Each panel has the letter inside its bold
title ("A   Primary comparison"), a boxed one-row arm legend above the plot, light horizontal
gridlines, a corner annotation and a left-aligned number-at-risk table. The paper's annotation
held the hazard ratio and the log-rank P from the TriNetX export. Here only the log-rank P is shown
(`show_p=True`). In a project, pass the HR text from your Cox model through `annotation=`, for
example `fmt_est_ci(hr, lo, hi, journal="jama")`.

Data: figlib's synthetic `survival.csv`, with arms relabelled "Exposed" / "Comparator". Panel B
is the subset aged 65 years or older. No study numbers, drugs or cohort labels from the paper
are used.

    .venv/bin/python figlib/exemplars/jama__glp1_sah/figure.py   # -> figure_py.pdf / .png
    Rscript figlib/exemplars/jama__glp1_sah/figure.R             # -> figure_r.pdf / .png

The R version uses the R JAMA KM, which is ported from the lab's R template
(trinetx-cohort-template `km_curve`). Its arm key is therefore a legend under the plot, and its
risk-table names are bold and right-aligned. See `../jama__trinetx_cohort/`.
