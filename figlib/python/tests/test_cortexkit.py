"""CortexKit (Python only): aggregation, geometry and export checks for the three figures.

Adapted from KundishoraLab/merscope-cortical-transplant/CortexKit/test_kit.py, test_laminar.py
and test_expression.py (2026-12-18). Changes: pytest functions; the pixel-equality checks
against the bundled reference images were dropped (those images are not vendored); data come
from the in-memory demo generators (seed 42) instead of example folders; the atlas demo is
sampled down to keep the suite fast.
"""
from pathlib import Path
from types import SimpleNamespace

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import pytest  # noqa: E402
from PIL import Image  # noqa: E402  (installed with matplotlib)

from figlib import cortexkit as ck  # noqa: E402
from figlib.cortexkit import atlas as A  # noqa: E402
from figlib.cortexkit import expression as E  # noqa: E402
from figlib.cortexkit import laminar as L  # noqa: E402
from figlib.cortexkit.bridge import from_anndata, style  # noqa: E402

PKG = Path(ck.__file__).parent


def _size(path):
    with Image.open(path) as im:
        return im.size


@pytest.fixture(scope="module")
def laminar_demo():
    return ck.demo_data("laminar")


@pytest.fixture(scope="module")
def expression_demo():
    return ck.demo_data("expression")


def test_no_reference_images_or_modes():
    assert not list(PKG.rglob("*.webp"))
    for f in PKG.glob("*.py"):
        body = f.read_text().split('"""', 2)[-1]  # code after the provenance docstring
        assert "webp" not in body and "--exact" not in body, f.name
    assert not hasattr(A, "reference") and not hasattr(E, "exact")


# ---- atlas -------------------------------------------------------------------------------

def _tiny_adata():
    return SimpleNamespace(
        obs=pd.DataFrame(dict(cell_type=["A", "A", "B"], stage=["1"] * 3, region=["R"] * 3,
                              reference=["a", "b", "b"])),
        obsm=dict(X_umap=[[0, 1], [4, 2], [3, 1]], spatial=[[0, 0], [1500, 1500], [1000, 500]]),
        var_names=["g", "h"],
        X=np.array([[0.0, 2], [3, 0], [5, 4]]),
    )


def test_atlas_bridge_aggregation_scale_and_export(tmp_path):
    a = _tiny_adata()
    data = from_anndata(a, ["g", "h"])
    d, m, c = data
    assert m.pct.tolist() == [50, 50, 100, 100] and m["mean"].tolist() == [1.5, 1, 5, 4]
    assert c.values.tolist() == [[1, 1], [0, 1]]
    sparse = pytest.importorskip("scipy.sparse")
    a.X = sparse.csr_matrix(a.X)
    pd.testing.assert_frame_equal(m, from_anndata(a, ["g", "h"])[1])
    cfg = style(d, {"A": "T", "B": "U"})
    fig = A.compose(*data, cfg)
    ax = fig.axes[0]
    bar = next(l for l in ax.lines if np.isclose(l.get_linewidth(), 1.8))
    assert np.isclose(np.ptp(bar.get_xdata()), 166 * 500 / (1500 * 1.025))
    assert np.allclose(ax.images[-2].get_array(), [[0.5, 0.5], [0, 1]])
    for ext in ["pdf", "svg", "png"]:
        A.save(fig, tmp_path / ("test." + ext))
    assert _size(tmp_path / "test.png") == (A.W, A.H)
    plt.close(fig)


def test_atlas_demo_panels(tmp_path):
    data = ck.demo_data("atlas", n=20000)
    assert len(data[0]) == 20000
    fig = ck.figure("atlas", data)
    written = ck.save_all(fig, tmp_path / "atlas", "atlas", close=True)
    assert [p.suffix for p in written] == [".pdf", ".png"] and all(p.stat().st_size for p in written)
    assert _size(tmp_path / "atlas.png") == (A.W, A.H)
    for k in ["d", "legend"]:
        fig = ck.figure("atlas", data, panel=k)
        ck.save(fig, tmp_path / f"{k}.png", "atlas", k)
        assert _size(tmp_path / f"{k}.png") == A.BOX[k][2:], k
        plt.close(fig)


def test_atlas_demo_is_deterministic():
    a, b = ck.demo_data("atlas", n=2000), ck.demo_data("atlas", n=2000)
    pd.testing.assert_frame_equal(a[0], b[0])


# ---- laminar -----------------------------------------------------------------------------

def test_laminar_profiles_estimates_adapter(laminar_demo):
    data, c = laminar_demo
    z, p = L.profile([0, 0.15, 0.4, 0.5, 0.7, 1])
    assert np.isclose(sum(p), 6)
    _, auto = L.prepare(data, c, True)
    for s in auto["samples"].values():
        assert np.all(np.diff(s["bounds"]) < 0)
    obj = SimpleNamespace(obs=data.iloc[:6], obsm={"spatial": data.iloc[:6][["x", "y"]].values / 2})
    np.testing.assert_allclose(L.from_anndata(obj, um_per_unit=2).x, obj.obs.x)


@pytest.mark.parametrize("k", list(L.BOX))
def test_laminar_panel_sizes(laminar_demo, tmp_path, k):
    data, c = laminar_demo
    path = tmp_path / "p.png"
    fig = L.compose(data, c, panel=k, auto=True)
    L.save(fig, path, k)
    assert _size(path) == L.BOX[k][2:], k
    if k == "a":
        assert np.isclose(np.ptp(fig.axes[0].lines[0].get_xdata()), 500 / 3600)
    if k == "g":
        L.save(fig, path.with_suffix(".svg"), k)
    plt.close(fig)


def test_laminar_folder_roundtrip(tmp_path):
    ck.demo_laminar.write(tmp_path)
    data, c = ck.read("laminar", tmp_path)
    ref, cref = ck.demo_data("laminar")
    assert len(data) == len(ref) and c == cref


# ---- expression --------------------------------------------------------------------------

def test_expression_transformations(expression_demo):
    d, c = expression_demo
    z, p = E.weighted_profile([0, 0.25, 0.8, 1], [1, 1, 7, 1])
    assert abs(p.sum() - 10) < 1e-6 and abs(z[p.argmax()] - 0.8) < 0.02
    assert np.allclose(E.zscore([4, 4]), 0)
    tiny = pd.DataFrame({"area": ["PFC"] * 4, "stage": ["t"] * 4, "layer": ["L2"] * 4,
                         "sample": ["X", "X", "X", "Y"], "G": [1.0, 1.0, 1.0, 9.0]})
    m = E.summary(tiny, dict(focus="G", genes=[], areas=[["PFC"]], layers=["L2", "L3"], stages=["t"]))
    assert m.iloc[0, 0] == 5 and np.isnan(m.iloc[1, 0])
    vals, pct = E.dot_stats(d, c)
    assert vals.shape == (24, 6) and vals.min().min() >= 0 and vals.max().max() <= 1
    sub = d[d.stage.isin(c["dot_stages"]) & d.cell_class.isin(c["eligible"]) & (d.area == "PFC")]
    assert np.isclose(pct.loc["CBLN2", "PFC"], 100 * (sub.CBLN2 > 0).mean())
    assert (E.abundance(d, c).sum(axis=1) <= 1).all()
    names = E.genes(c)
    small = d.iloc[:10]
    ad = SimpleNamespace(obs=small, obsm={"spatial": small[["x", "y"]].values},
                         var_names=names, X=small[names].values)
    np.testing.assert_allclose(E.from_anndata(ad, c)[names], small[names])


@pytest.mark.parametrize("k", list(E.BOX))
def test_expression_panel_sizes(expression_demo, tmp_path, k):
    d, c = expression_demo
    path = tmp_path / "p.png"
    fig = E.compose(d, c, panel=k)
    E.save(fig, path, k)
    assert _size(path) == E.bounds(k)[2:], k
    if k == "b":
        E.save(fig, path.with_suffix(".svg"), k)
    plt.close(fig)


# ---- CLI ---------------------------------------------------------------------------------

def test_cli(tmp_path):
    from figlib.cortexkit.__main__ import main

    out = tmp_path / "lam.png"
    assert main(["laminar", "--panel", "c", "--dpi", "100", "--out", str(out)]) == 0
    w, h = L.BOX["c"][2:]
    assert np.allclose(_size(out), (w / 2, h / 2), atol=1)  # half-pixel crop rounding
    with pytest.raises(SystemExit):
        main(["expression", "--estimate", "--out", str(out)])
