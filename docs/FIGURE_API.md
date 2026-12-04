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

Each profile in `journals.yaml` holds: `font`, `base_size`, `title_size`, `tag_size`, `tag_case`, `line_width`, `widths_mm`, `max_height_mm`, `palette` (named, ordered: `primary, secondary, tertiary, quaternary, accent, neutral, light_neutral`), `ci_alpha`, `point_size`, `p_format` (`nejm`: "P<0.001 / P=0.04", `jama`: "P < .001 / P = .04", `jns`: "p < 0.001 / p = 0.04", `nature`: "P < 0.001 / P = 0.04"), `axis_style` (e.g. NEJM: open L axes, no grid), `save_formats` (default `[pdf, png]`, png at 600 dpi), `notes` (one line on what the journal asks for).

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

Python may add NEJM-only blocks from `nejm_plots` (broken y axis, "Difference at" brackets) under `figlib.nejm`.

## 3b. Each journal draws with its own papers' code

A panel call goes to the journal's own version when one exists: `figlib/python/figlib/styles/<journal>/` and `figlib/R/R/style_<journal>_*.R`, ported from the figure code of the lab's papers in that journal (see `docs/PORTING.md`). Otherwise it falls back to the shared layout. `panels.style_source()` / `fl_style_source()` list which version you get and the source file. The shared layouts stay reachable as `panels.shared["km"]` / `fl_km_shared()`. Whole multi-panel figures from the papers, rebuilt on demo data, are in `figlib/exemplars/<journal>__<paper>/`.

## 4. Composition and saving

- Python: `figlib.figure(layout="double", height_mm=120)` returns `(fig, axes)` on an mm grid; `figlib.tag_panels(fig, axes)` uses the profile's tag case; `figlib.save(fig, "results/04_figures/fig2_km")` writes pdf and png from `save_formats`.
- R: `fl_compose(list(p1, p2), ncol = 2)` uses patchwork with the profile's tag case; `fl_save(p, "results/04_figures/fig2_km", width = "double", height_mm = 120)`.
- Saving is the **only** place figures hit disk. No bare `ggsave` / `savefig` anywhere else (a hook checks this).
- PDF with embedded fonts (cairo_pdf in R, `pdf.fonttype=42` in Python).

## 5. Formatting helpers (both languages)

`fmt_p(p, journal=None)`, `fmt_est_ci(est, lo, hi, digits=2, journal=None)` (NEJM "1.23 (0.98 to 1.54)", JAMA "1.23 (95% CI, 0.98-1.54)", Nature/JNS "1.23 (95% CI 0.98–1.54)"), `fmt_n_pct(n, total, digits=1)`. Text output uses these, so manuscript numbers always match the journal style.

## 6. Demo data and gallery

`figlib/demo_data/` holds small **synthetic** CSVs (no real participants), written by `make_demo_data.py`: `survival`, `subgroups`, `continuous`, `group_means`, `diffexp`, `heatmap` (features x samples matrix), `balance`, `propensity`, `ordinal`, `trajectory`, `spline`, `consort`, `prediction`. `demo_data/examples.yaml` holds one worked call per panel and is read by **both** languages (Python `figlib.examples`, R `make_gallery.R`), so the R and Python gallery images come from the same call on the same data. Change a call there, never in one language. Both galleries render every panel × every journal into `figlib/gallery/{python,R}/<journal>/<panel>.png`, and `figlib/gallery/index.html` shows them side by side.
