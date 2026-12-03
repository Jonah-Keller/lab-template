# Project paths, study config and vendored libraries, without absolute paths. R twin of paths.py.
# Every R analysis script starts with:
#   source(here::here("analysis/lib/paths.R"))
# (`here` finds the project root from the .here file; scripts run from any working directory.)

ROOT <- local({
  r <- if (requireNamespace("here", quietly = TRUE)) here::here() else getwd()
  d <- normalizePath(r)
  repeat {
    if (file.exists(file.path(d, "config", "study.yaml"))) break
    p <- dirname(d)
    if (p == d) stop("config/study.yaml not found above ", r, call. = FALSE)
    d <- p
  }
  d
})
VENDOR <- file.path(ROOT, "vendor")

proj_path <- function(...) file.path(ROOT, ...)

data_path <- function(kind = c("raw", "interim", "processed"), ...) {
  kind <- match.arg(kind)
  file.path(ROOT, "data", kind, ...)
}

#' results/<stage>/ for the running script (results mirror analysis).
stage_results <- function(stage = NULL) {
  if (is.null(stage)) {
    a <- grep("^--file=", commandArgs(FALSE), value = TRUE)
    if (!length(a)) stop("stage_results(): pass the stage name when not run with Rscript", call. = FALSE)
    stage <- basename(dirname(normalizePath(sub("^--file=", "", a[1]))))
  }
  out <- file.path(ROOT, "results", stage)
  dir.create(out, showWarnings = FALSE, recursive = TRUE)
  out
}

this_script <- function() {
  a <- grep("^--file=", commandArgs(FALSE), value = TRUE)
  if (length(a)) normalizePath(sub("^--file=", "", a[1])) else NA_character_
}

study <- function() yaml::read_yaml(file.path(ROOT, "config", "study.yaml"))

seed_everything <- function(seed = study()$seed) { set.seed(seed); invisible(seed) }

#' Source the lab statistics helpers (vendor/stats/R).
load_stats <- function() {
  f <- file.path(VENDOR, "stats", "R", "load.R")
  if (!file.exists(f)) stop("vendor/stats missing: run `copier update --trust` or vendor/sync.sh", call. = FALSE)
  source(f)
  invisible(TRUE)
}

have_figlib <- function() file.exists(file.path(VENDOR, "figlib", "R", "load.R"))

#' Load figlib and activate the study's journal, or quit cleanly with a message.
require_figlib <- function() {
  if (!have_figlib()) {
    message("SKIP: figlib is not available in vendor/figlib. Run `copier update --trust` or vendor/sync.sh.")
    quit(save = "no", status = 0)
  }
  source(file.path(VENDOR, "figlib", "R", "load.R"))
  fl_use_journal(study()$journal)
  invisible(TRUE)
}

