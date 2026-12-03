# 00_registry.R: the provenance registry for per-journal panel versions. Loaded first (file name sorts
# first), so style_<journal>_*.R files can call .fl_register_source() at top level. Dispatch itself is in
# zz_dispatch.R, loaded last.
if (!exists(".fl_sources", inherits = FALSE)) .fl_sources <- new.env()

.fl_register_source <- function(journal, panel, source) {
  assign(paste(journal, panel, sep = "::"), source, envir = .fl_sources)
  invisible(NULL)
}
