# style_jns_causal.R: JNS forest, love plot, PS mirror histogram and spline curve.
#
# Ported 2026-12-03 from
#   fl_forest_jns:    ~/NeuroVERT/MMD/code/plots/plot_forest.R (plot_forest)
#   fl_love_jns:      ~/NeuroVERT/MMD/code/plots/plot_love.R (plot_love)
#   fl_ps_mirror_jns: ~/NeuroVERT/MMD/code/plots/plot_ps_mirror.R (plot_ps_mirror)
#   fl_spline_jns:    ~/NeuroVERT/MMD/code/plots/plot_rcs_spline.R (plot_rcs_spline, drawing part)
# Changes: column names come from the figlib contract; sizes from the journal profile and
# style_jns_theme.R; the spline draws a curve already estimated (the source fits rms::cph itself);
# the forest's text column uses the same "est (lo–hi)" text as the source but no P column.

#' JNS forest (MMD): rows in data order, dark diamonds on horizontal whiskers (height 0.2), dashed
#' grey reference line, vertical grid only, "est (lo–hi)" column at the right (widths 3:2).
#' The source has no "Favours" annotation, n column or group headers: `favours`, `n` and `group`
#' are accepted and ignored.
fl_forest_jns <- function(data, label = "label", estimate = "estimate", lower = "lower",
                          upper = "upper", n = NULL, group = NULL, ref = 1, log = TRUE,
                          favours = c("Favours A", "Favours B"), text_cols = TRUE,
                          journal = NULL, palette = NULL,
                          xlab = if (log) "Hazard ratio (95% CI)" else "Difference (95% CI)",
                          ylab = NULL, title = NULL, digits = 2) {
  prof <- fl_journal(journal)
  col <- .jns_cols(1, palette)
  d <- data.frame(label = as.character(data[[label]]), est = as.numeric(data[[estimate]]),
                  lo = as.numeric(data[[lower]]), hi = as.numeric(data[[upper]]))
  d$y <- factor(d$label, levels = rev(unique(d$label)))
  p <- ggplot2::ggplot(d, ggplot2::aes(x = .data$est, y = .data$y)) +
    ggplot2::geom_vline(xintercept = ref, linetype = "dashed", colour = .JNS$ref_grey,
                        linewidth = .jns_lw("ref")) +
    ggplot2::geom_errorbar(ggplot2::aes(xmin = .data$lo, xmax = .data$hi), width = 0.2,
                           orientation = "y", linewidth = .jns_lw("errorbar"), colour = col) +
    ggplot2::geom_point(shape = 18, size = .jns_ms("diamond"), colour = col)
  if (log) p <- p + ggplot2::scale_x_log10()
  p <- .jns_finish(p, prof, xlab, ylab, title, grid = "x") +
    ggplot2::theme(axis.ticks.y = ggplot2::element_blank())
  if (!isTRUE(text_cols)) return(p)
  d$annot <- sprintf("%.*f (%.*f–%.*f)", digits, d$est, digits, d$lo, digits, d$hi)
  right <- ggplot2::ggplot(d, ggplot2::aes(x = 1, y = .data$y, label = .data$annot)) +
    ggplot2::geom_text(hjust = 0, size = .jns_txt(prof, "annot"), family = prof$font) +
    ggplot2::scale_x_continuous(limits = c(0.9, 2), expand = c(0, 0)) +
    ggplot2::theme_void() +
    ggplot2::theme(plot.margin = ggplot2::margin(8, 0, 8, 0))
  patchwork::wrap_plots(p, right, nrow = 1, widths = c(3, 2))
}

#' JNS love plot (MMD): rows sorted with the largest |SMD| on top, solid grey line at 0 and dashed
#' at `threshold`, a grey80 connector per covariate, filled dots by stage (after = dark,
#' before = blue, the source's factor order), legend at the bottom, vertical grid only.
fl_love_jns <- function(data, covariate = "covariate", smd_before = "smd_before",
                        smd_after = "smd_after", threshold = 0.1, journal = NULL, palette = NULL,
                        xlab = "Absolute standardized mean difference", ylab = NULL, title = NULL,
                        labels = c("Before matching", "After matching")) {
  prof <- fl_journal(journal)
  cols <- if (is.null(palette)) c(.JNS$blue, .JNS$dark) else .jns_cols(2, palette)
  cov <- as.character(data[[covariate]])
  b <- abs(as.numeric(data[[smd_before]])); a <- abs(as.numeric(data[[smd_after]]))
  ord <- cov[order(pmax(b, a))]                                  # smallest at the bottom
  long <- data.frame(variable = factor(rep(cov, 2), levels = ord), smd = c(b, a),
                     stage = factor(rep(labels, each = length(cov)), levels = labels))
  seg <- data.frame(variable = factor(cov, levels = ord), lo = pmin(a, b), hi = pmax(a, b))
  p <- ggplot2::ggplot(long, ggplot2::aes(x = .data$smd, y = .data$variable)) +
    ggplot2::geom_vline(xintercept = 0, colour = .JNS$zero_grey, linewidth = .jns_lw("zero")) +
    ggplot2::geom_vline(xintercept = threshold, linetype = "dashed", colour = .JNS$thresh_grey,
                        linewidth = .jns_lw("threshold")) +
    ggplot2::geom_segment(data = seg, ggplot2::aes(x = .data$lo, xend = .data$hi, y = .data$variable,
                                                   yend = .data$variable),
                          colour = .JNS$connect_grey, linewidth = .jns_lw("connector")) +
    ggplot2::geom_point(ggplot2::aes(colour = .data$stage), size = .jns_ms("love")) +
    ggplot2::scale_colour_manual(values = stats::setNames(cols, labels), name = NULL)
  .jns_finish(p, prof, xlab, ylab, title, grid = "x") +
    ggplot2::theme(axis.ticks.y = ggplot2::element_blank())
}

#' JNS PS mirror histogram (MMD): `bins` equal bins over the observed range, treated above zero and
#' control below (labels absolute), bars 95% of the bin width, grey30 baseline, legend on top.
#' Control is magenta and treated blue, as in the source.
fl_ps_mirror_jns <- function(data, ps = "ps", treatment = "treatment", journal = NULL, palette = NULL,
                             xlab = "Propensity score", ylab = "Count", title = NULL, bins = 40,
                             labels = NULL) {
  prof <- fl_journal(journal)
  labels <- labels %||% c("Control", "Treated")
  cols <- if (is.null(palette)) c(.JNS$magenta, .JNS$blue) else .jns_cols(2, palette)
  g <- data[[treatment]]
  if (is.factor(g) || is.character(g)) g <- as.integer(factor(g)) - 1L
  v <- as.numeric(data[[ps]])
  ok <- is.finite(v) & !is.na(g)
  v <- v[ok]; g <- g[ok]
  br <- seq(min(v), max(v), length.out = bins + 1)
  ht <- graphics::hist(v[g == 1], breaks = br, plot = FALSE)
  hc <- graphics::hist(v[g == 0], breaks = br, plot = FALSE)
  pd <- data.frame(mid = c(ht$mids, hc$mids), count = c(ht$counts, -hc$counts),
                   group = factor(rep(rev(labels), each = length(ht$mids)), levels = labels))
  p <- ggplot2::ggplot(pd, ggplot2::aes(x = .data$mid, y = .data$count, fill = .data$group)) +
    ggplot2::geom_col(width = diff(br)[1] * 0.95) +
    ggplot2::geom_hline(yintercept = 0, colour = .JNS$axis_grey, linewidth = .jns_lw("ref")) +
    ggplot2::scale_fill_manual(values = stats::setNames(cols, labels), name = NULL) +
    ggplot2::scale_y_continuous(labels = function(y) abs(y))
  .jns_finish(p, prof, xlab, ylab, title, grid = "both", legend = "top")
}

#' JNS spline (MMD): blue ribbon (alpha 0.18) under a blue line, dashed grey reference line at
#' `ref` (the null on the estimate scale, e.g. 1 for a hazard ratio), and `hist` (raw x values: a
#' column name or a vector) drawn as the source's grey rug along the x axis, not a histogram.
fl_spline_jns <- function(data, x = "x", estimate = "estimate", lower = "lower", upper = "upper",
                          ref = NULL, hist = NULL, journal = NULL, palette = NULL, xlab = NULL,
                          ylab = NULL, title = NULL) {
  prof <- fl_journal(journal)
  col <- if (is.null(palette)) .JNS$blue else .jns_cols(1, palette)
  d <- data.frame(x = as.numeric(data[[x]]), est = as.numeric(data[[estimate]]),
                  lo = as.numeric(data[[lower]]), hi = as.numeric(data[[upper]]))
  p <- ggplot2::ggplot(d, ggplot2::aes(.data$x, .data$est)) +
    ggplot2::geom_ribbon(ggplot2::aes(ymin = .data$lo, ymax = .data$hi), fill = col,
                         alpha = .JNS_ALPHA[["ribbon"]]) +
    ggplot2::geom_line(colour = col, linewidth = .jns_lw("curve"))
  if (!is.null(ref)) p <- p + ggplot2::geom_hline(yintercept = ref, linetype = "dashed",
                                                  colour = .JNS$ref_grey, linewidth = .jns_lw("ref"))
  if (!is.null(hist)) {
    hv <- if (is.character(hist) && length(hist) == 1) data[[hist]] else hist
    rd <- data.frame(v = as.numeric(hv))
    rd <- rd[is.finite(rd$v) & rd$v >= min(d$x) & rd$v <= max(d$x), , drop = FALSE]
    p <- p + ggplot2::geom_rug(data = rd, ggplot2::aes(x = .data$v), inherit.aes = FALSE,
                               sides = "b", colour = .JNS$rug_grey, alpha = 0.3,
                               length = grid::unit(0.02, "npc"))
  }
  p <- p + ggplot2::scale_x_continuous(limits = range(d$x))
  .jns_finish(p, prof, xlab %||% x, ylab %||% estimate, title, grid = "both")
}
