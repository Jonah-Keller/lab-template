# figlib (R)

Journal-styled publication panels in one line. Same names, arguments and defaults as the Python
figlib; the contract is `docs/FIGURE_API.md`. Sizes, fonts, colours, P-value and CI styles all
come from `figlib/journals.yaml` (profiles `nejm`, `jama`, `jns`, `nature`).

## Quick start

```r
source("vendor/figlib/R/load.R")          # or figlib/R/load.R in this repo; no install needed
fl_use_journal("nejm")                    # active profile + default ggplot theme

surv <- read.csv("figlib/demo_data/survival.csv")
p <- fl_km(surv, time = "time", event = "event", group = "group", show_p = TRUE)
fl_save(p, "results/04_figures/fig2_km", width = "single", height_mm = 80)   # .pdf + .png

fig <- fl_compose(list(p, fl_forest(read.csv("figlib/demo_data/subgroups.csv"), n = "n",
                                    group = "group")), ncol = 1)
fl_save(fig, "results/04_figures/fig2", width = "double", height_mm = 170)

fmt_est_ci(0.76, 0.70, 0.83)   # "0.76 (0.70 to 0.83)" under NEJM
fmt_p(0.004)                   # "P=0.004" under NEJM, "P = .004" under JAMA
```

Install instead of sourcing: `R CMD INSTALL figlib/R`. The installed package finds
`journals.yaml` from `options(figlib.journals=)`, then env `FIGLIB_JOURNALS`, then by walking up
from the working directory (`figlib/journals.yaml` or `vendor/figlib/journals.yaml`).

`fl_save` is the only function that writes figures: PDF through `cairo_pdf` (embedded fonts,
en dashes survive) and PNG at the profile dpi (600). `width` is `"single"`, `"double"` or mm;
height defaults to 0.75 x width and is capped at the journal maximum.

## Panels

Every panel takes `data` (column names as strings), `journal = NULL` (active profile),
`palette = NULL`, `xlab`, `ylab`, `title`, and returns a ggplot (or a patchwork for KM with the
at-risk table, forest with text columns, spline with a histogram). Panels never print statistics,
except the KM log-rank P behind `show_p = TRUE`.

| Panel | Function | Key arguments | Demo data |
|---|---|---|---|
| Forest | `fl_forest` | `label, estimate, lower, upper, n, group, ref = 1, log = TRUE, favours, text_cols = TRUE` | subgroups.csv |
| Kaplan-Meier + at risk | `fl_km` | `time, event, group, at, ci, risk_table, cumulative_events, show_p, cumulative_incidence` | survival.csv |
| Violin + box + points | `fl_violin` | `x, y, points, box, paired_id` | continuous.csv |
| Box + dots | `fl_boxdot` | `x, y` | continuous.csv |
| Scatter + fit + CI | `fl_scatter_fit` | `x, y, group, method = "lm"/"loess", ci` | continuous.csv |
| Bar + error bars | `fl_bar_ci` | `x, estimate, lower, upper, group` | continuous.csv (means) |
| Dot-whisker estimates | `fl_estimates` | `label, estimate, lower, upper, group` | subgroups.csv |
| Dumbbell | `fl_dumbbell` | `label, value_a, value_b` | balance.csv |
| Volcano | `fl_volcano` | `effect, p, label, fdr, n_label = 10, thresholds = c(0.05, 1)` | diffexp.csv |
| Heatmap | `fl_heatmap` | `matrix, cluster_rows, cluster_cols, diverging` | diffexp.csv (derived) |
| Love plot | `fl_love` | `covariate, smd_before, smd_after, threshold = 0.1` | balance.csv |
| PS mirror histogram | `fl_ps_mirror` | `ps, treatment` | propensity.csv |
| Spline dose-response | `fl_spline` | `x, estimate, lower, upper, ref, hist` | spline.csv |
| Trajectory + CI band | `fl_trajectory` | `time, estimate, lower, upper, group` | trajectory.csv |
| Grotta bars | `fl_grotta` | `group, category, proportion` | ordinal.csv |
| CONSORT flow | `fl_consort` | `steps` (list of `list(label, n, excluded = list(list(reason, n)))`; `fl_consort_steps(df)` converts consort.csv) | consort.csv |
| Dot plot | `fl_dotplot` | `x, y, size, color, sig, diverging = TRUE` | markers.csv |
| Embedding (UMAP) | `fl_embedding` | `x, y, color, label = TRUE` | cells.csv |
| Spatial map | `fl_spatial_map` | `x, y, color, scale_bar, unit` | cells.csv |
| Lollipop | `fl_lollipop` | `label, value, size, sig, sort = TRUE` | enrichment.csv |
| Network | `fl_network` | `source, target, weight, nodes, node_color, layout = "circle"` | edges.csv |
| UpSet | `fl_upset` | `sets, n_max = 15, min_cell` | membership.csv |
| Sankey | `fl_sankey` | `stages, value, show_n = TRUE, min_cell` | flow.csv |
| Manhattan | `fl_manhattan` | `chrom, pos, p, label, gws = 5e-8, cap = 30` | gwas.csv |

Helpers: `fl_use_journal`, `fl_journal`, `fl_theme`, `fl_compose` (patchwork; tags A/B or a/b
from the profile), `fl_save`, `fmt_p`, `fmt_est_ci`, `fmt_n_pct`.

## Tests and gallery

```sh
Rscript figlib/R/tests/test_panels.R   # every panel x journal builds and saves; exact formatter strings
Rscript figlib/R/make_gallery.R        # figlib/gallery/R/<journal>/<panel>.png + composite.png
```

## Formatting rules (shared with Python)

- P: `<0.001` below 0.001; 3 decimals below 0.01; `>0.99` above 0.99; else 2 decimals.
  NEJM `P<0.001`/`P=0.04`; JAMA `P < .001`/`P = .04`; JNS `p < 0.001`; Nature `P < 0.001`.
- Estimate and CI: NEJM `1.23 (0.98 to 1.54)`; JAMA `1.23 (95% CI, 0.98-1.54)`; Nature and JNS
  `1.23 (95% CI 0.98–1.54)`. With a negative bound, JAMA/Nature/JNS use ` to ` instead of the dash.
- `fmt_n_pct(12, 40)` gives `12 (30.0%)`.
