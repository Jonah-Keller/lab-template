# Small-cell suppression. R twin of stats/python/labstats/suppression.py.
# Threshold = privacy.min_cell in config/study.yaml (All of Us 20; Cosmos, TriNetX, CMS mask 1-10 -> 11).
# Zero is shown; 1 .. min_cell-1 becomes "<min_cell".

mask_count <- function(n, min_cell) {
  out <- ifelse(is.na(n), "", ifelse(n > 0 & n < min_cell, paste0("<", min_cell),
                                     format(n, big.mark = ",", trim = TRUE)))
  as.character(out)
}

#' Mask count columns; returns list(data = masked copy, n_masked = cells masked).
#' One masked cell in a row with a visible total can be recovered by subtraction:
#' check and apply complementary suppression yourself.
suppress_small <- function(data, count_cols, min_cell) {
  n_masked <- 0L
  for (c in count_cols) {
    v <- suppressWarnings(as.numeric(data[[c]]))
    n_masked <- n_masked + sum(v > 0 & v < min_cell, na.rm = TRUE)
    data[[c]] <- mask_count(v, min_cell)
  }
  list(data = data, n_masked = n_masked)
}
