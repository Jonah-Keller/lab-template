<!--
NEJM ORIGINAL ARTICLE: MAIN TEXT  ->  manuscript/submission/main_text.docx
Build: python tools/manuscript/build_manuscript.py --project .

How this file works
- Every number comes from results/stats_manifest.yaml through {{ stat("key") }}. Never type a result.
  If the analysis changes, rerun it, rebuild, and the text follows. A key the manifest lacks stops the build.
- Figures and tables are cited by id ({{ fig("primary_outcome") }} -> "Figure 1"); numbers come from the
  order in manuscript/registry.yaml. Cite them in numerical order.
- References: [@bibkey] from manuscript/references.bib; numbered in order of first citation.
- {{UPPER_CASE}} is a fill-by-hand placeholder; it prints highlighted until you replace it.
- Comments like this one are guidance and are never printed. Delete them as you go if you like.

NEJM style the builder does NOT fix for you (from the lab's NEJM build, NEJM_STYLE.md)
- Limits: abstract <=250 words in four labelled paragraphs; Introduction-Discussion <=2700 words;
  <=5 figures + tables in total; <=40 references.
- P values: P<0.001, P=0.04 (no spaces; two decimals above 0.01, three between 0.001 and 0.01). The
  manifest formatter does this; do not type P values.
- Measures of association to two decimals with 95% CIs, NEJM form "(hazard ratio, 0.78; 95% CI, 0.66 to
  0.92; P=0.003)": write {{ stat("key", "est") }} and {{ stat("key", "ci") }}; {{ stat("key") }} alone prints
  "0.78 (0.66 to 0.92)", useful where the measure is already named.
- Reserve "significant" for statistical significance. All P values two-sided (say so in Methods).
- Observational studies: no causal language; Discussion must address bias from unmeasured confounding.
- If proportional hazards fail, do not report hazard ratios (use RMST or time ratios).
- Abbreviations are discouraged; expand at first use in abstract and again in text.
- Supplementary items are "Table S1" / "Figure S1" in the Supplementary Appendix ({{ sfig() }}/{{ stab() }}).
-->

**{{ meta("title") }}**

## ABSTRACT

<!-- count:abstract -->
**BACKGROUND**

{{BACKGROUND_ONE_TO_TWO_SENTENCES: the clinical problem and what is unknown.}}

**METHODS**

We studied {{ stat("n_participants") }} participants at {{N_CENTERS}} centers {{METHODS_DESIGN_AND_PRIMARY_OUTCOME}}.

**RESULTS**

Over a median follow-up of {{ stat("followup_median") }}, the primary outcome occurred in {{ stat("primary_events") }} participants. {{EXPOSURE}} was associated with a lower risk of the primary outcome (hazard ratio, {{ stat("primary_hr", "est") }}; 95% confidence interval [CI], {{ stat("primary_hr", "ci") }}; {{ stat("primary_p") }}).

**CONCLUSIONS**

{{CONCLUSION_ONE_SENTENCE: no causal language for an observational design.}} (Funded by {{FUNDER_SHORT}}.)
<!-- /count:abstract -->

{{ pagebreak() }}

<!-- count:body -->
## INTRODUCTION

<!-- 2-3 short paragraphs: burden of the problem; what is known and the gap; the question and design in one sentence. -->

{{INTRODUCTION_PARAGRAPH_1}} [@example2021cohort]

{{INTRODUCTION_PARAGRAPH_2}}

## METHODS

### Study Design and Participants

<!-- Setting, dates, eligibility, ethics. The ethics sentence comes from metadata.yaml. -->

{{STUDY_DESIGN}} {{ meta("ethics") }} The study is reported according to the {{ meta("reporting_guideline") }} guideline.

### Exposures and Outcomes

{{EXPOSURE_AND_OUTCOME_DEFINITIONS}}

### Statistical Analysis

<!-- Prespecified plan, models, covariates, handling of missing data, multiplicity. State: "All P values are
two-sided" and which analyses are exploratory (reported without P values or adjusted for multiplicity). -->

{{STATISTICAL_METHODS}} Analyses were performed in {{SOFTWARE_AND_VERSIONS}}. Additional details are provided in the {{ journal("labels.supplement") }}.

## RESULTS

### Participants

<!-- Flow, then baseline characteristics: {{ tab() }} for Table 1, {{ sfig() }} for the flow diagram. -->

A total of {{ stat("n_participants") }} participants were included ({{ sfig("cohort_flow") }}). Baseline characteristics are shown in {{ tab("baseline") }}; the mean age was {{ stat("age_mean") }} years.

### Primary Outcome

The primary outcome occurred in {{ stat("primary_events") }} participants ({{ fig("primary_outcome") }}). {{EXPOSURE}} was associated with a lower risk of the primary outcome (hazard ratio, {{ stat("primary_hr", "est") }}; 95% CI, {{ stat("primary_hr", "ci") }}; {{ stat("primary_p") }}).

### Secondary and Sensitivity Analyses

<!-- Secondary outcomes with CIs only, no P values unless multiplicity-adjusted. -->

For the secondary outcome, the hazard ratio was {{SECONDARY_HR_FROM_MANIFEST}}. Results were similar in sensitivity analyses ({{ stab("sensitivity") }}).

## DISCUSSION

<!-- 1: principal finding in plain words with the primary estimate. 2-3: relation to prior work [@cites].
4: limitations, including unmeasured confounding for observational designs (required). 5: implication. -->

{{DISCUSSION_PRINCIPAL_FINDING}} [@example2019trial]

{{DISCUSSION_PRIOR_WORK}}

{{DISCUSSION_LIMITATIONS_INCLUDING_UNMEASURED_CONFOUNDING}}

{{DISCUSSION_CONCLUSION}}
<!-- /count:body -->

<!-- NEJM end matter: funding first ("Supported by ..."), then the disclosure and data-sharing sentences
NEJM prints for every article, then acknowledgments. -->

Supported by {{ meta("funding") }}

Disclosure forms provided by the authors are available with the full text of this article at NEJM.org.

A data sharing statement provided by the authors is available with the full text of this article at NEJM.org.

{{ meta("acknowledgments") }}

{{ pagebreak() }}

## REFERENCES

::: {#refs}
:::

{{ pagebreak() }}

## FIGURE LEGENDS

<!-- One legend per main figure, generated from the registry so the number, title and legend match the
figure file in main_materials.docx. NEJM legends: title sentence, then panel descriptions (Panel A shows ...). -->

{{ legend("primary_outcome") }}

{{ pagebreak() }}

## TABLES

<!-- NEJM wants tables at the end of the manuscript file, double-spaced, footnotes included. -->

{{ table("baseline") }}
