# panels_cells.R: fl_dotplot, fl_embedding and fl_spatial_map, plus helpers for the panels added with them.
# Adapted from the gcSVD figure code, ~/ELab/CADASIL-principal/analysis (2026-12-22): dotplot from
# figure1_signature/11-principal/53_fig2_scrna_slots.py and helpers/pathway_dotplot.py; embedding from
# helpers/umap_style.py; spatial_map draws the cell fields of 11-principal/minerva/34ag_orion_tissue_fields.py.
# Same rules as figlib/python/figlib/panels/cells.py.

.fl_mix <- function(cols, with, f) {
  m <- grDevices::col2rgb(cols) * (1 - f) + as.vector(grDevices::col2rgb(with)) * f
  grDevices::rgb(m[1, ], m[2, ], m[3, ], maxColorValue = 255)
}

# Colours for any number of levels: the five profile colours, then lighter, then darker versions.
.fl_cat_cols <- function(prof, levels, palette = NULL) {
  if (!is.null(palette)) return(.fl_group_cols(prof, levels, palette))
  base <- .fl_cols(prof, 5)
  all <- c(base, .fl_mix(base, "white", 0.45), .fl_mix(base, "black", 0.4))
  stats::setNames(rep_len(all, length(levels)), levels)
}

# Colour scale: secondary - white - primary, or white - primary.
.fl_cont_scale <- function(prof, diverging, limits, title, palette = NULL, aes = "colour", low = "white") {
  pal <- if (is.null(palette)) c(.fl_col(prof, "primary"), .fl_col(prof, "secondary")) else unlist(palette)
  cols <- if (diverging) c(pal[[2]], "white", pal[[1]]) else c(if (low == "white") low else .fl_mix(pal[[1]], "white", 0.75), pal[[1]])
  ggplot2::scale_colour_gradientn(colours = cols, limits = limits, oob = function(x, range, ...)
    pmin(pmax(x, range[1]), range[2]), name = title, aesthetics = aes)
}

# Point size for a dot whose diameter is `f` times the text size (R circles fill 3/4 of their size).
.fl_dot <- function(prof, f) f * prof$base_size / ggplot2::.pt / 0.75

.fl_size_breaks <- function(v) {
  top <- max(v, na.rm = TRUE)
  b <- pretty(c(0, top), 4); b <- b[b > 0 & b <= top]
  if (length(b) > 3) b <- b[seq_along(b) %% 2 == 0]
  if (length(b)) b else top
}

.fl_masked <- function(n, min_cell) {
  hide <- !is.null(min_cell) & n > 0 & n < (min_cell %||% 0)
  list(text = ifelse(hide, paste0("<", min_cell), format(n, big.mark = ",", trim = TRUE)),
       drawn = ifelse(hide, min_cell %||% 0, n), hidden = hide)
}

.fl_blank <- function() ggplot2::theme(
  axis.line = ggplot2::element_blank(), axis.ticks = ggplot2::element_blank(),
  axis.text.x = ggplot2::element_blank(), axis.text.y = ggplot2::element_blank())

.fl_key <- function(prof) ggplot2::theme(
  legend.key.height = grid::unit(prof$base_size * 1.3, "pt"),
  legend.key.width = grid::unit(prof$base_size * 0.7, "pt"))

.fl_need <- function(data, cols, panel) {
  miss <- setdiff(cols, names(data))
  if (length(miss)) stop(sprintf("%s: no column %s", panel, paste(miss, collapse = ", ")), call. = FALSE)
}

#' Dots at x (groups, or a number such as fold enrichment) by y; area = size, colour = color.
#' Dots with `sig` < alpha get a dark outline.
fl_dotplot <- function(data, x = "x", y = "y", size = "size", color = "color", sig = NULL, alpha = 0.05,
                       diverging = TRUE, size_title = "", color_title = "", journal = NULL,
                       palette = NULL, xlab = NULL, ylab = NULL, title = NULL) {
  prof <- fl_journal(journal)
  .fl_need(data, c(x, y, size, color, sig), "fl_dotplot")
  d <- data[stats::complete.cases(data[, c(x, y, size, color)]), ]
  numeric_x <- is.numeric(d[[x]])
  g <- data.frame(y = factor(as.character(d[[y]]), levels = rev(.fl_levels(d[[y]]))),
                  size = as.numeric(d[[size]]), col = as.numeric(d[[color]]),
                  sig = if (is.null(sig)) FALSE else !is.na(d[[sig]]) & d[[sig]] < alpha)
  g$x <- if (numeric_x) d[[x]] else factor(as.character(d[[x]]), levels = .fl_levels(d[[x]]))
  lim <- if (diverging) c(-1, 1) * max(abs(g$col)) else c(min(0, g$col), max(g$col))
  p <- ggplot2::ggplot(g, ggplot2::aes(.data$x, .data$y)) +
    ggplot2::geom_point(ggplot2::aes(size = .data$size, fill = .data$col, colour = .data$sig),
                        shape = 21, stroke = .fl_lw(prof, 0.9)) +
    ggplot2::scale_size_area(max_size = .fl_dot(prof, 1.1), breaks = .fl_size_breaks(g$size),
                             name = size_title) +
    ggplot2::scale_colour_manual(values = c(`TRUE` = "black", `FALSE` = .fl_col(prof, "light_neutral")),
                                 guide = "none") +
    .fl_cont_scale(prof, diverging, lim, color_title, palette, "fill") +
    ggplot2::guides(size = ggplot2::guide_legend(order = 1, override.aes = list(
      fill = .fl_col(prof, "neutral"), colour = .fl_col(prof, "neutral"))))
  if (numeric_x) p <- p + ggplot2::scale_x_continuous(expand = ggplot2::expansion(mult = 0.12))
  p <- .fl_finish(p, prof, xlab, ylab, title) + .fl_key(prof) + ggplot2::theme(legend.position = "right")
  if (!numeric_x) p <- p + ggplot2::theme(axis.text.x = ggplot2::element_text(angle = 45, hjust = 1, vjust = 1))
  p
}

# Shared layer: grey cells first, then the coloured ones.
.fl_points <- function(prof, d, color, point_size, palette, label, color_title, default) {
  size <- point_size %||% .fl_dot(prof, default)
  pts <- function(...) ggplot2::geom_point(..., size = size, stroke = 0)
  grey <- .fl_mix(.fl_col(prof, "neutral"), "white", 0.6)
  p <- ggplot2::ggplot(d, ggplot2::aes(.data$x, .data$y))
  if (is.null(color)) return(p + pts(colour = .fl_col(prof, "neutral")))
  if (is.numeric(d$col)) {
    signed <- min(d$col, na.rm = TRUE) < 0
    on <- is.finite(d$col) & (signed | d$col > 0)
    p <- p + pts(data = d[!on, ], colour = grey)
    f <- d[on, ]
    if (!nrow(f)) return(p)
    f <- f[order(abs(f$col)), ]                       # highest values on top
    lim <- if (signed) c(-1, 1) * unname(stats::quantile(abs(f$col), 0.9)) else
      unname(stats::quantile(f$col, c(0.1, 0.9)))
    if (lim[2] <= lim[1]) lim[2] <- lim[1] + 1e-9
    return(p + pts(data = f, ggplot2::aes(colour = .data$col)) +
             .fl_cont_scale(prof, signed, lim, color_title, palette, low = "tint"))
  }
  lv <- .fl_levels(d$col)
  p <- p + pts(data = d[is.na(d$col), ], colour = grey)
  f <- d[!is.na(d$col), ]
  f$col <- factor(as.character(f$col), levels = lv)
  f <- f[order(stats::ave(seq_len(nrow(f)), f$col, FUN = function(i) seq_along(i) / length(i))), ]  # interleave groups
  p <- p + pts(data = f, ggplot2::aes(colour = .data$col)) +
    ggplot2::scale_colour_manual(values = .fl_cat_cols(prof, lv, palette), name = color_title,
                                 guide = if (label) "none" else ggplot2::guide_legend(
                                   override.aes = list(size = .fl_dot(prof, 0.7))))
  if (label) {
    mid <- stats::aggregate(cbind(x, y) ~ col, data = f, FUN = stats::median)
    off <- expand.grid(a = seq(0, 2 * pi, length.out = 9)[-9], i = seq_len(nrow(mid)))
    r <- 0.004 * max(diff(range(d$x)), diff(range(d$y)))
    halo <- data.frame(x = mid$x[off$i] + r * cos(off$a), y = mid$y[off$i] + r * sin(off$a), col = mid$col[off$i])
    txt <- function(dat, colour) ggplot2::geom_text(data = dat, ggplot2::aes(label = .data$col), colour = colour,
                                                    size = .fl_txt(prof), family = prof$font)
    p <- p + txt(halo, "white") + txt(mid, "black")
  }
  p
}

.fl_xy <- function(data, x, y, color, panel) {
  .fl_need(data, c(x, y, color), panel)
  d <- data.frame(x = data[[x]], y = data[[y]])
  if (!is.null(color)) d$col <- data[[color]]
  d[is.finite(d$x) & is.finite(d$y), , drop = FALSE]
}

#' Cells in two dimensions, coloured by a group (named on the cluster) or a number.
fl_embedding <- function(data, x = "umap1", y = "umap2", color = NULL, label = TRUE, point_size = NULL,
                         color_title = "", journal = NULL, palette = NULL, xlab = "UMAP 1",
                         ylab = "UMAP 2", title = NULL) {
  prof <- fl_journal(journal)
  d <- .fl_xy(data, x, y, color, "fl_embedding")
  p <- .fl_points(prof, d, color, point_size, palette, label, color_title, 0.2) + ggplot2::coord_equal()
  .fl_finish(p, prof, xlab, ylab, title) + .fl_blank() + .fl_key(prof) +
    ggplot2::theme(legend.position = "right")
}

#' Cells at their tissue position, x and y on one scale. scale_bar is a length in units of x.
fl_spatial_map <- function(data, x = "x", y = "y", color = NULL, scale_bar = NULL, unit = "\u00b5m",
                           flip_y = TRUE, point_size = NULL, color_title = "", journal = NULL,
                           palette = NULL, xlab = NULL, ylab = NULL, title = NULL) {
  prof <- fl_journal(journal)
  d <- .fl_xy(data, x, y, color, "fl_spatial_map")
  p <- .fl_points(prof, d, color, point_size, palette, FALSE, color_title, 0.3)
  xr <- range(d$x); yr <- range(d$y)
  pad <- 0.02 * max(diff(xr), diff(yr))
  yl <- yr + c(-pad, pad)
  if (!is.null(scale_bar)) {
    yb <- if (flip_y) yr[2] + 2.5 * pad else yr[1] - 2.5 * pad       # below the map
    p <- p + ggplot2::annotate("segment", x = xr[1], xend = xr[1] + scale_bar, y = yb, yend = yb,
                               linewidth = .fl_lw(prof, 2.5)) +
      ggplot2::annotate("text", x = xr[1] + scale_bar + pad, y = yb, label = paste(format(scale_bar), unit),
                        hjust = 0, size = .fl_txt(prof), family = prof$font)
    yl <- c(min(yl[1], yb - 1.5 * pad), max(yl[2], yb + 1.5 * pad))
  }
  p <- p + ggplot2::coord_fixed(xlim = xr + c(-pad, pad), ylim = yl, expand = FALSE)
  if (flip_y) p <- p + ggplot2::scale_y_reverse()
  .fl_finish(p, prof, xlab, ylab, title) + .fl_blank() + .fl_key(prof) +
    ggplot2::theme(legend.position = "right")
}
