"""CortexKit AnnData adapter for the atlas figure. Build atlas tables from an AnnData-like object without importing Scanpy.

Adapted from KundishoraLab/merscope-cortical-transplant/CortexKit/bridge.py (2026-12-18).
Changes: none to the code; provenance header only.
"""

import numpy as np
import pandas as pd


def from_anndata(
    adata,
    genes,
    *,
    cell_type="cell_type",
    row="stage",
    col="region",
    reference="reference",
    umap="X_umap",
    spatial="spatial",
    um_per_unit=1,
    layer=None
):
    """Expression must be nonnegative. Detection is a value > 0. One reference label per cell."""
    obs = adata.obs
    if obs[[cell_type, row, col, reference]].isna().any().any():
        raise ValueError("Supply complete annotations before calling from_anndata")
    uv = np.asarray(adata.obsm[umap])
    xy = np.asarray(adata.obsm[spatial]) * um_per_unit
    d = pd.DataFrame(
        dict(
            u=uv[:, 0],
            v=uv[:, 1],
            x=xy[:, 0],
            y=xy[:, 1],
            type=obs[cell_type].astype(str).values,
            row=obs[row].astype(str).values,
            col=obs[col].astype(str).values,
        )
    )
    a = pd.crosstab(d.type, obs[reference].astype(str).reset_index(drop=True))
    idx = pd.Index(adata.var_names).get_indexer(genes)
    if (idx < 0).any():
        raise KeyError(np.asarray(genes)[idx < 0].tolist())
    mat = (adata.X if layer is None else adata.layers[layer])[:, idx]
    blocks = []
    for k, indices in d.groupby("type").indices.items():
        x = mat[indices, :]
        if x.min() < 0:
            raise ValueError("Use nonnegative normalized or count data for detection")
        blocks.append(
            pd.DataFrame(
                dict(
                    type=k,
                    gene=genes,
                    mean=np.asarray(x.mean(axis=0)).ravel(),
                    pct=np.asarray((x > 0).mean(axis=0)).ravel() * 100,
                )
            )
        )
    return d, pd.concat(blocks, ignore_index=True), a


def style(cells, hierarchy, *, bar_um=500):
    """Infer order and sample names. hierarchy maps each H2 label to its H1 class."""
    from matplotlib.colors import to_hex, to_rgb
    import matplotlib.pyplot as plt

    types = {}
    classes = {}
    for name in dict.fromkeys(hierarchy.values()):
        base = np.array(to_rgb(plt.get_cmap("tab10")(len(types) % 10)))
        classes[name] = to_hex(base)
        labels = [k for k, g in hierarchy.items() if g == name]
        types[name] = {
            k: to_hex(base + (1 - base) * t)
            for k, t in zip(labels, np.linspace(0, 0.54, len(labels)))
        }
    rows = list(cells.row.unique())
    cols = list(cells.col.unique())
    return dict(
        types=types,
        classes=classes,
        order=[k for g in types.values() for k in g],
        rows=rows,
        cols=cols,
        bar_um=bar_um,
        heights=[1] * len(rows),
        borders=["#eb6157", "#edd642", "#28dfcf", "#524bc9"],
    )
