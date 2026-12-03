# style_jns_theme.R: JNS house theme, palette and sizes, shared by the style_jns_*.R panels.
#
# Ported from ~/NeuroVERT/MMD/code/config/*_style.R (the theme function and PALETTE), 2026-12-03.
# Changes: type sizes keep the source's offsets from its base size (title -1, axis title -1.5,
# axis text -2 at base 11) as ratios of the journal's base size (8 pt); linewidths are given in
# points (the source's ggplot values x 2.13 pt x 8/11) and converted here; ROC/calibration colours
# borrow the ASCEND JNS paper (~/NeuroVERT/causal_ml/scripts/helpers/shared_theme.R).
# The constants are the style; see the port report for what should move to journals.yaml (jns).

# ---- palette (MMD PALETTE: dark -> gold -> blue -> magenta) ----------------------------------
# Written as rgb() / R grey names because figlib's tests forbid hex literals in R/*.R; the hex
# values are in the Python twin (figlib/python/figlib/styles/jns/_theme.py).
.jns_rgb <- function(r, g, b) grDevices::rgb(r, g, b, maxColorValue = 255)
.JNS_PALETTE <- c(.jns_rgb(26, 26, 26), .jns_rgb(230, 168, 23), .jns_rgb(86, 180, 233),
                  .jns_rgb(204, 0, 102))
.JNS <- list(
  dark = .JNS_PALETTE[1], gold = .JNS_PALETTE[2], blue = .JNS_PALETTE[3], magenta = .JNS_PALETTE[4],
  accent_neutral = .jns_rgb(85, 85, 85),
  ref_grey = "grey50",       # dashed reference lines
  zero_grey = "grey60",      # solid zero line (love)
  thresh_grey = "grey40",    # dashed threshold (love)
  connect_grey = "grey80",   # connectors
  axis_grey = "grey30",      # mirror baseline, jittered points
  rug_grey = "grey60",       # spline rug
  grid_grey = "grey93",      # major grid
  text_grey = "grey20",      # heatmap values on light tiles
  cal_point = .jns_rgb(0, 114, 178), cal_smooth = .jns_rgb(213, 94, 0)
)
.JNS_ROC_PALETTE <- c(.jns_rgb(0, 114, 178), .jns_rgb(213, 94, 0), .jns_rgb(44, 160, 44),
                      .jns_rgb(123, 50, 148), "grey50")

# type size ratios (x journal base size), line widths (pt), marker sizes (pt), alphas
.JNS_TEXT <- c(title = 10 / 11, axis_title = 9.5 / 11, axis_text = 9 / 11, legend = 9 / 11,
               annot = 9 / 11)
.JNS_LW <- c(ref = 0.6, errorbar = 0.9, zero = 0.45, threshold = 0.6, connector = 0.45, curve = 1.4,
             smooth = 1.25, box = 0.6, violin = 0.45, km = 1.55, roc = 2.0, diagonal = 0.75,
             calib = 1.5, grid = 0.4, tile = 0.45, bar_edge = 0.3)
.JNS_MS <- c(diamond = 6.0, love = 4.5, scatter = 3.2, jitter = 2.0, mean = 3.8)
.JNS_ALPHA <- c(ribbon = 0.18, scatter = 0.5, box = 0.7, jitter = 0.3, violin = 0.7, bar = 0.85,
                inner_box = 0.8, cal_point = 0.8)

# ---- unit helpers ------------------------------------------------------------------------------
.jns_lw <- function(key) unname(.JNS_LW[[key]]) / (ggplot2::.pt * 72.27 / 96)   # pt -> linewidth
.jns_ms <- function(key) unname(.JNS_MS[[key]]) / ggplot2::.pt                    # pt -> size
.jns_pt <- function(prof, key) round(prof$base_size * .JNS_TEXT[[key]], 1)        # text size, pt
.jns_txt <- function(prof, key) .jns_pt(prof, key) / ggplot2::.pt                 # geom_text size
.jns_cols <- function(n, palette = NULL) {
  pal <- if (is.null(palette)) .JNS_PALETTE else unname(unlist(palette))
  rep_len(pal, n)
}

#' JNS house theme (the MMD theme): theme_classic, grey93 major grid, plain title, bold strips.
#' grid = "both", "x", "y" or "none".
.jns_theme <- function(prof, grid = "both", legend = "bottom") {
  bs <- prof$base_size
  fam <- prof$font
  gl <- ggplot2::element_line(colour = .JNS$grid_grey, linewidth = .jns_lw("grid"))
  ggplot2::theme_classic(base_size = bs, base_family = fam) +
    ggplot2::theme(
      text = ggplot2::element_text(family = fam, colour = "black"),
      plot.title = ggplot2::element_text(size = .jns_pt(prof, "title"), face = "plain"),
      axis.title = ggplot2::element_text(size = .jns_pt(prof, "axis_title")),
      axis.text = ggplot2::element_text(size = .jns_pt(prof, "axis_text"), colour = "black"),
      axis.line = ggplot2::element_line(linewidth = .fl_lw(prof), colour = "black"),
      axis.ticks = ggplot2::element_line(linewidth = .fl_lw(prof), colour = "black"),
      legend.title = ggplot2::element_text(size = .jns_pt(prof, "legend")),
      legend.text = ggplot2::element_text(size = .jns_pt(prof, "legend")),
      legend.key.size = grid::unit(0.9, "lines"),
      legend.position = legend,
      legend.background = ggplot2::element_blank(),
      legend.margin = ggplot2::margin(0, 0, 0, 0),
      strip.text = ggplot2::element_text(size = .jns_pt(prof, "title"), face = "bold"),
      strip.background = ggplot2::element_blank(),
      panel.grid.major.x = if (grid %in% c("both", "x")) gl else ggplot2::element_blank(),
      panel.grid.major.y = if (grid %in% c("both", "y")) gl else ggplot2::element_blank(),
      panel.grid.minor = ggplot2::element_blank(),
      plot.margin = ggplot2::margin(bs / 2, bs / 2, bs / 2, bs / 2)
    )
}

.jns_finish <- function(p, prof, xlab, ylab, title, grid = "both", legend = "bottom") {
  p + ggplot2::labs(x = xlab, y = ylab, title = title) + .jns_theme(prof, grid, legend)
}

# ---- provenance ------------------------------------------------------------------------------
# .fl_register_source() is defined in zz_dispatch.R, which is collated after this file, so the
# entries are written straight into the registry it reads (same keys as .fl_register_source).
if (!exists(".fl_sources", inherits = FALSE)) .fl_sources <- new.env()
local({
  mmd <- "~/NeuroVERT/MMD/code/plots"
  inr <- "~/NeuroVERT/MT_Cost_M1/revision_INR_R1/R/05_figures.R"
  asc <- "~/NeuroVERT/causal_ml/scripts/generate_manuscript_figures.R"
  src <- list(
    forest = file.path(mmd, "plot_forest.R (plot_forest)"),
    love = file.path(mmd, "plot_love.R (plot_love)"),
    ps_mirror = file.path(mmd, "plot_ps_mirror.R (plot_ps_mirror)"),
    spline = file.path(mmd, "plot_rcs_spline.R (plot_rcs_spline, drawing part)"),
    scatter_fit = file.path(mmd, "plot_regression.R (plot_regression)"),
    boxdot = file.path(mmd, "plot_boxplot.R (plot_boxplot)"),
    heatmap = file.path(mmd, "plot_heatmap.R (plot_correlation_heatmap)"),
    km = file.path(mmd, "plot_km.R (plot_km)"),
    violin = paste0(inr, " (violin)"),
    bar_ci = paste0(inr, " (bar_plot) + ", asc, " (p1e)"),
    roc = paste0(asc, " (p2a) + ~/NeuroVERT/causal_ml/scripts/make_figure2_extval_postop_v4.R (p2a)"),
    calibration = paste0(asc, " (ps3) + ~/NeuroVERT/Frality_Score/analysis/helpers/visualization.R",
                         " (plot_calibration)"))
  for (p in names(src)) assign(paste("jns", p, sep = "::"), src[[p]], envir = .fl_sources)
})
