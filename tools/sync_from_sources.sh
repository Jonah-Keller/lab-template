#!/usr/bin/env bash
# Report drift between template files and the lab projects they came from (tools/PROVENANCE.md).
#
#   tools/sync_from_sources.sh            report only (default): one line per row
#   tools/sync_from_sources.sh --diff     also print a short diff for drifted "copy" rows
#   tools/sync_from_sources.sh --apply    refresh "copy" rows from their source (keeps the
#                                         provenance header); "adapted"/"pattern" rows are never touched
#
# Status per row:
#   same        copy row: identical to the source once the header lines are ignored
#   DRIFT       copy row: content differs (run with --diff to see, --apply to refresh)
#   newer       adapted/pattern row: the source changed after the adoption date -> port by hand
#   ok          adapted/pattern row: source unchanged since the adoption date
#   MISSING     the source path does not exist on this machine
# Exit code 1 when anything drifted or is newer, so it can run in CI or before a release.
set -uo pipefail
cd "$(dirname "$0")/.."

MODE="${1:-report}"
case "$MODE" in report|--diff|--apply) ;; *) echo "usage: $0 [--diff|--apply]" >&2; exit 2 ;; esac

strip_header() {  # drop leading provenance/comment lines that mention labkit/Adapted/Do not edit
  grep -v -E '^# (Adapted from|labkit:|Do not edit here)' "$1"
}

drift=0
while IFS='|' read -r _ tfile src mode date _; do
  tfile=$(echo "$tfile" | tr -d ' `'); src=$(echo "$src" | tr -d ' `'); mode=$(echo "$mode" | tr -d ' '); date=$(echo "$date" | tr -d ' ')
  [[ -z "$tfile" || "$tfile" == "Templatefile" || "$tfile" == ---* ]] && continue
  srcp="${src/#\~/$HOME}"
  if [[ ! -e "$srcp" ]]; then printf '%-8s %-55s <- %s\n' MISSING "$tfile" "$src"; continue; fi
  if [[ ! -e "$tfile" ]]; then printf '%-8s %-55s (template file not found)\n' MISSING "$tfile"; continue; fi
  if [[ "$mode" == copy ]]; then
    # names of people are scrubbed from copies (see PROVENANCE.md), so compare ignoring those lines too
    if diff -q <(strip_header "$srcp" | grep -v -E 'house style|Lab style') <(strip_header "$tfile" | grep -v -E 'house style|Lab style') >/dev/null; then
      printf '%-8s %-55s <- %s\n' same "$tfile" "$src"
    else
      printf '%-8s %-55s <- %s\n' DRIFT "$tfile" "$src"; drift=1
      [[ "$MODE" == --diff ]] && diff <(strip_header "$tfile") <(strip_header "$srcp") | head -40
      if [[ "$MODE" == --apply ]]; then
        { grep -E '^# (Adapted from|Do not edit here)' "$tfile"; strip_header "$srcp"; } > "$tfile.new" && mv "$tfile.new" "$tfile"
        echo "         applied: $tfile refreshed from $src (check for names of people before committing)"
      fi
    fi
  else
    # adapted/pattern: has the source (file, or any file in a folder) changed since the adoption date?
    newest=$(find "$srcp" -type f -newermt "$date 23:59:59" 2>/dev/null | head -1)
    if [[ -n "$newest" ]]; then
      printf '%-8s %-55s <- %s (changed after %s: %s)\n' newer "$tfile" "$src" "$date" "${newest/#$HOME/~}"; drift=1
    else
      printf '%-8s %-55s <- %s\n' ok "$tfile" "$src"
    fi
  fi
done < <(grep -E '^\| `' tools/PROVENANCE.md)
exit $drift
