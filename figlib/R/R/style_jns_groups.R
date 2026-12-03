# style_jns_groups.R: JNS violin, box/dot, regression scatter, bars with CI and heatmap.
#
# Ported 2026-12-03 from
#   fl_boxdot_jns:      ~/NeuroVERT/MMD/code/plots/plot_boxplot.R (plot_boxplot)
#   fl_scatter_fit_jns: ~/NeuroVERT/MMD/code/plots/plot_regression.R (plot_regression)
#   fl_heatmap_jns:     ~/NeuroVERT/MMD/code/plots/plot_heatmap.R (plot_correlation_heatmap)
#   fl_violin_jns:      ~/NeuroVERT/MT_Cost_M1/revision_INR_R1/R/05_figures.R (violin(), and the
#                       jittered points of the box panel in the same file); MMD has no violin
#   fl_bar_ci_jns:      ~/NeuroVERT/MT_Cost_M1/revision_INR_R1/R/05_figures.R (bar_plot) and
#                       ~/NeuroVERT/causal_ml/scripts/generate_manuscript_figures.R (p1e); MMD has
#                       no bar panel
# Changes: all panels take the MMD house theme (style_jns_theme.R) and palette; the INR violin's
# density bound at zero (cost data) is dropped; the heatmap takes any matrix (the source computes a
# correlation matrix first) and writes values only when the matrix is small.

#' JNS violin (INR): untrimmed violins of equal width filled per group (alpha 0.7), a narrow white
#' box without outliers, a black mean diamond, jittered grey points, x labels at 30 degrees.
fl_violin_jns <- function(data, x = "group", y = "y", points = TRUE, box = TRUE, paired_id = NULL,
                          journal = NULL, palette = NULL, xlab = NULL, ylab = NULL, title = NULL) {
  prof <- fl_journal(journal)
  d <- data.frame(x = .fl_factor(data[[x]]), y = as.numeric(data[[y]]))
  if (!is.null(paired_id)) d$id <- data[[paired_id]]
  cols <- stats::setNames(.jns_cols(nlevels(d$x), palette), levels(d$x))
  p <- ggplot2::ggplot(d, ggplot2::aes(.data$x, .data$y)) +
    ggplot2::geom_violin(ggplot2::aes(fill = .data$x), alpha = .JNS_ALPHA[["violin"]], trim = FALSE,
                         scale = "width", linewidth = .jns_lw("violin"))
  if (!is.null(paired_id))
    p <- p + ggplot2::geom_line(ggplot2::aes(group = .data$id), colour = .JNS$connect_grey,
                                linewidth = .jns_lw("connector"))
  if (isTRUE(points))
    p <- p + ggplot2::geom_point(
      position = if (is.null(paired_id)) ggplot2::position_jitter(width = 0.15, height = 0, seed = 42)
                 else "identity",
      size = .jns_ms("jitter") * 0.8, alpha = 0.4, colour = .JNS$axis_grey)
  if (isTRUE(box))
    p <- p + ggplot2::geom_boxplot(width = 0.15, fill = "white", alpha = .JNS_ALPHA[["inner_box"]],
                                   outlier.shape = NA, linewidth = .jns_lw("violin"))
  p <- p + ggplot2::stat_summary(fun = mean, geom = "point", shape = 18, size = .jns_ms("mean"),
                                 colour = "black") +
    ggplot2::scale_fill_manual(values = cols, guide = "none")
  .jns_finish(p, prof, xlab, ylab %||% y, title, grid = "y") +
    ggplot2::theme(axis.text.x = ggplot2::element_text(angle = 30, hjust = 1))
}

#' JNS box plot (MMD): boxes filled blue at alpha 0.7 with a dark outline (no outliers), every
#' observation as a small dark jittered dot (alpha 0.3, width 0.15).
fl_boxdot_jns <- function(data, x = "group", y = "y", journal = NULL, palette = NULL, xlab = NULL,
                          ylab = NULL, title = NULL) {
  prof <- fl_journal(journal)
  d <- data.frame(x = .fl_factor(data[[x]]), y = as.numeric(data[[y]]))
  fill <- if (is.null(palette)) rep(.JNS$blue, nlevels(d$x)) else .jns_cols(nlevels(d$x), palette)
  p <- ggplot2::ggplot(d, ggplot2::aes(.data$x, .data$y)) +
    ggplot2::geom_boxplot(ggplot2::aes(fill = .data$x), outlier.shape = NA,
                          alpha = .JNS_ALPHA[["box"]], linewidth = .jns_lw("box"), colour = .JNS$dark) +
    ggplot2::geom_point(position = ggplot2::position_jitter(width = 0.15, height = 0, seed = 42),
                        size = .jns_ms("jitter"), alpha = .JNS_ALPHA[["jitter"]], colour = .JNS$dark) +
    ggplot2::scale_fill_manual(values = stats::setNames(fill, levels(d$x)), guide = "none")
  .jns_finish(p, prof, xlab %||% x, ylab %||% y, title, grid = "both")
}

#' JNS regression scatter (MMD): points at alpha 0.5, fitted line with an alpha-0.18 band; dark
#' points and a magenta line when ungrouped, the MMD palette by group otherwise.
fl_scatter_fit_jns <- function(data, x = "x", y = "y", group = NULL, method = "lm", ci = TRUE,
                               journal = NULL, palette = NULL, xlab = NULL, ylab = NULL, title = NULL) {
  prof <- fl_journal(journal)
  method <- match.arg(method, c("lm", "loess"))
  d <- data.frame(x = as.numeric(data[[x]]), y = as.numeric(data[[y]]))
  sm <- function(...) ggplot2::geom_smooth(method = method, formula = y ~ x, se = isTRUE(ci),
                                           linewidth = .jns_lw("smooth"),
                                           alpha = .JNS_ALPHA[["ribbon"]], ...)
  if (is.null(group)) {
    pc <- if (is.null(palette)) .JNS$dark else .jns_cols(1, palette)
    lc <- if (is.null(palette)) .JNS$magenta else .jns_cols(1, palette)
    p <- ggplot2::ggplot(d, ggplot2::aes(.data$x, .data$y)) +
      ggplot2::geom_point(alpha = .JNS_ALPHA[["scatter"]], size = .jns_ms("scatter"), colour = pc) +
      sm(colour = lc, fill = lc)
  } else {
    d$g <- .fl_factor(data[[group]])
    cols <- stats::setNames(.jns_cols(nlevels(d$g), palette), levels(d$g))
    p <- ggplot2::ggplot(d, ggplot2::aes(.data$x, .data$y, colour = .data$g, fill = .data$g)) +
      ggplot2::geom_point(alpha = .JNS_ALPHA[["scatter"]], size = .jns_ms("scatter")) +
      sm() +
      ggplot2::scale_colour_manual(values = cols, name = NULL) +
      ggplot2::scale_fill_manual(values = cols, name = NULL)
  }
  .jns_finish(p, prof, xlab %||% x, ylab %||% y, title, grid = "both", legend = "right")
}

#' JNS bars (INR / ASCEND): 0.7-wide bars (dodged by `group`) at alpha 0.85 with thin white edges,
#' dark error bars (width 0.2), bars from zero with 15% headroom, horizontal grid only.
fl_bar_ci_jns <- function(data, x = "group", estimate = "estimate", lower = "lower", upper = "upper",
                          group = NULL, journal = NULL, palette = NULL, xlab = NULL, ylab = NULL,
                          title = NULL) {
  prof <- fl_journal(journal)
  d <- data.frame(x = .fl_factor(data[[x]]), est = as.numeric(data[[estimate]]),
                  lo = as.numeric(data[[lower]]), hi = as.numeric(data[[upper]]))
  dodge <- ggplot2::position_dodge(width = 0.7)
  if (is.null(group)) {
    fill <- if (is.null(palette)) .JNS$blue else .jns_cols(1, palette)
    p <- ggplot2::ggplot(d, ggplot2::aes(.data$x, .data$est)) +
      ggplot2::geom_col(width = 0.7, fill = fill, alpha = .JNS_ALPHA[["bar"]], colour = "white",
                        linewidth = .jns_lw("bar_edge"))
  } else {
    d$g <- .fl_factor(data[[group]])
    cols <- stats::setNames(.jns_cols(nlevels(d$g), palette), levels(d$g))
    p <- ggplot2::ggplot(d, ggplot2::aes(.data$x, .data$est, fill = .data$g, group = .data$g)) +
      ggplot2::geom_col(width = 0.7, position = dodge, alpha = .JNS_ALPHA[["bar"]], colour = "white",
                        linewidth = .jns_lw("bar_edge")) +
      ggplot2::scale_fill_manual(values = cols, name = NULL)
  }
  p <- p + ggplot2::geom_errorbar(ggplot2::aes(ymin = .data$lo, ymax = .data$hi),
                                  width = 0.2 / (if (is.null(group)) 1 else nlevels(d$g)),
                                  position = if (is.null(group)) "identity" else dodge,
                                  linewidth = .jns_lw("ref"), colour = .JNS$dark) +
    ggplot2::scale_y_continuous(expand = ggplot2::expansion(mult = c(0, 0.15)),
                                limits = c(0, NA))
  .jns_finish(p, prof, xlab, ylab %||% estimate, title, grid = "y", legend = "right")
}

#' JNS heatmap (MMD correlation heatmap, any matrix): white-bordered tiles, magenta-white-blue scale
#' centred on 0 (white-blue when diverging = FALSE), column labels at 45 degrees, no grid; values
#' written (2 decimals; white on dark tiles) when show_values is TRUE (default: at most 144 cells).
fl_heatmap_jns <- function(matrix, cluster_rows = TRUE, cluster_cols = TRUE, diverging = TRUE,
                           journal = NULL, palette = NULL, xlab = NULL, ylab = NULL, title = NULL,
                           legend_title = NULL, show_values = NULL) {
  prof <- fl_journal(journal)
  m <- as.matrix(matrix)
  if (is.null(rownames(m))) rownames(m) <- seq_len(nrow(m))
  if (is.null(colnames(m))) colnames(m) <- seq_len(ncol(m))
  if (cluster_rows && nrow(m) > 2) m <- m[stats::hclust(stats::dist(m))$order, , drop = FALSE]
  if (cluster_cols && ncol(m) > 2) m <- m[, stats::hclust(stats::dist(t(m)))$order, drop = FALSE]
  long <- data.frame(row = factor(rep(rownames(m), times = ncol(m)), levels = rownames(m)),
                     col = factor(rep(colnames(m), each = nrow(m)), levels = colnames(m)),
                     v = as.vector(m))
  lim <- max(abs(long$v), na.rm = TRUE)
  p <- ggplot2::ggplot(long, ggplot2::aes(.data$col, .data$row, fill = .data$v)) +
    ggplot2::geom_tile(colour = "white", linewidth = .jns_lw("tile"))
  if (diverging) {
    lc <- if (is.null(palette)) c(.JNS$magenta, .JNS$blue) else .jns_cols(2, palette)
    p <- p + ggplot2::scale_fill_gradient2(low = lc[1], mid = "white", high = lc[2], midpoint = 0,
                                           limits = c(-lim, lim), name = legend_title)
  } else {
    hc <- if (is.null(palette)) .JNS$blue else .jns_cols(1, palette)
    p <- p + ggplot2::scale_fill_gradient(low = "white", high = hc, name = legend_title)
  }
  if (is.null(show_values)) show_values <- length(m) <= 144
  if (isTRUE(show_values)) {
    long$tc <- ifelse(abs(long$v) > 0.6 * lim, "white", .JNS$text_grey)
    p <- p + ggplot2::geom_text(data = long, ggplot2::aes(label = sprintf("%.2f", .data$v),
                                                         colour = I(.data$tc)),
                                size = .jns_txt(prof, "axis_text") * 0.9, family = prof$font)
  }
  p <- p + ggplot2::scale_x_discrete(expand = c(0, 0)) + ggplot2::scale_y_discrete(expand = c(0, 0))
  .jns_finish(p, prof, xlab, ylab, title, grid = "none", legend = "right") +
    ggplot2::theme(axis.text.x = ggplot2::element_text(angle = 45, hjust = 1),
                   axis.line = ggplot2::element_blank(), axis.ticks = ggplot2::element_blank())
}
