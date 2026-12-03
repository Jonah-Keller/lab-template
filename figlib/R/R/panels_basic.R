# panels_basic.R: distributions, associations and estimates.
# fl_violin, fl_boxdot, fl_scatter_fit, fl_bar_ci, fl_estimates, fl_dumbbell, fl_trajectory.
# Adapted from ~/KundishoraLab/figure-templates/R/clinical.R (fk_regression_scatter,
# fk_dumbbell; 2026-12-03), ~/ELab/Faeron/vendor/biome-lib/panels.R (panel_trajectory,
# panel_dumbbell, panel_scatter_fit; 2026-12-03). Jitter uses a fixed seed (42) so files are reproducible.

.fl_factor <- function(x) factor(as.character(x), levels = .fl_levels(x))

fl_violin <- function(data, x = "group", y = "y", points = TRUE, box = TRUE, paired_id = NULL,
                      journal = NULL, palette = NULL, xlab = NULL, ylab = NULL, title = NULL) {
  prof <- fl_journal(journal)
  d <- data.frame(x = .fl_factor(data[[x]]), y = as.numeric(data[[y]]))
  if (!is.null(paired_id)) d$id <- data[[paired_id]]
  cols <- .fl_group_cols(prof, levels(d$x), palette)
  lw <- .fl_lw(prof)
  p <- ggplot2::ggplot(d, ggplot2::aes(.data$x, .data$y)) +
    ggplot2::geom_violin(ggplot2::aes(fill = .data$x), colour = NA, alpha = 0.35, width = 0.8,
                         scale = "width", trim = FALSE)
  if (box) p <- p + ggplot2::geom_boxplot(width = 0.18, outlier.shape = NA, fill = NA,
                                          linewidth = lw, colour = "black")
  if (!is.null(paired_id)) {
    p <- p + ggplot2::geom_line(ggplot2::aes(group = .data$id), colour = .fl_col(prof, "neutral"),
                                linewidth = lw * 0.6, alpha = 0.5)
    if (points) p <- p + ggplot2::geom_point(ggplot2::aes(colour = .data$x), size = prof$point_size * 0.6)
  } else if (points) {
    p <- p + ggplot2::geom_point(ggplot2::aes(colour = .data$x), size = prof$point_size * 0.6,
                                 alpha = 0.7, position = ggplot2::position_jitter(width = 0.08, height = 0, seed = 42))
  }
  p <- p + ggplot2::scale_fill_manual(values = cols, guide = "none") +
    ggplot2::scale_colour_manual(values = cols, guide = "none")
  .fl_finish(p, prof, xlab %||% x, ylab %||% y, title)
}

fl_boxdot <- function(data, x = "group", y = "y", journal = NULL, palette = NULL, xlab = NULL,
                      ylab = NULL, title = NULL) {
  prof <- fl_journal(journal)
  d <- data.frame(x = .fl_factor(data[[x]]), y = as.numeric(data[[y]]))
  cols <- .fl_group_cols(prof, levels(d$x), palette)
  p <- ggplot2::ggplot(d, ggplot2::aes(.data$x, .data$y)) +
    ggplot2::geom_boxplot(ggplot2::aes(colour = .data$x), width = 0.55, outlier.shape = NA,
                          fill = NA, linewidth = .fl_lw(prof)) +
    ggplot2::geom_point(ggplot2::aes(colour = .data$x), size = prof$point_size * 0.6, alpha = 0.6,
                        position = ggplot2::position_jitter(width = 0.15, height = 0, seed = 42)) +
    ggplot2::scale_colour_manual(values = cols, guide = "none")
  .fl_finish(p, prof, xlab %||% x, ylab %||% y, title)
}

fl_scatter_fit <- function(data, x = "x", y = "y", group = NULL, method = "lm", ci = TRUE,
                           journal = NULL, palette = NULL, xlab = NULL, ylab = NULL, title = NULL) {
  prof <- fl_journal(journal)
  method <- match.arg(method, c("lm", "loess"))
  d <- data.frame(x = as.numeric(data[[x]]), y = as.numeric(data[[y]]))
  d$g <- if (is.null(group)) factor("all") else .fl_factor(data[[group]])
  cols <- .fl_group_cols(prof, levels(d$g), palette)
  p <- ggplot2::ggplot(d, ggplot2::aes(.data$x, .data$y, colour = .data$g, fill = .data$g)) +
    ggplot2::geom_point(size = prof$point_size * 0.7, alpha = 0.6, stroke = 0) +
    ggplot2::geom_smooth(method = method, formula = y ~ x, se = ci, linewidth = .fl_lw(prof, 1.6),
                         alpha = prof$ci_alpha) +
    ggplot2::scale_colour_manual(values = cols, aesthetics = c("colour", "fill"), name = NULL,
                                 guide = if (is.null(group)) "none" else "legend")
  .fl_finish(p, prof, xlab %||% x, ylab %||% y, title) +
    ggplot2::theme(legend.position = "top", legend.justification = "left")
}

fl_bar_ci <- function(data, x = "group", estimate = "estimate", lower = "lower", upper = "upper",
                      group = NULL, journal = NULL, palette = NULL, xlab = NULL, ylab = NULL,
                      title = NULL) {
  prof <- fl_journal(journal)
  d <- data.frame(x = .fl_factor(data[[x]]), est = as.numeric(data[[estimate]]),
                  lo = as.numeric(data[[lower]]), hi = as.numeric(data[[upper]]))
  d$g <- if (is.null(group)) d$x else .fl_factor(data[[group]])
  cols <- .fl_group_cols(prof, levels(d$g), palette)
  dodge <- ggplot2::position_dodge(width = 0.75)
  p <- ggplot2::ggplot(d, ggplot2::aes(.data$x, .data$est, fill = .data$g)) +
    ggplot2::geom_col(width = 0.7, position = dodge) +
    ggplot2::geom_errorbar(ggplot2::aes(ymin = .data$lo, ymax = .data$hi), width = 0.2,
                           linewidth = .fl_lw(prof), position = dodge) +
    ggplot2::geom_hline(yintercept = 0, linewidth = .fl_lw(prof)) +
    ggplot2::scale_fill_manual(values = cols, name = NULL,
                               guide = if (is.null(group)) "none" else "legend") +
    ggplot2::scale_y_continuous(expand = ggplot2::expansion(mult = c(0, 0.05)))
  .fl_finish(p, prof, xlab %||% x, ylab %||% estimate, title) +
    ggplot2::theme(legend.position = "top", legend.justification = "left")
}

fl_estimates <- function(data, label = "label", estimate = "estimate", lower = "lower",
                         upper = "upper", group = NULL, journal = NULL, palette = NULL,
                         xlab = "Estimate (95% CI)", ylab = NULL, title = NULL) {
  prof <- fl_journal(journal)
  d <- data.frame(label = .fl_factor(data[[label]]), est = as.numeric(data[[estimate]]),
                  lo = as.numeric(data[[lower]]), hi = as.numeric(data[[upper]]))
  d$label <- factor(d$label, levels = rev(levels(d$label)))
  d$g <- if (is.null(group)) factor("all") else .fl_factor(data[[group]])
  cols <- .fl_group_cols(prof, levels(d$g), palette)
  dodge <- ggplot2::position_dodge(width = if (is.null(group)) 0 else 0.6)
  p <- ggplot2::ggplot(d, ggplot2::aes(.data$est, .data$label, colour = .data$g)) +
    ggplot2::geom_errorbar(ggplot2::aes(xmin = .data$lo, xmax = .data$hi), width = 0,
                           linewidth = .fl_lw(prof, 1.3), position = dodge, orientation = "y") +
    ggplot2::geom_point(size = prof$point_size * 1.3, position = dodge) +
    ggplot2::scale_colour_manual(values = cols, name = NULL,
                                 guide = if (is.null(group)) "none" else "legend")
  .fl_finish(p, prof, xlab, ylab, title) +
    ggplot2::theme(legend.position = "top", legend.justification = "left")
}

fl_dumbbell <- function(data, label = "label", value_a = "value_a", value_b = "value_b",
                        journal = NULL, palette = NULL, xlab = NULL, ylab = NULL, title = NULL) {
  prof <- fl_journal(journal)
  d <- data.frame(label = .fl_factor(data[[label]]), a = as.numeric(data[[value_a]]),
                  b = as.numeric(data[[value_b]]))
  d$label <- factor(d$label, levels = rev(levels(d$label)))
  long <- rbind(data.frame(label = d$label, v = d$a, which = value_a),
                data.frame(label = d$label, v = d$b, which = value_b))
  long$which <- factor(long$which, levels = c(value_a, value_b))
  cols <- .fl_group_cols(prof, c(value_a, value_b), palette)
  p <- ggplot2::ggplot(d, ggplot2::aes(y = .data$label)) +
    ggplot2::geom_segment(ggplot2::aes(x = .data$a, xend = .data$b, yend = .data$label),
                          colour = .fl_col(prof, "neutral"), linewidth = .fl_lw(prof, 1.6)) +
    ggplot2::geom_point(data = long, ggplot2::aes(x = .data$v, colour = .data$which),
                        size = prof$point_size * 1.4) +
    ggplot2::scale_colour_manual(values = cols, name = NULL)
  .fl_finish(p, prof, xlab, ylab, title) +
    ggplot2::theme(legend.position = "top", legend.justification = "left")
}

fl_trajectory <- function(data, time = "time", estimate = "estimate", lower = "lower",
                          upper = "upper", group = "group", journal = NULL, palette = NULL,
                          xlab = NULL, ylab = NULL, title = NULL) {
  prof <- fl_journal(journal)
  d <- data.frame(t = as.numeric(data[[time]]), est = as.numeric(data[[estimate]]),
                  lo = as.numeric(data[[lower]]), hi = as.numeric(data[[upper]]),
                  g = .fl_factor(data[[group]]))
  cols <- .fl_group_cols(prof, levels(d$g), palette)
  p <- ggplot2::ggplot(d, ggplot2::aes(.data$t, .data$est, colour = .data$g, fill = .data$g)) +
    ggplot2::geom_ribbon(ggplot2::aes(ymin = .data$lo, ymax = .data$hi), alpha = prof$ci_alpha,
                         colour = NA) +
    ggplot2::geom_line(linewidth = .fl_lw(prof, 1.6)) +
    ggplot2::geom_point(size = prof$point_size) +
    ggplot2::scale_x_continuous(breaks = sort(unique(d$t))) +
    ggplot2::scale_colour_manual(values = cols, aesthetics = c("colour", "fill"), name = NULL)
  .fl_finish(p, prof, xlab %||% time, ylab %||% estimate, title) +
    ggplot2::theme(legend.position = "top", legend.justification = "left")
}
