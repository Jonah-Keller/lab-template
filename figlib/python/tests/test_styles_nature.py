"""Nature journal versions: each renders from the demo data, is the journal implementation, and carries
one structural feature of its source paper that the shared layout does not have."""
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pytest  # noqa: E402
from matplotlib.collections import QuadMesh  # noqa: E402

from figlib import panels  # noqa: E402
from figlib.demo import load_demo  # noqa: E402
from figlib.examples import draw  # noqa: E402
from figlib.styles import nature  # noqa: E402

PORTED = ("km", "forest", "love", "consort", "violin", "volcano", "heatmap", "trajectory", "dumbbell",
          "scatter_fit", "boxdot", "bar_ci", "grotta")


def _gids(ax):
    return [a.get_gid() for a in ax.get_children()]


def _draw(panel):
    ax = draw(panel, journal="nature")
    ax.figure.canvas.draw()
    return ax


@pytest.fixture(autouse=True)
def _close():
    yield
    plt.close("all")


@pytest.mark.parametrize("panel", PORTED)
def test_nature_version_used(panel):
    (row,) = panels.style_source(panel, "nature")
    assert row[2] == "journal"
    assert row[3] == nature.SOURCES[panel] and row[3].startswith("~/")
    _draw(panel)


def test_km_number_at_risk_strip_keyed_by_lines():
    ax = _draw("km")
    keys = [c for c in ax.get_children() if c.get_gid() == "nature_risk_key"]
    assert len(keys) == len(ax._figlib_fits) == 2
    assert any(t.get_text() == "Number at risk" for t in ax.texts)
    # no censor ticks in this design (the shared KM draws them)
    assert not any(ln.get_marker() == "|" for ln in ax.lines)


def test_forest_summary_diamond_and_no_text_columns():
    ax = _draw("forest")
    assert _gids(ax).count("nature_forest_summary") == 1
    assert not any("Favours" in t.get_text() for t in ax.texts)


def test_love_open_before_points_and_threshold():
    ax = _draw("love")
    before = ax.collections[0]
    assert tuple(before.get_facecolor()[0][:3]) == (1.0, 1.0, 1.0)
    assert any(abs(ln.get_xdata()[0] - 0.1) < 1e-9 for ln in ax.lines)


def test_consort_rounded_boxes_with_side_arm():
    ax = _draw("consort")
    boxes = [p for p in ax.patches if p.get_gid() == "nature_consort_box"]
    assert len(boxes) >= 4
    assert len({round(b.get_x() + b.get_width() / 2) for b in boxes}) == 2   # spine + side arm


def test_violin_raincloud_has_grid_and_slim_box():
    ax = _draw("violin")
    assert "nature_raincloud_violin" in _gids(ax)
    assert any(gl.get_visible() for gl in ax.get_ygridlines())


def test_volcano_label_columns_with_leaders():
    ax = _draw("volcano")
    assert _gids(ax).count("nature_volcano_leader") >= 2
    assert {"Down", "Up"} <= {t.get_text() for t in ax.texts}


def test_heatmap_white_tile_borders_and_no_spines():
    ax = _draw("heatmap")
    mesh = [c for c in ax.collections if isinstance(c, QuadMesh)][0]
    assert tuple(mesh.get_edgecolor()[0][:3]) == (1.0, 1.0, 1.0)
    assert not any(sp.get_visible() for sp in ax.spines.values())


def test_trajectory_and_scatter_top_legend_with_grid():
    for p in ("trajectory", "scatter_fit"):
        ax = _draw(p)
        leg = ax.get_legend()
        assert leg is not None and leg._ncols == len(leg.get_texts())   # one row, on top
        assert any(gl.get_visible() for gl in ax.get_ygridlines())


def test_dumbbell_grey_connectors():
    ax = _draw("dumbbell")
    assert _gids(ax).count("nature_dumbbell_segment") == 8


def test_boxdot_filled_boxes_without_caps():
    ax = _draw("boxdot")
    boxes = [p for p in ax.patches if p.get_gid() == "nature_box"]
    assert len(boxes) == 3 and all(b.get_facecolor()[3] == 1 for b in boxes)
    assert sum(ln.get_linewidth() == 0 for ln in ax.lines) == 2 * 3   # whisker caps hidden


def test_bar_ci_legend_outside_right():
    # grouped bars (the gallery example has one series), as in the paper
    ax = panels.bar_ci(load_demo("trajectory"), x="time", estimate="estimate", lower="lower",
                       upper="upper", group="group", journal="nature")
    ax.figure.canvas.draw()
    leg = ax.get_legend()
    assert leg is not None and leg.get_bbox_to_anchor().x0 > ax.get_window_extent().x1 - 1
    assert _gids(ax).count("nature_bar") == 2 * 6   # two groups x six time points, no outline


def test_grotta_connecting_bands():
    ax = _draw("grotta")
    assert _gids(ax).count("nature_connect_band") > 0


def test_natneuro_uses_the_nature_versions():
    from figlib import styles
    from figlib.styles import nature, natneuro
    for name in nature.SOURCES:
        assert styles.impl(name, "natneuro") is getattr(nature, name)
        assert styles.source(name, "natneuro").startswith(nature.SOURCES[name])
