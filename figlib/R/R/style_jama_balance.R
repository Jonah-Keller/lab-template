# style_jama_balance.R: JAMA Love plot and propensity-score distribution panels.
#
# fl_love_jama: ported from ~/NeuroVERT/glp1-sah-v10/analysis/jama/jama_templates.py (love_panel),
# 2026-12-03. It replaces the earlier port of trinetx-cohort-template figure_helpers.R (love_plot),
# so that R matches the Python version (figlib/python/figlib/styles/jama/_balance.py, love).
# Changes: columns from a data frame; text sizes follow the profile font; `absolute = FALSE`
# draws signed SMDs with the threshold on both sides. Kept: rows sorted by imbalance before
# matching, dashed dark-gold 0.1 line, grey connector from after to before, open grey circles
# before and slate dots after, faint row grid, no y ticks, x from just left of 0, no legend (the
# papers name the markers in the caption; legend = TRUE adds one in the lower right).
#
# fl_ps_mirror_jama: ported from ~/NeuroVERT/glp1-sah-v10/analysis/jama/jama_templates.py
# (density_panel), 2026-12-03 (Python only; this is the R port). The lab's JAMA papers overlaid
# each arm's percentage distribution instead of mirroring counts: before matching as a dashed step
# outline, after matching filled at 35%. With `matched` (a logical column) the filled bars are the
# matched subset; without it they are the whole sample and the outline is omitted.

fl_love_jama <- function(data, covariate = "covariate", smd_before = "smd_before",
                         smd_after = "smd_after", threshold = 0.1, journal = NULL, palette = NULL,
                         xlab = "Absolute standardized mean difference", ylab = NULL, title = NULL,
                         labels = c("Before matching", "After matching"), legend = FALSE,
                         absolute = TRUE) {
  prof <- fl_journal(journal)
  P <- .FL_JAMA_PT; h <- .fl_jama_house(prof); fs <- prof$base_size
  col <- if (!is.null(palette)) unname(unlist(palette))[1] else h$slate
  f <- if (absolute) abs else identity
  df <- data.frame(char = as.character(data[[covariate]]), before = f(as.numeric(data[[smd_before]])),
                   after = f(as.numeric(data[[smd_after]])))
  df <- df[order(df$before), ]                     # stable: least imbalanced at the bottom
  df$char <- factor(df$char, levels = unique(df$char))
  long <- rbind(data.frame(char = df$char, x = df$before, when = labels[1]),
                data.frame(char = df$char, x = df$after, when = labels[2]))
  long$when <- factor(long$when, levels = labels)
  xmax <- max(0.3, max(abs(df$before), na.rm = TRUE) * 1.08)
  stroke <- .fl_jama_stroke(P$love_lw)
  p <- ggplot2::ggplot(df)
  if (!is.null(threshold)) {
    thr <- if (absolute) threshold else c(-threshold, threshold)
    p <- p + ggplot2::geom_vline(xintercept = thr, linetype = "32", colour = h$threshold,
                                 linewidth = .fl_jama_lw(P$love_lw))
  }
  p + ggplot2::geom_segment(ggplot2::aes(y = .data$char, yend = .data$char, x = .data$after,
                                         xend = .data$before), colour = h$segment,
                            linewidth = .fl_jama_lw(P$love_seg_lw)) +
    ggplot2::geom_point(data = long, ggplot2::aes(x = .data$x, y = .data$char, fill = .data$when,
                                                  colour = .data$when),
                        shape = 21, stroke = stroke, size = .fl_jama_pts(sqrt(P$love_s), stroke)) +
    ggplot2::scale_fill_manual(values = stats::setNames(c("white", col), labels), name = NULL) +
    ggplot2::scale_colour_manual(values = stats::setNames(c(h$before, col), labels), name = NULL) +
    ggplot2::scale_x_continuous(limits = c(if (absolute) -0.03 * xmax else -xmax, xmax),
                                expand = c(0, 0)) +
    ggplot2::coord_cartesian(clip = "off") +
    ggplot2::labs(title = title, x = xlab, y = ylab) +
    .fl_jama_open_theme(prof, fs, tick_len = 3) +
    ggplot2::theme(axis.text.x = ggplot2::element_text(size = fs - 0.5, colour = "black"),
                   axis.text.y = ggplot2::element_text(size = fs - 1, colour = "black"),
                   axis.ticks.y = ggplot2::element_blank(),
                   panel.grid.major.y = ggplot2::element_line(colour = h$ygrid,
                                                              linewidth = .fl_jama_lw(P$love_grid_lw)),
                   plot.title = ggplot2::element_text(face = "bold", size = fs + 0.5, hjust = 0),
                   plot.title.position = "panel",
                   legend.position = if (legend) "inside" else "none",
                   legend.position.inside = c(0.98, 0.02), legend.justification.inside = c(1, 0),
                   legend.text = ggplot2::element_text(size = fs - 1),
                   legend.background = ggplot2::element_blank(), legend.key = ggplot2::element_blank())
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
