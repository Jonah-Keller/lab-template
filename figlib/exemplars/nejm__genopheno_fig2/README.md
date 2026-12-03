# NEJM exemplar: genotype-phenotype Figure 2

Source composer: `~/KundishoraLab/brain-avm/genotype-phenotype/analysis/geno_pheno/composers/fig2_nejm.py`.
Python draws it with the vendored nejm_plots kit. R draws it with the R ports (`figlib/R/R/style_nejm_*.R`).

What it shows: the NEJM forest and a KM row.
- Row 1 is a full-width subgroup forest, 1.7 in tall. It has striped rows and subgroup headers with
  indented levels. The text columns are 1.45 in (labels), 0.5 in (N) and 1.05 in ("HR (lo–hi)"),
  the squares are black, and bold "Better" labels sit under two arrows.
- Row 2 has a Kaplan-Meier panel by a three-level score (6.5 of 12 columns), with censor ticks, no
  band and the numbers at risk. Beside it is a grid of cumulative incidence at reference times, in
  the kit's slate-blue ramp.

    .venv/bin/python figlib/exemplars/nejm__genopheno_fig2/figure.py   # -> figure_py.pdf / .png
    Rscript figlib/exemplars/nejm__genopheno_fig2/figure.R              # -> figure_r.pdf / .png

The data are synthetic demo data (`subgroups.csv`, `survival.csv`). The score is made from the
synthetic age and sex columns. None of the paper's features or results are used.
