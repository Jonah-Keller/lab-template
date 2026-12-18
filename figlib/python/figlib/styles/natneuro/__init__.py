"""Nature Neuroscience panels: the Nature-family versions in styles/nature, unchanged.

Nature Neuroscience uses the Nature house figure rules (7 pt Arial, bold lower-case tags, 89/183 mm
columns), so each panel uses the nature version and reports the same source. The journal adds the
whole-page single-cell and spatial atlas figures of figlib.cortexkit (Python only; FIGURE_API.md
section 7).
"""
from .. import nature as _nature
from ..nature import (bar_ci, boxdot, consort, dumbbell, forest, grotta, heatmap, km, love,
                      scatter_fit, trajectory, violin, volcano)

SOURCES = {k: f"{v} (as nature)" for k, v in _nature.SOURCES.items()}

__all__ = list(SOURCES) + ["SOURCES"]
