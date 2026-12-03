# format.R: journal-styled text formatters (contract section 5).
# Adapted from ~/labkit/R/formatters.R (fmt_p, fmt_or_ci, fmt_n_pct; 2026-12-03).
#
# Rules (identical in Python):
#   P value digits: p < 0.001 -> "<0.001"; 0.001 <= p < 0.01 -> 3 decimals;
#                   p > 0.99 -> ">0.99"; otherwise 2 decimals.
#   p_format  nejm   "P<0.001"   "P=0.04"
#             jama   "P < .001"  "P = .04"   (no leading zero)
#             jns    "p < 0.001" "p = 0.04"
#             nature "P < 0.001" "P = 0.04"
#   est_ci_format nejm   "1.23 (0.98 to 1.54)"
#                 jama   "1.23 (95% CI, 0.98-1.54)"
#                 nature "1.23 (95% CI 0.98–1.54)"   (en dash; JNS uses this too)
#   If either CI bound is negative, JAMA and Nature write " to " instead of the dash,
#   so a minus sign is never read as a range.

.fl_num <- function(x, digits) formatC(x, format = "f", digits = digits)

fmt_p <- function(p, journal = NULL) {
  prof <- fl_journal(journal)
  style <- prof$p_format %||% prof$key
  vapply(p, function(v) {
    if (is.na(v)) return("NA")
    if (v < 0.001) { op <- "<"; val <- "0.001" }
    else if (v > 0.99) { op <- ">"; val <- "0.99" }
    else { op <- "="; val <- .fl_num(v, if (round(v, 3) < 0.01) 3 else 2) }
    switch(style,
      nejm = paste0("P", op, val),
      jama = paste0("P ", op, " ", sub("^0\\.", ".", val)),
      jns = paste0("p ", op, " ", val),
      paste0("P ", op, " ", val))
  }, character(1), USE.NAMES = FALSE)
}

fmt_est_ci <- function(est, lo, hi, digits = 2, journal = NULL) {
  prof <- fl_journal(journal)
  style <- prof$est_ci_format %||% prof$key
  e <- .fl_num(est, digits); l <- .fl_num(lo, digits); h <- .fl_num(hi, digits)
  neg <- (lo < 0) | (hi < 0)
  out <- switch(style,
    nejm = sprintf("%s (%s to %s)", e, l, h),
    jama = ifelse(neg, sprintf("%s (95%% CI, %s to %s)", e, l, h),
                  sprintf("%s (95%% CI, %s-%s)", e, l, h)),
    ifelse(neg, sprintf("%s (95%% CI %s to %s)", e, l, h),
           sprintf("%s (95%% CI %s–%s)", e, l, h)))
  out[is.na(est) | is.na(lo) | is.na(hi)] <- "NA"
  out
}

# Table-column variant (no "95% CI" prefix): forest text columns use this.
.fl_est_ci_col <- function(est, lo, hi, digits = 2, journal = NULL) {
  prof <- fl_journal(journal)
  style <- prof$est_ci_format %||% prof$key
  e <- .fl_num(est, digits); l <- .fl_num(lo, digits); h <- .fl_num(hi, digits)
  neg <- (lo < 0) | (hi < 0)
  sep <- switch(style, nejm = " to ", jama = "-", "–")
  sep <- ifelse(neg, " to ", sep)
  ifelse(is.na(est), "", sprintf("%s (%s%s%s)", e, l, sep, h))
}

fmt_n_pct <- function(n, total, digits = 1) {
  stopifnot(length(n) == length(total) || length(total) == 1L)
  sprintf("%d (%s%%)", as.integer(n), .fl_num(100 * n / total, digits))
}
