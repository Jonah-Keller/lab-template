# JAMA Original Investigation

Templates for *JAMA* and the JAMA Network journals. Modelled on NeuroVERT/trinetx-cohort-template/manuscript
(`main_text.qmd`, `supplement.qmd`, `cover_letter.qmd`, `count_words.py`, the AMA CSL).

## Build

```bash
python tools/manuscript/build_manuscript.py --project . --journal jama --init   # once
python tools/manuscript/build_manuscript.py --project .                        # every edit
python tools/manuscript/build_manuscript.py --project . --strict --final       # before submitting
```

`main_materials.docx` holds the title page, the Key Points and the main figures and tables.
`main_text.docx` runs from the abstract through Article Information, references, legends and tables.
`supplementary.docx` is Supplement 1.

## Submission checklist

- [ ] Key Points (Question, Findings, Meaning) no more than 100 words. Findings gives the design, n and the primary estimate.
- [ ] Structured abstract no more than 350 words, in this order: Importance; Objective; Design, Setting, and Participants; Exposures; Main Outcomes and Measures; Results; Conclusions and Relevance.
- [ ] Main text no more than 3000 words. No more than 5 tables and figures. 50 to 75 references (check the specific Network journal).
- [ ] P values look like `P < .001` or `P = .04`, with no leading zero. CIs look like "1.23 (95% CI, 0.98-1.54)". Both come from the manifest.
- [ ] The reporting guideline is named in Methods and its checklist is uploaded.
- [ ] Methods give the IRB approval or exemption and the consent or waiver. If race and ethnicity are reported, say how they were determined.
- [ ] Discussion ends with Limitations and then Conclusions.
- [ ] Article Information covers author contributions (including who had full access to the data), conflict of interest disclosures, funding and support, the role of the funder, the data sharing statement (Supplement 2) and additional contributions.
- [ ] Supplement 1 opens with a contents list, numbers eMethods, eTables, eFigures and eReferences in order of citation, and is cited as "eTable 1 in Supplement 1".
- [ ] Every author has completed the ICMJE disclosure form in the submission system.

## Known gaps

- Word limits vary across the JAMA Network journals (JAMA Neurology, JAMA Network Open and others). Edit `limits:` in `journal.yaml` for the target journal.
