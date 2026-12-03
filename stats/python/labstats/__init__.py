"""labstats: the lab's statistics helpers (Python).

Thin, tested wrappers over established packages (lifelines, statsmodels,
scipy). Each module names the lab source it was adapted from. The decision
guide for *which* helper to use is stats/PLAYBOOK.md. R twins with the same
names live in stats/R/.

Modules:
    multiplicity  bh, bh_by, require_family
    manifest      write_stats, est_ci, p_value, value, n_pct, stat_text, read_stats
    suppression   mask_count, suppress_small
    table_one     table_one, smd
    cox           fit_cox, cox_table
    psm           propensity_scores, match_nearest, iptw_weights, balance_table
    regression    fit_one, run_batch
    sensitivity   run_cox_ladder, evalue
"""

__version__ = "0.1.0"
