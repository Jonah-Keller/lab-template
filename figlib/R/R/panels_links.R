# panels_links.R: fl_network, fl_upset and fl_sankey.
# Adapted from the gcSVD figure code, ~/ELab/CADASIL-principal/analysis/figure1_signature (2026-12-22):
# 03-biological-annotation/ppi_helpers/ppi_network_plots.py, 11-principal/90_ismms_run_cohort_upset.py and
# 03-biological-annotation/10_tf_hierarchy.py (_draw_ribbon).
# Same rules as figlib/python/figlib/panels/links.py.

#' Links between named nodes. `nodes` (one row per node) sets the order, colour, size and, with
#' layout = "xy", the position (columns x and y).
fl_network <- function(data, source = "source", target = "target", weight = NULL, nodes = NULL,
                       node = "node", node_color = NULL, node_size = NULL, layout = "circle",
                       color_title = "", journal = NULL, palette = NULL, xlab = NULL, ylab = NULL,
                       title = NULL) {
  prof <- fl_journal(journal)
  .fl_need(data, c(source, target, weight), "fl_network")
  e <- data[!is.na(data[[source]]) & !is.na(data[[target]]), ]
  from <- as.character(e[[source]]); to <- as.character(e[[target]])
  if (is.null(nodes)) nodes <- stats::setNames(data.frame(unique(as.vector(rbind(from, to)))), node)
  .fl_need(nodes, c(node, node_color, node_size, if (layout == "xy") c("x", "y")), "fl_network nodes")
  ids <- as.character(nodes[[node]]); n <- length(ids)
  unknown <- setdiff(c(from, to), ids)
  if (length(unknown)) stop(sprintf("network: %d linked node(s) are not in `nodes`", length(unknown)), call. = FALSE)
  if (layout == "circle") {
    a <- pi / 2 - 2 * pi * (seq_len(n) - 1) / n          # clockwise from the top
    v <- data.frame(id = ids, x = cos(a), y = sin(a))
  } else if (layout == "xy") {
    half <- max(diff(range(nodes$x)), diff(range(nodes$y))) / 2
    if (half == 0) half <- 1
    v <- data.frame(id = ids, x = (nodes$x - mean(range(nodes$x))) / half,
                    y = (nodes$y - mean(range(nodes$y))) / half)
  } else stop('network: layout must be "circle" or "xy"', call. = FALSE)
  v$size <- if (is.null(node_size)) as.numeric(table(factor(c(from, to), levels = ids))) else nodes[[node_size]]
  v$size <- pmax(ifelse(is.na(v$size), 0, v$size), 0.12 * max(v$size, na.rm = TRUE))
  i <- match(from, ids); j <- match(to, ids)
  w <- if (is.null(weight)) rep(1, nrow(e)) else as.numeric(e[[weight]])
  l <- data.frame(x = v$x[i], y = v$y[i], xend = v$x[j], yend = v$y[j],
                  lw = .fl_lw(prof) * (0.5 + 2 * w / max(w, 1e-12)))
  p <- ggplot2::ggplot(v, ggplot2::aes(.data$x, .data$y)) +
    ggplot2::geom_segment(data = l, ggplot2::aes(xend = .data$xend, yend = .data$yend, linewidth = .data$lw),
                          colour = .fl_col(prof, "neutral"), alpha = 0.45) +
    ggplot2::scale_linewidth_identity() + ggplot2::scale_size_area(max_size = .fl_dot(prof, 1.3), guide = "none")
  ring <- function(...) ggplot2::geom_point(..., shape = 21, colour = "white", stroke = .fl_lw(prof))
  legend_at <- "none"
  if (is.null(node_color)) {
    p <- p + ring(ggplot2::aes(size = .data$size), fill = if (is.null(palette)) .fl_col(prof, "primary") else unlist(palette)[[1]])
  } else {
    p$data$col <- nodes[[node_color]]
    if (is.numeric(p$data$col)) {
      p <- p + ring(ggplot2::aes(size = .data$size, fill = .data$col)) +
        .fl_cont_scale(prof, TRUE, c(-1, 1) * max(abs(p$data$col), na.rm = TRUE), color_title, palette, "fill")
      legend_at <- "right"
    } else {
      lv <- .fl_levels(p$data$col)
      p$data$col <- factor(as.character(p$data$col), levels = lv)
      p <- p + ring(ggplot2::aes(size = .data$size, fill = .data$col)) +
        ggplot2::scale_fill_manual(values = .fl_cat_cols(prof, lv, palette), name = color_title,
                                   na.value = .fl_col(prof, "neutral"), guide = ggplot2::guide_legend(
                                     override.aes = list(size = .fl_dot(prof, 0.7))))
      legend_at <- "bottom"
    }
  }
  t <- v
  if (layout == "circle") {
    left <- t$x < -1e-9
    ang <- atan2(t$y, t$x) * 180 / pi
    t$ang <- ifelse(left, ang + 180, ang); t$h <- ifelse(left, 1, 0); t$v <- 0.5
    t$x <- t$x * 1.1; t$y <- t$y * 1.1
    lim <- 1.4
  } else {
    t$ang <- 0; t$h <- 0.5; t$v <- 0; t$y <- t$y + 0.06
    lim <- 1.15
  }
  p <- p + ggplot2::geom_text(data = t, ggplot2::aes(label = .data$id, angle = .data$ang, hjust = .data$h,
                                                     vjust = .data$v),
                              size = .fl_txt(prof, prof$base_size * 0.9), family = prof$font) +
    ggplot2::coord_equal(xlim = c(-lim, lim), ylim = c(-lim, lim), expand = FALSE)
  .fl_finish(p, prof, xlab, ylab, title) + .fl_blank() + .fl_key(prof) +
    ggplot2::theme(legend.position = legend_at)
}

# Rows per exact combination of sets, largest first (ties in set order).
.fl_combinations <- function(data, sets) {
  m <- as.data.frame(lapply(data[sets], function(v) as.integer(!is.na(v) & v > 0)), check.names = FALSE)
  m <- m[rowSums(m) > 0, , drop = FALSE]
  key <- do.call(paste0, unname(m))
  n <- table(key)
  out <- m[match(names(n), key), , drop = FALSE]
  out$n <- as.integer(n)
  out <- out[order(-out$n, names(n), decreasing = c(FALSE, TRUE), method = "radix"), , drop = FALSE]
  rownames(out) <- NULL
  out
}

#' Bars = rows in exactly that combination of sets; dots below show the combination.
fl_upset <- function(data, sets = NULL, n_max = 15, min_cell = NULL, journal = NULL, palette = NULL,
                     xlab = NULL, ylab = "Count", title = NULL) {
  prof <- fl_journal(journal)
  if (is.null(sets)) sets <- names(data)[vapply(data, function(v) all(v[!is.na(v)] %in% c(0, 1)), logical(1))]
  sets <- as.character(unlist(sets))
  .fl_need(data, sets, "fl_upset")
  co <- .fl_combinations(data, sets)
  if (nrow(co) > n_max) {
    warning(sprintf("upset: %d smaller combinations are not shown (n_max=%d)", nrow(co) - n_max, n_max), call. = FALSE)
    co <- co[seq_len(n_max), ]
  }
  m <- .fl_masked(co$n, min_cell)
  col <- if (is.null(palette)) .fl_col(prof, "primary") else unlist(palette)[[1]]
  top <- max(m$drawn); k <- nrow(co); step <- 0.13 * top; ns <- length(sets)
  ys <- stats::setNames(-step * (seq_len(ns) - 0.1), sets)
  bars <- data.frame(x = seq_len(k), y = m$drawn, text = m$text,
                     fill = ifelse(m$hidden, .fl_mix(col, "white", 0.6), col))
  dots <- data.frame(x = rep(seq_len(k), ns), y = rep(unname(ys), each = k),
                     on = unlist(co[sets], use.names = FALSE) == 1)
  dots$col <- ifelse(dots$on, "black", .fl_col(prof, "light_neutral"))
  on <- dots[dots$on, ]
  bar <- stats::aggregate(y ~ x, data = on, FUN = min); names(bar)[2] <- "lo"
  bar$hi <- stats::aggregate(y ~ x, data = on, FUN = max)$y
  ticks <- pretty(c(0, top), 4); ticks <- ticks[ticks >= 0 & ticks <= top & ticks == round(ticks)]
  p <- ggplot2::ggplot(bars, ggplot2::aes(.data$x, .data$y)) +
    ggplot2::geom_col(ggplot2::aes(fill = .data$fill), width = 0.65) +
    ggplot2::geom_text(ggplot2::aes(label = .data$text), vjust = -0.4, size = .fl_txt(prof), family = prof$font) +
    ggplot2::geom_point(data = dots, ggplot2::aes(colour = .data$col), size = .fl_dot(prof, 0.7), stroke = 0) +
    ggplot2::geom_segment(data = bar, ggplot2::aes(x = .data$x, xend = .data$x, y = .data$lo, yend = .data$hi),
                          linewidth = .fl_lw(prof, 1.5)) +
    ggplot2::annotate("segment", x = 0.3, xend = 0.3, y = 0, yend = top, linewidth = .fl_lw(prof)) +
    ggplot2::annotate("segment", x = 0.3, xend = 0.3 - 0.008 * k, y = ticks, yend = ticks, linewidth = .fl_lw(prof)) +
    ggplot2::scale_fill_identity() + ggplot2::scale_colour_identity() +
    ggplot2::scale_y_continuous(breaks = c(ticks, unname(ys)), labels = c(format(ticks, big.mark = ",", trim = TRUE), sets)) +
    ggplot2::coord_cartesian(xlim = c(0.3, k + 0.7), ylim = c(-step * (ns + 0.4), top * 1.12),
                             expand = FALSE, clip = "off")
  .fl_finish(p, prof, xlab, ylab, title) +
    ggplot2::theme(axis.line = ggplot2::element_blank(), axis.ticks = ggplot2::element_blank(),
                   axis.text.x = ggplot2::element_blank(),
                   axis.text.y = ggplot2::element_text(margin = ggplot2::margin(r = prof$base_size * 0.7)),
                   axis.title.y = ggplot2::element_text(hjust = (top / 2 + step * (ns + 0.4)) / (top * 1.12 + step * (ns + 0.4))))
}

#' Flows between consecutive `stages`; ribbons take the colour of the group they leave.
fl_sankey <- function(data, stages = c("source", "target"), value = "value", show_n = TRUE,
                      min_cell = NULL, journal = NULL, palette = NULL, xlab = NULL, ylab = NULL,
                      title = NULL) {
  prof <- fl_journal(journal)
  stages <- as.character(unlist(stages))
  if (length(stages) < 2) stop("sankey: give at least two stages", call. = FALSE)
  .fl_need(data, c(stages, value), "fl_sankey")
  d <- data[stats::complete.cases(data[, c(stages, value)]), ]
  lv <- lapply(stages, function(s) .fl_levels(d[[s]]))
  cols <- .fl_cat_cols(prof, unique(unlist(lv)), palette)
  ns <- length(stages)
  fac <- function(i) factor(as.character(d[[stages[i]]]), levels = lv[[i]])
  links <- lapply(seq_len(ns - 1), function(i) {
    t <- tapply(d[[value]], list(fac(i), fac(i + 1)), sum)
    t[is.na(t)] <- 0
    matrix(.fl_masked(as.vector(t), min_cell)$drawn, nrow(t), dimnames = dimnames(t))
  })
  h <- lapply(seq_len(ns), function(i) pmax(if (i < ns) rowSums(links[[i]]) else 0,
                                            if (i > 1) colSums(links[[i - 1]]) else 0))
  total <- max(vapply(h, sum, 0)); gap <- 0.06 * total; wide <- 0.05
  full <- vapply(h, function(v) sum(v) + gap * (length(v) - 1), 0)
  tallest <- max(full)
  top <- lapply(seq_len(ns), function(i)
    tallest - (tallest - full[i]) / 2 - c(0, cumsum(h[[i]] + gap)[-length(h[[i]])]))
  box <- do.call(rbind, lapply(seq_len(ns), function(i) {
    n <- as.vector(tapply(d[[value]], fac(i), sum))
    data.frame(i = i, name = lv[[i]], y1 = top[[i]], y0 = top[[i]] - h[[i]], n = .fl_masked(n, min_cell)$text)
  }))
  box$text <- if (show_n) paste0(box$name, "\n", box$n) else box$name
  box$x <- ifelse(box$i == 1, box$i - wide - 0.03, box$i + wide + 0.03)
  box$h <- ifelse(box$i == 1, 1, 0)
  t <- seq(0, 1, length.out = 60); ease <- 3 * t^2 - 2 * t^3
  rib <- list()
  for (i in seq_len(ns - 1)) {
    ul <- top[[i]]; ur <- top[[i + 1]]
    for (a in seq_along(lv[[i]])) for (b in seq_along(lv[[i + 1]])) {
      v <- links[[i]][a, b]
      if (v <= 0) next
      y <- ul[a] + (ur[b] - ul[a]) * ease
      rib[[length(rib) + 1]] <- data.frame(id = length(rib) + 1, x = i + wide + t * (1 - 2 * wide), y1 = y,
                                           y0 = y - v, col = lv[[i]][a])
      ul[a] <- ul[a] - v; ur[b] <- ur[b] - v
    }
  }
  p <- ggplot2::ggplot() +
    ggplot2::geom_ribbon(data = do.call(rbind, rib), ggplot2::aes(.data$x, ymin = .data$y0, ymax = .data$y1,
                         group = .data$id, fill = .data$col), alpha = 0.35) +
    ggplot2::geom_rect(data = box, ggplot2::aes(xmin = .data$i - wide, xmax = .data$i + wide, ymin = .data$y0,
                                                ymax = .data$y1, fill = .data$name)) +
    ggplot2::geom_text(data = box, ggplot2::aes(.data$x, (.data$y0 + .data$y1) / 2, label = .data$text,
                                                hjust = .data$h),
                       size = .fl_txt(prof), family = prof$font, lineheight = 0.95) +
    ggplot2::annotate("text", x = seq_len(ns), y = tallest + 0.03 * total, label = stages, vjust = 0,
                      fontface = "bold", size = .fl_txt(prof), family = prof$font) +
    ggplot2::scale_fill_manual(values = cols, guide = "none") +
    ggplot2::coord_cartesian(xlim = c(0.55, ns + 0.45), ylim = c(-0.02 * total, tallest + 0.12 * total),
                             expand = FALSE, clip = "off")
  .fl_finish(p, prof, xlab, ylab, title) + .fl_blank()
}
