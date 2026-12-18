#!/usr/bin/env bash
# SessionStart hook (.claude/settings.json). Does nothing on a laptop. In a Claude Code cloud
# session (CLAUDE_CODE_REMOTE=true) it installs the project's Python and R packages and, only if
# config/study.yaml says data.cloud_ok: true, downloads the cleared data (tools/cloud/fetch_data.py).
# What it prints goes to Claude as session context; the full log is /tmp/lab_session_start.log.
[ "${CLAUDE_CODE_REMOTE:-}" = "true" ] || exit 0
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
LOG=/tmp/lab_session_start.log
status=()
{
  if [ -f requirements.txt ]; then
    [ -x .venv/bin/python ] || uv venv -q .venv
    uv pip install -q --python .venv/bin/python -r requirements.txt && echo "python ok"
  fi
} >>"$LOG" 2>&1 && status+=("Python packages: ok") || status+=("Python packages: FAILED (see $LOG)")
if command -v Rscript >/dev/null 2>&1; then
  Rscript -e 'p <- trimws(readLines("tools/cloud/r_packages.txt")); p <- p[nzchar(p) & !startsWith(p, "#")];
              m <- setdiff(p, rownames(installed.packages())); if (length(m)) install.packages(m);
              cat(length(m), "installed\n")' >>"$LOG" 2>&1 \
    && status+=("R packages: ok") || status+=("R packages: FAILED (see $LOG)")
else
  status+=("R: not installed. Paste tools/cloud/environment_setup.sh into this environment's setup script (docs/REMOTE.md).")
fi
command -v pandoc >/dev/null 2>&1 || status+=("pandoc: missing, so the Word build will fail (environment_setup.sh installs it).")
PY=python3; [ -x .venv/bin/python ] && PY=.venv/bin/python
status+=("Data: $("$PY" tools/cloud/fetch_data.py 2>>"$LOG" || echo "fetch FAILED (see $LOG)")")
# keep the venv on PATH for the rest of the session
[ -n "${CLAUDE_ENV_FILE:-}" ] && [ -d .venv ] && echo "export PATH=\"$PWD/.venv/bin:\$PATH\"" >>"$CLAUDE_ENV_FILE"
echo "Cloud session setup (tools/cloud/session_start.sh):"
printf '  - %s\n' "${status[@]}"
echo "  Rules for cloud sessions: CLAUDE.md, section 'Working from the phone'."
exit 0
