# Propensity score matching, IPTW and balance. R twin of stats/python/labstats/psm.py.
# Matching wraps MatchIt (seeded, adapted from ~/labkit/R/trinetx.R tnx_match, 2026-12-03:
# stable input order + per-fit seed so the same specification gives the same pairs).
# Balance uses cobalt::bal.tab when installed, else the SMD in table_one.R. IPTW uses
# WeightIt when installed, else a main-effects logistic PS.

ps_match <- function(data, treat, covariates, seed = 42, method = "nearest", caliper = 0.2,
                     ratio = 1, order_by = NULL, ...) {
  f <- stats::as.formula(paste(treat, "~", paste(covariates, collapse = " + ")))
  d <- data[stats::complete.cases(data[, c(treat, covariates), drop = FALSE]), , drop = FALSE]
  if (!is.null(order_by)) d <- d[do.call(order, d[order_by]), , drop = FALSE]
  old <- if (exists(".Random.seed", .GlobalEnv)) get(".Random.seed", .GlobalEnv) else NULL
  on.exit(if (is.null(old)) rm(".Random.seed", envir = .GlobalEnv) else assign(".Random.seed", old, .GlobalEnv))
  set.seed(seed)
  m <- MatchIt::matchit(f, data = d, method = method, distance = "glm", link = "linear.logit",
                        caliper = caliper, std.caliper = TRUE, ratio = ratio, ...)
  list(match = m, data = MatchIt::match.data(m))  # match.data has `subclass` and `weights`
}

propensity_scores <- function(data, treat, covariates) {
  f <- stats::as.formula(paste(treat, "~", paste(covariates, collapse = " + ")))
  fit <- stats::glm(f, data = data, family = stats::binomial())
  ps <- rep(NA_real_, nrow(data))
  ok <- stats::complete.cases(data[, c(treat, covariates), drop = FALSE])
  ps[ok] <- stats::predict(fit, newdata = data[ok, , drop = FALSE], type = "response")
  ps
}

iptw_weights <- function(data, treat, ps, estimand = "ATE", stabilized = TRUE, trim = NULL) {
  p <- data[[ps]]; z <- data[[treat]]
  if (!is.null(trim)) p <- pmin(pmax(p, trim[1]), trim[2])
  if (estimand == "ATE") {
    w <- ifelse(z == 1, 1 / p, 1 / (1 - p))
    if (stabilized) w <- w * ifelse(z == 1, mean(z), 1 - mean(z))
  } else if (estimand == "ATT") {
    w <- ifelse(z == 1, 1, p / (1 - p))
  } else stop("estimand must be ATE or ATT")
  w
}

balance_table <- function(data, treat, covariates, weights = NULL, threshold = 0.1) {
  t <- data[data[[treat]] == 1, , drop = FALSE]; c <- data[data[[treat]] == 0, , drop = FALSE]
  rows <- lapply(covariates, function(v) {
    x <- suppressWarnings(as.numeric(data[[v]]))
    binary <- all(stats::na.omit(unique(x)) %in% c(0, 1))
    s <- smd(as.numeric(t[[v]]), as.numeric(c[[v]]), binary,
             if (!is.null(weights)) t[[weights]], if (!is.null(weights)) c[[weights]])
    data.frame(covariate = v, smd = s, balanced = is.finite(s) && abs(s) < threshold)
  })
  do.call(rbind, rows)
}
