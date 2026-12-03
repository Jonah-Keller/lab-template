# labstats (R): source every helper in this folder.
#   source(file.path(vendor_dir("stats"), "R", "load.R"))
# Each file names the lab source it was adapted from. Python twins with the
# same function names live in stats/python/labstats/. Decision guide: stats/PLAYBOOK.md.
local({
  here_dir <- if (!is.null(sys.frame(1)$ofile)) dirname(sys.frame(1)$ofile) else NULL
  if (is.null(here_dir)) {
    # sourced via source(path): find our own path on the call stack
    for (i in rev(seq_len(sys.nframe()))) {
      f <- sys.frame(i)$ofile
      if (!is.null(f)) { here_dir <- dirname(f); break }
    }
  }
  if (is.null(here_dir)) stop("source() load.R by its path")
  for (f in c("multiplicity.R", "manifest.R", "suppression.R", "table_one.R", "cox.R",
              "psm.R", "regression_batch.R", "sensitivity.R")) {
    source(file.path(here_dir, f), local = FALSE)
  }
})
