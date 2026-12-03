# A batch of regressions with BH inside one declared family. R twin of
# stats/python/labstats/regression.py (same columns). Models: ols (lm), logit (glm binomial),
# poisson (glm), negbin (MASS::glm.nb), ordinal (MASS::polr, proportional odds; check the
# assumption, e.g. with a Brant test or by fitting ordinal::clm with nominal effects).

fit_one <- function(data, outcome, exposure, covariates = character(), model = "ols", offset = NULL) {
  cols <- c(outcome, exposure, covariates, offset)
  d <- data[stats::complete.cases(data[, cols, drop = FALSE]), , drop = FALSE]
  rhs <- paste(c(exposure, covariates), collapse = " + ")
  if (!is.null(offset)) rhs <- sprintf("%s + offset(log(%s))", rhs, offset)
  f <- stats::as.formula(sprintf("%s ~ %s", outcome, rhs))
  fit <- switch(model,
    ols = stats::lm(f, data = d),
    logit = stats::glm(f, data = d, family = stats::binomial()),
    poisson = stats::glm(f, data = d, family = stats::poisson()),
    negbin = MASS::glm.nb(f, data = d),
    ordinal = { d[[outcome]] <- factor(d[[outcome]], ordered = TRUE); MASS::polr(f, data = d, Hess = TRUE) },
    stop("unknown model ", model))
  co <- stats::coef(summary(fit))
  b <- co[exposure, 1]; se <- co[exposure, 2]
  p <- if (model == "ordinal") 2 * stats::pnorm(-abs(b / se)) else co[exposure, ncol(co)]
  z <- if (model == "ols") stats::qt(.975, fit$df.residual) else stats::qnorm(.975)
  lo <- b - z * se; hi <- b + z * se
  expo <- model != "ols"
  data.frame(outcome = outcome, exposure = exposure, model = model,
             effect = c(ols = "beta", logit = "OR", poisson = "IRR", negbin = "IRR", ordinal = "common OR")[[model]],
             n = nrow(d), estimate = if (expo) exp(b) else b, lower = if (expo) exp(lo) else lo,
             upper = if (expo) exp(hi) else hi, p = p, covariates = paste(covariates, collapse = ", "))
}

#' specs: list of lists(outcome=, exposure=, covariates=, model=). One family for the batch.
run_batch <- function(data, specs, family, study = NULL) {
  method <- if (is.null(study)) "bh" else (require_family(family, study)$method %||% "bh")
  tab <- do.call(rbind, lapply(specs, function(s) do.call(fit_one, c(list(data = data), s))))
  tab$family <- family
  tab$q <- switch(method, bh = bh(tab$p), bonferroni = pmin(tab$p * sum(!is.na(tab$p)), 1), NA_real_)
  tab
}

`%||%` <- function(a, b) if (is.null(a)) b else a
