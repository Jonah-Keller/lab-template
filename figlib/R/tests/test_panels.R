# test_panels.R: every panel x journal builds and saves; formatters give exact strings.
#   Rscript figlib/R/tests/test_panels.R
# Plain stopifnot-style checks (testthat is optional and not required).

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
`%||%` <- function(a, b) if (is.null(a)) b else a
pkg_dir <- dirname(.test_here)
source(file.path(pkg_dir, "load.R"))
source(file.path(pkg_dir, "make_gallery.R"))

n_pass <- 0L; fails <- character(0)
check <- function(desc, expr) {
  ok <- tryCatch(isTRUE(expr), error = function(e) { message("  error: ", conditionMessage(e)); FALSE })
  if (ok) n_pass <<- n_pass + 1L else { fails <<- c(fails, desc); cat("FAIL:", desc, "\n") }
}
eq <- function(desc, got, want) {
  if (!identical(got, want)) cat(sprintf("  got %s, want %s\n", deparse(got), deparse(want)))
  check(desc, identical(got, want))
}

# ---- formatters ------------------------------------------------------------------------
eq("p nejm <0.001", fmt_p(0.0004, "nejm"), "P<0.001")
eq("p nejm 0.04", fmt_p(0.041, "nejm"), "P=0.04")
eq("p nejm 3 dp under 0.01", fmt_p(0.0042, "nejm"), "P=0.004")
eq("p jama <.001", fmt_p(0.0004, "jama"), "P < .001")
eq("p jama .04", fmt_p(0.041, "jama"), "P = .04")
eq("p jns", fmt_p(c(0.0004, 0.041), "jns"), c("p < 0.001", "p = 0.04"))
eq("p nature", fmt_p(c(0.0004, 0.041), "nature"), c("P < 0.001", "P = 0.04"))
eq("p nature >0.99", fmt_p(0.995, "nature"), "P > 0.99")
eq("p NA", fmt_p(NA, "nejm"), "NA")
eq("est nejm", fmt_est_ci(1.234, 0.981, 1.544, journal = "nejm"), "1.23 (0.98 to 1.54)")
eq("est jama", fmt_est_ci(1.234, 0.981, 1.544, journal = "jama"), "1.23 (95% CI, 0.98-1.54)")
eq("est nature", fmt_est_ci(1.234, 0.981, 1.544, journal = "nature"), "1.23 (95% CI 0.98–1.54)")
eq("est jns", fmt_est_ci(1.234, 0.981, 1.544, journal = "jns"), "1.23 (95% CI 0.98–1.54)")
eq("est jama negative", fmt_est_ci(-0.5, -1, 0.2, journal = "jama"), "-0.50 (95% CI, -1.00 to 0.20)")
eq("est digits", fmt_est_ci(1.2345, 0.98, 1.5, digits = 1, journal = "nejm"), "1.2 (1.0 to 1.5)")
eq("n pct", fmt_n_pct(12, 40), "12 (30.0%)")
eq("n pct vector", fmt_n_pct(c(1, 3), 3, digits = 0), c("1 (33%)", "3 (100%)"))

# ---- profiles --------------------------------------------------------------------------
check("five profiles", setequal(names(.fl_profiles()), c("nejm", "jama", "jns", "nature", "natneuro")))
fl_use_journal("nature")
check("active profile", identical(fl_journal()$key, "nature"))
check("theme base size", fl_theme("nejm")$text$size == 8 && fl_theme("nature")$text$size == 7)
check("unknown journal errors", inherits(try(fl_journal("lancet"), silent = TRUE), "try-error"))

# ---- every panel x journal builds and saves ---------------------------------------------
out <- file.path(tempdir(), "figlib_tests")
expected <- c("forest", "km", "violin", "boxdot", "scatter_fit", "bar_ci", "estimates", "dumbbell",
              "volcano", "heatmap", "love", "ps_mirror", "spline", "trajectory", "grotta", "consort",
              "roc", "calibration", "dotplot", "embedding", "spatial_map", "lollipop", "network", "upset",
              "sankey", "manhattan")
for (j in names(.fl_profiles())) {
  fl_use_journal(j)
  panels <- suppressWarnings(fl_gallery_panels(j))
  check(sprintf("%s: all contract panels present", j), setequal(names(panels), expected))
  for (nm in names(panels)) {
    pp <- panels[[nm]]
    f <- tryCatch(suppressWarnings(fl_save(pp[[1]], file.path(out, j, nm), width = pp[[2]],
                                           height_mm = pp[[3]], journal = j)),
                  error = function(e) { message("  ", j, "/", nm, ": ", conditionMessage(e)); character(0) })
    check(sprintf("%s/%s saves pdf+png", j, nm),
          length(f) == 2 && all(file.exists(f)) && all(file.size(f) > 1000))
  }
  comp <- fl_compose(list(panels$km[[1]], panels$violin[[1]]), ncol = 2, journal = j)
  want <- if (identical(fl_journal(j)$tag_case, "lower")) "a" else "A"
  check(sprintf("%s: compose tag case", j), identical(comp$patches$annotation$tag_levels, want))
}

# ---- argument branches -------------------------------------------------------------------
fl_use_journal("nejm")
cont <- .demo("continuous"); surv <- .demo("survival"); sg <- .demo("subgroups")
sp <- .demo("spline"); cons <- .demo("consort")
builds <- function(p) {
  f <- tempfile(fileext = ".png")
  grDevices::png(f); on.exit({ grDevices::dev.off(); unlink(f) })
  print(p); TRUE
}
check("violin paired", builds(fl_violin(cont, "group", "y", paired_id = "id")))
check("violin no box/points", builds(fl_violin(cont, "group", "y", points = FALSE, box = FALSE)))
check("km cumulative incidence + events", builds(fl_km(surv, "time", "event", "group",
      cumulative_incidence = TRUE, cumulative_events = TRUE, ci = FALSE, at = c(0, 12, 24, 36))))
check("km no risk table is ggplot", inherits(fl_km(surv, risk_table = FALSE), "ggplot"))
check("km show_p", builds(fl_km(surv, show_p = TRUE, journal = "jama")))
check("forest no text cols, linear", builds(fl_forest(sg, text_cols = FALSE, log = FALSE, ref = 0,
                                                     favours = NULL)))
check("forest title", builds(fl_forest(sg, n = "n", group = "group", title = "Subgroups")))
check("scatter loess, no group", builds(fl_scatter_fit(cont, "x", "y", method = "loess", ci = FALSE)))
check("heatmap data.frame, sequential", builds(fl_heatmap(
  data.frame(id = letters[1:5], a = 1:5, b = 5:1, c = c(2, 3, 1, 5, 4)), diverging = FALSE)))
check("spline with hist", builds(fl_spline(sp, ref = 1, hist = stats::runif(200, 10, 90))))
check("consort from list", builds(fl_consort(list(
  list(label = "Screened", n = 100, excluded = list(list(reason = "Ineligible", n = 20))),
  list(label = "Analysed", n = 80, excluded = list())))))
check("consort from data frame", builds(fl_consort(cons)))
check("custom palette", builds(fl_boxdot(cont, "group", "y", palette = c("grey20", "grey50", "grey80"))))
f <- fl_save(fl_boxdot(cont), file.path(out, "mm_width"), width = 120, height_mm = 80)
check("fl_save numeric width (mm)", all(file.exists(f)))
w <- tryCatch(fl_save(fl_boxdot(cont), file.path(out, "tall"), height_mm = 999, formats = "png"),
              warning = function(w) "warned")
check("fl_save caps height with warning", identical(w, "warned"))
check("fl_save strips extension", basename(fl_save(fl_boxdot(cont), file.path(out, "x.pdf"),
                                                   formats = "pdf")) == "x.pdf")

# ---- cell, link and ranked panels (same expected values as python/tests/test_new_panels.py) --------
cells <- .demo("cells"); mk <- .demo("markers"); mem <- .demo("membership"); gw <- .demo("gwas")
co <- .fl_combinations(data.frame(a = c(1, 1, 1, 0, 0), b = c(0, 0, 1, 1, 0)), c("a", "b"))
check("upset combinations", identical(co$n, c(2L, 1L, 1L)) && identical(co$a, c(1L, 1L, 0L)) &&
        identical(co$b, c(0L, 1L, 1L)))
co <- .fl_combinations(mem, c("Proteomics", "MRI", "Genotype", "Cognition"))
eq("upset demo counts", c(nrow(co), co$n[1], sum(co$n)), c(15L, 72L, sum(rowSums(mem[, -1]) > 0)))
mm <- .fl_masked(c(0, 1, 10, 11, 1200), 11)
eq("small counts masked", mm$text, c("0", "<11", "<11", "11", "1,200"))
eq("masked counts drawn at min_cell", mm$drawn, c(0, 11, 11, 11, 1200))
eq("no masking by default", .fl_masked(3, NULL)$text, "3")
bars <- fl_upset(mem, sets = names(mem)[-1], min_cell = 20)$data
check("upset draws no masked height", all(bars$y >= 20))
o <- .fl_chrom_order(c("chr10", "2", "X", "1", "MT"))
eq("chromosome order", o$order, c("1", "2", "10", "X", "MT"))
d <- data.frame(chrom = "1", pos = c(1e6, 3e6, 9e6, 2e7), p = c(1e-9, 1e-12, 1e-10, 1e-3), lab = letters[1:4])
eq("one label per locus", .fl_top_loci(d, 5e-8, 5)$lab, c("b", "c"))
check("embedding numeric", builds(fl_embedding(cells, color = "expression")))
check("embedding legend", builds(fl_embedding(cells, color = "cell_type", label = FALSE)))
cells$z <- cells$expression - 1
check("embedding signed", builds(fl_embedding(cells, color = "z")))
check("embedding no colour", builds(fl_embedding(cells)))
check("spatial map groups, y up", builds(fl_spatial_map(cells, "x_um", "y_um", "cell_type", 100, flip_y = FALSE)))
mk$fold <- 2^mk$log2fc
check("dotplot numeric x", builds(fl_dotplot(mk[mk$cell_type == "Neuron", ], "fold", "gene", "pct", "log2fc")))
check("dotplot sequential", builds(fl_dotplot(mk, "cell_type", "gene", "pct", "pct", diverging = FALSE)))
check("lollipop plain", builds(fl_lollipop(.demo("enrichment"), "term", "nes", sort = FALSE)))
nd <- .demo("nodes"); nd$x <- seq_len(nrow(nd)); nd$y <- (nd$x * 7) %% 5
check("network xy, numeric colour", builds(fl_network(.demo("edges"), nodes = nd, node_color = "log2fc", layout = "xy")))
check("network without nodes", builds(fl_network(.demo("edges"))))
check("network unknown node errors", inherits(try(fl_network(.demo("edges"), nodes = nd[1:3, ]), silent = TRUE), "try-error"))
check("sankey two stages", builds(fl_sankey(.demo("flow"), c("source", "status"), "n", show_n = FALSE)))
check("manhattan no label", builds(fl_manhattan(gw)))
eq("more than five colours are distinct", length(unique(.fl_cat_cols(fl_journal("nature"), letters[1:12]))), 12L)

# ---- no hardcoded hex colours in library code ---------------------------------------------
src <- unlist(lapply(list.files(file.path(pkg_dir, "R"), "\\.R$", full.names = TRUE), readLines))
check("no hex colours in R/*.R", !any(grepl("#[0-9A-Fa-f]{6}\\b", src)))

cat(sprintf("\n%d passed, %d failed\n", n_pass, length(fails)))
if (length(fails)) quit(status = 1)
