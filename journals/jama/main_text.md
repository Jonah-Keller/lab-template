<!--
JAMA ORIGINAL INVESTIGATION: MAIN TEXT  ->  manuscript/submission/main_text.docx
Build: python tools/manuscript/build_manuscript.py --project .

How this file works
- Every number comes from results/stats_manifest.yaml through {{ stat("key") }}; never type a result.
  A key the manifest lacks stops the build.
- Figures/tables by id: {{ fig("primary_outcome") }} -> "Figure 1"; {{ sfig("cohort_flow") }} -> "eFigure 1
  in Supplement 1" needs the words "in Supplement 1" after it, which JAMA requires at every citation.
- References: [@bibkey]; AMA style, superscript numbers in order of first citation.
- {{UPPER_CASE}} is a fill-by-hand placeholder, printed highlighted until replaced.
- Key Points sit on the title page (main_materials.md), not here.

JAMA style the builder does NOT fix for you (from NeuroVERT/trinetx-cohort-template/manuscript)
- Limits: abstract <=350 words; main text (Introduction-Discussion) <=3000 words; <=5 tables + figures;
  50-75 references. Key Points <=100 words.
- P values: "P < .001", "P = .04" (no leading zero; the formatter does this). CI: "1.23 (95% CI, 0.98-1.54)".
- Name the reporting guideline (STROBE, CONSORT ...) in Methods and upload its checklist.
- Methods must say how race and ethnicity were determined and why they were included, if reported.
- Observational designs: "associated with", never "reduced", "caused", "effect of".
- Discussion ends with a "Limitations" subsection and a "Conclusions" subsection.
-->

**{{ meta("title") }}**

## Abstract

<!-- count:abstract -->
**Importance** {{IMPORTANCE: why the question matters, one or two sentences.}}

**Objective** To determine whether {{EXPOSURE}} is associated with {{PRIMARY_OUTCOME}}.

**Design, Setting, and Participants** {{DESIGN}} of {{ stat("n_participants") }} participants at {{N_CENTERS}} centers, with a median follow-up of {{ stat("followup_median") }}.

**Exposures** {{EXPOSURE_DEFINITION}}

**Main Outcomes and Measures** {{PRIMARY_OUTCOME_DEFINITION}}

**Results** Among {{ stat("n_participants") }} participants (mean age, {{ stat("age_mean") }} years), the primary outcome occurred in {{ stat("primary_events") }}. {{EXPOSURE}} was associated with a lower risk of the primary outcome (hazard ratio, {{ stat("primary_hr", "est") }}; 95% CI, {{ stat("primary_hr", "ci") }}; {{ stat("primary_p") }}).

**Conclusions and Relevance** {{CONCLUSIONS_AND_RELEVANCE: what the association means; no causal language.}}
<!-- /count:abstract -->

{{ pagebreak() }}

<!-- count:body -->
## Introduction

<!-- Three short paragraphs: the problem; the rationale; the gap and the question. -->

{{INTRODUCTION_PROBLEM}} [@example2021cohort]

{{INTRODUCTION_GAP_AND_QUESTION}}

## Methods

### Study Design and Data Source

{{STUDY_DESIGN}} {{ meta("ethics") }} This study followed the {{ meta("reporting_guideline") }} reporting guideline.

### Participants

{{ELIGIBILITY}}

### Exposures and Outcomes

{{EXPOSURE_AND_OUTCOME_DEFINITIONS}}

### Statistical Analysis

<!-- Models, covariates, missing data, sensitivity analyses; "Two-sided P < .05 was considered
statistically significant"; software and versions. Extra detail goes to eMethods in Supplement 1. -->

{{STATISTICAL_METHODS}} Additional details are in the eMethods in {{ journal("labels.supplement") }}.

## Results

A total of {{ stat("n_participants") }} participants were included ({{ sfig("cohort_flow") }} in {{ journal("labels.supplement") }}); baseline characteristics are shown in {{ tab("baseline") }}.

The primary outcome occurred in {{ stat("primary_events") }} participants ({{ fig("primary_outcome") }}). {{EXPOSURE}} was associated with a lower risk of the primary outcome (hazard ratio, {{ stat("primary_hr", "est") }}; 95% CI, {{ stat("primary_hr", "ci") }}; {{ stat("primary_p") }}). For the secondary outcome, the hazard ratio was {{SECONDARY_HR_FROM_MANIFEST}}. Findings were consistent in sensitivity analyses ({{ stab("sensitivity") }} in {{ journal("labels.supplement") }}).

## Discussion

{{DISCUSSION_PRINCIPAL_FINDING}} [@example2019trial]

{{DISCUSSION_PRIOR_WORK_AND_MECHANISM}}

### Limitations

{{LIMITATIONS}}

## Conclusions

{{CONCLUSIONS}}
<!-- /count:body -->

{{ pagebreak() }}

## Article Information

<!-- JAMA's Article Information block. Funding and conflicts come from metadata.yaml. -->

**Accepted for Publication:** {{LEAVE_BLANK_FOR_EDITORS}}

**Corresponding Author:** {{ corresponding() }}

**Author Contributions:** {{ meta("author_contributions") }}

**Conflict of Interest Disclosures:** {{ meta("conflicts") }}

**Funding/Support:** {{ meta("funding") }}

**Role of the Funder/Sponsor:** {{ meta("role_of_funder") }}

**Data Sharing Statement:** See Supplement 2.

**Additional Contributions:** {{ meta("acknowledgments") }}

{{ pagebreak() }}

## References

::: {#refs}
:::

{{ pagebreak() }}

## Figure Legends

{{ legend("primary_outcome") }}

{{ pagebreak() }}

## Tables

{{ table("baseline") }}
