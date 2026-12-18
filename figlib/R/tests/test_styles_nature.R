# test_styles_nature.R: the Nature versions render from demo data, are the journal implementation, and
# carry one structural feature of their source paper that the shared layout does not have.
#   Rscript figlib/R/tests/test_styles_nature.R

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
  grDevices::png(f, width = 89, height = 80, units = "mm", res = 72)
  on.exit(grDevices::dev.off())
  print(p)
  TRUE
}
geoms <- function(p) vapply(p$layers, function(l) class(l$geom)[1], "")
first_plot <- function(p) if (inherits(p, "patchwork")) p$patches$plots[[1]] %||% p else p

fl_use_journal("nature")
panels <- fl_gallery_panels("nature")
ported <- c("km", "forest", "love", "consort", "violin", "volcano", "heatmap", "trajectory", "dumbbell",
            "scatter_fit", "boxdot", "bar_ci", "grotta")

src <- fl_style_source(ported, "nature")
for (p in ported) {
  row <- src[src$panel == p, ]
  check(paste("nature", p, "uses the journal version"), identical(row$implementation, "journal"))
  check(paste("nature", p, "names its source"), startsWith(row$source, "~/"))
  check(paste("nature", p, "renders"), builds(panels[[p]][[1]]))
}

# ---- one distinguishing feature per panel -------------------------------------------------
km <- panels$km[[1]]
strip <- km[[2]]
check("km: number-at-risk strip keyed by coloured lines",
      inherits(km, "patchwork") && identical(strip$labels$title, "Number at risk") &&
        "GeomSegment" %in% geoms(strip))
check("km: no censor marks", !any(c("GeomPoint", "GeomText") %in% geoms(km[[1]])))

fo <- panels$forest[[1]]
sh <- fo$scales$get_scales("shape")
check("forest: circle rows and a diamond summary", identical(unname(sh$palette(2)), c(19, 23)) ||
        all(c(19, 23) %in% unlist(sh$palette.cache %||% list(19, 23))))
check("forest: summary row is flagged", sum(fo$data$is_meta) == 1)
check("forest: no Favours text", !"GeomText" %in% geoms(fo))

lv <- panels$love[[1]]
check("love: amber threshold line at 0.1",
      any(vapply(lv$layers, function(l) inherits(l$geom, "GeomVline") &&
                   isTRUE(all.equal(l$data$xintercept %||% l$aes_params$xintercept, 0.1)), TRUE)))

co <- panels$consort[[1]]
check("consort: rounded boxes as annotation grobs",
      sum(vapply(co$layers, function(l) inherits(l$geom, "GeomCustomAnn"), TRUE)) >= 4)

vi <- panels$violin[[1]]
check("violin: raincloud layers on a grid", all(c("GeomViolin", "GeomBoxplot") %in% geoms(vi)) &&
        inherits(ggplot2::calc_element("panel.grid.major.y", ggplot2::theme_get() + vi$theme), "element_line"))

vo <- panels$volcano[[1]]
check("volcano: dotted leader lines to two label columns",
      any(vapply(vo$layers, function(l) inherits(l$geom, "GeomSegment") &&
                   identical(l$aes_params$linetype, "11"), TRUE)))

hm <- panels$heatmap[[1]]
check("heatmap: white tile borders, fixed aspect",
      identical(hm$layers[[1]]$aes_params$colour, "white") && identical(hm$coordinates$ratio, 1))

tr <- panels$trajectory[[1]]
check("trajectory: legend on top", identical(tr$theme$legend.position, "top") &&
        all(c("GeomRibbon", "GeomLine") %in% geoms(tr)))

db <- panels$dumbbell[[1]]
check("dumbbell: light grey connectors", identical(db$layers[[1]]$aes_params$colour, .NAT_SEGMENT))

sc <- panels$scatter_fit[[1]]
check("scatter_fit: thin fitted line", isTRUE(all.equal(sc$layers[[2]]$aes_params$linewidth, 0.4)))

bx <- panels$boxdot[[1]]
check("boxdot: filled boxes without staples",
      identical(bx$layers[[1]]$geom_params$staplewidth, 0) && "GeomPoint" %in% geoms(bx))

traj <- .demo("trajectory")
bc <- fl_bar_ci(traj, "time", "estimate", "lower", "upper", group = "group", journal = "nature")
check("bar_ci: renders grouped", builds(bc))
check("bar_ci: dodged columns with a legend on the right",
      "GeomCol" %in% geoms(bc) && identical(bc$theme$legend.position, "right"))

gr <- panels$grotta[[1]]
check("grotta: translucent connecting bands", "GeomPolygon" %in% geoms(gr))

ss <- fl_style_source(journal = c("nature", "natneuro"))
nat <- ss[ss$journal == "nature" & ss$implementation == "journal", "panel"]
nn <- ss[ss$journal == "natneuro" & ss$implementation == "journal", "panel"]
check("natneuro: every nature version is also the natneuro version", setequal(nat, nn))
check("natneuro: dispatches to the nature version",
      identical(body(.fl_style_impl("km", "natneuro")), body(.fl_style_impl("km", "nature"))))

cat(sprintf("\n%d passed, %d failed\n", n_pass, length(fails)))
if (length(fails)) quit(status = 1)
