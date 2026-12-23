---
name: make-figure
description: Make a publication figure for a specific claim - choose the right figlib panel, apply the target journal's style, save through the figlib save helper (never bare ggsave or savefig), write the caption statistics to the manifest, and register the figure in manuscript/registry.yaml. Use whenever a figure or panel is requested or changed.
---

# Make a figure

## 1. Start from the claim

Ask (or infer from the plan) the one sentence the figure must support, e.g. "Treated patients had fewer events over 5 years". Then pick the panel:

| Claim | figlib panel (Python `figlib.panels.X` / R `fl_X`) |
|---|---|
| Survival / time to event by group | `km` (at-risk table; `cumulative_incidence=True` with competing risks) |
| Effect across subgroups or models | `forest` |
| Estimates with CI (few) | `estimates`, `bar_ci` |
| Distribution by group | `violin`, `boxdot` |
| Relationship of two continuous variables | `scatter_fit` |
| Dose-response | `spline` |
| mRS / ordinal shift | `grotta` |
| Change over time | `trajectory`, `dumbbell` |
| Covariate balance / PS overlap | `love`, `ps_mirror` |
| Many tests (proteins, genes) | `volcano`, `heatmap` |
| Cohort flow | `consort` |
| Discrimination of a risk model | `roc` (several scores in one panel, AUC in the legend) |
| Calibration of predicted risk | `calibration` |
| Marker genes by cell type, pathway or GSEA results | `dotplot`, `lollipop` |
| UMAP / t-SNE / PCA of cells or samples | `embedding` |
| Cells at their tissue position (Xenium, CosMx, Orion) | `spatial_map` |
| Protein or gene network | `network` |
| Who has which data; overlap of gene sets | `upset` (participants: `min_cell` = `privacy.min_cell`) |
| Flow between categories | `sankey` (participants: `min_cell` = `privacy.min_cell`) |
| GWAS or pQTL along the genome | `manhattan` |

The contract (arguments, defaults) is `vendor/figlib/FIGURE_API.md`; the code is in `vendor/figlib/`.

**Each journal draws with the figure code of the lab's own papers in that journal** (e.g. JAMA from the glp1-sah JAMA templates, Nature from gbm-testosterone and gotham). `panels.style_source()` / `fl_style_source()` lists, per panel, whether the journal's paper version or the shared layout is used and the source file. Whole multi-panel paper figures rebuilt on demo data are in `vendor/figlib/exemplars/<journal>__<paper>/` (`figure.py`, `figure.R`): copy their composition for a multi-panel figure. One worked call per panel is in `vendor/figlib/demo_data/examples.yaml`. Journal-only options (e.g. JAMA `hollow=`, Nature forest `summary=`) are in each function's docstring. Look at an existing example first (`analysis/04_figures/`). If no panel fits, say so and ask; do not hand-build a new style. For Nature Neuroscience (`natneuro`) single-cell or spatial atlas papers, the whole-page CortexKit figures (atlas, laminar, expression; Python only) are in `figlib.cortexkit`: contract in `vendor/figlib/FIGURE_API.md` section 7, usage in `vendor/figlib/python/figlib/cortexkit/README.md`.

## 2. Build it

- Python: `from lib.paths import require_figlib; fl = require_figlib()` (activates the journal in `config/study.yaml`), `fig, ax = fl.figure(layout="single"|"double", height_mm=...)`, panel with `ax=ax`, multi-panel with `fl.tag_panels(fig, axes)`.
- R: `require_figlib()`, then `fl_<panel>(...)`, multi-panel `fl_compose(list(p1, p2), ncol = 2)`.
- No hex colours, font sizes or widths in project code: they come from the journal profile.
- **No statistics on the panel** (except the NEJM KM P value via `show_p=`); they go in the caption.

## 3. Save it (the only way figures reach disk)

- Python: `fl.save(fig, out / "fig3_forest")`; R: `fl_save(p, file.path(out, "fig3_forest"), width = "double", height_mm = 120)`.
- `out` is `stage_results(__file__)` / `stage_results("04_figures")`, i.e. `results/04_figures/`. PDF + PNG are written.
- A hook blocks `ggsave(`, `plt.savefig(`, `fig.savefig(` outside `vendor/`.
- Do not open the PNG/PDF to check it unless the student asks; read the producer instead.

## 4. Caption numbers and registry

- Numbers in the legend (n, HR, P) come from the manifest: the producer writes them with `write_stats` (`est_ci`, `p_value`, `n_pct`), the legend cites `{{ stat("primary_hr") }}`.
- Add or update the entry in `manuscript/registry.yaml` (builder format; the list order is the figure number):

```yaml
figures:
  - id: subgroups                          # cite as {{ fig("subgroups") }}; place with {{ figure("subgroups") }}
    title: "Hazard ratios across subgroups."
    file: results/04_figures/fig3_forest.png   # figlib save writes .pdf and .png; Word embeds the .png
    producer: analysis/04_figures/04_figures.py
    legend: >
      Squares are hazard ratios and bars 95% confidence intervals; P values are for interaction.
supplementary_figures: []                  # same fields; cite with {{ sfig("id") }}
```

Never type "Figure 3": move the entry in the list to renumber.

## 5. Check

Run the stage (`./REGENERATE.sh --only 04`), confirm the files exist (`ls results/04_figures/`), and that the journal display-item limit (`vendor/journals/<journal>/journal.yaml` `limits.display_items`) is not exceeded by main figures + tables.
