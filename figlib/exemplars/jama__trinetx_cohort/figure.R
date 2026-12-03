# JAMA exemplar: the TriNetX cohort template's cumulative-incidence figure (fig_km).
#
# Re-creates ~/NeuroVERT/trinetx-cohort-template/analysis/producers/02_fig_km.R on figlib's
# synthetic demo data: for each matched comparison, a cumulative-incidence curve titled
# "<exposure> vs <comparator>" in the arm colours (no legend) over its number-at-risk table, the
# pairs stacked in one column (heights 5 : 1.3 per pair), full JAMA width, height
# min(9.5 in, 3.1 in per comparison).
#   Rscript figlib/exemplars/jama__trinetx_cohort/figure.R    # -> figure_r.pdf / .png

here <- local({
  a <- grep("^--file=", commandArgs(FALSE), value = TRUE)
  if (length(a)) dirname(normalizePath(sub("^--file=", "", a[1]))) else getwd()
})
if (!exists("fl_use_journal")) source(file.path(here, "..", "..", "R", "load.R"))
demo <- function(name) utils::read.csv(file.path(here, "..", "..", "demo_data", paste0(name, ".csv")))

fl_use_journal("jama")
surv <- demo("survival")
# two generic matched comparisons built from the one synthetic cohort
spec <- list(
  transform(surv, group = c(Treatment = "Exposed A", Control = "Comparator")[group]),
  transform(surv[surv$female == 1, ], group = c(Treatment = "Exposed B", Control = "Comparator")[group]))

panels <- lapply(spec, function(d)
  fl_km(d, "time", "event", "group", at = seq(0, 60, 12), cumulative_incidence = TRUE,
        xlab = "Months since index"))
fig <- patchwork::wrap_plots(panels, ncol = 1)
h_mm <- min(9.5, 3.1 * length(spec)) * 25.4
fl_save(fig, file.path(here, "figure_r"), width = "double", height_mm = h_mm)
