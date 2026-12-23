# panels_ranked.R: fl_lollipop and fl_manhattan.
# Adapted from the gcSVD figure code, ~/ELab/CADASIL-principal/analysis (2026-12-22): lollipop from
# figure2_brain_corroboration/02-scrnaseq/18_figure3_local.R; manhattan from ukb/04_gwas_mr/03_visualize_gwas.py.
# Same rules as figlib/python/figlib/panels/ranked.py.

#' One stem per label from 0 to `value`, largest on top. Filled = sig < alpha, open = not.
fl_lollipop <- function(data, label = "label", value = "value", size = NULL, sig = NULL, alpha = 0.05,
                        sort = TRUE, size_title = "", journal = NULL, palette = NULL, xlab = NULL,
                        ylab = NULL, title = NULL) {
  prof <- fl_journal(journal)
  .fl_need(data, c(label, value, size, sig), "fl_lollipop")
  d <- data[!is.na(data[[label]]) & is.finite(data[[value]]), ]
  d <- if (sort) d[order(d[[value]]), ] else d[rev(seq_len(nrow(d))), ]
  cols <- if (is.null(palette)) c(.fl_col(prof, "primary"), .fl_col(prof, "secondary")) else unlist(palette)
  g <- data.frame(y = seq_len(nrow(d)), v = d[[value]])
  g$col <- ifelse(g$v >= 0, cols[[1]], cols[[2]])
  on <- if (is.null(sig)) rep(TRUE, nrow(d)) else !is.na(d[[sig]]) & d[[sig]] < alpha
  g$fill <- ifelse(on, g$col, "white")
  p <- ggplot2::ggplot(g, ggplot2::aes(.data$v, .data$y)) +
    ggplot2::geom_segment(ggplot2::aes(x = 0, xend = .data$v, yend = .data$y, colour = .data$col),
                          linewidth = .fl_lw(prof, 1.5)) +
    ggplot2::geom_vline(xintercept = 0, linewidth = .fl_lw(prof)) +
    ggplot2::scale_colour_identity() + ggplot2::scale_fill_identity() +
    ggplot2::scale_x_continuous(expand = ggplot2::expansion(mult = 0.1)) +
    ggplot2::scale_y_continuous(breaks = g$y, labels = as.character(d[[label]]),
                                limits = c(0.3, nrow(g) + 0.7), expand = c(0, 0))
  if (is.null(size)) {
    p <- p + ggplot2::geom_point(ggplot2::aes(colour = .data$col, fill = .data$fill), shape = 21,
                                 size = .fl_dot(prof, 0.7), stroke = .fl_lw(prof, 1.2))
  } else {
    p$data$size <- as.numeric(d[[size]])
    p <- p + ggplot2::geom_point(ggplot2::aes(colour = .data$col, fill = .data$fill, size = .data$size),
                                 shape = 21, stroke = .fl_lw(prof, 1.2)) +
      ggplot2::scale_size_area(max_size = .fl_dot(prof, 1.0), name = size_title,
                               breaks = .fl_size_breaks(p$data$size)) +
      ggplot2::guides(size = ggplot2::guide_legend(override.aes = list(
        fill = .fl_col(prof, "neutral"), colour = .fl_col(prof, "neutral"))))
  }
  .fl_finish(p, prof, xlab, ylab, title) + .fl_key(prof) + ggplot2::theme(legend.position = "right")
}

.fl_chrom_order <- function(v) {
  s <- sub("^chr", "", as.character(v))
  u <- unique(s)
  num <- suppressWarnings(as.numeric(u))
  other <- c(X = 1001, Y = 1002, M = 1003, MT = 1003)[toupper(u)]
  rank <- ifelse(!is.na(num), num, ifelse(is.na(other), 2000, other))
  list(chrom = s, order = u[order(rank, u)])
}

# The most significant named hit of each locus: hits within clump_mb of a kept hit are dropped.
.fl_top_loci <- function(d, gws, clump_mb) {
  h <- d[d$p < gws & !is.na(d$lab) & nzchar(trimws(d$lab)), ]
  h <- h[order(h$p), ]
  keep <- integer(0)
  for (i in seq_len(nrow(h)))
    if (!any(h$chrom[keep] == h$chrom[i] & abs(h$pos[keep] - h$pos[i]) < clump_mb * 1e6)) keep <- c(keep, i)
  h[keep, ]
}

#' -log10 P along the genome; `pos` in base pairs. Dashed line = gws, dotted = suggestive.
fl_manhattan <- function(data, chrom = "chrom", pos = "pos", p = "p", label = NULL, gws = 5e-8,
                         suggestive = 1e-5, cap = 30, clump_mb = 5, journal = NULL, palette = NULL,
                         xlab = "Chromosome", ylab = NULL, title = NULL) {
  prof <- fl_journal(journal)
  .fl_need(data, c(chrom, pos, p, label), "fl_manhattan")
  o <- .fl_chrom_order(data[[chrom]])
  d <- data.frame(chrom = o$chrom, pos = as.numeric(data[[pos]]), p = as.numeric(data[[p]]),
                  lab = if (is.null(label)) NA_character_ else as.character(data[[label]]))
  d <- d[!is.na(data[[chrom]]) & is.finite(d$pos) & !is.na(d$p), ]
  ord <- o$order[o$order %in% d$chrom]
  len <- tapply(d$pos, factor(d$chrom, levels = ord), max)
  start <- stats::setNames(c(0, cumsum(len)[-length(len)]), ord)
  total <- sum(len)
  d$x <- start[d$chrom] + d$pos
  d$y <- -log10(pmax(d$p, 10^-cap))
  base <- .fl_col(prof, "secondary")
  two <- if (is.null(palette)) c(base, .fl_mix(base, "white", 0.45)) else unlist(palette)[1:2]
  d$col <- two[(match(d$chrom, ord) - 1) %% 2 + 1]
  mid <- start + len / 2
  show <- logical(length(mid)); last <- -Inf          # leave out names that would touch the previous one
  for (i in seq_along(mid)) if (mid[i] - last >= 0.026 * total) { show[i] <- TRUE; last <- mid[i] }
  top <- max(d$y, if (is.null(gws)) 0 else -log10(gws)) * 1.15
  line <- function(t, type) if (is.null(t)) NULL else ggplot2::geom_hline(
    yintercept = -log10(t), linetype = type, linewidth = .fl_lw(prof, 0.8), colour = .fl_col(prof, "neutral"))
  g <- ggplot2::ggplot(d, ggplot2::aes(.data$x, .data$y)) + line(gws, "dashed") + line(suggestive, "dotted") +
    ggplot2::geom_point(ggplot2::aes(colour = .data$col), size = .fl_dot(prof, 0.25), stroke = 0) +
    ggplot2::scale_colour_identity() +
    ggplot2::scale_x_continuous(breaks = unname(mid[show]), labels = ord[show], limits = c(-0.01, 1.01) * total,
                                expand = c(0, 0)) +
    ggplot2::scale_y_continuous(limits = c(0, top), expand = c(0, 0))
  if (!is.null(label) && !is.null(gws)) {
    lab <- .fl_top_loci(d, gws, clump_mb)
    if (nrow(lab) && requireNamespace("ggrepel", quietly = TRUE)) {
      g <- g + ggrepel::geom_text_repel(data = lab, ggplot2::aes(label = .data$lab), size = .fl_txt(prof),
                                        family = prof$font, direction = "y", nudge_y = 0.03 * top, seed = 42,
                                        max.overlaps = Inf, segment.size = .fl_lw(prof, 0.6))
    } else if (nrow(lab)) {
      g <- g + ggplot2::geom_text(data = lab, ggplot2::aes(label = .data$lab), size = .fl_txt(prof),
                                  family = prof$font, vjust = -0.6)
    }
  }
  .fl_finish(g, prof, xlab, ylab %||% .fl_nlog10_lab(prof), title)
}
