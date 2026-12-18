"""Every panel x every journal renders from the demo data; formatters match the contract."""
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pytest  # noqa: E402

import figlib  # noqa: E402
from figlib import panels  # noqa: E402
from figlib.examples import EXAMPLES, draw  # noqa: E402

JOURNALS = figlib.journals()


def test_contract_panels_present():
    assert set(panels.PANELS) == set(EXAMPLES)
    for name in panels.PANELS:
        assert callable(getattr(panels, name))


@pytest.mark.parametrize("journal", JOURNALS)
@pytest.mark.parametrize("panel", list(EXAMPLES))
def test_panel_renders(panel, journal):
    ax = draw(panel, journal=journal)
    fig = ax.figure
    fig.canvas.draw()
    assert fig.get_size_inches()[0] > 0
    plt.close(fig)


@pytest.mark.parametrize("journal", JOURNALS)
def test_compose_tag_save(journal, tmp_path):
    figlib.use_journal(journal)
    fig, axes = figlib.figure("double", height_mm=120, nrows=2, ncols=2)
    for ax, p in zip(axes, ("km", "volcano", "violin", "love")):
        draw(p, ax=ax)
    tags = figlib.tag_panels(fig, axes)
    want = "ABCD" if figlib.journal()["tag_case"] == "upper" else "abcd"
    assert "".join(t.get_text() for t in tags) == want
    out = figlib.save(fig, tmp_path / "fig", close=True)
    assert sorted(p.suffix for p in out) == [".pdf", ".png"]
    assert all(p.stat().st_size > 0 for p in out)
    assert b"/FontFile2" in (tmp_path / "fig.pdf").read_bytes()   # TrueType embedded (type 42)


def test_use_journal_sets_profile():
    prof = figlib.use_journal("nature")
    assert figlib.journal()["name"] == "nature"
    assert matplotlib.rcParams["font.size"] == prof["base_size"] == 7
    assert matplotlib.rcParams["pdf.fonttype"] == 42
    figlib.use_journal("nejm")


def test_journals_env_override(tmp_path, monkeypatch):
    src = figlib.journals_path().read_text()
    alt = tmp_path / "j.yaml"
    alt.write_text(src)
    monkeypatch.setenv("FIGLIB_JOURNALS", str(alt))
    assert figlib.journals_path() == alt


@pytest.mark.parametrize("journal,p,want", [
    ("nejm", 0.0004, "P<0.001"), ("nejm", 0.04, "P=0.04"), ("nejm", 0.0042, "P=0.004"),
    ("nejm", 0.995, "P>0.99"), ("nejm", 0.0496, "P=0.05"), ("nejm", 0.125, "P=0.13"),
    ("jama", 0.0004, "P < .001"), ("jama", 0.04, "P = .04"),
    ("jns", 0.0004, "p < 0.001"), ("jns", 0.04, "p = 0.04"),
    ("nature", 0.0004, "P < 0.001"), ("nature", 0.04, "P = 0.04"),
    ("natneuro", 0.0004, "P < 0.001"), ("natneuro", 0.04, "P = 0.04"),
])
def test_fmt_p(journal, p, want):
    assert figlib.fmt_p(p, journal) == want


@pytest.mark.parametrize("journal,want", [
    ("nejm", "1.23 (0.98 to 1.54)"),
    ("jama", "1.23 (95% CI, 0.98-1.54)"),
    ("jns", "1.23 (95% CI 0.98–1.54)"),
    ("nature", "1.23 (95% CI 0.98–1.54)"),
])
def test_fmt_est_ci(journal, want):
    assert figlib.fmt_est_ci(1.23, 0.98, 1.54, journal=journal) == want


def test_fmt_est_ci_negative_uses_to():
    assert figlib.fmt_est_ci(0.5, -0.2, 1.2, journal="jama") == "0.50 (95% CI, -0.20 to 1.20)"
    assert figlib.fmt_est_ci(0.5, -0.2, 1.2, journal="nature") == "0.50 (95% CI -0.20 to 1.20)"


def test_fmt_n_pct():
    assert figlib.fmt_n_pct(45, 366) == "45 (12.3%)"
    assert figlib.fmt_n_pct(1240, 1240, digits=0) == "1,240 (100%)"


def test_km_estimator_matches_lifelines():
    lifelines = pytest.importorskip("lifelines")
    from figlib.demo import load_demo
    d = load_demo("survival")
    sub = d[d.group == d.group.iloc[0]]
    f = panels.kaplan_meier(sub.time, sub.event)
    kmf = lifelines.KaplanMeierFitter().fit(sub.time, sub.event)
    t = np.array([10.0, 30.0, 50.0])
    assert np.allclose(f.survival_at(t), kmf.survival_function_at_times(t).to_numpy(), atol=1e-9)
    from lifelines.statistics import multivariate_logrank_test
    fits = [panels.kaplan_meier(g.time, g.event) for _, g in d.groupby("group")]
    p_ll = multivariate_logrank_test(d.time, d.group, d.event).p_value
    assert abs(panels.logrank_test(fits)[1] - p_ll) < 1e-6
