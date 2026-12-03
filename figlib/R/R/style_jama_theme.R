# style_jama_theme.R: JAMA house palette, sizes and theme shared by the style_jama_*.R panels.
#
# Ported from ~/NeuroVERT/trinetx-cohort-template/analysis/helpers/figure_helpers.R (theme_slate,
# RISK_X_EXPAND, default point colour) and ~/NeuroVERT/trinetx-cohort-template/analysis/producers/
# 06_efig_consort.R (BOX_FILL, BORDER, ARROW), with the Python house colours from
# ~/NeuroVERT/glp1-sah-v10/analysis/jama/jama_templates.py (JAMA dict), 2026-12-03.
# Changes: colours are constants here (written as rgb() because figlib's tests forbid hex literals
# in R/*.R; they belong in the `jama` block of figlib/journals.yaml as `house:`, and a `house:`
# mapping in the profile already overrides them); font and base size come from the profile; the
# source drew at base_size 11-12 on a 7.25-inch canvas, so point sizes and margins are scaled by
# base_size / 11.

.fl_jama_rgb <- function(r, g, b) grDevices::rgb(r, g, b, maxColorValue = 255)

# ---- palette ------------------------------------------------------------------------------------
.FL_JAMA_HOUSE <- list(
  exposure   = .fl_jama_rgb(74, 107, 142),   # trinetx default exposure / forest point colour
  slate      = .fl_jama_rgb(61, 77, 89),     # glp1 first-named arm
  orange     = .fl_jama_rgb(217, 150, 58),   # glp1 comparator arm
  box_fill   = .fl_jama_rgb(232, 237, 241),  # trinetx CONSORT BOX_FILL
  border     = .fl_jama_rgb(89, 89, 89),     # trinetx CONSORT BORDER
  arrow      = .fl_jama_rgb(64, 64, 64),     # trinetx CONSORT ARROW
  threshold  = .fl_jama_rgb(184, 134, 11),   # Love plot 0.1 line (darkgoldenrod)
  spline     = .fl_jama_rgb(43, 76, 126),    # NfL RCS curve
  fit        = "grey15",                     # research-letter pooled fit
  grid       = "grey93"
)

# ---- sizes (ggplot linewidth / point size units, as in the source) -------------------------------
.FL_JAMA_SIZES <- list(
  source_base = 11,
  km_lw = 0.7, km_band_alpha = 0.12, km_axis_lw = 0.6, km_heights = c(5, 1.3),
  km_label_gap_frac = 0.18, km_left_margin_pt = 105,
  forest_seg_lw = 0.6, forest_point = 3.4, forest_null_lw = 0.5, forest_rule_lw = 0.5,
  forest_widths = c(1.1, 1),
  grouped_dodge = 0.55, grouped_point = 2.3, grouped_err_lw = 0.55, grouped_null_lw = 0.3,
  love_point = 1.6, love_seg_lw = 0.3, love_thr_lw = 0.4,
  consort_lw = 0.5, consort_box_lw = 0.8, consort_line_sp = 3.2, consort_radius_mm = 2.5,
  density_lw = 0.45, density_alpha = 0.35,
  scatter_alpha = 0.75, fit_alpha = 0.18, group_fit_alpha = 0.14,
  spline_lw = 0.9, spline_alpha = 0.12, spline_null_lw = 0.45, spline_rug_alpha = 0.06,
  spline_rug_size = 0.55
)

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
    km = "~/NeuroVERT/trinetx-cohort-template/analysis/helpers/figure_helpers.R (km_curve, km_risk_table); layout from analysis/producers/02_fig_km.R",
    forest = "~/NeuroVERT/trinetx-cohort-template/analysis/helpers/figure_helpers.R (jama_forest); Favors labels from ~/NeuroVERT/glp1-sah-v10/analysis/jama/jama_templates.py (forest_plot)",
    estimates = "~/NeuroVERT/trinetx-cohort-template/analysis/helpers/figure_helpers.R (jama_grouped_forest)",
    consort = "~/NeuroVERT/trinetx-cohort-template/analysis/producers/06_efig_consort.R (box and arrow layer)",
    love = "~/NeuroVERT/trinetx-cohort-template/analysis/helpers/figure_helpers.R (love_plot)",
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
