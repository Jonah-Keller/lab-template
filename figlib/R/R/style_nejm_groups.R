# style_nejm_groups.R: NEJM group comparisons (violin, box + points), scatter with fit, volcano.
#
# Ported from ~/KundishoraLab/figure-templates/nejm_plots/groups.py (plot_groups: tinted violin with
# an IQR bar and median, tinted box with a coloured median, sina-jittered points, paired grey lines),
# panels.py (groups_panel point sizes), scatter.py (plot_correlation: least-squares line with a t
# band; plot_volcano + _stack_labels), with the layout of
# ~/KundishoraLab/brain-avm/genotype-phenotype/analysis/geno_pheno/composers/fig1_nejm.py (panel_c:
# every point, "name / (n=..)" labels) and ~/NeuroVERT/Catheter_to_Vessel_Ratio/analysis_v3/
# figures_nejm/make_figures.py (sizing_groups: box width 0.5, 5 pt^2 points at alpha 0.55, plain
# labels; od_vs_vessel: one fit per group, labels at the fits' right ends), 2026-12-03.
# Changed: ggplot2 drawings; densities use a Gaussian kernel with Scott's bandwidth as scipy's
# gaussian_kde does; volcano label stacking works in data units instead of display points.

.nejm_register("violin", "~/KundishoraLab/figure-templates/nejm_plots/groups.py (plot_groups kind='violin') + panels.py (groups_panel) + brain-avm/genotype-phenotype geno_pheno/composers/fig1_nejm.py (panel_c)")
.nejm_register("boxdot", "~/KundishoraLab/figure-templates/nejm_plots/groups.py (plot_groups kind='box') + NeuroVERT/Catheter_to_Vessel_Ratio analysis_v3/figures_nejm/make_figures.py (sizing_groups)")
.nejm_register("scatter_fit", "~/KundishoraLab/figure-templates/nejm_plots/scatter.py (plot_correlation) + NeuroVERT/Catheter_to_Vessel_Ratio analysis_v3/figures_nejm/make_figures.py (od_vs_vessel)")
.nejm_register("volcano", "~/KundishoraLab/figure-templates/nejm_plots/scatter.py (plot_volcano, _stack_labels) + panels.py (volcano_panel)")

.nejm_points <- function(vals, xs, paired, width, seed = 0) {
  do.call(rbind, lapply(seq_along(vals), function(i) {
    v <- vals[[i]]
    off <- if (paired) rep(0, length(v)) else .nejm_sina(v, width, seed)
    data.frame(x = xs[i] + off, y = v, g = names(vals)[i])
  }))
}

fl_violin_nejm <- function(data, x = "group", y = "y", points = TRUE, box = TRUE, paired_id = NULL,
                           journal = NULL, palette = NULL, xlab = NULL, ylab = NULL, title = NULL,
                           show_n = TRUE) {
  # NEJM violins (genotype-phenotype Figure 1): per group a violin tinted 75% toward white with a
  # coloured outline, a thick IQR bar and a median tick, every point sina-jittered (2.4x the kit's
  # violin point size, alpha 0.6), bold "name / (n=..)" labels. `box` is ignored (the IQR bar is
  # always drawn); paired_id adds the kit's grey per-id lines and unjittered points.
  prof <- fl_journal(journal)
  S <- .NEJM_SIZE
  vals <- .nejm_groups(data, x, y)
  vals <- lapply(vals, function(v) v[is.finite(v)])
  lv <- names(vals); xs <- seq_along(lv) - 1
  cols <- .nejm_cols(palette, lv)
  bw_w <- 0.55 * 1.4 / 2
  vio <- do.call(rbind, lapply(seq_along(lv), function(i) {
    v <- vals[[i]]
    bw <- stats::sd(v) * length(v)^(-1 / 5)
    gy <- seq(min(v), max(v), length.out = 100)
    dens <- vapply(gy, function(z) mean(stats::dnorm((z - v) / bw)) / bw, numeric(1))
    hw <- bw_w * dens / max(dens)
    data.frame(x = c(xs[i] - hw, rev(xs[i] + hw)), y = c(gy, rev(gy)), g = lv[i])
  }))
  q <- do.call(rbind, lapply(seq_along(lv), function(i) {
    qq <- stats::quantile(vals[[i]], c(0.25, 0.5, 0.75), type = 7, names = FALSE)
    data.frame(x = xs[i], q1 = qq[1], med = qq[2], q3 = qq[3], g = lv[i])
  }))
  p <- ggplot2::ggplot() +
    ggplot2::geom_polygon(data = vio, ggplot2::aes(.data$x, .data$y, group = .data$g, colour = .data$g,
                                                   fill = .data$g), linewidth = .nejm_lw(0.8))
  if (!is.null(paired_id)) {
    pl <- data.frame(id = data[[paired_id]], x = match(as.character(data[[x]]), lv) - 1, y = data[[y]])
    pl <- pl[order(pl$id, pl$x), ]
    p <- p + ggplot2::geom_line(data = pl, ggplot2::aes(.data$x, .data$y, group = .data$id),
                                colour = .NEJM_COL$pair, linewidth = .nejm_lw(0.6))
  }
  p <- p + ggplot2::geom_segment(data = q, ggplot2::aes(x = .data$x, xend = .data$x, y = .data$q1, yend = .data$q3,
                                                        colour = .data$g), linewidth = .nejm_lw(2.2)) +
    ggplot2::geom_segment(data = q, ggplot2::aes(x = .data$x - 0.12, xend = .data$x + 0.12, y = .data$med,
                                                 yend = .data$med, colour = .data$g), linewidth = .nejm_lw(2))
  if (isTRUE(points)) {
    pts <- .nejm_points(vals, xs, !is.null(paired_id), 0.32)
    p <- p + ggplot2::geom_point(data = pts, ggplot2::aes(.data$x, .data$y, colour = .data$g), stroke = 0,
                                 size = .nejm_pts(S$marker_s * 2.4 * 0.25), alpha = 0.6)
  }
  labs <- if (isTRUE(show_n)) sprintf("%s\n(n=%d)", gsub(" ", "\n", lv), lengths(vals)) else lv
  p + ggplot2::scale_colour_manual(values = cols, guide = "none") +
    ggplot2::scale_fill_manual(values = vapply(cols, .nejm_tint, "", f = 0.75), guide = "none") +
    ggplot2::scale_x_continuous(breaks = xs, labels = labs) +
    ggplot2::coord_cartesian(xlim = c(-0.6, max(xs) + 0.6), expand = FALSE, clip = "off") +
    ggplot2::scale_y_continuous(expand = ggplot2::expansion(mult = 0.05)) +
    ggplot2::labs(x = xlab, y = ylab, title = title) + .nejm_theme(prof) +
    ggplot2::theme(axis.ticks.x = ggplot2::element_blank(),
                   axis.text.x = ggplot2::element_text(face = "bold", lineheight = 1.0, margin = ggplot2::margin(t = 5)))
}

fl_boxdot_nejm <- function(data, x = "group", y = "y", journal = NULL, palette = NULL, xlab = NULL,
                           ylab = NULL, title = NULL) {
  # NEJM box + points (Catheter-to-vessel Figure 1A): box 0.5 wide tinted 82% toward white with a
  # coloured outline and 1.8 pt median, 1.5 IQR whiskers with caps, no outliers, sina points
  # (5 pt^2, alpha 0.55, seed 42), plain group labels.
  prof <- fl_journal(journal)
  vals <- lapply(.nejm_groups(data, x, y), function(v) v[is.finite(v)])
  lv <- names(vals); xs <- seq_along(lv) - 1
  cols <- .nejm_cols(palette, lv)
  st <- do.call(rbind, lapply(seq_along(lv), function(i) {
    v <- vals[[i]]
    qq <- stats::quantile(v, c(0.25, 0.5, 0.75), names = FALSE)
    iqr <- qq[3] - qq[1]
    data.frame(x = xs[i], q1 = qq[1], med = qq[2], q3 = qq[3], g = lv[i],
               lo = min(v[v >= qq[1] - 1.5 * iqr]), hi = max(v[v <= qq[3] + 1.5 * iqr]))
  }))
  bw <- 0.5
  pts <- .nejm_points(vals, xs, FALSE, 0.32 * 0.6, seed = 42)
  ggplot2::ggplot(st) +
    ggplot2::geom_segment(ggplot2::aes(x = .data$x, xend = .data$x, y = .data$lo, yend = .data$q1, colour = .data$g),
                          linewidth = .nejm_lw(0.9)) +
    ggplot2::geom_segment(ggplot2::aes(x = .data$x, xend = .data$x, y = .data$q3, yend = .data$hi, colour = .data$g),
                          linewidth = .nejm_lw(0.9)) +
    ggplot2::geom_segment(ggplot2::aes(x = .data$x - bw / 4, xend = .data$x + bw / 4, y = .data$lo, yend = .data$lo,
                                       colour = .data$g), linewidth = .nejm_lw(0.9)) +
    ggplot2::geom_segment(ggplot2::aes(x = .data$x - bw / 4, xend = .data$x + bw / 4, y = .data$hi, yend = .data$hi,
                                       colour = .data$g), linewidth = .nejm_lw(0.9)) +
    ggplot2::geom_rect(ggplot2::aes(xmin = .data$x - bw / 2, xmax = .data$x + bw / 2, ymin = .data$q1,
                                    ymax = .data$q3, colour = .data$g, fill = .data$g), linewidth = .nejm_lw(1.0)) +
    ggplot2::geom_segment(ggplot2::aes(x = .data$x - bw / 2, xend = .data$x + bw / 2, y = .data$med, yend = .data$med,
                                       colour = .data$g), linewidth = .nejm_lw(1.8)) +
    ggplot2::geom_point(data = pts, ggplot2::aes(.data$x, .data$y, colour = .data$g), stroke = 0,
                        size = .nejm_pts(5), alpha = 0.55) +
    ggplot2::scale_colour_manual(values = cols, guide = "none") +
    ggplot2::scale_fill_manual(values = vapply(cols, .nejm_tint, "", f = 0.82), guide = "none") +
    ggplot2::scale_x_continuous(breaks = xs, labels = lv) +
    ggplot2::coord_cartesian(xlim = c(-0.6, max(xs) + 0.6), expand = FALSE, clip = "off") +
    ggplot2::scale_y_continuous(expand = ggplot2::expansion(mult = 0.05)) +
    ggplot2::labs(x = xlab, y = ylab, title = title) + .nejm_theme(prof) +
    ggplot2::theme(axis.ticks.x = ggplot2::element_blank())
}

fl_scatter_fit_nejm <- function(data, x = "x", y = "y", group = NULL, method = "lm", ci = TRUE,
                                journal = NULL, palette = NULL, xlab = NULL, ylab = NULL, title = NULL,
                                direct_labels = TRUE) {
  # NEJM scatter (Catheter-to-vessel Figure 1B): kit plot_correlation per group (points tinted 25%,
  # alpha 0.5; least-squares line 1.3 pt with its t-based 95% band tinted 50% at alpha 0.25), each fit
  # labelled at its right end in its colour instead of a legend. method = "loess": lowess (f = 0.6)
  # with a 200-resample bootstrap band (seed 42), as the shared Python panel.
  if (!method %in% c("lm", "loess")) stop("method must be 'lm' or 'loess'", call. = FALSE)
  prof <- fl_journal(journal)
  S <- .NEJM_SIZE
  lv <- if (is.null(group)) "All" else .fl_levels(data[[group]])
  cols <- if (is.null(group)) stats::setNames(if (is.null(palette)) .NEJM_COL$ink else unname(unlist(palette))[1], "All")
          else .nejm_cols(palette, lv)
  pts <- fits <- ends <- NULL
  for (g in lv) {
    d <- if (is.null(group)) data else data[as.character(data[[group]]) == g, ]
    xx <- as.numeric(d[[x]]); yy <- as.numeric(d[[y]]); ok <- is.finite(xx) & is.finite(yy)
    xx <- xx[ok]; yy <- yy[ok]
    pts <- rbind(pts, data.frame(x = xx, y = yy, g = g))
    grid_x <- seq(min(xx), max(xx), length.out = 100)
    if (method == "lm") {
      m <- stats::lm(yy ~ xx)
      pr <- stats::predict(m, data.frame(xx = grid_x), interval = "confidence", level = 0.95)
      f <- data.frame(x = grid_x, y = pr[, 1], lo = pr[, 2], hi = pr[, 3], g = g)
    } else {
      sm <- function(a, b) stats::approx(stats::lowess(a, b, f = 0.6, iter = 3), xout = grid_x, rule = 2, ties = mean)$y
      fy <- sm(xx, yy)
      lo <- hi <- rep(NA_real_, length(grid_x))
      if (isTRUE(ci)) {
        set.seed(42)
        bt <- replicate(200, { i <- sample.int(length(xx), replace = TRUE); sm(xx[i], yy[i]) })
        lo <- apply(bt, 1, stats::quantile, 0.025, na.rm = TRUE); hi <- apply(bt, 1, stats::quantile, 0.975, na.rm = TRUE)
      }
      f <- data.frame(x = grid_x, y = fy, lo = lo, hi = hi, g = g)
    }
    fits <- rbind(fits, f)
    ends <- rbind(ends, f[nrow(f), c("x", "y", "g")])
  }
  sz <- if (is.null(group)) 5 * 1.6 else 5
  p <- ggplot2::ggplot(pts, ggplot2::aes(.data$x, .data$y)) +
    ggplot2::geom_point(ggplot2::aes(colour = .data$g), stroke = 0, size = .nejm_pts(sz), alpha = 0.5)
  if (isTRUE(ci))
    p <- p + ggplot2::geom_ribbon(data = fits, ggplot2::aes(x = .data$x, ymin = .data$lo, ymax = .data$hi,
                                                            fill = .data$g), inherit.aes = FALSE, alpha = 0.25)
  p <- p + ggplot2::geom_line(data = fits, ggplot2::aes(colour = paste0(.data$g, "​")), linewidth = .nejm_lw(1.3))
  line_cols <- stats::setNames(cols, paste0(names(cols), "​"))
  pt_cols <- vapply(cols, .nejm_tint, "", f = 0.25)
  if (!is.null(group) && isTRUE(direct_labels))
    p <- p + ggplot2::geom_text(data = ends, ggplot2::aes(.data$x, .data$y, label = .data$g, colour = paste0(.data$g, "​")),
                                hjust = 0, vjust = 0, nudge_y = 0, size = .nejm_txt(S$small), family = prof$font)
  p + ggplot2::scale_colour_manual(values = c(pt_cols, line_cols), guide = "none") +
    ggplot2::scale_fill_manual(values = vapply(cols, .nejm_tint, "", f = 0.5), guide = "none") +
    ggplot2::coord_cartesian(clip = "off") +
    ggplot2::labs(x = xlab, y = ylab, title = title) + .nejm_theme(prof) +
    ggplot2::theme(plot.margin = ggplot2::margin(4, if (!is.null(group) && isTRUE(direct_labels)) 36 else 6, 4, 4))
}

fl_volcano_nejm <- function(data, effect = "effect", p = "p", label = NULL, fdr = NULL, n_label = 10,
                            thresholds = c(0.05, 1), journal = NULL, palette = NULL,
                            xlab = "log2 fold change", ylab = NULL, title = NULL) {
  # NEJM volcano (kit plot_volcano): grey non-significant cloud, red up / teal down, dashed guides at
  # +/- the fold-change threshold (and at the P threshold when no FDR column), symmetric x limits,
  # the top hits per wing (n_label split between wings, ranked by -log10 P x |effect|) stacked
  # beside their points with grey leader lines, names in italics. The shared default xlab becomes the
  # kit's "log2 Fold Change"; ylab NULL is the kit's "-log10 P Value".
  if (identical(xlab, "log2 fold change")) xlab <- expression(bold(log[2]~Fold~Change))
  prof <- fl_journal(journal)
  S <- .NEJM_SIZE
  cols <- if (is.null(palette)) c(.NEJM_COL$red, .NEJM_COL$teal) else unname(unlist(palette))[1:2]
  fc <- as.numeric(data[[effect]]); pv <- as.numeric(data[[p]])
  sig_p <- if (is.null(fdr)) pv else as.numeric(data[[fdr]])
  yy <- -log10(pmin(pmax(pv, 1e-300), 1))
  up <- sig_p < thresholds[1] & fc >= thresholds[2]
  dn <- sig_p < thresholds[1] & fc <= -thresholds[2]
  cls <- ifelse(up, "up", ifelse(dn, "dn", "ns"))
  d <- data.frame(x = fc, y = yy, cls = factor(cls, levels = c("ns", "up", "dn")))
  lim <- max(abs(fc), na.rm = TRUE) * 1.08; ymax <- max(yy, na.rm = TRUE) * 1.08
  pl <- ggplot2::ggplot(d, ggplot2::aes(.data$x, .data$y)) +
    ggplot2::geom_vline(xintercept = c(-1, 1) * thresholds[2], colour = .NEJM_COL$guide, linewidth = .nejm_lw(0.7),
                        linetype = "33")
  if (is.null(fdr))
    pl <- pl + ggplot2::geom_hline(yintercept = -log10(thresholds[1]), colour = .NEJM_COL$guide,
                                   linewidth = .nejm_lw(0.7), linetype = "33")
  pl <- pl + ggplot2::geom_point(data = d[d$cls == "ns", ], colour = .NEJM_COL$ns, stroke = 0, size = .nejm_pts(S$marker_s * 0.45)) +
    ggplot2::geom_point(data = d[d$cls != "ns", ], ggplot2::aes(colour = .data$cls), stroke = 0,
                        size = .nejm_pts(S$marker_s * 0.9), alpha = 0.8) +
    ggplot2::scale_colour_manual(values = c(up = cols[1], dn = cols[2]), guide = "none")
  if (!is.null(label) && n_label > 0) {
    k <- ceiling(n_label / 2)
    sc <- yy * abs(fc)
    gap <- ymax * 0.075
    lab <- NULL
    for (side in c(1, -1)) {
      idx <- which(if (side > 0) up else dn)
      idx <- utils::head(idx[order(-sc[idx])], k)
      if (!length(idx)) next
      o <- idx[order(-yy[idx])]
      ly <- pmin(yy[o], ymax - gap * 0.6)
      if (length(ly) > 1) for (i in 2:length(ly)) ly[i] <- min(ly[i], ly[i - 1] - gap)
      if (ly[length(ly)] < gap) {
        ly <- ly + (gap - ly[length(ly)])
        if (length(ly) > 1) for (i in (length(ly) - 1):1) ly[i] <- max(ly[i], ly[i + 1] + gap)
      }
      s2 <- side
      edge_near <- any(abs(fc[o] - side * lim) < 0.25 * lim)
      lx <- if (edge_near) { s2 <- -side; rep((if (s2 < 0) min(fc[o]) else max(fc[o])) + 0.06 * lim * s2, length(o)) }
            else fc[o] + 0.06 * lim * side
      lab <- rbind(lab, data.frame(x = fc[o], y = yy[o], lx = lx, ly = ly, name = as.character(data[[label]][o]),
                                   hj = if (s2 > 0) 0 else 1))
    }
    if (!is.null(lab))
      pl <- pl + ggplot2::geom_segment(data = lab, ggplot2::aes(x = .data$x, y = .data$y, xend = .data$lx, yend = .data$ly),
                                       colour = .NEJM_COL$leader, linewidth = .nejm_lw(0.5)) +
        ggplot2::geom_text(data = lab, ggplot2::aes(.data$lx, .data$ly, label = .data$name, hjust = .data$hj),
                           fontface = "italic", size = .nejm_txt(S$small), family = prof$font)
  }
  pl + ggplot2::coord_cartesian(xlim = c(-lim, lim), ylim = c(0, ymax), expand = FALSE, clip = "off") +
    ggplot2::labs(x = xlab, y = ylab %||% expression(bold(-log[10]~P~Value)), title = title) + .nejm_theme(prof)
}
