# lab-template

A project template for the lab's clinical and translational research (neurosurgery and neurology outcomes, cohort studies, UK Biobank, TriNetX, Epic Cosmos, proteomics, spatial). A student answers a few questions and gets a project that already knows how to plan the statistics, run the analysis, make journal-style figures and build the Word submission set, with Claude Code set up to help and to keep the house rules.

What is in it:

| Folder | What |
|---|---|
| `template/` | the project a student gets (copier template): numbered analysis stages with a worked example in R and Python, `config/study.yaml`, Claude Code skills and hooks, `REGENERATE.sh` |
| `figlib/` | figure library, one API in R and Python, journal profiles (NEJM, JAMA, JNS, Nature, Nature Neuroscience; CortexKit atlas figures in Python). Contract: `docs/FIGURE_API.md` |
| `stats/` | statistics playbook (`stats/PLAYBOOK.md`: which question, which model, which package) and thin helpers in R and Python |
| `journals/` | manuscript skeletons and rules per journal (limits, number style, citation style) |
| `tools/manuscript/` | Markdown + stats manifest + registry -> Word submission set |
| `tools/sync_from_sources.sh` | reports drift between template files and the lab projects they came from |

**New student? Paste the prompt in [`docs/START_PROMPT.md`](docs/START_PROMPT.md) into Claude Code.** How the pieces fit: `docs/ARCHITECTURE.md`. Student walkthrough: `docs/ONBOARDING.md`.

## Quick start (10 minutes)

1. **Install copier** (once):

   ```bash
   uv tool install copier          # or: pipx install copier
   ```

2. **Make your project** (answer the questions: title, names, lab, journal, R/Python/both, design, data source):

   ```bash
   copier copy --trust gh:Jonah-Keller/lab-template ~/projects/my-project
   cd ~/projects/my-project
   git init && git add . && git commit -m "Start from lab template"
   ```

   To work from anywhere (browser or the Claude phone app), run `./tools/cloud/go_remote.sh` in the new project instead of the `git init` line: it creates a private GitHub repository and prints the claude.ai/code setup (`docs/REMOTE.md` in the project).

   `--trust` lets the template run `vendor/sync.sh`, which copies `figlib`, `stats`, the manuscript builder and your journal's skeleton into the project.

3. **Install the analysis packages**:

   ```bash
   uv venv && uv pip install -r requirements.txt                       # Python
   Rscript -e 'install.packages(c("yaml","here","survival","MatchIt","MASS","ggplot2","patchwork","flextable","officer"))'   # R
   ```

4. **Run the worked example** (synthetic data, made-up patients):

   ```bash
   ./REGENERATE.sh --no-manuscript
   ```

   You get a cohort with CONSORT counts, Table 1, a Cox model, a Kaplan-Meier figure, a sensitivity ladder and `results/stats_manifest.yaml`.

5. **Open Claude Code in the project and plan your study**:

   ```bash
   claude
   ```

   then type `/plan-analysis`. Claude interviews you and writes `docs/analysis_plan.md` and `config/study.yaml`.

Later, `copier update --trust` inside the project pulls template fixes (your own files are kept; conflicts are shown).

## For the template owner

- Rules for changing this repo: `CLAUDE.md` (contract first, R/Python parity, provenance headers, galleries rebuild, never real data).
- Where each file came from in the lab projects: `tools/PROVENANCE.md`; check drift with `tools/sync_from_sources.sh` (add `--apply` to refresh).
- Test a change end to end: copy the repo to a scratch folder, commit, `copier copy --trust --defaults --data project_name=demo <copy> <out>`, then `./REGENERATE.sh` in `<out>`.
