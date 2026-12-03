---
name: stats-check
description: Review an analysis script or its results against the lab statistics playbook - assumptions (proportional hazards, linearity, events per variable), missing data, confounding and balance, multiplicity families, effect sizes with confidence intervals, small-cell suppression, reproducibility. Use after writing or changing an analysis stage, before numbers go into the manuscript, or when asked "is this right?".
---

# Statistics check

Review, do not rewrite. Produce a short report with **blocking** issues first, then **should fix**, then **notes**, each with file:line and the fix. Ask the student before changing code.

Inputs: the script(s) named by the user (default: the most recently changed stage in `analysis/`), `config/study.yaml`, `docs/analysis_plan.md`, `vendor/stats/PLAYBOOK.md`, and the aggregate outputs in `results/<stage>/`. Never open patient-level files; if you need a diagnostic, write or run a script that prints aggregates.

## Checklist

**Plan and design**
- [ ] The analysis matches `docs/analysis_plan.md` (outcome, model, covariates). Deviations are recorded as amendments.
- [ ] Time zero, eligibility and exposure assignment coincide (no immortal time). Exposure measured before outcome.
- [ ] Covariates are confounders from the DAG, not mediators or colliders.

**Model and assumptions** (PLAYBOOK sections 3-7)
- [ ] Model fits the outcome type (Cox for time-to-event, logistic for binary, proportional odds for mRS shift ...).
- [ ] Cox: PH checked (`ph_p` column; Schoenfeld). If P<0.05: stratify, time-varying effect, or RMST, and say so.
- [ ] Competing risks handled when a competing event can occur.
- [ ] Events per variable about 10 or more; otherwise fewer covariates, Firth, or penalisation.
- [ ] Continuous covariates: linearity checked or splines used. No unjustified dichotomising.
- [ ] Clustering (patients within sites, matched pairs, repeated measures) handled with robust SE or mixed model.
- [ ] Matching/weighting: estimand stated, balance shown as SMD (<0.1) before/after, unmatched count reported, extreme weights checked.

**Missing data**
- [ ] Missingness reported by variable and group. Analysed n shown in every table and figure.
- [ ] Complete case justified, or MI with the outcome in the imputation model.

**Multiplicity**
- [ ] Every family used in code is declared in `config/study.yaml` `testing.families` (code calls `require_family`).
- [ ] BH via `bh`/`bh_by`, inside the declared family only. Subgroups use interaction tests.
- [ ] No selective reporting: all members of a family appear in a table.

**Reporting**
- [ ] Effect sizes with 95% CI on the right scale (HR, OR, risk difference); not only P values.
- [ ] P values formatted by figlib `fmt_p` for the journal; no "P=0.000".
- [ ] Every number the paper uses is written to `results/stats_manifest.yaml` by the producer, and `tools/check_manuscript_numbers.py` passes.
- [ ] Counts below `privacy.min_cell` masked in every output (`suppress_small`, `mask_count`).

**Reproducibility and code**
- [ ] Seed from `study.yaml` (`seed_everything()`); no other seeds.
- [ ] Paths via `analysis/lib/paths.*`; no absolute paths; reads `data/`, writes `results/<stage>/`.
- [ ] Uses the lab helpers / established packages, not hand-rolled statistics.
- [ ] The stage runs alone: `./REGENERATE.sh --only NN`.

Finish with: the three most important fixes, and whether the numbers are ready for the manuscript (yes / not yet).
