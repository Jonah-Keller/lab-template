# style_jama_balance.R: JAMA Love plot and propensity-score distribution panels.
#
# fl_love_jama: ported from ~/NeuroVERT/trinetx-cohort-template/analysis/helpers/figure_helpers.R
# (love_plot), 2026-12-03. Changes: columns from a data frame instead of the baseline manifest;
# sizes scaled to the profile; `threshold` and the contract's x label (the source wrote
# "|Standardized mean difference|"). Kept: rows sorted by |SMD| before matching, dashed dark-gold
# threshold line, grey connector, open grey circles before and filled dots after in the exposure
# colour, x from 0 to at least 0.45, theme_slate grid, no legend (legend = TRUE adds one).
#
# fl_ps_mirror_jama: ported from ~/NeuroVERT/glp1-sah-v10/analysis/jama/jama_templates.py
# (density_panel), 2026-12-03 (Python only; this is the R port). The lab's JAMA papers overlaid
# each arm's percentage distribution instead of mirroring counts: before matching as a dashed step
# outline, after matching filled at 35%. With `matched` (a logical column) the filled bars are the
# matched subset; without it they are the whole sample and the outline is omitted.

fl_love_jama <- function(data, covariate = "covariate", smd_before = "smd_before",
                         smd_after = "smd_after", threshold = 0.1, journal = NULL, palette = NULL,
                         xlab = "Absolute standardized mean difference", ylab = NULL, title = NULL,
                         labels = c("Before matching", "After matching"), legend = FALSE) {
  prof <- fl_journal(journal)
  S <- .FL_JAMA_SIZES; k <- .fl_jama_k(prof); h <- .fl_jama_house(prof)
  point_col <- if (!is.null(palette)) unname(unlist(palette))[1] else h$exposure
  df <- data.frame(char = as.character(data[[covariate]]), before = abs(as.numeric(data[[smd_before]])),
                   after = abs(as.numeric(data[[smd_after]])))
  df <- df[!is.na(df$before), ]
  df <- df[order(df$before), ]
  df$char <- factor(df$char, levels = unique(df$char))
  long <- rbind(data.frame(char = df$char, x = df$before, when = labels[1]),
                data.frame(char = df$char, x = df$after, when = labels[2]))
  long$when <- factor(long$when, levels = labels)
  p <- ggplot2::ggplot(df)
  if (!is.null(threshold)) p <- p + ggplot2::geom_vline(xintercept = threshold, linetype = "22",
                                                        colour = h$threshold, linewidth = S$love_thr_lw)
  p + ggplot2::geom_segment(ggplot2::aes(y = .data$char, yend = .data$char, x = .data$after,
                                         xend = .data$before), colour = "grey80", linewidth = S$love_seg_lw) +
    ggplot2::geom_point(data = long, ggplot2::aes(x = .data$x, y = .data$char, shape = .data$when,
                                                  fill = .data$when, colour = .data$when),
                        size = S$love_point * k * 1.4) +
    ggplot2::scale_shape_manual(values = stats::setNames(c(21, 21), labels), name = NULL) +
    ggplot2::scale_fill_manual(values = stats::setNames(c("white", point_col), labels), name = NULL) +
    ggplot2::scale_colour_manual(values = stats::setNames(c("grey45", point_col), labels), name = NULL) +
    ggplot2::scale_x_continuous(limits = c(0, max(0.45, max(df$before, na.rm = TRUE) * 1.05))) +
    ggplot2::labs(title = title, x = xlab, y = ylab) +
    .fl_jama_theme(prof) +
    ggplot2::theme(plot.title = ggplot2::element_text(face = "bold"),
                   legend.position = if (legend) "bottom" else "none",
                   plot.margin = ggplot2::margin(4 * k, 14 * k, 4 * k, 4 * k))
}

fl_ps_mirror_jama <- function(data, ps = "ps", treatment = "treatment", journal = NULL, palette = NULL,
                              xlab = "Propensity score", ylab = "Count", title = NULL, bins = 30,
                              labels = NULL, matched = NULL) {
  prof <- fl_journal(journal)
  S <- .FL_JAMA_SIZES
  if (identical(ylab, "Count")) ylab <- "Patients, %"
  names_ <- labels %||% c("Treated", "Control")
  cols <- .fl_jama_arm_cols(prof, names_, palette, first = "slate")
  tr <- as.logical(data[[treatment]])
  sc <- as.numeric(data[[ps]])
  m <- if (is.null(matched)) rep(TRUE, length(sc)) else as.logical(data[[matched]])
  edges <- seq(0, 1, length.out = bins + 1); mid <- (edges[-1] + edges[-length(edges)]) / 2
  w <- edges[2] - edges[1]
  pct <- function(keep) {
    hc <- graphics::hist(sc[keep], breaks = edges, plot = FALSE)$counts
    if (sum(hc)) hc / sum(hc) * 100 else hc
  }
  sfx <- function(s) if (is.null(matched)) "" else paste0(", ", s)
  after <- rbind(data.frame(x = mid, y = pct(tr & m), arm = paste0(names_[1], sfx("after"))),
                 data.frame(x = mid, y = pct(!tr & m), arm = paste0(names_[2], sfx("after"))))
  fills <- stats::setNames(unname(cols), unique(after$arm))
  p <- ggplot2::ggplot() +
    ggplot2::geom_col(data = after, ggplot2::aes(.data$x, .data$y, fill = .data$arm), width = w,
                      position = "identity", alpha = S$density_alpha, colour = NA)
  if (!is.null(matched)) {
    before <- rbind(data.frame(x = mid, y = pct(tr), arm = paste0(names_[1], ", before")),
                    data.frame(x = mid, y = pct(!tr), arm = paste0(names_[2], ", before")))
    p <- p + ggplot2::geom_step(data = before, ggplot2::aes(.data$x, .data$y, colour = .data$arm),
                                direction = "mid", linetype = "32", linewidth = S$density_lw) +
      ggplot2::scale_colour_manual(values = stats::setNames(unname(cols), unique(before$arm)), name = NULL)
  }
  rng <- range(sc, na.rm = TRUE)
  p + ggplot2::scale_fill_manual(values = fills, name = NULL) +
    ggplot2::coord_cartesian(xlim = c(max(0, rng[1] - w), min(1, rng[2] + w))) +
    ggplot2::scale_y_continuous(expand = ggplot2::expansion(c(0, 0.05))) +
    ggplot2::labs(x = xlab, y = ylab, title = title) +
    .fl_jama_theme(prof, grid = FALSE) +
    ggplot2::theme(legend.position = "inside", legend.position.inside = c(0.98, 0.98),
                   legend.justification = c(1, 1), legend.text = ggplot2::element_text(size = prof$base_size - 1.5),
                   legend.key.size = grid::unit(0.6, "lines"))
}
