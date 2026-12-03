# 04 figures: Figure 1 (cohort flow) and Figure 2 (Kaplan-Meier), through figlib only.
# Reads:  results/01_cohort/consort.csv, data/processed/analysis_cohort.csv
# Writes: results/04_figures/fig1_consort.{pdf,png}, fig2_km.{pdf,png}
# Registered in manuscript/registry.yaml (fig_consort, fig_km). Statistics go in captions.
source(here::here("analysis/lib/paths.R"))
require_figlib()  # quits cleanly with a message if figlib is not vendored yet
cfg <- study()
out <- stage_results("04_figures")

steps <- read.csv(proj_path("results", "01_cohort", "consort.csv"))
fl_save(fl_consort(steps), file.path(out, "fig1_consort"), width = "single", height_mm = 110)

d <- read.csv(data_path("processed", "analysis_cohort.csv"))
d$arm <- ifelse(d$treated == 1, cfg$exposure$label, cfg$exposure$reference_label)
p <- fl_km(d, time = cfg$outcome$time, event = cfg$outcome$event, group = "arm",
           xlab = sprintf("Time since cohort entry (%s)", cfg$outcome$time_unit))
fl_save(p, file.path(out, "fig2_km"), width = "single", height_mm = 90)
cat("figures: results/04_figures/fig1_consort, fig2_km (pdf + png)\n")
