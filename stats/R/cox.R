# Cox models: one tidy row per (model, exposure). R twin of stats/python/labstats/cox.py.
# Adapted from ~/NeuroVERT/MMD/code/utils/modeling.R compute_cox_table (2026-12-03; the
# unadjusted / age-sex / multivariable triple) and ~/labkit/R/trinetx.R cox_hr (robust SE
# clustered on matched pair, cox.zph PH check, non-finite guard). Wraps survival::coxph (Efron ties).

fit_cox <- function(data, time, event, exposure, covariates = character(), weights = NULL,
                    cluster = NULL, strata = NULL, min_events = 10) {
  covariates <- setdiff(covariates, exposure)
  cols <- c(time, event, exposure, covariates, weights, cluster, strata)
  d <- data[stats::complete.cases(data[, cols, drop = FALSE]), , drop = FALSE]
  d <- d[d[[time]] > 0, , drop = FALSE]
  out <- list(exposure = exposure, n = nrow(d), events = sum(d[[event]]), hr = NA_real_,
              lower = NA_real_, upper = NA_real_, p = NA_real_, ph_p = NA_real_, concordance = NA_real_)
  if (out$events < min_events) { warning("fit_cox: fewer than min_events events; not fitted"); return(out) }
  rhs <- paste(c(exposure, covariates, if (length(strata)) sprintf("strata(%s)", strata)), collapse = " + ")
  f <- stats::as.formula(sprintf("survival::Surv(%s, %s) ~ %s", time, event, rhs))
  args <- list(formula = f, data = d, ties = "efron")
  if (!is.null(weights)) { args$weights <- d[[weights]]; args$robust <- TRUE }
  if (!is.null(cluster)) args$cluster <- d[[cluster]]
  fit <- tryCatch(do.call(survival::coxph, args), error = function(e) NULL)
  if (is.null(fit)) return(out)
  s <- summary(fit)
  pcol <- if ("Pr(>|z|)" %in% colnames(s$coefficients)) "Pr(>|z|)" else ncol(s$coefficients)
  out$hr <- unname(s$conf.int[exposure, "exp(coef)"])
  out$lower <- unname(s$conf.int[exposure, "lower .95"])
  out$upper <- unname(s$conf.int[exposure, "upper .95"])
  out$p <- unname(s$coefficients[exposure, pcol])
  out$concordance <- unname(s$concordance[1])
  if (is.null(weights) && is.null(cluster)) {
    out$ph_p <- tryCatch(survival::cox.zph(fit, transform = "rank")$table[exposure, "p"],
                         error = function(e) NA_real_)
  }
  if (any(!is.finite(c(out$hr, out$lower, out$upper)))) out[c("hr", "lower", "upper", "p")] <- NA_real_
  out
}

#' models: named list, e.g. list(Unadjusted = character(), `Age and sex` = c("age", "female"))
cox_table <- function(data, time, event, exposure, models, ...) {
  rows <- lapply(names(models), function(m)
    as.data.frame(c(list(model = m), fit_cox(data, time, event, exposure, models[[m]], ...)),
                  stringsAsFactors = FALSE))
  do.call(rbind, rows)
}
