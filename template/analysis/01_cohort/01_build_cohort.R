# 01 cohort: apply the inclusion rules in config/study.yaml, count every exclusion.
# Reads:  data.raw_file (study.yaml)
# Writes: data/processed/analysis_cohort.csv (patient level: stays in data/, gitignored)
#         results/01_cohort/consort.csv (aggregate, figlib consort format)
#         stats manifest section `cohort` (plain keys: n_participants, followup_median, n_source, ...)
# Prints aggregate counts only, never rows.
source(here::here("analysis/lib/paths.R"))
load_stats()
cfg <- study(); seed_everything()
out <- stage_results("01_cohort")
min_cell <- cfg$privacy$min_cell

raw <- read.csv(proj_path(cfg$data$raw_file))
d <- raw
steps <- list(data.frame(step = 1, label = "Patients in source data", n = nrow(d), reason = "", excluded = NA))
st <- list(n_source = nrow(d))
for (i in seq_along(cfg$cohort$inclusion)) {
  rule <- cfg$cohort$inclusion[[i]]
  keep <- d[which(with(d, eval(parse(text = rule$expr)))), , drop = FALSE]
  dropped <- nrow(d) - nrow(keep)
  steps[[length(steps) + 1]] <- data.frame(step = 1, label = "", n = NA, reason = paste("Not meeting:", rule$label), excluded = dropped)
  st[[paste0("n_excluded_", i)]] <- stat_text(mask_count(dropped, min_cell))
  d <- keep
}
ex <- cfg$exposure
d$treated <- as.integer(d[[ex$column]] == ex$treated_level)
steps[[length(steps) + 1]] <- data.frame(step = 2, label = "Analysed", n = nrow(d), reason = "", excluded = NA)
write.csv(do.call(rbind, steps), file.path(out, "consort.csv"), row.names = FALSE, na = "")
dir.create(data_path("processed"), showWarnings = FALSE, recursive = TRUE)
write.csv(d, data_path("processed", "analysis_cohort.csv"), row.names = FALSE)

n <- nrow(d); nt <- sum(d$treated); ne <- sum(d[[cfg$outcome$event]])
st$n_participants <- n
rkm <- survival::survfit(survival::Surv(d[[cfg$outcome$time]], 1 - d[[cfg$outcome$event]]) ~ 1)
fq <- quantile(rkm, c(.25, .5, .75))$quantile  # reverse KM: median follow-up and IQR
st$followup_median <- stat_text(sprintf("%.1f %s (IQR, %.1f to %.1f)", fq[2], cfg$outcome$time_unit, fq[1], fq[3]))
st$n_treated <- n_pct(nt, n, min_cell = min_cell)
st$n_reference <- n_pct(n - nt, n, min_cell = min_cell)
st$n_events <- n_pct(ne, n, min_cell = min_cell)
write_stats("cohort", st, source = this_script(), prefix = FALSE)
cat(sprintf("cohort: %s in source -> %s analysed (%s %s, %s %s)\n", format(nrow(raw), big.mark = ","),
            format(n, big.mark = ","), nt, ex$label, n - nt, ex$reference_label))
