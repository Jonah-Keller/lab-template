# style_jama_km.R: JAMA Kaplan-Meier / cumulative-incidence panel with a boxed legend and a
# number-at-risk table.
#
# Ported from ~/NeuroVERT/glp1-sah-v10/analysis/jama/jama_templates.py (km_panel), layout from
# ~/NeuroVERT/glp1-sah-v10/analysis/producers/01_figures_jama.py (km_figure), 2026-12-03. It
# replaces the earlier port of trinetx-cohort-template figure_helpers.R (km_curve, km_risk_table),
# so that R matches the Python version (figlib/python/figlib/styles/jama/_km.py, km).
# Changes: estimates come from patient-level data with survival::survfit (product limit, Greenwood
# variance, log(-log) limits, as the paper's exported curves and figlib's Python kaplan_meier);
# survival is drawn when cumulative_incidence = FALSE (the paper only drew 1 - S); the risk table
# is a second patchwork panel sharing the x axis, with its labels in the y-axis label column (the
# paper placed them at a fixed offset left of the axes); the zoom inset is a patchwork inset.
# Kept from the paper: percent scale, step lines 1.8 pt with mitred joins, 13% CI bands, light
# horizontal gridlines at every y tick, outward 3.5 pt ticks, boxed one-row legend above the plot,
# optional zoom inset with the blue accent, left-aligned "No. at risk" block in plain black with
# JAMA number spacing. cumulative_events = TRUE adds a second "Cumulative events" block in the same
# layout (the paper had none).

fl_km_jama <- function(data, time = "time", event = "event", group = "group", at = NULL, ci = TRUE,
                       risk_table = TRUE, cumulative_events = FALSE, show_p = FALSE,
                       ylab = "Survival probability", cumulative_incidence = FALSE,
                       journal = NULL, palette = NULL, xlab = "Time", title = NULL,
                       conf = 0.95, annotation = NULL, inset = FALSE, inset_ylim = NULL,
                       risk_label = "No. at risk") {
  # JAMA-only arguments: conf, annotation (text in the upper-left corner, e.g. the HR), inset (zoom
  # inset of the lower y range, blue accent), inset_ylim, risk_label. show_p adds the log-rank P to
  # the annotation in JAMA format.
  prof <- fl_journal(journal)
  P <- .FL_JAMA_PT; h <- .fl_jama_house(prof); fs <- prof$base_size; fam <- prof$font
  lev <- .fl_levels(data[[group]])
  d <- data.frame(t = as.numeric(data[[time]]), e = as.numeric(data[[event]]),
                  g = factor(as.character(data[[group]]), levels = lev))
  d <- d[stats::complete.cases(d), ]
  if (identical(ylab, "Survival probability"))
    ylab <- if (cumulative_incidence) "Cumulative incidence, %" else "Survival, %"
  cols <- .fl_jama_arm_cols(prof, lev, palette, first = "slate")
  tmax <- max(d$t)
  if (is.null(at)) { at <- pretty(c(0, tmax), 6); at <- at[at >= 0 & at <= tmax * 1.02] }
  xmax <- if (at[length(at)] >= tmax * 0.9) at[length(at)] else tmax

  fit <- survival::survfit(survival::Surv(t, e) ~ g, data = d, conf.type = "log-log", conf.int = conf)
  st <- factor(rep(sub("^g=", "", names(fit$strata)), fit$strata), levels = lev)
  raw <- data.frame(g = st, t = fit$time, s = fit$surv, lo = fit$lower, hi = fit$upper)
  # each arm from (0, 1), truncated at xmax and carried flat to it (figlib _truncate)
  cur <- do.call(rbind, lapply(lev, function(g) {
    x <- raw[raw$g == g & raw$t <= xmax, , drop = FALSE]
    x <- rbind(data.frame(g = g, t = 0, s = 1, lo = 1, hi = 1), x)
    x$lo[is.na(x$lo)] <- x$s[is.na(x$lo)]; x$hi[is.na(x$hi)] <- x$s[is.na(x$hi)]
    if (x$t[nrow(x)] < xmax) x <- rbind(x, transform(x[nrow(x), ], t = xmax))
    x
  }))
  tf <- function(v) if (cumulative_incidence) (1 - v) * 100 else v * 100
  cur <- data.frame(g = factor(cur$g, levels = lev), t = cur$t, s = tf(cur$s),
                    lo = if (cumulative_incidence) tf(cur$hi) else tf(cur$lo),
                    hi = if (cumulative_incidence) tf(cur$lo) else tf(cur$hi))
  ymax <- max(c(cur$s, if (ci) cur$hi), na.rm = TRUE)
  if (cumulative_incidence) {
    step <- .fl_jama_nice_step(ymax * 1.12 / 5)
    top <- ceiling(ymax * 1.12 / step) * step
    yticks <- round(seq(0, top + step / 2, by = step), 6); yticks <- yticks[yticks <= top]
  } else {
    top <- 100; yticks <- seq(0, 100, 20)
  }

  p <- ggplot2::ggplot(cur, ggplot2::aes(.data$t, .data$s, colour = .data$g))
  if (ci) {
    band <- do.call(rbind, lapply(split(cur, cur$g), function(x) {
      a <- .fl_step(x$t, x$lo); b <- .fl_step(x$t, x$hi)
      data.frame(g = x$g[1], t = a$t, lo = a$y, hi = b$y)
    }))
    band$g <- factor(band$g, levels = lev)
    p <- p + ggplot2::geom_ribbon(data = band, ggplot2::aes(x = .data$t, ymin = .data$lo,
                                                            ymax = .data$hi, fill = .data$g),
                                  inherit.aes = FALSE, alpha = P$km_band_alpha, colour = NA,
                                  show.legend = FALSE)
  }
  p <- p + ggplot2::geom_step(linewidth = .fl_jama_lw(P$km_lw), direction = "hv", linejoin = "mitre") +
    ggplot2::scale_colour_manual(values = cols, name = NULL, aesthetics = c("colour", "fill"),
                                 breaks = lev) +
    ggplot2::guides(colour = ggplot2::guide_legend(
      nrow = 1, override.aes = list(linewidth = .fl_jama_lw(P$km_legend_handle_lw)))) +
    ggplot2::scale_x_continuous(limits = c(0, xmax), breaks = at, labels = .fl_jama_fmt_tick(at),
                                expand = c(0, 0)) +
    ggplot2::scale_y_continuous(limits = c(0, top), breaks = yticks, labels = .fl_jama_fmt_tick(yticks),
                                expand = c(0, 0)) +
    ggplot2::coord_cartesian(clip = "off") +
    ggplot2::labs(x = xlab, y = ylab, title = title) +
    .fl_jama_open_theme(prof, fs) +
    ggplot2::theme(
      panel.grid.major.y = ggplot2::element_line(colour = h$km_grid, linewidth = .fl_jama_lw(P$km_grid_lw)),
      legend.position = "top", legend.justification = "left", legend.location = "panel",
      legend.direction = "horizontal",
      legend.background = ggplot2::element_rect(fill = "white", colour = h$legend_edge,
                                                linewidth = .fl_jama_lw(P$axis_lw)),
      legend.margin = ggplot2::margin(0.5 * fs, 0.5 * fs, 0.5 * fs, 0.5 * fs),
      legend.box.spacing = grid::unit(0.5 * fs, "pt"),
      legend.key = ggplot2::element_blank(),
      legend.key.width = grid::unit(2.6 * fs, "pt"), legend.key.height = grid::unit(fs, "pt"),
      legend.key.spacing.x = grid::unit(2.0 * fs, "pt"),
      legend.text = ggplot2::element_text(size = fs, margin = ggplot2::margin(l = 0.8 * fs)),
      plot.title = ggplot2::element_text(face = "bold", size = fs + 1, hjust = 0,
                                         margin = ggplot2::margin(b = 0.5 * fs)),
      plot.title.position = "panel")

  note <- if (!is.null(annotation)) annotation else character(0)
  if (show_p && length(lev) > 1) {
    sd <- survival::survdiff(survival::Surv(t, e) ~ g, data = d)
    pv <- stats::pchisq(sd$chisq, df = length(lev) - 1, lower.tail = FALSE)
    note <- c(note, paste("Log-rank", fmt_p(pv, prof)))
  }
  if (length(note)) {
    p <- p + ggplot2::annotate("text", x = 0.03 * xmax, y = if (cumulative_incidence) 0.95 * top else 0.05 * top,
                               label = paste(note, collapse = "\n"), hjust = 0,
                               vjust = if (cumulative_incidence) 1 else 0, lineheight = 1.3,
                               size = .fl_jama_tsz(fs - 0.5), family = fam)
  }
  if (inset) {
    iy <- inset_ylim %||% c(0, top / 4)
    p <- p + ggplot2::annotate("segment", x = 0, xend = 0, y = iy[1], yend = iy[2], colour = h$blue,
                               linewidth = .fl_jama_lw(1.6))
    ins <- ggplot2::ggplot(cur, ggplot2::aes(.data$t, .data$s, colour = .data$g)) +
      ggplot2::geom_step(linewidth = .fl_jama_lw(P$km_lw), direction = "hv", linejoin = "mitre",
                         show.legend = FALSE) +
      ggplot2::scale_colour_manual(values = cols) +
      ggplot2::scale_x_continuous(breaks = at, labels = .fl_jama_fmt_tick(at), expand = c(0, 0)) +
      ggplot2::scale_y_continuous(expand = c(0, 0)) +
      ggplot2::coord_cartesian(xlim = c(0, xmax), ylim = iy) +
      .fl_jama_open_theme(prof, fs - 1.5, tick_len = 3) +
      ggplot2::theme(axis.title = ggplot2::element_blank(),
                     axis.line.y = ggplot2::element_line(colour = h$blue, linewidth = .fl_jama_lw(1.3)),
                     axis.ticks.y = ggplot2::element_line(colour = h$blue, linewidth = .fl_jama_lw(P$axis_lw)),
                     axis.text.y = ggplot2::element_text(colour = h$blue, size = fs - 1.5),
                     plot.background = ggplot2::element_blank(), plot.margin = ggplot2::margin(0, 0, 0, 0))
    p <- p + patchwork::inset_element(ins, left = 0.52, bottom = 0.55, right = 0.90, top = 0.91)
  }
  if (!risk_table) return(p)

  # number at risk: bold block title, plain arm names, counts centred on the x ticks
  sm <- summary(fit, times = at, extend = TRUE)
  rc <- data.frame(arm = sub("^g=", "", as.character(sm$strata)), time = sm$time, n = sm$n.risk,
                   ev = sm$n.event)
  blocks <- list(list(label = risk_label, val = function(x) x$n))
  if (cumulative_events) blocks[[2]] <- list(label = "Cumulative events",
                                             val = function(x) stats::ave(x$ev, x$arm, FUN = cumsum))
  rows <- character(0); bold <- logical(0); cells <- list(); y <- 0
  for (b in blocks) {
    y <- y + 1; rows <- c(rows, b$label); bold <- c(bold, TRUE)
    v <- b$val(rc)
    for (a in lev) {
      y <- y + 1; rows <- c(rows, a); bold <- c(bold, FALSE)
      k <- rc$arm == a
      cells[[length(cells) + 1]] <- data.frame(x = rc$time[k], y = -y, label = .fl_jama_n(v[k]))
    }
  }
  cells <- do.call(rbind, cells); n_rows <- length(rows)
  ylabs <- as.expression(lapply(seq_len(n_rows), function(i)
    if (bold[i]) bquote(bold(.(rows[i]))) else rows[i]))
  p_r <- ggplot2::ggplot(cells, ggplot2::aes(.data$x, .data$y, label = .data$label)) +
    ggplot2::geom_text(size = .fl_jama_tsz(fs - 0.5), family = fam, hjust = 0.5) +
    ggplot2::scale_x_continuous(limits = c(0, xmax), breaks = at, expand = c(0, 0)) +
    ggplot2::scale_y_continuous(limits = c(-n_rows - 0.5, -0.5), breaks = -seq_len(n_rows),
                                labels = ylabs, expand = c(0, 0)) +
    ggplot2::coord_cartesian(clip = "off") +
    ggplot2::theme_void(base_family = fam) +
    ggplot2::theme(axis.text.y = ggplot2::element_text(size = fs - 0.5, colour = "black", hjust = 0,
                                                       margin = ggplot2::margin(r = 6)),
                   plot.margin = ggplot2::margin(fs * 1.2, 4, 2, 4))
  patchwork::wrap_plots(p, p_r, ncol = 1,
                        heights = grid::unit(c(1, n_rows * fs * P$km_risk_row), c("null", "pt")))
}
