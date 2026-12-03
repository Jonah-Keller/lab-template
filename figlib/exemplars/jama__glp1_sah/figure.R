# JAMA exemplar: the glp1-sah main cumulative-incidence figure (Figure 2), panels A and B.
#
# Re-creates km_figure() from ~/NeuroVERT/glp1-sah-v10/analysis/producers/01_figures_jama.py on
# figlib's synthetic demo data, with the R JAMA panels: one cumulative-incidence panel per main
# comparison stacked full width, the letter in each bold title. The R JAMA KM follows the lab's R
# template (trinetx-cohort-template), so the arm key is a bottom legend here rather than the
# Python version's boxed legend; see README.md.
#   Rscript figlib/exemplars/jama__glp1_sah/figure.R          # -> figure_r.pdf / .png

here <- local({
  a <- grep("^--file=", commandArgs(FALSE), value = TRUE)
  if (length(a)) dirname(normalizePath(sub("^--file=", "", a[1]))) else getwd()
})
if (!exists("fl_use_journal")) source(file.path(here, "..", "..", "R", "load.R"))
demo <- function(name) utils::read.csv(file.path(here, "..", "..", "demo_data", paste0(name, ".csv")))

fl_use_journal("jama")
surv <- demo("survival")
surv$group <- c(Treatment = "Exposed", Control = "Comparator")[surv$group]   # generic arm labels
comparisons <- list(A = list("Primary comparison", surv),
                    B = list("Comparison restricted to age 65 years or older", surv[surv$age >= 65, ]))

panels <- lapply(names(comparisons), function(k) {
  cmp <- comparisons[[k]]
  fl_km(cmp[[2]], "time", "event", "group", at = seq(0, 60, 12), cumulative_incidence = TRUE,
        show_p = TRUE, xlab = "Time since index, mo",
        ylab = "Cumulative incidence of the outcome (%)", title = paste0(k, "   ", cmp[[1]]))
})
fig <- patchwork::wrap_plots(panels, ncol = 1)
fl_save(fig, file.path(here, "figure_r"), width = "double", height_mm = 105 * length(panels))
