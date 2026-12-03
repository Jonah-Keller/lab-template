<!--
JNS TITLE PAGE AND TABLES FILE  ->  manuscript/submission/main_materials.docx
1. Title page with the counts JNS asks for (wording from the lab's jns_final_pass.py).
2. The Tables file: every main table, one per page, with title and footnotes.
Figures are NOT embedded for JNS: upload each main figure as its own high-resolution file
(TIFF/EPS, >=300 dpi; figlib saves PDF/PNG at 600 dpi, convert if TIFF is required).
-->

**{{ meta("title") }}**

{{ authors() }}

{{ affiliations() }}

**Correspondence:**\
{{ corresponding() }}

**Running title:** {{ meta("short_title") }}

**Keywords:** {{ meta("keywords") }}

**Previous presentations:** {{ meta("previous_presentation") }}

Abstract word count: {{ count("abstract") }}\
Text word count: {{ count("body") }}\
Number of references: {{ count("references") }}\
Number of tables and/or figures: {{ count("display_items") }}

{{ pagebreak() }}

{{ table("baseline") }}
