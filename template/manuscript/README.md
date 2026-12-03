# manuscript/

| Path | What |
|---|---|
| `source/` | the paper in Markdown (journal skeleton copied in by `vendor/sync.sh`; yours to edit) |
| `registry.yaml` | figures and tables in numbered order: id -> result file, title, legend/note |
| `metadata.yaml` | title, authors, affiliations, declarations (from the journal kit; fill the `{{PLACEHOLDERS}}`) |
| `references.bib` | references (BibTeX); cite as `[@key]` |
| `submission/` | Word documents written by the builder; never edit |

Tokens in the text: `{{ stat("primary_hr") }}`, `{{ stat("primary_hr", "ci") }}` (from `results/stats_manifest.yaml`), `{{ fig("primary_outcome") }}`, `{{ tab("baseline") }}`, `{{ sfig("cohort_flow") }}`, `{{ stab("sensitivity") }}`, `{{ figure("id") }}` / `{{ table("id") }}` to place the item. Numbers follow the order in `registry.yaml`. Full token list: `python vendor/manuscript/build_manuscript.py --help` and its docstring. Check with `python tools/check_manuscript_numbers.py`; build with `/build-manuscript`.
