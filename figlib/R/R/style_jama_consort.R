# style_jama_consort.R: JAMA patient-flow diagram (CONSORT / cohort flow).
#
# Ported from ~/NeuroVERT/glp1-sah-v10/analysis/jama/jama_templates.py (consort_panel, _draw_box,
# _box_lines, _arrow, _line), 2026-12-03. It replaces the earlier port of trinetx-cohort-template
# analysis/producers/06_efig_consort.R, so that R matches the Python version
# (figlib/python/figlib/styles/jama/_consort.py, consort).
# Changes: takes figlib's linear `steps` (list(label, n, excluded = list(list(reason, n)))) and lays
# them out in inches on a canvas the width of the profile's single column (the paper sized its own
# 7.2-inch canvas; its geometric constants are scaled to that width); the plot keeps a 1:1 aspect
# so the inch layout holds when saved; text widths come from systemfonts when installed (else an
# estimate); the two-arm split is optional (`arms`).
# Kept: pale blue-grey square-cornered boxes with a grey-blue edge, bold count before plain text,
# counts right-aligned and indented by level in the exclusion boxes, a vertical trunk with a side
# exclusion box reached by an arrow, thin grey connectors with small filled arrowheads, the matched
# cohort as an ellipse when the flow splits into two arms.

.FL_JAMA_PAPER_W <- 7.2   # inches: the paper's canvas width

.fl_jama_box_lines <- function(prof, entries, x_left, width, fs, pad, indent = 0.03) {
  lv <- sort(unique(vapply(entries, `[[`, 1, 1)))
  numw <- vapply(lv, function(L) max(vapply(Filter(function(e) e[[1]] == L, entries), function(e)
    .fl_jama_text_w(prof, e[[2]], fs, TRUE), 1)), 1)
  gap <- .fl_jama_text_w(prof, " ", fs) * 1.6
  xr <- xt <- numeric(length(lv))
  for (i in seq_along(lv)) {
    xr[i] <- if (i == 1) x_left + pad + numw[i] else xt[i - 1] + numw[i] + indent
    xt[i] <- xr[i] + gap
  }
  ops <- list(); n <- 0
  for (e in entries) {
    i <- match(e[[1]], lv)
    avail <- max(x_left + width - pad - xt[i], 0.3)
    lines <- .fl_jama_wrap(prof, e[[3]], avail, fs)
    ops[[length(ops) + 1]] <- data.frame(kind = c("num", rep("txt", length(lines))),
                                         x = c(xr[i], rep(xt[i], length(lines))),
                                         line = c(n, n + seq_along(lines) - 1),
                                         s = c(as.character(e[[2]]), lines))
    n <- n + length(lines)
  }
  list(ops = do.call(rbind, ops), n = n)
}

fl_consort_jama <- function(steps, journal = NULL, palette = NULL, xlab = NULL, ylab = NULL,
                            title = NULL, excluded_label = "Excluded", arms = NULL) {
  # JAMA-only argument: arms, two lists list(label, n, excluded = list(list(reason, n)),
  # analyzed = list(label, n)) drawn under the last step, which is then drawn as the matched-cohort
  # ellipse. xlab, ylab and palette are ignored (a diagram).
  prof <- fl_journal(journal)
  if (is.data.frame(steps)) steps <- fl_consort_steps(steps)
  steps <- unname(steps)
  P <- .FL_JAMA_PT; h <- .fl_jama_house(prof); fs <- prof$base_size; fam <- prof$font
  W <- prof$widths_mm$single / 25.4
  s <- min(1, W / .FL_JAMA_PAPER_W)
  lh <- fs * P$consort_line / 72; pad <- P$consort_pad_in; gap <- P$consort_gap_in
  tw <- function(x, bold = FALSE) .fl_jama_text_w(prof, x, fs, bold)
  rects <- list(); txt <- list(); segs <- list()
  add_txt <- function(x, y, label, bold, hjust)
    txt[[length(txt) + 1]] <<- data.frame(x = x, y = y, label = label,
                                          face = ifelse(bold, "bold", "plain"), hjust = hjust)
  box <- function(x, y, w, entries, min_lines = 0, center = FALSE, center_block = FALSE) {
    bl <- .fl_jama_box_lines(prof, entries, x, w, fs, pad); ops <- bl$ops
    if (center) {
      num <- as.character(entries[[1]][[2]]); text <- entries[[1]][[3]]
      wn <- tw(paste0(num, "  "), TRUE)
      if (wn + tw(text) > w - 2 * pad) { center <- FALSE; center_block <- TRUE }
    }
    if (center_block) {
      right <- max(ops$x + ifelse(ops$kind == "txt", tw(ops$s), 0))
      left <- min(ops$x - ifelse(ops$kind == "num", tw(ops$s, TRUE), 0))
      ops$x <- ops$x + x + (w - (right - left)) / 2 - left
    }
    n_draw <- if (center) 1 else max(bl$n, min_lines)
    hgt <- 2 * pad + n_draw * lh
    rects[[length(rects) + 1]] <<- data.frame(xmin = x, xmax = x + w, ymin = y, ymax = y + hgt)
    if (center) {
      x0 <- x + (w - wn - tw(text)) / 2
      add_txt(c(x0, x0 + wn), y + hgt / 2, c(num, text), c(TRUE, FALSE), 0)
    } else {
      add_txt(ops$x, y + pad + (ops$line + 0.5) * lh, ops$s, ops$kind == "num",
              ifelse(ops$kind == "num", 1, 0))
    }
    hgt
  }
  seg <- function(x0, y0, x1, y1, arrow) segs[[length(segs) + 1]] <<- data.frame(
    x = x0, y = y0, xe = x1, ye = y1, arrow = arrow)
  excl <- function(st) {
    ex <- st$excluded
    if (!length(ex)) return(list())
    tot <- sum(vapply(ex, function(e) as.numeric(e$n), 1))
    c(list(list(0, .fl_jama_n(tot), excluded_label)),
      lapply(ex, function(e) list(1, .fl_jama_n(e$n), as.character(e$reason))))
  }

  y <- 0.02
  if (!is.null(title)) {
    add_txt(0, y + fs * 1.2 / 72, title, TRUE, 0)
    y <- y + fs * 2.4 / 72
  }
  cx <- if (W > 5) W / 2 else W * 0.40
  main_steps <- if (!is.null(arms)) steps[-length(steps)] else steps
  for (i in seq_along(main_steps)) {
    st <- main_steps[[i]]
    lab <- paste0(.fl_jama_n(st$n), "  ", st$label)
    tb_w <- min(max(3.4 * s, tw(lab, TRUE) + 0.35), 2 * cx - 0.04)
    hb <- box(cx - tb_w / 2, y, tb_w, list(list(0, .fl_jama_n(st$n), st$label)), center = TRUE)
    y_trunk0 <- y + hb
    y <- y_trunk0 + gap
    ex <- excl(st)
    if (length(ex) && i < length(steps)) {
      ex_x <- cx + 0.22 * s; ex_w <- W - ex_x - 0.02
      he <- box(ex_x, y, ex_w, ex)
      seg(cx, y + he * 0.35, ex_x, y + he * 0.35, TRUE)
      y <- y + he + gap
    }
    if (!is.null(arms) && i == length(main_steps)) seg(cx, y_trunk0, cx, y, FALSE)
    else if (i < length(main_steps)) seg(cx, y_trunk0, cx, y, TRUE)
  }

  ell <- NULL
  if (!is.null(arms)) {
    last <- steps[[length(steps)]]
    num <- .fl_jama_n(last$n); text <- last$label
    e_w <- min(max(2.2 * s, tw(paste0(num, "  ", text), TRUE) + 0.6 * s), W - 0.1)
    e_h <- 0.42 * max(s, 0.75); e_cy <- y + e_h / 2
    th <- seq(0, 2 * pi, length.out = 121)
    ell <- data.frame(x = cx + e_w / 2 * cos(th), y = e_cy + e_h / 2 * sin(th))
    wn <- tw(paste0(num, "  "), TRUE); wt <- tw(text)
    add_txt(c(cx - (wn + wt) / 2, cx - (wn + wt) / 2 + wn), e_cy, c(num, text), c(TRUE, FALSE), 0)
    margin <- 0.2 * s; mid_gap <- 0.31 * s
    arm_w <- (W - 2 * margin - mid_gap) / 2
    arm_x <- c(margin, margin + arm_w + mid_gap)
    y_alloc <- e_cy + e_h / 2 + 0.2 * max(s, 0.6)
    h_alloc <- max(vapply(arms, function(a) .fl_jama_box_lines(
      prof, list(list(0, .fl_jama_n(a$n), a$label)), 0, arm_w, fs, pad)$n, 1))
    hs <- numeric(2)
    for (i in 1:2) {
      a <- arms[[i]]; x <- arm_x[i]
      hs[i] <- box(x, y_alloc, arm_w, list(list(0, .fl_jama_n(a$n), a$label)),
                   min_lines = h_alloc, center_block = TRUE)
      side <- if (x + arm_w / 2 < cx) -1 else 1
      seg(cx + side * e_w * 0.32, e_cy + e_h * 0.38, x + arm_w / 2, y_alloc, FALSE)
    }
    y <- y_alloc + max(hs) + gap
    exl <- lapply(arms, excl)
    indent <- 0.52 * s; excl_w <- arm_w - indent
    y_an <- y
    if (any(lengths(exl) > 0)) {
      n_lines <- max(vapply(Filter(length, exl), function(e)
        .fl_jama_box_lines(prof, e, 0, excl_w, fs, pad)$n, 1))
      hmax <- 0
      for (i in 1:2) {
        e <- exl[[i]]; x <- arm_x[i]
        if (!length(e)) next
        bx <- if (i == 1) x else x + indent
        sx <- if (i == 1) x + arm_w - 0.25 * s else x + 0.25 * s
        he <- box(bx, y, excl_w, e, min_lines = n_lines)
        seg(sx, y + he / 2, bx + (if (i == 1) excl_w else 0), y + he / 2, TRUE)
        hmax <- max(hmax, he)
      }
      y_an <- y + hmax + gap
    }
    for (i in 1:2) {
      a <- arms[[i]]; x <- arm_x[i]
      sx <- if (i == 1) x + arm_w - 0.25 * s else x + 0.25 * s
      an <- a$analyzed
      if (!is.null(an)) {
        seg(sx, y_alloc + hs[i], sx, y_an, TRUE)
        hh <- box(x, y_an, arm_w, list(list(0, .fl_jama_n(an$n), an$label)), center_block = TRUE)
        y <- max(y, y_an + hh)
      }
    }
  }

  rects <- do.call(rbind, rects); txt <- do.call(rbind, txt)
  segs <- if (length(segs)) do.call(rbind, segs) else data.frame(x = 0, y = 0, xe = 0, ye = 0, arrow = FALSE)[0, ]
  flip <- function(v) -v                       # the paper's y runs down the page
  lw <- .fl_jama_lw(P$consort_lw)
  ah <- grid::arrow(length = grid::unit(4, "pt"), type = "closed", angle = 22)
  p <- ggplot2::ggplot() +
    ggplot2::geom_segment(data = segs[!segs$arrow, , drop = FALSE],
                          ggplot2::aes(.data$x, flip(.data$y), xend = .data$xe, yend = flip(.data$ye)),
                          colour = h$connector, linewidth = lw, lineend = "butt") +
    ggplot2::geom_segment(data = segs[segs$arrow, , drop = FALSE],
                          ggplot2::aes(.data$x, flip(.data$y), xend = .data$xe, yend = flip(.data$ye)),
                          colour = h$connector, linewidth = lw, arrow = ah, arrow.fill = h$connector) +
    ggplot2::geom_rect(data = rects, ggplot2::aes(xmin = .data$xmin, xmax = .data$xmax,
                                                  ymin = flip(.data$ymax), ymax = flip(.data$ymin)),
                       fill = h$box_fill, colour = h$box_edge, linewidth = lw)
  if (!is.null(ell)) p <- p +
    ggplot2::geom_polygon(data = ell, ggplot2::aes(.data$x, flip(.data$y)), fill = h$box_fill,
                          colour = h$box_edge, linewidth = lw)
  y_bot <- y + 0.02
  p + ggplot2::geom_text(data = txt, ggplot2::aes(.data$x, flip(.data$y), label = .data$label,
                                                  fontface = .data$face, hjust = .data$hjust),
                         vjust = 0.5, size = .fl_jama_tsz(fs), family = fam, colour = "black") +
    ggplot2::coord_fixed(ratio = 1, xlim = c(0, W), ylim = c(-y_bot, 0), expand = FALSE, clip = "off") +
    ggplot2::theme_void(base_family = fam) +
    ggplot2::theme(plot.margin = ggplot2::margin(2, 2, 2, 2))
}
