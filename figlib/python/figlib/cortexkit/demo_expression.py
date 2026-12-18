"""Seeded, illustrative expression data for the expression figure.

Adapted from KundishoraLab/merscope-cortical-transplant/CortexKit/demo3.py (2026-12-18).
Changes: default seed 36 -> 42 (lab rule; checked that the hand-placed labels, arrows and
layer bounds in the generated config still fit the seed-42 data); the folder writer is a
`write(folder)` function instead of a script that overwrote an example folder in place.
"""

import numpy as np
import pandas as pd
import json
from pathlib import Path


def settings():
    genes = "ADRA2A B3GALT2 CBLN2 CUX2 ETV1 FOXP2 GLRA3 NECTIN3 NR4A2 PDE1A SYT6 TLE4 TOX AKR1C2 ATP2B4 CACNA1E COL24A1 COL6A1 CRYM FAM3C FXYD6 GABRA5 GRIK4 IGSF11 LGALS1 PCDH17 PENK PRSS12 RASGRF2 SCN3B TMEM163 TPBG TRMT9B".split()
    adult = "6 56 236 234 56 5 2 23 6 56 6 6 56 6 236 236 2356 3456 2356 5 2356 56 46 23 35 6 236 34 23 236 356 356 456".split()
    fetal = "7 67 236 234 56 5 23 23 67 67 67 67 567 - 67 56 345 - 57 7 7 7 237 - - 3456 23 2 34 3456 456 34 37".split()
    table = [
        dict(
            gene=g,
            adult=a,
            fetal=b,
            bold=i < 13,
            note={
                13: "Nonspecific",
                17: "SVZ and IZ",
                23: "VZ and SVZ",
                24: "VZ and SVZ",
            }.get(i, ""),
        )
        for i, (g, a, b) in enumerate(zip(genes, adult, fetal, strict=True))
    ]
    v = "NR4A2 MLIP HCRTR2 CYP26A1 HS3ST4 TLE4 FOXP2 KCTD12 RGS6 ATP2B4 SERPINI1 KLHL1 VAT1L OPCML CRYM RASGRF2 FEZF2 GABRG3 BCL11B TOX FOXP1 ETV1 SOX9 NPNT TAFA1 RORB NEUROD1 KCNH5 KITLG DISP3 TMOD1 POU3F4 CBLN2 SRM CPNE8 PRSS12 STK32B INSM1 KIF26B CUX2".split()
    h = "CBLN2 PCDH17 SRM FSTL5 VSTM2L NEUROG2 TOX STK32B CPNE8 SYBU FGFBP3 NR2F1 NR4A2 MET SOX9 SORCS1 ETV1 TAFA1 FOXP1 ARFGEF3 OPCML NEFM PPP3CA NEUROD6".split()
    pairs = [
        ["EN-IT-L2/3-A2", "EN-IT-L3-P"],
        ["EN-IT-L4-A", "EN-IT-L4-late"],
        ["EN-IT-L5/6-1", "EN-IT-L5/6-P"],
        ["EN-ET-L6-A", "EN-ET-L6-P"],
        ["EN-ET-SP-A", "EN-ET-SP-P1"],
    ]
    stages = ["GW15", "GW20", "GW22", "GW34"]
    areas = ["PFC", "M1", "S1", "Par", "T", "V2", "V1"]
    regions = ["PFC", "M1", "Par", "V2"]
    return dict(
        table=table,
        adult_title="Adult layer markers",
        fetal_title="GW20–GW22 expression patterns",
        violins=v,
        highlights=[["KCTD12"] * 2, ["RASGRF2"] * 2, ["SOX9"] * 2, ["POU3F4", "SRM"]],
        bandwidth=0.047,
        guides={"PFC": [0.70, 0.54, 0.41, 0.27], "V2": [0.785, 0.642, 0.49, 0.30]},
        stages=stages,
        areas=[
            ["PFC", "Par", "T", "V2", "V1"],
            ["PFC", "M1", "Par", "T", "V2", "V1"],
            areas[:-1],
            areas[:-1],
        ],
        layers="L2 L3 L4 L5 L6 SP IZ oSVZ iSVZ VZ".split(),
        regions=regions,
        region_labels=["PFC", "PMC/M1", "Par", "V2"],
        focus="CBLN2",
        zrange=[-0.4, 6],
        bar_um=500,
        selected={},
        genes=["CPNE8", "B3GNT2", "SRM", "STK32B", "VSTM2L", "PENK"],
        arrows=[
            ["flat"],
            ["down", "flat"],
            ["up", "down"],
            ["up", "down"],
            ["up", "down"],
            ["up", "up"],
        ],
        annotations=["L2", "L2", "L6", "L6", "L2", "L2", "L2"],
        codes=[
            (s + " FOXP2 TLE4").split()
            for s in [
                "CBLN2 RORB ETV1",
                "CUX2 PTK2B ETV1",
                "CUX1 RORB FOXP1",
                "TMOD1 RORB ETV1",
            ]
        ],
        pairs=pairs,
        dot_genes=h,
        dot_areas=["PFC", "M1", "Par", "T", "V2", "V1"],
        dot_labels=["PFC", "M1", "Par", "Temp", "V2", "V1"],
        dot_stages=stages[1:3],
        eligible=["EN-IT", "EN-ET"],
    )


def generate(seed=42):
    r = np.random.default_rng(seed)
    c = settings()
    genes = list(dict.fromkeys(c["violins"] + c["genes"] + c["dot_genes"]))
    frames = []
    for t, (week, areas) in enumerate(zip(c["stages"], c["areas"])):
        for area in areas + (["PFC"] if t == 1 else []):
            sample = f"S{len(frames):02d}"
            c["selected"].setdefault(week + "/" + area, sample)
            p = ["PFC", "M1", "S1", "Par", "T", "V2", "V1"].index(area)
            n = (
                24500
                if t == 2 and area in ("PFC", "V2")
                else 11500 if t == 2 or area == "PFC" else 2300
            )
            u = r.random(n)
            depth = r.uniform(0, [1.75, 1.89, 1.82, 1.20][t], n)
            depth[: n // 3] = r.beta(1.55, 3, n // 3)
            cd = 1 - depth
            # Use curved section coordinates and a separate intrinsic depth variable.
            if area == "PFC" and t == 2:
                theta = (u - 0.5) * 1.96
                radius = 9800 - 3900 * depth
                x = radius * np.sin(theta) * 1.19
                y = (
                    9800
                    - radius * np.cos(theta)
                    + 135 * np.sin(13 * u)
                    + r.normal(0, 70, n)
                )
                X = x * 0.82 + y * 0.57
                Y = -0.57 * x + 0.82 * y
            else:
                X = 10000 * u
                Y = (
                    4300 * depth
                    + 1250 * (u - 0.44) ** 2
                    + 150 * np.sin(4 * u)
                    + r.normal(0, 55, n)
                )
            borders = np.array(c["guides"].get(area, [0.74, 0.57, 0.45, 0.29]))
            edges = np.r_[1 - borders, 1, 1.19, 1.34, 1.58, 1.72]
            idx = np.searchsorted(edges, depth)
            idx = np.clip(idx, max(0, 2 - t), 4 if t == 3 else 9)
            layer = np.array(c["layers"])[idx]
            if t == 2 and area == "PFC":
                layer[idx == 9] = "iSVZ"
            st = np.full(n, "Other", dtype="<U32")
            if t == 2 and area in c["regions"]:
                k = c["regions"].index(area)
                for j, (first, second) in enumerate(c["pairs"]):
                    mu = [0.19, 0.397, 0.596, 0.824, 1.09][j]
                    use = (abs(depth - mu) < 0.16) & (
                        r.random(n)
                        < 0.49 * np.exp(-0.5 * ((depth - mu) / (0.066 + 0.01 * j)) ** 2)
                    )
                    if j == 0:
                        use &= r.random(n) < [0.99, 0.73, 0.34, 0.35][k]
                    f = [
                        [0.94, 0.73, 0.08, 0.025],
                        [0.69, 0.56, 0.32, 0.12],
                        [0.52, 0.81, 0.34, 0.24],
                        [0.82, 0.65, 0.47, 0.15],
                        [0.81, 0.70, 0.43, 0.16],
                    ][j][k]
                    st[use] = np.where(r.random(use.sum()) < f, first, second)
            cls = np.where(
                np.char.startswith(st, "EN-ET"),
                "EN-ET",
                np.where(
                    st != "Other",
                    "EN-IT",
                    np.where((depth < 1.2) & (r.random(n) < 0.79), "EN-IT", "Other"),
                ),
            )
            d = dict(
                sample=sample,
                stage=week,
                area=area,
                layer=layer,
                subtype=st,
                cell_class=cls,
                x=X,
                y=Y,
                cd=np.where(cd >= 0, cd, np.nan),
                tangent=u,
                depth=depth,
                plot_depth=depth
                + 0.068 * np.sin(5 * u + p * 0.72)
                + 0.085 * (u - 0.4) ** 2
                + r.normal(0, 0.044, n),
            )
            for g in genes:
                peak = 0.06 + 0.90 * min(1, genes.index(g) / len(c["violins"]))
                sd = 0.085 + (genes.index(g) % 5) * 0.024
                if p >= 5:
                    peak += 0.06
                if g in ["KCTD12", "RASGRF2", "SOX9"] and p >= 5:
                    peak += 0.29
                if g in ["POU3F4", "SRM", "CBLN2"] and p >= 5:
                    peak = 0.27
                amp = 0.87
                if g in c["dot_genes"]:
                    j = c["dot_genes"].index(g)
                    center = [0.4, 3.9, 5.6][int(j >= 9) + int(j >= 14)]
                    amp = 0.31 + 3.95 * np.exp(
                        -0.5
                        * ((p - center + 0.5 * np.sin(j)) / (1.02 + 0.23 * (j % 3)))
                        ** 2
                    )
                if g in c["genes"] or g == c["focus"]:
                    j = ([c["focus"]] + c["genes"]).index(g)
                    peak = (
                        [0.87, 0.88, 0.66, 0.91, 0.86, 0.84, 0.88][j]
                        if p < 3
                        else [0.24, 0.65, 0.54, 0.27, 0.64, 0.66, 0.68][j]
                    )
                    sd = [0.21, 0.19, 0.32, 0.18, 0.18, 0.15, 0.18][j]
                    amp = [0.19, 1.45, 3.25, 0.86][t] * (
                        [1, 1, 0.43, 0.24, 0.19, 0.22, 0.16][p]
                    )
                    amp *= [
                        [1, 1, 1, 1],
                        [0.8, 2, 1, 3],
                        [4, 2.2, 0.43, 1.35],
                        [1, 1.2, 1, 0.17],
                        [0.6, 0.4, 1, 0.31],
                        [0.35, 0.7, 1, 0.28],
                        [0.6, 0.19, 0.7, 5],
                    ][j][t]
                rate = 0.09 + amp * (0.072 + np.exp(-0.5 * ((cd - peak) / sd) ** 2))
                if g in ["SRM", "PENK"]:
                    rate += 0.52 * np.exp(-(((cd + 0.47) / 0.13) ** 2)) * (t < 2)
                d[g] = r.poisson(rate).astype("int16")
            frames.append(pd.DataFrame(d))
    return pd.concat(frames, ignore_index=True), c


def write(folder):
    """Write cells.csv.gz and expression.json (the --data layout) to folder."""
    p = Path(folder)
    p.mkdir(exist_ok=True, parents=True)
    d, c = generate()
    d.to_csv(
        p / "cells.csv.gz",
        index=False,
        float_format="%.5f",
        compression={"method": "gzip", "compresslevel": 4},
    )
    (p / "expression.json").write_text(json.dumps(c, indent=2))
