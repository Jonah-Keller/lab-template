"""NEJM journal versions of the figlib panels, drawn by the lab's nejm_plots kit (vendored in _kit/).

Ported from ~/KundishoraLab/figure-templates/nejm_plots (whole kit, vendored) with the layout choices of
the genotype-phenotype NEJM composers and the Catheter-to-vessel NEJM figures, 2026-12-03.
figlib.panels.km(..., journal="nejm") lands here. For a whole NEJM figure use the kit's Composite:

    from figlib.styles.nejm import Composite, panel, theme
    fig = Composite(width="nejm", theme=theme())
    fig.row([panel("km", surv), panel("violin", cont, x="group", y="y")], height=1.05)
"""
from ._kit.assembly import Composite, Theme
from ._panels import (boxdot, consort, estimates, forest, grotta, km, panel, scatter_fit, trajectory,
                      violin, volcano)
from ._theme import COLORS, MRS_COLORS, THEME, theme

_KIT = "~/KundishoraLab/figure-templates/nejm_plots"
_GP = "~/KundishoraLab/brain-avm/genotype-phenotype/analysis/geno_pheno/composers"
_CV = "~/NeuroVERT/Catheter_to_Vessel_Ratio/analysis_v3/figures_nejm/make_figures.py"

SOURCES = {
    "km": f"{_KIT}/panels.py (km_panel; km.plot_km, add_at_risk_table, add_km_pvalue) + {_GP}/fig1_nejm.py (_arms, panel_d, panel_f)",
    "forest": f"{_KIT}/panels.py (forest_panel; forest.plot_forest) + {_GP}/fig2_nejm.py (panel_forest)",
    "grotta": f"{_KIT}/grotta.py (plot_grotta, mrs_legend; panels.grotta_panel) + {_CV} (figure_s4_grotta)",
    "violin": f"{_KIT}/panels.py (groups_panel kind='violin'; groups.plot_groups) + {_GP}/fig1_nejm.py (panel_c)",
    "boxdot": f"{_KIT}/groups.py (plot_groups kind='box') + {_CV} (sizing_groups)",
    "scatter_fit": f"{_KIT}/scatter.py (plot_correlation) + {_CV} (od_vs_vessel)",
    "estimates": f"{_KIT}/estimates.py (plot_point_range, dot_legend; panels.point_range_panel)",
    "trajectory": f"{_KIT}/estimates.py (plot_trajectory, band_legend)",
    "volcano": f"{_KIT}/panels.py (volcano_panel; scatter.plot_volcano)",
    "consort": f"{_KIT}/consort.py (Consort, Exit; panels.consort_panel)",
}

__all__ = ["km", "forest", "grotta", "violin", "boxdot", "scatter_fit", "estimates", "trajectory",
           "volcano", "consort", "panel", "theme", "Composite", "Theme", "COLORS", "MRS_COLORS",
           "THEME", "SOURCES"]
