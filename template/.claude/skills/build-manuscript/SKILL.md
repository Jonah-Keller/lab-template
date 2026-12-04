---
name: build-manuscript
description: Build the Word submission set from manuscript/source Markdown, results/stats_manifest.yaml and manuscript/registry.yaml - make sure every cited statistic exists, lint for typed numbers, run the builder, and check journal limits (words, abstract, display items, references). Use when the student wants the manuscript, a draft for the PI, or a submission package.
---

# Build the manuscript

The manuscript is **generated**. Text lives in `manuscript/source/*.md`; numbers live in `results/stats_manifest.yaml`; figures and tables live in `manuscript/registry.yaml`. Output goes to `manuscript/submission/` and is never edited by hand.

## Steps

1. **Results are current.** If any analysis changed since the last run, run `./REGENERATE.sh --no-manuscript` (or the affected stages with `--from NN`).
2. **Every number is cited, not typed.**
   - `python tools/check_manuscript_numbers.py` must report 0 problems. It flags typed percentages, P values, HR/OR/CI, `n =`, decimals and comma-separated counts, and `{{ stat() }}` keys missing from the manifest.
   - For a flagged number: find (or add) the producer that computes it, write it with `write_stats("<section>", {"<name>": est_ci(...) | p_value(...) | n_pct(...) | value(...)}, source=__file__)` (R: `write_stats("<section>", list(...), source = "<this script>")`; `source` is required), rerun that stage, and replace the text with `{{ stat("<section>_<name>") }}` (`{{ stat("key", "ci") }}` for the interval alone). Keys are `<section>_<name>`; the plain keys a journal skeleton cites (e.g. `n_participants`) are written with `prefix=False`. The builder applies the journal's number style.
   - Never add a number to the manifest by hand; it would be overwritten and it has no producer.
3. **Figures and tables are registered** in `manuscript/registry.yaml` (lists `figures`, `tables`, `supplementary_figures`, `supplementary_tables`; order = number) and cited with `{{ fig("id") }}`, `{{ tab("id") }}`, `{{ sfig("id") }}`, `{{ stab("id") }}`. Each `file` exists under `results/` (figures as .png).
4. **Placeholders**: `{{NAME}}` or `{{NAME: hint}}` (capitals) in `manuscript/metadata.yaml` and the source text are things the student writes (authors, a sentence of discussion). They are highlighted in Word and listed by the builder; `--final` fails while any remain. Never fill one with a number: a number becomes a `stat()` token.
5. **References**: citations as `[@key]` with entries in `manuscript/references.bib`. Every key exists; none uncited.
6. **Build**: `./REGENERATE.sh` runs the builder last (`vendor/manuscript/build_manuscript.py --project . --journals-dir vendor/journals`; add `--strict --final` before submission). If the builder is not vendored yet, say so and stop after step 5.
7. **Limits**: report the builder's limit check (abstract words, body words, display items, references) from `vendor/journals/<journal>/journal.yaml`, and the journal's `required` checklist with what is still missing (title page, disclosures, data sharing statement, STROBE checklist, SAP upload).
8. **Report** to the student: files written, limits (ok / over by N), open items. Do not paste manuscript text into chat beyond short excerpts.

## Rules

- Do not edit anything in `manuscript/submission/` or `vendor/`; fix the source or the producer and rebuild.
- Wording about results must match the estimate: "associated with" for observational designs; no causal language unless the design supports it; give the CI, not only P.
- Small-cell masked values stay masked in the text.
