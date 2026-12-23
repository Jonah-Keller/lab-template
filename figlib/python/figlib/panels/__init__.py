"""Every panel in docs/FIGURE_API.md section 3. Each returns the Axes it drew on.

    from figlib import panels
    panels.km(df, time="time", event="event", group="group")
"""
from .causal import love, ps_mirror, spline
from .cells import dotplot, embedding, spatial_map
from .clinical import bar_ci, dumbbell, estimates
from .forest import forest
from .groups import boxdot, scatter_fit, violin
from .km import km, kaplan_meier, logrank_test
from .links import network, sankey, upset
from .omics import heatmap, volcano
from .outcomes import consort, grotta, steps_from_frame, trajectory
from .prediction import calibration, roc
from .ranked import lollipop, manhattan

PANELS = ("forest", "km", "violin", "boxdot", "scatter_fit", "bar_ci", "estimates", "dumbbell",
          "volcano", "heatmap", "love", "ps_mirror", "spline", "trajectory", "grotta", "consort",
          "roc", "calibration", "dotplot", "embedding", "spatial_map", "lollipop", "network", "upset",
          "sankey", "manhattan")


# ---- per-journal dispatch: figlib/styles/<journal>/ may replace a panel with the version from a real paper
import functools as _ft

from .. import _profile
from .. import styles as _styles

shared = {}   # the shared layouts, by panel name


def _dispatching(name, generic):
    @_ft.wraps(generic)
    def wrapper(*args, journal=None, **kwargs):
        key = (_profile.resolve(journal).get("name") or "").lower()
        f = _styles.impl(name, key) if key else None
        return (f or generic)(*args, journal=journal, **kwargs)
    wrapper.shared = generic
    return wrapper


for _n in PANELS:
    shared[_n] = globals()[_n]
    globals()[_n] = _dispatching(_n, shared[_n])


def style_source(panel=None, journal=None):
    """Rows of (panel, journal, implementation 'journal'|'shared', source) for the gallery and docs."""
    rows = []
    for j in ([journal] if journal else _styles.JOURNALS):
        for p in ([panel] if panel else PANELS):
            f = _styles.impl(p, j)
            rows.append((p, j, "journal" if f else "shared", _styles.source(p, j)))
    return rows


__all__ = list(PANELS) + ["kaplan_meier", "logrank_test", "steps_from_frame", "PANELS", "shared", "style_source"]
