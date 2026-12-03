<!--
COVER LETTER (NEJM)  ->  manuscript/submission/cover_letter.docx   (single-spaced, no line numbers)

The lab's cover letters follow one shape (the owner's preferred letters, 2025-2026). Keep each paragraph
to its role and the whole letter to one page:
  Letterhead      the corresponding author's name, title, department, institution (signature() below
                  prints the same block; metadata.yaml is the one source)
  Date, salutation
  P1  Submission  "We are pleased to submit ... for consideration as an Original Article in ..." plus the
                  question the study answers, in one or two plain sentences, and why it has been hard to answer.
  P2  Gap         what the field believed or could not test, and the opportunity your data opened.
  P3  Finding     what you did and found, WITH THE PRIMARY NUMBERS from the manifest (sample size,
                  effect estimate and CI). One paragraph; for several findings use "First, ... Second, ...".
  P4  Novelty     what is new (the first ..., the largest ..., a mechanism ...), stated without hype.
  P5  Fit         why this journal's readers: name the audiences and the clinical decision it informs.
  P6  Declarations  original, not published or under consideration elsewhere; ethics approval/waiver;
                  all authors approved; competing interests disclosed in the manuscript; thanks.
  Optional        suggested reviewers (name, institution, email, why), and reviewers to exclude.
  Sign-off        "Sincerely," and the signature block.
Tone: confident, specific, short sentences; let the numbers carry the claim; no causal language for
observational designs; never overstate (the editor reads the abstract next).
-->

{{ signature() }}

{{ date() }}

{{ meta("editor_name") }}\
Editor, *{{ journal("name") }}*

Dear {{ meta("editor_name") }},

We are pleased to submit our manuscript, "{{ meta("title") }}," for consideration as an {{ journal("article_type") }} in *{{ journal("name") }}*. {{QUESTION_THE_STUDY_ANSWERS_IN_ONE_SENTENCE}}

{{THE_GAP: what was unknown or untestable, and the opportunity this study used.}}

In {{ stat("n_participants") }} participants from {{N_CENTERS}} centers followed for a median of {{ stat("followup_median") }}, {{EXPOSURE}} was associated with a lower risk of {{PRIMARY_OUTCOME}} (hazard ratio, {{ stat("primary_hr") }}). {{ONE_SENTENCE_ON_SUPPORTING_OR_SECONDARY_FINDINGS}}

{{NOVELTY: what is new here, stated plainly.}}

We believe these findings will be of particular interest to the readers of the *Journal*, including {{AUDIENCES}}, because {{WHY_THIS_JOURNAL}}.

This manuscript is original, has not been published previously, and is not under consideration elsewhere. {{ meta("ethics") }} All authors have reviewed and approved the submission, and competing interests are disclosed in the manuscript. Thank you for your time and consideration.

<!-- Optional: suggested reviewers. Delete the block if not wanted.
We suggest the following reviewers, who have expertise in {{FIELD}} and no conflicts with the authors:
{{REVIEWER_1_NAME}}, {{REVIEWER_1_INSTITUTION}}, {{REVIEWER_1_EMAIL}}
-->

Sincerely,

{{ signature() }}
