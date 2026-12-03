# Porting a paper's figure code into figlib

figlib draws each journal's figures with **the code from papers the lab has published or submitted to that journal**. A panel with no journal version falls back to the shared layout, and the gallery shows which one you get.

## Where journal versions live

- **Python:** `figlib/python/figlib/styles/<journal>/`. Its `__init__.py` exports functions named exactly like the panels (`forest`, `km`, `violin`, ...), plus `SOURCES = {"km": "~/path/to/the/paper/file.py (function or lines)", ...}`. Put helpers in private modules (`_theme.py`, `_km.py`, ...).
- **R:** `figlib/R/R/style_<journal>_<topic>.R`. Each defines functions named `fl_<panel>_<journal>` and calls `.fl_register_source("<journal>", "<panel>", "~/path/to/source.R (function)")` at the top level. That function is defined in `R/00_registry.R`, which loads first.
- **Dispatch** (`panels/__init__.py`, `R/zz_dispatch.R`) routes `panels.km(..., journal="jama")` / `fl_km(..., journal = "jama")` to the journal version. Don't edit those files.

## Rules for a journal version

1. **Same call as the shared panel.** It accepts every argument in `docs/FIGURE_API.md` section 3 for that panel, with the same names and defaults, and must work when called with only `data=` and `journal=`. It may add optional journal-specific arguments, which `fl_<panel>()` / `panels.<panel>()` pass through, and it may ignore arguments that make no sense in that journal's design (say so in the docstring).
2. **Returns what the shared panel returns:** Python returns the main Axes (take `ax=None`, and create the figure with `figlib.figure` when it is None); R returns a ggplot or patchwork. No saving, no `plt.show()`.
3. **The paper's look, faithfully.** Port the paper's layout decisions: risk-table design, row striping, marker shapes and sizes, the scaling of square markers by weight, reference lines, the "Favours" annotation (or its absence), legend placement or direct labels, axis breaks, tick style, grid, fonts, colour assignments. Generalise only what must change (column names, number of groups, axis limits taken from the data). Keep the paper's constants when they are the style itself (e.g. "risk table rows are 2.8 mm"); move colours, font sizes and line widths into the journal's block in `figlib/journals.yaml` when they belong to the journal rather than to one panel.
4. **No real data, results, names or cohort details.** No study numbers, real labels (e.g. specific drug or gene names that identify the paper's results), people's names or paths to data. Use the generic demo data in `figlib/demo_data/`.
5. **Provenance.** Each file's header says `Ported from <path> (<function or lines>), 2026-12-03`, followed by what was changed.
6. **Statistics stay correct.** Keep the paper's estimator (e.g. KM with Greenwood CI, log-log limits) or call the shared helper (`figlib.panels.kaplan_meier`, `survival::survfit`). Don't invent statistics.
7. **Tests.** Add a test per ported panel in `figlib/python/tests/test_styles_<journal>.py` or `figlib/R/tests/test_styles_<journal>.R`. It renders from demo data, checks that the journal version was used (`style_source` / `fl_style_source` gives "journal"), and checks one structural feature that distinguishes it from the shared layout, such as the number of text artists in the risk table or the presence of the stripe patches.

## Paper exemplars

`figlib/exemplars/<journal>__<project>/` holds a short, runnable re-creation of one real figure from the paper (its composer script adapted to demo data and figlib calls), with a README naming the source composer. It shows students how a whole multi-panel figure is put together for that journal. The gallery shows its PNG output.
