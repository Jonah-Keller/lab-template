<!--
NATURE TITLE PAGE AND DISPLAY ITEMS  ->  manuscript/submission/main_materials.docx
1. Title page: title (no abbreviations, <=~90 characters for Nature Medicine), authors, affiliations,
   corresponding author, word counts.
2. Main figures and tables, one per page, each followed by its "Fig. 1 | Title." legend.
At first submission Nature journals accept figures embedded in one file; on acceptance each figure is
uploaded as a separate vector file (figlib saves PDF).
-->

**{{ meta("title") }}**

{{ authors() }}

{{ affiliations() }}

**Correspondence:**\
{{ corresponding() }}

**Word counts**\
{{ word_counts() }}

{{ pagebreak() }}

{{ figure("primary_outcome") }}

{{ pagebreak() }}

{{ table("baseline") }}
