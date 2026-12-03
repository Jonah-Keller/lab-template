# panels_forest_km.R: fl_forest (text table + forest) and fl_km (Kaplan-Meier + at-risk table).
# Adapted from ~/NeuroVERT/trinetx-cohort-template/analysis/helpers/figure_helpers.R
# (jama_forest, risk table; 2026-12-03), ~/KundishoraLab/figure-templates/R/forest.R
# (fk_table_forest; 2026-12-03) and ~/NeuroVERT/MMD/code/plots/plot_km.R (2026-12-03).
# KM uses plain survival + ggplot (no survminer) so styling follows the profile.

.fl_log_breaks <- function(lo, hi) {
  cand <- c(0.05, 0.1, 0.2, 0.25, 0.5, 0.75, 1, 1.5, 2, 3, 4, 5, 10, 20, 50)
  b <- cand[cand >= lo & cand <= hi]
  if (length(b) > 6) b <- b[b %in% c(0.1, 0.25, 0.5, 1, 2, 4, 10, 20, 50) | b == 1]
  b
}

fl_forest <- function(data, label = "label", estimate = "estimate", lower = "lower",
                      upper = "upper", n = NULL, group = NULL, ref = 1, log = TRUE,
                      favours = c("Favours A", "Favours B"), text_cols = TRUE,
                      journal = NULL, palette = NULL,
                      xlab = if (log) "Hazard ratio (95% CI)" else "Difference (95% CI)",
                      ylab = NULL, title = NULL) {
  prof <- fl_journal(journal)
  d <- data.frame(label = as.character(data[[label]]), est = as.numeric(data[[estimate]]),
                  lo = as.numeric(data[[lower]]), hi = as.numeric(data[[upper]]),
                  stringsAsFactors = FALSE)
  d$n <- if (!is.null(n)) data[[n]] else NA
  d$grp <- if (!is.null(group)) as.character(data[[group]]) else NA_character_
  d$grp[is.na(d$grp)] <- ""
  # Layout: a header line whenever a non-empty group starts; rows under a header are indented.
  rows <- list(); line <- 0L; prev <- NULL
  for (i in seq_len(nrow(d))) {
    g <- d$grp[i]
    if (nzchar(g) && !identical(g, prev)) {
      line <- line + 1L
      rows[[length(rows) + 1]] <- data.frame(line = line, kind = "header", label = g, est = NA,
                                             lo = NA, hi = NA, n = NA, indent = FALSE)
    }
    line <- line + 1L
    rows[[length(rows) + 1]] <- data.frame(line = line, kind = "data", label = d$label[i],
                                           est = d$est[i], lo = d$lo[i], hi = d$hi[i],
                                           n = d$n[i], indent = nzchar(g))
    prev <- g
  }
  L <- do.call(rbind, rows); L$y <- -L$line
  dat <- L[L$kind == "data", ]; hdr <- L[L$kind == "header", ]
  has_fav <- !is.null(favours) && length(favours) == 2
  y_head <- 0.7; y_rule <- 0.1
  y_bot <- -(max(L$line) + if (has_fav) 1.6 else 0.7)
  ylim <- c(y_bot, y_head + 0.5)
  col <- .fl_cols(prof, 1, palette)
  tsz <- .fl_txt(prof); lw <- .fl_lw(prof)

  rng <- range(c(dat$lo, dat$hi, ref), na.rm = TRUE)
  if (log) {
    xl <- c(rng[1] / 1.15, rng[2] * 1.15)
    sx <- ggplot2::scale_x_log10(breaks = .fl_log_breaks(xl[1], xl[2]), limits = xl, expand = c(0, 0))
  } else {
    pad <- diff(rng) * 0.08
    xl <- c(rng[1] - pad, rng[2] + pad)
    sx <- ggplot2::scale_x_continuous(breaks = pretty(xl, 5), limits = xl, expand = c(0, 0))
  }
  p_f <- ggplot2::ggplot(dat, ggplot2::aes(y = .data$y)) +
    ggplot2::geom_vline(xintercept = ref, linetype = "dashed", linewidth = lw,
                        colour = .fl_col(prof, "neutral")) +
    ggplot2::geom_segment(ggplot2::aes(x = .data$lo, xend = .data$hi, yend = .data$y),
                          linewidth = lw * 1.3, colour = col) +
    ggplot2::geom_point(ggplot2::aes(x = .data$est), shape = 15, size = prof$point_size * 1.4,
                        colour = col) +
    sx + (if (text_cols) ggplot2::scale_y_continuous(limits = ylim, expand = c(0, 0))
          else ggplot2::scale_y_continuous(limits = ylim, expand = c(0, 0), breaks = dat$y,
                                           labels = dat$label)) +
    ggplot2::coord_cartesian(clip = "off")
  if (has_fav) {
    p_f <- p_f +
      ggplot2::annotate("text", x = ref, y = y_bot + 0.55, label = paste0("← ", favours[1], "  "),
                        hjust = 1, size = tsz, family = prof$font) +
      ggplot2::annotate("text", x = ref, y = y_bot + 0.55, label = paste0("  ", favours[2], " →"),
                        hjust = 0, size = tsz, family = prof$font)
  }
  p_f <- .fl_finish(p_f, prof, xlab, NULL, if (text_cols) NULL else title) +
    ggplot2::theme(axis.line.y = ggplot2::element_blank(), axis.ticks.y = ggplot2::element_blank(),
                   axis.text.y = ggplot2::element_blank())
  if (!text_cols) {
    return(p_f + ggplot2::theme(axis.text.y = ggplot2::element_text(size = prof$base_size)))
  }

  dat$txt <- .fl_est_ci_col(dat$est, dat$lo, dat$hi, journal = prof)
  has_n <- !all(is.na(dat$n))
  x_n <- 0.66; x_est <- 1
  p_t <- ggplot2::ggplot() +
    ggplot2::annotate("text", x = 0, y = y_head, label = if (!is.null(group)) "Subgroup" else "",
                      hjust = 0, fontface = "bold", size = tsz, family = prof$font) +
    ggplot2::annotate("text", x = x_est, y = y_head, label = xlab, hjust = 1, fontface = "bold",
                      size = tsz, family = prof$font) +
    ggplot2::annotate("segment", x = 0, xend = x_est, y = y_rule, yend = y_rule, linewidth = lw) +
    ggplot2::geom_text(data = hdr, ggplot2::aes(x = 0, y = .data$y, label = .data$label), hjust = 0,
                       fontface = "bold", size = tsz, family = prof$font) +
    ggplot2::geom_text(data = dat, ggplot2::aes(x = ifelse(.data$indent, 0.04, 0), y = .data$y,
                                                label = .data$label),
                       hjust = 0, size = tsz, family = prof$font) +
    ggplot2::geom_text(data = dat, ggplot2::aes(x = x_est, y = .data$y, label = .data$txt), hjust = 1,
                       size = tsz, family = prof$font) +
    ggplot2::scale_x_continuous(limits = c(0, x_est), expand = c(0, 0)) +
    ggplot2::scale_y_continuous(limits = ylim, expand = c(0, 0)) +
    ggplot2::coord_cartesian(clip = "off") +
    ggplot2::theme_void(base_family = prof$font) +
    ggplot2::theme(plot.margin = ggplot2::margin(4, 6, 4, 2))
  if (has_n) {
    p_t <- p_t +
      ggplot2::annotate("text", x = x_n, y = y_head, label = "No.", hjust = 1, fontface = "bold",
                        size = tsz, family = prof$font) +
      ggplot2::geom_text(data = dat, ggplot2::aes(x = x_n, y = .data$y,
                                                  label = format(.data$n, big.mark = ",")),
                         hjust = 1, size = tsz, family = prof$font)
  }
  # Keep the header rule level across both panels.
  p_f <- p_f + ggplot2::annotate("segment", x = xl[1], xend = xl[2], y = y_rule, yend = y_rule,
                                 linewidth = lw)
  out <- patchwork::wrap_plots(p_t, p_f, nrow = 1, widths = c(1.35, 1))
  if (!is.null(title)) out <- out + patchwork::plot_annotation(title = title, theme = fl_theme(prof))
  out
}

# ---- Kaplan-Meier ----------------------------------------------------------------
.fl_step <- function(t, y) {
  k <- length(t)
  if (k < 2) return(data.frame(t = t, y = y))
  data.frame(t = c(t[1], rep(t[-1], each = 2)), y = c(rep(y[-k], each = 2), y[k]))
}

fl_km <- function(data, time = "time", event = "event", group = "group", at = NULL, ci = TRUE,
                  risk_table = TRUE, cumulative_events = FALSE, show_p = FALSE,
                  ylab = "Survival probability", cumulative_incidence = FALSE,
                  journal = NULL, palette = NULL, xlab = "Time", title = NULL) {
  prof <- fl_journal(journal)
  lev <- .fl_levels(data[[group]])
  d <- data.frame(t = as.numeric(data[[time]]), e = as.numeric(data[[event]]),
                  g = factor(as.character(data[[group]]), levels = lev))
  d <- d[stats::complete.cases(d), ]
  fit <- survival::survfit(survival::Surv(t, e) ~ g, data = d, conf.type = "log-log")  # log-log limits, as in Python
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
  cols <- .fl_group_cols(prof, lev, palette)
  tmax <- max(d$t)
  at <- at %||% { b <- pretty(c(0, tmax), 5); b[b <= tmax] }
  xlim <- c(0, max(at))
  lw <- .fl_lw(prof)

  p <- ggplot2::ggplot(steps, ggplot2::aes(.data$t, .data$s, colour = .data$g, fill = .data$g))
  if (ci) p <- p + ggplot2::geom_ribbon(ggplot2::aes(ymin = .data$lo, ymax = .data$hi),
                                        alpha = prof$ci_alpha, colour = NA)
  p <- p + ggplot2::geom_path(linewidth = lw * 1.6) +
    ggplot2::scale_colour_manual(values = cols, aesthetics = c("colour", "fill"), name = NULL) +
    ggplot2::scale_x_continuous(breaks = at, expand = c(0.01, 0)) +
    ggplot2::scale_y_continuous(breaks = seq(0, 1, 0.2), expand = c(0, 0)) +
    ggplot2::coord_cartesian(xlim = xlim, ylim = c(0, 1))
  if (show_p) {
    sd <- survival::survdiff(survival::Surv(t, e) ~ g, data = d)
    pv <- stats::pchisq(sd$chisq, df = length(lev) - 1, lower.tail = FALSE)
    p <- p + ggplot2::annotate("text", x = xlim[1] + 0.03 * diff(xlim),
                               y = if (cumulative_incidence) 0.95 else 0.08,
                               label = fmt_p(pv, prof), hjust = 0, size = .fl_txt(prof),
                               family = prof$font)
  }
  inside <- if (cumulative_incidence) c(0.02, 0.98) else c(0.98, 0.98)
  p <- .fl_finish(p, prof, xlab, ylab, title) +
    ggplot2::theme(legend.position = "inside", legend.position.inside = inside,
                   legend.justification = inside)
  if (!risk_table) return(p)

  sm <- summary(fit, times = at, extend = TRUE)
  rt <- data.frame(g = sub("^g=", "", as.character(sm$strata)), t = sm$time, n = sm$n.risk,
                   ev = sm$n.event)
  rt$lab <- format(rt$n, big.mark = ",", trim = TRUE)
  if (cumulative_events) {
    rt$cum <- stats::ave(rt$ev, rt$g, FUN = cumsum)
    rt$lab <- sprintf("%s (%s)", rt$lab, rt$cum)
  }
  rt$g <- factor(rt$g, levels = rev(lev))
  p_r <- ggplot2::ggplot(rt, ggplot2::aes(.data$t, .data$g, label = .data$lab)) +
    ggplot2::geom_text(size = .fl_txt(prof), family = prof$font) +
    ggplot2::scale_x_continuous(breaks = at, expand = c(0.01, 0)) +
    ggplot2::coord_cartesian(xlim = xlim, clip = "off")
  p_r <- .fl_finish(p_r, prof, NULL, NULL,
                    if (cumulative_events) "No. at risk (cumulative events)" else "No. at risk") +
    ggplot2::theme(axis.line = ggplot2::element_blank(), axis.ticks = ggplot2::element_blank(),
                   axis.text.x = ggplot2::element_blank(),
                   plot.title = ggplot2::element_text(size = prof$base_size, face = "plain"))
  patchwork::wrap_plots(p, p_r, ncol = 1, heights = c(4, 0.45 * length(lev) + 0.3))
}
