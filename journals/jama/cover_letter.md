<!--
COVER LETTER (JAMA)  ->  manuscript/submission/cover_letter.docx   (single-spaced, no line numbers)

Same shape as every lab cover letter (see journals/nejm/cover_letter.md for the paragraph roles):
letterhead, date, salutation; P1 submission + question; P2 gap; P3 finding with the primary numbers;
P4 novelty; P5 why this journal; P6 declarations; optional suggested reviewers; sign-off.
JAMA specifics: name the article type ("Original Investigation"); say the reporting guideline was
followed; mention any preprint, and any related papers under consideration elsewhere.
-->

{{ signature() }}

{{ date() }}

{{ meta("editor_name") }}\
Editor, *{{ journal("name") }}*

Dear {{ meta("editor_name") }},

We are pleased to submit our manuscript, "{{ meta("title") }}," for consideration as an {{ journal("article_type") }} in *{{ journal("name") }}*. {{QUESTION_THE_STUDY_ANSWERS_IN_ONE_SENTENCE}}

{{THE_GAP: what was unknown, and the opportunity this study used.}}

In this {{DESIGN}} of {{ stat("n_participants") }} participants from {{N_CENTERS}} centers, {{EXPOSURE}} was associated with a lower risk of {{PRIMARY_OUTCOME}} (hazard ratio, {{ stat("primary_hr") }}). {{ONE_SENTENCE_ON_SUPPORTING_FINDINGS}}

{{NOVELTY: what is new here, stated plainly.}}

We believe these findings will interest the broad clinical readership of *{{ journal("name") }}*, including {{AUDIENCES}}, because {{WHY_THIS_JOURNAL}}.

This manuscript is original, has not been published previously, and is not under consideration elsewhere. The study followed the {{ meta("reporting_guideline") }} reporting guideline. {{ meta("ethics") }} All authors have reviewed and approved the submission, and conflicts of interest are disclosed in the manuscript. Thank you for your time and consideration.

Sincerely,

{{ signature() }}
