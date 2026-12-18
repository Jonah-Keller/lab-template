#!/usr/bin/env bash
# Put this project on GitHub as a PRIVATE repository, so Claude Code cloud sessions (claude.ai/code
# and the Claude phone app) can work on it without your computer. Run once, from the project:
#
#   ./tools/cloud/go_remote.sh            # repository named after the folder
#   ./tools/cloud/go_remote.sh my-name    # or give a name (OWNER/NAME for a lab organisation)
#   DRY_RUN=1 ./tools/cloud/go_remote.sh  # show what it would do
#
# It refuses to push if any data file is tracked by git. Then it prints the claude.ai/code steps
# (docs/REMOTE.md has them too).
set -euo pipefail
cd "$(dirname "$0")/../.."
NAME="${1:-$(basename "$PWD")}"
DRY="${DRY_RUN:-0}"
run() { if [ "$DRY" = "1" ]; then echo "  would run: $*"; else "$@"; fi; }

command -v git >/dev/null || { echo "git is not installed."; exit 1; }
command -v gh >/dev/null || { echo "Install the GitHub CLI first: https://cli.github.com (then: gh auth login)"; exit 1; }
if [ "$DRY" != "1" ] && ! gh auth status >/dev/null 2>&1; then
  echo "Sign in to GitHub first: gh auth login"; exit 1
fi

# 1. a git repository with a first commit (.gitignore keeps data/, .env and _private_phi/ out)
[ -d .git ] || run git init -q
if ! git rev-parse --verify HEAD >/dev/null 2>&1; then
  run git add .
  run git commit -q -m "Start from lab template"
fi

# 2. nothing patient-level may be tracked
bad=$(git ls-files 2>/dev/null | grep -E '(^|/)(data/(raw|interim|processed)/|_private_phi/)|(^|/)\.env' \
      | grep -v '/README.md$' || true)
if [ -n "$bad" ]; then
  echo "Stopped: these tracked files look like data or secrets. Remove them from git (git rm --cached) first:"
  echo "$bad" | head -20
  exit 1
fi

# 3. the private GitHub repository
if git remote get-url origin >/dev/null 2>&1; then
  echo "This project already has a GitHub remote: $(git remote get-url origin)"
  run git push -u origin HEAD
else
  run gh repo create "$NAME" --private --source . --remote origin --push
fi
URL=$(git remote get-url origin 2>/dev/null || echo "https://github.com/<you>/$NAME")

cat <<EOF

Done: $URL (private).

Now set up Claude Code in the cloud (once per project; docs/REMOTE.md has the details):
  1. Open https://claude.ai/code and connect GitHub; allow the Claude app to access this repository.
  2. Create an environment for it:
       Network access: Limited, keep "Allow package managers", and add these Allowed domains:
         p3m.dev
         cloud.r-project.org
         bioconductor.org
       Setup script: paste the whole of tools/cloud/environment_setup.sh
       Environment variables: none. Never put passwords or tokens there.
  3. Start a session on this repository with that environment, from the browser or the Claude phone
     app (Code tab). The first session takes a few minutes while R installs; later ones are quick.
  4. Each cloud session works on a branch and pushes it. On a laptop: git fetch && git switch <branch>
     (or git pull once the branch is merged) to get the same files.

Data: a cloud session uses the demo data unless config/study.yaml sets data.cloud_ok: true, which is
only for data the data-use agreement allows on an outside server. Read docs/REMOTE.md first.
EOF
