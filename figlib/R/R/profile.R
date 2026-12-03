# profile.R: journal profiles (figlib/journals.yaml), the active profile and the ggplot theme.
# Adapted from ~/labkit/R/figure_style_nm.R (theme_nm, 2026-12-03) and
# ~/KundishoraLab/figure-templates/R/figkit.R (fk_theme_pub, 2026-12-03).
# Contract: docs/FIGURE_API.md sections 1-2. Never hardcode a size, font or colour here:
# everything comes from the profile.

.fl_env <- new.env(parent = emptyenv())
.fl_env$profiles <- NULL
.fl_env$active <- "nejm"

`%||%` <- function(a, b) if (is.null(a)) b else a

# Locate journals.yaml: option > env FIGLIB_JOURNALS > installed copy > walk up from getwd().
.fl_journals_path <- function() {
  cand <- c(getOption("figlib.journals"), Sys.getenv("FIGLIB_JOURNALS", ""))
  cand <- cand[nzchar(cand)]
  for (p in cand) if (file.exists(p)) return(normalizePath(p))
  inst <- system.file("journals.yaml", package = "figlib")
  if (nzchar(inst)) return(inst)
  d <- normalizePath(getwd())
  repeat {
    for (rel in c("figlib/journals.yaml", "vendor/figlib/journals.yaml", "journals.yaml")) {
      f <- file.path(d, rel)
      if (file.exists(f)) return(normalizePath(f))
    }
    up <- dirname(d)
    if (identical(up, d)) break
    d <- up
  }
  stop("figlib: journals.yaml not found. Set Sys.setenv(FIGLIB_JOURNALS = '<path>') ",
       "or source figlib/R/load.R.", call. = FALSE)
}

.fl_profiles <- function() {
  if (is.null(.fl_env$profiles)) .fl_env$profiles <- yaml::read_yaml(.fl_journals_path())
  .fl_env$profiles
}

#' Return a journal profile (list). journal = NULL gives the active profile.
fl_journal <- function(journal = NULL) {
  if (is.list(journal)) return(journal)
  key <- tolower(journal %||% .fl_env$active)
  prof <- .fl_profiles()[[key]]
  if (is.null(prof))
    stop(sprintf("figlib: unknown journal '%s' (have: %s)", key,
                 paste(names(.fl_profiles()), collapse = ", ")), call. = FALSE)
  prof$key <- key
  prof
}

#' Activate a journal: sets the active profile and the default ggplot theme.
fl_use_journal <- function(journal = "nejm") {
  prof <- fl_journal(journal)
  .fl_env$active <- prof$key
  ggplot2::theme_set(fl_theme(prof))
  ggplot2::update_geom_defaults("text", list(family = prof$font, size = prof$base_size / ggplot2::.pt))
  invisible(prof)
}

# ---- unit helpers --------------------------------------------------------------
# Profile line_width is in points; ggplot linewidth 1 = 0.75 bigpt * .pt.
.fl_lw <- function(prof, mult = 1) mult * prof$line_width / (ggplot2::.pt * 72.27 / 96)
# Text size in ggplot mm units from points.
.fl_txt <- function(prof, pt = NULL) (pt %||% prof$base_size) / ggplot2::.pt

# Ordered colour vector: palette arg wins; else the profile palette in its yaml order.
.fl_cols <- function(prof, n, palette = NULL) {
  pal <- if (is.null(palette)) unname(unlist(prof$palette)) else unname(unlist(palette))
  if (is.null(palette)) pal <- pal[!names(unlist(prof$palette)) %in% "light_neutral"]
  if (n > length(pal)) {
    warning(sprintf("figlib: %d groups but %d colours; recycling", n, length(pal)), call. = FALSE)
    pal <- rep_len(pal, n)
  }
  pal[seq_len(n)]
}
.fl_col <- function(prof, name) prof$palette[[name]]

# Named colours for the levels of a grouping vector.
.fl_group_cols <- function(prof, levels, palette = NULL) {
  if (!is.null(palette) && !is.null(names(palette)) && all(levels %in% names(palette)))
    return(unlist(palette)[levels])
  stats::setNames(.fl_cols(prof, length(levels), palette), levels)
}

.fl_levels <- function(x) if (is.factor(x)) levels(droplevels(x)) else unique(as.character(x[!is.na(x)]))

#' ggplot2 theme for a journal profile (open L axes, no grid, profile font and sizes).
fl_theme <- function(journal = NULL) {
  prof <- fl_journal(journal)
  bs <- prof$base_size
  fam <- prof$font
  lw <- .fl_lw(prof)
  th <- ggplot2::theme_classic(base_size = bs, base_family = fam) %+replace%
    ggplot2::theme(
      text = ggplot2::element_text(family = fam, size = bs, colour = "black"),
      axis.text = ggplot2::element_text(size = bs, colour = "black"),
      axis.title = ggplot2::element_text(size = bs, colour = "black"),
      axis.line = ggplot2::element_line(linewidth = lw, colour = "black"),
      axis.ticks = ggplot2::element_line(linewidth = lw, colour = "black"),
      axis.ticks.length = grid::unit(bs / 4, "pt"),
      panel.grid = ggplot2::element_blank(),
      panel.background = ggplot2::element_blank(),
      plot.background = ggplot2::element_blank(),
      plot.title = ggplot2::element_text(size = prof$title_size, face = "bold", hjust = 0,
                                         margin = ggplot2::margin(b = bs / 2)),
      plot.title.position = "plot",
      plot.tag = ggplot2::element_text(size = prof$tag_size, face = "bold", family = fam),
      legend.title = ggplot2::element_text(size = bs),
      legend.text = ggplot2::element_text(size = bs),
      legend.key.size = grid::unit(bs, "pt"),
      legend.background = ggplot2::element_blank(),
      legend.key = ggplot2::element_blank(),
      legend.margin = ggplot2::margin(0, 0, 0, 0),
      strip.background = ggplot2::element_blank(),
      strip.text = ggplot2::element_text(size = bs, face = "bold"),
      plot.margin = ggplot2::margin(bs / 2, bs / 2, bs / 2, bs / 2)
    )
  if (!identical(prof$axis_style %||% "open", "open"))
    th <- th + ggplot2::theme(panel.border = ggplot2::element_rect(fill = NA, linewidth = lw))
  th
}

# Standard labs + theme for every panel.
.fl_finish <- function(p, prof, xlab, ylab, title) {
  p + ggplot2::labs(x = xlab, y = ylab, title = title) + fl_theme(prof)
}
