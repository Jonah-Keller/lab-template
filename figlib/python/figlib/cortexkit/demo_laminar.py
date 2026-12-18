"""Simulated cortical sections for the laminar figure. No experimental data.

Adapted from KundishoraLab/merscope-cortical-transplant/CortexKit/demo2.py (2026-12-18).
Changes: default seed 18 -> 42 (lab rule; checked that the hand-placed labels, arrows and
layer bounds in the generated config still fit the seed-42 data); the folder writer is a
`write(folder)` function instead of a script that overwrote an example folder in place.
"""

import numpy as np
import pandas as pd
import json
from pathlib import Path
from matplotlib import colormaps, colors


def generate(seed=42):
    rng = np.random.default_rng(seed)
    groups = dict(
        mature="EN-L2-4 EN-IT-L3-late EN-IT-L4-late EN-ET-L5-1 EN-IT-L6-late".split(),
        young="EN-L2-1 EN-IT-L3-A EN-IT-L4-1 EN-ET-L5-1 EN-IT-L6-1".split(),
        et=[
            "EN-ET-" + s
            for s in "L5-1 L6-V1 L5/6 L6-A SP-early3 L6-early4 L6-P SP-early4 SP-early2 SP-3 SP-A SP-early1 L6-early1 L6-early3 SP-early5 SP-2 SP-1 SP-5 SP-4 SP-P2 SP-P1 SP-V1T2 SP-V1T1".split()
        ],
        deep=[
            "EN-IT-" + s
            for s in "L4-1 Hip L6-2 L5-1 L4/5-early L4/5-late L4/5-1 L6-1 L6-late L5/6-P".split()
        ],
        upper=[
            "EN-IT-" + s
            for s in "L3-V1 L2/3-A2 L3-A L3/4-1 L2/3-A1 L3/4-early L4-A L4-V1 L3-late L3/4-P L3/4-P2 L3-P L4-late L3/4-T".split()
        ],
        inter="IN-CGE4 IN-CGE1 INP-LGE1 IN-CGE5 IN-CGE2 IN-VZ/LGE2 IN-CGE3 IN-MGE4 IN-MGE2 INP-VZ-GE1 IN-SST-NPY IN-VIP-late INP-VZ IN-GE1 IN-MGE5 IN-GE2 INP-LGE2 IN-SST3 IN-VZ/LGE1 IN-MGE1 IN-SST1 INP-VZ/GE2 IN-SST4 IN-MGE3".split(),
    )
    mc = ["#e92c16", "#eca51b", "#00ea24", "#172eec", "#e830e7"]
    tab = [colors.to_hex(c) for c in colormaps["tab20"].colors]
    pal = dict(
        mature=mc,
        young=mc,
        et=tab + ["#42448b", "#6b6cb5", "#707d42"],
        deep=tab[::2],
        upper=tab[:14],
        inter=[
            colors.to_hex(c)
            for c in colors.LinearSegmentedColormap.from_list(
                "vio",
                [
                    "#5532d7",
                    "#1687ce",
                    "#36cdbf",
                    "#94f0b2",
                    "#b8e68c",
                    "#eeae62",
                    "#d62c23",
                ],
            )(np.linspace(0, 1, 24))
        ],
    )
    ids = ["GW15-PFC", "GW20-PFC", "GW22-PFC", "GW22-V2", "GW34-PFC"]
    cfg = dict(
        series=ids[:3],
        comparison=ids[3],
        last=ids[4],
        groups=groups,
        colors=pal,
        samples={},
        bar_um=500,
        bandwidth=0.021,
        violin_bandwidth=0.075,
        titles=["EN-ET H3 subtypes", "Deep-layer EN-IT", "Upper-layer EN-IT"],
        marker_title="Layer-defining EN H3 subtypes",
    )
    data = []
    for i, key in enumerate(ids):
        week, area = key.split("-")
        width = [3150, 3150, 3350, 3350, 3600][i]
        edges = [
            [0.71, 0.5],
            [0.73, 0.56, 0.32],
            [0.71, 0.55, 0.45, 0.32],
            [0.79, 0.66, 0.52, 0.36],
            [0.92, 0.76, 0.63, 0.53],
        ][i]
        layers = (
            ["L3/4", "L5", "L6"]
            if i == 0
            else ["L3", "L4", "L5", "L6"] if i == 1 else ["L2", "L3", "L4", "L5", "L6"]
        )
        marker = groups["mature" if i == 4 else "young"][-len(layers) :]
        meta = dict(
            stage=week,
            area=area,
            view=[0, 0, width],
            layers=layers,
            bounds=edges,
            markers=[[m] for m in marker],
        )
        if i >= 2 and i != 3:
            meta["arrows"] = {
                "IN-SST1": 0.84 if i == 4 else 0.59,
                "IN-SST4": 0.84 if i == 4 else 0.59,
            }
        cfg["samples"][key] = meta

        def add(name, z):
            u = rng.random(len(z))
            if i == 4:
                top = (
                    0.083
                    + 0.031 * np.cos(10 * u)
                    + 0.52 * np.maximum(0, (u - 0.62) / 0.38) ** 2
                )
                v = (
                    top
                    + (1.03 + 0.14 * np.sin(6 * u)) * (1 - z)
                    + rng.normal(0, 0.027, len(z))
                )
            else:
                top = (
                    [0.2, 0.195, 0.124, 0.174][i]
                    + [0.31, 0.14, 0.31, 0.04][i]
                    * (u - [0.51, 0.76, 0.34, 0.45][i]) ** 2
                    + 0.008 * np.sin(9 * u)
                )
                v = (
                    top
                    + (1 - z) * [0.21, 0.323, 0.398, 0.38][i]
                    + rng.normal(0, 0.019, len(z))
                )
            data.append(
                pd.DataFrame(
                    dict(
                        sample=key,
                        subtype=name,
                        x=width * u,
                        y=width * v,
                        cd=np.where((z >= 0) & (z <= 1), z, np.nan),
                    )
                )
            )

        def normal(mu, s, n):
            a = rng.normal(mu, s, n)
            return 1 - abs(1 - a % 2)

        # Muted tissue includes cells beyond the normalized cortical plate.
        add(
            "Other",
            rng.uniform(
                [-0.95, -0.69, -0.46, -0.35, -0.32][i],
                [1.12, 1.31, 1.24, 1.17, 1.16][i],
                [8800, 14800, 18200, 17000, 13800][i],
            ),
        )
        means = [
            [0.80, 0.60, 0.33],
            [0.85, 0.57, 0.48, 0.21],
            [0.855, 0.636, 0.493, 0.4, 0.21],
            [0.9, 0.736, 0.583, 0.45, 0.24],
            [0.962, 0.844, 0.68, 0.58, 0.43],
        ][i]
        counts = [
            [180, 72, 670],
            [730, 830, 775, 1670],
            [440, 2570, 500, 960, 1510],
            [525, 1280, 375, 380, 520],
            [650, 2530, 1000, 135, 1850],
        ][i]
        spreads = [
            [0.05, 0.08, 0.08],
            [0.073, 0.074, 0.108, 0.095],
            [0.058, 0.075, 0.057, 0.049, 0.094],
            [0.055, 0.07, 0.062, 0.05, 0.089],
            [0.019, 0.055, 0.03, 0.035, 0.05],
        ][i]
        for name, mu, n, s in zip(marker, means, counts, spreads):
            add(name, normal(mu, s, n))
        if i < 2:
            continue
        for j, name in enumerate(groups["et"][1:]):
            if i == 4 and j > 10:
                continue
            mu = [
                0.32,
                0.31,
                0.275,
                0.24,
                0.21,
                0.195,
                0.17,
                0.19,
                0.155,
                0.14,
                0.16,
                0.135,
                0.115,
                0.1,
                0.085,
                0.11,
                0.065,
                0.08,
                0.05,
                0.06,
                0.065,
                0.055,
            ][j] + [0, 0, 0, 0.026, 0.211][i]
            n = int(rng.integers(35, 245))
            if j == 5 and i == 3:
                n = 610
            if i == 4:
                n = 125 if j < 6 else 58
            add(name, normal(mu, 0.067 + (j % 3) * 0.012, n))
        for j, name in enumerate(groups["deep"]):
            if name in marker:
                continue
            mu = [0.48, 0.46, 0.195, 0.31, 0.44, 0.41, 0.44, 0.22, 0.18, 0.35][j] + [
                0,
                0,
                0,
                0.042,
                0.243,
            ][i]
            n = [290, 280, 385, 1480, 355, 1150, 365, 260, 940, 295][j]
            if i == 3 and j == 8:
                n = 2050
            if i == 4:
                n = 800 if j == 5 else 112
            add(name, normal(mu, 0.065 if i < 4 else 0.045, n))
        for j, name in enumerate(groups["upper"]):
            if name in marker:
                continue
            mu = [
                0.77,
                0.78,
                0.63,
                0.71,
                0.87,
                0.79,
                0.575,
                0.56,
                0.672,
                0.621,
                0.583,
                0.69,
                0.56,
                0.68,
            ][j] + [0, 0, 0, 0.065, 0.169][i]
            n = int(rng.integers(60, 360))
            if i == 2 and j == 1:
                n = 3510
            if i == 3 and j == 12:
                n = 3780
            if i == 4:
                n //= 4
            add(name, normal(min(mu, 0.97), 0.092 if i != 4 else 0.047, n))
        if i == 3:
            continue
        for j, name in enumerate(groups["inter"]):
            if j in ([0, 6] if i == 2 else [0, 6, 15, 17]):
                continue
            n = 230
            if j in (20, 22):
                z = normal(0.84 if i == 4 else 0.59, 0.053 if i == 4 else 0.169, n)
            else:
                a, b = (1, 1) if i == 2 else (0.95, 2.4) if j < 9 else (3.8, 1.15)
                z = np.r_[
                    rng.beta(a, b, n), normal([0.15, 0.87, 0.46, 0.8][j % 4], 0.17, 100)
                ]
            add(name, z)
    return pd.concat(data, ignore_index=True), cfg


def write(folder):
    """Write cells.csv.gz and laminar.json (the --data layout) to folder."""
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    data, cfg = generate()
    data.to_csv(folder / "cells.csv.gz", index=False, float_format="%.5f")
    (folder / "laminar.json").write_text(json.dumps(cfg, indent=2))
