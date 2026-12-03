---
name: plan-analysis
description: Interview the student and turn their research question into docs/analysis_plan.md and config/study.yaml before any model is fitted - estimand, design, cohort, exposure and outcome definitions, confounders and DAG, primary model, multiple-testing families, sensitivity ladder, and a sample-size or precision check. Use at the start of a project, when the question changes, or when someone wants to fit a model and no plan exists.
---

# Plan the analysis (before fitting anything)

The plan is written **before** results exist, so that what the paper calls primary was chosen without seeing P values. Your job is to interview, not to decide for the student. Read `vendor/stats/PLAYBOOK.md` first; it is the decision guide.

## How to interview

- Ask **one topic at a time**, in the order below, with 2-4 concrete options where possible (use the AskUserQuestion tool if available). Offer your recommendation and why, then let the student choose.
- If the student does not know, say what you would pick, mark it `TO CONFIRM with <PI>` in the plan, and move on. Never fill a gap silently.
- Use their words for the clinical content; you supply the statistical structure.
- Do not look at outcome data while planning. You may count rows and check that variables exist with a script that prints aggregates only.

## Topics, in order

1. **Question and estimand.** One sentence in PICO(T) form. Then the estimand: population, treatment strategies compared, outcome, time horizon, summary measure (HR, risk difference at 1 year, OR, mean difference), and ATE vs ATT. Causal or predictive or descriptive? (If predictive, switch to PLAYBOOK section 12.)
2. **Design.** Cohort / case-control / cross-sectional / trial secondary. For observational causal questions, write the **target trial**: eligibility, time zero, treatment assignment, follow-up start and end, outcome, causal contrast. Flag immortal-time risk if exposure can start after time zero.
3. **Data source and cohort.** Source (from `config/study.yaml` `project.data_source`), date range, inclusion rules in order (each becomes a CONSORT box and a `cohort.inclusion` entry), exclusion reasons.
4. **Exposure and outcome definitions.** Exact codes or variables, ascertainment window, how missing is handled, outcome type (time-to-event, binary, ordinal such as mRS, continuous, count). Competing events? (death before re-bleed -> PLAYBOOK section 5).
5. **Confounders: draw the DAG.** List candidate variables; for each ask "does it cause the exposure? the outcome? is it caused by the exposure?" Keep confounders, drop mediators and colliders. Write the DAG as text (and as a `dagitty` string) in the plan. Minimal set and full set go to `covariates.minimal` / `covariates.full`.
6. **Primary model.** From the PLAYBOOK table for the outcome type. State the model, covariates, how continuous covariates enter (linear or spline), clustering, and the assumption checks (PH, linearity, events per variable).
7. **Multiple testing families.** Primary (one test, unadjusted). Each secondary family with method (BH by default) and members. Subgroups = interaction tests, exploratory. Write them to `testing.families` in `config/study.yaml`; code refuses undeclared families.
8. **Missing data.** Expected missingness per key variable; complete case or multiple imputation (PLAYBOOK section 9).
9. **Sensitivity ladder.** Start from the PLAYBOOK section 11 ladder; add design-specific ones (alternative definitions, landmark, negative control). Write `sensitivity.ladder`.
10. **Sample size / precision.** Cohort size and expected events -> minimum detectable effect at 80% power, or expected CI width; events per variable for the primary model. Write a short script for this in `analysis/00_setup/` if it needs computing.
11. **Reporting.** Checklist (STROBE/RECORD/CONSORT/TRIPOD) and target journal limits (`vendor/journals/<journal>/journal.yaml`).
12. **Privacy.** Data-use agreement small-cell threshold -> `privacy.min_cell`; PHI columns -> `privacy.phi_columns`.

## Outputs

- `docs/analysis_plan.md`: fill every section of the existing skeleton. Date it. Mark `TO CONFIRM` items.
- `config/study.yaml`: update question, cohort, exposure, outcome, covariates, primary_model, testing, sensitivity, subgroups, privacy. Keep it valid YAML (`python -c "import yaml; yaml.safe_load(open('config/study.yaml'))"`).
- `docs/decisions/NNNN-analysis-plan.md`: a short decision record (what was chosen, alternatives, why).
- End by listing the `TO CONFIRM` items for the student to take to the PI, and the next step (usually: adapt `analysis/01_cohort` to the real data).

Once results exist, any change to the plan is an amendment: add a dated "Amendments" entry saying what changed and whether it was before or after seeing outcome data.
