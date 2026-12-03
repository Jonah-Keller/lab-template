#!/usr/bin/env python3
"""PreToolUse (Write|Edit|MultiEdit): block bare figure saves outside vendor/.

Figures hit disk only through the figlib save helpers (`fl_save()` in R,
`figlib.save()` in Python), which apply the journal's size, fonts and formats
and write PDF + PNG. A bare `ggsave(`, `plt.savefig(` or `fig.savefig(` in
project code bypasses all of that, so this hook refuses the edit.

Protocol (Claude Code hooks): JSON on stdin; exit 2 with a message on stderr
blocks the tool call and shows the message to Claude; exit 0 allows it.
Format follows ~/ELab/BioMe-APOE-Tau/.claude/hooks/egress_context_guard.py
(never break a tool call on a parse error).
"""
import json
import re
import sys

BARE = re.compile(r"(?<![\w.])ggsave\s*\(|\bplt\.savefig\s*\(|\b\w*fig\w*\.savefig\s*\(|\bpyplot\.savefig\s*\(")
CODE_EXT = (".py", ".R", ".r", ".Rmd", ".qmd", ".ipynb")


def new_text(ti: dict) -> str:
    parts = [ti.get("content") or "", ti.get("new_string") or ""]
    for e in ti.get("edits") or []:
        parts.append(e.get("new_string") or "")
    return "\n".join(parts)


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    ti = data.get("tool_input") or {}
    path = str(ti.get("file_path") or "")
    if not path.endswith(CODE_EXT) or "/vendor/" in path or path.startswith("vendor/"):
        return 0
    lines = [ln for ln in new_text(ti).splitlines() if not ln.lstrip().startswith("#")]
    hit = next((m.group(0) for ln in lines for m in [BARE.search(ln)] if m), None)
    if hit:
        print(f"Blocked: bare figure save '{hit.strip()}' in {path}. Save figures only through figlib: "
              "R `fl_save(p, file.path(out, \"fig2_km\"), width = \"single\", height_mm = 90)`, "
              "Python `figlib.save(fig, out / \"fig2_km\")`. It applies the journal style and writes PDF + PNG. "
              "Then register the figure in manuscript/registry.yaml (see the make-figure skill).", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
