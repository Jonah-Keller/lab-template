"""figlib: one-line publication figures in the style of NEJM, JAMA, JNS and Nature.

    import figlib
    from figlib import panels
    figlib.use_journal("nejm")
    fig, ax = figlib.figure("single", height_mm=80, ncols=1)
    panels.km(df, time="time", event="event", group="group", ax=ax)
    figlib.save(fig, "results/04_figures/fig2_km")

Contract: docs/FIGURE_API.md (the R package implements the same names as fl_*).
"""
from . import panels
from ._profile import journal, journals, journals_path, use_journal
from .fmt import fmt_est_ci, fmt_n_pct, fmt_p
from .layout import figure, save, tag_panels

__all__ = ["use_journal", "journal", "journals", "journals_path", "figure", "tag_panels", "save",
           "fmt_p", "fmt_est_ci", "fmt_n_pct", "panels"]
__version__ = "0.1.0"
