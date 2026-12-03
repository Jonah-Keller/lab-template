#!/usr/bin/env python3
"""PreToolUse (Read|Grep|Glob|Edit|Write|MultiEdit|Bash): keep identifiable data out of Claude's context.

Blocks:
  - any access to `_private_phi/`, `.env` files, `data/config.json`, credential/secret/token files
  - Read / Grep of patient-level tables under data/ (csv, tsv, xlsx, parquet, rds, sav, dta, sas7bdat)
  - Bash read utilities (cat, head, tail, less, more, sed, awk, cut, column, xxd, strings, sort, uniq)
    aimed at those files, and `< file` redirections from them
  - Write / Edit into data/raw/ (raw data is read-only)

Allowed by design: running a script that reads the data and prints aggregates
(`python analysis/...`, `Rscript analysis/...`). The models must see the rows;
the transcript must not. Inspect data with summaries, never rows.

Pattern and protocol follow ~/ELab/BioMe-APOE-Tau/.claude/hooks/egress_context_guard.py
(simplified: path-based, no header sniffing). Exit 2 + stderr blocks the call.
"""
import json
import re
import sys

SECRET = re.compile(r"(^|[/\s'\"])(_private_phi(/|\b)|\.env(\.[\w-]+)?(\s|$|['\"])|data/config\.json|"
                    r"[\w-]*(credential|secret|token)s?[\w-]*\.(json|ya?ml|txt|csv)|id_rsa|\.pem\b)", re.I)
TABULAR = r"\.(csv|tsv|txt|xlsx?|parquet|feather|rds|rdata|sav|dta|sas7bdat|h5ad|pkl)\b"
DATA_FILE = re.compile(r"(^|[/\s'\"])data/(raw|interim|processed)/\S*" + TABULAR, re.I)
READ_UTILS = r"(cat|head|tail|less|more|sed|awk|gawk|cut|column|xxd|od|strings|sort|uniq|bat|nl|tac|csvlook|xsv)"
SEG = re.compile(r"(?:^|[|;&(`]|\$\()\s*" + READ_UTILS + r"\b[^|;&\n]*", re.M)

MSG_SECRET = ("Blocked: that path holds secrets or identifiers (_private_phi/, .env, data/config.json, credentials). "
              "These are never read into the conversation. If you need a value from it, ask the student.")
MSG_DATA = ("Blocked: that is patient-level data. Do not read rows into the conversation. Write or run a script "
            "that prints aggregates (counts, summary(), describe(), table(useNA='ifany')), with counts under "
            "privacy.min_cell masked.")


def block(msg: str) -> int:
    print(msg, file=sys.stderr)
    return 2


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    tool = data.get("tool_name", "")
    ti = data.get("tool_input") or {}
    if tool == "Bash":
        cmd = str(ti.get("command") or "")
        if SECRET.search(cmd):
            return block(MSG_SECRET)
        for seg in (m.group(0) for m in SEG.finditer(cmd)):
            if DATA_FILE.search(seg) or re.search(r"data/(raw|interim|processed)/\*", seg):
                return block(MSG_DATA)
        if re.search(r"<\s*['\"]?\S*data/(raw|interim|processed)/\S*" + TABULAR, cmd):
            return block(MSG_DATA)
        return 0
    path = str(ti.get("file_path") or ti.get("path") or "")
    target = " " + path + " " + str(ti.get("pattern") if tool == "Glob" else "") + " " + str(ti.get("glob") or "")
    if SECRET.search(target):
        return block(MSG_SECRET)
    if tool in ("Read", "Grep") and DATA_FILE.search(" " + path):
        return block(MSG_DATA)
    if tool in ("Write", "Edit", "MultiEdit") and re.search(r"(^|/)data/raw/", path) and not path.endswith("README.md"):
        return block("Blocked: data/raw/ is read-only. Derived data go to data/interim/ or data/processed/ "
                     "through an analysis script.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
