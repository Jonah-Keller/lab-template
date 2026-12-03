---
name: handoff
description: Write a handoff note so a fresh session can continue this task without the long history. Use when the session is getting long, when switching to a different task, or at the end of a working day. Use it instead of compacting.
---

# Handoff

A new session that reads one short note works better than a long session that has been compacted.

1. Write `docs/handoff/<YYYY-MM-DD>_<short-topic>.md` with these sections, in plain words, under about 60 lines in total:
   - **Goal**: what the student is trying to get done, in one or two sentences.
   - **State**: what is finished and verified, what is half-done, and the exact last command run and its result.
   - **Decisions**: choices made in this session and why. Link the `docs/decisions/` records you wrote.
   - **Open questions** for the student or PI.
   - **Next steps**: a numbered list, the first one concrete enough to start on straight away.
   - **Files**: the paths touched or to look at, as `path:line` where it helps.
2. No patient-level data, real names or unmasked small counts in the note.
3. Tell the student the path and suggest they start a new session with: "Read docs/handoff/<file> and continue."
