#!/usr/bin/env python3
"""Download the project's cloud-cleared data into data/raw/ (docs/REMOTE.md).

Run by tools/cloud/session_start.sh at the start of a Claude Code cloud session; it also works on a
laptop. It reads config/study.yaml:

    data:
      cloud_ok: true                       # the DUA / IRB allow this data on an outside server
      cloud_cleared_by: "PI, 2026-12-18"   # required with cloud_ok
      cloud_sources:
        - url: https://data.example.org/export/cohort.csv
          dest: data/raw/cohort.csv

With cloud_ok false (the default) it downloads nothing, and the session uses the demo data.
Credentials never go in this file or in the repo: give the host a network secret in the cloud
environment (the proxy adds the key, so it never enters the session). Prints one status line,
never file contents.
"""
from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _load_study() -> dict:
    try:
        import yaml
    except ImportError:
        sys.exit("pyyaml is not installed (pip install -r requirements.txt)")
    return yaml.safe_load((ROOT / "config" / "study.yaml").read_text()) or {}


def main() -> int:
    data = _load_study().get("data") or {}
    if data.get("cloud_ok") is not True:
        print("demo data only (data.cloud_ok is false in config/study.yaml)")
        return 0
    if not str(data.get("cloud_cleared_by") or "").strip():
        print("not downloaded: data.cloud_ok is true but data.cloud_cleared_by is empty; "
              "record who confirmed the data-use agreement allows cloud use")
        return 1
    sources = data.get("cloud_sources") or []
    if not sources:
        print("cloud_ok is true but data.cloud_sources is empty; nothing to download")
        return 0
    raw = (ROOT / "data" / "raw").resolve()
    done, total = 0, 0
    for s in sources:
        url, dest = str(s.get("url", "")), str(s.get("dest", ""))
        target = (ROOT / dest).resolve()
        if not url.startswith("https://"):
            print(f"not downloaded: {dest or '?'} needs an https:// url")
            return 1
        if raw not in target.parents or Path(dest).is_absolute():
            print(f"not downloaded: dest {dest!r} must be a relative path under data/raw/")
            return 1
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_name(target.name + ".part")
        with urllib.request.urlopen(url, timeout=120) as r, open(tmp, "wb") as f:
            while chunk := r.read(1 << 20):
                f.write(chunk)
        tmp.replace(target)
        done += 1
        total += target.stat().st_size
    print(f"downloaded {done} cleared file(s), {total / 1e6:.1f} MB, into data/raw/ "
          f"(cleared by {data['cloud_cleared_by']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
