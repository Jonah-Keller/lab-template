# test_styles_jns.R: JNS panels render through the dispatch from demo data, report the journal
# version, and show one feature of the ported paper layout that the shared layout lacks.
#   Rscript figlib/R/tests/test_styles_jns.R

`%||%` <- function(a, b) if (is.null(a)) b else a
.test_here <- local({
  a <- grep("^--file=", commandArgs(FALSE), value = TRUE)
  h <- NULL
  for (i in rev(seq_len(sys.nframe()))) {
    f <- sys.frame(i)$ofile
    if (!is.null(f)) { h <- dirname(normalizePath(f)); break }
  }
  h %||% (if (length(a)) dirname(normalizePath(sub("^--file=", "", a[1]))) else getwd())
})
pkg_dir <- dirname(.test_here)
source(file.path(pkg_dir, "load.R"))
source(file.path(pkg_dir, "make_gallery.R"))

n_pass <- 0L; fails <- character(0)
check <- function(desc, expr) {
  ok <- tryCatch(isTRUE(expr), error = function(e) { message("  error: ", conditionMessage(e)); FALSE })
  if (ok) n_pass <<- n_pass + 1L else { fails <<- c(fails, desc); cat("FAIL:", desc, "\n") }
}
geoms <- function(p) vapply(p$layers, function(l) class(l$geom)[1], "")
main <- function(p) if (inherits(p, "patchwork")) p[[1]] else p
builds <- function(p) {
  f <- tempfile(fileext = ".png")
  on.exit(unlink(f))
  ggplot2::ggsave(f, p, width = 3.4, height = 3, dpi = 72)
  file.exists(f)
}

fl_use_journal("jns")
panels <- fl_gallery_panels("jns")
ported <- c("forest", "love", "ps_mirror", "spline", "scatter_fit", "boxdot", "violin", "heatmap",
            "bar_ci", "km")
src <- fl_style_source(journal = "jns")
for (p in ported) {
  check(paste("jns version used:", p), src$implementation[src$panel == p] == "journal" &&
          startsWith(src$source[src$panel == p], "~/NeuroVERT/"))
  check(paste("jns renders:", p), builds(panels[[p]][[1]]))
}

sg <- .demo("subgroups"); bal <- .demo("balance"); ps <- .demo("propensity"); sp <- .demo("spline")
cont <- .demo("continuous"); surv <- .demo("survival")

# forest: diamonds (shape 18), a separate "est (lo–hi)" column, no Favours text
f <- panels$forest[[1]]
check("forest is plot + text column", inherits(f, "patchwork") && length(f$patches$plots) == 1)
check("forest diamond markers", main(f)$layers[[3]]$aes_params$shape == 18)
check("forest estimate column", all(grepl("–", f[[2]]$data$annot)) && nrow(f[[2]]$data) == nrow(sg))

# love: grey connectors and stage colours (after = dark, before = blue)
lv <- fl_love(bal, "covariate", "smd_before", "smd_after", journal = "jns")
check("love connectors", "GeomSegment" %in% geoms(lv))
b <- ggplot2::ggplot_build(lv)
check("love colours", setequal(unique(b$data[[4]]$colour), c(.JNS$dark, .JNS$blue)))

# ps mirror: magenta control below zero, blue treated above, legend on top
pm <- fl_ps_mirror(ps, "ps", "treatment", journal = "jns")
bd <- ggplot2::ggplot_build(pm)$data[[1]]
check("ps mirror colours", setequal(unique(bd$fill), c(.JNS$magenta, .JNS$blue)))
check("ps mirror mirrored", min(bd$ymin) < 0 && max(bd$ymax) > 0)
check("ps mirror legend top", identical(pm$theme$legend.position, "top"))

# spline: rug of raw x instead of a histogram
spl <- fl_spline(sp, "x", "estimate", "lower", "upper", ref = 1, hist = "x", journal = "jns")
check("spline rug", "GeomRug" %in% geoms(spl) && !inherits(spl, "patchwork"))

# scatter / box / violin / bar
check("scatter ribbons + points", all(c("GeomPoint", "GeomSmooth") %in% geoms(panels$scatter_fit[[1]])))
bx <- ggplot2::ggplot_build(panels$boxdot[[1]])$data[[1]]
check("boxdot blue fill", all(bx$fill == .JNS$blue))
vi <- panels$violin[[1]]
check("violin mean diamond", any(vapply(vi$layers, function(l) identical(l$aes_params$shape, 18), TRUE)))
check("violin rotated labels", vi$theme$axis.text.x$angle == 30)
bc <- panels$bar_ci[[1]]
check("bar_ci from zero", ggplot2::ggplot_build(bc)$layout$panel_params[[1]]$y.range[1] == 0)

# heatmap: values written on a small matrix only
m <- matrix(round(stats::rnorm(20), 2), 5, dimnames = list(letters[1:5], LETTERS[1:4]))
check("heatmap values small", "GeomText" %in% geoms(fl_heatmap(m, journal = "jns")))
check("heatmap no values large", !"GeomText" %in% geoms(panels$heatmap[[1]]))

# km: no CI ribbon, risk table without title, labels and counts in the stratum colours
k <- panels$km[[1]]
check("km no ribbon", !"GeomRibbon" %in% geoms(main(k)))
tb <- ggplot2::ggplot_build(k[[2]])$data
check("km table coloured", setequal(unique(tb[[1]]$colour), unname(.JNS_PALETTE[1:2])) &&
        is.null(k[[2]]$labels$title))
check("km percent axis", main(k)$scales$get_scales("y")$labels(1) == "100.0%")

# ---- new panels ---------------------------------------------------------------------------------
set.seed(42)
n <- 600; y <- stats::rbinom(n, 1, 0.4)
s <- stats::plogis(-0.4 + 1.6 * (y - 0.4) + stats::rnorm(n))
pd <- data.frame(outcome = y, model = s, score = s + stats::rnorm(n, 0, 0.15),
                 cohort = ifelse(seq_len(n) %% 2 == 1, "A", "B"))
a <- .jns_auc_delong(y, s)
w <- stats::wilcox.test(s[y == 1], s[y == 0], exact = FALSE)$statistic / (sum(y) * sum(1 - y))
check("auc = Mann-Whitney", abs(a[["auc"]] - unname(w)) < 1e-12 && a[["lower"]] < a[["auc"]])
r <- fl_roc_jns(pd, score = c("model", "score"), ci = TRUE)
check("roc legend has AUC + CI", all(grepl("AUC = 0\\.\\d{3}, 95% CI", levels(r$data$model))))
check("roc renders", builds(r))
check("roc by group", nlevels(fl_roc_jns(pd, score = "model", group = "cohort")$data$model) == 2)
cl <- fl_calibration_jns(pd, prob = "model")
check("calibration has strip", inherits(cl, "patchwork") && length(cl$patches$plots) == 1)
check("calibration points <= bins", nrow(cl[[1]]$layers[[3]]$data) <= 10)
check("calibration renders", builds(cl))
check("calibration no strip", builds(fl_calibration_jns(pd, prob = "model", hist = FALSE, group = "cohort")))

cat(sprintf("\n%d passed, %d failed\n", n_pass, length(fails)))
if (length(fails)) quit(status = 1)
