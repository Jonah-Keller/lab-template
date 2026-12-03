"""JNS (Journal of Neurosurgery) panels, ported from the lab's neurosurgery-journal figure code.

There is no single JNS house style across the lab's papers. The MMD project's plot set
(~/NeuroVERT/MMD/code/plots/, with the theme and PALETTE of its config/*_style.R) is used as the
house look; the ASCEND JNS paper (~/NeuroVERT/causal_ml) supplies ROC and calibration, and the
neurointerventional cost paper (~/NeuroVERT/MT_Cost_M1, theme_inr) the violin and bar panels.
Each module header says what was ported and what changed.

roc and calibration are new panels, not yet in docs/FIGURE_API.md: call them from here
(figlib.styles.jns.roc / .calibration) until they are promoted to figlib.panels.
"""
from ._causal import forest, love, ps_mirror, spline
from ._groups import bar_ci, boxdot, heatmap, scatter_fit, violin
from ._km import km
from ._prediction import auc_delong, calibration, roc, roc_curve
from ._theme import PALETTE, ROC_PALETTE

_MMD = "~/NeuroVERT/MMD/code/plots"
_INR = "~/NeuroVERT/MT_Cost_M1/revision_INR_R1/R/05_figures.R"
_ASCEND = "~/NeuroVERT/causal_ml/scripts/generate_manuscript_figures.R"

SOURCES = {
    "forest": f"{_MMD}/plot_forest.R (plot_forest)",
    "love": f"{_MMD}/plot_love.R (plot_love)",
    "ps_mirror": f"{_MMD}/plot_ps_mirror.R (plot_ps_mirror)",
    "spline": f"{_MMD}/plot_rcs_spline.R (plot_rcs_spline, drawing part)",
    "scatter_fit": f"{_MMD}/plot_regression.R (plot_regression)",
    "boxdot": f"{_MMD}/plot_boxplot.R (plot_boxplot)",
    "heatmap": f"{_MMD}/plot_heatmap.R (plot_correlation_heatmap)",
    "km": f"{_MMD}/plot_km.R (plot_km)",
    "violin": f"{_INR} (violin)",
    "bar_ci": f"{_INR} (bar_plot) + {_ASCEND} (p1e)",
    "roc": f"{_ASCEND} (p2a) + ~/NeuroVERT/causal_ml/scripts/make_figure2_extval_postop_v4.R (p2a)",
    "calibration": f"{_ASCEND} (ps3) + ~/NeuroVERT/Frality_Score/analysis/helpers/visualization.R "
                   "(plot_calibration)",
}

__all__ = ["forest", "love", "ps_mirror", "spline", "scatter_fit", "boxdot", "violin", "heatmap",
           "bar_ci", "km", "roc", "calibration", "roc_curve", "auc_delong", "PALETTE", "ROC_PALETTE",
           "SOURCES"]
