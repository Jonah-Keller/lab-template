"""JNS panels: each renders from the demo data through the dispatch, reports the journal version,
and shows one feature of the ported paper layout that the shared layout lacks."""
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import pytest  # noqa: E402
from matplotlib.colors import to_hex  # noqa: E402
from scipy.stats import mannwhitneyu  # noqa: E402

from figlib import panels  # noqa: E402
from figlib.demo import load_demo  # noqa: E402
from figlib.examples import draw  # noqa: E402
from figlib.styles import jns  # noqa: E402

PORTED = ("forest", "love", "ps_mirror", "spline", "scatter_fit", "boxdot", "violin", "heatmap",
          "bar_ci", "km")


def _render(panel):
    ax = draw(panel, journal="jns")
    ax.figure.canvas.draw()
    return ax


def _grid_on(ax, axis):
    lines = ax.xaxis.get_gridlines() if axis == "x" else ax.yaxis.get_gridlines()
    return any(g.get_visible() for g in lines)


@pytest.mark.parametrize("panel", PORTED)
def test_jns_version_is_used(panel):
    impl, src = panels.style_source(panel, "jns")[0][2:]
    assert impl == "journal" and src.startswith("~/NeuroVERT/")
    ax = _render(panel)
    assert ax.figure.get_size_inches()[0] > 0
    plt.close(ax.figure)


def test_forest_diamonds_and_estimate_column():
    ax = _render("forest")
    n = len(load_demo("subgroups"))
    assert any(ln.get_marker() == "D" for ln in ax.lines)
    assert sum("–" in t.get_text() for t in ax.texts) == n         # "est (lo–hi)" per row
    assert not any("avour" in t.get_text() for t in ax.texts)           # no Favours annotation
    assert _grid_on(ax, "x") and not _grid_on(ax, "y")
    plt.close(ax.figure)


def test_love_connectors_and_bottom_legend():
    ax = _render("love")
    conn = [c for c in ax.collections if to_hex(c.get_color()[0]) == jns._theme.CONNECT_GREY.lower()]
    assert conn and len(conn[0].get_segments()) == 8
    assert ax.get_legend()._loc != 0 and ax.get_legend().get_bbox_to_anchor().y0 < ax.bbox.y0
    plt.close(ax.figure)


def test_ps_mirror_colours_and_mirrored_counts():
    ax = _render("ps_mirror")
    fills = {to_hex(p.get_facecolor()) for p in ax.patches}
    assert fills == {jns._theme.BLUE.lower(), jns._theme.MAGENTA.lower()}
    assert min(p.get_height() for p in ax.patches) < 0 < max(p.get_height() for p in ax.patches)
    plt.close(ax.figure)


def test_spline_rug():
    d = load_demo("spline")
    ax = jns.spline(d, hist="x", journal="jns")
    from matplotlib.collections import LineCollection
    assert any(isinstance(c, LineCollection) and len(c.get_segments()) == len(d) for c in ax.collections)
    plt.close(ax.figure)


def test_scatter_fit_grouped_palette():
    ax = _render("scatter_fit")
    cols = {to_hex(ln.get_color()) for ln in ax.lines}
    assert {c.lower() for c in jns.PALETTE[:2]} <= cols
    plt.close(ax.figure)


def test_boxdot_blue_boxes():
    ax = _render("boxdot")
    boxes = [p for p in ax.patches]
    assert boxes and all(to_hex(p.get_facecolor()) == jns._theme.BLUE.lower() for p in boxes)
    plt.close(ax.figure)


def test_violin_mean_diamond_and_rotated_labels():
    ax = _render("violin")
    assert any(ln.get_marker() == "D" for ln in ax.lines)
    assert all(t.get_rotation() == 30 for t in ax.get_xticklabels())
    plt.close(ax.figure)


def test_heatmap_values_when_small():
    m = pd.DataFrame(np.random.default_rng(42).normal(size=(5, 4)),
                     index=list("abcde"), columns=list("wxyz"))
    ax = panels.heatmap(m, journal="jns")
    assert len(ax.texts) == 20
    plt.close(ax.figure)
    ax = _render("heatmap")                                              # 20 x 8: no values
    assert len(ax.texts) == 0
    plt.close(ax.figure)


def test_bar_ci_from_zero_with_headroom():
    ax = _render("bar_ci")
    lo, hi = ax.get_ylim()
    assert lo == 0
    assert _grid_on(ax, "y") and not _grid_on(ax, "x")
    plt.close(ax.figure)


def test_km_coloured_risk_table_without_title():
    ax = _render("km")
    d = load_demo("survival")
    groups = list(pd.unique(d["group"]))
    cols = {to_hex(c) for c in jns.PALETTE[:len(groups)]}
    tab = [t for t in ax.texts if t.get_text()]
    assert not any("risk" in t.get_text().lower() for t in tab)
    assert {to_hex(t.get_color()) for t in tab} == cols                  # every entry in a stratum colour
    assert len(tab) == len(groups) * (len(ax.get_xticks()) + 1)
    assert ax.yaxis.get_major_formatter()(1.0, 0) == "100.0%"
    plt.close(ax.figure)


# ---- new panels ---------------------------------------------------------------------------------
def _pred(n=600, seed=42):
    rng = np.random.default_rng(seed)
    y = rng.binomial(1, 0.4, n)
    s = 1 / (1 + np.exp(-(-0.4 + 1.6 * (y - 0.4) + rng.normal(0, 1, n))))
    return pd.DataFrame(dict(outcome=y, model=s, score=s + rng.normal(0, 0.15, n),
                             cohort=np.where(np.arange(n) % 2, "A", "B")))


def test_auc_matches_mann_whitney():
    d = _pred()
    y, s = d["outcome"].to_numpy(), d["model"].to_numpy()
    u = mannwhitneyu(s[y == 1], s[y == 0]).statistic / ((y == 1).sum() * (y == 0).sum())
    a, lo, hi = jns.auc_delong(y, s)
    assert a == pytest.approx(u) and lo < a < hi
    fpr, tpr = jns.roc_curve(y, s)
    assert (fpr[0], tpr[0], fpr[-1], tpr[-1]) == (0, 0, 1, 1)
    assert np.trapezoid(tpr, fpr) == pytest.approx(a)


def test_roc_auc_in_legend():
    ax = jns.roc(_pred(), score=["model", "score"], ci=True, journal="jns")
    texts = [t.get_text() for t in ax.get_legend().get_texts()]
    assert len(texts) == 2 and all("AUC = 0." in t and "95% CI" in t for t in texts)
    assert ax.get_aspect() == 1.0
    plt.close(ax.figure)
    ax = jns.roc(_pred(), score="model", group="cohort", journal="jns")
    assert len(ax.get_legend().get_texts()) == 2
    plt.close(ax.figure)


def test_calibration_points_curve_and_strip():
    ax = jns.calibration(_pred(), prob="model", journal="jns")
    ax.figure.canvas.draw()
    assert len(ax.collections[0].get_offsets()) <= 10                    # one point per bin
    assert any(len(ln.get_xdata()) == 100 for ln in ax.lines)            # LOESS curve
    st = ax._figlib_strip
    hs = [p.get_height() for p in st.patches]
    assert min(hs) < 0 < max(hs)                                         # events up, non-events down
    plt.close(ax.figure)
