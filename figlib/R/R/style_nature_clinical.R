# style_nature_clinical.R: Nature Medicine clinical panels (km, forest, love, consort, violin).
#
# Ported 2026-12-03 from ~/NeuroVERT/gbm-testosterone/analysis/figures/:
#   km      helpers/km_panel.R (km_panel_draw, km_risk_strip) and the ggsurvplot call of
#           fig2/e_survival/05_main_composite.R
#   forest  helpers/forest_panel.R (forest_panel) and 05_main_composite.R (p_forest)
#   love    fig1/05_efigures.R (love_panel)
#   consort fig1/08_efig1_consort.R (box registry, roundrectGrob boxes, arrows)
#   violin  helpers/fig2_style.R (fig2_raincloud_layers, theme_fig2_nm) as used by
#           fig2/b_in_gbm_raincloud/01_main.R (build_panel)
# Changed: survminer::ggsurvplot is replaced by the same drawing in plain ggplot2 (survival::survfit
# estimates and Greenwood/log CI unchanged; no censor marks, as in the source); cohort, gene and drug
# names, hard-coded cohort orders and the paper's numbers are gone; row order, levels and limits come
# from the data; text is 7 pt with 6 pt ticks.

.fl_register_source("nature", "km", "~/NeuroVERT/gbm-testosterone/analysis/figures/helpers/km_panel.R (km_panel_draw, km_risk_strip)")
.fl_register_source("nature", "forest", "~/NeuroVERT/gbm-testosterone/analysis/figures/helpers/forest_panel.R (forest_panel)")
.fl_register_source("nature", "love", "~/NeuroVERT/gbm-testosterone/analysis/figures/fig1/05_efigures.R (love_panel)")
.fl_register_source("nature", "consort", "~/NeuroVERT/gbm-testosterone/analysis/figures/fig1/08_efig1_consort.R (box registry + arrows)")
.fl_register_source("nature", "violin", "~/NeuroVERT/gbm-testosterone/analysis/figures/helpers/fig2_style.R (fig2_raincloud_layers, theme_fig2_nm)")

# ---- Kaplan-Meier ------------------------------------------------------------------------------
#' Nature Medicine KM: no censor marks, CI band at alpha 0.12, curves from the white-to-magenta ramp
#' (positions 20..90, light = first level), legend on top, and the "Number at risk" strip keyed by a
#' short line in each curve's colour (rows: last level on top). show_p is ignored (P goes in the legend
#' or caption in Nature). Returns a patchwork (curve over strip) when risk_table = TRUE.
fl_km_nature <- function(data, time = "time", event = "event", group = "group", at = NULL, ci = TRUE,
                         risk_table = TRUE, cumulative_events = FALSE, show_p = FALSE,
                         ylab = "Survival probability", cumulative_incidence = FALSE,
                         journal = NULL, palette = NULL, xlab = "Time", title = NULL,
                         legend_title = NULL) {
  lev <- .fl_levels(data[[group]])
  d <- data.frame(t = as.numeric(data[[time]]), e = as.numeric(data[[event]]),
                  g = factor(as.character(data[[group]]), levels = lev))
  d <- d[stats::complete.cases(d), ]
  fit <- survival::survfit(survival::Surv(t, e) ~ g, data = d)
  st <- rep(sub("^g=", "", names(fit$strata)), fit$strata)
  cur <- data.frame(g = st, t = fit$time, s = fit$surv, lo = fit$lower, hi = fit$upper)
  cur <- rbind(data.frame(g = lev, t = 0, s = 1, lo = 1, hi = 1), cur)
  cur$lo[is.na(cur$lo)] <- cur$s[is.na(cur$lo)]; cur$hi[is.na(cur$hi)] <- cur$s[is.na(cur$hi)]
  if (cumulative_incidence) {
    cur <- transform(cur, s = 1 - s, lo = 1 - hi, hi = 1 - lo)
    if (identical(ylab, "Survival probability")) ylab <- "Cumulative incidence"
  }
  cur <- cur[order(cur$g, cur$t), ]
  steps <- do.call(rbind, lapply(split(cur, cur$g), function(x) {
    data.frame(g = x$g[1], t = .fl_step(x$t, x$s)$t, s = .fl_step(x$t, x$s)$y,
               lo = .fl_step(x$t, x$lo)$y, hi = .fl_step(x$t, x$hi)$y)
  }))
  steps$g <- factor(steps$g, levels = lev)
  pal <- .nat_cols(lev, palette, .nat_km_palette(length(lev)))
  tmax <- max(d$t)
  at <- at %||% { b <- pretty(c(0, tmax), 5); b[b <= tmax] }
  xlim <- c(0, max(at))
  steps <- steps[steps$t <= xlim[2], ]

  p <- ggplot2::ggplot(steps, ggplot2::aes(.data$t, .data$s, colour = .data$g, fill = .data$g))
  if (ci) p <- p + ggplot2::geom_ribbon(ggplot2::aes(ymin = .data$lo, ymax = .data$hi),
                                        alpha = .NAT_KM_ALPHA, colour = NA)
  p <- p + ggplot2::geom_path(linewidth = 1) +
    ggplot2::scale_colour_manual(values = pal, aesthetics = c("colour", "fill"),
                                 name = legend_title) +
    ggplot2::scale_x_continuous(breaks = at) +
    ggplot2::scale_y_continuous(breaks = seq(0, 1, 0.25)) +
    ggplot2::coord_cartesian(xlim = xlim, ylim = c(0, 1)) +
    ggplot2::labs(x = xlab, y = ylab, title = title) +
    .nat_theme(legend = "top")
  if (!risk_table) return(p)

  sm <- summary(fit, times = at, extend = TRUE)
  rk <- data.frame(strata = sub("^g=", "", as.character(sm$strata)), time = sm$time, n = sm$n.risk,
                   ev = sm$n.event)
  rk$lab <- format(rk$n, big.mark = ",", trim = TRUE)
  if (cumulative_events) rk$lab <- sprintf("%s (%s)", rk$lab, stats::ave(rk$ev, rk$strata, FUN = cumsum))
  lv <- rev(lev)
  rk$strata <- factor(rk$strata, levels = lv)
  key <- data.frame(strata = factor(lv, levels = lv))
  w <- diff(xlim)
  strip <- ggplot2::ggplot(rk, ggplot2::aes(.data$time, .data$strata)) +
    ggplot2::geom_text(ggplot2::aes(label = .data$lab), size = .nat_txt(), family = .NAT_FONT,
                       colour = .NAT_GREY_DARK) +
    ggplot2::geom_segment(data = key, ggplot2::aes(x = xlim[1] - w * 10.5 / 60, xend = xlim[1] - w * 6.5 / 60,
                                                   y = .data$strata, yend = .data$strata,
                                                   colour = .data$strata),
                          linewidth = 1.1, show.legend = FALSE) +
    ggplot2::geom_text(data = key, ggplot2::aes(x = xlim[1] - w * 11.5 / 60, y = .data$strata,
                                                label = .data$strata),
                       hjust = 1, size = .nat_txt(), family = .NAT_FONT, colour = .NAT_GREY_DARK) +
    ggplot2::scale_colour_manual(values = pal) +
    ggplot2::scale_x_continuous(breaks = at) +
    ggplot2::coord_cartesian(xlim = xlim, clip = "off") +
    ggplot2::labs(x = NULL, y = NULL,
                  title = if (cumulative_events) "Number at risk (cumulative events)" else "Number at risk") +
    .nat_theme() +
    ggplot2::theme(axis.line = ggplot2::element_blank(), axis.ticks = ggplot2::element_blank(),
                   axis.text = ggplot2::element_blank(),
                   plot.title = ggplot2::element_text(size = .NAT_BASE, face = "plain",
                                                      colour = .NAT_GREY_MID, hjust = 0,
                                                      margin = ggplot2::margin(b = 1)),
                   plot.title.position = "plot",
                   plot.margin = ggplot2::margin(0, 4, 2, 4))
  patchwork::wrap_plots(p, strip, ncol = 1, heights = c(4, 0.4 * length(lev) + 0.35))
}

# ---- forest ------------------------------------------------------------------------------------
#' Nature Medicine forest: one colour, circles (size 2.6) with 0.22-high caps, summary rows as a larger
#' diamond (shape 23, size 4.2), dashed grey-50 reference line, log axis with breaks 0.5..2 widened to
#' the data, no text columns, no "Favours" labels. favours, text_cols and n are ignored by this design;
#' `group` only marks summary rows (rows with an empty group), or pass `summary` (a logical column).
fl_forest_nature <- function(data, label = "label", estimate = "estimate", lower = "lower",
                             upper = "upper", n = NULL, group = NULL, ref = 1, log = TRUE,
                             favours = c("Favours A", "Favours B"), text_cols = TRUE,
                             journal = NULL, palette = NULL,
                             xlab = if (log) "Hazard ratio (95% CI)" else "Difference (95% CI)",
                             ylab = NULL, title = NULL, summary = NULL) {
  d <- data[is.finite(as.numeric(data[[estimate]])), , drop = FALSE]
  lab <- as.character(d[[label]])
  is_sum <- if (!is.null(summary)) as.logical(d[[summary]]) else {
    s <- grepl("^(overall|pooled|meta|all)\\b", lab, ignore.case = TRUE)
    if (!is.null(group)) s <- s | is.na(d[[group]]) | !nzchar(trimws(as.character(d[[group]])))
    s
  }
  fdf <- data.frame(row = factor(make.unique(lab), levels = rev(make.unique(lab))),
                    est = as.numeric(d[[estimate]]), lo = as.numeric(d[[lower]]),
                    hi = as.numeric(d[[upper]]), is_meta = is_sum)
  col <- if (is.null(palette)) .NAT_MAGENTA[4] else unname(unlist(palette))[1]
  p <- ggplot2::ggplot(fdf, ggplot2::aes(.data$est, .data$row)) +
    ggplot2::geom_vline(xintercept = ref, linetype = 2, colour = "grey50", linewidth = 0.4) +
    ggplot2::geom_errorbar(ggplot2::aes(xmin = .data$lo, xmax = .data$hi), width = 0.22,
                           orientation = "y", colour = col, linewidth = 0.6) +
    ggplot2::geom_point(ggplot2::aes(shape = .data$is_meta, size = .data$is_meta), colour = col, fill = col) +
    ggplot2::scale_shape_manual(values = c(`FALSE` = 19, `TRUE` = 23), guide = "none") +
    ggplot2::scale_size_manual(values = c(`FALSE` = 2.6, `TRUE` = 4.2), guide = "none") +
    ggplot2::scale_y_discrete(labels = function(x) sub("\\.[0-9]+$", "", x))
  if (log) {
    x_lo <- min(0.5, min(fdf$lo, na.rm = TRUE)); x_hi <- max(2.0, max(fdf$hi, na.rm = TRUE))
    br <- c(0.25, 0.5, 0.75, 1, 1.25, 1.5, 2, 3, 4)
    p <- p + ggplot2::scale_x_log10(breaks = br[br >= x_lo & br <= x_hi], limits = c(x_lo, x_hi))
  }
  p + ggplot2::labs(x = xlab, y = ylab, title = title) + .nat_theme() +
    ggplot2::theme(axis.text.y = ggplot2::element_text(size = .NAT_BASE, colour = "black"))
}

# ---- love plot ---------------------------------------------------------------------------------
#' Love plot of 05_efigures.R: rows sorted by the before-matching SMD, grey-80 segment after -> before,
#' open grey circles (before), filled slate circles (after), dashed amber threshold, x from 0.
#' `palette` = c(before, after).
fl_love_nature <- function(data, covariate = "covariate", smd_before = "smd_before",
                           smd_after = "smd_after", threshold = 0.1, journal = NULL, palette = NULL,
                           xlab = "Absolute standardized mean difference", ylab = NULL, title = NULL,
                           labels = c("Before matching", "After matching")) {
  df <- data.frame(char = as.character(data[[covariate]]), before = abs(as.numeric(data[[smd_before]])),
                   after = abs(as.numeric(data[[smd_after]])))
  df <- df[!is.na(df$before), ]
  df <- df[order(df$before), ]
  df$char <- factor(df$char, levels = df$char)
  cols <- if (is.null(palette)) c("grey45", .NAT_SLATE) else unname(unlist(palette))[1:2]
  long <- rbind(data.frame(char = df$char, x = df$before, when = labels[1]),
                data.frame(char = df$char, x = df$after, when = labels[2]))
  long$when <- factor(long$when, levels = labels)
  ggplot2::ggplot(df) +
    ggplot2::geom_vline(xintercept = threshold, linetype = "22", colour = .NAT_REF_AMBER, linewidth = 0.4) +
    ggplot2::geom_segment(ggplot2::aes(y = .data$char, yend = .data$char, x = .data$after, xend = .data$before),
                          colour = "grey80", linewidth = 0.3) +
    ggplot2::geom_point(data = long, ggplot2::aes(x = .data$x, y = .data$char, shape = .data$when,
                                                  colour = .data$when, fill = .data$when), size = 1.6) +
    ggplot2::scale_shape_manual(values = stats::setNames(c(21, 19), labels), name = NULL) +
    ggplot2::scale_colour_manual(values = stats::setNames(cols, labels), name = NULL) +
    ggplot2::scale_fill_manual(values = stats::setNames(c("white", cols[2]), labels), name = NULL) +
    ggplot2::scale_x_continuous(limits = c(0, max(0.45, max(df$before, na.rm = TRUE) * 1.05))) +
    ggplot2::labs(x = xlab, y = ylab, title = title) +
    .nat_theme(legend = "inside") +
    ggplot2::theme(legend.position.inside = c(0.98, 0.02), legend.justification = c(1, 0),
                   legend.direction = "vertical")
}

# ---- CONSORT -----------------------------------------------------------------------------------
#' CONSORT flow of 08_efig1_consort.R on a 0-100 canvas: rounded boxes (roundrectGrob, r = 2.5 mm) with
#' a pale fill and 0.8 grey border, bold title and bold "n = " lines, side-arm exclusion boxes right of
#' the spine, closed arrowheads, the final cohort outlined at 1.4 in the accent colour (palette[1]).
fl_consort_nature <- function(steps, journal = NULL, palette = NULL, xlab = NULL, ylab = NULL,
                              title = NULL, excluded_label = "Excluded") {
  if (is.data.frame(steps)) steps <- fl_consort_steps(steps)
  accent <- if (is.null(palette)) .NAT_SLATE else unname(unlist(palette))[1]
  k <- length(steps)
  gap <- 100 / max(k, 1)
  ys <- 100 - gap * (seq_len(k) - 0.5)
  bh <- min(16, gap * 0.55)
  line_sp <- 4.2
  boxes <- list(); txt <- list(); arr <- list()
  add_box <- function(cx, cy, w, h, lines, border, lwd) {
    boxes[[length(boxes) + 1]] <<- data.frame(xmin = cx - w / 2, xmax = cx + w / 2, ymin = cy - h / 2,
                                              ymax = cy + h / 2, border = border, lwd = lwd)
    y0 <- cy + (length(lines) - 1) * line_sp / 2
    txt[[length(txt) + 1]] <<- do.call(rbind, lapply(seq_along(lines), function(i)
      data.frame(x = cx, y = y0 - (i - 1) * line_sp, label = lines[[i]][[1]], face = lines[[i]][[2]],
                 size = lines[[i]][[3]] / ggplot2::.pt)))
  }
  seg <- function(x, y, xe, ye) arr[[length(arr) + 1]] <<- data.frame(x = x, y = y, xe = xe, ye = ye)
  for (i in seq_len(k)) {
    st <- steps[[i]]; last <- i == k
    add_box(33, ys[i], 56, bh,
            list(list(as.character(st$label), "bold", .NAT_BASE),
                 list(sprintf("n = %s", format(st$n, big.mark = ",")), "bold", .NAT_BASE)),
            if (last) accent else .NAT_BOX_BORDER, if (last) 1.4 else 0.8)
    if (!last) {
      seg(33, ys[i] - bh / 2, 33, ys[i + 1] + bh / 2)
      ex <- st$excluded
      if (length(ex)) {
        ey <- (ys[i] + ys[i + 1]) / 2
        el <- c(list(list(excluded_label, "bold", .NAT_TICK)),
                lapply(ex, function(e) list(sprintf("%s (n = %s)", e$reason, format(e$n, big.mark = ",")),
                                            "plain", .NAT_TICK)))
        seg(33, ey, 66, ey)
        add_box(83, ey, 34, 3.6 + 3.9 * length(el), el, .NAT_BOX_BORDER, 0.8)
      }
    }
  }
  rects <- do.call(rbind, boxes); txt <- do.call(rbind, txt); arr <- do.call(rbind, arr)
  box_grobs <- lapply(seq_len(nrow(rects)), function(i) {
    r <- rects[i, ]
    ggplot2::annotation_custom(
      grid::roundrectGrob(r = grid::unit(2.5, "mm"),
                          gp = grid::gpar(fill = .NAT_GREY[1], col = r$border, lwd = r$lwd)),
      xmin = r$xmin, xmax = r$xmax, ymin = r$ymin, ymax = r$ymax)
  })
  ah <- grid::arrow(length = grid::unit(0.14, "cm"), type = "closed")
  p <- Reduce("+", box_grobs, ggplot2::ggplot() +
                ggplot2::geom_segment(data = arr, ggplot2::aes(x = .data$x, y = .data$y, xend = .data$xe,
                                                               yend = .data$ye),
                                      colour = .NAT_ARROW, linewidth = 0.5, arrow = ah,
                                      lineend = "round", linejoin = "mitre")) +
    ggplot2::geom_text(data = txt, ggplot2::aes(x = .data$x, y = .data$y, label = .data$label,
                                                fontface = .data$face, size = .data$size),
                       family = .NAT_FONT, colour = "black") +
    ggplot2::scale_size_identity() +
    ggplot2::coord_cartesian(xlim = c(0, 100), ylim = c(0, 100), expand = FALSE, clip = "off") +
    ggplot2::labs(title = title) +
    ggplot2::theme_void(base_family = .NAT_FONT) +
    ggplot2::theme(plot.title = ggplot2::element_text(size = .NAT_TITLE, face = "bold", hjust = 0),
                   plot.tag = ggplot2::element_text(size = .NAT_TAG, face = "bold", family = .NAT_FONT),
                   plot.margin = ggplot2::margin(4, 4, 4, 4))
  p
}

# ---- raincloud (violin) ------------------------------------------------------------------------
#' Raincloud of fig2_style.R: width-scaled trimmed violin (alpha 0.45, grey-25 outline 0.3), slim white
#' box (width 0.10, no outliers), grey-40 jitter (alpha 0.35, size 0.35), theme_fig2_nm grey-92 grid,
#' 45-degree group labels, centred bold title. paired_id draws thin grey lines between an id's points
#' (not in the source).
fl_violin_nature <- function(data, x = "group", y = "y", points = TRUE, box = TRUE, paired_id = NULL,
                             journal = NULL, palette = NULL, xlab = NULL, ylab = NULL, title = NULL) {
  d <- data.frame(g = .fl_factor(data[[x]]), v = as.numeric(data[[y]]))
  if (!is.null(paired_id)) d$id <- data[[paired_id]]
  d <- d[!is.na(d$v) & !is.na(d$g), ]
  cols <- .nat_cols(levels(d$g), palette, .NAT_FAMILY_CORE)
  set.seed(42)
  d$xj <- as.numeric(d$g) + stats::runif(nrow(d), -0.10, 0.10)
  p <- ggplot2::ggplot(d, ggplot2::aes(.data$g, .data$v, fill = .data$g)) +
    ggplot2::geom_violin(width = 0.9, trim = TRUE, scale = "width", alpha = 0.45, linewidth = 0.3,
                         colour = "grey25")
  if (box) p <- p + ggplot2::geom_boxplot(width = 0.10, outlier.shape = NA, fill = "white",
                                          colour = "black", linewidth = 0.3)
  if (!is.null(paired_id))
    p <- p + ggplot2::geom_line(ggplot2::aes(x = .data$xj, group = .data$id), colour = "grey75",
                                linewidth = 0.15, alpha = 0.5)
  if (points) p <- p + ggplot2::geom_point(ggplot2::aes(x = .data$xj), alpha = 0.35, size = 0.35,
                                           colour = "grey40", stroke = 0)
  p + ggplot2::scale_fill_manual(values = cols, guide = "none") +
    ggplot2::labs(x = xlab, y = ylab, title = title) +
    .nat_theme(grid = "both", legend = "none") +
    ggplot2::theme(axis.line = ggplot2::element_line(colour = "black", linewidth = 0.3),
                   axis.ticks = ggplot2::element_line(colour = "black", linewidth = 0.3),
                   axis.text.x = ggplot2::element_text(angle = 45, hjust = 1, vjust = 1),
                   plot.title = ggplot2::element_text(face = "bold", hjust = 0.5, size = .NAT_TITLE + 0.5),
                   plot.title.position = "panel",
                   plot.margin = ggplot2::margin(t = 1, r = 1.5, b = 1.5, l = 1, unit = "mm"))
}
