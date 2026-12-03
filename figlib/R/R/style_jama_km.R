# style_jama_km.R: JAMA cumulative-incidence / Kaplan-Meier panel with a number-at-risk table.
#
# Ported from ~/NeuroVERT/trinetx-cohort-template/analysis/helpers/figure_helpers.R (km_curve,
# km_risk_table) and analysis/producers/02_fig_km.R (curve over table, heights 5 : 1.3), 2026-12-03.
# Changes: estimates come from patient-level data with survival::survfit (Greenwood variance,
# log-log limits, the same estimator as figlib's Python kaplan_meier) instead of exported step
# curves; any number of groups; survival is drawn when cumulative_incidence = FALSE (the paper only
# drew 1 - S); sizes scale from the source's base_size 11 to the profile's.
# Kept: percent scale, 0.7 step lines with 12% bands, no legend but a "A vs B" title in the arm
# colours (ggtext when installed, else a bottom legend), x expansion shared by curve and table,
# risk table with bold arm names right-aligned left of time 0 and counts in thousands when any
# count reaches 10,000.

fl_km_jama <- function(data, time = "time", event = "event", group = "group", at = NULL, ci = TRUE,
                       risk_table = TRUE, cumulative_events = FALSE, show_p = FALSE,
                       ylab = "Survival probability", cumulative_incidence = FALSE,
                       journal = NULL, palette = NULL, xlab = "Time", title = NULL) {
  prof <- fl_journal(journal)
  S <- .FL_JAMA_SIZES; k <- .fl_jama_k(prof); bs <- prof$base_size; fam <- prof$font
  lev <- .fl_levels(data[[group]])
  d <- data.frame(t = as.numeric(data[[time]]), e = as.numeric(data[[event]]),
                  g = factor(as.character(data[[group]]), levels = lev))
  d <- d[stats::complete.cases(d), ]
  fit <- survival::survfit(survival::Surv(t, e) ~ g, data = d, conf.type = "log-log")
  st <- rep(sub("^g=", "", names(fit$strata)), fit$strata)
  cur <- data.frame(g = st, t = fit$time, s = fit$surv, lo = fit$lower, hi = fit$upper)
  cur <- rbind(data.frame(g = lev, t = 0, s = 1, lo = 1, hi = 1), cur)
  cur$lo[is.na(cur$lo)] <- cur$s[is.na(cur$lo)]; cur$hi[is.na(cur$hi)] <- cur$s[is.na(cur$hi)]
  if (cumulative_incidence) cur <- transform(cur, s = 1 - s, lo = 1 - hi, hi = 1 - lo)
  cur[c("s", "lo", "hi")] <- cur[c("s", "lo", "hi")] * 100
  if (identical(ylab, "Survival probability"))
    ylab <- if (cumulative_incidence) "Cumulative incidence (%)" else "Survival (%)"
  cur$g <- factor(cur$g, levels = lev)
  cur <- cur[order(cur$g, cur$t), ]
  cols <- .fl_jama_arm_cols(prof, lev, palette)
  tmax <- max(d$t)
  at <- at %||% { b <- pretty(c(0, tmax), 5); b[b <= tmax] }
  xlim <- c(0, max(at))
  cur <- cur[cur$t <= xlim[2], ]
  x_expand <- ggplot2::expansion(mult = c(0.05, 0.08))      # RISK_X_EXPAND
  ymax <- if (cumulative_incidence) max(c(cur$s, if (ci) cur$hi), na.rm = TRUE) * 1.15 else 100

  has_md <- requireNamespace("ggtext", quietly = TRUE)
  auto_title <- is.null(title)
  if (auto_title) {
    title <- if (has_md) paste(sprintf("<span style='color:%s'>**%s**</span>", cols, lev), collapse = " vs ")
             else paste(lev, collapse = " vs ")
  }
  p <- ggplot2::ggplot(cur, ggplot2::aes(.data$t, .data$s, colour = .data$g))
  if (ci) {
    # the source's ribbon ran through exported daily points; at event times it must be stepped
    band <- do.call(rbind, lapply(split(cur, cur$g), function(x) data.frame(
      g = x$g[1], t = .fl_step(x$t, x$lo)$t, lo = .fl_step(x$t, x$lo)$y, hi = .fl_step(x$t, x$hi)$y)))
    band$g <- factor(band$g, levels = lev)
    p <- p + ggplot2::geom_ribbon(data = band, ggplot2::aes(x = .data$t, ymin = .data$lo,
                                                            ymax = .data$hi, fill = .data$g),
                                  inherit.aes = FALSE, alpha = S$km_band_alpha, colour = NA)
  }
  p <- p + ggplot2::geom_step(linewidth = S$km_lw, direction = "hv") +
    ggplot2::scale_colour_manual(values = cols, name = NULL, aesthetics = c("colour", "fill")) +
    ggplot2::scale_x_continuous(limits = xlim, breaks = at, expand = x_expand) +
    ggplot2::scale_y_continuous(limits = c(0, max(ymax, 0.1)), expand = ggplot2::expansion(c(0.01, 0))) +
    ggplot2::labs(x = xlab, y = ylab, title = title) +
    ggplot2::theme_classic(base_size = bs, base_family = fam) +
    ggplot2::theme(axis.line = ggplot2::element_line(linewidth = S$km_axis_lw, colour = "black"),
                   axis.ticks = ggplot2::element_line(colour = "black"),
                   axis.text = ggplot2::element_text(size = bs, colour = "black"),
                   axis.title.x = ggplot2::element_text(size = bs, margin = ggplot2::margin(t = 6 * k)),
                   axis.title.y = ggplot2::element_text(size = bs, margin = ggplot2::margin(r = 4 * k)),
                   legend.position = if (auto_title && has_md) "none" else "bottom",
                   plot.margin = ggplot2::margin(6 * k, 16 * k, 2 * k, 6 * k))
  ttl <- if (auto_title && has_md)
    ggtext::element_markdown(hjust = 0.5, size = bs, family = fam, margin = ggplot2::margin(b = 4 * k))
  else ggplot2::element_text(hjust = if (auto_title) 0.5 else 0, size = bs, face = "bold",
                             margin = ggplot2::margin(b = 4 * k))
  p <- p + ggplot2::theme(plot.title = ttl)
  if (show_p && length(lev) > 1) {
    sd <- survival::survdiff(survival::Surv(t, e) ~ g, data = d)
    pv <- stats::pchisq(sd$chisq, df = length(lev) - 1, lower.tail = FALSE)
    p <- p + ggplot2::annotate("text", x = xlim[1] + 0.03 * diff(xlim),
                               y = if (cumulative_incidence) ymax * 0.95 else 8,
                               label = paste("Log-rank", fmt_p(pv, prof)), hjust = 0,
                               size = .fl_txt(prof), family = fam)
  }
  if (!risk_table) return(p)

  sm <- summary(fit, times = at, extend = TRUE)
  rc <- data.frame(arm = sub("^g=", "", as.character(sm$strata)), time = sm$time, n = sm$n.risk,
                   ev = sm$n.event)
  rc$y <- -match(rc$arm, lev)
  big <- max(rc$n, na.rm = TRUE) >= 10000
  rc$lab <- if (big) formatC(floor(rc$n / 100) / 10, format = "f", digits = 1)
            else format(rc$n, big.mark = ",", trim = TRUE)
  if (cumulative_events) {
    rc$cum <- stats::ave(rc$ev, rc$arm, FUN = cumsum)
    rc$lab <- sprintf("%s (%s)", rc$lab, rc$cum)
  }
  off <- diff(range(at)) * S$km_label_gap_frac
  labs_df <- data.frame(x = min(at) - off, y = -seq_along(lev), arm = lev)
  rt_title <- paste0(if (big) "No. at risk (thousands)" else "No. at risk",
                     if (cumulative_events) " (cumulative events)" else "")
  p_r <- ggplot2::ggplot(rc, ggplot2::aes(.data$time, .data$y)) +
    ggplot2::geom_text(ggplot2::aes(label = .data$lab), size = .fl_txt(prof), hjust = 0.5, family = fam) +
    ggplot2::geom_text(data = labs_df, ggplot2::aes(.data$x, .data$y, label = .data$arm),
                       inherit.aes = FALSE, hjust = 1, fontface = "bold", size = .fl_txt(prof),
                       family = fam) +
    ggplot2::scale_x_continuous(breaks = at, expand = x_expand) +
    ggplot2::scale_y_continuous(limits = c(-length(lev) - 0.7, -0.3), expand = c(0, 0)) +
    ggplot2::coord_cartesian(xlim = range(at), clip = "off") +
    ggplot2::labs(title = rt_title) +
    ggplot2::theme_classic(base_size = bs, base_family = fam) +
    ggplot2::theme(plot.title.position = "plot",
                   plot.title = ggplot2::element_text(face = "bold", hjust = 0, size = bs,
                                                      margin = ggplot2::margin(b = 2)),
                   axis.text = ggplot2::element_blank(), axis.title = ggplot2::element_blank(),
                   axis.ticks = ggplot2::element_blank(), axis.line = ggplot2::element_blank(),
                   panel.grid = ggplot2::element_blank(),
                   plot.margin = ggplot2::margin(2, 10 * k, 2, S$km_left_margin_pt * k))
  h <- S$km_heights
  patchwork::wrap_plots(p, p_r, ncol = 1,
                        heights = c(h[1], h[2] * (length(lev) + 0.7) / 2.7))
}
