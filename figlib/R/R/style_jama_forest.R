# style_jama_forest.R: JAMA table-plus-forest and grouped estimates plot.
#
# fl_forest_jama: ported from ~/NeuroVERT/glp1-sah-v10/analysis/jama/jama_templates.py
# (forest_plot) and ~/NeuroVERT/glp1-sah-v10/analysis/producers/01_figures_jama.py (forest_figure:
# x limits 0.92 x lowest CI / 1.08 x highest, "No." extra column), 2026-12-03. It replaces the
# earlier port of trinetx-cohort-template figure_helpers.R (jama_forest), so that R matches the
# Python version (figlib/python/figlib/styles/jama/_forest.py, forest).
# Changes: rows come from a data frame (`group` gives the bold section rows, as the paper's
# kind = "section"); columns sit at the paper's positions as fractions of the panel width; the
# estimate column uses `digits`. The text table and the forest are two patchwork panels sharing
# the row coordinates (the paper drew text on figure coordinates beside one axes).
# Kept: bold headers over a dark rule, light rules between rows (none before a section row), grey
# CI lines with slate squares (open squares for `hollow` rows), the dotted null line running up
# into the header, bold "Favors" labels either side of it in the header row, inward major/minor
# log ticks, no y axis. No row striping and no marker scaling: the paper has neither.
#
# fl_estimates_jama: ported from ~/NeuroVERT/trinetx-cohort-template/analysis/helpers/
# figure_helpers.R (jama_grouped_forest), 2026-12-03. Changes: `log` and `ref` arguments (the
# paper always drew a log axis with the null at 1); first label on top.
# Kept: series dodged by 0.55 and coloured by `group`, square points, capless error bars, dashed
# null line, theme_slate grid, legend on top without a title.

.fl_jama_est_label <- function(e, l, u, digits) {
  f <- function(v) formatC(v, format = "f", digits = digits)
  ifelse(l < 0 | u < 0, sprintf("%s (%s to %s)", f(e), f(l), f(u)),
         sprintf("%s (%s-%s)", f(e), f(l), f(u)))
}

.fl_jama_header <- function(xlab) {
  x <- tolower(xlab %||% "")
  ab <- c("hazard ratio" = "HR", "odds ratio" = "OR", "risk ratio" = "RR", "relative risk" = "RR",
          "incidence rate ratio" = "IRR")
  hit <- names(ab)[startsWith(x, names(ab))]
  if (length(hit)) paste0(ab[[hit[1]]], " (95% CI)") else "Estimate (95% CI)"
}

# x limits and ticks (Python _xlim): log axes pad the data by 0.92 / 1.08 and widen to the ticks.
.fl_jama_forest_xlim <- function(lo, hi, ref, log) {
  if (log) {
    a <- min(c(lo, ref), na.rm = TRUE) * 0.92; b <- max(c(hi, ref), na.rm = TRUE) * 1.08
    t <- .fl_jama_log_ticks(a, b)
    return(list(lim = c(min(a, t[1]), max(b, t[length(t)])), ticks = t))
  }
  a <- min(c(lo, ref), na.rm = TRUE); b <- max(c(hi, ref), na.rm = TRUE)
  pad <- 0.08 * (if (b - a == 0) 1 else b - a)
  t <- pretty(c(a - pad, b + pad), 5)
  list(lim = c(a - pad, b + pad), ticks = t[t >= a - pad & t <= b + pad])
}

fl_forest_jama <- function(data, label = "label", estimate = "estimate", lower = "lower",
                           upper = "upper", n = NULL, group = NULL, ref = 1, log = TRUE,
                           favours = c("Favours A", "Favours B"), text_cols = TRUE,
                           journal = NULL, palette = NULL,
                           xlab = if (log) "Hazard ratio (95% CI)" else "Difference (95% CI)",
                           ylab = NULL, title = NULL, digits = 2, label_header = NULL,
                           est_header = NULL, hollow = NULL) {
  # JAMA-only arguments: label_header (default "Subgroup" with `group`, else "Comparison"),
  # est_header (default from xlab, e.g. "HR (95% CI)"), hollow (a logical column: open squares,
  # as the paper's second measure). `ylab` is ignored (the forest has no y axis).
  prof <- fl_journal(journal)
  P <- .FL_JAMA_PT; h <- .fl_jama_house(prof); fam <- prof$font; fs <- prof$base_size
  mc <- if (!is.null(palette)) unname(unlist(palette))[1] else h$slate
  df <- data.frame(label = as.character(data[[label]]), est = as.numeric(data[[estimate]]),
                   lo = as.numeric(data[[lower]]), hi = as.numeric(data[[upper]]),
                   section = if (is.null(group)) "" else as.character(data[[group]]),
                   n = if (is.null(n)) NA_real_ else as.numeric(data[[n]]),
                   hollow = if (is.null(hollow)) FALSE else as.logical(data[[hollow]]),
                   stringsAsFactors = FALSE)
  df$section[is.na(df$section)] <- ""; df$hollow[is.na(df$hollow)] <- FALSE
  # ungrouped rows first, then each section under a bold header row (figlib's _rows order)
  rows <- list()
  for (sec in c("", setdiff(unique(df$section), ""))) {
    r <- df[df$section == sec, , drop = FALSE]
    if (!nrow(r)) next
    if (nzchar(sec)) rows[[length(rows) + 1]] <- data.frame(
      label = sec, est = NA, lo = NA, hi = NA, section = sec, n = NA, hollow = FALSE,
      header = TRUE, indent = FALSE)
    r$header <- FALSE; r$indent <- nzchar(sec)
    rows[[length(rows) + 1]] <- r
  }
  R <- do.call(rbind, rows); N <- nrow(R)
  R$y <- -(seq_len(N) - 1)                       # row i of the paper sits at y = -i
  dat <- R[!R$header & !is.na(R$est), , drop = FALSE]
  head <- if (length(favours)) 1.77 else 1.0     # header height in rows (paper: 0.46 in / 0.26 in)
  ylim <- c(-(N - 0.5 + 0.25), 0.5 + head)
  lo_x <- dat$lo; hi_x <- dat$hi
  if (length(favours)) {                         # room for both Favors labels around the null
    w <- diff(range(c(dat$lo, dat$hi), na.rm = TRUE))
    pad <- if (log) c(ref / 1.25, ref * 1.25) else ref + c(-0.1, 0.1) * w
    lo_x <- c(lo_x, pad); hi_x <- c(hi_x, pad)
  }
  xl <- .fl_jama_forest_xlim(lo_x, hi_x, ref, log); xlim <- xl$lim; ticks <- xl$ticks
  minor <- if (log) {
    m <- as.vector(outer(1:9, c(0.1, 1, 10)))
    m[m > xlim[1] & m < xlim[2] & !(m %in% ticks)]
  } else NULL
  lab_size <- .fl_jama_tsz(fs)

  xs <- if (log) ggplot2::scale_x_log10(breaks = ticks, labels = .fl_jama_fmt_tick(ticks),
                                        minor_breaks = minor, limits = xlim, expand = c(0, 0))
        else ggplot2::scale_x_continuous(breaks = ticks, labels = .fl_jama_fmt_tick(ticks),
                                         minor_breaks = NULL, limits = xlim, expand = c(0, 0))
  ys <- if (text_cols) ggplot2::scale_y_continuous(limits = ylim, expand = c(0, 0))
        else ggplot2::scale_y_continuous(
          limits = ylim, expand = c(0, 0), breaks = R$y,
          labels = as.expression(lapply(seq_len(N), function(i) {
            s <- paste0(if (R$indent[i] && !R$header[i]) "   " else "", R$label[i])
            if (R$header[i]) bquote(bold(.(s))) else s
          })))
  dat$lo_c <- pmax(dat$lo, xlim[1]); dat$hi_c <- pmin(dat$hi, xlim[2])
  dat$fill <- ifelse(dat$hollow, "white", mc)
  p_forest <- ggplot2::ggplot(dat, ggplot2::aes(y = .data$y)) +
    ggplot2::annotate("segment", x = ref, xend = ref, y = 0.5 + head - 0.3, yend = ylim[1],
                      linetype = "13", colour = h$null, linewidth = .fl_jama_lw(P$forest_null_lw)) +
    ggplot2::geom_segment(ggplot2::aes(x = .data$lo_c, xend = .data$hi_c, yend = .data$y),
                          colour = h$ci, linewidth = .fl_jama_lw(P$forest_ci_lw), lineend = "butt") +
    ggplot2::geom_point(ggplot2::aes(x = .data$est, fill = .data$fill), shape = 22, colour = mc,
                        stroke = .fl_jama_stroke(1), size = .fl_jama_pts(P$forest_ms, .fl_jama_stroke(1))) +
    ggplot2::scale_fill_identity() +
    xs + ys + ggplot2::coord_cartesian(clip = "off") +
    ggplot2::guides(x = ggplot2::guide_axis(minor.ticks = log)) +
    ggplot2::labs(x = xlab, y = NULL, title = if (!text_cols) title) +
    ggplot2::theme_classic(base_size = fs, base_family = fam) +
    ggplot2::theme(
      axis.line.y = ggplot2::element_blank(), axis.ticks.y = ggplot2::element_blank(),
      axis.line.x = ggplot2::element_line(colour = "black", linewidth = .fl_jama_lw(P$axis_lw)),
      axis.ticks.x = ggplot2::element_line(colour = "black", linewidth = .fl_jama_lw(P$axis_lw)),
      axis.minor.ticks.x.bottom = ggplot2::element_line(colour = "black", linewidth = .fl_jama_lw(0.6)),
      axis.ticks.length.x = grid::unit(-P$forest_major_tick, "pt"),
      axis.minor.ticks.length.x = grid::unit(-P$forest_minor_tick, "pt"),
      axis.text.x = ggplot2::element_text(size = fs, colour = "black", margin = ggplot2::margin(t = 5)),
      axis.title.x = ggplot2::element_text(size = fs, colour = "black", margin = ggplot2::margin(t = 6)),
      plot.title = ggplot2::element_text(face = "bold", size = fs + 1, hjust = 0),
      plot.title.position = "plot",
      plot.margin = ggplot2::margin(4, 4, 4, 0))
  if (length(favours)) {
    hy <- 0.5 + head * 0.5
    nx <- if (log) c(ref / 1.06, ref * 1.06) else ref + c(-1, 1) * 0.02 * diff(xlim)
    p_forest <- p_forest +
      ggplot2::annotate("text", x = nx[1], y = hy, label = favours[1], hjust = 1, fontface = "bold",
                        size = .fl_jama_tsz(fs - 0.5), family = fam, lineheight = 1.15) +
      ggplot2::annotate("text", x = nx[2], y = hy, label = favours[2], hjust = 0, fontface = "bold",
                        size = .fl_jama_tsz(fs - 0.5), family = fam, lineheight = 1.15)
  }
  if (!text_cols) {
    return(p_forest + ggplot2::theme(axis.text.y = ggplot2::element_text(size = fs, colour = "black",
                                                                         hjust = 0),
                                     plot.margin = ggplot2::margin(4, 4, 4, 4)))
  }
  p_forest <- p_forest + ggplot2::theme(axis.text.y = ggplot2::element_blank())

  # text table: the paper's columns as fractions of the whole panel width
  has_n <- !is.null(n)
  px <- if (has_n) c(0.68, 0.98) else c(0.65, 0.97)
  est_x <- if (has_n) 0.46 else 0.48; n_x <- 0.42; tx0 <- 0.017; tx1 <- px[1] - 0.017
  lh <- label_header %||% (if (is.null(group)) "Comparison" else "Subgroup")
  R$x <- tx0 + ifelse(R$header | !R$indent, 0, 0.13 / 7)
  R$face <- ifelse(R$header, "bold", "plain")
  dat$est_label <- .fl_jama_est_label(dat$est, dat$lo, dat$hi, digits)
  # light rule under each row unless the next row is a section header
  nxt_hdr <- c(R$header[-1], TRUE)
  rules <- data.frame(y = R$y[!nxt_hdr] - 0.5)
  hd <- data.frame(x = c(tx0, est_x, if (has_n) n_x), hjust = c(0, 0, if (has_n) 1),
                   label = c(lh, est_header %||% .fl_jama_header(xlab), if (has_n) "No."))
  p_table <- ggplot2::ggplot() +
    ggplot2::geom_segment(data = rules, ggplot2::aes(x = tx0, xend = tx1, y = .data$y, yend = .data$y),
                          colour = h$rowline, linewidth = .fl_jama_lw(P$forest_row_lw)) +
    ggplot2::annotate("segment", x = tx0, xend = tx1, y = 0.5, yend = 0.5, colour = h$rule,
                      linewidth = .fl_jama_lw(P$forest_rule_lw)) +
    ggplot2::geom_text(data = hd, ggplot2::aes(x = .data$x, y = 0.62, label = .data$label,
                                               hjust = .data$hjust),
                       vjust = 0, fontface = "bold", size = lab_size, family = fam) +
    ggplot2::geom_text(data = R, ggplot2::aes(x = .data$x, y = .data$y, label = .data$label,
                                              fontface = .data$face),
                       hjust = 0, size = lab_size, family = fam) +
    ggplot2::geom_text(data = dat, ggplot2::aes(x = est_x, y = .data$y, label = .data$est_label),
                       hjust = 0, size = lab_size, family = fam) +
    ggplot2::scale_x_continuous(limits = c(0, px[1]), expand = c(0, 0)) + ys +
    ggplot2::coord_cartesian(clip = "off") +
    ggplot2::theme_void(base_family = fam) +
    ggplot2::theme(plot.margin = ggplot2::margin(4, 0, 4, 4))
  if (has_n) {
    dn <- dat[!is.na(dat$n), , drop = FALSE]
    dn$n_label <- format(round(dn$n), big.mark = ",", trim = TRUE)
    p_table <- p_table + ggplot2::geom_text(data = dn, ggplot2::aes(x = n_x, y = .data$y, label = .data$n_label),
                                            hjust = 1, size = lab_size, family = fam)
  }
  out <- p_table + p_forest + patchwork::plot_spacer() +
    patchwork::plot_layout(widths = c(px[1], px[2] - px[1], 1 - px[2]))
  if (!is.null(title)) out <- out + patchwork::plot_annotation(
    title = title, theme = ggplot2::theme(plot.title = ggplot2::element_text(
      face = "bold", size = fs + 1, family = fam, hjust = 0)))
  out
}

fl_estimates_jama <- function(data, label = "label", estimate = "estimate", lower = "lower",
                              upper = "upper", group = NULL, journal = NULL, palette = NULL,
                              xlab = "Estimate (95% CI)", ylab = NULL, title = NULL,
                              log = FALSE, ref = NULL) {
  prof <- fl_journal(journal)
  S <- .FL_JAMA_SIZES; k <- .fl_jama_k(prof)
  d <- data.frame(label = .fl_factor(data[[label]]), est = as.numeric(data[[estimate]]),
                  lo = as.numeric(data[[lower]]), hi = as.numeric(data[[upper]]),
                  g = if (is.null(group)) "all" else as.character(data[[group]]))
  d$label <- factor(d$label, levels = rev(levels(d$label)))
  lev <- .fl_levels(d$g); d$g <- factor(d$g, levels = lev)
  cols <- .fl_jama_arm_cols(prof, lev, palette)
  if (is.null(ref) && log) ref <- 1
  dodge <- ggplot2::position_dodge(width = if (is.null(group)) 0 else S$grouped_dodge)
  p <- ggplot2::ggplot(d, ggplot2::aes(x = .data$est, y = .data$label, colour = .data$g))
  if (!is.null(ref)) p <- p + ggplot2::geom_vline(xintercept = ref, linetype = "22", colour = "black",
                                                  linewidth = S$grouped_null_lw)
  p <- p + ggplot2::geom_errorbar(ggplot2::aes(xmin = .data$lo, xmax = .data$hi), width = 0,
                                  linewidth = S$grouped_err_lw, position = dodge, orientation = "y") +
    ggplot2::geom_point(size = S$grouped_point * k, shape = 15, position = dodge) +
    ggplot2::scale_colour_manual(values = cols, name = NULL,
                                 guide = if (is.null(group)) "none" else "legend")
  if (log) {
    rng <- range(c(d$lo, d$hi, ref), na.rm = TRUE)
    ticks <- .fl_jama_log_ticks(rng[1] * 0.95, rng[2] * 1.05)
    x_lim <- c(min(c(rng, ticks)) * 0.95, max(c(rng, ticks)) * 1.05)
    p <- p + ggplot2::scale_x_log10(breaks = ticks, labels = format(ticks, drop0trailing = TRUE, trim = TRUE),
                                    limits = x_lim, expand = c(0, 0))
  }
  p + ggplot2::labs(x = xlab, y = ylab, title = title) +
    .fl_jama_theme(prof) +
    ggplot2::theme(legend.position = "top", legend.key.height = grid::unit(8 * k, "pt"),
                   panel.grid.major.y = ggplot2::element_line(colour = .fl_jama_house(prof)$grid,
                                                              linewidth = 0.3),
                   plot.margin = ggplot2::margin(6 * k, 12 * k, 4 * k, 4 * k))
}
