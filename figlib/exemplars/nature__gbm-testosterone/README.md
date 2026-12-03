# Nature Medicine exemplar: gbm-testosterone survival figure

Source composer: `~/NeuroVERT/gbm-testosterone/analysis/figures/fig2/e_survival/05_main_composite.R`
(the forest + KM survival composite), drawing with `helpers/forest_panel.R` and `helpers/km_panel.R`.

What it shows: the Nature Medicine clinical look. A single-colour forest whose summary row is a larger
diamond, with a dashed reference line and no text columns, sits beside a KM drawn in the white-to-magenta
ramp with a light CI band and no censor ticks. A "Number at risk" strip keyed by short coloured lines sits
under the KM. Both are 183 mm wide and 85 mm tall, at 7 pt Arial with bold lower-case tags.

Run either version from the repository root:

    Rscript figlib/exemplars/nature__gbm-testosterone/figure.R      # -> figure_r.pdf / .png
    .venv/bin/python figlib/exemplars/nature__gbm-testosterone/figure.py   # -> figure_py.pdf / .png

The data are figlib's synthetic demo data (`subgroups.csv`, `survival.csv`). None of the paper's
numbers, cohorts or gene names are used.
