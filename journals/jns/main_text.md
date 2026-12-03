<!--
JOURNAL OF NEUROSURGERY CLINICAL ARTICLE: MAIN TEXT  ->  manuscript/submission/main_text.docx
Build: python tools/manuscript/build_manuscript.py --project .

How this file works
- Every number comes from results/stats_manifest.yaml via {{ stat("key") }}; never type a result.
- Figures/tables by id ({{ fig("primary_outcome") }} -> "Figure 1"); supplementary items are
  "Figure S1" / "Table S1" in the Supplemental Data file.
- References: [@bibkey]; numbered in order of citation.
- {{UPPER_CASE}} = fill-by-hand placeholder, printed highlighted.

JNS conventions from the lab's JNS submissions (NeuroVERT/causal_ml/scripts/jns_final_pass.py,
build_jns_revision_package.py; the thrombectomy supply-cost manuscript). Verify on thejns.org:
- Title page (main_materials.md) carries: abstract word count, text word count, number of references,
  number of tables and/or figures, keywords, previous presentations.
- Abstract: OBJECTIVE / METHODS / RESULTS / CONCLUSIONS (limit recorded in the lab: 375 words).
- Text word count runs Introduction through Conclusions (limit recorded in the lab: 4000 words).
- End matter AFTER Conclusions, in this order: Disclosures, Funding, Author Contributions (JNS categories:
  Conception and design; Acquisition of data; Analysis and interpretation of data; Drafting the article;
  Critically revising the article; Reviewed submitted version of manuscript; Approved the final version
  of the manuscript on behalf of all authors; Statistical analysis; Administrative/technical/material
  support; Study supervision).
- Lowercase p: "p < 0.001", "p = 0.04" (the formatter does this). CI: "1.23 (95% CI 0.98-1.54)".
- Figures are uploaded as separate high-resolution files; only their legends live in this file.
  Main tables go in one separate Tables file (main_materials.docx here), one per page.
- Responses to reviewers cite manuscript line numbers, so line numbering is on.
-->

**{{ meta("title") }}**

## ABSTRACT

<!-- count:abstract -->
**OBJECTIVE** {{OBJECTIVE: the question, one or two sentences.}}

**METHODS** {{DESIGN}} of {{ stat("n_participants") }} patients treated at {{N_CENTERS}} centers. {{METHODS_OUTCOMES_AND_ANALYSIS}}

**RESULTS** Over a median follow-up of {{ stat("followup_median") }}, the primary outcome occurred in {{ stat("primary_events") }} patients. {{EXPOSURE}} was associated with a lower risk of the primary outcome (HR {{ stat("primary_hr", "est") }}, 95% CI {{ stat("primary_hr", "ci") }}, {{ stat("primary_p") }}).

**CONCLUSIONS** {{CONCLUSIONS}}
<!-- /count:abstract -->

**KEYWORDS** {{ meta("keywords") }}

**ABBREVIATIONS** {{ABBREVIATIONS: e.g. HR = hazard ratio; IQR = interquartile range.}}

{{ pagebreak() }}

<!-- count:body -->
## Introduction

{{INTRODUCTION_PROBLEM}} [@example2021cohort]

{{INTRODUCTION_GAP_AND_AIM}}

## Methods

### Patient Selection

{{PATIENT_SELECTION}} {{ meta("ethics") }}

### Data Collection

{{DATA_COLLECTION}}

### Statistical Analysis

{{STATISTICAL_METHODS}}

## Results

### Patient Characteristics

A total of {{ stat("n_participants") }} patients were included ({{ sfig("cohort_flow") }}); mean age was {{ stat("age_mean") }} years ({{ tab("baseline") }}).

### Primary Outcome

The primary outcome occurred in {{ stat("primary_events") }} patients ({{ fig("primary_outcome") }}). {{EXPOSURE}} was associated with a lower risk (HR {{ stat("primary_hr", "est") }}, 95% CI {{ stat("primary_hr", "ci") }}, {{ stat("primary_p") }}); the secondary outcome HR was {{SECONDARY_HR_FROM_MANIFEST}}. Sensitivity analyses are shown in {{ stab("sensitivity") }}.

## Discussion

{{DISCUSSION_PRINCIPAL_FINDING}} [@example2019trial]

{{DISCUSSION_CONTEXT}}

### Limitations

{{LIMITATIONS}}

## Conclusions

{{CONCLUSIONS}}
<!-- /count:body -->

## Disclosures

{{ meta("conflicts") }}

## Funding

{{ meta("funding") }}

## Author Contributions

{{ meta("author_contributions") }}

## Acknowledgments

{{ meta("acknowledgments") }}

{{ pagebreak() }}

## References

::: {#refs}
:::

{{ pagebreak() }}

## Figure Legends

{{ legend("primary_outcome") }}
