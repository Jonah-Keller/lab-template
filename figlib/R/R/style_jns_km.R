# style_jns_km.R: JNS Kaplan-Meier panel with a strata-coloured numbers-at-risk table.
#
# Ported from ~/NeuroVERT/MMD/code/plots/plot_km.R (plot_km), 2026-12-03. The source calls
# survminer::ggsurvplot(conf.int = FALSE, censor = FALSE, risk.table.col = "strata",
# legend = "bottom", tables.theme = theme_cleantable()) with a percent y axis from a data-driven
# floor and the table title removed, then stacks plot and table 3:1.
# Changes: drawn with ggplot2 + patchwork from survival::survfit (no survminer dependency); `ci` is
# accepted and ignored (the source draws no band); the legend has no title; show_p adds the
# log-rank p in the JNS format (the source shows none).

fl_km_jns <- function(data, time = "time", event = "event", group = "group", at = NULL, ci = TRUE,
                      risk_table = TRUE, cumulative_events = FALSE, show_p = FALSE,
                      ylab = "Survival probability", cumulative_incidence = FALSE,
                      journal = NULL, palette = NULL, xlab = "Time", title = NULL) {
  prof <- fl_journal(journal)
  if (cumulative_incidence && identical(ylab, "Survival probability")) ylab <- "Cumulative incidence"
  d <- data.frame(t = as.numeric(data[[time]]), e = as.numeric(data[[event]]),
                  g = .fl_factor(data[[group]]))
  lv <- levels(d$g)
  cols <- stats::setNames(.jns_cols(length(lv), palette), lv)
  tmax <- max(d$t, na.rm = TRUE)
  at <- at %||% { b <- pretty(c(0, tmax), n = 7); b[b >= 0 & b <= tmax * 1.02] }
  xmax <- if (max(at) >= tmax * 0.9) max(at) else tmax
  fits <- lapply(lv, function(l) survival::survfit(survival::Surv(t, e) ~ 1, data = d[d$g == l, ]))
  names(fits) <- lv
  curves <- do.call(rbind, lapply(lv, function(l) {
    f <- fits[[l]]
    k <- f$time <= xmax
    s <- c(1, f$surv[k], utils::tail(c(1, f$surv[k]), 1))
    data.frame(t = c(0, f$time[k], xmax), s = s, g = l)
  }))
  curves$g <- factor(curves$g, levels = lv)
  if (cumulative_incidence) curves$s <- 1 - curves$s
  ylim <- if (cumulative_incidence) c(0, min(1, ceiling(max(curves$s) * 20) / 20 + 0.05))
          else c(max(0, floor(min(curves$s) * 20) / 20 - 0.05), 1)
  p <- ggplot2::ggplot(curves, ggplot2::aes(.data$t, .data$s, colour = .data$g)) +
    ggplot2::geom_step(linewidth = .jns_lw("km")) +
    ggplot2::scale_colour_manual(values = cols, name = NULL) +
    ggplot2::scale_x_continuous(breaks = at, expand = c(0, 0)) +
    ggplot2::scale_y_continuous(labels = function(v) sprintf("%.1f%%", 100 * v), expand = c(0, 0)) +
    ggplot2::coord_cartesian(xlim = c(0, xmax), ylim = ylim) +
    ggplot2::guides(colour = ggplot2::guide_legend(override.aes = list(linewidth = .jns_lw("km") * 1.3)))
  if (isTRUE(show_p) && length(lv) > 1) {
    sd <- survival::survdiff(survival::Surv(t, e) ~ g, data = d)
    pv <- stats::pchisq(sd$chisq, length(sd$n) - 1, lower.tail = FALSE)
    p <- p + ggplot2::annotate("text", x = xmax, y = if (cumulative_incidence) ylim[1] else ylim[2],
                               label = fmt_p(pv, prof$key), hjust = 1,
                               vjust = if (cumulative_incidence) -0.5 else 1.5,
                               size = .jns_txt(prof, "annot"), family = prof$font)
  }
  p <- .jns_finish(p, prof, xlab, ylab, title, grid = "both")
  if (!isTRUE(risk_table)) return(p)
  tab <- do.call(rbind, lapply(lv, function(l) {
    s <- summary(fits[[l]], times = at, extend = TRUE)
    lab <- if (cumulative_events) sprintf("%d (%d)", s$n.risk, cumsum(s$n.event)) else s$n.risk
    data.frame(t = at, g = l, lab = as.character(lab))
  }))
  tab$g <- factor(tab$g, levels = rev(lv))
  tt <- ggplot2::ggplot(tab, ggplot2::aes(.data$t, .data$g, label = .data$lab, colour = .data$g)) +
    ggplot2::geom_text(size = .jns_txt(prof, "annot"), family = prof$font) +
    ggplot2::geom_text(data = data.frame(g = factor(lv, levels = rev(lv))),
                       ggplot2::aes(x = -Inf, y = .data$g, label = paste0(.data$g, "  "),
                                    colour = .data$g),
                       hjust = 1, size = .jns_txt(prof, "annot"), family = prof$font,
                       inherit.aes = FALSE) +
    ggplot2::scale_colour_manual(values = cols, guide = "none") +
    ggplot2::scale_x_continuous(breaks = at, expand = c(0, 0)) +
    ggplot2::coord_cartesian(xlim = c(0, xmax), clip = "off") +
    ggplot2::theme_void(base_family = prof$font) +
    ggplot2::theme(plot.margin = ggplot2::margin(2, prof$base_size / 2, 2, prof$base_size / 2))
  patchwork::wrap_plots(p, tt, ncol = 1, heights = c(3, 1))
}
