# JNS exemplar: the ASCEND prediction-model figure (ROC + calibration, development and validation).
#
# Re-creates the layout of the ASCEND JNS paper's Figure 2 composer
# (~/NeuroVERT/causal_ml/scripts/make_figure2_extval_postop_v4.R: (A | B) / (C | D), tags A-D)
# with figlib's JNS panels. The paper's panels B-C (predicted-probability densities) are replaced
# by calibration panels; predicted probabilities are simulated here (seed 42), not taken from the
# paper. The R simulation draws its own numbers, so values differ from figure.py.
#   Rscript figlib/exemplars/jns__ascend_prediction/figure.R

here <- local({
  a <- grep("^--file=", commandArgs(FALSE), value = TRUE)
  if (length(a)) dirname(normalizePath(sub("^--file=", "", a[1]))) else getwd()
})
source(file.path(here, "..", "..", "R", "load.R"))

simulate <- function(seed = 42) {
  set.seed(seed)
  spec <- list(c("Development (holdout)", 400, 0), c("Validation cohort 1", 300, 0.3),
               c("Validation cohort 2", 200, -0.2))
  do.call(rbind, lapply(spec, function(s) {
    n <- as.integer(s[2]); shift <- as.numeric(s[3])
    x1 <- stats::rnorm(n); x2 <- stats::rnorm(n)
    y <- stats::rbinom(n, 1, stats::plogis(-0.3 + 1.2 * x1 + 0.8 * x2 + shift))
    data.frame(cohort = s[1], outcome = y,
               model = stats::plogis(-0.3 + 1.1 * x1 + 0.75 * x2 + stats::rnorm(n, 0, 0.4)),
               score = pmin(pmax(round(2 + 1.2 * x1 + 0.8 * x2), 0), 6),
               reference = stats::plogis(-0.3 + 0.9 * x1))
  }))
}

d <- simulate()
dev <- d[d$cohort == "Development (holdout)", ]
fl_use_journal("jns")
pa <- fl_roc_jns(dev, score = c("model", "score", "reference"), ci = TRUE,
                 labels = c("Model", "Point score", "Reference model"))
pb <- fl_calibration_jns(dev, prob = "model")
pc <- fl_roc_jns(d, score = "score", group = "cohort")
pd <- fl_calibration_jns(d, prob = "model", group = "cohort", hist = FALSE)
fig <- fl_compose(list(pa, pb, pc, pd), ncol = 2, journal = "jns")
fl_save(fig, file.path(here, "figure_r"), width = "double", height_mm = 175, journal = "jns")
