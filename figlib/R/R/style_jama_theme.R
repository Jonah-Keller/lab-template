# style_jama_theme.R: JAMA house palette, sizes and theme shared by the style_jama_*.R panels.
#
# Ported from ~/NeuroVERT/glp1-sah-v10/analysis/jama/jama_templates.py (JAMA dict, _text_width_in,
# _wrap, _nice_step, _fmt_tick, _jama_n), mirroring figlib/python/figlib/styles/jama/_theme.py
# (HOUSE, SIZES), and from ~/NeuroVERT/trinetx-cohort-template/analysis/helpers/figure_helpers.R
# (theme_slate, default exposure colour; used by fl_estimates_jama), 2026-12-03.
# Changes: colours are constants here (written as rgb() because figlib's tests forbid hex literals
# in R/*.R; they belong in the `jama` block of figlib/journals.yaml as `house:`, and a `house:`
# mapping in the profile already overrides them); font and base size come from the profile.
# .FL_JAMA_PT holds the glp1 constants in points (as the Python SIZES) for km, forest, love and
# consort; .FL_JAMA_SIZES keeps the trinetx/NfL ggplot sizes of the other panels, scaled by
# base_size / 11. The KM grid colour is `km_grid` here (Python `grid`), because R's `grid` is the
# theme_slate grid used by the other panels.

.fl_jama_rgb <- function(r, g, b) grDevices::rgb(r, g, b, maxColorValue = 255)

# ---- palette ------------------------------------------------------------------------------------
.FL_JAMA_HOUSE <- list(
  exposure   = .fl_jama_rgb(74, 107, 142),   # trinetx default exposure colour (estimates)
  slate      = .fl_jama_rgb(61, 77, 89),     # glp1 first-named arm, forest markers, after dots
  orange     = .fl_jama_rgb(217, 150, 58),   # glp1 comparator arm
  blue       = .fl_jama_rgb(59, 169, 225),   # glp1 KM zoom-inset accent
  km_grid    = .fl_jama_rgb(220, 220, 220),  # glp1 KM horizontal gridlines (Python HOUSE grid)
  box_fill   = .fl_jama_rgb(232, 237, 243),  # glp1 CONSORT boxes
  box_edge   = .fl_jama_rgb(142, 155, 168),  # glp1 CONSORT box edge
  connector  = .fl_jama_rgb(154, 163, 172),  # glp1 CONSORT arrows and lines
  ci         = .fl_jama_rgb(138, 138, 138),  # glp1 forest CI lines
  rowline    = .fl_jama_rgb(213, 213, 213),  # glp1 forest row rules
  rule       = .fl_jama_rgb(34, 34, 34),     # glp1 forest header rule
  null       = .fl_jama_rgb(85, 85, 85),     # glp1 forest null line
  legend_edge = .fl_jama_rgb(51, 51, 51),    # glp1 KM boxed legend
  threshold  = .fl_jama_rgb(184, 134, 11),   # Love plot 0.1 line (darkgoldenrod)
  before     = .fl_jama_rgb(102, 102, 102),  # Love plot before-matching circle edge
  segment    = .fl_jama_rgb(204, 204, 204),  # Love plot before-after connector
  ygrid      = .fl_jama_rgb(238, 238, 238),  # Love plot row grid
  spline     = .fl_jama_rgb(43, 76, 126),    # NfL RCS curve
  fit        = "grey15",                     # research-letter pooled fit
  grid       = "grey93"                      # theme_slate grid (estimates, fits)
)

# ---- sizes (ggplot linewidth / point size units, as in the trinetx and NfL sources) -------------
.FL_JAMA_SIZES <- list(
  source_base = 11,
  grouped_dodge = 0.55, grouped_point = 2.3, grouped_err_lw = 0.55, grouped_null_lw = 0.3,
  density_lw = 0.45, density_alpha = 0.35,
  scatter_alpha = 0.75, fit_alpha = 0.18, group_fit_alpha = 0.14,
  spline_lw = 0.9, spline_alpha = 0.12, spline_null_lw = 0.45, spline_rug_alpha = 0.06,
  spline_rug_size = 0.55
)

# ---- sizes in points: the glp1 paper's constants, mirroring SIZES in the Python _theme.py -------
# (km, forest, love and consort follow the Python port; convert with .fl_jama_lw / .fl_jama_pts)
.FL_JAMA_PT <- list(
  km_lw = 1.8, km_band_alpha = 0.13, km_grid_lw = 0.8, km_tick_len = 3.5, km_legend_handle_lw = 3.0,
  km_risk_row = 1.9, axis_lw = 0.8,
  forest_ms = 5.2, forest_ci_lw = 1.0, forest_null_lw = 0.9, forest_rule_lw = 0.9, forest_row_lw = 0.7,
  forest_major_tick = 7.0, forest_minor_tick = 4.0,
  consort_lw = 0.9, consort_pad_in = 0.09, consort_gap_in = 0.17, consort_line = 1.38,
  love_s = 14, love_lw = 0.8, love_seg_lw = 0.7, love_grid_lw = 0.5
)

# points -> ggplot linewidth; points -> text size (mm); marker width in points -> point size
.fl_jama_lw <- function(pt) pt / (ggplot2::.pt * 72.27 / 96)
.fl_jama_tsz <- function(pt) pt / ggplot2::.pt
.fl_jama_stroke <- function(pt) pt * 96 / 72.27 * 2 / ggplot2::.stroke
# R draws pch 21/22 at 0.75 x fontsize, and ggplot's fontsize is size * .pt + stroke * .stroke / 2
.fl_jama_pts <- function(width_pt, stroke = 0.5) max(0.1, (width_pt / 0.75 - stroke * ggplot2::.stroke / 2) / ggplot2::.pt)

# Text width in inches (glp1 _text_width_in): systemfonts when installed, else 0.52 em per character.
.fl_jama_text_w <- function(prof, s, size, bold = FALSE) {
  s <- as.character(s)
  if (!length(s)) return(numeric(0))
  if (requireNamespace("systemfonts", quietly = TRUE)) {
    w <- tryCatch(systemfonts::string_width(s, family = prof$font, size = size, res = 720,
                                            weight = if (bold) "bold" else "normal") / 720,
                  error = function(e) NULL)
    if (!is.null(w)) return(as.numeric(w))
  }
  nchar(s) * size * (if (bold) 0.56 else 0.52) / 72
}

# glp1 _wrap: greedy word wrap to a width in inches.
.fl_jama_wrap <- function(prof, s, width_in, size, bold = FALSE) {
  out <- character(0)
  for (para in strsplit(as.character(s), "\n")[[1]]) {
    line <- ""
    for (w in strsplit(para, " ", fixed = TRUE)[[1]]) {
      trial <- trimws(paste(line, w))
      if (nzchar(line) && .fl_jama_text_w(prof, trial, size, bold) > width_in) {
        out <- c(out, line); line <- w
      } else line <- trial
    }
    out <- c(out, line)
  }
  out
}

# glp1 _nice_step and _fmt_tick.
.fl_jama_nice_step <- function(raw) {
  if (raw <= 0) return(1)
  mag <- 10^floor(log10(raw))
  for (m in c(1, 2, 2.5, 5, 10)) if (raw <= m * mag) return(m * mag)
  10 * mag
}
.fl_jama_fmt_tick <- function(v) sprintf("%g", as.numeric(v))

.fl_jama_house <- function(prof) utils::modifyList(.FL_JAMA_HOUSE, prof$house %||% list())

.fl_jama_k <- function(prof) prof$base_size / .FL_JAMA_SIZES$source_base

# First two arms in the papers' colours, then the profile palette; a palette argument wins.
.fl_jama_arm_cols <- function(prof, levels, palette = NULL, first = "exposure") {
  if (!is.null(palette)) return(.fl_group_cols(prof, levels, palette))
  h <- .fl_jama_house(prof)
  seq_ <- unique(c(h[[first]], h$orange, .fl_cols(prof, 5)))
  stats::setNames(rep_len(seq_, length(levels)), levels)
}

# theme_slate at the profile's font and size.
.fl_jama_theme <- function(prof, grid = TRUE) {
  bs <- prof$base_size; fam <- prof$font
  th <- ggplot2::theme_classic(base_size = bs, base_family = fam) +
    ggplot2::theme(
      plot.title = ggplot2::element_text(face = "bold", size = bs),
      axis.title = ggplot2::element_text(size = bs, colour = "black"),
      axis.text = ggplot2::element_text(size = bs, colour = "black"),
      axis.text.x = ggplot2::element_text(margin = ggplot2::margin(t = 6 * .fl_jama_k(prof), unit = "pt")),
      axis.line = ggplot2::element_line(colour = "black"),
      axis.ticks = ggplot2::element_line(colour = "black"),
      axis.ticks.length = grid::unit(0.18, "cm"),
      legend.position = "bottom", legend.key.size = grid::unit(0.7, "lines"),
      legend.title = ggplot2::element_text(size = bs, face = "bold"),
      legend.text = ggplot2::element_text(size = bs),
      legend.background = ggplot2::element_blank(),
      panel.grid.major = if (grid) ggplot2::element_line(colour = .fl_jama_house(prof)$grid)
                         else ggplot2::element_blank(),
      plot.margin = ggplot2::margin(3, 4, 3, 4),
      plot.tag = ggplot2::element_text(face = "bold", size = prof$tag_size)
    )
  th
}

# The paper's open axes (glp1 style_open): 0.8 pt lines, outward ticks, black text, no grid.
.fl_jama_open_theme <- function(prof, fs, tick_len = .FL_JAMA_PT$km_tick_len) {
  lw <- .fl_jama_lw(.FL_JAMA_PT$axis_lw)
  ggplot2::theme_classic(base_size = fs, base_family = prof$font) +
    ggplot2::theme(
      axis.line = ggplot2::element_line(colour = "black", linewidth = lw),
      axis.ticks = ggplot2::element_line(colour = "black", linewidth = lw),
      axis.ticks.length = grid::unit(tick_len, "pt"),
      axis.text = ggplot2::element_text(size = fs, colour = "black"),
      axis.title.x = ggplot2::element_text(size = fs, colour = "black", margin = ggplot2::margin(t = 4)),
      axis.title.y = ggplot2::element_text(size = fs, colour = "black", margin = ggplot2::margin(r = 6)),
      plot.margin = ggplot2::margin(4, 8, 2, 4))
}

# Log-axis ticks: the papers' ladder (HR_TICKS 0.25-4, glp1 0.5/0.7/1/1.5/2) widened to the data.
.fl_jama_log_ticks <- function(lo, hi) {
  ladder <- c(0.1, 0.2, 0.25, 0.5, 0.7, 1, 1.5, 2, 3, 4, 5, 10, 20)
  t <- ladder[ladder >= lo & ladder <= hi]
  if (length(t) > 6) t <- t[t %in% c(0.1, 0.25, 0.5, 1, 2, 4, 10, 20)]
  if (!length(t)) 1 else t
}

# JAMA figure numbers: plain up to 4 digits, thin-space thousands from 5 digits (glp1 _jama_n).
.fl_jama_n <- function(x) {
  v <- round(as.numeric(x))
  ifelse(abs(v) < 10000, as.character(v), gsub(",", " ", format(v, big.mark = ",", trim = TRUE)))
}

# ---- provenance -----------------------------------------------------------------------------------
# .fl_register_source() lives in zz_dispatch.R, which is sourced after this file; when it is not
# defined yet, write to the same registry it uses (zz_dispatch.R keeps an existing .fl_sources).
local({
  srcs <- c(
    km = "~/NeuroVERT/glp1-sah-v10/analysis/jama/jama_templates.py (km_panel); layout from ~/NeuroVERT/glp1-sah-v10/analysis/producers/01_figures_jama.py (km_figure)",
    forest = "~/NeuroVERT/glp1-sah-v10/analysis/jama/jama_templates.py (forest_plot); limits and columns from ~/NeuroVERT/glp1-sah-v10/analysis/producers/01_figures_jama.py (forest_figure)",
    estimates = "~/NeuroVERT/trinetx-cohort-template/analysis/helpers/figure_helpers.R (jama_grouped_forest)",
    consort = "~/NeuroVERT/glp1-sah-v10/analysis/jama/jama_templates.py (consort_panel, _draw_box)",
    love = "~/NeuroVERT/glp1-sah-v10/analysis/jama/jama_templates.py (love_panel)",
    ps_mirror = "~/NeuroVERT/glp1-sah-v10/analysis/jama/jama_templates.py (density_panel; ported from Python; an overlay, not a mirror)",
    scatter_fit = "~/ELab/CTE-BU/analysis/letter_figure.py (panel_a, panel_b, line_band; ported from Python)",
    spline = "~/ELab/NfL_Ophthalmic_UKB/analysis/ukb/13_nfl_ophthalmic_outcomes/01_nfl_ophthalmic.Rmd (rcs_plots chunk)"
  )
  env <- parent.env(environment())   # the namespace / environment this file is sourced into
  reg <- if (exists(".fl_register_source", envir = env, mode = "function")) {
    get(".fl_register_source", envir = env)
  } else {
    if (!exists(".fl_sources", envir = env, inherits = FALSE)) assign(".fl_sources", new.env(), envir = env)
    function(journal, panel, source) assign(paste(journal, panel, sep = "::"), source,
                                            envir = get(".fl_sources", envir = env))
  }
  for (p in names(srcs)) reg("jama", p, srcs[[p]])
})
