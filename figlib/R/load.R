# load.R: use figlib without installing it.
#   source("vendor/figlib/R/load.R")     # or source("figlib/R/load.R")
#   fl_use_journal("nejm")
# Sources every file in R/ next to this one and points figlib at journals.yaml one level up
# (figlib/journals.yaml) unless FIGLIB_JOURNALS or options(figlib.journals) is already set.
local({
  here <- NULL
  for (i in rev(seq_len(sys.nframe()))) {
    f <- sys.frame(i)$ofile
    if (!is.null(f)) { here <- dirname(normalizePath(f)); break }
  }
  if (is.null(here)) {
    a <- grep("^--file=", commandArgs(FALSE), value = TRUE)
    here <- if (length(a)) dirname(normalizePath(sub("^--file=", "", a[1]))) else getwd()
  }
  for (pkg in c("ggplot2", "patchwork", "survival", "yaml"))
    if (!requireNamespace(pkg, quietly = TRUE)) stop("figlib needs package '", pkg, "'", call. = FALSE)
  suppressPackageStartupMessages({ library(ggplot2); library(patchwork) })
  yml <- file.path(dirname(here), "journals.yaml")
  if (!nzchar(Sys.getenv("FIGLIB_JOURNALS")) && is.null(getOption("figlib.journals")) &&
      file.exists(yml)) options(figlib.journals = normalizePath(yml))
  for (f in sort(list.files(file.path(here, "R"), pattern = "\\.R$", full.names = TRUE)))
    sys.source(f, envir = globalenv())
  invisible(TRUE)
})
