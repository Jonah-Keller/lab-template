# NEJM exemplar: Catheter-to-vessel figures

Source: `~/NeuroVERT/Catheter_to_Vessel_Ratio/analysis_v3/figures_nejm/make_figures.py`, specifically
`figure1`, `figure2` and `figure_s4_grotta`, all made with nejm_plots.

What it shows: three of that paper's NEJM panels on one page, using `Theme.nejm(top=0.26,
label_weight="normal")`.
- A: box plus points (5 columns): tinted boxes, sina points at alpha 0.55, plain group labels.
- B: a scatter with one least-squares fit and band per group (7 columns). Each fit is labelled at its
  right end instead of with a legend.
- C: a forest at 0.165 in per row, with label, N and estimate columns of 2.55, 0.75 and 1.3 in.
- D: Grotta bars, 0.9 in tall, with dashed connectors and the stepped legend.

    .venv/bin/python figlib/exemplars/nejm__catheter_vessel/figure.py   # -> figure_py.pdf / .png

The data are synthetic demo data (`continuous.csv`, `subgroups.csv`, `ordinal.csv`), with generic group
names. No study numbers are used.
