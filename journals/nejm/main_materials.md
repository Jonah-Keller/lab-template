<!--
NEJM MAIN MATERIALS  ->  manuscript/submission/main_materials.docx
Two parts:
 1. Title page: title, authors with highest degrees, affiliations, corresponding author, word counts.
    Everything comes from manuscript/metadata.yaml and from counting main_text.md; nothing is typed here.
 2. Main figures and tables, each on its own page with its legend directly after it (the lab's NEJM
    "Main Materials": one page per figure, legend following). Figures come from manuscript/registry.yaml.
NEJM accepts figures inside the manuscript file or uploaded separately; upload this file as the figures
file, or export each figure page to PDF if the editors ask for "single PDF page per figure".
-->

**{{ meta("title") }}**

{{ authors() }}

{{ affiliations() }}

**Corresponding author:**\
{{ corresponding() }}

**Running title:** {{ meta("short_title") }}

**Word counts**\
{{ word_counts() }}

<!-- NEJM does not ask for keywords or key points. -->

{{ pagebreak() }}

{{ figure("primary_outcome") }}

{{ pagebreak() }}

{{ table("baseline") }}
