<!--
COVER LETTER (Nature Neuroscience)  ->  manuscript/submission/cover_letter.docx   (single-spaced)

Same shape as every lab cover letter (paragraph roles in journals/nejm/cover_letter.md). Nature editors
are professional editors, not clinicians: P1 must state the conceptual advance in one sentence a
non-specialist can repeat; P2 the paradox or gap; P3 the evidence with numbers; P4 why it is the first or
the largest; P5 the breadth of interest across fields. Mention related manuscripts and preprints, and
any editor you have discussed the work with (presubmission enquiry).
-->

{{ signature() }}

{{ date() }}

{{ meta("editor_name") }}\
*{{ journal("name") }}*

Dear {{ meta("editor_name") }},

We are pleased to submit our manuscript, "{{ meta("title") }}," for consideration as an {{ journal("article_type") }} in *{{ journal("name") }}*. {{THE_CONCEPTUAL_ADVANCE_IN_ONE_SENTENCE}}

{{THE_PARADOX_OR_GAP}}

Across {{ stat("n_participants") }} participants from {{N_CENTERS}} centres, {{EXPOSURE}} was associated with a lower risk of {{PRIMARY_OUTCOME}} (hazard ratio {{ stat("primary_hr") }}). {{ONE_SENTENCE_ON_SUPPORTING_OR_MECHANISTIC_EVIDENCE}}

{{NOVELTY: the first or largest ..., stated plainly.}}

We believe these findings will be of broad interest to {{AUDIENCES}}, and that *{{ journal("name") }}* is the ideal forum because {{WHY_THIS_JOURNAL}}.

This manuscript is original, has not been published previously, and is not under consideration elsewhere. {{ meta("ethics") }} All authors have reviewed and approved the submission, and competing interests are disclosed in the manuscript. Thank you for your time and consideration.

Sincerely,

{{ signature() }}
