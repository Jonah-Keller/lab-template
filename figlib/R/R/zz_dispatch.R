# zz_dispatch.R: per-journal panel implementations. Loaded last (file name sorts after every other R/*.R).
#
# Each journal can carry its own version of a panel, ported from the figure code of a real paper
# published there, as a function named fl_<panel>_<journal> (in R/style_<journal>_*.R). Calling
# fl_<panel>(..., journal = "jama") then uses the JAMA version. Panels with no journal version fall
# back to the shared layout. fl_style_source() tells you which one you get and where it came from.

.fl_panels <- c("forest", "km", "violin", "boxdot", "scatter_fit", "bar_ci", "estimates", "dumbbell",
                "volcano", "heatmap", "love", "ps_mirror", "spline", "trajectory", "grotta", "consort",
                "roc", "calibration", "dotplot", "embedding", "spatial_map", "lollipop", "network", "upset",
                "sankey", "manhattan")

# .fl_sources / .fl_register_source() are defined in 00_registry.R (loaded first).

.fl_style_impl <- function(panel, journal) {
  f <- paste0("fl_", panel, "_", tolower(journal))
  env <- environment(.fl_style_impl)
  if (exists(f, envir = env, mode = "function", inherits = TRUE)) get(f, envir = env, inherits = TRUE) else NULL
}

#' Which implementation a panel uses for a journal, and where it came from.
#' @return a data frame: panel, journal, implementation ("journal" or "shared"), source.
#' @export
fl_style_source <- function(panel = .fl_panels, journal = c("nejm", "jama", "jns", "nature", "natneuro")) {
  g <- expand.grid(panel = panel, journal = journal, stringsAsFactors = FALSE)
  g$implementation <- ifelse(mapply(function(p, j) !is.null(.fl_style_impl(p, j)), g$panel, g$journal),
                             "journal", "shared")
  g$source <- mapply(function(p, j) {
    k <- paste(j, p, sep = "::")
    if (exists(k, envir = .fl_sources, inherits = FALSE)) get(k, envir = .fl_sources) else ""
  }, g$panel, g$journal)
  g
}

# roc and calibration were first written for JNS (ASCEND); until another journal needs its own look,
# the JNS version is also the shared layout.
local({
  env <- environment(.fl_style_impl)
  for (p in c("roc", "calibration")) {
    if (exists(paste0("fl_", p), envir = env, inherits = FALSE)) next
    f <- get(paste0("fl_", p, "_jns"), envir = env)
    body(f) <- substitute({ .cl <- match.call(); .cl[[1]] <- as.name(N); eval(.cl, parent.frame()) },
                          list(N = paste0("fl_", p, "_jns")))
    assign(paste0("fl_", p), f, envir = env)
  }
})

# Nature Neuroscience is a Nature-family journal: every fl_<panel>_nature is also its version, with the
# same source (FIGURE_API.md section 3b). CortexKit, its whole-page atlas figures, is Python only.
local({
  env <- environment(.fl_style_impl)
  for (p in .fl_panels) {
    f <- paste0("fl_", p, "_nature")
    if (!exists(f, envir = env, inherits = FALSE)) next
    assign(paste0("fl_", p, "_natneuro"), get(f, envir = env), envir = env)
    k <- paste("nature", p, sep = "::")
    if (exists(k, envir = .fl_sources, inherits = FALSE))
      assign(paste("natneuro", p, sep = "::"), paste(get(k, envir = .fl_sources), "(as nature)"),
             envir = .fl_sources)
  }
})

# Wrap each fl_<panel>: same signature and the shared body, preceded by the journal lookup.
local({
  env <- environment(.fl_style_impl)
  for (p in .fl_panels) {
    fname <- paste0("fl_", p)
    g <- get(fname, envir = env)
    if (isTRUE(attr(g, "fl_dispatching"))) next
    w <- g
    # journal versions may take extra, journal-only arguments: accept them and pass them through
    if (!"..." %in% names(formals(w))) formals(w) <- c(formals(w), alist(... = ))
    body(w) <- substitute({
      .j <- tolower(if (is.null(journal)) .fl_env$active else journal)
      .impl <- .fl_style_impl(PANEL, .j)
      if (!is.null(.impl)) {
        .cl <- match.call()
        .cl[[1]] <- .impl
        return(eval(.cl, parent.frame()))
      }
      BODY
    }, list(PANEL = p, BODY = body(g)))
    attr(w, "fl_dispatching") <- TRUE
    assign(fname, w, envir = env)
    # the shared layout stays reachable as fl_<panel>_shared
    assign(paste0(fname, "_shared"), g, envir = env)
  }
})
