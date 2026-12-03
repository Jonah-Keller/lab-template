# The stats manifest: results/stats_manifest.yaml, read by tools/manuscript/build_manuscript.py.
# R twin of stats/python/labstats/manifest.py: same entry forms, same section ownership.
#   write_stats("primary", list(hr = est_ci(0.78, 0.66, 0.92), p = p_value(0.003)), source = this_script())
# writes keys primary_hr, primary_p and records them under _producers$primary.

.sig <- function(v) if (is.numeric(v) && length(v) == 1 && !is.na(v)) signif(v, 6) else if (length(v) == 1 && is.na(v)) NULL else v

est_ci <- function(est, lo, hi, digits = NULL) {
  e <- list(est = .sig(est), lo = .sig(lo), hi = .sig(hi))
  if (!is.null(digits)) e$digits <- as.integer(digits)
  e
}
p_value <- function(p) list(value = .sig(p), type = "p")
value <- function(v, digits = NULL) { e <- list(value = .sig(v)); if (!is.null(digits)) e$digits <- as.integer(digits); e }
n_pct <- function(n, total, digits = 1, min_cell = NULL) {
  if (!is.null(min_cell) && n > 0 && n < min_cell) return(list(text = paste0("<", min_cell)))
  pct <- 100 * n / total
  list(n = as.integer(n), pct = round(pct, digits),
       text = sprintf("%s (%.*f%%)", format(n, big.mark = ","), digits, pct))
}
stat_text <- function(s) list(text = as.character(s))

.manifest_root <- function(start = getwd()) {
  d <- normalizePath(start)
  repeat {
    if (file.exists(file.path(d, "config", "study.yaml"))) return(d)
    p <- dirname(d)
    if (p == d) stop("No config/study.yaml above ", start, call. = FALSE)
    d <- p
  }
}

manifest_path <- function(root = .manifest_root()) file.path(root, "results", "stats_manifest.yaml")

read_stats <- function(path = manifest_path()) if (file.exists(path)) yaml::read_yaml(path) else list()

write_stats <- function(section, values, source, path = manifest_path(), prefix = TRUE) {
  key_ok <- function(k) grepl("^[a-z][a-z0-9_]*$", k)
  stopifnot(key_ok(section))
  root <- dirname(dirname(path))
  src <- tryCatch(sub(paste0("^", normalizePath(root), "/"), "", normalizePath(source)),
                  error = function(e) basename(source))
  data <- read_stats(path)
  producers <- data[["_producers"]]; if (is.null(producers)) producers <- list()
  data[["_producers"]] <- NULL
  for (old in unlist(producers[[section]]$keys)) data[[old]] <- NULL
  owner <- unlist(lapply(setdiff(names(producers), section), function(s) setNames(rep(s, length(producers[[s]]$keys)), unlist(producers[[s]]$keys))))
  keys <- character()
  for (k in names(values)) {
    full <- if (prefix) paste0(section, "_", k) else k
    if (full %in% names(owner)) stop("key '", full, "' is already written by section '", owner[[full]], "'", call. = FALSE)
    if (!key_ok(full)) stop("key '", full, "': lowercase letters, digits, underscores", call. = FALSE)
    v <- values[[k]]
    data[[full]] <- if (is.list(v)) v else .sig(v)
    keys <- c(keys, full)
  }
  producers[[section]] <- list(source = src, keys = as.list(keys))
  out <- c(list(`_producers` = producers[order(names(producers))]), data[order(names(data))])
  dir.create(dirname(path), showWarnings = FALSE, recursive = TRUE)
  tmp <- paste0(path, ".tmp")
  writeLines(c("# Written by the analysis producers (write_stats). Do not edit by hand.",
               yaml::as.yaml(out)), tmp)
  file.rename(tmp, path)
  invisible(path)
}
