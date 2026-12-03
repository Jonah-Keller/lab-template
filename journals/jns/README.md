# Journal of Neurosurgery Clinical Article

Templates for *Journal of Neurosurgery* (JNS). Modelled on the lab's JNS work:
NeuroVERT/causal_ml/scripts (`build_jns_revision_package.py`, `jns_final_pass.py`) and the thrombectomy
supply-cost manuscript. **This profile is thinner than the others.** No JNS Instructions for Authors
were in the lab's repositories, so the limits come from a past title page. Check every one on
thejns.org before submitting.

## Build

```bash
python tools/manuscript/build_manuscript.py --project . --journal jns --init   # once
python tools/manuscript/build_manuscript.py --project .                       # every edit
```

The JNS package splits differently from the other journals:

| File | Contents |
|---|---|
| `main_text.docx` | Abstract, keywords, abbreviations, text, then Disclosures, Funding, Author Contributions, references and figure legends. No embedded figures or tables. |
| `main_materials.docx` | Title page with the four counts JNS asks for, then the Tables file (one table per page). |
| `supplementary.docx` | Supplemental Data: Figure S1 and onwards, then Table S1 and onwards, each with its legend. |
| figures | Uploaded separately as high-resolution TIFF or EPS (300 dpi or more). These are not built here. Convert the figlib PDF or PNG. |

## Submission checklist

- [ ] Title page gives the abstract word count, text word count (Introduction through Conclusions), number of references, and number of tables and figures. All are filled by the builder.
- [ ] Abstract uses OBJECTIVE, METHODS, RESULTS and CONCLUSIONS. The lab recorded a 375-word limit. Verify it.
- [ ] Text is no longer than the lab-recorded 4000 words. Verify it.
- [ ] Keywords and the abbreviations list are present. Previous presentations are stated, or "none".
- [ ] Lowercase p: `p < 0.001`, `p = 0.04`.
- [ ] Disclosures, Funding and Author Contributions come after Conclusions, with contributions in JNS categories (listed in `main_text.md`).
- [ ] Figures are uploaded as separate files, with their legends only in the manuscript.
- [ ] Line numbers are on, because the response to reviewers cites them.

## Known gaps

- `journal-of-neurosurgery.csl` is a retitled copy of the AMA style. JNS's numbered style is close to it. Swap in the official CSL if one is published.
- The display-item and reference limits are not set (`null`). Fill them in from the current guide.
- Figures are not converted to TIFF.
