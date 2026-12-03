#!/usr/bin/env python3
"""PostToolUse (Write|Edit|MultiEdit): warnings Claude sees after an edit (never blocks).

1. Absolute paths: `/Users/...`, `/home/...`, `C:\\Users\\...` in a code or config file.
   Code uses analysis/lib/paths.{py,R} (project-root discovery) instead.
2. Typed numbers: after an edit under manuscript/source/*.md, runs
   tools/check_manuscript_numbers.py on that file and reports what it flags.

Output: JSON with hookSpecificOutput.additionalContext (shown to Claude), exit 0.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ABS = re.compile(r"(/Users/[^/\s'\"]+|/home/[^/\s'\"]+|[A-Z]:\\\\?Users\\\\?)")
CHECK_EXT = (".py", ".R", ".r", ".sh", ".yaml", ".yml", ".qmd", ".Rmd", ".toml", ".json")


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    ti = data.get("tool_input") or {}
    path = str(ti.get("file_path") or "")
    if not path or "/vendor/" in path:
        return 0
    notes = []
    p = Path(path)
    if path.endswith(CHECK_EXT) and p.exists():
        hits = sorted({m.group(1) for m in ABS.finditer(p.read_text(errors="ignore"))})
        if hits:
            notes.append(f"{p.name} contains absolute path(s) {hits[:3]}. Use the project path helper "
                         "(Python: lib.paths.path/data_path; R: proj_path/data_path) so the code runs on any machine.")
    if "/manuscript/source/" in path and path.endswith(".md") and p.exists():
        root = next((d for d in p.parents if (d / "config" / "study.yaml").exists()), None)
        lint = root / "tools" / "check_manuscript_numbers.py" if root else None
        if lint and lint.exists():
            r = subprocess.run([sys.executable, str(lint), str(p)], capture_output=True, text=True)
            if r.returncode:
                notes.append("Manuscript number lint:\n" + r.stdout[-2500:] +
                             "Cite numbers from results/stats_manifest.yaml with {{ stat(\"key\") }}.")
    if notes:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse",
                                                 "additionalContext": "\n".join(notes)}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
