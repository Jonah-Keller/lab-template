# make_gallery.R: render every panel x journal from demo data.
#   Rscript figlib/R/make_gallery.R            (from the repo root, or anywhere)
# Writes figlib/gallery/R/<journal>/<panel>.png (+ composite.png). File names match the
# Python gallery: <panel> is the contract name without the fl_ prefix.
# Sourcing this file (e.g. from tests) only defines fl_gallery_panels(); it renders when run
# with Rscript.

.gallery_here <- local({
  h <- NULL
  for (i in rev(seq_len(sys.nframe()))) {
    f <- sys.frame(i)$ofile
    if (!is.null(f)) { h <- dirname(normalizePath(f)); break }
  }
  if (is.null(h)) {
    a <- grep("^--file=", commandArgs(FALSE), value = TRUE)
    h <- if (length(a)) dirname(normalizePath(sub("^--file=", "", a[1]))) else getwd()
  }
  h
})
if (!exists("fl_use_journal")) source(file.path(.gallery_here, "load.R"))

.demo <- function(name) {
  utils::read.csv(file.path(dirname(.gallery_here), "demo_data", paste0(name, ".csv")),
                  stringsAsFactors = FALSE, check.names = FALSE)
}

# Heatmap demo matrix (features x samples, row z-scores), written by make_demo_data.py.
.demo_matrix <- function() {
  as.matrix(utils::read.csv(file.path(dirname(.gallery_here), "demo_data", "heatmap.csv"),
                            row.names = 1, check.names = FALSE))
}

# The worked calls, shared with Python: demo_data/examples.yaml.
.fl_examples <- function() {
  yaml::read_yaml(file.path(dirname(.gallery_here), "demo_data", "examples.yaml"))
}

.example_data <- function(name) {
  if (name == "heatmap") .demo_matrix() else .demo(name)
}

# Returns list(panel_name = list(plot, width, height_mm)).
fl_gallery_panels <- function(journal) {
  ex <- .fl_examples()
  j <- journal
  out <- lapply(names(ex), function(p) {
    e <- ex[[p]]
    d <- .example_data(e$data)
    if (p == "consort") d <- fl_consort_steps(d)
    if (p == "forest") d$group[is.na(d$group)] <- ""
    args <- lapply(c(e$args, e$journal_args[[j]]), function(v) if (is.list(v)) unlist(v) else v)
    args <- c(args, lapply(e$extra, .example_data))
    plot <- do.call(get(paste0("fl_", p)), c(list(d), args, list(journal = j)))
    list(plot, e$layout, e$height)
  })
  stats::setNames(out, names(ex))
}

fl_render_gallery <- function(out_root = file.path(dirname(.gallery_here), "gallery", "R"),
                              journals = names(.fl_profiles()), formats = "png") {
  n <- 0L
  for (j in journals) {
    fl_use_journal(j)
    out <- file.path(out_root, j)
    panels <- fl_gallery_panels(j)
    for (nm in names(panels)) {
      pp <- panels[[nm]]
      fl_save(pp[[1]], file.path(out, nm), width = pp[[2]], height_mm = pp[[3]], journal = j,
              formats = formats)
      n <- n + 1L
    }
    comp <- fl_compose(list(panels$km[[1]], panels$volcano[[1]], panels$violin[[1]],
                            panels$love[[1]]), ncol = 2, journal = j)
    fl_save(comp, file.path(out, "composite"), width = "double", height_mm = 150, journal = j,
            formats = formats)
    n <- n + 1L
    cat(sprintf("gallery: %s done\n", j))
  }
  invisible(n)
}

if (sys.nframe() == 0L) {
  n <- fl_render_gallery()
  cat(sprintf("gallery: %d files written\n", n))
}
