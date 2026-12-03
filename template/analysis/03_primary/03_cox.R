# 03 primary analysis: Cox model, treated vs reference, as declared in study.yaml.
# Reads:  data/processed/analysis_cohort.csv
# Writes: results/03_primary/cox_models.csv (Table 2), stats manifest `primary`
# The primary family is declared in study.yaml (testing.families.primary) before this runs.
source(here::here("analysis/lib/paths.R"))
load_stats()
cfg <- study(); seed_everything()
require_family("primary", cfg)
out <- stage_results("03_primary")
o <- cfg$outcome; cv <- cfg$covariates

d <- read.csv(data_path("processed", "analysis_cohort.csv"))
models <- list(Unadjusted = character(), `Minimally adjusted` = unlist(cv$minimal),
               `Fully adjusted` = unlist(cv[[cfg$primary_model$covariates]]))
tab <- cox_table(d, o$time, o$event, "treated", models)
write.csv(tab, file.path(out, "cox_models.csv"), row.names = FALSE)

prim <- tab[tab$model == "Fully adjusted", ]; crude <- tab[tab$model == "Unadjusted", ]
write_stats("primary", list(
  n = prim$n,
  events = prim$events,
  hr = est_ci(prim$hr, prim$lower, prim$upper),
  p = p_value(prim$p),
  crude_hr = est_ci(crude$hr, crude$lower, crude$upper),
  ph_p = p_value(prim$ph_p)
), source = this_script())
print(tab[, c("model", "n", "events", "hr", "lower", "upper", "p", "ph_p")], digits = 3, row.names = FALSE)
if (isTRUE(prim$ph_p < 0.05)) message("WARNING: proportional-hazards check P<0.05. See vendor/stats/PLAYBOOK.md section 5.")
