# style_nejm_forest.R: NEJM subgroup forest (striped rows, text columns, "Better" arrows).
#
# Ported from ~/KundishoraLab/figure-templates/nejm_plots/forest.py (plot_forest) and panels.py
# (forest_panel: label / N / estimate column widths in inches, header row, arrows at
# font_size * 1.4 + 8 pt under the axis with bold labels one small line lower), with the widths of
# ~/KundishoraLab/brain-avm/genotype-phenotype/analysis/geno_pheno/composers/fig2_nejm.py (panel_forest:
# label 1.45 in, N 0.5 in, estimate 1.05 in), 2026-12-03.
# Changed: drawn as a patchwork row of three ggplots (label + N text | forest | estimate text) with the
# text columns fixed in inches, plus an arrow strip under the forest; stripes run through all three.
# The genotype-phenotype utils.R table_forest was not reused: it is a JAMA-style table forest
# (estimate column on the left, base_size 14, dplyr), not the kit's design.

.nejm_register("forest", paste("~/KundishoraLab/figure-templates/nejm_plots/forest.py (plot_forest) +",
                               "panels.py (forest_panel) + brain-avm/genotype-phenotype",
                               "geno_pheno/composers/fig2_nejm.py (panel_forest)"))

.NEJM_FOREST_W <- c(label_w = 1.45, n_w = 0.5, est_w = 1.05)   # inches (fig2 panel_forest)

.nejm_forest_rows <- function(data, label, estimate, lower, upper, n, group) {
  out <- list(); cur <- NULL
  for (i in seq_len(nrow(data))) {
    g <- if (is.null(group)) NA else data[[group]][i]
    g <- if (is.na(g) || identical(as.character(g), "")) NA else as.character(g)
    if (!is.na(g) && !identical(g, cur))
      out[[length(out) + 1]] <- data.frame(label = g, n = NA_character_, est = NA_real_, lo = NA_real_,
                                           hi = NA_real_, indent = 0)
    cur <- if (is.na(g)) NULL else g
    nn <- if (!is.null(n) && !is.na(data[[n]][i])) format(data[[n]][i], big.mark = ",", trim = TRUE) else NA_character_
    out[[length(out) + 1]] <- data.frame(label = as.character(data[[label]][i]), n = nn,
                                         est = as.numeric(data[[estimate]][i]), lo = as.numeric(data[[lower]][i]),
                                         hi = as.numeric(data[[upper]][i]), indent = if (is.na(g)) 0 else 1)
  }
  r <- do.call(rbind, out)
  r$y <- -(seq_len(nrow(r)) - 1)
  r
}

fl_forest_nejm <- function(data, label = "label", estimate = "estimate", lower = "lower",
                           upper = "upper", n = NULL, group = NULL, ref = 1, log = TRUE,
                           favours = c("Favours A", "Favours B"), text_cols = TRUE,
                           journal = NULL, palette = NULL,
                           xlab = if (log) "Hazard ratio (95% CI)" else "Difference (95% CI)",
                           ylab = NULL, title = NULL, widths = NULL, digits = 2) {
  # NEJM forest (kit forest_panel): every other row shaded across all columns, subgroup headers with
  # indented levels, N right-aligned beside the axis, "est (lo–hi)" right-aligned at the far right,
  # black squares with capped CIs, a solid reference line, bold "Better" labels under two arrows.
  # xlab becomes the estimate column header; palette and ylab are ignored (NEJM forests are black).
  prof <- fl_journal(journal)
  S <- .NEJM_SIZE
  fam <- prof$font
  w <- .NEJM_FOREST_W; if (!is.null(widths)) w[names(widths)] <- unlist(widths)
  if (!isTRUE(text_cols)) w[c("n_w", "est_w")] <- c(0.05, 0.1)
  r <- .nejm_forest_rows(data, label, estimate, lower, upper, if (isTRUE(text_cols)) n else NULL, group)
  N <- nrow(r)
  ylim <- c(-(N - 1) - 0.6, 0.6)
  lo <- min(r$lo, ref, na.rm = TRUE); hi <- max(r$hi, ref, na.rm = TRUE)
  if (log) {
    k <- max(1, ceiling(max(abs(log2(c(lo, hi) / ref)))))   # symmetric about ref, as the kit's 0.25-4
    xl <- ref * 2^c(-k, k)
    ticks <- 2^seq(log2(xl[1]), log2(xl[2]))
  } else {
    ticks <- sort(unique(c(.nejm_nice(lo, hi, 5), ref)))
    if (min(ticks) > lo) ticks <- c(min(ticks) - diff(ticks)[1], ticks)
    if (max(ticks) < hi) ticks <- c(ticks, max(ticks) + diff(ticks)[1])
    xl <- range(ticks)
  }
  head <- if (grepl("95% CI", xlab %||% "")) xlab else paste0(xlab %||% "Estimate", " (95% CI)")
  head <- gsub("(^|\\s)(\\w)", "\\1\\U\\2", head, perl = TRUE)     # "Hazard Ratio (95% CI)"
  stripes <- r[seq(1, N, by = 2), , drop = FALSE]
  stripe <- ggplot2::geom_rect(data = stripes, ggplot2::aes(xmin = -Inf, xmax = Inf, ymin = .data$y - 0.5,
                                                            ymax = .data$y + 0.5),
                               fill = .NEJM_COL$shade, colour = NA, inherit.aes = FALSE)
  txt <- .nejm_txt(S$small)
  bare <- ggplot2::theme_void(base_family = fam) +
    ggplot2::theme(plot.margin = ggplot2::margin(S$small * 1.8, 0, 0, 0))   # room for the header row
  hdr_y <- 1

  # label + N column (x in inches from the panel's left edge)
  lw_in <- w[["label_w"]] + w[["n_w"]]
  left <- ggplot2::ggplot(r) + stripe +
    ggplot2::geom_text(ggplot2::aes(x = 0.03 + 0.1 * .data$indent, y = .data$y, label = .data$label),
                       hjust = 0, size = txt, family = fam) +
    ggplot2::geom_text(data = r[!is.na(r$n), , drop = FALSE],
                       ggplot2::aes(x = lw_in - 0.06, y = .data$y, label = .data$n), hjust = 1, size = txt, family = fam)
  if (isTRUE(text_cols))
    left <- left + ggplot2::annotate("text", x = 0.03, y = hdr_y, label = if (is.null(group)) "Analysis" else "Subgroup",
                                     hjust = 0, fontface = "bold", size = txt, family = fam) +
      ggplot2::annotate("text", x = lw_in - 0.06, y = hdr_y, label = if (is.null(n)) "" else "No. of Patients",
                        hjust = 1, fontface = "bold", size = txt, family = fam)
  left <- left + ggplot2::coord_cartesian(xlim = c(0, lw_in), ylim = ylim, expand = FALSE, clip = "off") + bare

  # forest
  est <- r[!is.na(r$est), , drop = FALSE]
  stripe_mid <- ggplot2::annotate("rect", xmin = xl[1], xmax = xl[2], ymin = stripes$y - 0.5, ymax = stripes$y + 0.5,
                                  fill = .NEJM_COL$shade, colour = NA)   # finite x: -Inf has no log
  mid <- ggplot2::ggplot(est, ggplot2::aes(x = .data$est, y = .data$y)) + stripe_mid +
    ggplot2::geom_vline(xintercept = ref, linewidth = .nejm_lw(1.0)) +
    ggplot2::geom_errorbar(ggplot2::aes(xmin = .data$lo, xmax = .data$hi), orientation = "y",
                           width = 0.3, linewidth = .nejm_lw(S$axes_lw)) +
    ggplot2::geom_point(shape = 15, size = .nejm_txt(S$font * 0.6) * 1.25) +
    (if (log) ggplot2::scale_x_log10(breaks = ticks, labels = format(ticks, drop0trailing = TRUE, trim = TRUE))
     else ggplot2::scale_x_continuous(breaks = ticks, labels = sub("^-", "−", format(ticks, trim = TRUE)))) +
    ggplot2::coord_cartesian(xlim = xl, ylim = ylim, expand = FALSE, clip = "off") +
    .nejm_theme(prof) +
    ggplot2::theme(axis.line.y = ggplot2::element_blank(), axis.ticks.y = ggplot2::element_blank(),
                   axis.text.y = ggplot2::element_blank(), axis.title = ggplot2::element_blank(),
                   plot.margin = ggplot2::margin(S$small * 1.8, 0, 0, 0))

  # estimate column
  rw <- w[["est_w"]]
  right <- ggplot2::ggplot(r) + stripe +
    (if (isTRUE(text_cols)) ggplot2::geom_text(
      data = est, ggplot2::aes(x = rw - 0.04, y = .data$y,
                               label = sprintf(sprintf("%%.%df (%%.%df–%%.%df)", digits, digits, digits),
                                               .data$est, .data$lo, .data$hi)),
      hjust = 1, size = txt, family = fam)) +
    (if (isTRUE(text_cols)) ggplot2::annotate("text", x = rw - 0.04, y = hdr_y, label = head, hjust = 1,
                                              fontface = "bold", size = txt, family = fam)) +
    ggplot2::coord_cartesian(xlim = c(0, rw), ylim = ylim, expand = FALSE, clip = "off") + bare

  top <- patchwork::wrap_plots(left, mid, right, nrow = 1,
                               widths = grid::unit(c(lw_in, 1, rw), c("in", "null", "in")))
  rows <- list(top)
  hts <- grid::unit(1, "null")
  if (!is.null(favours)) {
    # the arrows: from 0.035 either side of the reference to 0.04 / 0.96 of the axis width
    xr <- if (log) (log(ref) - log(xl[1])) / diff(log(xl)) else (ref - xl[1]) / diff(xl)
    ar <- data.frame(x = c(xr - 0.035, xr + 0.035), xend = c(0.04, 0.96))
    lab <- data.frame(x = (ar$x + ar$xend) / 2, label = favours[1:2])
    strip <- ggplot2::ggplot() +
      ggplot2::geom_segment(data = ar, ggplot2::aes(x = .data$x, xend = .data$xend, y = 1, yend = 1),
                            linewidth = .nejm_lw(1.0),
                            arrow = grid::arrow(length = grid::unit(5, "pt"), type = "closed", angle = 20)) +
      ggplot2::geom_text(data = lab, ggplot2::aes(x = .data$x, y = 0, label = .data$label), fontface = "bold",
                         size = txt, family = fam, lineheight = 0.9) +
      ggplot2::coord_cartesian(xlim = c(0, 1), ylim = c(-0.6, 1.4), expand = FALSE, clip = "off") +
      ggplot2::theme_void(base_family = fam) + ggplot2::theme(plot.margin = ggplot2::margin(0, 0, 0, 0))
    blank <- patchwork::plot_spacer()
    rows <- list(top, patchwork::wrap_plots(blank, strip, blank, nrow = 1,
                                            widths = grid::unit(c(lw_in, 1, rw), c("in", "null", "in"))))
    hts <- grid::unit(c(1, S$small * 3.2), c("null", "pt"))
  }
  out <- patchwork::wrap_plots(rows, ncol = 1, heights = hts)
  if (!is.null(title))
    out <- out + patchwork::plot_annotation(title = title, theme = ggplot2::theme(
      plot.title = ggplot2::element_text(size = S$title, face = "bold", family = fam, hjust = 0)))
  out
}
