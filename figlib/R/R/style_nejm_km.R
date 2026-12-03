# style_nejm_km.R: NEJM Kaplan-Meier with the kit's numbers-at-risk table.
#
# Ported from ~/KundishoraLab/figure-templates/nejm_plots/km.py (kaplan_meier: Greenwood variance,
# log-log limits; plot_km; add_at_risk_table; add_km_pvalue; format_p) and panels.py (km_panel), with
# the layout of ~/KundishoraLab/brain-avm/genotype-phenotype/analysis/geno_pheno/composers/fig1_nejm.py
# (_arms: 5 pt censor ticks, CI band alpha 0.2; panel_d/panel_f: the key stacked top right on a white
# ground, dashed 50% guide and median drop lines), 2026-12-03.
# Changed: drawn with ggplot2 + patchwork; the estimator is survival::survfit(conf.type = "log-log"),
# which is the kit's estimator; the table is a second patchwork row instead of point offsets.

.nejm_register("km", paste("~/KundishoraLab/figure-templates/nejm_plots/km.py (plot_km, add_at_risk_table,",
                           "add_km_pvalue) + panels.py (km_panel) + brain-avm/genotype-phenotype",
                           "geno_pheno/composers/fig1_nejm.py (_arms, panel_d, panel_f)"))

.nejm_steps <- function(t, y) {
  n <- length(t)
  if (n == 1) return(data.frame(x = t, y = y))
  data.frame(x = c(t[1], rep(t[-1], each = 2)), y = c(rep(y[-n], each = 2), y[n]))
}

# One KMFit per arm, as km.kaplan_meier returns it (steps at event times, extended to the last time).
.nejm_km_fit <- function(time, event) {
  sf <- survival::survfit(survival::Surv(time, event) ~ 1, conf.type = "log-log")
  ev <- sf$n.event > 0
  t <- c(0, sf$time[ev]); s <- c(1, sf$surv[ev])
  lo <- c(1, sf$lower[ev]); hi <- c(1, sf$upper[ev])
  lo[is.na(lo)] <- s[is.na(lo)]; hi[is.na(hi)] <- s[is.na(hi)]
  if (max(time) > max(t)) { t <- c(t, max(time)); s <- c(s, s[length(s)]); lo <- c(lo, lo[length(lo)]); hi <- c(hi, hi[length(hi)]) }
  ct <- sort(time[event == 0])
  idx <- findInterval(ct, t)
  list(t = t, s = s, lo = lo, hi = hi, censor_t = ct, censor_s = s[pmax(idx, 1)], time = time, event = event)
}

.nejm_km_median <- function(f) {
  i <- which(f$s <= 0.5 + 1e-12)
  if (!length(i)) return(NA_real_)
  i <- i[1]
  if (abs(f$s[i] - 0.5) < 1e-12) {
    j <- which(f$s[(i + 1):length(f$s)] < 0.5 - 1e-12)
    if (length(j) && i < length(f$s)) return((f$t[i] + f$t[i + j[1]]) / 2)
  }
  f$t[i]
}

fl_km_nejm <- function(data, time = "time", event = "event", group = "group", at = NULL, ci = TRUE,
                       risk_table = TRUE, cumulative_events = FALSE, show_p = FALSE,
                       ylab = "Survival probability", cumulative_incidence = FALSE,
                       journal = NULL, palette = NULL, xlab = "Time", title = NULL,
                       medians = FALSE, key = "auto") {
  # NEJM KM (kit km_panel): curves in percent with censor ticks, numbers at risk under the axis
  # ("No. at Risk", one row per arm), the key stacked top right on a white ground. The shared default
  # ylab becomes "Percentage of Patients" / "Cumulative Incidence (%)". NEJM-only: medians = TRUE adds
  # the papers' 50% guide and median drop lines; key = "auto", a corner c(x, y) or NULL.
  prof <- fl_journal(journal)
  S <- .NEJM_SIZE
  grp <- if (is.null(group)) rep("All", nrow(data)) else as.character(data[[group]])
  lv <- if (is.null(group)) "All" else .fl_levels(data[[group]])
  cols <- .nejm_cols(palette, lv, .NEJM_KM_ORDER)
  tm <- as.numeric(data[[time]]); ev <- as.integer(data[[event]])
  fits <- lapply(lv, function(g) .nejm_km_fit(tm[grp == g], ev[grp == g]))
  names(fits) <- lv
  ticks <- if (!is.null(at)) as.numeric(at) else {
    b <- .nejm_nice(0, max(tm)); if (max(b) < 0.98 * max(tm)) b <- c(b, max(b) + diff(b)[1]); b }
  xmax <- max(ticks)
  tf <- function(v) if (cumulative_incidence) (1 - v) * 100 else v * 100
  if (identical(ylab, "Survival probability"))
    ylab <- if (cumulative_incidence) "Cumulative Incidence (%)" else "Percentage of Patients"

  curve <- band <- cens <- NULL
  for (g in lv) {
    f <- fits[[g]]
    k <- f$t <= xmax
    tt <- c(f$t[k], if (max(f$t) > xmax) xmax)
    pick <- function(v) c(v[k], if (max(f$t) > xmax) v[sum(k)])
    st <- .nejm_steps(tt, tf(pick(f$s)))
    curve <- rbind(curve, data.frame(st, arm = g))
    lo <- .nejm_steps(tt, tf(pick(f$lo))); hi <- .nejm_steps(tt, tf(pick(f$hi)))
    band <- rbind(band, data.frame(x = lo$x, ymin = pmin(lo$y, hi$y), ymax = pmax(lo$y, hi$y), arm = g))
    m <- f$censor_t <= xmax
    if (any(m)) cens <- rbind(cens, data.frame(x = f$censor_t[m], y = tf(f$censor_s[m]), arm = g))
  }
  for (d in c("curve", "band", "cens")) if (!is.null(get(d))) {
    z <- get(d); z$arm <- factor(z$arm, levels = lv); assign(d, z)
  }
  p <- ggplot2::ggplot(curve, ggplot2::aes(.data$x, .data$y, colour = .data$arm))
  if (isTRUE(ci))
    p <- p + ggplot2::geom_ribbon(data = band, ggplot2::aes(x = .data$x, ymin = .data$ymin, ymax = .data$ymax,
                                                            fill = .data$arm), inherit.aes = FALSE,
                                  alpha = 0.2, colour = NA, show.legend = FALSE)
  if (isTRUE(medians) && !cumulative_incidence) {
    meds <- vapply(fits, .nejm_km_median, numeric(1))
    meds <- meds[is.finite(meds)]
    if (length(meds)) {
      p <- p + ggplot2::annotate("segment", x = 0, xend = max(meds), y = 50, yend = 50, colour = .NEJM_COL$frame,
                                 linewidth = .nejm_lw(0.6), linetype = "22") +
        ggplot2::geom_segment(data = data.frame(x = meds, arm = factor(names(meds), levels = lv)),
                              ggplot2::aes(x = .data$x, xend = .data$x, y = 0, yend = 50, colour = .data$arm),
                              linewidth = .nejm_lw(0.8), linetype = "22", show.legend = FALSE)
    }
  }
  p <- p + ggplot2::geom_path(linewidth = .nejm_lw(S$line_lw), lineend = "butt")
  if (!is.null(cens))
    p <- p + ggplot2::geom_point(data = cens, shape = "|", size = .nejm_txt(7), show.legend = FALSE)
  p <- p + ggplot2::scale_colour_manual(values = cols, breaks = lv, name = NULL) +
    ggplot2::scale_fill_manual(values = cols, guide = "none") +
    ggplot2::scale_x_continuous(breaks = ticks, labels = function(b) format(b, trim = TRUE)) +
    ggplot2::scale_y_continuous(breaks = seq(0, 100, 20)) +
    ggplot2::coord_cartesian(xlim = c(0, xmax), ylim = c(0, 100), expand = FALSE, clip = "off") +
    ggplot2::labs(x = xlab, y = ylab, title = title) + .nejm_theme(prof)
  if (isTRUE(show_p) && length(lv) > 1) {
    pv <- 1 - stats::pchisq(survival::survdiff(survival::Surv(tm, ev) ~ grp)$chisq, length(lv) - 1)
    p <- p + ggplot2::annotate("text", x = 0.03 * xmax, y = 5, label = fmt_p(pv, "nejm"), hjust = 0, vjust = 0,
                               size = .nejm_txt(S$small), family = prof$font)
  }
  if (length(lv) > 1 && !is.null(key)) {
    pos <- if (identical(key, "auto")) (if (cumulative_incidence) c(0, 1) else c(1, 1)) else key
    p <- p + ggplot2::theme(
      legend.position = "inside", legend.position.inside = pos, legend.justification = pos,
      legend.background = ggplot2::element_rect(fill = "white", colour = NA),
      legend.margin = ggplot2::margin(1.5, 1.5, 1.5, 1.5),
      legend.key.width = grid::unit(0.9 * S$small, "pt"), legend.key.height = grid::unit(S$small * 1.15, "pt"),
      legend.key.spacing.x = grid::unit(0.4 * S$small, "pt"), legend.key.spacing.y = grid::unit(0, "pt"))
  } else {
    p <- p + ggplot2::theme(legend.position = "none")
  }
  if (!isTRUE(risk_table)) return(p)

  # add_at_risk_table: bold "No. at Risk" title, then one row per arm; numbers centred on the ticks
  tab <- do.call(rbind, lapply(lv, function(g) {
    f <- fits[[g]]
    nr <- vapply(ticks, function(a) sum(f$time >= a), numeric(1))
    ce <- vapply(ticks, function(a) sum(f$time <= a & f$event == 1), numeric(1))
    data.frame(x = ticks, arm = g, lab = if (cumulative_events) sprintf("%d (%d)", nr, ce) else sprintf("%d", nr))
  }))
  tab$arm <- factor(tab$arm, levels = rev(lv))
  rt <- ggplot2::ggplot(tab, ggplot2::aes(.data$x, .data$arm, label = .data$lab)) +
    ggplot2::geom_text(size = .nejm_txt(S$small), family = prof$font) +
    ggplot2::scale_x_continuous(breaks = ticks) +
    ggplot2::coord_cartesian(xlim = c(0, xmax), expand = FALSE, clip = "off") +
    ggplot2::labs(title = "No. at Risk", x = NULL, y = NULL) +
    .nejm_theme(prof) +
    ggplot2::theme(axis.line = ggplot2::element_blank(), axis.ticks = ggplot2::element_blank(),
                   axis.text.x = ggplot2::element_blank(),
                   axis.text.y = ggplot2::element_text(size = S$small, hjust = 0, colour = "black"),
                   plot.title = ggplot2::element_text(size = S$small, face = "bold", hjust = 0,
                                                      margin = ggplot2::margin(t = 2, b = 1)),
                   plot.title.position = "plot", plot.margin = ggplot2::margin(0, 6, 2, 4))
  row_pt <- S$small * 1.5
  patchwork::wrap_plots(p, rt, ncol = 1,
                        heights = grid::unit(c(1, row_pt * length(lv)), c("null", "pt")))
}
