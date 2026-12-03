---
name: new-stage
description: Add a numbered analysis stage the lab's way - next free number (never renumber), analysis/NN_name/ with a script in the project's language that reads data or earlier results through the path helpers and writes results/NN_name/ and a stats-manifest section, plus registry and REGENERATE checks. Use when a new analysis, table or figure set is needed that does not belong in an existing stage.
---

# Add a numbered stage

## Decide first

- Does it belong in an existing stage? A new sensitivity analysis goes in `05_supplement`; a new figure in `04_figures`. Add a script there (`05b_landmark.py`) rather than a stage, unless it is a separate step with its own inputs and outputs.
- Is a helper already available? Check `vendor/stats/` (and its PLAYBOOK) and `vendor/figlib/` before writing code. Reusable functions over ~100 lines go in `analysis/lib/`, not inline.

## Create it

1. **Number**: next free two-digit prefix after the highest in `analysis/` (`ls analysis`). Never renumber existing stages; retired work moves to `analysis/_archive/<YYYY-MM-DD>_<reason>/`.
2. **Folder and script**: `analysis/NN_short_name/NN_short_name.py` (or `.R`, matching `pipeline.language`; both only if the project keeps parity). Copy the header pattern from an existing stage:
   - docstring/comment: purpose, **Reads**, **Writes**, testing family used.
   - Python: `import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))` then `from lib.paths import ...`. R: `source(here::here("analysis/lib/paths.R"))`, `load_stats()`.
   - `cfg = study()`, `seed_everything()`, `out = stage_results(__file__)` / `stage_results("NN_short_name")`.
3. **Config, not constants**: anything study-specific (variables, cut-points, windows) goes in `config/study.yaml`; read it from `cfg`. Declare any new testing family there before fitting.
4. **Outputs**: aggregate tables to `results/NN_short_name/`; patient-level intermediates only to `data/interim/` or `data/processed/`. Numbers for the paper via `write_stats("<section>", {...}, source=__file__)` with a new section name. Figures via figlib save only.
5. **Privacy**: print aggregates only; mask counts with `mask_count` / `suppress_small`.
6. **Register** new figures/tables in `manuscript/registry.yaml` with `producer:` pointing at the script.
7. **Run**: `./REGENERATE.sh --only NN`, then the full `./REGENERATE.sh --no-manuscript` to confirm order and dependencies.
8. **Document**: one line in `analysis/README.md` (stage table) and, if a choice was made, a decision record in `docs/decisions/`.
