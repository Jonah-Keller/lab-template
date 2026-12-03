"""Nature / Nature Medicine panels, ported from the lab's Nature-family papers (2026-12-03).

Clinical panels follow the Nature Medicine look of gbm-testosterone; omics and general panels follow
the Nature-family look of gotham (avm-spatial-tx), UKB_Optho and the BioMe library. One profile:
7 pt Arial body, 6 pt ticks, bold lower-case 8 pt tags (from journals.yaml), no gridlines except
where the source paper drew them. Constants live in _theme.py.
"""
from ._clinical import consort, forest, km, love, violin
from ._omics import bar_ci, boxdot, dumbbell, grotta, heatmap, scatter_fit, trajectory, volcano

_GBM = "~/NeuroVERT/gbm-testosterone/analysis/figures"
_GOT = "~/KundishoraLab/brain-avm/gotham/scripts/07_manuscript_figures/_helpers/_nam.py"
_BIOME = "~/ELab/Faeron/vendor/biome-lib/panels.R"
_UKB = "~/ELab/UKB_Optho/analysis/manuscript/figure_helpers.R"

SOURCES = {
    "km": f"{_GBM}/helpers/km_panel.R (km_panel_draw, km_risk_strip)",
    "forest": f"{_GBM}/helpers/forest_panel.R (forest_panel)",
    "love": f"{_GBM}/fig1/05_efigures.R (love_panel)",
    "consort": f"{_GBM}/fig1/08_efig1_consort.R (box registry + arrows)",
    "violin": f"{_GBM}/helpers/fig2_style.R (fig2_raincloud_layers, theme_fig2_nm)",
    "volcano": f"{_GOT} (volcano) + ~/KundishoraLab/brain-avm/avm-spatial-tx/scripts/utils/style/_scrna.py (volcano)",
    "heatmap": f"{_BIOME} (panel_heatmap)",
    "trajectory": f"{_BIOME} (panel_trajectory)",
    "dumbbell": f"{_BIOME} (panel_dumbbell)",
    "scatter_fit": f"{_BIOME} (panel_scatter_fit)",
    "boxdot": f"{_GOT} (boxplot, strip)",
    "bar_ci": f"{_UKB} (build_auc_bar_with_ci)",
    "grotta": f"{_GOT} (stacked_bar) + ~/KundishoraLab/brain-avm/avm-spatial-tx/scripts/utils/style/_stacked_bar.py",
}

__all__ = list(SOURCES) + ["SOURCES"]
