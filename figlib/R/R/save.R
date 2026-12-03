# save.R: composition (patchwork, profile tag case) and the ONLY function that writes figures.
# Adapted from ~/labkit/R/save_panel.R (cairo_pdf so en dashes survive; 2026-12-03) and
# ~/labkit/R/compose_figure.R (patchwork tag_levels; 2026-12-03).

#' Compose panels with patchwork; tags follow the profile (A, B / a, b).
fl_compose <- function(plots, ncol = NULL, nrow = NULL, journal = NULL, widths = NULL,
                       heights = NULL, tags = TRUE, guides = NULL) {
  prof <- fl_journal(journal)
  # A panel that is itself a patchwork (forest, KM + risk table) gets ONE tag.
  plots <- lapply(plots, function(p) if (inherits(p, "patchwork")) patchwork::wrap_elements(full = p) else p)
  out <- patchwork::wrap_plots(plots, ncol = ncol, nrow = nrow, widths = widths, heights = heights,
                               guides = guides)
  if (isTRUE(tags)) {
    lev <- if (identical(prof$tag_case, "lower")) "a" else "A"
    out <- out + patchwork::plot_annotation(tag_levels = lev) &
      ggplot2::theme(plot.tag = ggplot2::element_text(size = prof$tag_size, face = "bold",
                                                      family = prof$font))
  }
  out
}

.fl_width_mm <- function(width, prof) {
  if (is.character(width)) {
    w <- prof$widths_mm[[width]]
    if (is.null(w)) stop(sprintf("figlib: width '%s' not in profile (have: %s)", width,
                                 paste(names(prof$widths_mm), collapse = ", ")), call. = FALSE)
    return(as.numeric(w))
  }
  as.numeric(width)
}

#' Save a figure as the profile's formats (PDF via cairo_pdf, PNG at profile dpi).
#' @param path output path without extension (an extension is stripped).
#' @param width "single", "double" or a number in mm.
#' @param height_mm height in mm (default 0.75 x width, capped at the profile maximum).
fl_save <- function(p, path, width = "single", height_mm = NULL, journal = NULL,
                    formats = NULL, dpi = NULL) {
  prof <- fl_journal(journal)
  w <- .fl_width_mm(width, prof)
  h <- height_mm %||% round(0.75 * w)
  if (h > prof$max_height_mm) {
    warning(sprintf("figlib: height %g mm exceeds %s maximum %g mm; capped", h, prof$key,
                    prof$max_height_mm), call. = FALSE)
    h <- prof$max_height_mm
  }
  formats <- formats %||% unlist(prof$save_formats)
  dpi <- dpi %||% prof$dpi %||% 600
  stem <- sub("\\.(pdf|png|svg|tiff?)$", "", path, ignore.case = TRUE)
  dir.create(dirname(stem), recursive = TRUE, showWarnings = FALSE)
  out <- character(0)
  for (fmt in formats) {
    f <- paste0(stem, ".", fmt)
    dev <- switch(fmt,
      pdf = grDevices::cairo_pdf,
      png = if (requireNamespace("ragg", quietly = TRUE)) ragg::agg_png else "png",
      svg = "svg",
      tiff = if (requireNamespace("ragg", quietly = TRUE)) ragg::agg_tiff else "tiff",
      stop(sprintf("figlib: unsupported format '%s'", fmt), call. = FALSE))
    set.seed(42)
    ggplot2::ggsave(f, p, width = w, height = h, units = "mm", dpi = dpi, device = dev,
                    bg = "white")
    out <- c(out, f)
  }
  invisible(out)
}
