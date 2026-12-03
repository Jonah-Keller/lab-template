# 02 Table 1: baseline characteristics by exposure, with standardized differences.
# Reads:  data/processed/analysis_cohort.csv
# Writes: results/02_table1/table1.csv, table1.docx (house flextable style), stats manifest section `baseline`
source(here::here("analysis/lib/paths.R"))
load_stats()
cfg <- study()
out <- stage_results("02_table1")
cv <- cfg$covariates
d <- read.csv(data_path("processed", "analysis_cohort.csv"))
d$arm <- ifelse(d$treated == 1, cfg$exposure$label, cfg$exposure$reference_label)

t1 <- table_one(d, "arm", continuous = unlist(cv$continuous), categorical = unlist(cv$categorical),
                nonnormal = unlist(cv$nonnormal), labels = cv$labels, min_cell = cfg$privacy$min_cell)
write.csv(t1, file.path(out, "table1.csv"), row.names = FALSE)

if (requireNamespace("flextable", quietly = TRUE) && requireNamespace("officer", quietly = TRUE)) {
  source(file.path(VENDOR, "stats", "R", "style_flextable.R"))
  ft <- style_flextable(flextable::flextable(t1), caption = "Table 1. Baseline characteristics")
  save_flextable_docx(ft, file.path(out, "table1.docx"), orient = "portrait",
                      footnote = "SMD, standardized mean difference. Counts below the disclosure threshold are masked.")
}

smds <- suppressWarnings(as.numeric(t1$smd))
st <- list(baseline_max_smd = value(max(smds, na.rm = TRUE), digits = 2),
           baseline_n_imbalanced = sum(smds >= 0.1, na.rm = TRUE))
for (v in unlist(cv$continuous)) st[[paste0(v, "_mean")]] <- value(mean(d[[v]], na.rm = TRUE), digits = 1)
write_stats("baseline", st, source = this_script(), prefix = FALSE)
cat(sprintf("table 1: %d rows, max SMD %.2f -> results/02_table1/\n", nrow(t1), max(smds, na.rm = TRUE)))
