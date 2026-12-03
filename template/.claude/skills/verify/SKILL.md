---
name: verify
description: Check that the project still works after a change. Reruns the pipeline, lints the manuscript for typed numbers, shows how the stats manifest changed, and reports pass/fail with the evidence. Use after any analysis, figure or manuscript change and before saying a task is done.
---

# Verify

Run these steps in order and keep each step's output small (`tail -20`). If a step fails, stop, show the failing output and fix it (or ask) before moving on. Never report "done" on a step you skipped.

1. **Pipeline.** Run `./REGENERATE.sh --from <first stage you changed> --no-manuscript 2>&1 | tail -30`. Every stage must exit 0.
2. **Numbers changed on purpose only.** Run `git diff --stat results/` and then `git diff results/stats_manifest.yaml | head -60`. List each key whose value changed and say whether the change was expected. An unexpected change is a finding, not noise.
3. **Manuscript numbers.** Run `python tools/check_manuscript_numbers.py`. It must report 0 problems.
4. **Statistics parity** (both languages only). Run `python vendor/stats/tests/test_parity.py 2>&1 | tail -10`.
5. **Manuscript build** (if `manuscript/source/` changed or a cited key changed). Run `python vendor/manuscript/build_manuscript.py --project . --journal <journal from config/study.yaml> 2>&1 | tail -25` and check the limits report.
6. **Privacy.** In every new table or output that leaves the machine, counts below `privacy.min_cell` must be masked.

## Report

A short table: step | pass / fail / skipped (with the reason) | evidence (one line). Then list the manifest keys that changed. Don't open figure images to check them: the figure is right if its producer ran and its inputs are right.
