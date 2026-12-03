"""JAMA versions of figlib panels, ported from the lab's JAMA Network papers (2026-12-03).

Each function has the shared panel's signature (docs/FIGURE_API.md section 3) plus a few optional
JAMA-only arguments; the palette and sizes are constants in _theme.py (HOUSE, SIZES).
"""
from ._balance import love, ps_mirror
from ._consort import consort
from ._fits import scatter_fit, spline
from ._forest import estimates, forest
from ._km import km
from ._theme import HOUSE, SIZES

_PY = "~/NeuroVERT/glp1-sah-v10/analysis/jama/jama_templates.py"
SOURCES = {
    "km": f"{_PY} (km_panel); layout from ~/NeuroVERT/glp1-sah-v10/analysis/producers/"
          "01_figures_jama.py (km_figure)",
    "forest": f"{_PY} (forest_plot); limits and columns from ~/NeuroVERT/glp1-sah-v10/analysis/"
              "producers/01_figures_jama.py (forest_figure)",
    "consort": f"{_PY} (consort_panel, _draw_box)",
    "love": f"{_PY} (love_panel)",
    "ps_mirror": f"{_PY} (density_panel; an overlay, not a mirror)",
    "scatter_fit": "~/ELab/CTE-BU/analysis/letter_figure.py (panel_a, panel_b, line_band)",
    "spline": "~/ELab/NfL_Ophthalmic_UKB/analysis/ukb/13_nfl_ophthalmic_outcomes/"
              "01_nfl_ophthalmic.Rmd (rcs_plots chunk; ported from R)",
    "estimates": "~/NeuroVERT/trinetx-cohort-template/analysis/helpers/figure_helpers.R "
                 "(jama_grouped_forest; ported from R)",
}

__all__ = ["km", "forest", "estimates", "consort", "love", "ps_mirror", "scatter_fit", "spline",
           "SOURCES", "HOUSE", "SIZES"]
