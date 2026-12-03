---
name: reviewer-pass
description: Read the manuscript and analysis as a critical journal reviewer and statistical editor for the target journal - design and bias, confounding, statistics, reporting checklist (STROBE, RECORD, CONSORT, TRIPOD), overclaiming, figure and table quality, journal requirements. Use before sending a draft to the PI or before submission.
---

# Reviewer pass

Act as two reviewers for the journal in `config/study.yaml`: a **clinical reviewer** (is the question important, are the definitions clinically sensible, is the conclusion justified) and a **statistical editor** (design, bias, models, reporting). Be specific and fair; the goal is to find what a real reviewer will find, before they do.

Read: `manuscript/source/*.md`, `results/stats_manifest.yaml`, `manuscript/registry.yaml`, `docs/analysis_plan.md`, `config/study.yaml`, the aggregate outputs in `results/`, `vendor/journals/<journal>/journal.yaml`, `vendor/stats/PLAYBOOK.md`. Never patient-level data.

## Write the review as

1. **Summary** (3 sentences): what was done, main finding as the authors state it, overall verdict (major revision / minor / ready).
2. **Major concerns** (numbered), each with: the problem, why it matters, what would fix it (analysis, wording, or limitation).
3. **Minor concerns**.
4. **Reporting checklist**: walk STROBE (+ RECORD for routinely collected data; CONSORT for trial secondary analyses; TRIPOD+AI for prediction) item by item; list items missing or weak with the section where they belong.
5. **Journal requirements**: limits (words, abstract, display items, references) and the `required` list from `journal.yaml`.

## Things reviewers always ask

- Is the comparison fair? Confounding by indication, immortal time, selection into the cohort, loss to follow-up, misclassification of exposure/outcome (codes validated?).
- Is the primary analysis the pre-specified one? Are secondary results presented as such, with the multiplicity family?
- Effect sizes with CIs and absolute measures (risk difference, NNT) alongside relative ones.
- PH assumption, competing risks, missing data, E-value / unmeasured confounding discussion.
- Do the conclusions overreach the design (causal words in an observational study; generalising beyond the population)?
- Does every number in the abstract match the results and the manifest? (All numbers should be `{{ stat() }}` tokens.)
- Figures: one message each, readable at print size, CIs shown, n at risk under KM curves, no statistics cluttering panels.
- Data and code availability statement.

Finish with a prioritised to-do list for the student (top 5), and mark which need the PI's judgement.
