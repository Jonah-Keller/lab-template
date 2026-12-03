# panels_clinical.R: fl_love, fl_ps_mirror, fl_spline, fl_grotta, fl_consort.
# Adapted from ~/NeuroVERT/MMD/code/plots/{plot_love,plot_ps_mirror,plot_rcs_spline}.R
# (2026-12-03), ~/NeuroVERT/trinetx-cohort-template/analysis/helpers/figure_helpers.R
# (love_plot; 2026-12-03) and ~/KundishoraLab/figure-templates/R/figkit.R (fk_stacked_bar;
# 2026-12-03). No cobalt dependency: pass SMDs in directly.

fl_love <- function(data, covariate = "covariate", smd_before = "smd_before",
                    smd_after = "smd_after", threshold = 0.1, journal = NULL, palette = NULL,
                    xlab = "Absolute standardized mean difference", ylab = NULL, title = NULL,
                    labels = c("Before matching", "After matching")) {
  prof <- fl_journal(journal)
  d <- data.frame(cov = as.character(data[[covariate]]), b = abs(as.numeric(data[[smd_before]])),
                  a = abs(as.numeric(data[[smd_after]])))
  d$cov <- factor(d$cov, levels = d$cov[order(d$b)])
  long <- rbind(data.frame(cov = d$cov, v = d$b, stage = labels[1]),
                data.frame(cov = d$cov, v = d$a, stage = labels[2]))
  long$stage <- factor(long$stage, levels = labels)
  cols <- if (is.null(palette)) stats::setNames(c(.fl_col(prof, "neutral"), .fl_col(prof, "primary")), labels)
          else .fl_group_cols(prof, labels, palette)
  lw <- .fl_lw(prof)
  p <- ggplot2::ggplot(long, ggplot2::aes(.data$v, .data$cov)) +
    ggplot2::geom_vline(xintercept = 0, linewidth = lw, colour = .fl_col(prof, "neutral")) +
    ggplot2::geom_vline(xintercept = threshold, linetype = "dashed", linewidth = lw) +
    ggplot2::geom_line(ggplot2::aes(group = .data$cov), colour = .fl_col(prof, "neutral"),
                       linewidth = lw * 0.6) +
    ggplot2::geom_point(ggplot2::aes(colour = .data$stage), size = prof$point_size * 1.3) +
    ggplot2::scale_colour_manual(values = cols, name = NULL) +
    ggplot2::scale_x_continuous(limits = c(0, max(long$v, threshold) * 1.05),
                                expand = ggplot2::expansion(mult = c(0, 0.02)))
  .fl_finish(p, prof, xlab, ylab, title) +
    ggplot2::theme(legend.position = "top", legend.justification = "left")
}

fl_ps_mirror <- function(data, ps = "ps", treatment = "treatment", journal = NULL, palette = NULL,
                         xlab = "Propensity score", ylab = "Count", title = NULL, bins = 30,
                         labels = NULL) {
  prof <- fl_journal(journal)
  tr <- data[[treatment]]
  lev <- sort(unique(tr[!is.na(tr)]))
  if (length(lev) != 2) stop("fl_ps_mirror: treatment must have exactly two values", call. = FALSE)
  labels <- labels %||% (if (all(lev %in% c(0, 1))) c("Control", "Treated") else as.character(lev))
  x <- as.numeric(data[[ps]])
  br <- seq(0, 1, length.out = bins + 1)
  h1 <- graphics::hist(x[tr == lev[2]], breaks = br, plot = FALSE)
  h0 <- graphics::hist(x[tr == lev[1]], breaks = br, plot = FALSE)
  d <- rbind(data.frame(mid = h1$mids, n = h1$counts, g = labels[2]),
             data.frame(mid = h0$mids, n = -h0$counts, g = labels[1]))
  d$g <- factor(d$g, levels = rev(labels))
  cols <- .fl_group_cols(prof, rev(labels), palette)
  p <- ggplot2::ggplot(d, ggplot2::aes(.data$mid, .data$n, fill = .data$g)) +
    ggplot2::geom_col(width = diff(br)[1] * 0.92) +
    ggplot2::geom_hline(yintercept = 0, linewidth = .fl_lw(prof)) +
    ggplot2::scale_fill_manual(values = cols, name = NULL) +
    ggplot2::scale_y_continuous(labels = function(v) format(abs(v), big.mark = ",", trim = TRUE)) +
    ggplot2::scale_x_continuous(limits = c(0, 1), expand = c(0.01, 0))
  .fl_finish(p, prof, xlab, ylab, title) +
    ggplot2::theme(legend.position = "top", legend.justification = "left")
}

#' Dose-response curve from precomputed estimates (e.g. an rms/survival spline fit).
#' hist: optional numeric vector (or column name in data) of exposure values drawn as a
#' histogram strip under the curve.
fl_spline <- function(data, x = "x", estimate = "estimate", lower = "lower", upper = "upper",
                      ref = NULL, hist = NULL, journal = NULL, palette = NULL, xlab = NULL,
                      ylab = NULL, title = NULL) {
  prof <- fl_journal(journal)
  d <- data.frame(x = as.numeric(data[[x]]), est = as.numeric(data[[estimate]]),
                  lo = as.numeric(data[[lower]]), hi = as.numeric(data[[upper]]))
  col <- .fl_cols(prof, 1, palette)
  lw <- .fl_lw(prof)
  p <- ggplot2::ggplot(d, ggplot2::aes(.data$x, .data$est)) +
    ggplot2::geom_ribbon(ggplot2::aes(ymin = .data$lo, ymax = .data$hi), fill = col,
                         alpha = prof$ci_alpha) +
    ggplot2::geom_line(colour = col, linewidth = lw * 1.6)
  if (!is.null(ref)) p <- p + ggplot2::geom_hline(yintercept = ref, linetype = "dashed",
                                                  linewidth = lw, colour = .fl_col(prof, "neutral"))
  xr <- range(d$x)
  p <- .fl_finish(p + ggplot2::scale_x_continuous(limits = xr), prof, xlab %||% x,
                  ylab %||% estimate, title)
  if (is.null(hist)) return(p)
  hv <- if (is.character(hist) && length(hist) == 1) data[[hist]] else hist
  hd <- data.frame(v = as.numeric(hv))
  ph <- ggplot2::ggplot(hd, ggplot2::aes(.data$v)) +
    ggplot2::geom_histogram(bins = 30, fill = .fl_col(prof, "neutral"), colour = NA,
                            boundary = xr[1]) +
    ggplot2::scale_x_continuous(limits = xr) +
    ggplot2::scale_y_continuous(expand = ggplot2::expansion(mult = c(0, 0.05)))
  ph <- .fl_finish(ph, prof, xlab %||% x, "Count", NULL)
  p <- p + ggplot2::theme(axis.title.x = ggplot2::element_blank())
  patchwork::wrap_plots(p, ph, ncol = 1, heights = c(4, 1))
}

.fl_lum <- function(hex) {
  rgb <- grDevices::col2rgb(hex) / 255
  0.2126 * rgb[1, ] + 0.7152 * rgb[2, ] + 0.0722 * rgb[3, ]
}

#' Grotta bars: horizontal 100% stacked bars of an ordinal outcome, first category at left.
fl_grotta <- function(data, group = "group", category = "category", proportion = "proportion",
                      journal = NULL, palette = NULL, xlab = "Proportion of patients (%)",
                      ylab = NULL, title = NULL) {
  prof <- fl_journal(journal)
  d <- data.frame(g = as.character(data[[group]]), c = as.character(data[[category]]),
                  v = as.numeric(data[[proportion]]))
  glev <- unique(d$g); clev <- .fl_levels(data[[category]])
  d$g <- factor(d$g, levels = rev(glev)); d$c <- factor(d$c, levels = rev(clev))
  d$v <- stats::ave(d$v, d$g, FUN = function(z) z / sum(z))
  k <- length(clev)
  cols <- if (!is.null(palette)) rep_len(unlist(palette), k) else
    grDevices::colorRampPalette(c(.fl_col(prof, "light_neutral"), .fl_col(prof, "primary"),
                                  .fl_col(prof, "accent")))(k + 1)[-1]
  cols <- stats::setNames(cols, clev)
  d$txtcol <- ifelse(.fl_lum(cols[as.character(d$c)]) < 0.5, "white", "black")
  d$lab <- ifelse(d$v >= 0.04, sprintf("%.0f", 100 * d$v), "")
  p <- ggplot2::ggplot(d, ggplot2::aes(.data$v, .data$g, fill = .data$c)) +
    ggplot2::geom_col(width = 0.6, colour = "white", linewidth = .fl_lw(prof, 0.6)) +
    ggplot2::geom_text(ggplot2::aes(label = .data$lab, colour = .data$txtcol),
                       position = ggplot2::position_stack(vjust = 0.5), size = .fl_txt(prof),
                       family = prof$font, show.legend = FALSE) +
    ggplot2::scale_colour_identity() +
    ggplot2::scale_fill_manual(values = cols, breaks = clev, name = NULL) +
    ggplot2::scale_x_continuous(labels = function(v) sprintf("%.0f", 100 * v),
                                expand = c(0, 0), breaks = seq(0, 1, 0.2)) +
    ggplot2::guides(fill = ggplot2::guide_legend(nrow = 1, reverse = FALSE))
  .fl_finish(p, prof, xlab, ylab, title) +
    ggplot2::theme(legend.position = "top", legend.justification = "left",
                   axis.line.y = ggplot2::element_blank(), axis.ticks.y = ggplot2::element_blank())
}

#' Convert a long CONSORT table (step, label, n, reason, excluded) into the `steps` list.
fl_consort_steps <- function(df) {
  lapply(split(df, df$step), function(s) {
    main <- s[!is.na(s$label) & nzchar(as.character(s$label)), ][1, ]
    ex <- s[!is.na(s$reason) & nzchar(as.character(s$reason)), ]
    list(label = as.character(main$label), n = main$n,
         excluded = lapply(seq_len(nrow(ex)), function(i)
           list(reason = as.character(ex$reason[i]), n = ex$excluded[i])))
  })
}

#' CONSORT / cohort flow. steps: list of list(label, n, excluded = list(list(reason, n))).
#' A data frame in the consort.csv layout is converted with fl_consort_steps().
fl_consort <- function(steps, journal = NULL, palette = NULL, xlab = NULL, ylab = NULL,
                       title = NULL) {
  prof <- fl_journal(journal)
  if (is.data.frame(steps)) steps <- fl_consort_steps(steps)
  steps <- unname(steps)
  fmt_n <- function(n) format(n, big.mark = ",", trim = TRUE)
  lw <- .fl_lw(prof); tsz <- .fl_txt(prof)
  ns <- length(steps); gap <- 2.2
  main <- data.frame(x = 0.3, y = -(seq_len(ns) - 1) * gap,
                     lab = vapply(steps, function(s) sprintf("%s\n(n = %s)", s$label, fmt_n(s$n)), ""))
  bw <- 0.42; bh <- 0.8
  ex <- do.call(rbind, lapply(seq_len(ns), function(i) {
    e <- steps[[i]]$excluded
    if (!length(e) || i == ns) return(NULL)
    tot <- sum(vapply(e, function(z) as.numeric(z$n), 0))
    lines <- vapply(e, function(z) sprintf("  %s (n = %s)", z$reason, fmt_n(z$n)), "")
    data.frame(x = 0.78, y = main$y[i] - gap / 2,
               lab = paste(c(sprintf("Excluded (n = %s)", fmt_n(tot)), lines), collapse = "\n"),
               nl = length(lines) + 1)
  }))
  edge <- .fl_col(prof, "accent"); fillc <- .fl_col(prof, "light_neutral")
  arr <- grid::arrow(length = grid::unit(prof$base_size / 2, "pt"), type = "closed")
  p <- ggplot2::ggplot() +
    ggplot2::geom_segment(data = main[-ns, , drop = FALSE],
                          ggplot2::aes(x = .data$x, xend = .data$x, y = .data$y - bh / 2,
                                       yend = .data$y - gap + bh / 2),
                          linewidth = lw, arrow = arr, colour = edge) +
    ggplot2::geom_rect(data = main, ggplot2::aes(xmin = .data$x - bw / 2, xmax = .data$x + bw / 2,
                                                 ymin = .data$y - bh / 2, ymax = .data$y + bh / 2),
                       fill = fillc, colour = edge, linewidth = lw) +
    ggplot2::geom_text(data = main, ggplot2::aes(.data$x, .data$y, label = .data$lab),
                       size = tsz, family = prof$font, lineheight = 0.95)
  if (!is.null(ex) && nrow(ex)) {
    ex$h <- 0.28 * ex$nl + 0.2
    p <- p +
      ggplot2::geom_segment(data = ex, ggplot2::aes(x = 0.3, xend = .data$x - 0.2, y = .data$y,
                                                    yend = .data$y),
                            linewidth = lw, arrow = arr, colour = edge) +
      ggplot2::geom_rect(data = ex, ggplot2::aes(xmin = .data$x - 0.2, xmax = .data$x + 0.22,
                                                 ymin = .data$y - .data$h / 2, ymax = .data$y + .data$h / 2),
                         fill = "white", colour = edge, linewidth = lw) +
      ggplot2::geom_text(data = ex, ggplot2::aes(.data$x - 0.19, .data$y, label = .data$lab),
                         hjust = 0, size = tsz, family = prof$font, lineheight = 0.95)
  }
  p + ggplot2::coord_cartesian(xlim = c(0.05, 1.01), ylim = c(min(main$y) - bh, bh), expand = FALSE) +
    ggplot2::labs(title = title) + ggplot2::theme_void(base_family = prof$font) +
    ggplot2::theme(plot.title = ggplot2::element_text(size = prof$title_size, face = "bold"),
                   plot.tag = ggplot2::element_text(size = prof$tag_size, face = "bold"))
}
