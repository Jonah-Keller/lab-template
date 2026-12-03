# Nature exemplar: an omics figure in the gotham style (volcano, heatmap, boxes, composition).
#
# R twin of figure.py: the layout of a gotham main figure as assembled by ~/KundishoraLab/brain-avm/
# gotham/scripts/07_manuscript_figures/_composites/assemble.py (volcano, paired boxes, stacked
# composition) plus the BioMe-library heatmap, on figlib's synthetic demo data.
#   Rscript figlib/exemplars/nature__gotham/figure.R

here <- local({
  a <- grep("^--file=", commandArgs(FALSE), value = TRUE)
  if (length(a)) dirname(normalizePath(sub("^--file=", "", a[1]))) else getwd()
})
source(file.path(here, "..", "..", "R", "load.R"))
source(file.path(here, "..", "..", "R", "make_gallery.R"))   # .demo(), .demo_matrix()
fl_use_journal("nature")

p_a <- fl_volcano(.demo("diffexp"), "effect", "p", label = "feature", n_label = 12, journal = "nature")
p_b <- fl_heatmap(.demo_matrix(), legend_title = "z score", journal = "nature")
p_c <- fl_boxdot(.demo("continuous"), "group", "y", ylab = "Module score", journal = "nature")
p_d <- fl_grotta(.demo("ordinal"), "group", "category", "proportion", xlab = "Share of cells (%)",
                 journal = "nature") + ggplot2::labs(fill = "Class")

fig <- fl_compose(list(p_a, p_b, p_c, p_d), ncol = 2, widths = c(1.25, 1), journal = "nature")
fl_save(fig, file.path(here, "figure_r"), width = "double", height_mm = 130, journal = "nature")
