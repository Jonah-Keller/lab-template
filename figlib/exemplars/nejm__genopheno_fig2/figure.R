# NEJM exemplar (R): the genotype-phenotype Figure 2 layout with the R ports of the nejm_plots kit.
# Adapted from ~/KundishoraLab/brain-avm/genotype-phenotype/analysis/geno_pheno/composers/fig2_nejm.py
# (a full-width forest over a Kaplan-Meier by score), 2026-12-03. Synthetic demo data, generic labels.
#   Rscript figlib/exemplars/nejm__genopheno_fig2/figure.R   # -> figure_r.pdf / .png
here <- local({
  a <- grep("^--file=", commandArgs(FALSE), value = TRUE)
  if (length(a)) dirname(normalizePath(sub("^--file=", "", a[1]))) else getwd()
})
source(file.path(here, "..", "..", "R", "load.R"))
source(file.path(here, "..", "..", "R", "make_gallery.R"))   # .demo()
fl_use_journal("nejm")
sg <- .demo("subgroups"); surv <- .demo("survival")
surv$Score <- paste("Score", (surv$age >= 65) + surv$female)

a <- fl_forest(sg, n = "n", group = "group", xlab = "Hazard ratio",
               favours = c("Treatment Better", "Control Better"), title = "Treatment Effect by Subgroup")
b <- fl_km(surv, group = "Score", ci = FALSE, xlab = "Time (mo)", title = "Time to Event by Score")
fig <- fl_compose(list(a, b), ncol = 1, heights = c(1.15, 1))
fl_save(fig, file.path(here, "figure_r"), width = "double", height_mm = 150, journal = "nejm")
