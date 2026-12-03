# test_styles_nejm.R: the NEJM ports render from demo data, are the ones dispatch picks, and keep one
# structural feature of the nejm_plots design each (docs/PORTING.md rule 7).
#   Rscript figlib/R/tests/test_styles_nejm.R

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
builds <- function(p) {
  f <- tempfile(fileext = ".png")
  grDevices::png(f, width = 7, height = 5, units = "in", res = 72); on.exit({ grDevices::dev.off(); unlink(f) })
  print(p); TRUE
}
geoms <- function(p) vapply(p$layers, function(l) class(l$geom)[1], "")
texts <- function(p) unlist(lapply(p$layers, function(l) {
  d <- if (is.data.frame(l$data)) l$data else NULL
  c(l$aes_params$label, if (!is.null(d) && "label" %in% names(d)) as.character(d$label),
    if (!is.null(d) && "lab" %in% names(d)) as.character(d$lab))
}))

ported <- c("km", "forest", "grotta", "violin", "boxdot", "scatter_fit", "estimates", "trajectory",
            "volcano", "consort")
fl_use_journal("nejm")
src <- fl_style_source(ported, "nejm")
for (p in ported) {
  check(sprintf("%s: nejm version used", p), src$implementation[src$panel == p] == "journal")
  check(sprintf("%s: source names the kit", p), grepl("nejm_plots", src$source[src$panel == p]))
}

# every port through the gallery's calls, saved
panels <- suppressWarnings(fl_gallery_panels("nejm"))
out <- file.path(tempdir(), "figlib_nejm")
for (nm in ported) {
  pp <- panels[[nm]]
  f <- tryCatch(fl_save(pp[[1]], file.path(out, nm), width = pp[[2]], height_mm = pp[[3]], journal = "nejm"),
                error = function(e) { message("  ", nm, ": ", conditionMessage(e)); character(0) })
  check(sprintf("%s saves pdf+png", nm), length(f) == 2 && all(file.size(f) > 1000))
}

surv <- .demo("survival"); sg <- .demo("subgroups"); cont <- .demo("continuous")
ord <- .demo("ordinal"); traj <- .demo("trajectory"); de <- .demo("diffexp"); cons <- .demo("consort")

# minimal calls (data + journal only)
check("km minimal", builds(fl_km(surv, journal = "nejm")))
check("forest minimal", builds(fl_forest(sg, journal = "nejm")))
check("grotta minimal", builds(fl_grotta(ord, journal = "nejm")))
check("violin minimal", builds(fl_violin(cont, journal = "nejm")))
check("boxdot minimal", builds(fl_boxdot(cont, journal = "nejm")))
check("scatter minimal", builds(fl_scatter_fit(cont, journal = "nejm")))
check("estimates minimal", builds(fl_estimates(sg, journal = "nejm")))
check("trajectory minimal", builds(fl_trajectory(traj, journal = "nejm")))
check("volcano minimal", builds(fl_volcano(de, journal = "nejm")))
check("consort minimal", builds(fl_consort(cons, journal = "nejm")))

# KM: the at-risk table is its own row, titled "No. at Risk", one row per arm, one count per tick
k <- fl_km(surv, at = c(0, 12, 24, 36), journal = "nejm")
check("km is km + table patchwork", inherits(k, "patchwork") && length(k$patches$plots) == 1)
tab <- k$data %||% NULL
rt <- k[[2]]
check("km table title", identical(rt$labels$title, "No. at Risk"))
check("km table counts", nrow(rt$data) == 4 * length(unique(surv$group)))
check("km censor ticks", "GeomPoint" %in% geoms(k[[1]]) &&
        any(vapply(k[[1]]$layers, function(l) identical(l$aes_params$shape, "|"), TRUE)))
check("km key inside top right", identical(k[[1]]$theme$legend.position.inside, c(1, 1)))
check("km percent axis", isTRUE(all.equal(k[[1]]$coordinates$limits$y, c(0, 100))))
k2 <- fl_km_nejm(surv, medians = TRUE, cumulative_events = TRUE, show_p = TRUE)
check("km events in table", any(grepl("\\(", k2[[2]]$data$lab)))
check("km P in panel", any(grepl("^P", texts(k2[[1]]))))
check("km no table is ggplot", inherits(fl_km(surv, risk_table = FALSE, journal = "nejm"), "ggplot") &&
        !inherits(fl_km(surv, risk_table = FALSE, journal = "nejm"), "patchwork"))

# forest: three columns + arrow strip; stripes on every other row; "Better"/"Favours" labels
fo <- fl_forest(sg, n = "n", group = "group", favours = c("Treatment Better", "Control Better"), journal = "nejm")
top <- fo[[1]]
left <- top[[1]]; mid <- top[[2]]
rows <- .nejm_forest_rows(sg, "label", "estimate", "lower", "upper", "n", "group")
check("forest stripes every other row", nrow(left$layers[[1]]$data) == ceiling(nrow(rows) / 2))
check("forest squares", any(vapply(mid$layers, function(l) identical(l$aes_params$shape, 15), TRUE)))
check("forest arrows strip", length(fo$patches$plots) >= 1 &&
        any(grepl("Better", texts(fo[[2]][[2]]))))
check("forest header", "Hazard Ratio (95% CI)" %in% texts(top[[3]]))
check("forest linear, no text", builds(fl_forest(sg, text_cols = FALSE, log = FALSE, ref = 0, favours = NULL,
                                                 journal = "nejm")))

# Grotta: dashed connectors between adjacent bars (K per gap), one-row legend
g <- fl_grotta(ord, journal = "nejm")
seg <- g$layers[[which(geoms(g) == "GeomSegment")]]
K <- length(unique(ord$category)); G <- length(unique(ord$group))
check("grotta connectors", nrow(seg$data) == K * (G - 1) && identical(seg$aes_params$linetype, "32"))
check("grotta stepped legend", identical(g$scales$get_scales("fill")$guide$params$nrow, 1) ||
        identical(g$scales$get_scales("fill")$guide$params$nrow, 1L) ||
        grepl("nrow", paste(deparse(g$scales$get_scales("fill")$guide), collapse = "")))

# violin: polygons + IQR bars + sina points, labels carry n
v <- fl_violin(cont, "group", "y", journal = "nejm")
check("violin polygon + points", all(c("GeomPolygon", "GeomPoint") %in% geoms(v)))
check("violin n labels", all(grepl("\\(n=", ggplot2::ggplot_build(v)$layout$panel_params[[1]]$x$get_labels())))
check("violin paired", builds(fl_violin(cont, "group", "y", paired_id = "id", journal = "nejm")))

# box: drawn boxes (rects) with caps, points
b <- fl_boxdot(cont, "group", "y", journal = "nejm")
check("boxdot rect boxes", "GeomRect" %in% geoms(b) && sum(geoms(b) == "GeomSegment") == 5)
check("boxdot custom palette", builds(fl_boxdot(cont, "group", "y", palette = c("grey20", "grey50", "grey80"),
                                                journal = "nejm")))

# scatter: direct labels at fit ends, no legend
s <- fl_scatter_fit(cont, "x", "y", group = "group", journal = "nejm")
check("scatter direct labels", "GeomText" %in% geoms(s))
check("scatter loess", builds(fl_scatter_fit(cont, "x", "y", method = "loess", journal = "nejm")))

# estimates: vertical point-range with dashed reference
e <- fl_estimates_nejm(sg, ref = 1)
check("estimates dashed ref", "GeomHline" %in% geoms(e) && "GeomErrorbar" %in% geoms(e))

# trajectory: one band per group plus band edges
tj <- fl_trajectory(traj, journal = "nejm")
check("trajectory bands", sum(geoms(tj) == "GeomRibbon") == 1 + length(unique(traj$group)))

# volcano: italic stacked labels with leaders
vo <- fl_volcano(de, label = "feature", journal = "nejm")
tl <- vo$layers[[which(geoms(vo) == "GeomText")]]
check("volcano italic labels", identical(tl$aes_params$fontface, "italic") && nrow(tl$data) <= 10)

# consort: boxes and arrows in inch units, count-first text
co <- fl_consort(cons, journal = "nejm")
check("consort boxes", "GeomRect" %in% geoms(co) && any(grepl("^1,240 ", co$layers[[3]]$data$label)))
check("consort from list", builds(fl_consort(list(
  list(label = "Screened", n = 100, excluded = list(list(reason = "Ineligible", n = 20))),
  list(label = "Analysed", n = 80, excluded = list())), journal = "nejm")))

# no hex literals in the NEJM files either
srcs <- unlist(lapply(list.files(file.path(pkg_dir, "R"), "^style_nejm_.*\\.R$", full.names = TRUE), readLines))
check("no hex colours in style_nejm_*.R", !any(grepl("#[0-9A-Fa-f]{6}\\b", srcs)))

cat(sprintf("\n%d passed, %d failed\n", n_pass, length(fails)))
if (length(fails)) quit(status = 1)
