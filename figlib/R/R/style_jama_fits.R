# style_jama_fits.R: JAMA research-letter scatter with regression line, and the RCS spline panel.
#
# fl_scatter_fit_jama: ported from ~/ELab/CTE-BU/analysis/letter_figure.py (panel_a, panel_b,
# line_band, top_legend), 2026-12-03 (Python only; this is the R port). Changes: generic columns;
# the letter's log x axis is optional (logx); group colours are the JAMA arm colours (the letter
# borrowed the NEJM kit's). Kept: points at 75% opacity without outline, one pooled OLS line with
# its 95% band in near-black when points are coloured by group, or one line and lighter band per
# group without points (per_group = TRUE), legend centred above the panel without a frame.
# geom_smooth(method = "lm") is the letter's own equivalence ("geom_smooth(method = 'lm') on the
# log axis").
#
# fl_spline_jama: ported from ~/ELab/NfL_Ophthalmic_UKB/analysis/ukb/13_nfl_ophthalmic_outcomes/
# 01_nfl_ophthalmic.Rmd (rcs_plots chunk), 2026-12-03. Changes: draws a precomputed curve (the
# paper fitted rms::cph and called Predict here); the null line is at `null` (1 for hazard ratios;
# the paper drew log-HR with the null at 0). Kept: navy line 0.9 with a 12% band, dashed grey55
# null line, the raw exposure values as a faint dot rug just below the band, theme_classic with a
# light major grid and a bold title. `ref` is ignored (the paper marks no reference point).

fl_scatter_fit_jama <- function(data, x = "x", y = "y", group = NULL, method = "lm", ci = TRUE,
                                journal = NULL, palette = NULL, xlab = NULL, ylab = NULL,
                                title = NULL, per_group = FALSE, logx = FALSE, xticks = NULL) {
  prof <- fl_journal(journal)
  method <- match.arg(method, c("lm", "loess"))
  S <- .FL_JAMA_SIZES; h <- .fl_jama_house(prof); bs <- prof$base_size
  d <- data.frame(x = as.numeric(data[[x]]), y = as.numeric(data[[y]]),
                  g = if (is.null(group)) "all" else as.character(data[[group]]))
  d <- d[stats::complete.cases(d), ]
  lev <- .fl_levels(d$g); d$g <- factor(d$g, levels = lev)
  cols <- .fl_jama_arm_cols(prof, lev, palette, first = "slate")
  lw <- .fl_lw(prof, 2)
  p <- ggplot2::ggplot(d, ggplot2::aes(.data$x, .data$y))
  if (per_group && !is.null(group)) {
    p <- p + ggplot2::geom_smooth(ggplot2::aes(colour = .data$g, fill = .data$g), method = method,
                                  formula = y ~ x, se = ci, linewidth = lw, alpha = S$group_fit_alpha)
  } else {
    fit_col <- if (is.null(group)) cols[[1]] else h$fit
    p <- p + ggplot2::geom_point(ggplot2::aes(colour = .data$g), alpha = S$scatter_alpha, stroke = 0,
                                 shape = 16, size = prof$point_size * 1.1) +
      ggplot2::geom_smooth(method = method, formula = y ~ x, se = ci, colour = fit_col, fill = fit_col,
                           linewidth = lw, alpha = S$fit_alpha)
  }
  p <- p + ggplot2::scale_colour_manual(values = cols, name = NULL,
                                        guide = if (is.null(group)) "none" else
                                          ggplot2::guide_legend(override.aes = list(alpha = 1))) +
    ggplot2::scale_fill_manual(values = cols, guide = "none")
  if (logx) p <- p + ggplot2::scale_x_log10(breaks = xticks %||% ggplot2::waiver(),
                                            labels = if (is.null(xticks)) ggplot2::waiver()
                                                     else format(xticks, drop0trailing = TRUE, trim = TRUE))
  else if (!is.null(xticks)) p <- p + ggplot2::scale_x_continuous(breaks = xticks)
  p + ggplot2::labs(x = xlab %||% x, y = ylab %||% y, title = title) +
    .fl_jama_theme(prof, grid = FALSE) +
    ggplot2::theme(legend.position = "top", legend.justification = "center",
                   legend.margin = ggplot2::margin(0, 0, 0, 0),
                   legend.box.spacing = grid::unit(2, "pt"),
                   legend.title = ggplot2::element_blank())
}

fl_spline_jama <- function(data, x = "x", estimate = "estimate", lower = "lower", upper = "upper",
                           ref = NULL, hist = NULL, journal = NULL, palette = NULL, xlab = NULL,
                           ylab = NULL, title = NULL, null = 1) {
  prof <- fl_journal(journal)
  S <- .FL_JAMA_SIZES; h <- .fl_jama_house(prof)
  col <- if (!is.null(palette)) unname(unlist(palette))[1] else h$spline
  pd <- data.frame(x = as.numeric(data[[x]]), yhat = as.numeric(data[[estimate]]),
                   lower = as.numeric(data[[lower]]), upper = as.numeric(data[[upper]]))
  pd <- pd[order(pd$x), ]
  p <- ggplot2::ggplot(pd, ggplot2::aes(x = .data$x, y = .data$yhat)) +
    ggplot2::geom_ribbon(ggplot2::aes(ymin = .data$lower, ymax = .data$upper), fill = col,
                         alpha = S$spline_alpha, colour = NA) +
    ggplot2::geom_line(colour = col, linewidth = S$spline_lw)
  if (!is.null(null)) p <- p + ggplot2::geom_hline(yintercept = null, linetype = "dashed",
                                                   colour = "grey55", linewidth = S$spline_null_lw)
  if (!is.null(hist)) {
    raw <- if (is.character(hist) && length(hist) == 1) data[[hist]] else hist
    raw <- as.numeric(raw); raw <- raw[is.finite(raw) & raw >= min(pd$x) & raw <= max(pd$x)]
    y_rug <- min(pd$lower, na.rm = TRUE) - diff(range(pd$upper - pd$lower, na.rm = TRUE)) * 0.18
    p <- p + ggplot2::geom_point(data = data.frame(x = raw, y = y_rug), ggplot2::aes(.data$x, .data$y),
                                 inherit.aes = FALSE, colour = col, alpha = S$spline_rug_alpha,
                                 size = S$spline_rug_size, shape = 16)
  }
  p + ggplot2::scale_x_continuous(limits = range(pd$x)) +
    ggplot2::labs(title = title, x = xlab %||% x, y = ylab %||% "Hazard ratio (95% CI)") +
    ggplot2::theme_classic(base_size = prof$base_size, base_family = prof$font) +
    ggplot2::theme(plot.title = ggplot2::element_text(face = "bold", size = prof$base_size),
                   axis.text = ggplot2::element_text(colour = "black"),
                   panel.grid.major = ggplot2::element_line(colour = h$grid),
                   plot.margin = ggplot2::margin(6, 8, 6, 8))
}
