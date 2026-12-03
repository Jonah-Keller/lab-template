# make_gallery.R: render every panel x journal from demo data.
#   Rscript figlib/R/make_gallery.R            (from the repo root, or anywhere)
# Writes figlib/gallery/R/<journal>/<panel>.png (+ composite.png). File names match the
# Python gallery: <panel> is the contract name without the fl_ prefix.
# Sourcing this file (e.g. from tests) only defines fl_gallery_panels(); it renders when run
# with Rscript.

.gallery_here <- local({
  h <- NULL
  for (i in rev(seq_len(sys.nframe()))) {
    f <- sys.frame(i)$ofile
    if (!is.null(f)) { h <- dirname(normalizePath(f)); break }
  }
  if (is.null(h)) {
    a <- grep("^--file=", commandArgs(FALSE), value = TRUE)
    h <- if (length(a)) dirname(normalizePath(sub("^--file=", "", a[1]))) else getwd()
  }
  h
})
if (!exists("fl_use_journal")) source(file.path(.gallery_here, "load.R"))

.demo <- function(name) {
  utils::read.csv(file.path(dirname(.gallery_here), "demo_data", paste0(name, ".csv")),
                  stringsAsFactors = FALSE, check.names = FALSE)
}

# Heatmap demo: no matrix CSV exists, so build one from diffexp.csv: the 20 strongest
# features x 8 synthetic samples (4 control, 4 case), seed 42, row z-scored.
.demo_matrix <- function() {
  de <- .demo("diffexp")
  top <- utils::head(de[order(de$p), ], 20)
  set.seed(42)
  grp <- rep(c(-0.5, 0.5), each = 4)
  m <- t(vapply(top$effect, function(e) e * grp + stats::rnorm(8, 0, 0.4), numeric(8)))
  dimnames(m) <- list(top$feature, c(paste0("Control ", 1:4), paste0("Case ", 1:4)))
  t(scale(t(m)))
}

# Returns list(panel_name = list(plot, width, height_mm)).
fl_gallery_panels <- function(journal) {
  surv <- .demo("survival"); sg <- .demo("subgroups"); cont <- .demo("continuous")
  de <- .demo("diffexp"); bal <- .demo("balance"); ps <- .demo("propensity")
  sp <- .demo("spline"); traj <- .demo("trajectory"); ord <- .demo("ordinal")
  cons <- .demo("consort"); pred <- .demo("prediction")
  sg$group[is.na(sg$group)] <- ""
  means <- do.call(rbind, lapply(split(cont$y, cont$group), function(v) {
    se <- stats::sd(v) / sqrt(length(v))
    data.frame(estimate = mean(v), lower = mean(v) - 1.96 * se, upper = mean(v) + 1.96 * se)
  }))
  means$group <- rownames(means)
  j <- journal
  list(
    forest = list(fl_forest(sg, "label", "estimate", "lower", "upper", n = "n", group = "group",
                            favours = c("Favours treatment", "Favours control"), journal = j),
                  "double", 80),
    km = list(fl_km(surv, "time", "event", "group", show_p = identical(j, "nejm"),
                    xlab = "Months since randomization", journal = j), "single", 80),
    violin = list(fl_violin(cont, "group", "y", ylab = "Outcome score", xlab = NULL, journal = j),
                  "single", 60),
    boxdot = list(fl_boxdot(cont, "group", "y", ylab = "Outcome score", xlab = NULL, journal = j),
                  "single", 60),
    scatter_fit = list(fl_scatter_fit(cont, "x", "y", group = "group", xlab = "Age (yr)",
                                      ylab = "Outcome score", journal = j), "single", 65),
    bar_ci = list(fl_bar_ci(means, "group", "estimate", "lower", "upper", xlab = NULL,
                            ylab = "Mean outcome score", journal = j), "single", 60),
    estimates = list(fl_estimates(sg, "label", "estimate", "lower", "upper",
                                  xlab = "Hazard ratio (95% CI)", journal = j), "single", 60),
    dumbbell = list(fl_dumbbell(bal, "covariate", "smd_before", "smd_after",
                                xlab = "Standardized mean difference", journal = j), "single", 60),
    volcano = list(fl_volcano(de, "effect", "p", label = "feature", journal = j), "single", 70),
    heatmap = list(fl_heatmap(.demo_matrix(), journal = j, legend_title = "z score"), "single", 80),
    love = list(fl_love(bal, "covariate", "smd_before", "smd_after", journal = j), "single", 60),
    ps_mirror = list(fl_ps_mirror(ps, "ps", "treatment", journal = j), "single", 60),
    spline = list(fl_spline(sp, "x", "estimate", "lower", "upper", ref = 1, xlab = "Exposure",
                            ylab = "Hazard ratio (95% CI)", journal = j), "single", 60),
    trajectory = list(fl_trajectory(traj, "time", "estimate", "lower", "upper", "group",
                                    xlab = "Months", ylab = "Mean score (95% CI)", journal = j),
                      "single", 60),
    grotta = list(fl_grotta(ord, "group", "category", "proportion",
                            xlab = "Patients (%)", journal = j), "double", 45),
    consort = list(fl_consort(fl_consort_steps(cons), journal = j), "single", 80),
    roc = list(fl_roc(pred, score = c("score", "score_simple"), journal = j), "single", 75),
    calibration = list(fl_calibration(pred, journal = j), "single", 80)
  )
}

fl_render_gallery <- function(out_root = file.path(dirname(.gallery_here), "gallery", "R"),
                              journals = names(.fl_profiles()), formats = "png") {
  n <- 0L
  for (j in journals) {
    fl_use_journal(j)
    out <- file.path(out_root, j)
    panels <- fl_gallery_panels(j)
    for (nm in names(panels)) {
      pp <- panels[[nm]]
      fl_save(pp[[1]], file.path(out, nm), width = pp[[2]], height_mm = pp[[3]], journal = j,
              formats = formats)
      n <- n + 1L
    }
    comp <- fl_compose(list(panels$km[[1]], panels$volcano[[1]], panels$violin[[1]],
                            panels$love[[1]]), ncol = 2, journal = j)
    fl_save(comp, file.path(out, "composite"), width = "double", height_mm = 150, journal = j,
            formats = formats)
    n <- n + 1L
    cat(sprintf("gallery: %s done\n", j))
  }
  invisible(n)
}

if (sys.nframe() == 0L) {
  n <- fl_render_gallery()
  cat(sprintf("gallery: %d files written\n", n))
}
