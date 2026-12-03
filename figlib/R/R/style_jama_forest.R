# style_jama_forest.R: JAMA table-plus-forest and grouped estimates plot.
#
# fl_forest_jama: ported from ~/NeuroVERT/trinetx-cohort-template/analysis/helpers/figure_helpers.R
# (jama_forest) and analysis/producers/01_fig_cox_forest.R (sections, base_size 11), 2026-12-03.
# Changes: rows come from figlib's label/estimate/lower/upper columns (`group` = the paper's
# `section`, `n` = an extra "No." column); ticks widen the paper's HR_TICKS ladder to the data; a
# linear scale is allowed (log = FALSE); the bold "Favors" labels either side of the null line in
# the header row are taken from the lab's Python JAMA forest (glp1 jama_templates.py forest_plot),
# because jama_forest had none (favours = NULL removes them).
# Kept: text table left of the forest (widths 1.1 : 1), bold "Comparison" and "HR (95% CI)" headers
# over a rule that runs under both halves, bold section rows with indented members, filled
# squares (shape 22, size 3.4) on 0.6 whiskers in one colour, dotted null line, no y axis.
#
# fl_estimates_jama: ported from the same file (jama_grouped_forest), 2026-12-03. Changes: `log`
# and `ref` arguments (the paper always drew a log axis with the null at 1); first label on top.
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

fl_forest_jama <- function(data, label = "label", estimate = "estimate", lower = "lower",
                           upper = "upper", n = NULL, group = NULL, ref = 1, log = TRUE,
                           favours = c("Favours A", "Favours B"), text_cols = TRUE,
                           journal = NULL, palette = NULL,
                           xlab = if (log) "Hazard ratio (95% CI)" else "Difference (95% CI)",
                           ylab = NULL, title = NULL, digits = 2, label_header = NULL,
                           est_header = NULL) {
  prof <- fl_journal(journal)
  S <- .FL_JAMA_SIZES; k <- .fl_jama_k(prof); fam <- prof$font; tsz <- .fl_txt(prof)
  bs <- prof$base_size
  point_col <- if (!is.null(palette)) unname(unlist(palette))[1] else .fl_jama_house(prof)$exposure
  df <- data.frame(label = as.character(data[[label]]), est = as.numeric(data[[estimate]]),
                   lo = as.numeric(data[[lower]]), hi = as.numeric(data[[upper]]),
                   section = if (is.null(group)) "" else as.character(data[[group]]),
                   stringsAsFactors = FALSE)
  df$section[is.na(df$section)] <- ""
  df$n <- if (is.null(n)) NA_character_ else format(as.numeric(data[[n]]), big.mark = ",", trim = TRUE)
  df$est_label <- .fl_jama_est_label(df$est, df$lo, df$hi, digits)
  # ungrouped rows first, then each section under a bold header (jama_forest's layout)
  sections <- c("", setdiff(unique(df$section), ""))
  L <- list(); line <- 0L
  for (sec in sections) {
    rows <- df[df$section == sec, , drop = FALSE]
    if (!nrow(rows)) next
    if (nzchar(sec)) {
      line <- line + 1L
      L[[length(L) + 1]] <- data.frame(line = line, kind = "header", label = sec, est = NA, lo = NA,
                                       hi = NA, est_label = NA, n = NA, indent = 0)
    }
    rows$line <- line + seq_len(nrow(rows)); line <- max(rows$line)
    rows$kind <- "data"; rows$indent <- as.numeric(nzchar(sec))
    L[[length(L) + 1]] <- rows[, c("line", "kind", "label", "est", "lo", "hi", "est_label", "n", "indent")]
  }
  L <- do.call(rbind, L); L$y <- -L$line
  dat <- L[L$kind == "data", , drop = FALSE]; hdr <- L[L$kind == "header", , drop = FALSE]
  y_head <- 0.6; y_rule <- -0.1; y_bot <- -(max(L$line) + 0.6)
  y_top <- y_head + if (length(favours)) 0.9 else 0.4

  rng <- c(min(c(ref, dat$lo), na.rm = TRUE), max(c(ref, dat$hi), na.rm = TRUE))
  # room for both Favors labels when the estimates sit on one side of the null
  if (length(favours)) rng <- range(c(rng, if (log) ref * c(1 / 1.25, 1.25) else ref + c(-0.1, 0.1) * diff(rng)))
  if (log) {
    ticks <- .fl_jama_log_ticks(rng[1] * 0.95, rng[2] * 1.05)
    x_lim <- c(min(c(ticks, rng), na.rm = TRUE) * 0.95, max(c(ticks, rng), na.rm = TRUE) * 1.05)
    xs <- ggplot2::scale_x_log10(breaks = ticks, labels = format(ticks, drop0trailing = TRUE, trim = TRUE),
                                 limits = x_lim, expand = c(0, 0))
  } else {
    pad <- 0.08 * diff(rng); x_lim <- rng + c(-pad, pad)
    ticks <- pretty(x_lim, 5); ticks <- ticks[ticks >= x_lim[1] & ticks <= x_lim[2]]
    xs <- ggplot2::scale_x_continuous(breaks = ticks, limits = x_lim, expand = c(0, 0))
  }
  lab_y <- ifelse(L$indent > 0, paste0("    ", L$label), L$label)
  ys <- if (text_cols) ggplot2::scale_y_continuous(limits = c(y_bot, y_top), expand = c(0, 0))
        else ggplot2::scale_y_continuous(limits = c(y_bot, y_top), expand = c(0, 0), breaks = L$y,
                                         labels = lab_y)

  p_forest <- ggplot2::ggplot(dat, ggplot2::aes(y = .data$y)) +
    ggplot2::geom_vline(xintercept = ref, linetype = "dotted", linewidth = S$forest_null_lw) +
    ggplot2::geom_segment(ggplot2::aes(x = pmax(.data$lo, x_lim[1]), xend = pmin(.data$hi, x_lim[2]),
                                       yend = .data$y), linewidth = S$forest_seg_lw, colour = point_col) +
    ggplot2::geom_point(ggplot2::aes(x = .data$est), shape = 22, size = S$forest_point * k,
                        fill = point_col, colour = point_col) +
    xs + ys + ggplot2::coord_cartesian(clip = "off") + ggplot2::labs(x = xlab, title = if (!text_cols) title) +
    ggplot2::theme_classic(base_size = bs, base_family = fam) +
    ggplot2::theme(axis.line.y = ggplot2::element_blank(), axis.ticks.y = ggplot2::element_blank(),
                   axis.title.y = ggplot2::element_blank(),
                   axis.line.x = ggplot2::element_line(colour = "black", linewidth = S$forest_rule_lw),
                   axis.title.x = ggplot2::element_text(size = bs, colour = "black", margin = ggplot2::margin(t = 8 * k)),
                   axis.text.x = ggplot2::element_text(size = bs, colour = "black", margin = ggplot2::margin(t = 6 * k)),
                   plot.title = ggplot2::element_text(face = "bold", size = bs),
                   plot.margin = ggplot2::margin(6 * k, 12 * k, 6 * k, 4 * k))
  if (length(favours)) {
    nx <- if (log) c(ref / 1.06, ref * 1.06) else ref + c(-1, 1) * 0.02 * diff(x_lim)
    p_forest <- p_forest +
      ggplot2::annotate("text", x = nx[1], y = y_head + 0.25, label = favours[1], hjust = 1,
                        fontface = "bold", size = tsz * 0.94, family = fam, lineheight = 0.95) +
      ggplot2::annotate("text", x = nx[2], y = y_head + 0.25, label = favours[2], hjust = 0,
                        fontface = "bold", size = tsz * 0.94, family = fam, lineheight = 0.95)
  }
  if (!text_cols) {
    return(p_forest + ggplot2::theme(axis.text.y = ggplot2::element_text(size = bs, colour = "black",
                                                                         hjust = 0)))
  }
  p_forest <- p_forest + ggplot2::theme(axis.text.y = ggplot2::element_blank()) +
    ggplot2::annotate("segment", x = x_lim[1], xend = x_lim[2], y = y_rule, yend = y_rule,
                      linewidth = S$forest_rule_lw)

  has_n <- !is.null(n)
  est_x <- if (has_n) 1.14 else 1
  n_x <- 0.74
  indent <- if (nrow(hdr)) 0.04 else 0
  lh <- label_header %||% (if (is.null(group)) "Comparison" else "Subgroup")
  p_table <- ggplot2::ggplot() +
    ggplot2::annotate("text", x = 0, y = y_head, label = lh, hjust = 0, fontface = "bold", size = tsz, family = fam) +
    ggplot2::annotate("text", x = est_x, y = y_head, label = est_header %||% .fl_jama_header(xlab), hjust = 1,
                      fontface = "bold", size = tsz, family = fam) +
    ggplot2::annotate("segment", x = 0, xend = est_x + 0.02, y = y_rule, yend = y_rule, linewidth = S$forest_rule_lw) +
    ggplot2::geom_text(data = dat, ggplot2::aes(x = indent * .data$indent, y = .data$y, label = .data$label),
                       hjust = 0, size = tsz, family = fam) +
    ggplot2::geom_text(data = dat, ggplot2::aes(x = est_x, y = .data$y, label = .data$est_label),
                       hjust = 1, size = tsz, family = fam) +
    ggplot2::scale_x_continuous(limits = c(0, est_x + 0.02), expand = c(0, 0)) + ys +
    ggplot2::coord_cartesian(clip = "off") +
    ggplot2::theme_void(base_family = fam) +
    ggplot2::theme(plot.margin = ggplot2::margin(6 * k, 4 * k, 6 * k, 6 * k))
  if (nrow(hdr)) p_table <- p_table +
    ggplot2::geom_text(data = hdr, ggplot2::aes(x = 0, y = .data$y, label = .data$label), hjust = 0,
                       fontface = "bold", size = tsz, family = fam)
  if (has_n) p_table <- p_table +
    ggplot2::annotate("text", x = n_x, y = y_head, label = "No.", hjust = 1, fontface = "bold",
                      size = tsz, family = fam) +
    ggplot2::geom_text(data = dat, ggplot2::aes(x = n_x, y = .data$y, label = .data$n), hjust = 1,
                       size = tsz, family = fam)
  out <- p_table + p_forest + patchwork::plot_layout(widths = S$forest_widths)
  if (!is.null(title)) out <- out + patchwork::plot_annotation(
    title = title, theme = ggplot2::theme(plot.title = ggplot2::element_text(
      face = "bold", size = bs, family = fam)))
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
