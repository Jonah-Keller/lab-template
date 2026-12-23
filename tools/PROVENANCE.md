# Provenance: where template files came from

Files in this repo that were copied or adapted from the lab's projects. `tools/sync_from_sources.sh` reads the table below (keep its format: one row per file, four columns), compares each file with its source and reports drift.

- **copy**: the template file is the source plus a provenance header (and, where noted, names of people removed). `--apply` refreshes it from the source.
- **adapted**: rewritten from the source (generalised, both languages, house conventions). Drift is reported (the source changed after the adoption date) for a human to port by hand; `--apply` never touches it.
- **pattern**: the source shaped the design; no code was copied. Listed so the owner knows where to look.

Paths starting `~/` are on the owner's machine. Never copy data, results or names of real people from a source.

| Template file | Source | Mode | Date |
|---|---|---|---|
| `stats/R/style_flextable.R` | `~/labkit/R/style_flextable.R` | copy | 2026-12-03 |
| `stats/python/labstats/multiplicity.py` | `~/KundishoraLab/pten-organoid/analysis/lib/stats.py` | adapted | 2026-12-03 |
| `stats/R/multiplicity.R` | `~/KundishoraLab/pten-organoid/analysis/lib/stats.py` | adapted | 2026-12-03 |
| `stats/python/labstats/cox.py` | `~/ELab/gcSVD_public_staging/analysis/helpers/ukb_cox.py` | adapted | 2026-12-03 |
| `stats/R/cox.R` | `~/NeuroVERT/MMD/code/utils/modeling.R` | adapted | 2026-12-03 |
| `stats/R/cox.R` | `~/labkit/R/trinetx.R` | adapted | 2026-12-03 |
| `stats/python/labstats/psm.py` | `~/ELab/gcSVD_public_staging/analysis/helpers/psm_matching.py` | adapted | 2026-12-03 |
| `stats/R/psm.R` | `~/labkit/R/trinetx.R` | adapted | 2026-12-03 |
| `stats/python/labstats/sensitivity.py` | `~/ELab/gcSVD_public_staging/analysis/helpers/sensitivity_ladder.py` | adapted | 2026-12-03 |
| `stats/R/sensitivity.R` | `~/ELab/gcSVD_public_staging/analysis/helpers/sensitivity_ladder.py` | adapted | 2026-12-03 |
| `stats/python/labstats/regression.py` | `~/ELab/thromboinflammation/Analysis/scripts/helpers/python/general/helper_regression.py` | adapted | 2026-12-03 |
| `stats/python/labstats/table_one.py` | `~/NeuroVERT/MMD/code/tables/table_one.R` | pattern | 2026-12-03 |
| `stats/R/table_one.R` | `~/NeuroVERT/MMD/code/tables/table_one.R` | pattern | 2026-12-03 |
| `stats/R/manifest.R` | `~/NeuroVERT/gbm-testosterone/analysis/clinical/03_render/helpers` | pattern | 2026-12-03 |
| `template/.claude/hooks/guard_sensitive_paths.py` | `~/ELab/BioMe-APOE-Tau/.claude/hooks/egress_context_guard.py` | pattern | 2026-12-03 |
| `template/.claude/hooks/guard_figure_save.py` | `~/ELab/BioMe-APOE-Tau/.claude/hooks/egress_context_guard.py` | pattern | 2026-12-03 |
| `template/REGENERATE.sh` | `~/KundishoraLab/brain-avm/genotype-phenotype/REGENERATE.sh` | pattern | 2026-12-03 |
| `template/analysis/lib/paths.py` | `~/KundishoraLab/brain-avm/genotype-phenotype/analysis/helper_scripts/paths.py` | pattern | 2026-12-03 |
| `template/CLAUDE.md.jinja` | `~/KundishoraLab/brain-avm/genotype-phenotype/CLAUDE.md` | pattern | 2026-12-03 |
| `template/config/study.yaml.jinja` | `~/NeuroVERT/trinetx-cohort-template/study.yaml` | pattern | 2026-12-03 |
| `figlib/python/figlib/cortexkit/atlas.py` | `~/KundishoraLab/merscope-cortical-transplant/CortexKit/atlas.py` | adapted | 2026-12-18 |
| `figlib/python/figlib/cortexkit/laminar.py` | `~/KundishoraLab/merscope-cortical-transplant/CortexKit/laminar.py` | adapted | 2026-12-18 |
| `figlib/python/figlib/cortexkit/expression.py` | `~/KundishoraLab/merscope-cortical-transplant/CortexKit/expression.py` | adapted | 2026-12-18 |
| `figlib/python/figlib/cortexkit/bridge.py` | `~/KundishoraLab/merscope-cortical-transplant/CortexKit/bridge.py` | adapted | 2026-12-18 |
| `figlib/python/figlib/cortexkit/demo_atlas.py` | `~/KundishoraLab/merscope-cortical-transplant/CortexKit/demo.py` | adapted | 2026-12-18 |
| `figlib/python/figlib/cortexkit/demo_laminar.py` | `~/KundishoraLab/merscope-cortical-transplant/CortexKit/demo2.py` | adapted | 2026-12-18 |
| `figlib/python/figlib/cortexkit/demo_expression.py` | `~/KundishoraLab/merscope-cortical-transplant/CortexKit/demo3.py` | adapted | 2026-12-18 |
| `figlib/python/figlib/cortexkit/README.md` | `~/KundishoraLab/merscope-cortical-transplant/CortexKit/README.md` | adapted | 2026-12-18 |
| `figlib/python/figlib/panels/cells.py` | `~/ELab/CADASIL-principal/analysis/figure1_signature/11-principal/53_fig2_scrna_slots.py` | adapted | 2026-12-22 |
| `figlib/R/R/panels_cells.R` | `~/ELab/CADASIL-principal/analysis/figure1_signature/11-principal/53_fig2_scrna_slots.py` | adapted | 2026-12-22 |
| `figlib/python/figlib/panels/cells.py` | `~/ELab/CADASIL-principal/analysis/helpers/pathway_dotplot.py` | adapted | 2026-12-22 |
| `figlib/R/R/panels_cells.R` | `~/ELab/CADASIL-principal/analysis/helpers/pathway_dotplot.py` | adapted | 2026-12-22 |
| `figlib/python/figlib/panels/cells.py` | `~/ELab/CADASIL-principal/analysis/helpers/umap_style.py` | adapted | 2026-12-22 |
| `figlib/R/R/panels_cells.R` | `~/ELab/CADASIL-principal/analysis/helpers/umap_style.py` | adapted | 2026-12-22 |
| `figlib/python/figlib/panels/ranked.py` | `~/ELab/CADASIL-principal/analysis/figure2_brain_corroboration/02-scrnaseq/18_figure3_local.R` | adapted | 2026-12-22 |
| `figlib/R/R/panels_ranked.R` | `~/ELab/CADASIL-principal/analysis/figure2_brain_corroboration/02-scrnaseq/18_figure3_local.R` | adapted | 2026-12-22 |
| `figlib/python/figlib/panels/ranked.py` | `~/ELab/CADASIL-principal/analysis/ukb/04_gwas_mr/03_visualize_gwas.py` | adapted | 2026-12-22 |
| `figlib/R/R/panels_ranked.R` | `~/ELab/CADASIL-principal/analysis/ukb/04_gwas_mr/03_visualize_gwas.py` | adapted | 2026-12-22 |
| `figlib/python/figlib/panels/links.py` | `~/ELab/CADASIL-principal/analysis/figure1_signature/03-biological-annotation/ppi_helpers/ppi_network_plots.py` | adapted | 2026-12-22 |
| `figlib/R/R/panels_links.R` | `~/ELab/CADASIL-principal/analysis/figure1_signature/03-biological-annotation/ppi_helpers/ppi_network_plots.py` | adapted | 2026-12-22 |
| `figlib/python/figlib/panels/links.py` | `~/ELab/CADASIL-principal/analysis/figure1_signature/11-principal/90_ismms_run_cohort_upset.py` | adapted | 2026-12-22 |
| `figlib/R/R/panels_links.R` | `~/ELab/CADASIL-principal/analysis/figure1_signature/11-principal/90_ismms_run_cohort_upset.py` | adapted | 2026-12-22 |
| `figlib/python/figlib/panels/links.py` | `~/ELab/CADASIL-principal/analysis/figure1_signature/03-biological-annotation/10_tf_hierarchy.py` | adapted | 2026-12-22 |
| `figlib/R/R/panels_links.R` | `~/ELab/CADASIL-principal/analysis/figure1_signature/03-biological-annotation/10_tf_hierarchy.py` | adapted | 2026-12-22 |
| `figlib/python/tests/test_cortexkit.py` | `~/KundishoraLab/merscope-cortical-transplant/CortexKit/test_kit.py` | adapted | 2026-12-18 |
| `figlib/python/tests/test_cortexkit.py` | `~/KundishoraLab/merscope-cortical-transplant/CortexKit/test_laminar.py` | adapted | 2026-12-18 |
| `figlib/python/tests/test_cortexkit.py` | `~/KundishoraLab/merscope-cortical-transplant/CortexKit/test_expression.py` | adapted | 2026-12-18 |

Not taken on purpose: the TriNetX/Cosmos SQL helpers in `~/labkit/R/trinetx.R` (`dated_concept_sql`, covariate windows) are data-source specific; a TriNetX project should start from `~/NeuroVERT/trinetx-cohort-template/` or sync labkit.

Other agents' parts (figlib, journals, tools/manuscript) keep their provenance in their own file headers.
