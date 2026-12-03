# JNS exemplar: prediction-model figure (ASCEND)

**Source composer:** `~/NeuroVERT/causal_ml/scripts/make_figure2_extval_postop_v4.R`
(`(p2a | p2b) / (p2c | p2d_prob)` with tags A-D), with panel code from
`generate_manuscript_figures.R` (ROC `p2a`, calibration `ps3`).

Panels: A ROC curves of three models in the development holdout, AUC with DeLong 95% CI in the
legend; B calibration of the main model with the prediction strip; C ROC of the point score in
each cohort (external validation); D calibration by cohort. The paper's density panels are replaced
by the calibration panels. Uses the JNS-only panels `figlib.styles.jns.roc` / `.calibration`
(R `fl_roc_jns` / `fl_calibration_jns`), which are not yet in the shared contract.

Data: three synthetic cohorts simulated in the script with seed 42 (R and Python draw different
numbers). No values from the paper.

    .venv/bin/python figlib/exemplars/jns__ascend_prediction/figure.py   # -> figure_py.pdf / .png
    Rscript figlib/exemplars/jns__ascend_prediction/figure.R             # -> figure_r.pdf / .png
