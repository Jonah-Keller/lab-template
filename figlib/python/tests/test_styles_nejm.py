"""NEJM journal versions: each renders from demo data through the vendored nejm_plots kit and keeps
one structural feature of the kit's design that the shared layout lacks (docs/PORTING.md rule 7)."""
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pytest  # noqa: E402
from matplotlib.legend import Legend  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

import figlib  # noqa: E402
from figlib import panels  # noqa: E402
from figlib.demo import load_demo  # noqa: E402
from figlib.examples import EXAMPLES, draw  # noqa: E402
from figlib.styles import nejm  # noqa: E402
from figlib.styles.nejm import _kit  # noqa: E402

PORTED = ("km", "forest", "grotta", "violin", "boxdot", "scatter_fit", "estimates", "trajectory",
          "volcano", "consort")


def _texts(ax):
    return [t.get_text() for t in ax.texts]


@pytest.fixture(autouse=True)
def _close():
    yield
    plt.close("all")


@pytest.mark.parametrize("panel", PORTED)
def test_journal_version_used_and_renders(panel):
    rows = {(p, j): impl for p, j, impl, _ in panels.style_source(panel, "nejm")}
    assert rows[(panel, "nejm")] == "journal"
    assert "nejm_plots" in nejm.SOURCES[panel]
    ax = draw(panel, journal="nejm")
    ax.figure.canvas.draw()
    assert ax.figure.get_size_inches()[0] > 0


@pytest.mark.parametrize("panel", PORTED)
def test_minimal_call(panel):
    """Rule 1: works with only data= and journal= (column names as in the demo data)."""
    data = load_demo(EXAMPLES[panel]["data"])
    kw = {k: v for k, v in EXAMPLES[panel]["kw"].items()
          if k in ("x", "y", "label", "effect", "p", "covariate")}
    if panel == "violin":
        kw = dict(x="group", y="y")
    if panel == "boxdot":
        kw = dict(x="group", y="y")
    ax = getattr(panels, panel)(data=data, journal="nejm", **kw)
    ax.figure.canvas.draw()


def test_constants_match_kit():
    assert nejm.COLORS == _kit.COLORS
    assert nejm.MRS_COLORS == _kit.MRS_COLORS
    t = nejm.theme()
    assert (t.font_size, t.small_size, t.panel_label_case, t.frames) == (8, 7.5, "upper", True)


def test_km_risk_table_layout():
    surv = load_demo("survival")
    ax = panels.km(surv, journal="nejm", at=[0, 12, 24, 36])
    tx = _texts(ax)
    assert "No. at Risk" in tx                            # the kit's bold table title
    n_groups = surv["group"].nunique()
    numbers = [t for t in tx if t.isdigit()]
    assert len(numbers) == 4 * n_groups                   # one count per arm per time point
    leg = ax.get_legend()
    assert leg is not None and leg._loc == 1              # key top right (fig1 panels D/F)
    assert ax.get_ylim() == (0, 100)                      # percent scale


def test_km_options():
    surv = load_demo("survival")
    ax = panels.km(surv, journal="nejm", show_p=True, medians=True, cumulative_events=True)
    tx = _texts(ax)
    assert any(t.startswith("P") for t in tx)
    assert any("(" in t for t in tx)                      # "n (events)"
    ax2 = panels.km(surv, journal="nejm", risk_table=False, cumulative_incidence=True, ci=False)
    assert "No. at Risk" not in _texts(ax2)


def test_forest_stripes_and_arrows():
    sg = load_demo("subgroups")
    ax = draw("forest", journal="nejm")
    stripes = [p for p in ax.patches if isinstance(p, Rectangle) and p.get_facecolor()[:3] != (1, 1, 1)]
    n_rows = len(nejm._panels._forest_rows(sg, "label", "estimate", "lower", "upper", None, "group"))
    assert len(stripes) == (n_rows + 1) // 2              # every other row shaded
    assert any("Better" in t or "Favours" in t or "better" in t for t in _texts(ax))
    assert any("Hazard Ratio (95% CI)" == t for t in _texts(ax))
    arrows = [c for c in ax.texts if getattr(c, "arrow_patch", None) is not None]
    assert len(arrows) == 2


def test_forest_linear_no_text():
    sg = load_demo("subgroups")
    ax = panels.forest(sg, journal="nejm", text_cols=False, log=False, ref=0, favours=None)
    assert not any("95% CI" in t for t in _texts(ax))


def test_grotta_connectors_and_stepped_legend():
    ord_ = load_demo("ordinal")
    ax = draw("grotta", journal="nejm")
    dashed = [ln for ln in ax.lines if ln.get_linestyle() in ("--", "-.") or ln.get_dashes()[1]]
    k = ord_["category"].nunique()
    g = ord_["group"].nunique()
    assert len(dashed) == (g - 1) * k                     # K-1 boundaries + the right edge
    leg = ax.get_legend()
    assert isinstance(leg, Legend) and leg._ncols == k    # one-row stepped legend


def test_violin_n_labels_and_points():
    ax = draw("violin", journal="nejm")
    labels = [t.get_text() for t in ax.get_xticklabels()]
    assert all("(n=" in lab for lab in labels)
    assert len(ax.collections) >= 2 * len(labels)         # violin body + sina points per group


def test_boxdot_kit_boxes():
    ax = draw("boxdot", journal="nejm")
    assert len(ax.patches) == load_demo("continuous")["group"].nunique()   # one PathPatch box per group


def test_scatter_direct_labels():
    cont = load_demo("continuous")
    ax = draw("scatter_fit", journal="nejm")
    assert ax.get_legend() is None
    assert set(_texts(ax)) == set(map(str, cont["group"].unique()))
    ax2 = panels.scatter_fit(cont, "x", "y", method="loess", ci=False, journal="nejm")
    assert len(ax2.lines) == 1


def test_estimates_vertical_point_range():
    ax = draw("estimates", journal="nejm")
    assert len(ax.get_xticklabels()) == load_demo("subgroups")["label"].nunique()
    assert ax.get_xaxis().get_ticks_position() in ("bottom", "default")


def test_trajectory_band_legend():
    ax = draw("trajectory", journal="nejm")
    assert ax.get_legend() is not None
    assert len(ax.collections) == load_demo("trajectory")["group"].nunique()   # one band per group


def test_volcano_kit_labels():
    ax = draw("volcano", journal="nejm")
    assert "Fold Change" in ax.get_xlabel()
    assert 0 < len(ax.texts) <= EXAMPLES["volcano"]["kw"].get("n_label", 10) + 1


def test_consort_boxes():
    ax = draw("consort", journal="nejm")
    assert not ax.axison
    assert any(t.startswith("1,240") for t in _texts(ax))


def test_composite_from_figlib_panels():
    surv, cont = load_demo("survival"), load_demo("continuous")
    fig = nejm.Composite(width="nejm", theme=nejm.theme())
    fig.row([nejm.panel("km", surv, title="Survival"), nejm.panel("violin", cont, x="group", y="y")],
            height=1.05)
    f = fig.render()
    assert f.get_size_inches()[0] == pytest.approx(7.1)
    assert {"A", "B"} <= {t.get_text() for t in f.texts}


def test_in_shared_grid():
    """A NEJM panel inside a constrained figlib grid keeps the grid (no repositioning)."""
    figlib.use_journal("nejm")
    fig, axes = figlib.figure("double", height_mm=120, nrows=2, ncols=2)
    for ax, p in zip(axes, ("km", "volcano", "violin", "boxdot")):
        draw(p, ax=ax)
    fig.canvas.draw()
    assert len(figlib.tag_panels(fig, axes)) == 4
    assert np.all([a.get_position().width > 0 for a in axes])


@pytest.mark.parametrize("name", ["nejm__genopheno_fig1", "nejm__genopheno_fig2", "nejm__catheter_vessel"])
def test_exemplars_run(name, monkeypatch):
    import runpy
    from pathlib import Path
    seen = []
    monkeypatch.setattr(figlib, "save", lambda fig, *a, **k: seen.append(fig.get_size_inches()[0]))
    path = Path(__file__).resolve().parents[2] / "exemplars" / name / "figure.py"
    runpy.run_path(str(path), run_name="__main__")
    assert seen and seen[0] == pytest.approx(7.1)
