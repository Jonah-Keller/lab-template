# CortexKit (Python only, Nature Neuroscience)

Adapted from the README of `KundishoraLab/merscope-cortical-transplant/CortexKit/` (2026-12-18), without the reference-image modes. The contract (functions, tables, config keys) is `docs/FIGURE_API.md` section 7.

Three whole-page Matplotlib figures for single-cell / spatial atlas papers: **atlas** (workflow schematic, UMAPs, legend, spatial tiles, marker dotplot, correspondence heatmap), **laminar** (spatial maps, ridgelines and violins by cortical depth) and **expression** (marker table, depth-weighted violins, z-score maps, layer heatmaps, paired abundance, dotplot). All demo values, labels, annotations and the schematic are illustrative and simulated (seed 42); no measurements are included. Review or replace every annotation before scientific use.

## First run

In a project made from the lab template, figlib is vendored: run the CLI from the project root as
`PYTHONPATH=vendor/figlib/python python -m figlib.cortexkit ...`, and in a stage script import
`lib.paths` first (it puts vendor/figlib/python on the path), then `from figlib import cortexkit`.
Save the figure under `results/<stage>/` with `cortexkit.save_all(fig, stem, name)` (PDF + PNG).

```sh
python -m figlib.cortexkit atlas --out atlas.pdf                  # in-memory demo
python -m figlib.cortexkit laminar --out laminar.png --dpi 300
python -m figlib.cortexkit expression --panel b --out violins.svg
python -m figlib.cortexkit atlas --write-demo mydata/              # input template to edit
python -m figlib.cortexkit atlas --data mydata/ --out study.pdf --dpi 400
```

```python
from figlib import cortexkit as ck
fig = ck.figure("laminar", ck.read("laminar", "mydata"))
ck.save_all(fig, "results/fig2/laminar", "laminar")   # laminar.pdf + laminar.png
```

## What can be changed

- Layouts use a fixed top-left origin (atlas 2048 x 1835, laminar 1999 x 2048, expression 2048 x 1831 design units). `--width` sets the page width in inches; text scales with it. PDF and SVG keep text and linework editable; dense points and heatmaps are rasterized. Fonts: Arial, then Liberation Sans, then DejaVu Sans.
- `--panel` crops one panel (each module's `BOX`; the atlas also has `legend`). The atlas UMAP count spans b and c, so export the full page when that matters.
- Atlas panel a is an editable schematic (`atlas.schematic`); replace strings with `cfg["workflow"] = {"MERFISH acquisition": "Xenium acquisition"}`, pass a callable `(ax, cfg)`, or place your own unlettered artwork with `--workflow my.png` (2048 x 707 or a multiple). Check the schematic's scientific content before reuse.
- The layouts were designed for the demo's counts (atlas: 8 classes, 33 types, 28 genes, 33 reference columns, 1–4 spatial columns; laminar: 5 sections; expression: 4 stages, 4 regions, 40 violin genes, 24 dot rows). Use short labels and inspect legends after changing counts. Remove the demo's hand-placed `labels`, `leaders`, `arrows`, `annotations`, `highlights` and `guides` for new data.

## Bring your own data

Write the demo inputs with `--write-demo folder`, then replace the files keeping the headers. Uncompressed `cells.csv` takes precedence over `cells.csv.gz`. Coordinates are micrometres (y down). Cortical depth (`cd`), tangential position and reference labels must be computed upstream: the kit does not cluster, segment tissue, infer depth or map to a reference. Large datasets may need sampling before plotting; the displayed cell count is the number of input rows.

## AnnData

```python
import anndata as ad
from figlib import cortexkit as ck
adata = ad.read_h5ad("study.h5ad")
cells, markers, links = ck.bridge.from_anndata(adata, ["PECAM1", "VWF", "RGS5", "ACTA2"],
    cell_type="cell_type", row="stage", col="region", reference="reference")
hierarchy = dict(zip(adata.obs["cell_type"].astype(str), adata.obs["cell_class"].astype(str)))
cfg = ck.bridge.style(cells, hierarchy, bar_um=500)
fig = ck.atlas.compose(cells, markers, links, cfg, workflow="my_workflow.png")
ck.save(fig, "study.pdf", "atlas")
```

`laminar.from_anndata(adata, sample=, subtype=, cd=, spatial=, um_per_unit=)` and `expression.from_anndata(adata, cfg, columns={...}, spatial=, um_per_unit=, layer=)` do the same for the other two figures. Means and percent detected are computed on the selected nonnegative matrix; set `layer` to a normalised layer if `X` holds scaled residuals.

## How the laminar and expression numbers are computed

- Ridgelines: Gaussian-smoothed counts in 256 bins with reflected edges, one scale per plot. Violins scale individually to equal maximum width. `--estimate` sets layer bounds at midpoints between smoothed marker peaks (exploration only; use reviewed boundaries for analysis).
- Expression b: expression-weighted depth profile in 128 bins (`weighted_profile`); c: per-section, per-gene z scores (`zscore`); d–e: replicate means per layer, averaged equally across replicates (`summary`); g: subtype fractions among eligible cells (`abundance`); h: percent expressing and min–max scaled mean (`dot_stats`). These are explicit, configurable choices; change the named function to use a different convention.

Tests: `figlib/python/tests/test_cortexkit.py`.
