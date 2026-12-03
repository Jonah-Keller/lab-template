# 00 setup: check the R environment and, for the worked example, stage the demo data.
# Reads:  config/study.yaml, vendor/figlib/demo_data/*.csv (when data.use_demo)
# Writes: data/raw/demo/*.csv (synthetic), results/00_setup/environment_R.txt
source(here::here("analysis/lib/paths.R"))
cfg <- study()
out <- stage_results("00_setup")

needed <- c("yaml", "here", "survival", "MatchIt", "MASS", "ggplot2", "patchwork", "flextable", "officer")
optional <- c("cobalt", "WeightIt", "gtsummary", "mice", "EValue", "tidycmprsk", "lme4", "marginaleffects")
have <- vapply(c(needed, optional), requireNamespace, logical(1), quietly = TRUE)
lines <- c(paste("R", getRversion()),
           sprintf("%-8s %s%s", ifelse(have, "ok", "MISSING"), names(have),
                   ifelse(names(have) %in% optional, " (optional)", "")),
           sprintf("%-8s figlib (vendor/figlib)", if (have_figlib()) "ok" else "MISSING"))
writeLines(lines, file.path(out, "environment_R.txt"))
cat(lines, sep = "\n")

if (isTRUE(cfg$data$use_demo)) {
  src <- file.path(VENDOR, "figlib", "demo_data")
  if (!dir.exists(src)) stop("vendor/figlib/demo_data is missing: run `copier update --trust`.", call. = FALSE)
  dst <- data_path("raw", "demo")
  dir.create(dst, showWarnings = FALSE, recursive = TRUE)
  f <- list.files(src, pattern = "\\.csv$", full.names = TRUE)
  file.copy(f, dst, overwrite = TRUE)
  cat(sprintf("demo data: %d synthetic CSVs staged in data/raw/demo/\n", length(f)))
}

miss <- names(have)[!have & names(have) %in% needed]
if (length(miss)) stop("Install first: install.packages(c(", paste0('"', miss, '"', collapse = ", "), "))", call. = FALSE)
