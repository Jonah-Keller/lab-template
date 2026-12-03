# vendor/ (generated: do not edit)

Copies of the lab's shared code, written by `vendor/sync.sh` from the lab template:

| folder | what | use it from |
|---|---|---|
| `figlib/` | figure library, R and Python, one API (`figlib/README` and the template's `docs/FIGURE_API.md`) | R: `load_figlib()` in `analysis/lib/paths.R`; Python: `import figlib` after `from lib.paths import ...` |
| `stats/` | statistics helpers and `PLAYBOOK.md` (which test for which question) | R: `load_stats()`; Python: `import labstats` |
| `manuscript/` | Markdown + stats manifest + registry -> Word submission set | `REGENERATE.sh` last step, or `/build-manuscript` |
| `journals/<journal>/` | the journal's limits, number style, citation style | read by the builder |
| `VERSION` | template commit and date of the last sync | |

To get fixes: `copier update --trust` (re-runs the sync). If something here is wrong, tell the template owner; a local edit is overwritten on the next update.
