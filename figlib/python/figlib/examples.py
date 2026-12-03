"""One worked call per panel on the demo data; used by the tests, the gallery and the README.

    from figlib.examples import draw
    ax = draw("km", journal="jama")
"""
from __future__ import annotations

from . import panels
from .demo import demo_matrix, load_demo
from .layout import figure

# panel -> demo dataset, contract arguments, figure layout and height (mm)
EXAMPLES = {
    "forest": dict(data="subgroups", layout="double", height=62,
                   kw=dict(label="label", estimate="estimate", lower="lower", upper="upper",
                           n="n", group="group", favours=("Treatment better", "Control better"))),
    "km": dict(data="survival", layout="single", height=80,
               kw=dict(time="time", event="event", group="group")),
    "violin": dict(data="continuous", layout="single", height=65,
                   kw=dict(x="group", y="y", paired_id="id")),
    "boxdot": dict(data="continuous", layout="single", height=65, kw=dict(x="group", y="y")),
    "scatter_fit": dict(data="continuous", layout="single", height=65,
                        kw=dict(x="x", y="y", group="group")),
    "bar_ci": dict(data="trajectory", layout="single", height=65,
                   kw=dict(x="time", estimate="estimate", lower="lower", upper="upper",
                           group="group")),
    "estimates": dict(data="subgroups", layout="single", height=65,
                      kw=dict(label="label", estimate="estimate", lower="lower", upper="upper")),
    "dumbbell": dict(data="balance", layout="single", height=65,
                     kw=dict(label="covariate", value_a="smd_before", value_b="smd_after")),
    "volcano": dict(data="diffexp", layout="single", height=70,
                    kw=dict(effect="effect", p="p", label="feature")),
    "heatmap": dict(data="matrix", layout="single", height=85, kw=dict()),
    "love": dict(data="balance", layout="single", height=60,
                 kw=dict(covariate="covariate", smd_before="smd_before", smd_after="smd_after")),
    "ps_mirror": dict(data="propensity", layout="single", height=60,
                      kw=dict(ps="ps", treatment="treatment")),
    "spline": dict(data="spline", layout="single", height=60,
                   kw=dict(x="x", estimate="estimate", lower="lower", upper="upper")),
    "trajectory": dict(data="trajectory", layout="single", height=65,
                       kw=dict(time="time", estimate="estimate", lower="lower", upper="upper",
                               group="group")),
    "grotta": dict(data="ordinal", layout="double", height=45,
                   kw=dict(group="group", category="category", proportion="proportion")),
    "consort": dict(data="consort", layout="single", height=90, kw=dict()),
    "roc": dict(data="prediction", layout="single", height=75, kw=dict(score=["score", "score_simple"])),
    "calibration": dict(data="prediction", layout="single", height=80, kw=dict()),
}


def data_for(panel):
    name = EXAMPLES[panel]["data"]
    return demo_matrix() if name == "matrix" else load_demo(name)


def draw(panel, journal=None, ax=None):
    """Draw one example panel (on a new figure of the example's size if no `ax`)."""
    ex = EXAMPLES[panel]
    if ax is None:
        _, ax = figure(layout=ex["layout"], height_mm=ex["height"], nrows=1, ncols=1,
                       journal=journal)
    return getattr(panels, panel)(data_for(panel), journal=journal, ax=ax, **ex["kw"])


def _val(v, r):
    if isinstance(v, tuple):
        inner = ", ".join(_val(x, r) for x in v)
        return f"c({inner})" if r else f"({inner})"
    return f'"{v}"' if isinstance(v, str) else repr(v)


def call_string(panel, lang="python"):
    """The one-line call shown in the gallery, e.g. panels.km(survival, time="time", ...)."""
    ex = EXAMPLES[panel]
    r = lang.lower() == "r"
    data = "mat" if ex["data"] == "matrix" else ex["data"]
    args = [data] + [f"{k} = {_val(v, r)}" if r else f"{k}={_val(v, r)}"
                     for k, v in ex["kw"].items()]
    fn = f"fl_{panel}" if r else f"panels.{panel}"
    return f"{fn}({', '.join(args)})"
