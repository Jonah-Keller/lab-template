"""JAMA journal versions (figlib/styles/jama): each renders from demo data, is the one dispatched,
keeps the shared signature, and shows the paper's layout rather than the shared one."""
import inspect

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pytest  # noqa: E402
from matplotlib.colors import to_hex  # noqa: E402
from matplotlib.patches import Ellipse, Rectangle  # noqa: E402

from figlib import panels  # noqa: E402
from figlib.demo import load_demo  # noqa: E402
from figlib.examples import draw  # noqa: E402
from figlib.styles import jama  # noqa: E402

PORTED = sorted(jama.SOURCES)
H = jama.HOUSE


@pytest.fixture(autouse=True)
def _close():
    yield
    plt.close("all")


def _render(ax):
    ax.figure.canvas.draw()
    return ax


def test_ported_panels_are_dispatched():
    rows = {p: (impl, src) for p, j, impl, src in panels.style_source(journal="jama")}
    for p in PORTED:
        assert rows[p][0] == "journal", p
        assert rows[p][1].startswith("~/"), p
    assert set(PORTED) >= {"km", "forest", "consort", "love", "ps_mirror", "scatter_fit", "spline"}


@pytest.mark.parametrize("panel", PORTED)
def test_same_signature_as_shared(panel):
    shared = inspect.signature(panels.shared[panel]).parameters
    mine = inspect.signature(getattr(jama, panel)).parameters
    for name, par in shared.items():
        assert name in mine, f"{panel}: missing {name}"
        assert mine[name].default == par.default, f"{panel}: default of {name}"


@pytest.mark.parametrize("panel", PORTED)
def test_renders_from_demo_data(panel):
    ax = _render(draw(panel, journal="jama"))
    assert ax.figure.get_size_inches()[0] > 0


def test_km_boxed_legend_and_plain_risk_table():
    ax = _render(draw("km", journal="jama"))
    leg = ax.get_legend()
    assert leg.get_frame_on() and leg.get_bbox_to_anchor().y0 > ax.bbox.y1 - 1   # above the plot
    shared_leg = _render(panels.shared["km"](load_demo("survival"))).get_legend()
    assert not shared_leg.get_frame_on()
    fits = ax._figlib_fits
    at = [t for t in ax.get_xticks()]
    table = [t for t in ax.texts if t.get_text() not in ("",)]
    assert len(table) == 1 + len(fits) * (1 + len(at))          # title + names + counts
    names = [t for t in table if t.get_text() in [f.label for f in fits]]
    assert all(to_hex(t.get_color()) == "#000000" for t in names)  # arm names not coloured
    assert ax.get_ylim()[1] == 100                               # percent scale


def test_km_cumulative_incidence_options():
    d = load_demo("survival")
    ax = _render(panels.km(d, journal="jama", cumulative_incidence=True, show_p=True,
                           cumulative_events=True, inset=True))
    assert ax.get_ylabel() == "Cumulative incidence, %"
    assert any(t.get_text().startswith("Log-rank P") for t in ax.texts)
    assert any(t.get_text() == "Cumulative events" for t in ax.texts)
    assert len(ax.child_axes) == 1                               # the zoom inset


def test_forest_table_rules_and_squares():
    ax = _render(draw("forest", journal="jama"))
    outer = ax.figure.axes[0]
    texts = {t.get_text() for t in outer.texts}
    assert {"Subgroup", "No.", "HR (95% CI)"} <= texts
    squares = [ln for ln in ax.lines if ln.get_marker() == "s"]
    assert len(squares) == 7 and all(to_hex(s.get_color()) == H["slate"].lower() for s in squares)
    assert not any(isinstance(p, Rectangle) for p in outer.patches)   # no striping (shared has it)
    dotted = [ln for ln in ax.lines if ln.get_linestyle() not in ("-", "None")]
    assert len(dotted) == 1 and not dotted[0].get_clip_on()            # null line into the header
    assert any(t.get_fontweight() == "bold" and t.get_text() == "Favours treatment" for t in ax.texts)


def test_forest_hollow_and_no_text_cols():
    g = load_demo("subgroups").assign(h=lambda d: d.index % 2 == 1)
    ax = _render(panels.forest(g, group="group", hollow="h", journal="jama"))
    open_sq = [ln for ln in ax.lines if ln.get_marker() == "s" and ln.get_markerfacecolor() in ("white", (1, 1, 1, 1))]
    assert len(open_sq) == int(g.h.sum())
    ax2 = _render(panels.forest(g, text_cols=False, favours=None, journal="jama"))
    assert len(ax2.get_yticklabels()) == len(g)


def test_consort_boxes_and_arms():
    ax = _render(draw("consort", journal="jama"))
    boxes = [p for p in ax.patches if isinstance(p, Rectangle)]
    steps = panels.steps_from_frame(load_demo("consort"))
    n_ex = sum(1 for s in steps[:-1] if s["excluded"])
    assert len(boxes) == len(steps) + n_ex
    assert all(to_hex(b.get_facecolor()) == H["box_fill"].lower() for b in boxes)
    arms = [dict(label="Exposed", n=200, excluded=[dict(reason="Lost", n=5)],
                 analyzed=dict(label="Analyzed", n=195)),
            dict(label="Comparator", n=200, excluded=[dict(reason="Lost", n=4)],
                 analyzed=dict(label="Analyzed", n=196))]
    ax2 = _render(panels.consort(load_demo("consort"), journal="jama", arms=arms))
    assert sum(isinstance(p, Ellipse) for p in ax2.patches) == 1


def test_love_no_legend_and_gold_threshold():
    ax = _render(draw("love", journal="jama"))
    assert ax.get_legend() is None
    assert _render(panels.shared["love"](load_demo("balance"))).get_legend() is not None
    assert any(to_hex(ln.get_color()) == H["threshold"].lower() for ln in ax.lines)
    labs = [t.get_text() for t in ax.get_yticklabels()]
    b = load_demo("balance").assign(a=lambda d: d.smd_before.abs()).sort_values("a")
    assert labs == list(b.covariate)


def test_ps_overlay_not_mirror():
    ax = _render(draw("ps_mirror", journal="jama"))
    assert ax.get_ylabel() == "Patients, %" and ax.get_ylim()[0] == 0   # no negative half
    assert len(ax.patches) == 0 and len(ax.collections) == 2            # filled steps, not bars
    p = load_demo("propensity").assign(m=lambda d: np.arange(len(d)) % 3 > 0)
    ax2 = _render(panels.ps_mirror(p, matched="m", journal="jama"))
    assert len(ax2.lines) == 2                                          # dashed before outlines


def test_scatter_pooled_fit_and_top_legend():
    ax = _render(draw("scatter_fit", journal="jama"))
    fit = [ln for ln in ax.lines]
    assert len(fit) == 1 and to_hex(fit[0].get_color()) == H["fit"].lower()
    assert ax.get_legend().get_bbox_to_anchor().y0 >= ax.bbox.y1 - 1
    c = load_demo("continuous")
    ax2 = _render(panels.scatter_fit(c, "x", "y", group="group", per_group=True, journal="jama"))
    assert len(ax2.lines) == c.group.nunique() and not ax2.collections[0].get_offsets().size == len(c)


def test_spline_rug_and_null():
    sp = load_demo("spline")
    ax = _render(panels.spline(sp, hist=np.linspace(10, 90, 50), journal="jama"))
    assert to_hex(ax.lines[0].get_color()) == H["spline"].lower()
    assert any(ln.get_linestyle() == "--" for ln in ax.lines)
    rug = ax.collections[-1]
    assert rug.get_offsets().shape[0] == 50 and rug.get_alpha() < 0.1


def test_estimates_grouped():
    g = load_demo("subgroups").assign(cmp=lambda d: np.where(d.index % 2, "A vs B", "A vs C"))
    ax = _render(panels.estimates(g, group="cmp", log=True, journal="jama"))
    sq = [ln for ln in ax.lines if ln.get_marker() == "s"]
    assert len(sq) == 2 and ax.get_xscale() == "log"
    assert ax.get_legend().get_bbox_to_anchor().y0 >= ax.bbox.y1 - 1
