# Working from anywhere: Claude Code cloud sessions

A cloud session is Claude Code running on Anthropic's servers on a copy of your GitHub repository. You
start and steer it from https://claude.ai/code or from the Claude phone app (Code tab), so you can move
the project forward without your computer. Anything the session changes comes back as a git branch.

## Set up (once per project, about 15 minutes)

1. **GitHub.** Install the GitHub CLI and sign in (`gh auth login`), then from the project folder:
   `./tools/cloud/go_remote.sh`. It makes the first commit, refuses if any data file is tracked, creates
   a **private** GitHub repository and pushes. (`DRY_RUN=1 ./tools/cloud/go_remote.sh` shows the steps.)
2. **Connect Claude.** At https://claude.ai/code, connect GitHub and allow the Claude app to access the
   repository. Cloud sessions need a paid Claude plan (Pro or above; on Enterprise, an admin must turn them on).
3. **Create an environment** for the project:
   - **Network access:** *Limited*, keep *Allow package managers* on, and add these **Allowed domains**:
     `p3m.dev`, `cloud.r-project.org`, `bioconductor.org` (R packages).
   - **Setup script:** paste the whole of `tools/cloud/environment_setup.sh`. It installs R, pandoc and the
     R packages once; the result is cached, so later sessions start quickly.
   - **Environment variables:** none. Anyone using the environment can read them, so never put passwords
     or tokens there.
4. **Start a session** on the repository with that environment. At the start, the project's hook
   (`tools/cloud/session_start.sh`) installs the Python packages, adds any R packages listed in
   `tools/cloud/r_packages.txt`, fetches cleared data (below) and tells Claude what is ready.

## Day to day

- Ask for one task per session ("add the sensitivity analysis from the plan", "rebuild the manuscript").
  Claude runs the pipeline in the cloud, commits, and pushes a branch.
- **See the results on the phone:** figures (`results/**/*.png`) and the Word files
  (`manuscript/submission/*.docx`) are committed in a remote-first project, so open them on the branch
  on GitHub. Ask Claude for a short summary of what changed and the key numbers (from the manifest).
- **Back on a laptop:** `git fetch && git switch <branch>` to look at a session's work, or merge its pull
  request on GitHub and `git pull`. `claude --teleport` moves a cloud session into a local terminal.
- From a laptop you can also send a task to the cloud: `claude --cloud "task"` (push your branch first).

## Data: what may go to the cloud

A cloud session runs on servers outside your institution, and its transcript is stored by Anthropic
for 30 days. So:

- **Default (`data.cloud_ok: false` in `config/study.yaml`):** the cloud session uses the synthetic demo
  data only. It can write and test code, make figures and draft text; real numbers come from a run on
  your laptop or Minerva/PMACS, pushed to GitHub as results. The guard hook blocks downloads into `data/`.
- **Cleared data (`data.cloud_ok: true`):** only when the data-use agreement and the IRB allow the data
  on an outside server: aggregate exports, or de-identified data your agreement explicitly permits.
  Set `cloud_cleared_by` (who confirmed it, and when) and list the files under `cloud_sources`
  (`url`, `dest` under `data/raw/`). If the host needs a key, add it in the environment as a **network
  secret** for that host, so the key never enters the session. `tools/cloud/fetch_data.py` downloads the
  files at the start of each session; they are never committed.
- **Never in the cloud:** identifiable patient data (PHI), UK Biobank, All of Us, Epic Cosmos and any
  source whose agreement says the data stay on approved systems, unless the lab's Claude organisation
  has a signed BAA with the HIPAA configuration and the IRB approves. Ask the PI if unsure.

Results stay aggregate in the cloud too: no rows in chat, counts under `privacy.min_cell` masked.
