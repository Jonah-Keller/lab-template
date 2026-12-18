# Nature Neuroscience Article

Templates for *Nature Neuroscience*, on the same Nature Portfolio skeleton as `journals/nature`. Modelled on the lab's Nature Medicine
submission (NeuroVERT/_archive/gbm-testosterone_submission_nm): a manuscript with Online Methods and
availability statements, a figures file, Supplementary Materials with a table of contents and Extended
Data, and supplementary tables as .xlsx.

Figures: the `natneuro` figlib profile (Nature-family panels) and, in Python, the CortexKit whole-page
single-cell and spatial atlas figures (`figlib.cortexkit`; `docs/FIGURE_API.md` section 7).

## Build

```bash
python tools/manuscript/build_manuscript.py --project . --journal natneuro --init   # once
python tools/manuscript/build_manuscript.py --project .                          # every edit
```

Labels: `{{ fig("id", "a") }}` prints "Fig. 1a". The `supplementary_figures` in the registry print as
"Extended Data Fig. 1", and the `supplementary_tables` as "Supplementary Table 1". Legends read
"Fig. 1 | Title.".

## Submission checklist

- [ ] Abstract no more than 150 words, unreferenced and without headings.
- [ ] Main text about 3000 words for an Article (Brief Communication: about 1500 words and 3 display items; set this in `journal.yaml`). No more than 6 display items. About 50 main-text references.
- [ ] No "Introduction" heading. Results subheadings state findings.
- [ ] Online Methods have subsections. The statistics give the test, the exact n, what the centre and error bars show, and two-sided P values (`P = 0.04`).
- [ ] Data availability and Code availability statements are present.
- [ ] Acknowledgements, Author contributions and Competing interests are present.
- [ ] Extended Data (no more than 10 items) each have a full "Extended Data Fig. n | Title." legend.
- [ ] Supplementary Information is one file. Large tables are uploaded as .xlsx.
- [ ] Reporting Summary and editorial policy checklist are uploaded.
- [ ] Cover letter states the conceptual advance for a non-specialist editor.

## Known gaps

- `nature.csl` is a minimal style written for this template. It handles journal articles, books and web pages, and prints "first author et al." above five authors. Use the official CSL from zotero.org/styles for anything unusual.
- Panel letters in legends ("**a**, ...") are typed by hand in the registry legend.
