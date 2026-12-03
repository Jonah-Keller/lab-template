#!/usr/bin/env bash
# Regenerate every result of the paper from the data, in stage order, then build the manuscript.
#
#   analysis/00_setup        environment check (+ demo data)
#   analysis/01_cohort       inclusion rules -> analysis cohort, CONSORT counts
#   analysis/02_table1       Table 1
#   analysis/03_primary      primary model -> results/stats_manifest.yaml
#   analysis/04_figures      figures through figlib
#   analysis/05_supplement   sensitivity ladder, subgroups, E-value
#   ... any stage you add (/new-stage), run in numeric order
#   manuscript               vendor/manuscript/build_manuscript.py -> manuscript/submission/
#
# Usage:
#   ./REGENERATE.sh                 everything
#   ./REGENERATE.sh --from 03       start at stage 03 (earlier outputs must exist)
#   ./REGENERATE.sh --only 04       one stage
#   ./REGENERATE.sh --no-manuscript stop after the analysis stages
#
# Within a stage, scripts run in name order. When a script exists in both R and Python
# (same name, .R and .py), the language in config/study.yaml (pipeline.language) runs.
# A failing script stops the run.
set -euo pipefail
cd "$(dirname "$0")"

FROM="00"; ONLY=""; MANUSCRIPT=1
while [[ $# -gt 0 ]]; do
  case "$1" in
    --from) FROM="$2"; shift 2 ;;
    --only) ONLY="$2"; shift 2 ;;
    --no-manuscript) MANUSCRIPT=0; shift ;;
    -h|--help) sed -n '2,20p' "$0"; exit 0 ;;
    *) echo "unknown option $1" >&2; exit 1 ;;
  esac
done

PY="${PYTHON:-}"
if [[ -z "$PY" ]]; then
  if [[ -x .venv/bin/python ]]; then PY=.venv/bin/python; else PY=python3; fi
fi
LANG_PREF=$(sed -n 's/^ *language: *\([a-z]*\).*/\1/p' config/study.yaml | head -1)
LANG_PREF="${LANG_PREF:-r}"
export LANG=${LANG:-en_US.UTF-8} LC_ALL=${LC_ALL:-en_US.UTF-8}

run() {
  local f="$1"
  echo "==> $f"
  case "$f" in
    *.py) "$PY" "$f" ;;
    *.R)  Rscript "$f" ;;
  esac
}

for stage in analysis/[0-9][0-9]_*/; do
  stage="${stage%/}"; num="$(basename "$stage" | cut -c1-2)"
  [[ -n "$ONLY" && "$num" != "$ONLY" ]] && continue
  [[ "$num" < "$FROM" ]] && continue
  echo "== stage $(basename "$stage")"
  for f in "$stage"/[0-9]*.py "$stage"/[0-9]*.R; do
    [[ -e "$f" ]] || continue
    stem="${f%.*}"
    if [[ -e "$stem.py" && -e "$stem.R" ]]; then
      if [[ "$f" == *.py && "$LANG_PREF" != "python" ]] || [[ "$f" == *.R && "$LANG_PREF" == "python" ]]; then
        continue
      fi
    fi
    echo "$f"
  done | sort | while read -r f; do run "$f"; done
done

if [[ $MANUSCRIPT -eq 1 && -z "$ONLY" ]]; then
  echo "== lint manuscript numbers"
  "$PY" tools/check_manuscript_numbers.py || echo "   (fix the flagged numbers: cite them from the manifest)"
  if [[ -f vendor/manuscript/build_manuscript.py ]]; then
    echo "== build manuscript"
    PYTHONPATH="vendor/figlib/python${PYTHONPATH:+:$PYTHONPATH}" "$PY" vendor/manuscript/build_manuscript.py \
      --project . --journals-dir vendor/journals || { echo "manuscript build failed (see the missing keys above)" >&2; exit 1; }
  else
    echo "SKIP manuscript: vendor/manuscript/build_manuscript.py not vendored yet (copier update --trust)"
  fi
fi
echo "done."
