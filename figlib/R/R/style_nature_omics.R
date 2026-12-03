# style_nature_omics.R: Nature-family omics and general panels (volcano, heatmap, trajectory, dumbbell,
# scatter_fit, boxdot, bar_ci, grotta).
#
# Ported 2026-12-03 from:
#   volcano     ~/KundishoraLab/brain-avm/gotham/scripts/07_manuscript_figures/_helpers/_nam.py (volcano:
#               two label columns with dotted leaders, direction titles) + ~/KundishoraLab/brain-avm/
#               avm-spatial-tx/scripts/utils/style/_scrna.py (volcano: point colours, dotted thresholds);
#               Python -> R, same look as figlib/python/figlib/styles/nature/_omics.py
#   heatmap     ~/ELab/Faeron/vendor/biome-lib/panels.R (panel_heatmap) with the gotham diverging map
#   trajectory  ~/ELab/Faeron/vendor/biome-lib/panels.R (panel_trajectory)
#   dumbbell    ~/ELab/Faeron/vendor/biome-lib/panels.R (panel_dumbbell)
#   scatter_fit ~/ELab/Faeron/vendor/biome-lib/panels.R (panel_scatter_fit; fk_regression_scatter look)
#   boxdot      gotham _helpers/_nam.py (boxplot + strip), Python -> R
#   bar_ci      ~/ELab/UKB_Optho/analysis/manuscript/figure_helpers.R (build_auc_bar_with_ci)
#   grotta      gotham _helpers/_nam.py (stacked_bar with connecting bands), Python -> R
# Changed: no gene / protein / cohort names, no statistics or counts printed on panels, facets and
# vocabulary-specific palettes dropped, 7 pt / 6 pt type.

local({
  gbm <- "~/KundishoraLab/brain-avm/gotham/scripts/07_manuscript_figures/_helpers/_nam.py"
  biome <- "~/ELab/Faeron/vendor/biome-lib/panels.R"
  .fl_register_source("nature", "volcano", paste0(gbm, " (volcano) + ~/KundishoraLab/brain-avm/avm-spatial-tx/scripts/utils/style/_scrna.py (volcano)"))
  .fl_register_source("nature", "heatmap", paste0(biome, " (panel_heatmap)"))
  .fl_register_source("nature", "trajectory", paste0(biome, " (panel_trajectory)"))
  .fl_register_source("nature", "dumbbell", paste0(biome, " (panel_dumbbell)"))
  .fl_register_source("nature", "scatter_fit", paste0(biome, " (panel_scatter_fit)"))
  .fl_register_source("nature", "boxdot", paste0(gbm, " (boxplot, strip)"))
  .fl_register_source("nature", "bar_ci", "~/ELab/UKB_Optho/analysis/manuscript/figure_helpers.R (build_auc_bar_with_ci)")
  .fl_register_source("nature", "grotta", paste0(gbm, " (stacked_bar) + ~/KundishoraLab/brain-avm/avm-spatial-tx/scripts/utils/style/_stacked_bar.py"))
})

# ---- volcano -----------------------------------------------------------------------------------
#' gotham volcano: significant points magenta (up) / blue (down), the rest light grey; dotted
#' thresholds; symmetric x; top labels stacked in a column at each side with dotted leaders; direction
#' names in the top corners. `palette` = c(up, down).
fl_volcano_nature <- function(data, effect = "effect", p = "p", label = NULL, fdr = NULL, n_label = 10,
                              thresholds = c(0.05, 1), journal = NULL, palette = NULL,
                              xlab = "log2 fold change", ylab = NULL, title = NULL,
                              direction_labels = c("Down", "Up")) {
  cols <- if (is.null(palette)) c(.NAT_UP, .NAT_DOWN) else unname(unlist(palette))[1:2]
  pr <- as.numeric(data[[p]])
  floor_p <- if (any(pr > 0, na.rm = TRUE)) min(pr[pr > 0], na.rm = TRUE) * 0.5 else 1e-300
  d <- data.frame(e = as.numeric(data[[effect]]), nlp = -log10(pmax(pr, floor_p)),
                  q = as.numeric(data[[fdr %||% p]]),
                  lab = if (is.null(label)) NA_character_ else as.character(data[[label]]))
  d$dir <- ifelse(d$q < thresholds[1] & abs(d$e) >= thresholds[2], ifelse(d$e > 0, "up", "down"), "ns")
  sym <- max(abs(d$e), na.rm = TRUE) * 1.25
  ymax <- max(d$nlp, na.rm = TRUE) * 1.12
  p_ <- ggplot2::ggplot(d, ggplot2::aes(.data$e, .data$nlp)) +
    ggplot2::geom_vline(xintercept = c(-1, 1) * thresholds[2], linetype = "dotted", colour = .NAT_THRESH,
                        linewidth = 0.2)
  if (is.null(fdr)) p_ <- p_ + ggplot2::geom_hline(yintercept = -log10(thresholds[1]), linetype = "dotted",
                                                    colour = .NAT_THRESH, linewidth = 0.2)
  p_ <- p_ +
    ggplot2::geom_point(data = d[d$dir == "ns", ], colour = .NAT_NS, size = 0.35, alpha = 0.5, stroke = 0) +
    ggplot2::geom_point(data = d[d$dir == "down", ], colour = cols[2], size = 0.5, alpha = 0.85, stroke = 0) +
    ggplot2::geom_point(data = d[d$dir == "up", ], colour = cols[1], size = 0.5, alpha = 0.85, stroke = 0)
  if (!is.null(label) && n_label > 0) {
    k <- max(1, ceiling(n_label / 2))
    side <- function(dir, s, col) {
      t <- d[d$dir == dir, ]
      t <- utils::head(t[order(-t$nlp), ], k)
      if (!nrow(t)) return(NULL)
      t$yt <- seq(ymax * 0.85, ymax * 0.05, length.out = nrow(t))
      t$xt <- s * sym * 0.98; t$xf <- s * sym * 0.72
      list(ggplot2::geom_segment(data = t, ggplot2::aes(x = .data$xf, xend = .data$e, y = .data$yt,
                                                        yend = .data$nlp),
                                 linetype = "11", linewidth = 0.2, colour = .NAT_ANNOTATION),
           ggplot2::geom_text(data = t, ggplot2::aes(x = .data$xt, y = .data$yt, label = .data$lab),
                              hjust = if (s < 0) 0 else 1, size = .nat_txt(.NAT_TICK * 0.9),
                              family = .NAT_FONT, colour = col))
    }
    p_ <- p_ + side("down", -1, cols[2]) + side("up", 1, cols[1])
  }
  if (length(direction_labels) == 2)
    p_ <- p_ + ggplot2::annotate("text", x = c(-1, 1) * sym * 0.98, y = ymax * 0.97, label = direction_labels,
                                 hjust = c(0, 1), size = .nat_txt(.NAT_TICK), family = .NAT_FONT,
                                 colour = c(cols[2], cols[1]))
  p_ + ggplot2::coord_cartesian(xlim = c(-sym, sym), ylim = c(0, ymax), expand = FALSE) +
    ggplot2::labs(x = xlab, y = ylab %||% (if (is.null(fdr)) "-log10 P" else "-log10 P"), title = title) +
    .nat_theme()
}

# ---- heatmap -----------------------------------------------------------------------------------
#' BioMe panel_heatmap: tiles with white 0.6 borders, symmetric limits (diverging) or 0..max, equal
#' tiles, no axis lines or ticks, 35-degree column labels, slim colourbar on the right. Colours: gotham
#' blue -> neutral -> magenta, or white -> magenta; `palette` = colour stops.
fl_heatmap_nature <- function(matrix, cluster_rows = TRUE, cluster_cols = TRUE, diverging = TRUE,
                              journal = NULL, palette = NULL, xlab = NULL, ylab = NULL, title = NULL,
                              legend_title = NULL) {
  m <- as.matrix(matrix)
  ro <- if (cluster_rows && nrow(m) > 2) stats::hclust(stats::dist(m), "average")$order else seq_len(nrow(m))
  co <- if (cluster_cols && ncol(m) > 2) stats::hclust(stats::dist(t(m)), "average")$order else seq_len(ncol(m))
  m <- m[ro, co, drop = FALSE]
  rn <- rownames(m) %||% as.character(seq_len(nrow(m))); cn <- colnames(m) %||% as.character(seq_len(ncol(m)))
  d <- data.frame(row = factor(rep(rn, times = ncol(m)), levels = rev(rn)),
                  col = factor(rep(cn, each = nrow(m)), levels = cn), est = as.vector(m))
  lim <- max(abs(d$est), na.rm = TRUE)
  stops <- if (!is.null(palette)) unname(unlist(palette)) else if (diverging) .NAT_DIVERGING else
    c(.nat_hex("FFFFFF"), .nat_hex("F5B8D5"), .NAT_UP)
  ggplot2::ggplot(d, ggplot2::aes(.data$col, .data$row)) +
    ggplot2::geom_tile(ggplot2::aes(fill = .data$est), colour = "white", linewidth = 0.6) +
    ggplot2::scale_fill_gradientn(colours = stops, limits = if (diverging) c(-lim, lim) else c(0, lim),
                                  na.value = "grey92", name = legend_title) +
    ggplot2::coord_equal() +
    ggplot2::guides(fill = ggplot2::guide_colourbar(barwidth = grid::unit(0.6, "lines"),
                                                    barheight = grid::unit(4.2, "lines"))) +
    ggplot2::labs(x = xlab, y = ylab, title = title) +
    .nat_theme(legend = "right") +
    ggplot2::theme(axis.text.x = ggplot2::element_text(angle = 35, hjust = 1, vjust = 1),
                   axis.ticks = ggplot2::element_blank(), axis.line = ggplot2::element_blank(),
                   legend.justification = "center")
}

# ---- trajectory --------------------------------------------------------------------------------
#' BioMe panel_trajectory: one 0.7 line per group over its band (alpha 0.18, no outline), horizontal
#' grey-93 grid, legend top-left in one row.
fl_trajectory_nature <- function(data, time = "time", estimate = "estimate", lower = "lower",
                                 upper = "upper", group = "group", journal = NULL, palette = NULL,
                                 xlab = NULL, ylab = NULL, title = NULL) {
  d <- data.frame(t = as.numeric(data[[time]]), fit = as.numeric(data[[estimate]]),
                  lo = as.numeric(data[[lower]]), hi = as.numeric(data[[upper]]),
                  g = if (is.null(group)) factor("all") else .fl_factor(data[[group]]))
  cols <- .nat_cols(levels(d$g), palette)
  ggplot2::ggplot(d, ggplot2::aes(.data$t, .data$fit, colour = .data$g, fill = .data$g)) +
    ggplot2::geom_ribbon(ggplot2::aes(ymin = .data$lo, ymax = .data$hi), alpha = .NAT_CI_ALPHA, colour = NA) +
    ggplot2::geom_line(linewidth = .NAT_LINE_LWD) +
    ggplot2::scale_colour_manual(values = cols, aesthetics = c("colour", "fill"), name = NULL) +
    ggplot2::labs(x = xlab, y = ylab, title = title) +
    .nat_theme(grid = "y", legend = if (is.null(group)) "none" else "top")
}

# ---- dumbbell ----------------------------------------------------------------------------------
#' BioMe panel_dumbbell: light grey (.NAT_SEGMENT) connector (0.9), ends as 2.1 points in the orange / purple pair, rows
#' top-down in data order, legend top-left, horizontal grid, optional null line (`null =`).
fl_dumbbell_nature <- function(data, label = "label", value_a = "value_a", value_b = "value_b",
                               journal = NULL, palette = NULL, xlab = NULL, ylab = NULL, title = NULL,
                               null = NULL, labels = c(value_a, value_b)) {
  lab <- as.character(data[[label]])
  wide <- data.frame(row = factor(lab, levels = rev(unique(lab))), x0 = as.numeric(data[[value_a]]),
                     x1 = as.numeric(data[[value_b]]))
  long <- rbind(data.frame(row = wide$row, est = wide$x0, end = labels[1]),
                data.frame(row = wide$row, est = wide$x1, end = labels[2]))
  long$end <- factor(long$end, levels = labels)
  cols <- if (is.null(palette)) c(.NAT_ORANGE, .NAT_PURPLE) else unname(unlist(palette))[1:2]
  p <- ggplot2::ggplot(long, ggplot2::aes(y = .data$row))
  if (!is.null(null)) p <- p + ggplot2::geom_vline(xintercept = null, colour = .NAT_RULE, linewidth = 0.35)
  p + ggplot2::geom_segment(data = wide, ggplot2::aes(x = .data$x0, xend = .data$x1, y = .data$row,
                                                      yend = .data$row),
                            colour = .NAT_SEGMENT, linewidth = 0.9) +
    ggplot2::geom_point(ggplot2::aes(x = .data$est, colour = .data$end), size = 2.1) +
    ggplot2::scale_colour_manual(values = stats::setNames(cols, labels), name = NULL) +
    ggplot2::labs(x = xlab, y = ylab, title = title) +
    .nat_theme(grid = "y", legend = "top")
}

# ---- scatter with fit --------------------------------------------------------------------------
#' BioMe panel_scatter_fit: solid 1.2 points, a 0.4 fitted line per colour group (lm or loess via
#' geom_smooth), CI band at alpha 0.18 when ci = TRUE, legend top, horizontal grey-93 grid.
fl_scatter_fit_nature <- function(data, x = "x", y = "y", group = NULL, method = "lm", ci = TRUE,
                                  journal = NULL, palette = NULL, xlab = NULL, ylab = NULL, title = NULL) {
  stopifnot(method %in% c("lm", "loess"))
  d <- data.frame(x = as.numeric(data[[x]]), y = as.numeric(data[[y]]),
                  g = if (is.null(group)) factor("all") else .fl_factor(data[[group]]))
  d <- d[stats::complete.cases(d), ]
  cols <- .nat_cols(levels(d$g), palette)
  ggplot2::ggplot(d, ggplot2::aes(.data$x, .data$y, colour = .data$g, fill = .data$g)) +
    ggplot2::geom_point(size = 1.2, stroke = 0) +
    ggplot2::geom_smooth(method = method, formula = y ~ x, se = ci, linewidth = 0.4, alpha = .NAT_CI_ALPHA,
                         level = 0.95) +
    ggplot2::scale_colour_manual(values = cols, aesthetics = c("colour", "fill"), name = NULL) +
    ggplot2::labs(x = xlab %||% x, y = ylab %||% y, title = title) +
    .nat_theme(grid = "y", legend = if (is.null(group)) "none" else "top")
}

# ---- box + dots --------------------------------------------------------------------------------
#' gotham box (Figure 1h style): boxes filled in the group colour (reference blue, then magenta), thin
#' lines, black median, no caps, no fliers, width 0.65, every observation as a small black jittered dot.
fl_boxdot_nature <- function(data, x = "group", y = "y", journal = NULL, palette = NULL, xlab = NULL,
                             ylab = NULL, title = NULL) {
  d <- data.frame(g = .fl_factor(data[[x]]), v = as.numeric(data[[y]]))
  d <- d[!is.na(d$v) & !is.na(d$g), ]
  cols <- .nat_cols(levels(d$g), palette, c(.NAT_DOWN, .NAT_UP, .NAT_ORANGE, .NAT_PURPLE, .NAT_TEAL))
  set.seed(0)
  d$xj <- as.numeric(d$g) + stats::runif(nrow(d), -0.12, 0.12)
  ggplot2::ggplot(d, ggplot2::aes(.data$g, .data$v)) +
    ggplot2::geom_boxplot(ggplot2::aes(fill = .data$g), width = 0.65, outlier.shape = NA, linewidth = 0.25,
                          staplewidth = 0, median.colour = "black", median.linewidth = 0.3) +
    ggplot2::geom_point(ggplot2::aes(x = .data$xj), size = 0.5, stroke = 0, colour = "black") +
    ggplot2::scale_fill_manual(values = cols, guide = "none") +
    ggplot2::labs(x = xlab, y = ylab, title = title) +
    .nat_theme(legend = "none")
}

# ---- bars with CI ------------------------------------------------------------------------------
#' UKB_Optho build_auc_bar_with_ci: bars 0.7 wide dodged within 0.8, no outline, 0.4 error bars with
#' 0.2 caps, the fill legend on the right.
fl_bar_ci_nature <- function(data, x = "group", estimate = "estimate", lower = "lower", upper = "upper",
                             group = NULL, journal = NULL, palette = NULL, xlab = NULL, ylab = NULL,
                             title = NULL) {
  d <- data.frame(x = .fl_factor(data[[x]]), est = as.numeric(data[[estimate]]),
                  lo = as.numeric(data[[lower]]), hi = as.numeric(data[[upper]]),
                  g = if (is.null(group)) factor("all") else .fl_factor(data[[group]]))
  cols <- .nat_cols(levels(d$g), palette)
  dg <- ggplot2::position_dodge(width = 0.8)
  ggplot2::ggplot(d, ggplot2::aes(.data$x, .data$est, fill = .data$g)) +
    ggplot2::geom_col(position = dg, width = 0.7) +
    ggplot2::geom_errorbar(ggplot2::aes(ymin = .data$lo, ymax = .data$hi), position = dg, width = 0.2,
                           linewidth = 0.4) +
    ggplot2::scale_fill_manual(values = cols, name = NULL) +
    ggplot2::scale_y_continuous(expand = ggplot2::expansion(mult = c(0, 0.05))) +
    ggplot2::labs(x = xlab, y = ylab, title = title) +
    .nat_theme(legend = if (is.null(group)) "none" else "right")
}

# ---- stacked composition (grotta) --------------------------------------------------------------
#' gotham stacked composition: one 100% bar per group (width 0.8), categories bottom-up on a white-to-
#' indigo ramp, translucent bands (alpha 0.35) with a dashed lower edge joining each category between
#' neighbouring bars, y ticks 0 / 50 / 100, legend right. No numbers on the bars (house rule).
fl_grotta_nature <- function(data, group = "group", category = "category", proportion = "proportion",
                             journal = NULL, palette = NULL, xlab = "Proportion of patients (%)",
                             ylab = NULL, title = NULL, legend_title = NULL) {
  gl <- .fl_levels(data[[group]]); cats <- .fl_levels(data[[category]])
  d <- data.frame(g = factor(as.character(data[[group]]), levels = gl),
                  c = factor(as.character(data[[category]]), levels = cats), p = as.numeric(data[[proportion]]))
  d <- stats::aggregate(p ~ g + c, d, sum)
  d$p <- d$p / stats::ave(d$p, d$g, FUN = sum)
  d <- d[order(d$g, d$c), ]
  d$top <- stats::ave(d$p, d$g, FUN = cumsum); d$bot <- d$top - d$p
  d$x <- as.numeric(d$g)
  cols <- if (is.null(palette)) stats::setNames(.nat_ramp(.NAT_INDIGO, 100)[round(seq(15, 100, length.out = length(cats)))], cats) else
    .nat_cols(cats, palette)
  w <- 0.8
  band <- do.call(rbind, lapply(seq_len(length(gl) - 1), function(i) {
    a <- d[d$x == i, ]; b <- d[d$x == i + 1, ]
    b <- b[match(a$c, b$c), ]
    do.call(rbind, lapply(seq_len(nrow(a)), function(j)
      data.frame(id = paste(i, j), c = a$c[j], x = c(i + w / 2, i + 1 - w / 2, i + 1 - w / 2, i + w / 2),
                 y = c(a$bot[j], b$bot[j], b$top[j], a$top[j]))))
  }))
  p <- ggplot2::ggplot(d)
  if (!is.null(band) && nrow(band)) {
    edge <- band[ave(seq_along(band$id), band$id, FUN = seq_along) <= 2, ]
    p <- p + ggplot2::geom_polygon(data = band, ggplot2::aes(.data$x, .data$y, group = .data$id, fill = .data$c),
                                   alpha = 0.35) +
      ggplot2::geom_line(data = edge, ggplot2::aes(.data$x, .data$y, group = .data$id), linetype = "42",
                         linewidth = 0.2, colour = .NAT_ANNOTATION)
  }
  p + ggplot2::geom_rect(ggplot2::aes(xmin = .data$x - w / 2, xmax = .data$x + w / 2, ymin = .data$bot,
                                      ymax = .data$top, fill = .data$c)) +
    ggplot2::scale_fill_manual(values = cols, name = legend_title, breaks = rev(cats)) +
    ggplot2::scale_x_continuous(breaks = seq_along(gl), labels = gl, expand = ggplot2::expansion(add = 0.1)) +
    ggplot2::scale_y_continuous(breaks = c(0, 0.5, 1), labels = c("0", "50", "100"),
                                expand = ggplot2::expansion(mult = c(0, 0.02))) +
    ggplot2::labs(x = ylab, y = xlab, title = title) +
    .nat_theme(legend = "right")
}
