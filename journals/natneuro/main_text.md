<!--
NATURE NEUROSCIENCE ARTICLE: MAIN TEXT  ->  manuscript/submission/main_text.docx
Build: python tools/manuscript/build_manuscript.py --project .

How this file works
- Every number comes from results/stats_manifest.yaml via {{ stat("key") }}; never type a result.
- Figures by id: {{ fig("primary_outcome") }} -> "Fig. 1", {{ fig("primary_outcome", "b") }} -> "Fig. 1b";
  {{ sfig("cohort_flow") }} -> "Extended Data Fig. 1"; {{ stab("sensitivity") }} -> "Supplementary Table 1".
- References: [@bibkey]; superscript numbers. Methods references continue the main numbering.
- {{UPPER_CASE}} = fill-by-hand placeholder, printed highlighted.

Nature Portfolio conventions (the lab's Nature Medicine submission, NeuroVERT/_archive/
gbm-testosterone_submission_nm, and the journal's formatting guide; verify limits before submitting):
- Abstract <=150 words, unreferenced, no headings: context, gap, what you did, main result with
  numbers, implication.
- Main text ~3000 words, NO "Introduction" heading: the opening paragraphs introduce; then Results with
  short declarative subheadings; then Discussion. Methods, legends and references do not count.
- <=6 display items; Extended Data (<=10) carry every supporting figure with a full legend.
- Legends: "Fig. 1 | Title sentence." then the panels: "a, ... b, ..." (bold lower-case letters).
- Statistics: name the test, exact n, what the error bars and centre are, two-sided P (P = 0.04).
- Required end statements: Data availability, Code availability, Acknowledgements, Author
  contributions, Competing interests. A Reporting Summary is uploaded separately.
-->

**{{ meta("title") }}**

## Abstract

<!-- count:abstract -->
{{ABSTRACT_CONTEXT_AND_GAP}} Here, in {{ stat("n_participants") }} participants from {{N_CENTERS}} centres followed for a median of {{ stat("followup_median") }}, we show that {{EXPOSURE}} is associated with a lower risk of {{PRIMARY_OUTCOME}} (hazard ratio {{ stat("primary_hr", "est") }}, 95% CI {{ stat("primary_hr", "ci") }}). {{ABSTRACT_IMPLICATION}}
<!-- /count:abstract -->

{{ pagebreak() }}

## Main

<!-- count:body -->
{{OPENING_PARAGRAPH_PROBLEM}} [@example2021cohort]

{{OPENING_PARAGRAPH_GAP_AND_APPROACH}}

## Results

### {{RESULTS_SUBHEADING_1_AS_A_FINDING}}

We studied {{ stat("n_participants") }} participants ({{ sfig("cohort_flow") }}); mean age was {{ stat("age_mean") }} years ({{ tab("baseline") }}).

### {{RESULTS_SUBHEADING_2_AS_A_FINDING}}

The primary outcome occurred in {{ stat("primary_events") }} participants ({{ fig("primary_outcome", "a") }}). {{EXPOSURE}} was associated with a lower risk (hazard ratio {{ stat("primary_hr", "est") }}, 95% CI {{ stat("primary_hr", "ci") }}; {{ stat("primary_p") }}), and the secondary outcome showed a hazard ratio of {{SECONDARY_HR_FROM_MANIFEST}} ({{ stab("sensitivity") }}).

## Discussion

{{DISCUSSION_PRINCIPAL_FINDING}} [@example2019trial]

{{DISCUSSION_CONTEXT_AND_LIMITATIONS}}
<!-- /count:body -->

{{ pagebreak() }}

## Methods

<!-- Online Methods: not counted in the main-text limit; subsections with short headings. -->

### Study design and participants

{{METHODS_DESIGN}} {{ meta("ethics") }}

### Outcomes

{{METHODS_OUTCOMES}}

### Statistical analysis

{{METHODS_STATISTICS}}

### Reporting summary

Further information on research design is available in the Nature Portfolio Reporting Summary linked to this article.

## Data availability

{{ meta("data_sharing") }}

## Code availability

{{ meta("code_availability") }}

{{ pagebreak() }}

## References

::: {#refs}
:::

## Acknowledgements

{{ meta("acknowledgments") }} {{ meta("funding") }}

## Author contributions

{{ meta("author_contributions") }}

## Competing interests

{{ meta("conflicts") }}

{{ pagebreak() }}

## Figure legends

{{ legend("primary_outcome") }}
