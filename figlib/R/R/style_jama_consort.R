# style_jama_consort.R: JAMA cohort flow diagram.
#
# Ported from ~/NeuroVERT/trinetx-cohort-template/analysis/producers/06_efig_consort.R (box sizing
# from line counts, rounded-box and arrow layers), 2026-12-03.
# Changes: boxes come from figlib's linear `steps` (list(label, n, excluded = list(list(reason, n))))
# instead of the study's TriNetX flow; exclusions get a side box reached by an arrow from the trunk
# (the source listed exclusions inside the next box); text sizes are the source's 10.5 / 10 / 8.5 pt
# scaled to the profile base size; the main column moves left of centre to make room for the side
# boxes. Kept: 0-100 canvas, rounded boxes (2.5 mm radius) in the pale blue-grey fill with a grey
# border, bold label over a plain "n = 1,240" line, closed dark-grey arrowheads, line spacing 3.2.

fl_consort_jama <- function(steps, journal = NULL, palette = NULL, xlab = NULL, ylab = NULL,
                            title = NULL, excluded_label = "Excluded") {
  prof <- fl_journal(journal)
  if (is.data.frame(steps)) steps <- fl_consort_steps(steps)
  steps <- unname(steps)
  S <- .FL_JAMA_SIZES; h <- .fl_jama_house(prof); fam <- prof$font
  pt2mm <- 1 / ggplot2::.pt
  sz <- prof$base_size / 10 * c(big = 10.5, n = 10, small = 8.5)
  fmt <- function(x) paste0("n = ", format(as.numeric(x), big.mark = ",", trim = TRUE))
  wrap <- function(s, w) paste(strwrap(s, w), collapse = "\n")
  LS <- S$consort_line_sp
  any_ex <- any(vapply(steps, function(s) length(s$excluded) > 0, logical(1)))
  main_cx <- if (any_ex) 30 else 50; main_w <- if (any_ex) 52 else 56
  side_x0 <- 60; side_w <- 39

  nlines <- function(lines) sum(vapply(lines, function(l) length(strsplit(l[[1]], "\n")[[1]]), 1L))
  boxes <- list(); y <- 100; gap <- 6
  for (i in seq_along(steps)) {
    s <- steps[[i]]
    lines <- list(list(wrap(s$label, 26), "bold", sz[["big"]]), list(fmt(s$n), "plain", sz[["n"]]))
    hb <- max(12, nlines(lines) * LS + 4)
    boxes[[length(boxes) + 1]] <- list(cx = main_cx, top = y, w = main_w, h = hb, lines = lines, main = TRUE)
    y <- y - hb - gap
    ex <- s$excluded
    if (length(ex) && i < length(steps)) {
      tot <- sum(vapply(ex, function(e) as.numeric(e$n), 1))
      el <- c(list(list(sprintf("%s (%s)", excluded_label, fmt(tot)), "bold", sz[["n"]])),
              lapply(ex, function(e) list(wrap(sprintf("%s (%s)", e$reason, fmt(e$n)), 24),
                                          "plain", sz[["small"]])))
      he <- max(8, nlines(el) * LS + 4)
      boxes[[length(boxes) + 1]] <- list(cx = side_x0 + side_w / 2, top = y + gap / 2, w = side_w,
                                         h = he, lines = el, main = FALSE)
      y <- y - he
    }
  }
  for (k in seq_along(boxes)) boxes[[k]]$cy <- boxes[[k]]$top - boxes[[k]]$h / 2
  rects <- do.call(rbind, lapply(boxes, function(b) data.frame(
    xmin = b$cx - b$w / 2, xmax = b$cx + b$w / 2, ymin = b$cy - b$h / 2, ymax = b$cy + b$h / 2)))
  txt <- do.call(rbind, lapply(boxes, function(b) {
    nl <- vapply(b$lines, function(l) length(strsplit(l[[1]], "\n")[[1]]), 1L)
    cur <- b$cy + (sum(nl) - 1) / 2 * LS; ys <- numeric(length(nl))
    for (i in seq_along(nl)) { ys[i] <- cur - (nl[i] - 1) * LS / 2; cur <- cur - nl[i] * LS }
    data.frame(x = if (b$main) b$cx else b$cx - b$w / 2 + 2, y = ys,
               hjust = if (b$main) 0.5 else 0,
               label = vapply(b$lines, `[[`, "", 1), face = vapply(b$lines, `[[`, "", 2),
               size = vapply(b$lines, function(l) l[[3]], 1) * pt2mm)
  }))
  mains <- which(vapply(boxes, `[[`, TRUE, "main"))
  seg <- function(x, y, xe, ye, arr = TRUE) data.frame(x = x, y = y, xe = xe, ye = ye, arr = arr)
  arrows_df <- seg(numeric(0), numeric(0), numeric(0), numeric(0), logical(0))
  for (j in seq_along(mains)[-1]) {
    a <- boxes[[mains[j - 1]]]; b <- boxes[[mains[j]]]
    arrows_df <- rbind(arrows_df, seg(a$cx, a$cy - a$h / 2, b$cx, b$cy + b$h / 2 + 0.3))
  }
  for (k in seq_along(boxes)) if (!boxes[[k]]$main) {
    b <- boxes[[k]]
    arrows_df <- rbind(arrows_df, seg(main_cx, b$cy, b$cx - b$w / 2 - 0.3, b$cy))
  }
  ah <- grid::arrow(length = grid::unit(0.18, "cm"), type = "closed")
  box_grobs <- lapply(seq_len(nrow(rects)), function(i) {
    r <- rects[i, ]
    ggplot2::annotation_custom(grid::roundrectGrob(r = grid::unit(S$consort_radius_mm, "mm"),
      gp = grid::gpar(fill = h$box_fill, col = h$border, lwd = S$consort_box_lw * ggplot2::.pt)),
      xmin = r$xmin, xmax = r$xmax, ymin = r$ymin, ymax = r$ymax)
  })
  ylo <- min(rects$ymin) - 2
  p <- Reduce(`+`, box_grobs, ggplot2::ggplot() +
    ggplot2::geom_segment(data = arrows_df, ggplot2::aes(.data$x, .data$y, xend = .data$xe, yend = .data$ye),
                          colour = h$arrow, linewidth = S$consort_lw, arrow = ah, arrow.fill = h$arrow)) +
    ggplot2::geom_text(data = txt, ggplot2::aes(.data$x, .data$y, label = .data$label,
                                                fontface = .data$face, size = .data$size, hjust = .data$hjust),
                       family = fam, colour = "black", lineheight = 0.95) +
    ggplot2::scale_size_identity() +
    ggplot2::coord_cartesian(xlim = c(0, 100), ylim = c(min(ylo, 0), 101), expand = FALSE, clip = "off") +
    ggplot2::theme_void(base_family = fam) +
    ggplot2::theme(plot.margin = ggplot2::margin(4, 4, 4, 4))
  if (!is.null(title)) p <- p + ggplot2::labs(title = title) +
    ggplot2::theme(plot.title = ggplot2::element_text(face = "bold", size = prof$base_size, family = fam))
  p
}
