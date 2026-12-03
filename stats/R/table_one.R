# Table 1 with standardized differences. R twin of stats/python/labstats/table_one.py
# (same columns: variable, level, Overall, <groups>, smd).
# Pattern from ~/NeuroVERT/MMD/code/tables/table_one.R (2026-12-03): overall column,
# nonnormal -> median [IQR], categorical -> n (%). Written in base R so it runs without
# tableone/gtsummary; if gtsummary is installed, tbl_summary() is a fine richer alternative.

smd <- function(a, b, binary = FALSE, wa = NULL, wb = NULL) {
  if (is.null(wa)) wa <- rep(1, length(a))
  if (is.null(wb)) wb <- rep(1, length(b))
  ka <- is.finite(a); kb <- is.finite(b)
  a <- a[ka]; wa <- wa[ka]; b <- b[kb]; wb <- wb[kb]
  if (length(a) < 2 || length(b) < 2) return(NA_real_)
  ma <- weighted.mean(a, wa); mb <- weighted.mean(b, wb)
  if (binary) { va <- ma * (1 - ma); vb <- mb * (1 - mb) } else {
    va <- weighted.mean((a - ma)^2, wa); vb <- weighted.mean((b - mb)^2, wb)
  }
  pooled <- sqrt((va + vb) / 2)
  if (pooled > 1e-12) (ma - mb) / pooled else 0
}

table_one <- function(data, group, continuous = character(), categorical = character(),
                      nonnormal = character(), labels = list(), min_cell = 11, digits = 1,
                      overall = TRUE) {
  lab <- function(v) if (!is.null(labels[[v]])) labels[[v]] else v
  levs <- sort(unique(as.character(stats::na.omit(data[[group]]))))
  subsets <- c(if (overall) list(Overall = data), setNames(lapply(levs, function(l) data[which(as.character(data[[group]]) == l), , drop = FALSE]), levs))
  fmtc <- function(x, nn) {
    x <- suppressWarnings(as.numeric(x)); x <- x[!is.na(x)]
    if (!length(x)) return("")
    if (nn) { q <- stats::quantile(x, c(.25, .5, .75), type = 7)
      sprintf("%.*f [%.*f, %.*f]", digits, q[2], digits, q[1], digits, q[3])
    } else sprintf("%.*f (%.*f)", digits, mean(x), digits, stats::sd(x))
  }
  fmtk <- function(x, lv) {
    tot <- sum(!is.na(x)); n <- sum(as.character(x) == lv, na.rm = TRUE)
    if (!tot) return("")
    if (n > 0 && n < min_cell) return(mask_count(n, min_cell))
    sprintf("%s (%.1f)", format(n, big.mark = ","), 100 * n / tot)
  }
  ref <- data[which(as.character(data[[group]]) == levs[1]), , drop = FALSE]
  smd_of <- function(v, binary, lv = NULL) {
    vals <- vapply(levs[-1], function(l) {
      oth <- data[which(as.character(data[[group]]) == l), , drop = FALSE]
      if (!is.null(lv)) smd(as.numeric(as.character(oth[[v]]) == lv)[!is.na(oth[[v]])],
                            as.numeric(as.character(ref[[v]]) == lv)[!is.na(ref[[v]])], binary = TRUE)
      else smd(suppressWarnings(as.numeric(oth[[v]])), suppressWarnings(as.numeric(ref[[v]])), binary)
    }, numeric(1))
    vals <- abs(vals[is.finite(vals)])
    if (length(vals)) sprintf("%.2f", max(vals)) else ""
  }
  row <- function(variable, level, cells, s) c(list(variable = variable, level = level), cells, list(smd = s))
  rows <- list(row("N", "", lapply(subsets, function(s) mask_count(nrow(s), min_cell)), ""))
  for (v in continuous) {
    nn <- v %in% nonnormal
    rows[[length(rows) + 1]] <- row(paste0(lab(v), if (nn) ", median [IQR]" else ", mean (SD)"), "",
                                    lapply(subsets, function(s) fmtc(s[[v]], nn)), smd_of(v, FALSE))
  }
  for (v in categorical) {
    lvls <- sort(unique(as.character(stats::na.omit(data[[v]]))))
    b01 <- all(lvls %in% c("0", "1"))
    show <- if (b01) intersect(lvls, "1") else lvls
    for (lv in show) rows[[length(rows) + 1]] <- row(paste0(lab(v), ", n (%)"), if (b01) "" else lv,
                                                     lapply(subsets, function(s) fmtk(s[[v]], lv)), smd_of(v, TRUE, lv))
    if (any(is.na(data[[v]]))) rows[[length(rows) + 1]] <- row(paste0(lab(v), ", missing"), "",
      lapply(subsets, function(s) mask_count(sum(is.na(s[[v]])), min_cell)), "")
  }
  out <- do.call(rbind, lapply(rows, function(r) as.data.frame(r, check.names = FALSE, stringsAsFactors = FALSE)))
  rownames(out) <- NULL
  out
}
