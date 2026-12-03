# test_styles_jama.R: the JAMA journal versions (R/style_jama_*.R) render from demo data, are the
# ones dispatched, keep the shared signature, and show the paper's layout rather than the shared one.
#   Rscript figlib/R/tests/test_styles_jama.R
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
if (!exists("fl_use_journal")) source(file.path(pkg_dir, "load.R"))
source(file.path(pkg_dir, "make_gallery.R"))

n_pass <- 0L; fails <- character(0)
check <- function(desc, expr) {
  ok <- tryCatch(isTRUE(expr), error = function(e) { message("  error: ", conditionMessage(e)); FALSE })
  if (ok) n_pass <<- n_pass + 1L else { fails <<- c(fails, desc); cat("FAIL:", desc, "\n") }
}
builds <- function(p) {
  f <- tempfile(fileext = ".png")
  grDevices::png(f, width = 1600, height = 1200, res = 300); on.exit({ grDevices::dev.off(); unlink(f) })
  print(p); TRUE
}
geoms <- function(p) unname(vapply(p$layers, function(l) class(l$geom)[1], ""))
H <- .fl_jama_house(fl_journal("jama"))
ported <- c("km", "forest", "consort", "love", "ps_mirror", "scatter_fit", "spline", "estimates")

# ---- dispatch, provenance, signature -----------------------------------------------------------
src <- fl_style_source(journal = "jama")
for (p in ported) {
  check(sprintf("jama/%s dispatches to the journal version", p),
        src$implementation[src$panel == p] == "journal" && startsWith(src$source[src$panel == p], "~/"))
  sh <- formals(get(paste0("fl_", p, "_shared")))
  mine <- formals(get(paste0("fl_", p, "_jama")))
  check(sprintf("jama/%s keeps the shared arguments and defaults", p),
        all(names(sh) %in% names(mine)) &&
          all(mapply(identical, as.list(sh), as.list(mine)[names(sh)])))
}

# ---- every ported panel renders from the gallery's demo calls -----------------------------------
gp <- suppressWarnings(fl_gallery_panels("jama"))
for (p in ported) check(sprintf("jama/%s renders", p), builds(gp[[p]][[1]]))
check("no hex colours in style_jama_*.R",
      !any(grepl("#[0-9A-Fa-f]{6}\\b", unlist(lapply(list.files(file.path(pkg_dir, "R"), "^style_jama_.*\\.R$",
                                                                  full.names = TRUE), readLines)))))

surv <- .demo("survival"); sg <- .demo("subgroups"); sg$group[is.na(sg$group)] <- ""
bal <- .demo("balance"); psd <- .demo("propensity"); cont <- .demo("continuous")
sp <- .demo("spline"); cons <- .demo("consort")

# ---- structural features of the paper's layouts ---------------------------------------------------
km <- fl_km(surv, journal = "jama")
pk <- km[[1]]; rt <- km[[2]]
check("km: boxed legend above the plot", inherits(km, "patchwork") &&
        identical(pk$theme$legend.position, "top") &&
        identical(pk$theme$legend.background$colour, H$legend_edge))
at_km <- ggplot2::layer_data(rt, 1)
n_arms <- length(unique(surv$group)); n_at <- length(unique(at_km$x))
rt_labs <- rt$scales$get_scales("y")$labels
check("km: risk table is title + plain arm names + one count per arm and time",
      length(rt_labs) == 1 + n_arms && nrow(at_km) == n_arms * n_at &&
        is.call(rt_labs[[1]]) && all(vapply(rt_labs[-1], is.character, TRUE)) &&
        identical(rt$theme$axis.text.y$colour, "black"))
check("km: percent scale to 100", identical(pk$scales$get_scales("y")$limits, c(0, 100)))
ci <- fl_km(surv, cumulative_incidence = TRUE, show_p = TRUE, cumulative_events = TRUE,
            journal = "jama")
ci_main <- ci[[1]]
check("km: cumulative incidence, log-rank P, cumulative events block", builds(ci) &&
        ci_main$labels$y == "Cumulative incidence, %" &&
        any(grepl("^Log-rank P", unlist(lapply(ci_main$layers, function(l) l$aes_params$label)))) &&
        any(vapply(ci[[2]]$scales$get_scales("y")$labels, function(l) identical(deparse(l), 'bold("Cumulative events")'), TRUE)))
ins <- fl_km(surv, cumulative_incidence = TRUE, inset = TRUE, journal = "jama")
check("km: zoom inset", builds(ins) && inherits(ins[[1]], "inset_patch"))

fo <- fl_forest(sg, n = "n", group = "group",
                favours = c("Favours treatment", "Favours control"), journal = "jama")
check("forest: text table + forest", inherits(fo, "patchwork"))
pt <- fo[[1]]; pf <- fo[[2]]
hdr_txt <- unlist(lapply(pt$layers, function(l) as.character(l$data$label)))
check("forest: Subgroup, No. and HR (95% CI) headers",
      all(c("Subgroup", "No.", "HR (95% CI)") %in% hdr_txt))
sq <- Filter(function(l) identical(l$aes_params$shape, 22), pf$layers)
check("forest: one slate square per estimate",
      length(sq) == 1 && nrow(pf$data) == sum(!is.na(sg$estimate)) && sq[[1]]$aes_params$colour == H$slate)
check("forest: no row striping (no rect layers)", !any(c(geoms(pt), geoms(pf)) %in% c("GeomRect", "GeomTile")))
dot <- Filter(function(l) identical(l$aes_params$linetype, "13"), pf$layers)
check("forest: one dotted null line running into the header",
      length(dot) == 1 && dot[[1]]$data$y > 0)
check("forest: bold Favors label in the header",
      any(vapply(pf$layers, function(l) identical(l$aes_params$label, "Favours treatment") &&
                   identical(l$aes_params$fontface, "bold"), TRUE)))
gh <- transform(sg, h = seq_len(nrow(sg)) %% 2 == 0)
fh <- fl_forest(gh, group = "group", hollow = "h", journal = "jama")
check("forest: hollow rows get open squares",
      sum(ggplot2::layer_data(fh[[2]], 3)$fill == "white") == sum(gh$h))
f2 <- fl_forest(sg, text_cols = FALSE, favours = NULL, journal = "jama")
check("forest: no text columns, one y label per row", builds(f2) &&
        length(f2$scales$get_scales("y")$labels) == nrow(sg))
check("forest: linear", builds(fl_forest(sg, text_cols = FALSE, log = FALSE, ref = 0,
                                         favours = NULL, journal = "jama")))

co <- fl_consort(cons, journal = "jama")
n_steps <- length(fl_consort_steps(cons))
n_ex <- sum(vapply(fl_consort_steps(cons)[-n_steps], function(s) length(s$excluded) > 0, TRUE))
rect_l <- Filter(function(l) inherits(l$geom, "GeomRect"), co$layers)
check("consort: one pale box per step and per exclusion",
      length(rect_l) == 1 && nrow(rect_l[[1]]$data) == n_steps + n_ex &&
        rect_l[[1]]$aes_params$fill == H$box_fill)
arms <- list(list(label = "Exposed", n = 200, excluded = list(list(reason = "Lost", n = 5)),
                  analyzed = list(label = "Analyzed", n = 195)),
             list(label = "Comparator", n = 200, excluded = list(list(reason = "Lost", n = 4)),
                  analyzed = list(label = "Analyzed", n = 196)))
co2 <- fl_consort(cons, journal = "jama", arms = arms)
check("consort: two arms under one matched-cohort ellipse",
      builds(co2) && sum(geoms(co2) == "GeomPolygon") == 1)

lv <- fl_love(bal, journal = "jama")
check("love: no legend, gold dashed threshold, open-then-filled points",
      identical(lv$theme$legend.position, "none") &&
        any(vapply(lv$layers, function(l) identical(l$aes_params$colour, H$threshold), TRUE)) && builds(lv))
check("love: rows sorted by imbalance before", identical(levels(lv$data$char),
        as.character(bal$covariate[order(abs(bal$smd_before))])))

pm <- fl_ps_mirror(psd, journal = "jama")
check("ps_mirror: percentage overlay (no negative half)", pm$labels$y == "Patients, %" &&
        min(ggplot2::layer_data(pm, 1)$ymin) >= 0)
check("ps_mirror: before outlines with matched", builds(fl_ps_mirror_jama(
  transform(psd, m = seq_len(nrow(psd)) %% 3 > 0), matched = "m", journal = "jama")))

sf <- fl_scatter_fit(cont, "x", "y", group = "group", journal = "jama")
check("scatter_fit: points + one pooled near-black fit, legend on top",
      identical(geoms(sf), c("GeomPoint", "GeomSmooth")) &&
        identical(sf$layers[[2]]$aes_params$colour, H$fit) && identical(sf$theme$legend.position, "top"))
check("scatter_fit: per-group fits", builds(fl_scatter_fit_jama(cont, "x", "y", group = "group",
                                                                per_group = TRUE, journal = "jama")))

spl <- fl_spline(sp, hist = stats::runif(200, 10, 90), journal = "jama")
check("spline: ribbon, navy line, dashed null, faint rug",
      identical(geoms(spl), c("GeomRibbon", "GeomLine", "GeomHline", "GeomPoint")) &&
        identical(spl$layers[[2]]$aes_params$colour, H$spline) && spl$layers[[4]]$aes_params$alpha < 0.1)

es <- fl_estimates_jama(transform(sg, cmp = ifelse(seq_len(nrow(sg)) %% 2 == 0, "A vs B", "A vs C")),
                        group = "cmp", log = TRUE, journal = "jama")
check("estimates: grouped squares on a log axis with the null at 1",
      builds(es) && identical(es$layers[[3]]$aes_params$shape, 15) &&
        isTRUE(es$layers[[1]]$data$xintercept == 1) && es$scales$get_scales("x")$trans$name == "log-10")

cat(sprintf("\n%d passed, %d failed\n", n_pass, length(fails)))
if (length(fails)) quit(status = 1)
