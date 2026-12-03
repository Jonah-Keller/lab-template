# analysis/

Numbered stages, run in order by `../REGENERATE.sh`. Outputs go to `results/<same folder name>/`. Stages are never renumbered; retired work moves to `_archive/<YYYY-MM-DD>_<reason>/`.

| Stage | Reads | Writes | Manifest section |
|---|---|---|---|
| `00_setup` | `config/study.yaml` | environment report; demo data to `data/raw/demo/` | |
| `01_cohort` | raw data | `data/processed/analysis_cohort.csv`, `results/01_cohort/consort.csv` | `cohort` |
| `02_table1` | analysis cohort | `results/02_table1/table1.csv` (+ `.docx` from R) | `baseline` |
| `03_primary` | analysis cohort | `results/03_primary/cox_models.csv` | `primary` |
| `04_figures` | cohort + results | `results/04_figures/fig1_consort`, `fig2_km` (pdf, png) | |
| `05_supplement` | analysis cohort, manifest | `sensitivity_ladder.csv`, `subgroups.csv` | `sensitivity` |
| `lib/` | | `paths.py`, `paths.R`: project root, study config, vendored libraries | |

The examples are written for the synthetic demo data (time-to-event, two groups). Adapt them to your study rather than starting from a blank file; add stages with `/new-stage`.

Every script starts the same way:

- Python: `import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))`, then `from lib.paths import study, data_path, stage_results, ...`
- R: `source(here::here("analysis/lib/paths.R"))`, then `load_stats()` and, for figures, `require_figlib()`
