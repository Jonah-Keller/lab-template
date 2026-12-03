# JAMA exemplar: cumulative-incidence figure (TriNetX cohort template)

**Source composer:** `~/NeuroVERT/trinetx-cohort-template/analysis/producers/02_fig_km.R`
(`fig_km`), which draws each comparison with `km_curve()` and `km_risk_table()` from
`analysis/helpers/figure_helpers.R`.

The layout: for each matched comparison, a cumulative-incidence curve whose centred title names
the arms in their own colours ("Exposed A vs Comparator") and stands in for a legend. Under it
sits the number-at-risk table, with bold arm names right-aligned left of time 0 (counts switch to
thousands once any count reaches 10,000). Each curve and table pair is stacked at heights 5 : 1.3,
the pairs go in one full-width column, and the figure height is min(9.5 in, 3.1 in per
comparison). The figure has no panel letters, as in the producer.

Data: figlib's synthetic `survival.csv`. There are two generic comparisons: the whole cohort, and
the female subset with a second exposure label. No study numbers, codes or cohort labels from
the template's studies are used.

    Rscript figlib/exemplars/jama__trinetx_cohort/figure.R             # -> figure_r.pdf / .png
    .venv/bin/python figlib/exemplars/jama__trinetx_cohort/figure.py   # -> figure_py.pdf / .png

The Python version uses the Python JAMA KM, which is ported from glp1-sah `jama_templates.py`.
It keys the arms with a boxed legend as well as the title.

Since 2026-12-03 the R panels also follow the glp1-sah JAMA code (`jama_templates.py`) to match
Python, so `figure_r.png` now shows the boxed legend and plain risk table rather than this
composer's coloured title and bold right-aligned arm names.
