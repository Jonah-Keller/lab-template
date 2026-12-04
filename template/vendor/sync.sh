#!/usr/bin/env bash
# Vendor the lab's shared code into this project, so the project runs on its own.
#
#   bash vendor/sync.sh <template-source> <journal>
#
# copier runs this after `copier copy` and after every `copier update`. You can run it by hand
# with the path to your clone of the lab template (e.g. bash vendor/sync.sh ~/lab-template nejm).
#
# What it does
#   vendor/figlib/            <- <template>/figlib/              (figure library, R + Python)
#   vendor/stats/             <- <template>/stats/               (statistics helpers + PLAYBOOK.md)
#   vendor/manuscript/        <- <template>/tools/manuscript/    (Markdown -> Word builder)
#   vendor/journals/<j>/      <- <template>/journals/<j>/        (journal rules, CSL)
#   vendor/journals/_shared/  <- <template>/journals/_shared/    (metadata + registry templates)
#   manuscript/source/        <- <template>/journals/<j>/ skeleton files, ONLY files that do not
#                                exist yet (your manuscript is never overwritten)
#   manuscript/metadata.yaml  <- journals/_shared/metadata.yaml, only if missing (journal: set)
#   vendor/VERSION            template git sha + date
#
# vendor/ is generated: never edit it here. Fix the template and re-sync.
# A piece the template does not have yet is skipped with a message; nothing fails.
set -uo pipefail

SRC="${1:-}"
JOURNAL="${2:-}"
if [[ -z "$SRC" || ! -d "$SRC" ]]; then
  echo "usage: bash vendor/sync.sh <path-to-lab-template> <journal>" >&2
  exit 1
fi
if [[ -z "$JOURNAL" ]]; then
  JOURNAL=$(sed -n 's/^journal: *//p' .copier-answers.yml 2>/dev/null | tr -d '"' | head -1)
fi
DST="$(pwd)"
mkdir -p "$DST/vendor" "$DST/manuscript/source"

missing=()
copy_dir() {  # copy_dir <src-subdir> <dst-subdir>; replaces the destination
  local from="$SRC/$1" to="$DST/$2"
  if [[ -d "$from" ]] && [[ -n "$(ls -A "$from" 2>/dev/null)" ]]; then
    rm -rf "$to"
    mkdir -p "$to"
    # no caches, galleries or build artefacts in a project's vendor/
    rsync -a --exclude '__pycache__' --exclude '*.egg-info' --exclude '.pytest_cache' \
      --exclude 'gallery' --exclude '.DS_Store' "$from/" "$to/"
    echo "  vendored $1 -> $2"
  else
    missing+=("$1")
    echo "  SKIP $1: not in the template yet (ask the template owner; re-run this script later)"
  fi
}

echo "vendor/sync.sh: $SRC -> $DST (journal: ${JOURNAL:-none})"
copy_dir figlib vendor/figlib
# the figure API contract travels with figlib, so Claude can read it inside a project
[[ -f "$SRC/docs/FIGURE_API.md" && -d "$DST/vendor/figlib" ]] && cp "$SRC/docs/FIGURE_API.md" "$DST/vendor/figlib/FIGURE_API.md"
copy_dir stats vendor/stats
copy_dir tools/manuscript vendor/manuscript
if [[ -n "$JOURNAL" ]]; then
  copy_dir "journals/$JOURNAL" "vendor/journals/$JOURNAL"
  copy_dir "journals/_shared" "vendor/journals/_shared"
  meta_src="$SRC/journals/_shared/metadata.yaml"
  if [[ -f "$meta_src" && ! -e "$DST/manuscript/metadata.yaml" ]]; then
    sed "s/^journal:.*/journal: $JOURNAL/" "$meta_src" > "$DST/manuscript/metadata.yaml"
    echo "  manuscript/metadata.yaml created from journals/_shared (fill in the {{PLACEHOLDERS}})"
  fi
  # manuscript skeleton: copy only files the student does not have yet
  skel="$SRC/journals/$JOURNAL"
  if [[ -d "$skel" ]]; then
    n_new=0
    while IFS= read -r f; do
      rel="${f#$skel/}"
      [[ "$rel" == journal.yaml || "$rel" == *.csl || "$rel" == README* || "$rel" == reference.docx ]] && continue
      if [[ ! -e "$DST/manuscript/source/$rel" ]]; then
        mkdir -p "$(dirname "$DST/manuscript/source/$rel")"
        cp "$f" "$DST/manuscript/source/$rel"
        n_new=$((n_new + 1))
      fi
    done < <(find "$skel" -type f ! -name '.DS_Store')
    echo "  manuscript/source: $n_new new skeleton file(s) from journals/$JOURNAL (existing files kept)"
  fi
fi

sha=$(git -C "$SRC" rev-parse --short HEAD 2>/dev/null || echo "no-git")
dirty=""
[[ -n "$(git -C "$SRC" status --porcelain 2>/dev/null | head -1)" ]] && dirty=" (uncommitted changes in template)"
{
  echo "template: lab-template"
  echo "sha: ${sha}${dirty}"
  echo "synced: $(date +%Y-%m-%d)"
  echo "journal: ${JOURNAL}"
  [[ ${#missing[@]} -gt 0 ]] && echo "missing: ${missing[*]}"
} > "$DST/vendor/VERSION"
echo "  wrote vendor/VERSION (template $sha)"
if [[ ${#missing[@]} -gt 0 ]]; then
  echo "NOTE: not vendored yet: ${missing[*]}. The example stages that need them will say so and skip."
fi
exit 0
