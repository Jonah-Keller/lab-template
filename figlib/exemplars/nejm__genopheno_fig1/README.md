# NEJM exemplar: genotype-phenotype Figure 1

Source composer: `~/KundishoraLab/brain-avm/genotype-phenotype/analysis/geno_pheno/composers/fig1_nejm.py`
(with `analysis/helper_scripts/fig_style.py`), drawn by the vendored nejm_plots kit
(`figlib/python/figlib/styles/nejm/_kit/`).

What it shows: the NEJM composite.
- One 7.1 in page from the kit's `Composite(width="nejm")` and `Theme.nejm(top=0.26)`, with capital
  letters, short Title Case headers and grey rules between panels.
- Four rows of two panels, 1.15, 1.05, 1.05 and 1.25 in tall, as the paper.
- A: counts as horizontal bars, with "n (%)" beside each bar.
- B: violins with every point and "name / (n=..)" labels.
- C and E: Kaplan-Meier panels in percent, with a "No. at Risk" table, the key stacked top right on
  a white ground, and censor ticks. C has no CI band and has dashed median drop lines.
- D: densities.
- F: point estimates.
- G and H: scatters with fits labelled at their ends.

    .venv/bin/python figlib/exemplars/nejm__genopheno_fig1/figure.py   # -> figure_py.pdf / .png

The data are figlib's synthetic demo data (`survival.csv`, `continuous.csv`), with generic labels. None of
the paper's variants, cohorts or results are used.
