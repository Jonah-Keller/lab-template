"""python -m figlib.cortexkit atlas|laminar|expression --out file.pdf [--data folder] [--panel x]
[--dpi n] [--width inches] [--workflow my.png] [--estimate] [--write-demo folder]

Replaces the three argparse mains of the source kit (atlas.py, laminar.py, expression.py).
Without --data the synthetic demo (seed 42) is generated in memory.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

from . import DEMOS, FIGURES, MODULES, demo_data, figure, read, save  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m figlib.cortexkit", description=__doc__.split("\n")[0])
    ap.add_argument("figure", choices=FIGURES)
    ap.add_argument("--out", type=Path, help="output file; the suffix (.pdf .png .svg) sets the format")
    ap.add_argument("--data", type=Path, help="input folder (default: in-memory demo)")
    ap.add_argument("--panel", help="export one panel (letters as in the figure; atlas also 'legend')")
    ap.add_argument("--dpi", type=int, default=200)
    ap.add_argument("--width", type=float, help="page width in inches (default: the kit's own)")
    ap.add_argument("--workflow", type=Path, help="atlas: unlettered PNG/JPEG placed in panel a")
    ap.add_argument("--estimate", action="store_true",
                    help="laminar: estimate layer bounds from marker peaks (exploration only)")
    ap.add_argument("--write-demo", type=Path, metavar="FOLDER",
                    help="write the demo inputs to FOLDER as a template for your own data, then stop")
    a = ap.parse_args(argv)
    if a.write_demo:
        DEMOS[a.figure].write(a.write_demo)
        print(f"wrote {a.figure} demo inputs to {a.write_demo}")
        return 0
    if a.out is None:
        ap.error("--out is required")
    if a.panel and a.panel not in MODULES[a.figure].BOX:
        ap.error(f"--panel for {a.figure} must be one of {sorted(MODULES[a.figure].BOX)}")
    if a.workflow and a.figure != "atlas":
        ap.error("--workflow applies to the atlas figure only")
    if a.estimate and a.figure != "laminar":
        ap.error("--estimate applies to the laminar figure only")
    data = read(a.figure, a.data) if a.data else demo_data(a.figure)
    fig = figure(a.figure, data, panel=a.panel, width=a.width, dpi=a.dpi,
                 workflow=str(a.workflow) if a.workflow else None, estimate=a.estimate)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    save(fig, a.out, a.figure, a.panel, a.dpi)
    print(f"wrote {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
