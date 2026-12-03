"""Every panel in docs/FIGURE_API.md section 3. Each returns the Axes it drew on.

    from figlib import panels
    panels.km(df, time="time", event="event", group="group")
"""
from .causal import love, ps_mirror, spline
from .clinical import bar_ci, dumbbell, estimates
from .forest import forest
from .groups import boxdot, scatter_fit, violin
from .km import km, kaplan_meier, logrank_test
from .omics import heatmap, volcano
from .outcomes import consort, grotta, steps_from_frame, trajectory

PANELS = ("forest", "km", "violin", "boxdot", "scatter_fit", "bar_ci", "estimates", "dumbbell",
          "volcano", "heatmap", "love", "ps_mirror", "spline", "trajectory", "grotta", "consort")

__all__ = list(PANELS) + ["kaplan_meier", "logrank_test", "steps_from_frame", "PANELS"]
