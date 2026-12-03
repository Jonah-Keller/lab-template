# Maintaining lab-template

This repo is the lab's project template. Students never work in it; they `copier copy` it. Every change here reaches every future project (and current ones through `copier update`), so changes are small, tested and documented.

## Layout

| Path | Owner rule |
|---|---|
| `copier.yml` | the questions and the post-copy task (`vendor/sync.sh`) |
| `template/` | what a project contains. Files ending `.jinja` are rendered; everything else is copied verbatim (R and Python code are never `.jinja`) |
| `figlib/` | figure library. **Contract first:** `docs/FIGURE_API.md` defines names, arguments and defaults for both languages |
| `stats/` | `PLAYBOOK.md` + helpers, `stats/R/*.R` and `stats/python/labstats/*.py` with the same function names |
| `journals/<j>/` | journal rules (`journal.yaml`), skeleton sources, CSL, `reference.docx`; `_shared/` holds metadata and registry templates |
| `tools/manuscript/` | the manuscript builder (reads `results/stats_manifest.yaml`, `manuscript/registry.yaml`, `manuscript/metadata.yaml`) |
| `tools/PROVENANCE.md`, `tools/sync_from_sources.sh` | where adapted files came from; drift report |
| `docs/` | `ARCHITECTURE.md`, `ONBOARDING.md`, `FIGURE_API.md` |

## Rules

1. **Contract first.** Change the contract (`docs/FIGURE_API.md`; the manifest and registry formats in `docs/ARCHITECTURE.md`; `config/study.yaml` keys in `template/config/study.yaml.jinja`) before the code, then both languages, then the template examples that use it.
2. **R/Python parity.** A helper exists in both languages with the same name, arguments and output columns, or the PLAYBOOK says why not. `python stats/tests/test_parity.py` must pass (HR/CI agree to 1e-4; known differences are listed in that file).
3. **Wrap established packages** (survival, MatchIt, cobalt, lifelines, statsmodels, mice). A helper fixes house conventions (seed, families, masking, output columns); it does not re-implement statistics.
4. **Provenance headers.** A file adapted from a lab project starts with `Adapted from <path> (<date>)` and what changed, and has a row in `tools/PROVENANCE.md`. Refresh with `tools/sync_from_sources.sh`, never by silent copy-paste.
5. **Galleries must rebuild.** After a figlib change, rebuild both galleries (R: `figlib/R/make_gallery.R`; Python: the gallery entry point in `figlib/python`) and look at `figlib/gallery/index.html`.
6. **The worked example must run.** After any change to `template/`, `stats/`, `figlib/`, `journals/` or `tools/manuscript/`: copy the repo to a scratch folder, commit, `copier copy --trust --defaults --data project_name=demo --data languages=both <copy> <out>`, then `./REGENERATE.sh` in `<out>` with `pipeline.language` set to `r` and to `python`. Also `languages=r` and `languages=python` copies.
7. **Never put real data in.** Demo data are synthetic (`figlib/demo_data/make_demo_data.py`). No real patient rows, IDs, dates, names of participants or of real people in examples, comments or tests. Copy code, never data or results.
8. **Hooks** (`template/.claude/hooks/`) are stdlib-only Python, read JSON on stdin, exit 2 with a message on stderr to block, never crash a tool call on bad input. Test each with sample payloads after a change.
9. **No absolute paths** anywhere in `template/`, `stats/`, `figlib/`. Projects find their root from `config/study.yaml`.
10. Owner's global rules apply: seed 42, numbered stages never renumbered (`_archive/<date>_<reason>`), no hardcoded manuscript numbers, never edit generated or vendored files, explicit `git add <paths>`, no `--no-verify`, no force-push.

## Versioning

Students get fixes with `copier update --trust`, which uses git tags/commits of this repo. Commit template changes with a message a student can read ("fix: table_one masks counts of 1-10"); tag releases (`v0.2.0`) when a change alters project files.
