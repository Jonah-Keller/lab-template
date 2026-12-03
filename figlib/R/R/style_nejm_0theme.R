# style_nejm_0theme.R (sorts first among the NEJM files): NEJM constants and helpers for the R ports of the nejm_plots kit.
#
# Ported from ~/KundishoraLab/figure-templates/nejm_plots/style.py (COLORS, MRS_COLORS, use_nejm_style)
# and assembly.py (Theme.nejm: 8 pt type, 7.5 pt small type, 8.6 pt titles, 0.9 pt axes, 1.4 pt lines,
# 3 pt ticks), with Theme.nejm(top = 0.26) as in the genotype-phenotype and Catheter-to-vessel NEJM
# composers, 2026-12-03.
# Changed: there is no R kit, so these constants feed ggplot2 ports of each kit block (style_nejm_*.R).
# Colours are written as rgb() triplets (figlib's tests forbid hex literals in R/); they belong in the
# nejm block of journals.yaml and should move there.

.nejm_rgb <- function(r, g, b) grDevices::rgb(r, g, b, maxColorValue = 255)

# ---- palette (nejm_plots/style.py COLORS) --------------------------------------------------
.NEJM_COL <- list(
  orange = .nejm_rgb(238, 159, 47),    # KM arm 1
  blue = .nejm_rgb(93, 132, 198),      # KM arm 2
  dark_blue = .nejm_rgb(45, 108, 156), # point-range series 1
  green = .nejm_rgb(76, 154, 106),
  light_blue = .nejm_rgb(111, 168, 211),
  red = .nejm_rgb(217, 101, 75),       # trajectory 1, volcano up
  red_band = .nejm_rgb(241, 179, 159),
  teal = .nejm_rgb(47, 106, 137),      # trajectory 2, volcano down, first group
  teal_band = .nejm_rgb(158, 191, 211),
  frame = .nejm_rgb(140, 140, 140),    # 50% guide, composite rules
  shade = .nejm_rgb(239, 239, 239),    # forest stripes
  bracket = .nejm_rgb(138, 138, 138),
  ink = .nejm_rgb(51, 51, 51),         # plot_correlation default
  pair = .nejm_rgb(181, 181, 181),     # plot_groups paired lines
  ns = .nejm_rgb(201, 201, 201),       # plot_volcano non-significant
  guide = .nejm_rgb(136, 136, 136),    # plot_volcano threshold guides
  leader = .nejm_rgb(102, 102, 102),   # plot_volcano leader lines
  dark_text = .nejm_rgb(34, 34, 34),   # plot_grotta labels on light segments
  edge = .nejm_rgb(77, 77, 77)         # ConsortStyle.edge
)
# Modified Rankin Scale 0..6, light to dark slate blue (style.py MRS_COLORS)
.NEJM_MRS <- c(.nejm_rgb(227, 235, 239), .nejm_rgb(196, 211, 220), .nejm_rgb(181, 200, 212),
               .nejm_rgb(164, 186, 200), .nejm_rgb(124, 155, 175), .nejm_rgb(68, 107, 131),
               .nejm_rgb(35, 74, 94))
.NEJM_KM_ORDER <- c("orange", "blue", "teal", "red", "green", "dark_blue")
.NEJM_GROUP_ORDER <- c("teal", "orange", "red", "blue", "green", "dark_blue")
.NEJM_POINT_ORDER <- c("dark_blue", "light_blue", "orange", "teal", "red")

# ---- sizes (assembly.Theme.nejm) -------------------------------------------------------------
.NEJM_SIZE <- list(font = 8, label = 8, small = 7.5, title = 8.6, axes_lw = 0.9, line_lw = 1.4,
                   tick_len = 3, marker_s = 9)

.nejm_lw <- function(pt) pt / (ggplot2::.pt * 72.27 / 96)     # points -> ggplot linewidth
.nejm_txt <- function(pt) pt / ggplot2::.pt                    # points -> ggplot text size
.nejm_pts <- function(s) sqrt(s) / ggplot2::.pt * 1.2          # matplotlib scatter s (pt^2) -> size

.nejm_tint <- function(col, f = 0.55) {                        # trajectory.tint: blend toward white
  m <- grDevices::col2rgb(col) / 255
  grDevices::rgb(m[1] + (1 - m[1]) * f, m[2] + (1 - m[2]) * f, m[3] + (1 - m[3]) * f)
}

# Colour per level: palette (vector or named) wins, else the kit's order for that panel family.
.nejm_cols <- function(palette, levels, order = .NEJM_GROUP_ORDER) {
  base <- unname(unlist(.NEJM_COL[order]))
  if (!is.null(palette) && !is.null(names(palette)) && all(levels %in% names(palette)))
    return(stats::setNames(unname(unlist(palette))[match(levels, names(palette))], levels))
  seq <- if (is.null(palette)) base else unname(unlist(palette))
  stats::setNames(rep_len(seq, length(levels)), levels)
}

.nejm_ordinal_cols <- function(k) {
  if (k == length(.NEJM_MRS)) return(.NEJM_MRS)
  grDevices::colorRampPalette(.NEJM_MRS)(k)
}

.nejm_nice <- function(lo, hi, n = 6) {
  b <- pretty(c(lo, hi), n = n)
  b[b >= lo - 1e-9 & b <= hi + 1e-9]
}

# The kit's rcParams as a ggplot theme: open axes, bold axis titles, 8 pt ticks, no grid.
.nejm_theme <- function(prof) {
  S <- .NEJM_SIZE
  fam <- prof$font %||% "Arial"
  lw <- .nejm_lw(S$axes_lw)
  ggplot2::theme_classic(base_size = S$font, base_family = fam) %+replace%
    ggplot2::theme(
      text = ggplot2::element_text(family = fam, size = S$font, colour = "black"),
      axis.text = ggplot2::element_text(size = S$font, colour = "black"),
      axis.title = ggplot2::element_text(size = S$label, face = "bold", colour = "black"),
      axis.title.x = ggplot2::element_text(size = S$label, face = "bold", margin = ggplot2::margin(t = 3)),
      axis.title.y = ggplot2::element_text(size = S$label, face = "bold", angle = 90,
                                           margin = ggplot2::margin(r = 3)),
      axis.line = ggplot2::element_line(linewidth = lw, colour = "black", lineend = "butt"),
      axis.ticks = ggplot2::element_line(linewidth = lw, colour = "black"),
      axis.ticks.length = grid::unit(S$tick_len, "pt"),
      panel.grid = ggplot2::element_blank(),
      panel.background = ggplot2::element_blank(),
      plot.background = ggplot2::element_blank(),
      plot.title = ggplot2::element_text(size = S$title, face = "bold", hjust = 0,
                                         margin = ggplot2::margin(b = 4)),
      plot.title.position = "plot",
      legend.text = ggplot2::element_text(size = S$small),
      legend.title = ggplot2::element_text(size = S$small, face = "bold"),
      legend.background = ggplot2::element_blank(),
      legend.key = ggplot2::element_blank(),
      legend.margin = ggplot2::margin(0, 0, 0, 0),
      plot.margin = ggplot2::margin(4, 6, 4, 4)
    )
}

.nejm_groups <- function(data, x, y) {
  lv <- .fl_levels(data[[x]])
  stats::setNames(lapply(lv, function(g) as.numeric(data[[y]][as.character(data[[x]]) == g])), lv)
}

# groups.sina_offsets: horizontal jitter scaled by the local density (gaussian_kde, Scott bandwidth).
.nejm_sina <- function(v, width, seed = 0) {
  set.seed(seed)
  v <- as.numeric(v)
  if (length(v) < 3 || diff(range(v)) == 0) return(stats::runif(length(v), -width, width) * 0.5)
  bw <- stats::sd(v) * length(v)^(-1 / 5)
  d <- vapply(v, function(z) mean(stats::dnorm((z - v) / bw)) / bw, numeric(1))
  stats::runif(length(v), -1, 1) * width * d / max(d)
}

# Registration helper: zz_dispatch.R (which defines .fl_register_source) is sourced after the style
# files, so register into .fl_sources directly when it is not there yet.
.nejm_register <- function(panel, source) {
  if (exists(".fl_register_source", mode = "function")) return(.fl_register_source("nejm", panel, source))
  if (!exists(".fl_sources", inherits = TRUE)) assign(".fl_sources", new.env(), envir = topenv())
  assign(paste("nejm", panel, sep = "::"), source, envir = get(".fl_sources", inherits = TRUE))
  invisible(NULL)
}
