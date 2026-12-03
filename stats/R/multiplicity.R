# Benjamini-Hochberg with the family named.
# Adapted from ~/KundishoraLab/pten-organoid/analysis/lib/stats.py (2026-12-03), R twin of
# stats/python/labstats/multiplicity.py. stats::p.adjust("BH") does the arithmetic (it already
# drops NA from n); these wrappers add the family discipline.

#' BH over one family; NA in, NA out in that position.
bh <- function(p) {
  q <- rep(NA_real_, length(p))
  ok <- is.finite(p)
  q[ok] <- stats::p.adjust(p[ok], method = "BH")
  q
}

#' BH within each group of `by` (the family), in the row order of `data`.
#' `by = character(0)` means one family, and you looked.
bh_by <- function(data, p_col, by) {
  if (!length(by)) return(bh(data[[p_col]]))
  key <- interaction(data[by], drop = TRUE, lex.order = TRUE)
  q <- rep(NA_real_, nrow(data))
  for (k in levels(key)) {
    idx <- which(key == k)
    q[idx] <- bh(data[[p_col]][idx])
  }
  q
}

#' The declared testing family from study.yaml, or an error. Declare before fitting.
require_family <- function(name, study) {  # returns the family invisibly
  fams <- study$testing$families
  if (is.null(fams[[name]])) {
    stop(sprintf("Testing family '%s' is not declared in config/study.yaml (testing.families). ",
                 name), "Declare it, with its members, before fitting. Declared: ",
         paste(names(fams), collapse = ", "), call. = FALSE)
  }
  invisible(fams[[name]])
}
