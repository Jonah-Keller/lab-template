# Sensitivity ladder and E-values. R twin of stats/python/labstats/sensitivity.py.
# Ladder idea adapted from ~/ELab/gcSVD_public_staging/analysis/helpers/sensitivity_ladder.py
# (2026-12-03); levels come from config/study.yaml (sensitivity.ladder).

run_cox_ladder <- function(data, time, event, exposure, levels, seed = 42) {
  rows <- lapply(levels, function(lv) {
    cov <- unlist(lv$covariates %||% character())
    method <- lv$method %||% "adjust"
    r <- switch(method,
      adjust = fit_cox(data, time, event, exposure, cov),
      psm = {
        m <- ps_match(data, exposure, cov, seed = seed)
        fit_cox(m$data, time, event, exposure, cluster = "subclass")
      },
      iptw = {
        d <- data[stats::complete.cases(data[, cov, drop = FALSE]), , drop = FALSE]
        d$ps <- propensity_scores(d, exposure, cov)
        d$w <- iptw_weights(d, exposure, "ps")
        fit_cox(d, time, event, exposure, weights = "w")
      },
      stop("unknown ladder method ", method))
    as.data.frame(c(list(level = lv$name, description = lv$description %||% "", method = method), r),
                  stringsAsFactors = FALSE)
  })
  do.call(rbind, rows)
}

#' E-value (VanderWeele & Ding 2017). measure: RR, OR, HR; rare = outcome < 15%.
#' Uses the EValue package when installed (same formula).
evalue <- function(est, lower = NULL, upper = NULL, measure = "RR", rare = TRUE) {
  to_rr <- function(x) {
    if (is.null(x)) return(NULL)
    if (measure == "RR" || rare) return(x)
    if (measure == "OR") return(sqrt(x))
    if (measure == "HR") return((1 - 0.5^sqrt(x)) / (1 - 0.5^sqrt(1 / x)))
    stop("measure must be RR, OR or HR")
  }
  e <- function(rr) { if (rr < 1) rr <- 1 / rr; rr + sqrt(rr * (rr - 1)) }
  rr <- to_rr(est); lo <- to_rr(lower); hi <- to_rr(upper)
  ci <- NULL
  if (!is.null(lo) && !is.null(hi)) ci <- if (lo <= 1 && hi >= 1) 1 else e(if (rr > 1) lo else hi)
  list(evalue_point = e(rr), evalue_ci = ci)
}

`%||%` <- function(a, b) if (is.null(a)) b else a
