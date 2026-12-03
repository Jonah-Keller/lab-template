# data/raw/ (read-only, never committed)

Source data exactly as received. Nothing writes here except the data owner (and `00_setup`, which copies the synthetic demo data to `data/raw/demo/` when `data.use_demo: true`).

- Record where each file came from, when, and under which data-use agreement in `docs/decisions/` (not the data themselves).
- If the source is too large or must stay on a secure volume, leave it there and point `data.raw_file` in `config/study.yaml` at a path relative to the project (a symlink is fine). Never put an absolute path in code.
- Identifiers (names, MRNs, dates of birth) stay here or in `_private_phi/`; the analysis cohort uses study IDs only.
- Claude Code is blocked from reading files here; it works through scripts that print aggregates.
