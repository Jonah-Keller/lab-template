#!/usr/bin/env bash
# Setup script for a Claude Code cloud environment (claude.ai/code -> environment -> "Setup script").
# Paste this whole file into that box. It runs as root on Ubuntu 24.04 before Claude starts, and its
# result is cached, so keep it under ~5 minutes: R packages come as prebuilt Linux binaries from
# Posit Package Manager. Network access for the environment must allow p3m.dev and
# cloud.r-project.org (see docs/REMOTE.md). Python, uv and gh are already in the image.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
# R, pandoc (the manuscript builder), Arial-metric fonts (Liberation Sans stands in for Arial),
# and the system libraries the R graphics/Word packages link against.
apt-get install -y -qq --no-install-recommends r-base r-base-dev pandoc fonts-liberation fontconfig \
  libcurl4-openssl-dev libssl-dev libxml2-dev libfontconfig1-dev libfreetype6-dev libharfbuzz-dev \
  libfribidi-dev libpng-dev libjpeg-dev libtiff5-dev >/dev/null
fc-cache -f >/dev/null
# binary R packages for this Ubuntu release
cat > /etc/R/Rprofile.site <<'RPROFILE'
local({
  options(repos = c(CRAN = "https://p3m.dev/cran/__linux__/noble/latest"),
          HTTPUserAgent = sprintf("R/%s R (%s)", getRversion(),
                                  paste(getRversion(), R.version$platform, R.version$arch, R.version$os)),
          Ncpus = max(1L, parallel::detectCores() - 1L))
})
RPROFILE
# keep this list in step with tools/cloud/r_packages.txt (this script cannot read the repo)
Rscript -e 'install.packages(c("yaml","here","survival","MatchIt","MASS","ggplot2","patchwork","flextable","officer","systemfonts"))'
echo "lab-template cloud environment ready: $(R --version | head -1); $(pandoc --version | head -1)"
