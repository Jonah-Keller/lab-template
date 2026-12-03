<!--
JAMA TITLE PAGE, KEY POINTS AND DISPLAY ITEMS  ->  manuscript/submission/main_materials.docx
1. Title page: title, authors with degrees, affiliations, corresponding author, word counts.
2. Key Points (<=100 words): Question / Findings / Meaning, each one sentence. Findings carries the
   design, sample size and the primary estimate; Meaning says what it implies without causal language.
3. Main figures and tables, one per page, legend after the figure.
Everything here comes from metadata.yaml, the manifest and the registry.
-->

**{{ meta("title") }}**

{{ authors() }}

{{ affiliations() }}

**Corresponding Author:**\
{{ corresponding() }}

**Word counts**\
{{ word_counts() }}

{{ pagebreak() }}

## Key Points

<!-- count:key_points -->
**Question** {{KEY_POINTS_QUESTION: is X associated with Y in Z?}}

**Findings** In this {{DESIGN}} of {{ stat("n_participants") }} participants, {{EXPOSURE}} was associated with a lower risk of {{PRIMARY_OUTCOME}} (hazard ratio, {{ stat("primary_hr") }}).

**Meaning** {{KEY_POINTS_MEANING: one sentence.}}
<!-- /count:key_points -->

{{ pagebreak() }}

{{ figure("primary_outcome") }}

{{ pagebreak() }}

{{ table("baseline") }}
