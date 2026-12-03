# Architecture

How the template's parts fit together, and the three file formats that connect them.

## The pieces

```
lab-template/ (this repo, owned by the PI)
│
├── copier.yml ──────────── questions: project_name, slug, pi, student, lab,
│                           journal, languages, study_design, data_source
├── template/ ──────────────► rendered into the student's project (copier copy / update)
│
├── figlib/       ─┐
├── stats/         │  vendored into the project by template/vendor/sync.sh
├── tools/manuscript/  (copier _task, runs after every copy and update)
└── journals/<j>/ ─┘
        │
        ▼
my-project/ (the student's repo)
├── config/study.yaml ─────── single source of truth: question, variables, covariates,
│                             testing families, sensitivity ladder, seed 42, journal, privacy
├── analysis/
│   ├── lib/paths.{py,R} ──── project root from config/study.yaml; puts vendor/ on the path
│   ├── 00_setup  01_cohort  02_table1  03_primary  04_figures  05_supplement  NN_...
│   │      │          │           │           │           │            │
│   │      ▼          ▼           ▼           ▼           ▼            ▼
├── data/raw (read-only) ──► data/processed/analysis_cohort.csv (patient level, gitignored)
├── results/NN_stage/  ───── aggregate tables, figures (pdf+png via figlib save)
├── results/stats_manifest.yaml ◄── every producer writes its section (write_stats)
├── manuscript/
│   ├── source/*.md  ◄─────── journal skeleton (copied once, then the student's)
│   ├── registry.yaml ─────── figures/tables: id -> file, title, legend
│   ├── metadata.yaml ─────── title page, authors, declarations
│   └── submission/*.docx ◄── vendor/manuscript/build_manuscript.py
├── vendor/  (generated)      figlib/ stats/ manuscript/ journals/<j>/ journals/_shared/ VERSION
├── .claude/  settings.json (hooks), hooks/*.py, skills/*/SKILL.md
└── REGENERATE.sh ─────────── stages in numeric order, number lint, manuscript build
```

Data flow for one number: `analysis/03_primary/03_cox.py` fits the model with `labstats.cox.cox_table` -> `write_stats("primary", {"hr": est_ci(...)})` writes `primary_hr: {est, lo, hi}` to `results/stats_manifest.yaml` -> `manuscript/source/main_text.md` says `{{ stat("primary_hr") }}` -> the builder formats it with figlib `fmt_est_ci` in the journal's style (NEJM "0.62 (0.47 to 0.82)").

## Contract 1: `results/stats_manifest.yaml`

Read by `tools/manuscript/build_manuscript.py`; written only by `write_stats()` (`stats/python/labstats/manifest.py`, `stats/R/manifest.R`).

```yaml
_producers:                         # bookkeeping, ignored by the builder
  primary: {source: analysis/03_primary/03_cox.py, keys: [primary_n, primary_hr, primary_p]}
n_participants: 400                 # integer -> "400"
followup_median: {text: "5.1 months (IQR, 2.0 to 9.8)"}   # verbatim
primary_hr: {est: 0.62, lo: 0.47, hi: 0.82}               # journal estimate + CI
primary_p: {value: 0.0008, type: p}                       # journal P style
age_mean: {value: 61.9, digits: 1}
n_treated: {n: 200, pct: 50.0, text: "200 (50.0%)"}      # parts via stat("n_treated", "pct")
n_excluded_1: {text: "<11"}                               # small-cell masked
```

- A producer owns a *section*. `write_stats(section, values)` writes `<section>_<name>` keys (or plain keys with `prefix=False`, for the names a journal skeleton cites such as `n_participants`), and on rerun removes exactly the keys it wrote last time. Two sections cannot write the same key.
- Entry helpers, same names in R and Python: `est_ci()`, `p_value()`, `value()`, `n_pct(min_cell=)`, `stat_text()`.
- Producers store raw values; the builder formats them. Producers never type a formatted number except in `stat_text`.

## Contract 2: `manuscript/registry.yaml`

Builder format (`journals/_shared/registry.yaml`): four lists, `figures`, `tables`, `supplementary_figures`, `supplementary_tables`; each item `{id, title, file, legend | note}`; list position = number. The template adds `producer:` (ignored by the builder) so `/stats-check` and reviewers can trace a display item to its script. Figures are cited as `.png` (figlib save writes PDF and PNG).

## Contract 3: `config/study.yaml`

Keys the example stages read: `seed`, `journal`, `data.{use_demo, raw_file, id}`, `cohort.inclusion[{label, expr}]`, `exposure.{column, treated_level, label, reference_label}`, `outcome.{type, time, event, time_unit}`, `covariates.{minimal, full, labels, continuous, categorical, nonnormal}`, `primary_model.{kind, covariates}`, `testing.families.<name>.{method, members}`, `subgroups[{name, label, column, cut?, levels}]`, `sensitivity.{ladder[{name, method, covariates, description}], evalue}`, `privacy.{min_cell, phi_columns}`, `pipeline.language`. Adding a key: document it in the template's `study.yaml.jinja` comment, and read it in both languages.

## Claude Code layer (`template/.claude/`)

| Piece | Kind | What it enforces |
|---|---|---|
| `guard_sensitive_paths.py` | PreToolUse hook (Read, Grep, Glob, Bash, Edit, Write) | no `_private_phi/`, `.env`, `data/config.json`, credentials; no reading patient-level tables under `data/` into the conversation; `data/raw/` read-only |
| `guard_figure_save.py` | PreToolUse hook (Edit, Write) | no bare `ggsave(` / `plt.savefig(` / `fig.savefig(` outside `vendor/` |
| `after_edit_checks.py` | PostToolUse hook | warns on absolute paths; runs the manuscript number lint after an edit in `manuscript/source/` |
| `settings.json` `permissions.deny` | settings | belt and braces for `.env` and `_private_phi/` reads |
| skills | `plan-analysis`, `stats-check`, `make-figure`, `new-stage`, `build-manuscript`, `reviewer-pass` | the lab's workflow, as instructions Claude follows |
| `tools/check_manuscript_numbers.py` | lint (in `REGENERATE.sh` and the hook) | typed percentages, P values, HR/CI, decimals, counts in `manuscript/source/`; `stat()` keys missing from the manifest |

## Updating a project

`copier update --trust` re-renders `template/` with the stored answers (`.copier-answers.yml`), three-way merges into the student's files, then re-runs `vendor/sync.sh`, which replaces `vendor/` wholesale and adds only missing skeleton files to `manuscript/source/` (never overwrites the student's manuscript). `vendor/VERSION` records the template commit.
