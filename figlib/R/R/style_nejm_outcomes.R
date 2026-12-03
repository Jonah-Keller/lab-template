# style_nejm_outcomes.R: NEJM Grotta bars, CONSORT flow, point estimates and trajectories.
#
# Ported from ~/KundishoraLab/figure-templates/nejm_plots/grotta.py (plot_grotta, mrs_legend) and
# panels.py (grotta_panel), consort.py (Consort, ConsortStyle, Exit; the pre-randomisation trunk),
# estimates.py (plot_point_range, dot_legend, plot_trajectory, band_legend) and panels.py
# (point_range_panel), with the Grotta label width of
# ~/NeuroVERT/Catheter_to_Vessel_Ratio/analysis_v3/figures_nejm/make_figures.py (figure_s4_grotta),
# 2026-12-03.
# Changed: ggplot2 drawings of the same geometry. CONSORT text is wrapped with an average Arial
# character width instead of the kit's measured TextBlock, and only the single-trunk flow (figlib's
# `steps`) is drawn, not the kit's arms or source rows.

.nejm_register("grotta", "~/KundishoraLab/figure-templates/nejm_plots/grotta.py (plot_grotta, mrs_legend) + panels.py (grotta_panel)")
.nejm_register("consort", "~/KundishoraLab/figure-templates/nejm_plots/consort.py (Consort, ConsortStyle, Exit)")
.nejm_register("estimates", "~/KundishoraLab/figure-templates/nejm_plots/estimates.py (plot_point_range, dot_legend)")
.nejm_register("trajectory", "~/KundishoraLab/figure-templates/nejm_plots/estimates.py (plot_trajectory, band_legend)")

# ---- Grotta --------------------------------------------------------------------------------
fl_grotta_nejm <- function(data, group = "group", category = "category", proportion = "proportion",
                           journal = NULL, palette = NULL, xlab = "Proportion of patients (%)",
                           ylab = NULL, title = NULL, legend_title = "Score on the Modified Rankin Scale",
                           value_labels = TRUE) {
  # NEJM Grotta (kit plot_grotta): first group on top, bars 0.55 high, values to one decimal (white
  # on the darker 3/7 of the ramp), dashed connectors joining matching boundaries (right edge too),
  # bold group labels, x 0-100 by 10, and the one-row stepped legend with a bold title above.
  prof <- fl_journal(journal)
  S <- .NEJM_SIZE
  fam <- prof$font
  gl <- .fl_levels(data[[group]])
  cats <- sort(unique(data[[category]]))
  tab <- vapply(cats, function(k) vapply(gl, function(g)
    sum(data[[proportion]][as.character(data[[group]]) == g & data[[category]] == k]), numeric(1)),
    numeric(length(gl)))
  tab <- matrix(tab, nrow = length(gl))
  if (max(rowSums(tab)) <= 1 + 1e-6) tab <- tab * 100
  K <- length(cats); G <- length(gl)
  cols <- if (is.null(palette)) .nejm_ordinal_cols(K) else rep_len(unname(unlist(palette)), K)
  dark_from <- ceiling(K * 4 / 7)
  bh <- 0.55
  ys <- rev(seq_len(G)) - 1
  cum <- t(apply(tab, 1, cumsum)); left <- cum - tab
  seg <- data.frame(g = rep(seq_len(G), K), k = rep(seq_len(K), each = G), xmin = as.vector(left),
                    xmax = as.vector(cum), v = as.vector(tab))
  seg$y <- ys[seg$g]
  seg$cat <- factor(as.character(cats)[seg$k], levels = as.character(cats))
  seg$txt <- ifelse(seg$k >= dark_from + 1, "white", .NEJM_COL$dark_text)
  p <- ggplot2::ggplot(seg) +
    ggplot2::geom_rect(ggplot2::aes(xmin = .data$xmin, xmax = .data$xmax, ymin = .data$y - bh / 2,
                                    ymax = .data$y + bh / 2, fill = .data$cat), colour = NA)
  if (G > 1) {
    con <- do.call(rbind, lapply(seq_len(G - 1), function(g) data.frame(
      x = cum[g, ], xend = cum[g + 1, ], y = ys[g] - bh / 2, yend = ys[g + 1] + bh / 2)))
    p <- p + ggplot2::geom_segment(data = con, ggplot2::aes(x = .data$x, xend = .data$xend, y = .data$y,
                                                            yend = .data$yend),
                                   linewidth = .nejm_lw(S$axes_lw), linetype = "32")
  }
  if (isTRUE(value_labels))
    p <- p + ggplot2::geom_text(data = seg[seg$v > 0, ], ggplot2::aes(x = (.data$xmin + .data$xmax) / 2, y = .data$y,
                                                                    label = sprintf("%.1f", .data$v), colour = .data$txt),
                                size = .nejm_txt(S$small), family = fam) +
      ggplot2::scale_colour_identity()
  p + ggplot2::scale_fill_manual(values = stats::setNames(cols, as.character(cats)), name = legend_title,
                                 guide = ggplot2::guide_legend(nrow = 1, title.position = "top",
                                                               title.hjust = 0.5, label.position = "right")) +
    ggplot2::scale_x_continuous(breaks = seq(0, 100, 10)) +
    ggplot2::scale_y_continuous(breaks = ys, labels = gl) +
    ggplot2::coord_cartesian(xlim = c(0, 100), ylim = c(min(ys) - 0.5 - bh * 0.3, max(ys) + 0.5 + bh * 0.3),
                             expand = FALSE, clip = "off") +
    ggplot2::labs(x = xlab, y = NULL, title = title) + .nejm_theme(prof) +
    ggplot2::theme(axis.line.y = ggplot2::element_blank(), axis.ticks.y = ggplot2::element_blank(),
                   axis.text.y = ggplot2::element_text(face = "bold", size = S$label, margin = ggplot2::margin(r = 6)),
                   legend.position = "top", legend.justification = "center",
                   legend.key.width = grid::unit(S$small * 1.0, "pt"), legend.key.height = grid::unit(S$small * 1.1, "pt"),
                   legend.key.spacing.x = grid::unit(S$small * 0.9, "pt"),
                   legend.text = ggplot2::element_text(size = S$small, margin = ggplot2::margin(l = 2)),
                   legend.title = ggplot2::element_text(size = S$small, face = "bold"))
}

# ---- CONSORT -------------------------------------------------------------------------------
.NEJM_CONSORT <- list(size = 7.2, lw = 0.8, pad_x = 0.08, pad_y = 0.06, min_h = 0.34, gap = 0.13,
                      pre_w = 0.30, pre_exit_w = 0.36, pre_exit_dx = 0.107, trunk = 0.508,
                      char_w = 0.52, line_h = 1.2)

fl_consort_nejm <- function(steps, journal = NULL, palette = NULL, xlab = NULL, ylab = NULL,
                            title = NULL, width_in = NULL, excluded_label = "Excluded") {
  # NEJM CONSORT (kit Consort trunk): count-first centred boxes down a trunk at 0.508 of the width,
  # exclusion boxes to the right (count column hanging, reasons indented), thin dark-grey rules,
  # closed arrows. Returns a ggplot drawn in inches; attr "fl_height_in" is the diagram's height.
  prof <- fl_journal(journal)
  st <- .NEJM_CONSORT
  fam <- prof$font
  if (is.data.frame(steps)) steps <- fl_consort_steps(steps)
  W <- width_in %||% (prof$widths_mm$single / 25.4 - 0.16)
  cw <- st$size * st$char_w / 72; lh <- st$size * st$line_h / 72
  wrap <- function(s, w) strwrap(s, width = max(8, floor((w - 2 * st$pad_x) / cw)))
  fmt <- function(n) format(as.numeric(n), big.mark = ",", trim = TRUE, scientific = FALSE)
  trunk <- st$trunk * W
  boxes <- list(); texts <- list(); arrows <- list(); y <- 0; prev_bottom <- NULL
  for (s in steps) {
    w <- st$pre_w * W
    ln <- wrap(paste(fmt(s$n), s$label), w)
    h <- max(length(ln) * lh + 2 * st$pad_y, st$min_h)
    boxes[[length(boxes) + 1]] <- data.frame(x0 = trunk - w / 2, x1 = trunk + w / 2, y0 = y, y1 = y + h)
    texts[[length(texts) + 1]] <- data.frame(x = trunk, y = y + h / 2 - (length(ln) - 1) * lh / 2 + (seq_along(ln) - 1) * lh,
                                             label = ln, hjust = 0.5)
    if (!is.null(prev_bottom)) arrows[[length(arrows) + 1]] <- data.frame(x = trunk, y = prev_bottom, xend = trunk, yend = y)
    prev_bottom <- y + h; y <- y + h + st$gap
    exc <- s$excluded
    if (length(exc)) {
      w <- st$pre_exit_w * W
      x0 <- min(trunk + st$pre_exit_dx * W, W - w)
      tot <- sum(vapply(exc, function(e) as.numeric(e$n), numeric(1)))
      cnt_w <- max(nchar(vapply(exc, function(e) fmt(e$n), ""))) * cw
      body_w <- w - 2 * st$pad_x - 1.3 * st$size / 72 - cnt_w
      lines <- data.frame(x = x0 + st$pad_x, label = paste(fmt(tot), excluded_label), hjust = 0)
      for (e in exc) {
        rl <- strwrap(e$reason, width = max(8, floor(body_w / cw)))
        cx <- x0 + st$pad_x + 1.3 * st$size / 72 + cnt_w
        # the count (right-aligned in its column) shares a row with the first reason line
        lines <- rbind(lines, data.frame(x = c(cx, rep(cx + cw, length(rl))), label = c(fmt(e$n), rl),
                                         hjust = c(1, rep(0, length(rl)))))
      }
      # rows: header, then per item its wrapped lines (count beside the first)
      rows <- c(1); r <- 1
      for (e in exc) {
        n_l <- length(strwrap(e$reason, width = max(8, floor(body_w / cw))))
        rows <- c(rows, r + 1, r + seq_len(n_l)); r <- r + n_l
      }
      h <- r * lh + 2 * st$pad_y
      boxes[[length(boxes) + 1]] <- data.frame(x0 = x0, x1 = x0 + w, y0 = y, y1 = y + h)
      lines$y <- y + st$pad_y + (rows - 0.5) * lh
      texts[[length(texts) + 1]] <- lines
      arrows[[length(arrows) + 1]] <- data.frame(x = trunk, y = y + h / 2, xend = x0, yend = y + h / 2)
      y <- y + h + st$gap
    }
  }
  H <- y - st$gap
  B <- do.call(rbind, boxes); TX <- do.call(rbind, texts); A <- do.call(rbind, arrows)
  # the trunk continues behind exit boxes: draw trunk arrows first, boxes (white) over them
  p <- ggplot2::ggplot()
  if (!is.null(A))
    p <- p + ggplot2::geom_segment(data = A, ggplot2::aes(x = .data$x, y = .data$y, xend = .data$xend, yend = .data$yend),
                                   linewidth = .nejm_lw(st$lw), colour = "black",
                                   arrow = grid::arrow(length = grid::unit(4, "pt"), type = "closed", angle = 22))
  p <- p + ggplot2::geom_rect(data = B, ggplot2::aes(xmin = .data$x0, xmax = .data$x1, ymin = .data$y0, ymax = .data$y1),
                              fill = "white", colour = .NEJM_COL$edge, linewidth = .nejm_lw(st$lw)) +
    ggplot2::geom_text(data = TX, ggplot2::aes(x = .data$x, y = .data$y, label = .data$label, hjust = .data$hjust),
                       size = .nejm_txt(st$size), family = fam, lineheight = 1) +
    ggplot2::scale_y_reverse() +
    ggplot2::coord_cartesian(xlim = c(0, W), ylim = c(H, 0), expand = FALSE, clip = "off") +
    ggplot2::labs(title = title) + ggplot2::theme_void(base_family = fam) +
    ggplot2::theme(plot.title = ggplot2::element_text(size = .NEJM_SIZE$title, face = "bold", hjust = 0),
                   plot.margin = ggplot2::margin(6, 6, 6, 6))
  attr(p, "fl_height_in") <- H
  p
}

# ---- point estimates -----------------------------------------------------------------------
fl_estimates_nejm <- function(data, label = "label", estimate = "estimate", lower = "lower",
                              upper = "upper", group = NULL, journal = NULL, palette = NULL,
                              xlab = "Estimate (95% CI)", ylab = NULL, title = NULL, ref = NULL,
                              wrap = 10) {
  # NEJM point-range (kit plot_point_range): categories along x with bold wrapped labels, round
  # points with vertical capped CIs, series dodged by 0.2 and keyed by a dot legend above; dashed
  # reference line at `ref` (NEJM-only argument). The estimate axis is vertical: its title is ylab,
  # else xlab.
  prof <- fl_journal(journal)
  S <- .NEJM_SIZE
  cats <- .fl_levels(data[[label]])
  sl <- if (is.null(group)) "Estimate" else .fl_levels(data[[group]])
  cols <- .nejm_cols(palette, sl, .NEJM_POINT_ORDER)
  d <- data.frame(cat = factor(as.character(data[[label]]), levels = cats),
                  s = factor(if (is.null(group)) "Estimate" else as.character(data[[group]]), levels = sl),
                  est = data[[estimate]], lo = data[[lower]], hi = data[[upper]])
  k <- as.integer(d$s); S_n <- length(sl)
  d$x <- as.integer(d$cat) - 1 + (k - 1 - (S_n - 1) / 2) * 0.2
  labs <- vapply(cats, function(z) paste(strwrap(z, wrap), collapse = "\n"), "")
  p <- ggplot2::ggplot(d, ggplot2::aes(.data$x, .data$est, colour = .data$s))
  if (!is.null(ref)) p <- p + ggplot2::geom_hline(yintercept = ref, linewidth = .nejm_lw(1), linetype = "43")
  p <- p + ggplot2::geom_errorbar(ggplot2::aes(ymin = .data$lo, ymax = .data$hi), width = 0.16,
                                  linewidth = .nejm_lw(S$line_lw * 0.9)) +
    ggplot2::geom_point(size = .nejm_txt(S$font * 0.75) * 1.3) +
    ggplot2::scale_colour_manual(values = cols, name = NULL) +
    ggplot2::scale_x_continuous(breaks = seq_along(cats) - 1, labels = labs) +
    ggplot2::coord_cartesian(xlim = c(-0.55, length(cats) - 0.45), expand = TRUE, clip = "off") +
    ggplot2::labs(x = NULL, y = ylab %||% xlab, title = title) + .nejm_theme(prof) +
    ggplot2::theme(axis.ticks.x = ggplot2::element_blank(), axis.line.x = ggplot2::element_line(linewidth = .nejm_lw(S$axes_lw)),
                   axis.text.x = ggplot2::element_text(face = "bold", lineheight = 1.0, margin = ggplot2::margin(t = 6)),
                   legend.position = if (S_n > 1) "top" else "none", legend.justification = "center",
                   legend.key.spacing.x = grid::unit(S$small * 1.5, "pt"))
  p
}

# ---- trajectory ----------------------------------------------------------------------------
fl_trajectory_nejm <- function(data, time = "time", estimate = "estimate", lower = "lower",
                               upper = "upper", group = "group", journal = NULL, palette = NULL,
                               xlab = NULL, ylab = NULL, title = NULL) {
  # NEJM trajectory (kit plot_trajectory): a line over an opaque light band with hairline band
  # edges, the kit's red / teal pairs, and band_legend keys (band with the line through it).
  prof <- fl_journal(journal)
  S <- .NEJM_SIZE
  lv <- if (is.null(group)) "All" else .fl_levels(data[[group]])
  if (is.null(palette)) {
    pairs <- list(c(.NEJM_COL$red, .NEJM_COL$red_band), c(.NEJM_COL$teal, .NEJM_COL$teal_band))
    extra <- unname(unlist(.NEJM_COL[c("orange", "blue", "green", "dark_blue")]))
    pairs <- c(pairs, lapply(extra, function(c) c(c, .nejm_tint(c, 0.55))))
    pairs <- pairs[(seq_along(lv) - 1) %% length(pairs) + 1]
  } else {
    lc <- .nejm_cols(palette, lv)
    pairs <- lapply(lv, function(g) c(lc[[g]], .nejm_tint(lc[[g]], 0.55)))
  }
  line <- stats::setNames(vapply(pairs, `[`, "", 1), lv); band <- stats::setNames(vapply(pairs, `[`, "", 2), lv)
  d <- data.frame(t = data[[time]], est = data[[estimate]], lo = data[[lower]], hi = data[[upper]],
                  g = factor(if (is.null(group)) "All" else as.character(data[[group]]), levels = lv))
  d <- d[order(d$g, d$t), ]
  # hairline band edges in the band colour (one constant-colour layer per group)
  edges <- lapply(lv, function(g) ggplot2::geom_ribbon(
    data = d[d$g == g, ], ggplot2::aes(ymin = .data$lo, ymax = .data$hi), fill = NA, colour = band[[g]],
    linewidth = .nejm_lw(0.6), outline.type = "both", show.legend = FALSE))
  ggplot2::ggplot(d, ggplot2::aes(.data$t, .data$est, group = .data$g)) +
    ggplot2::geom_ribbon(ggplot2::aes(ymin = .data$lo, ymax = .data$hi, fill = .data$g), alpha = 0.9, colour = NA) +
    edges +
    ggplot2::geom_line(ggplot2::aes(colour = .data$g), linewidth = .nejm_lw(S$line_lw * 1.15), lineend = "round") +
    ggplot2::scale_fill_manual(values = band, name = NULL) +
    ggplot2::scale_colour_manual(values = line, name = NULL) +
    ggplot2::labs(x = xlab, y = ylab, title = title) + .nejm_theme(prof) +
    ggplot2::theme(legend.position = if (length(lv) > 1) "inside" else "none",
                   legend.position.inside = c(0, 1), legend.justification = c(0, 1),
                   legend.key.width = grid::unit(S$small * 1.4, "pt"), legend.key.height = grid::unit(S$small * 0.6, "pt"))
}
