"""One worked call per panel on the demo data; used by the tests, the gallery and the README.

    from figlib.examples import draw
    ax = draw("km", journal="jama")
"""
from __future__ import annotations

import yaml

from . import panels
from .demo import demo_dir, demo_matrix, load_demo
from .layout import figure


def _load():
    """Read demo_data/examples.yaml (shared with R). kw = the contract arguments; lists become
    tuples, as the Python API takes them."""
    spec = yaml.safe_load((demo_dir() / "examples.yaml").read_text())
    tup = lambda d: {k: tuple(v) if isinstance(v, list) else v for k, v in (d or {}).items()}
    return {p: dict(data=e["data"], layout=e["layout"], height=e["height"], kw=tup(e.get("args")),
                    extra=e.get("extra") or {},
                    journal_kw={j: tup(a) for j, a in (e.get("journal_args") or {}).items()})
            for p, e in spec.items()}


# panel -> demo dataset, contract arguments, figure layout and height (mm)
EXAMPLES = _load()


def data_for(panel):
    name = EXAMPLES[panel]["data"]
    return demo_matrix() if name == "heatmap" else load_demo(name)


def draw(panel, journal=None, ax=None):
    """Draw one example panel (on a new figure of the example's size if no `ax`)."""
    ex = EXAMPLES[panel]
    if ax is None:
        _, ax = figure(layout=ex["layout"], height_mm=ex["height"], nrows=1, ncols=1,
                       journal=journal)
    kw = {**ex["kw"], **{k: load_demo(v) for k, v in ex["extra"].items()}, **ex["journal_kw"].get((journal or "").lower(), {})}
    return getattr(panels, panel)(data_for(panel), journal=journal, ax=ax, **kw)


def _val(v, r):
    if isinstance(v, tuple):
        inner = ", ".join(_val(x, r) for x in v)
        return f"c({inner})" if r else f"({inner})"
    if v is None:
        return "NULL" if r else "None"
    if isinstance(v, bool):
        return ("TRUE" if v else "FALSE") if r else repr(v)
    return f'"{v}"' if isinstance(v, str) else repr(v)


def call_string(panel, lang="python"):
    """The one-line call shown in the gallery, e.g. panels.km(survival, time="time", ...)."""
    ex = EXAMPLES[panel]
    r = lang.lower() == "r"
    data = "mat" if ex["data"] == "heatmap" else ex["data"]
    if r and panel == "consort":
        data = "fl_consort_steps(consort)"
    args = [data] + [f"{k} = {_val(v, r)}" if r else f"{k}={_val(v, r)}"
                     for k, v in ex["kw"].items()]
    args[1:1] = [f"{k} = {v}" if r else f"{k}={v}" for k, v in ex["extra"].items()]
    fn = f"fl_{panel}" if r else f"panels.{panel}"
    return f"{fn}({', '.join(args)})"
