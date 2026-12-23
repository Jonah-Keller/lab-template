"""Cell, link and ranked panels: the same expected values as the block in R/tests/test_panels.R."""
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import pytest  # noqa: E402

import figlib  # noqa: E402
from figlib import panels  # noqa: E402
from figlib.demo import load_demo  # noqa: E402
from figlib.panels._common import cat_colors, masked  # noqa: E402
from figlib.panels.links import _combinations  # noqa: E402
from figlib.panels.ranked import _chrom_order, top_loci  # noqa: E402


@pytest.fixture(autouse=True)
def _nejm():
    figlib.use_journal("nejm")
    yield
    plt.close("all")


def test_upset_combinations():
    c = _combinations(pd.DataFrame({"a": [1, 1, 1, 0, 0], "b": [0, 0, 1, 1, 0]}), ["a", "b"])
    assert c[["a", "b", "n"]].to_numpy().tolist() == [[1, 0, 2], [1, 1, 1], [0, 1, 1]]
    m = load_demo("membership")
    c = _combinations(m, ["Proteomics", "MRI", "Genotype", "Cognition"])
    assert (len(c), c["n"][0], c["n"].sum()) == (15, 72, (m.iloc[:, 1:].sum(axis=1) > 0).sum())


def test_masking():
    assert [masked(n, 11) for n in (0, 1, 10, 11, 1200)] == \
        [("0", 0), ("<11", 11), ("<11", 11), ("11", 11), ("1,200", 1200)]
    assert masked(3, None) == ("3", 3)
    m = load_demo("membership")
    ax = panels.upset(m, sets=list(m.columns[1:]), min_cell=20)
    assert min(b.get_height() for b in ax.patches) >= 20


def test_chromosomes_and_loci():
    assert _chrom_order(pd.Series(["chr10", "2", "X", "1", "MT"]))[1] == ["1", "2", "10", "X", "MT"]
    d = pd.DataFrame({"_c": "1", "pos": [1e6, 3e6, 9e6, 2e7], "p": [1e-9, 1e-12, 1e-10, 1e-3], "lab": list("abcd")})
    assert top_loci(d, "lab", "p", 5e-8, 5, "pos")["lab"].tolist() == ["b", "c"]


def test_more_than_five_colours():
    assert len(set(cat_colors(figlib.journal(), list("abcdefghijkl")).values())) == 12


def test_argument_branches():
    cells = load_demo("cells")
    cells["z"] = cells["expression"] - 1
    for kw in (dict(color="expression"), dict(color="cell_type", label=False), dict(color="z"), {}):
        panels.embedding(cells, **kw).figure.canvas.draw()
    panels.spatial_map(cells, "x_um", "y_um", "cell_type", 100, flip_y=False).figure.canvas.draw()
    mk = load_demo("markers")
    mk["fold"] = 2 ** mk["log2fc"]
    panels.dotplot(mk[mk["cell_type"] == "Neuron"], "fold", "gene", "pct", "log2fc").figure.canvas.draw()
    panels.dotplot(mk, "cell_type", "gene", "pct", "pct", diverging=False).figure.canvas.draw()
    panels.lollipop(load_demo("enrichment"), "term", "nes", sort=False).figure.canvas.draw()
    panels.sankey(load_demo("flow"), ["source", "status"], "n", show_n=False).figure.canvas.draw()
    panels.manhattan(load_demo("gwas")).figure.canvas.draw()


def test_network():
    e, nd = load_demo("edges"), load_demo("nodes")
    nd["x"] = range(1, len(nd) + 1)
    nd["y"] = nd["x"] * 7 % 5
    panels.network(e, nodes=nd, node_color="log2fc", layout="xy").figure.canvas.draw()
    panels.network(e).figure.canvas.draw()
    with pytest.raises(ValueError):
        panels.network(e, nodes=nd.head(3))
