"""00 setup: check the environment and, for the worked example, stage the demo data.

Reads:  config/study.yaml, vendor/figlib/demo_data/*.csv (when data.use_demo)
Writes: data/raw/demo/*.csv (synthetic, made-up patients), results/00_setup/environment.txt
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))  # noqa: E401,E702
import importlib.util
import platform
import shutil

from lib.paths import VENDOR, data_path, stage_results, study

cfg = study()
out = stage_results(__file__)

needed = ["pandas", "numpy", "scipy", "statsmodels", "lifelines", "yaml", "matplotlib"]
status = {m: bool(importlib.util.find_spec(m)) for m in needed}
status["labstats (vendor/stats)"] = bool(importlib.util.find_spec("labstats"))
status["figlib (vendor/figlib)"] = bool(importlib.util.find_spec("figlib"))
lines = [f"python {platform.python_version()}"] + [f"{'ok  ' if v else 'MISSING'} {k}" for k, v in status.items()]
(out / "environment.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))

if cfg["data"].get("use_demo"):
    src = VENDOR / "figlib" / "demo_data"
    dst = data_path("raw", "demo")
    if not src.is_dir():
        sys.exit("vendor/figlib/demo_data is missing: run `copier update --trust` to vendor figlib.")
    dst.mkdir(parents=True, exist_ok=True)
    n = 0
    for f in sorted(src.glob("*.csv")):
        shutil.copy2(f, dst / f.name)
        n += 1
    print(f"demo data: {n} synthetic CSVs staged in data/raw/demo/")

missing = [k for k, v in status.items() if not v and "figlib" not in k]
if missing:
    sys.exit("Install the missing packages first: pip install -r requirements.txt  (" + ", ".join(missing) + ")")
