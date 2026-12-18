# Onboarding: from a question to a submitted paper

For students starting a project in the lab. Read once, then keep it open. Claude Code knows all of this too; ask it when stuck.

## Day 1: set up (30 minutes)

1. Install the tools: `uv` (Python), R (4.3 or later), Claude Code, and copier: `uv tool install copier`.
2. Make the project: `copier copy --trust gh:Jonah-Keller/lab-template ~/projects/<short-name>`. Answer the questions; pick the journal you are aiming for (you can change it later with `copier update`).
3. `cd` into it. To work from anywhere (browser or the Claude phone app), run `./tools/cloud/go_remote.sh`: it makes the first commit, creates a private GitHub repository, and prints the claude.ai/code steps (details in the project's `docs/REMOTE.md`). Otherwise: `git init && git add . && git commit -m "Start from lab template"`. From now on, stage explicit paths (`git add analysis/03_primary/03_cox.py`), never `git add -A`, and never commit anything in `data/`.
4. Install packages (see the project README), then run the worked example: `./REGENERATE.sh --no-manuscript`. Open `results/` and look at what each stage wrote. Read `analysis/03_primary/03_cox.py` (or `.R`): this is the shape every script in your project will have.

## Week 1: the question and the plan (before touching outcomes)

5. Open Claude Code in the project (`claude`) and type `/plan-analysis`. Claude interviews you: the question and estimand, design (the "target trial" you are emulating), cohort rules, exposure and outcome definitions, confounders and the DAG, the primary model, multiple-testing families, the sensitivity ladder, and a precision check. You make the clinical choices; Claude proposes the statistical structure from `vendor/stats/PLAYBOOK.md`.
6. Result: `docs/analysis_plan.md` and an updated `config/study.yaml`. Anything marked `TO CONFIRM` goes to your PI. Agree the plan with the PI and date it **before** you look at outcome results. Changes after that are amendments, logged with a date.

Why: a plan written after seeing results is a story fitted to noise. Reviewers (and NEJM, which asks for the SAP) check this.

## Weeks 2-4: data and cohort

7. Put the source data in `data/raw/` (or point `data.raw_file` at it; never an absolute path in code). Set `data.use_demo: false`. Record where the data came from and the data-use agreement in `docs/decisions/`.
8. Set the small-cell threshold in `privacy.min_cell` from your data-use agreement (All of Us 20; TriNetX, Cosmos, CMS mask 1-10).
9. Adapt `analysis/01_cohort` to your data: derive variables, apply the inclusion rules from `config/study.yaml`, check the CONSORT counts. Claude will not look at patient rows (a hook blocks it); it writes scripts that print summaries. That is the point: identifiable data stay out of chat logs.
10. `/stats-check` on the cohort script. Then Table 1 (`02_table1`): look at the SMDs.

## Weeks 4-8: analysis

11. `03_primary`: the primary model exactly as planned. Check its assumptions (the script reports the proportional-hazards test; `/stats-check` walks the rest).
12. `05_supplement`: the sensitivity ladder and subgroups (interaction tests, exploratory, BH within the declared family), E-value.
13. Anything new: `/new-stage` (next number, never renumber; retired work goes to `analysis/_archive/<date>_<reason>/`). Each decision gets a short record in `docs/decisions/`.
14. Every number the paper will quote is written by a script to `results/stats_manifest.yaml` (`write_stats`). You never type a number into the manuscript.

## Figures

15. `/make-figure` for each claim: Claude picks the figlib panel (KM, forest, Grotta bars, love plot, volcano...), uses the journal's style, saves PDF + PNG through figlib (bare `ggsave`/`savefig` are blocked), and registers it in `manuscript/registry.yaml`. Statistics go in the legend, not on the plot.

## Writing

16. The skeleton for your journal is in `manuscript/source/` (`main_text.md`, `main_materials.md`, `appendix.md`, `cover_letter.md`); fill `manuscript/metadata.yaml` (title, authors, declarations). Write in Markdown. Numbers: `{{ stat("primary_hr") }}`; figures: `{{ fig("primary_outcome") }}`; references: `[@key]` from `manuscript/references.bib`. The guidance comments in the skeleton say what each section needs for that journal.
17. `/build-manuscript`: checks for typed numbers, missing keys, limits (words, abstract, display items, references) and builds the Word files in `manuscript/submission/`.
18. `/reviewer-pass`: Claude reads the paper as a clinical reviewer and a statistical editor and walks the reporting checklist (STROBE/RECORD for cohorts, CONSORT for trial secondary analyses, TRIPOD+AI for prediction). Fix, rebuild, send to the PI.

## Submission

19. `./REGENERATE.sh` from scratch must reproduce every number, table and figure. Then build with `--strict --final` (no placeholders, limits met).
20. Upload the SAP (`docs/analysis_plan.md`) and the checklist where the journal asks. Tag the commit you submitted (`git tag submitted-<journal>-<date>`).

## When something in `vendor/` is wrong

Do not edit it (the next update overwrites it). Tell the template owner; after the fix, `copier update --trust` brings it in.

## House rules in one place

Plan before fitting. `config/study.yaml` is the single source of truth. Reuse `vendor/stats` and `vendor/figlib` before writing code. Seed 42. Declare testing families before fitting; BH within families. Numbers come from the manifest. Figures through figlib. Never edit generated files (`results/`, `vendor/`, `manuscript/submission/`). No absolute paths. No patient rows in chat; mask small counts; `_private_phi/` and `.env` are never opened. Commit explicit paths, never data.
