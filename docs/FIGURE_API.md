# figlib API contract (R and Python)

This file is the single contract for the figure library. The R package (`figlib/R`) and the Python package (`figlib/python/figlib`) implement the **same function names, the same arguments and the same defaults**. If you change one side, change the other and this file.

## 1. Journal profiles

One profile per journal, defined once as data in `figlib/journals.yaml` and read by both languages. Never hardcode a size, font or hex colour in a panel function: read it from the active profile.

| key | style source | panel tags | font | base pt | single col (mm) | double col (mm) | max height (mm) |
|---|---|---|---|---|---|---|---|
| `nejm` | `KundishoraLab/figure-templates/nejm_plots` | A, B, C | Arial | 8 | 86 | 178 | 230 |
| `jama` | `NeuroVERT/trinetx-cohort-template` (JAMA forest) | A, B, C | Arial | 8 | 86 | 178 | 230 |
| `jns`  | `NeuroVERT/causal_ml` JNS packaging | A, B, C | Arial | 8 | 84 | 174 | 230 |
| `nature` | `KundishoraLab/brain-avm/gotham` (+ `labkit/R/figure_style_nm.R`) | a, b, c | Arial | 7 | 89 | 183 | 247 |
| `natneuro` | Nature-family panels of `nature`, plus CortexKit (`KundishoraLab/merscope-cortical-transplant/CortexKit`, Python only, section 7) | a, b, c | Arial | 7 | 89 | 183 | 247 |

Each profile in `journals.yaml` holds: `font`, `base_size`, `title_size`, `tag_size`, `tag_case`, `line_width`, `widths_mm`, `max_height_mm`, `palette` (named, ordered: `primary, secondary, tertiary, quaternary, accent, neutral, light_neutral`), `ci_alpha`, `point_size`, `p_format` (`nejm`: "P<0.001 / P=0.04", `jama`: "P < .001 / P = .04", `jns`: "p < 0.001 / p = 0.04", `nature` and `natneuro`: "P < 0.001 / P = 0.04"), `axis_style` (e.g. NEJM: open L axes, no grid), `save_formats` (default `[pdf, png]`, png at 600 dpi), `notes` (one line on what the journal asks for).

## 2. Activating a profile

- Python: `figlib.use_journal("nejm")` sets rcParams and the active profile; `figlib.journal()` returns the profile dict.
- R: `fl_use_journal("nejm")` sets the default ggplot theme and the active profile; `fl_journal()` returns it; `fl_theme("nejm")` returns the ggplot theme.

## 3. Panels: same names in both languages

Python names are `snake_case` functions in `figlib.panels`; R names are the same with an `fl_` prefix. Every panel returns an object (Python: the `Axes`; R: a ggplot / patchwork) and **never saves or prints statistics on the panel** unless the journal convention requires it (NEJM KM P value is the one exception, behind `show_p=`).

Common arguments (all panels): `data`, `journal=None` (None = active profile), `palette=None`, `xlab`, `ylab`, `title=None`. Python panels also take `ax=None`.

| Panel | Python | R | Key arguments |
|---|---|---|---|
| Forest (subgroups / models) | `forest` | `fl_forest` | `label, estimate, lower, upper, n=None, group=None, ref=1, log=True, favours=("Favours A","Favours B"), text_cols=True` |
| Kaplan-Meier + at-risk table | `km` | `fl_km` | `time, event, group, at=None, ci=True, risk_table=True, cumulative_events=False, show_p=False, ylab="Survival probability", cumulative_incidence=False` |
| Violin + box + points | `violin` | `fl_violin` | `x, y, points=True, box=True, paired_id=None` |
| Box / dot by group | `boxdot` | `fl_boxdot` | `x, y` |
| Scatter + regression line + CI | `scatter_fit` | `fl_scatter_fit` | `x, y, group=None, method="lm" (lm, loess), ci=True` |
| Bar with error bars | `bar_ci` | `fl_bar_ci` | `x, estimate, lower, upper, group=None` |
| Point estimates with CI (dot-whisker) | `estimates` | `fl_estimates` | `label, estimate, lower, upper, group=None` |
| Dumbbell (before/after, two groups) | `dumbbell` | `fl_dumbbell` | `label, value_a, value_b` |
| Volcano | `volcano` | `fl_volcano` | `effect, p, label=None, fdr=None, n_label=10, thresholds=(0.05, 1)` |
| Heatmap | `heatmap` | `fl_heatmap` | `matrix, cluster_rows=True, cluster_cols=True, diverging=True` |
| Love plot (covariate balance) | `love` | `fl_love` | `covariate, smd_before, smd_after, threshold=0.1` |
| Propensity score mirror histogram | `ps_mirror` | `fl_ps_mirror` | `ps, treatment` |
| Restricted cubic spline (dose-response) | `spline` | `fl_spline` | `x, estimate, lower, upper, ref=None, hist=None` |
| Trajectory over time with CI band | `trajectory` | `fl_trajectory` | `time, estimate, lower, upper, group` |
| Grotta / ordinal stacked bars | `grotta` | `fl_grotta` | `group, category, proportion` |
| ROC curves (AUC in legend) | `roc` | `fl_roc` | `outcome, score (one column or several), group=None, ci=False, labels=None, digits=3` |
| Calibration | `calibration` | `fl_calibration` | `outcome, prob, group=None, bins=10, smooth=True, hist=True` |
| CONSORT / cohort flow | `consort` | `fl_consort` | `steps` (list of `{label, n, excluded: [{reason, n}]}`) |
| Dot plot (markers, pathways, GSEA) | `dotplot` | `fl_dotplot` | `x, y, size, color, sig=None, alpha=0.05, diverging=True, size_title="", color_title=""` |
| Embedding (UMAP, t-SNE, PCA) | `embedding` | `fl_embedding` | `x, y, color=None, label=True, point_size=None, color_title=""` |
| Spatial map of cells | `spatial_map` | `fl_spatial_map` | `x, y, color=None, scale_bar=None, unit="µm", flip_y=True, point_size=None, color_title=""` |
| Lollipop (ranked effects) | `lollipop` | `fl_lollipop` | `label, value, size=None, sig=None, alpha=0.05, sort=True, size_title=""` |
| Network | `network` | `fl_network` | `source, target, weight=None, nodes=None, node="node", node_color=None, node_size=None, layout="circle", color_title=""` |
| UpSet (set overlaps) | `upset` | `fl_upset` | `sets=None, n_max=15, min_cell=None` |
| Sankey / alluvial | `sankey` | `fl_sankey` | `stages, value, show_n=True, min_cell=None` |
| Manhattan (GWAS, pQTL) | `manhattan` | `fl_manhattan` | `chrom, pos, p, label=None, gws=5e-8, suggestive=1e-5, cap=30, clump_mb=5` |

Rules for the last eight panels (same in both languages):

- **`dotplot`**: `x` is a column of groups, or numeric (fold enrichment, NES) for a pathway plot. Levels keep the order of the data, first level on top. Dots with `sig` below `alpha` get a dark outline; say so in the caption.
- **`embedding`, `spatial_map`**: a text `color` column gives one colour per level (named on the clusters with `label=True`, otherwise in a legend). A numeric one gives a light-to-dark primary scale between the 10th and 90th percentiles of the values above 0; cells at 0 or missing are drawn grey underneath. If the column has negative values, the scale is secondary-white-primary, symmetric at the 90th percentile of the absolute values. `spatial_map` keeps x and y on one scale; `scale_bar` is a length in the units of `x`. `point_size` is in each language's own units (matplotlib area, ggplot size). It draws cell coordinates, not microscopy images.
- **`lollipop`**: colour is the sign of `value`. With `sig`, filled points are below `alpha` and open points are not; say so in the caption.
- **`network`**: `nodes` is an optional table with one row per node; its row order is the order around the circle. `layout="circle"` is the same in both languages. `"xy"` uses the `x` and `y` columns of `nodes`, for a layout computed elsewhere (networkx, igraph, STRING). Without `node_size`, size is the number of links.
- **`upset`**: `data` has one row per participant or feature and one 0/1 column per set. Rows in no set are left out.
- **`sankey`**: one row per combination of `stages` (two or more columns), with its count in `value`.
- **`min_cell`** (`upset`, `sankey`): counts from 1 to `min_cell - 1` print as "<min_cell", and are drawn at the height of `min_cell`, so the drawing does not give the count away. Pass `privacy.min_cell` from `config/study.yaml` for participant counts. It does not stop a masked count from being worked out from a printed total.
- **`manhattan`**: P values are capped at 10^-`cap`. With `label`, the top hit of each locus (`clump_mb` megabases) that passes `gws` is named.
- More than five groups: the profile's five colours, then lighter, then darker versions of them.

Python may add NEJM-only blocks from `nejm_plots` (broken y axis, "Difference at" brackets) under `figlib.nejm`.

## 3b. Each journal draws with its own papers' code

A panel call goes to the journal's own version when one exists: `figlib/python/figlib/styles/<journal>/` and `figlib/R/R/style_<journal>_*.R`, ported from the figure code of the lab's papers in that journal (see `docs/PORTING.md`). Otherwise it falls back to the shared layout. `panels.style_source()` / `fl_style_source()` list which version you get and the source file. The shared layouts stay reachable as `panels.shared["km"]` / `fl_km_shared()`. Whole multi-panel figures from the papers, rebuilt on demo data, are in `figlib/exemplars/<journal>__<paper>/`. `natneuro` is a Nature-family journal: its panel versions are the `nature` ones (same source), and it adds the whole-page CortexKit figures (section 7).

## 4. Composition and saving

- Python: `figlib.figure(layout="double", height_mm=120)` returns `(fig, axes)` on an mm grid; `figlib.tag_panels(fig, axes)` uses the profile's tag case; `figlib.save(fig, "results/04_figures/fig2_km")` writes pdf and png from `save_formats`.
- R: `fl_compose(list(p1, p2), ncol = 2)` uses patchwork with the profile's tag case; `fl_save(p, "results/04_figures/fig2_km", width = "double", height_mm = 120)`.
- Saving is the **only** place figures hit disk. No bare `ggsave` / `savefig` anywhere else (a hook checks this).
- PDF with embedded fonts (cairo_pdf in R, `pdf.fonttype=42` in Python).

## 5. Formatting helpers (both languages)

`fmt_p(p, journal=None)`, `fmt_est_ci(est, lo, hi, digits=2, journal=None)` (NEJM "1.23 (0.98 to 1.54)", JAMA "1.23 (95% CI, 0.98-1.54)", Nature/JNS "1.23 (95% CI 0.98–1.54)"), `fmt_n_pct(n, total, digits=1)`. Text output uses these, so manuscript numbers always match the journal style.

## 6. Demo data and gallery

`figlib/demo_data/` holds small **synthetic** CSVs (no real participants), written by `make_demo_data.py`: `survival`, `subgroups`, `continuous`, `group_means`, `diffexp`, `heatmap` (features x samples matrix), `balance`, `propensity`, `ordinal`, `trajectory`, `spline`, `consort`, `prediction`, `markers`, `cells`, `enrichment`, `edges`, `nodes`, `membership`, `flow`, `gwas`. `demo_data/examples.yaml` holds one worked call per panel and is read by **both** languages (Python `figlib.examples`, R `make_gallery.R`), so the R and Python gallery images come from the same call on the same data. An entry's `extra` names further demo tables passed as arguments (`nodes` for `network`). Change a call there, never in one language. Both galleries render every panel × every journal into `figlib/gallery/{python,R}/<journal>/<panel>.png`, and `figlib/gallery/index.html` shows them side by side.

## 7. CortexKit (Python only, Nature Neuroscience)

`figlib.cortexkit` draws three whole-page figures for single-cell and spatial atlas papers in the Nature Neuroscience look (`natneuro`). Each page is a fixed layout in absolute design coordinates with a top-left origin; panels are cropped from the page, not composed from separate axes. Vendored from the lab's MERSCOPE project (`tools/PROVENANCE.md`); the drawing code is unchanged. Python only (see "Why no R twin" below).

| Figure | Module | Design space | Panels | Compose |
|---|---|---|---|---|
| cell atlas | `cortexkit.atlas` | 2048 x 1835 | a workflow schematic, b H1 UMAP, c H2 UMAP, legend, d spatial tiles, e marker dotplot, f correspondence heatmap | `atlas.compose(cells, markers, links, cfg, workflow=None, width=10.24, dpi=200, panels=tuple(BOX))` |
| laminar organisation | `cortexkit.laminar` | 1999 x 2048 | a–g: spatial maps, ridgelines and violins by cortical depth | `laminar.compose(cells, cfg, width=W/200, dpi=200, panel=None, auto=False)` |
| depth-resolved expression | `cortexkit.expression` | 2048 x 1831 | a marker table, b weighted violins, c z-score maps, d–e layer heatmaps, f schematic, g paired abundance, h dotplot | `expression.compose(cells, cfg, width=10.24, dpi=200, panel=None)` |

Package-level helpers (`from figlib import cortexkit as ck`):

- `ck.demo_data(name, seed=42, n=None)`: synthetic inputs generated in memory (atlas: `(cells, markers, links, cfg)`, 420,000 cells unless `n`; laminar and expression: `(cells, cfg)`). No data files are shipped.
- `ck.read(name, folder)`: read a `--data` folder. `ck.demo_<name>.write(folder)` writes the demo in that layout as a starting template.
- `ck.figure(name, data=None, panel=None, width=None, dpi=200, workflow=None, estimate=False)`: compose one page (demo data by default).
- `ck.save(fig, path, name, panel=None, dpi=None)`: one file through the module's own `save()` (`pdf.fonttype` 42, SVG text kept as text, crop to `panel`). `ck.save_all(fig, stem, name, formats=("pdf", "png"))` writes `stem.pdf` + `stem.png` like `figlib.save`.
- Fonts: Arial, then Liberation Sans, then DejaVu Sans. Text sizes scale with page width (at the default width 20 design units are about 7 pt). Dense points and heatmaps are rasterized; text, lines and legends stay vector.

### Input tables

**atlas** (folder: `cells.csv[.gz]`, `markers.csv`, `links.csv`, `style.json`)

| Table | Columns |
|---|---|
| cells | `u`, `v` precomputed UMAP (v up); `type` H2 label; `row`, `col` spatial grid labels; `x`, `y` µm (y down), blank for embedding-only cells |
| markers | complete grid of `type`, `gene`, `pct` (0–100, dot area), `mean` (colour); gene order = first appearance |
| links | index `type`, one column per reference group; nonnegative counts or weights, each row normalised to 1 |
| cfg (`style.json`) | `classes` (H1 colours), `types` (class -> {H2: colour}), `order` (rows of e, f), `rows`, `cols` (1–4), `borders`, `layers`; optional `labels`, `leaders`, `tiles` (`width_um`, `center_um`, `bounds`, `size`), `heights`, `bar_um`, `expression_range`, `expression_ticks`, `reference_colors`, `umap_size`, `umap_alpha`, `spatial_size`, `workflow` (string replacements in the schematic) |

Panel a is the editable schematic by default; `workflow=` takes a callable `(ax, cfg)` or a path to your own unlettered PNG/JPEG (2048 x 707 or a multiple).

**laminar** (folder: `cells.csv[.gz]`, `laminar.json`): one row per cell with `sample` (key into `cfg["samples"]`), `subtype` (H3; unselected subtypes are grey), `x`, `y` (µm, right and down), `cd` (cortical depth, 0 deep to 1 superficial; blank outside the plate). cfg: `series`, `comparison`, `last`, `samples` (per sample `stage`, `area`, `view` [left, top, width µm], `layers` superficial to deep, descending `bounds`, `markers` for bound estimation, optional `arrows`), `groups` and `colors` (each keyed `mature`, `young`, `et`, `deep`, `upper`, `inter`), `bar_um`, `titles`, `marker_title`, `bandwidth`, `violin_bandwidth`. `auto=True` (CLI `--estimate`) replaces layer bounds with midpoints between smoothed marker peaks, for exploration only; `laminar.prepare(cells, cfg, auto=True)[1]["samples"]` returns them.

**expression** (folder: `cells.csv[.gz]`, `expression.json`): one row per cell with `sample`, `stage`, `area`, `layer`, `cell_class`, `subtype`, `x`, `y` (µm), `cd` (1 superficial to 0 deep), `tangent` (0–1 across the section), `depth` (from the surface inward), optional `plot_depth`, and one nonnegative numeric column per gene in `expression.genes(cfg)`. cfg: `stages`, `areas`, `layers`, `genes`, `violins`, `dot_genes`, `dot_areas`, `dot_labels`, `dot_stages`, `eligible`, `focus`, `pairs`, `regions`, `region_labels`, `selected`, `table`, `codes`, `annotations`, `arrows`, `guides`, `highlights`, `bandwidth`, `zrange`, `bar_um`, `adult_title`, `fetal_title` (the demo config shows every key). The numbers behind the panels are exposed: `weighted_profile`, `zscore`, `summary` (replicate means per layer), `abundance`, `dot_stats` (mean and percent expressing).

### AnnData bridge

No clustering, depth estimation or reference mapping is done; supply them in `obs`/`obsm`.

- atlas: `bridge.from_anndata(adata, genes, cell_type=, row=, col=, reference=, umap="X_umap", spatial="spatial", um_per_unit=1, layer=None) -> (cells, markers, links)`; `bridge.style(cells, hierarchy, bar_um=500) -> cfg`.
- laminar: `laminar.from_anndata(adata, sample=, subtype=, cd=, spatial=, um_per_unit=1.0) -> cells`.
- expression: `expression.from_anndata(adata, cfg, columns={...}, spatial=, um_per_unit=1, layer=None) -> cells` (densifies only the requested genes).

### Command line

```sh
python -m figlib.cortexkit atlas|laminar|expression --out file.pdf [--data folder] [--panel x] [--dpi n]
    [--width inches] [--workflow my.png] [--estimate] [--write-demo folder]
```

Without `--data` the seed-42 demo is generated in memory. The output suffix (`.pdf`, `.png`, `.svg`) sets the format.

### Why no R twin

The R/Python parity rule covers panels (sections 3–5). CortexKit pages are whole-page layouts in absolute coordinates, tuned to one paper's single-cell/spatial atlas look, with hundreds of thousands of rasterized points; a second implementation in ggplot2 would be a separate figure, not a twin. R users call it through reticulate (`ck <- reticulate::import("figlib.cortexkit")`) or the command line above. Gallery: `figlib/gallery/python/natneuro/cortexkit_{atlas,laminar,expression}.png`, built by `figlib/python/make_gallery.py`.
