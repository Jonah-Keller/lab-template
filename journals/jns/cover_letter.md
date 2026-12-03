<!--
COVER LETTER (JNS)  ->  manuscript/submission/cover_letter.docx   (single-spaced, no line numbers)

Same shape as every lab cover letter (paragraph roles explained in journals/nejm/cover_letter.md):
letterhead, date, salutation; submission + question; gap; finding with the primary numbers; novelty;
why this journal; declarations; sign-off. JNS specifics: the readership is neurosurgeons, so P5 should
name the operative or management decision the result informs; disclose prior presentation of the work.
-->

{{ signature() }}

{{ date() }}

{{ meta("editor_name") }}\
Editor, *{{ journal("name") }}*

Dear {{ meta("editor_name") }},

We are pleased to submit our manuscript, "{{ meta("title") }}," for consideration as a {{ journal("article_type") }} in the *{{ journal("name") }}*. {{QUESTION_THE_STUDY_ANSWERS_IN_ONE_SENTENCE}}

{{THE_GAP: what was unknown, and the opportunity this study used.}}

Among {{ stat("n_participants") }} patients treated at {{N_CENTERS}} centers, {{EXPOSURE}} was associated with a lower risk of {{PRIMARY_OUTCOME}} (HR {{ stat("primary_hr") }}). {{ONE_SENTENCE_ON_SUPPORTING_FINDINGS}}

{{NOVELTY: what is new here, stated plainly.}}

We believe these findings will be of direct interest to the readers of the *Journal*, because {{THE_OPERATIVE_OR_MANAGEMENT_DECISION_IT_INFORMS}}.

This manuscript is original, has not been published previously, and is not under consideration elsewhere. Previous presentation: {{ meta("previous_presentation") }} {{ meta("ethics") }} All authors have reviewed and approved the submission, and disclosures are reported in the manuscript. Thank you for your time and consideration.

Sincerely,

{{ signature() }}
