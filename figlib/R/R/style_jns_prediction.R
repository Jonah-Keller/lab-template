# style_jns_prediction.R: JNS prediction-model panels, ROC and calibration (new panels, not yet
# in docs/FIGURE_API.md; call fl_roc_jns / fl_calibration_jns directly until they are promoted).
#
# Ported 2026-12-03 from
#   fl_roc_jns:         ~/NeuroVERT/causal_ml/scripts/generate_manuscript_figures.R (p2a) and
#                       make_figure2_extval_postop_v4.R (p2a: several cohorts/models, AUC in the
#                       legend, boxed legend inside the panel, dashed diagonal, coord_equal), legend
#                       label format from ~/NeuroVERT/Frality_Score/analysis/helpers/visualization.R
#                       (plot_roc_comparison: "<model> (AUC = 0.xxx)")
#   fl_calibration_jns: generate_manuscript_figures.R (ps3: deciles of predicted probability as
#                       points sized by n, LOESS, dashed identity line, 0-1 axes) and the Frailty
#                       visualization.R plot_calibration (same design)
# Changes: pROC -> base-R empirical ROC and DeLong AUC variance (pROC's defaults); JNS house
# theme. The LOESS is fitted to patient-level outcomes (degree 1, span 0.75, gaussian) rather than
# to the ten bin means, and a strip under the panel shows the predictions of patients with (up) and
# without (down) the outcome, as in rms::val.prob. With the strip the panel is not forced square.

# Empirical ROC, higher score = outcome present: data.frame(fpr, tpr) from (0, 0) to (1, 1).
.jns_roc_curve <- function(y, s) {
  o <- order(-s)
  y <- y[o]; s <- s[o]
  last <- c(diff(s) != 0, TRUE)
  tp <- cumsum(y)[last]; fp <- cumsum(1 - y)[last]
  data.frame(fpr = c(0, fp / max(fp)), tpr = c(0, tp / max(tp)))
}

# AUC with the DeLong variance (pROC::ci.auc default): c(auc, lower, upper).
.jns_auc_delong <- function(y, s, conf = 0.95) {
  x <- s[y == 1]; z <- s[y == 0]
  m <- length(x); n <- length(z)
  r <- rank(c(x, z))
  v10 <- (r[seq_len(m)] - rank(x)) / n
  v01 <- 1 - (r[m + seq_len(n)] - rank(z)) / m
  auc <- mean(v10)
  se <- sqrt(stats::var(v10) / m + stats::var(v01) / n)
  q <- stats::qnorm(0.5 + conf / 2)
  c(auc = auc, lower = max(0, auc - q * se), upper = min(1, auc + q * se))
}

#' ROC curves with the AUC in the legend (JNS / ASCEND).
#' @param score one column of predicted probabilities or scores, or several (models on the same
#'   patients). @param group a column whose levels get one curve each (cohorts).
#' @param ci TRUE adds the DeLong 95% CI of each AUC to its legend label.
#' @param labels legend names, in curve order or named by curve.
fl_roc_jns <- function(data, outcome = "outcome", score = "score", group = NULL, ci = FALSE,
                       labels = NULL, digits = 3, journal = NULL, palette = NULL,
                       xlab = "1 - Specificity (False Positive Rate)",
                       ylab = "Sensitivity (True Positive Rate)", title = NULL) {
  prof <- fl_journal(journal)
  sets <- list()
  for (sc in score) {
    if (is.null(group)) {
      ok <- stats::complete.cases(data[, c(outcome, sc)])
      sets[[sc]] <- list(y = as.integer(data[[outcome]][ok]), s = as.numeric(data[[sc]][ok]))
    } else {
      for (g in .fl_levels(data[[group]])) {
        ok <- stats::complete.cases(data[, c(outcome, sc)]) & data[[group]] %in% g
        nm <- if (length(score) == 1) g else paste0(sc, ", ", g)
        sets[[nm]] <- list(y = as.integer(data[[outcome]][ok]), s = as.numeric(data[[sc]][ok]))
      }
    }
  }
  nms <- names(sets)
  if (!is.null(labels)) nms <- if (!is.null(names(labels))) ifelse(nms %in% names(labels),
                                                                  unlist(labels)[nms], nms) else labels
  aucs <- lapply(sets, function(z) .jns_auc_delong(z$y, z$s))
  lab <- vapply(seq_along(sets), function(i) {
    a <- aucs[[i]]
    if (isTRUE(ci)) sprintf("%s (AUC = %.*f, 95%% CI %.*f–%.*f)", nms[i], digits, a[1], digits,
                            a[2], digits, a[3])
    else sprintf("%s (AUC = %.*f)", nms[i], digits, a[1])
  }, "")
  cd <- do.call(rbind, lapply(seq_along(sets), function(i)
    cbind(.jns_roc_curve(sets[[i]]$y, sets[[i]]$s), model = lab[i])))
  cd$model <- factor(cd$model, levels = lab)
  cols <- stats::setNames(rep_len(if (is.null(palette)) .JNS_ROC_PALETTE else unname(unlist(palette)),
                                  length(lab)), lab)
  p <- ggplot2::ggplot(cd, ggplot2::aes(.data$fpr, .data$tpr, colour = .data$model)) +
    ggplot2::geom_abline(slope = 1, intercept = 0, linetype = "dashed", colour = .JNS$ref_grey,
                         linewidth = .jns_lw("diagonal")) +
    ggplot2::geom_path(linewidth = .jns_lw("roc"), linejoin = "round") +
    ggplot2::scale_colour_manual(values = cols, name = NULL) +
    ggplot2::coord_equal(xlim = c(0, 1), ylim = c(0, 1))
  p <- .jns_finish(p, prof, xlab, ylab, title, grid = "both", legend = "inside") +
    ggplot2::theme(legend.position.inside = c(0.98, 0.02), legend.justification = c(1, 0),
                   legend.text = ggplot2::element_text(size = .jns_pt(prof, "legend") - 0.5),
                   legend.key.height = grid::unit(prof$base_size * 1.2, "pt"),
                   legend.background = ggplot2::element_rect(fill = "white", colour = .JNS$connect_grey,
                                                             linewidth = .jns_lw("grid")),
                   legend.margin = ggplot2::margin(2, 4, 2, 2))
  attr(p, "auc") <- aucs
  p
}

#' Calibration plot (JNS / ASCEND): `bins` equal-width bins of predicted probability as points at
#' (mean predicted, observed proportion) sized by n; smooth = TRUE adds a patient-level LOESS;
#' dashed identity line; hist = TRUE adds a strip of predictions with (up) / without (down) the
#' outcome. group: a column whose levels get their own points and curve.
fl_calibration_jns <- function(data, outcome = "outcome", prob = "prob", group = NULL, bins = 10,
                               smooth = TRUE, hist = TRUE, journal = NULL, palette = NULL,
                               xlab = "Predicted probability", ylab = "Observed proportion",
                               title = NULL) {
  prof <- fl_journal(journal)
  d <- data.frame(y = as.numeric(data[[outcome]]), p = as.numeric(data[[prob]]),
                  g = if (is.null(group)) "all" else as.character(data[[group]]))
  d <- d[stats::complete.cases(d), ]
  lv <- if (is.null(group)) "all" else .fl_levels(data[[group]])
  d$g <- factor(d$g, levels = lv)
  if (!is.null(palette)) { pc <- lc <- stats::setNames(rep_len(unname(unlist(palette)), length(lv)), lv) }
  else if (is.null(group)) { pc <- c(all = .JNS$cal_point); lc <- c(all = .JNS$cal_smooth) }
  else { pc <- lc <- stats::setNames(rep_len(.JNS_ROC_PALETTE, length(lv)), lv) }
  d$bin <- cut(d$p, breaks = seq(0, 1, length.out = bins + 1), include.lowest = TRUE)
  pts <- do.call(rbind, lapply(split(d, list(d$g, d$bin), drop = TRUE), function(z)
    data.frame(g = z$g[1], mean_pred = mean(z$p), mean_obs = mean(z$y), n = nrow(z))))
  p <- ggplot2::ggplot() +
    ggplot2::geom_abline(slope = 1, intercept = 0, linetype = "dashed", colour = .JNS$ref_grey,
                         linewidth = .jns_lw("diagonal"))
  if (isTRUE(smooth)) {
    sm <- do.call(rbind, lapply(lv, function(l) {
      z <- d[d$g == l, ]
      fit <- stats::loess(y ~ p, data = z, span = 0.75, degree = 1, family = "gaussian",
                          control = stats::loess.control(surface = "direct"))
      gx <- seq(min(z$p), max(z$p), length.out = 100)
      data.frame(g = l, x = gx, y = stats::predict(fit, data.frame(p = gx)))
    }))
    sm$g <- factor(sm$g, levels = lv)
    p <- p + ggplot2::geom_line(data = sm, ggplot2::aes(.data$x, .data$y, colour = .data$g),
                                linewidth = .jns_lw("calib"), show.legend = !is.null(group))
  }
  p <- p + ggplot2::geom_point(data = pts, ggplot2::aes(.data$mean_pred, .data$mean_obs, size = .data$n,
                                                        fill = .data$g),
                               shape = 21, colour = "transparent", stroke = 0, alpha = .JNS_ALPHA[["cal_point"]]) +
    ggplot2::scale_size_continuous(range = c(1, 3.3) * .jns_ms("scatter"), guide = "none") +
    ggplot2::scale_fill_manual(values = pc, guide = "none") +
    ggplot2::scale_colour_manual(values = lc, name = NULL) +
    ggplot2::scale_x_continuous(expand = c(0.01, 0)) +
    ggplot2::scale_y_continuous(expand = c(0.01, 0)) +
    ggplot2::coord_cartesian(xlim = c(0, 1), ylim = c(0, 1))
  p <- .jns_finish(p, prof, if (isTRUE(hist)) NULL else xlab, ylab, title, grid = "both",
                   legend = if (is.null(group)) "none" else "inside") +
    ggplot2::theme(legend.position.inside = c(0.02, 0.98), legend.justification = c(0, 1))
  if (!isTRUE(hist)) return(p + ggplot2::theme(aspect.ratio = 1))
  p <- p + ggplot2::theme(axis.text.x = ggplot2::element_blank())
  br <- seq(0, 1, length.out = 51)
  hu <- graphics::hist(d$p[d$y == 1], breaks = br, plot = FALSE)$counts
  hd <- graphics::hist(d$p[d$y == 0], breaks = br, plot = FALSE)$counts
  sd <- data.frame(x = rep((br[-1] + br[-51]) / 2, 2), n = c(hu, -hd),
                   k = rep(c("event", "none"), each = 50))
  st <- ggplot2::ggplot(sd, ggplot2::aes(.data$x, .data$n, fill = .data$k)) +
    ggplot2::geom_col(width = 0.9 / 50) +
    ggplot2::geom_hline(yintercept = 0, colour = .JNS$axis_grey, linewidth = .jns_lw("zero")) +
    ggplot2::scale_fill_manual(values = c(event = unname(pc[1]), none = .JNS$ref_grey), guide = "none") +
    ggplot2::scale_x_continuous(limits = c(0, 1), expand = c(0.01, 0))
  st <- .jns_finish(st, prof, xlab, NULL, NULL, grid = "none") +
    ggplot2::theme(axis.text.y = ggplot2::element_blank(), axis.ticks.y = ggplot2::element_blank(),
                   axis.line.y = ggplot2::element_blank())
  patchwork::wrap_plots(p, st, ncol = 1, heights = c(4, 1))
}
