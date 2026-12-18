"""CortexKit: whole-page single-cell / spatial atlas figures (Python only, Nature Neuroscience).

Three figures, each a fixed page layout in absolute design coordinates:

    atlas       six-panel cell atlas (workflow, UMAPs, legend, spatial tiles, dotplot, heatmap)
    laminar     laminar organisation (spatial maps, ridgelines, violins by cortical depth)
    expression  depth-resolved and regional gene expression

    from figlib import cortexkit as ck
    fig = ck.figure("atlas")                       # synthetic demo data, seed 42
    ck.save_all(fig, "results/fig1/atlas", "atlas")  # atlas.pdf + atlas.png

Your own data: ck.atlas.compose(cells, markers, links, cfg), ck.laminar.compose(cells, cfg),
ck.expression.compose(cells, cfg); tables are described in docs/FIGURE_API.md section 7.
Command line: python -m figlib.cortexkit atlas|laminar|expression --out file.pdf
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

from . import atlas, bridge, demo_atlas, demo_expression, demo_laminar, expression, laminar

FIGURES = ("atlas", "laminar", "expression")
MODULES = {"atlas": atlas, "laminar": laminar, "expression": expression}
DEMOS = {"atlas": demo_atlas, "laminar": demo_laminar, "expression": demo_expression}

__all__ = ["atlas", "laminar", "expression", "bridge", "demo_atlas", "demo_laminar",
           "demo_expression", "FIGURES", "demo_data", "read", "figure", "save", "save_all"]


def _check(name):
    if name not in FIGURES:
        raise ValueError(f"figure must be one of {FIGURES}, not {name!r}")


def demo_data(name, seed=42, n=None):
    """Synthetic inputs for one figure, generated in memory (nothing is read from disk).

    atlas -> (cells, markers, links, cfg); laminar and expression -> (cells, cfg).
    `n` (atlas only) sets the number of simulated cells (default 420,000).
    """
    _check(name)
    if name == "atlas":
        return demo_atlas.generate(seed=seed, **({"n": n} if n else {}))
    if n:
        raise ValueError("n applies to the atlas demo only")
    return DEMOS[name].generate(seed=seed)


def read(name, folder):
    """Read a --data folder (layout as written by DEMOS[name].write)."""
    _check(name)
    return MODULES[name].read(Path(folder))


def figure(name, data=None, panel=None, width=None, dpi=200, workflow=None, estimate=False):
    """Compose one CortexKit figure. `data` is the tuple from demo_data/read (default: demo)."""
    _check(name)
    data = demo_data(name) if data is None else data
    if name == "atlas":
        kw = {"panels": [panel] if panel else tuple(atlas.BOX), "workflow": workflow}
        return atlas.compose(*data, width=width or 10.24, dpi=dpi, **kw)
    if name == "laminar":
        return laminar.compose(*data, width=width or laminar.W / 200, dpi=dpi, panel=panel,
                               auto=estimate)
    return expression.compose(*data, width=width or 10.24, dpi=dpi, panel=panel)


def save(fig, path, name, panel=None, dpi=None):
    """Write one file through the figure's own save() (embedded TrueType fonts, panel crop)."""
    _check(name)
    if name == "atlas":
        if dpi:
            fig.set_dpi(dpi)
        return atlas.save(fig, path, panel)
    return MODULES[name].save(fig, path, panel, dpi)


def save_all(fig, stem, name, panel=None, formats=("pdf", "png"), dpi=None, close=False):
    """figlib.save-style output: `stem`.<fmt> for each format (PDF fonttype 42). Returns paths."""
    stem = Path(stem)
    if stem.suffix.lower() in (".pdf", ".png", ".svg"):
        stem = stem.with_suffix("")
    stem.parent.mkdir(parents=True, exist_ok=True)
    written = []
    for ext in formats:
        out = stem.with_suffix("." + ext)
        save(fig, out, name, panel, dpi)
        written.append(out)
    if close:
        plt.close(fig)
    return written
