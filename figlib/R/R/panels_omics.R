# panels_omics.R: fl_volcano and fl_heatmap.
# Adapted from ~/KundishoraLab/figure-templates/R/figkit.R (fk_volcano, fk_heatmap; 2026-12-03)
# and ~/ELab/Faeron/vendor/biome-lib/panels.R (panel_heatmap; 2026-12-03).

.fl_nlog10_lab <- function(prof) {
  if (identical(prof$p_format, "jns")) "−log10 p" else "−log10 P"
}

#' Volcano plot. thresholds = c(significance threshold, |effect| threshold).
#' Significance uses `fdr` when given, else `p`; the y axis is always -log10(p).
fl_volcano <- function(data, effect = "effect", p = "p", label = NULL, fdr = NULL, n_label = 10,
                       thresholds = c(0.05, 1), journal = NULL, palette = NULL,
                       xlab = "log2 fold change", ylab = NULL, title = NULL) {
  prof <- fl_journal(journal)
  d <- data.frame(eff = as.numeric(data[[effect]]), p = as.numeric(data[[p]]))
  d$q <- if (is.null(fdr)) d$p else as.numeric(data[[fdr]])
  d$lab <- if (is.null(label)) NA_character_ else as.character(data[[label]])
  d <- d[is.finite(d$eff) & is.finite(d$p), ]
  floor_p <- min(d$p[d$p > 0], 1) * 0.5
  d$nlp <- -log10(pmax(d$p, floor_p))
  d$dir <- ifelse(d$q < thresholds[1] & abs(d$eff) >= thresholds[2],
                  ifelse(d$eff > 0, "Up", "Down"), "NS")
  d$dir <- factor(d$dir, levels = c("Down", "NS", "Up"))
  cols <- if (!is.null(palette)) unlist(palette)[1:2] else .fl_cols(prof, 2)
  cols <- c(Up = cols[[1]], Down = cols[[2]], NS = .fl_col(prof, "neutral"))
  sym <- max(abs(d$eff)) * 1.05
  lw <- .fl_lw(prof)
  d <- d[order(d$dir != "NS"), ]  # significant points drawn on top
  p_out <- ggplot2::ggplot(d, ggplot2::aes(.data$eff, .data$nlp, colour = .data$dir)) +
    ggplot2::geom_point(size = prof$point_size * 0.5, alpha = 0.8, stroke = 0) +
    ggplot2::geom_vline(xintercept = c(-1, 1) * thresholds[2], linetype = "dashed", linewidth = lw,
                        colour = .fl_col(prof, "neutral")) +
    ggplot2::scale_colour_manual(values = cols, guide = "none") +
    ggplot2::scale_x_continuous(limits = c(-sym, sym))
  if (is.null(fdr)) p_out <- p_out +
    ggplot2::geom_hline(yintercept = -log10(thresholds[1]), linetype = "dashed", linewidth = lw,
                        colour = .fl_col(prof, "neutral"))
  if (!is.null(label) && n_label > 0) {
    sig <- d[d$dir != "NS", ]
    lab <- utils::head(sig[order(sig$p), ], n_label)
    if (nrow(lab)) {
      if (requireNamespace("ggrepel", quietly = TRUE)) {
        p_out <- p_out + ggrepel::geom_text_repel(
          data = lab, ggplot2::aes(label = .data$lab), size = .fl_txt(prof, prof$base_size - 1),
          family = prof$font, max.overlaps = Inf, min.segment.length = 0, seed = 42,
          segment.size = lw * 0.6, show.legend = FALSE)
      } else {
        p_out <- p_out + ggplot2::geom_text(data = lab, ggplot2::aes(label = .data$lab),
                                            size = .fl_txt(prof, prof$base_size - 1), vjust = -0.6,
                                            family = prof$font, check_overlap = TRUE,
                                            show.legend = FALSE)
      }
    }
  }
  .fl_finish(p_out, prof, xlab, ylab %||% .fl_nlog10_lab(prof), title)
}

#' Heatmap of a numeric matrix (or a data frame whose first non-numeric column holds row names).
fl_heatmap <- function(matrix, cluster_rows = TRUE, cluster_cols = TRUE, diverging = TRUE,
                       journal = NULL, palette = NULL, xlab = NULL, ylab = NULL, title = NULL,
                       legend_title = NULL) {
  prof <- fl_journal(journal)
  m <- matrix
  if (is.data.frame(m)) {
    num <- vapply(m, is.numeric, logical(1))
    rn <- if (!all(num)) as.character(m[[which(!num)[1]]]) else rownames(m)
    m <- as.matrix(m[, num, drop = FALSE]); rownames(m) <- rn
  }
  if (is.null(rownames(m))) rownames(m) <- paste0("R", seq_len(nrow(m)))
  if (is.null(colnames(m))) colnames(m) <- paste0("C", seq_len(ncol(m)))
  ro <- if (cluster_rows && nrow(m) > 2) stats::hclust(stats::dist(m))$order else seq_len(nrow(m))
  co <- if (cluster_cols && ncol(m) > 2) stats::hclust(stats::dist(t(m)))$order else seq_len(ncol(m))
  m <- m[ro, co, drop = FALSE]
  long <- data.frame(row = factor(rep(rownames(m), times = ncol(m)), levels = rev(rownames(m))),
                     col = factor(rep(colnames(m), each = nrow(m)), levels = colnames(m)),
                     value = as.vector(m))
  hi <- if (!is.null(palette)) unlist(palette)[[1]] else .fl_col(prof, "primary")
  lo <- if (!is.null(palette) && length(palette) > 1) unlist(palette)[[2]] else .fl_col(prof, "secondary")
  mid <- .fl_col(prof, "light_neutral")
  p <- ggplot2::ggplot(long, ggplot2::aes(.data$col, .data$row, fill = .data$value)) +
    ggplot2::geom_tile(colour = mid, linewidth = .fl_lw(prof, 0.3))
  if (diverging) {
    lim <- max(abs(long$value), na.rm = TRUE)
    p <- p + ggplot2::scale_fill_gradient2(low = lo, mid = mid, high = hi, midpoint = 0,
                                           limits = c(-lim, lim), name = legend_title)
  } else {
    p <- p + ggplot2::scale_fill_gradient(low = mid, high = hi, name = legend_title)
  }
  .fl_finish(p, prof, xlab, ylab, title) +
    ggplot2::theme(axis.line = ggplot2::element_blank(), axis.ticks = ggplot2::element_blank(),
                   axis.text.x = ggplot2::element_text(angle = 45, hjust = 1, vjust = 1),
                   axis.text = ggplot2::element_text(size = prof$base_size - 1),
                   legend.key.height = grid::unit(prof$base_size * 1.5, "pt"),
                   legend.key.width = grid::unit(prof$base_size * 0.6, "pt"))
}
