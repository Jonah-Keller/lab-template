<!--
JAMA SUPPLEMENT 1  ->  manuscript/submission/supplementary.docx
JAMA conventions (trinetx-cohort-template/manuscript/supplement.qmd and JAMA instructions):
- One PDF titled "Supplement 1", opening with a contents list; items are eMethods, eTable 1, eFigure 1,
  eReferences, numbered in the order they are cited in the main text.
- Cite them in the text as "eTable 1 in Supplement 1" ({{ stab("id") }} in {{ journal("labels.supplement") }}).
- References cited only here go in eReferences (this file is built with its own reference list).
- The data sharing statement is a separate "Supplement 2" form completed in the submission system.
- The reporting-guideline checklist (STROBE, CONSORT ...) is uploaded separately.
-->

**{{ journal("labels.supplement") }}**

{{AUTHOR_SURNAMES_AND_INITIALS}}. {{ meta("title") }}. *{{ journal("name") }}*. Published online {{LEAVE_BLANK}}.

**eMethods.** Supplementary Methods\
**{{ sfig("cohort_flow") }}.** {{SUPP_FIGURE_1_SHORT_TITLE}}\
**{{ stab("sensitivity") }}.** {{SUPP_TABLE_1_SHORT_TITLE}}\
**eReferences**

This supplementary material has been provided by the authors to give readers additional information about their work.

{{ pagebreak() }}

## eMethods

### Data Source

{{EMETHODS_DATA_SOURCE}} [@example2021cohort]

### Statistical Analysis

{{EMETHODS_STATISTICS}}

{{ pagebreak() }}

{{ figure("cohort_flow") }}

{{ pagebreak() }}

{{ table("sensitivity") }}

{{ pagebreak() }}

## eReferences

::: {#refs}
:::
