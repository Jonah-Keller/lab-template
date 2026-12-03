# 05 supplement: sensitivity ladder, E-value and subgroup interactions.
# Reads:  data/processed/analysis_cohort.csv, study.yaml (sensitivity.ladder, subgroups)
# Writes: results/05_supplement/sensitivity_ladder.csv (full), sensitivity_table.csv (display), subgroups.csv, stats manifest `sensitivity`
# Families `sensitivity` (not adjusted) and `subgroups` (interaction P, BH) are declared in study.yaml.
source(here::here("analysis/lib/paths.R"))
load_stats()
cfg <- study(); seed <- seed_everything()
require_family("sensitivity", cfg)
sub_family <- require_family("subgroups", cfg)
out <- stage_results("05_supplement")
o <- cfg$outcome
d <- read.csv(data_path("processed", "analysis_cohort.csv"))

lad <- run_cox_ladder(d, o$time, o$event, "treated", cfg$sensitivity$ladder, seed = seed)
write.csv(lad, file.path(out, "sensitivity_ladder.csv"), row.names = FALSE)
est_ci_text <- function(e, l, h) sprintf("%.2f (%.2f to %.2f)", e, l, h)
if (have_figlib()) { source(file.path(VENDOR, "figlib", "R", "load.R")); fl_use_journal(cfg$journal); est_ci_text <- fmt_est_ci }
write.csv(data.frame(Analysis = lad$description, `Patients, n` = lad$n, `Events, n` = lad$events,
                     `Hazard ratio (95% CI)` = mapply(est_ci_text, lad$hr, lad$lower, lad$upper), check.names = FALSE),
          file.path(out, "sensitivity_table.csv"), row.names = FALSE)

pr <- read_stats()$primary_hr
hr <- c(pr$est, pr$lo, pr$hi)
ev <- evalue(hr[1], hr[2], hr[3], measure = cfg$sensitivity$evalue$measure,
             rare = isTRUE(cfg$sensitivity$evalue$rare_outcome))

rows <- list()
for (sg in cfg$subgroups) {
  x <- d[[sg$column]]
  d$sg_ <- if (!is.null(sg$cut)) as.integer(x >= sg$cut) else as.integer(x)
  d$int_ <- d$treated * d$sg_
  inter <- fit_cox(d, o$time, o$event, "int_", c("treated", "sg_"))
  for (lv in names(sg$levels)) {
    r <- fit_cox(d[d$sg_ == as.integer(lv), ], o$time, o$event, "treated")
    rows[[length(rows) + 1]] <- data.frame(subgroup = sg$label, name = sg$name, level = sg$levels[[lv]],
      n = r$n, events = r$events, hr = r$hr, lower = r$lower, upper = r$upper, p_interaction = inter$p)
  }
}
sub <- do.call(rbind, rows)
pint <- sub[!duplicated(sub$name), c("name", "p_interaction")]
pint$q_interaction <- if (identical(sub_family$method, "bh")) bh(pint$p_interaction) else pint$p_interaction
sub <- merge(sub, pint[, c("name", "q_interaction")], by = "name", sort = FALSE)
write.csv(sub, file.path(out, "subgroups.csv"), row.names = FALSE)

st <- list()
for (i in seq_len(nrow(lad))) st[[paste0(tolower(lad$level[i]), "_hr")]] <- est_ci(lad$hr[i], lad$lower[i], lad$upper[i])
st$evalue_point <- value(ev$evalue_point, digits = 2)
st$evalue_ci <- value(ev$evalue_ci, digits = 2)
st$hr_min <- value(min(lad$hr), digits = 2)
st$hr_max <- value(max(lad$hr), digits = 2)
for (i in seq_len(nrow(pint))) st[[paste0("p_interaction_", pint$name[i])]] <- p_value(pint$p_interaction[i])
write_stats("sensitivity", st, source = this_script())
print(lad[, c("level", "description", "n", "hr", "lower", "upper")], digits = 3, row.names = FALSE)
cat(sprintf("E-value %.2f (CI limit %.2f); subgroups -> results/05_supplement/subgroups.csv\n", ev$evalue_point, ev$evalue_ci))
