# Nature Medicine exemplar: a survival figure in the gbm-testosterone style (forest | KM side by side).
#
# Re-creates the main survival composite composed by
# ~/NeuroVERT/gbm-testosterone/analysis/figures/fig2/e_survival/05_main_composite.R (forest of
# per-cohort hazard ratios with the pooled diamond, beside a two-group KM, laid out (forest | KM) with
# widths 1 : 1.05 at the 183-mm double column, 85 mm tall), on figlib's synthetic demo data.
# Changed: the paper's i / ii sub-panel letters become the Nature a / b tags; the number-at-risk strip
# (km_panel.R `risk =`) is switched on; no cohort, gene or model details.
#   Rscript figlib/exemplars/nature__gbm-testosterone/figure.R

here <- local({
  a <- grep("^--file=", commandArgs(FALSE), value = TRUE)
  if (length(a)) dirname(normalizePath(sub("^--file=", "", a[1]))) else getwd()
})
source(file.path(here, "..", "..", "R", "load.R"))
demo <- function(name) utils::read.csv(file.path(here, "..", "..", "demo_data", paste0(name, ".csv")))
fl_use_journal("nature")

sg <- demo("subgroups")
sg$group[is.na(sg$group)] <- ""
surv <- demo("survival")

# a: hazard ratios per row, the overall estimate as the diamond (forest_panel.R)
p_forest <- fl_forest(sg, "label", "estimate", "lower", "upper", group = "group",
                      xlab = "Hazard ratio (log scale)", title = "Subgroups", journal = "nature")
# b: KM by group with the number-at-risk strip (km_panel.R)
p_km <- fl_km(surv, "time", "event", "group", xlab = "Months from randomization",
              ylab = "Overall survival probability", title = "All patients", journal = "nature")

fig <- fl_compose(list(p_forest, p_km), ncol = 2, widths = c(1, 1.05), journal = "nature")
fl_save(fig, file.path(here, "figure_r"), width = "double", height_mm = 85, journal = "nature")
