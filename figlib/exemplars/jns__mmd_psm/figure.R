# JNS exemplar: a propensity-matched cohort figure in the MMD style (love + PS mirror + forest).
#
# Re-creates the PSM figure the MMD project builds from its plot set (~/NeuroVERT/MMD/code/plots/
# plot_love.R, plot_ps_mirror.R, plot_forest.R, called from analysis/02_example_analysis/
# manuscript.Rmd), on figlib's synthetic demo data.
#   Rscript figlib/exemplars/jns__mmd_psm/figure.R

here <- local({
  a <- grep("^--file=", commandArgs(FALSE), value = TRUE)
  if (length(a)) dirname(normalizePath(sub("^--file=", "", a[1]))) else getwd()
})
source(file.path(here, "..", "..", "R", "load.R"))
demo <- function(name) utils::read.csv(file.path(here, "..", "..", "demo_data", paste0(name, ".csv")))

fl_use_journal("jns")
bal <- demo("balance"); ps <- demo("propensity"); sg <- demo("subgroups")

pa <- fl_love(bal, "covariate", "smd_before", "smd_after")             # A: balance
pb <- fl_ps_mirror(ps, "ps", "treatment")                               # B: PS overlap
pc <- fl_forest(sg, "label", "estimate", "lower", "upper")              # C: subgroup HRs

fig <- fl_compose(list(pa, pb, pc), ncol = 2, journal = "jns") +
  patchwork::plot_layout(design = "AB\nCC")
fl_save(fig, file.path(here, "figure_r"), width = "double", height_mm = 150, journal = "jns")
