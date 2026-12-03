# results/ (generated: do not edit)

Aggregate outputs only, one folder per analysis stage (`results/03_primary/` is written by `analysis/03_primary/`).

- `stats_manifest.yaml`: every number the manuscript prints. Each producer rewrites only its own section (`write_stats`). Keys are `<section>_<name>` (or plain keys a journal skeleton cites, such as `n_participants`); `_producers` records which script wrote which keys. The manuscript cites `{{ stat("primary_hr") }}`.
- No patient-level rows here. Counts below `privacy.min_cell` are masked.
- To change anything here, change the producer script and rerun `./REGENERATE.sh --only NN`.
