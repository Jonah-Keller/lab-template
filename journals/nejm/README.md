# NEJM Original Article

Templates for *The New England Journal of Medicine*. Modelled on the lab's NEJM submission
(brain-avm genotype-phenotype: `manuscript/source/nejm_*.md` built into `manuscript/submission/`),
whose rules file `analysis/submission/NEJM_STYLE.md` is the source for most of this checklist.

## Build

```bash
python tools/manuscript/build_manuscript.py --project . --journal nejm --init   # once
python tools/manuscript/build_manuscript.py --project .                        # every edit
python tools/manuscript/build_manuscript.py --project . --strict --final       # before submitting
```

| You write | Becomes |
|---|---|
| `manuscript/source/main_text.md` | `main_text.docx`: abstract to discussion, end matter, references, legends, tables |
| `manuscript/source/main_materials.md` | `main_materials.docx`: title page and word counts, then each main figure and table on its own page |
| `manuscript/source/appendix.md` | `supplementary.docx`: the Supplementary Appendix |
| `manuscript/source/cover_letter.md` | `cover_letter.docx` |

## Submission checklist

Limits (the builder reports them, and `--strict` fails on them):
- [ ] Abstract no more than 250 words, in four labelled paragraphs: Background, Methods, Results, Conclusions.
- [ ] Introduction to Discussion no more than 2700 words.
- [ ] No more than 5 figures and tables in total.
- [ ] No more than 40 references.

Text:
- [ ] Every number comes from a `{{ stat() }}` token. Search the sources for typed digits before you submit.
- [ ] P values look like `P<0.001` or `P=0.04`. Estimates have two decimals and a 95% CI written "to".
- [ ] "Significant" is used only for statistical significance, and Methods says all P values are two-sided.
- [ ] Observational design: no causal language, and the Discussion covers unmeasured confounding (section C.g).
- [ ] If proportional hazards fail, report RMST or time ratios rather than hazard ratios.
- [ ] Abbreviations are expanded at first use. Drugs use generic names, with brand and maker at first mention in Methods.
- [ ] End matter has the funding ("Supported by ..."), disclosure forms, data sharing and acknowledgments.

Files:
- [ ] Title page gives each author's highest degree and affiliation, and names one corresponding author.
- [ ] The manuscript file is double-spaced throughout. The builder does this, table cells included.
- [ ] Supplementary Appendix order: contents, investigators, text, figures, tables, references. It is paginated, labels its items Table S1 and Figure S1, keeps its own reference list, and is uploaded as both PDF and Word (export the PDF from Word).
- [ ] Observational studies: the protocol (or IRB description) and the statistical analysis plan are uploaded.
- [ ] Figures are uploaded one per page (main_materials). Editable vector files are needed only after acceptance.
- [ ] Cover letter is one page, with suggested reviewers if wanted.

## Known gaps

- `new-england-journal-of-medicine.csl` is a retitled copy of the AMA style. Numbering, superscripts and
  the "first 3 + et al" rule match NEJM, but NEJM prints `N Engl J Med 2000;343:230-8.`: no period after
  the journal, no issue number, end page elided, no DOI. Fix references by hand at proof stage, or drop
  in the official CSL from zotero.org/styles under the same file name.
- NEJM does not specify font, margins or line numbers. Arial 12, 1-inch margins and line numbers on the
  main text are the lab's choices.
- The table of contents in the Appendix has no page numbers. Add them in Word after the final build.
