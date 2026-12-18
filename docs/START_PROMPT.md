# Start a project: the prompt to paste into Claude Code

Open a terminal in your home folder, run `claude`, and paste everything in the box below. Claude
installs what is missing, creates your project from the lab template, puts it on GitHub so you can work
from your phone, and starts the analysis plan with you.

```text
I'm a student in the lab and want to start a new research project from the lab template
https://github.com/Jonah-Keller/lab-template (read its README.md and docs/ONBOARDING.md first).
Walk me through the setup one step at a time. Ask me before any step that installs software,
creates an account or repository, or pushes anything, and explain each step in one or two lines.

1. Check my tools and help me install what is missing: git, the GitHub CLI (gh), uv, R 4.3 or later,
   pandoc, and copier (`uv tool install copier`). If gh is not signed in, have me run `gh auth login`
   myself.

2. Ask me these questions in one go, suggesting answers where you can, then wait for my answers:
   project title; a short folder name (lowercase, dashes); my name; the PI; lab (kundishora,
   neurovert, elab, other); target journal (nejm, jama, jns, nature, natneuro); language (r, python, both);
   study design (cohort, case_control, cross_sectional, rct_secondary, omics, other); data source;
   and whether I want to work from anywhere (browser or phone), which is the default.

3. Create the project with copier, non-interactively, using my answers:
   copier copy --trust --defaults gh:Jonah-Keller/lab-template ~/projects/<folder> \
     --data project_name="<title>" --data student_name="<me>" --data pi_name="<PI>" \
     --data lab=<lab> --data journal=<journal> --data languages=<language> \
     --data study_design=<design> --data data_source="<source>" --data remote_first=<true|false>
   Then install the packages from the project README and run `./REGENERATE.sh` on the demo data to
   show me that the pipeline, figures and Word files build. Show me the results folder briefly.

4. If I chose to work from anywhere: run `./tools/cloud/go_remote.sh` in the project (it creates a
   PRIVATE GitHub repository), then walk me through docs/REMOTE.md in the project: connecting GitHub at
   claude.ai/code, creating the environment (network allowed domains p3m.dev, cloud.r-project.org,
   bioconductor.org; paste tools/cloud/environment_setup.sh as the setup script; no environment
   variables), and starting my first cloud session from the Claude phone app.
   Otherwise make the first commit locally.

5. Explain the data rules in plain words before I bring any real data: patient-level data never goes
   into the chat or into git; small counts are masked; in cloud sessions only demo data is used unless
   my data-use agreement allows data on outside servers and the PI has cleared it (data.cloud_ok in
   config/study.yaml). UK Biobank, All of Us, Epic Cosmos and PHI never go to the cloud.

6. Finish with a short summary: where the project is, its GitHub link, how I open it on my phone, and
   the next step, which is to open Claude Code in the project and type /plan-analysis.
```

**After this:** every session starts in the project folder (or in a cloud session on its repository).
The project's own `CLAUDE.md`, skills (`/plan-analysis`, `/stats-check`, `/make-figure`, `/new-stage`,
`/build-manuscript`, `/reviewer-pass`, `/verify`, `/handoff`) and hooks take it from there.
