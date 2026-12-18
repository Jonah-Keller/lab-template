"""Seeded illustration for the atlas figure. No measured expression or patient data.

Adapted from KundishoraLab/merscope-cortical-transplant/CortexKit/demo.py (2026-12-18).
Changes: default seed 17 -> 42 (lab rule; checked that the hand-placed labels, arrows and
layer bounds in the generated config still fit the seed-42 data); the folder writer is a
`write(folder)` function instead of a script that overwrote an example folder in place.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import json

names = "RG1 oRG1 Astro-late1 tRG vRG-late IPC-oSVZ IPC-SVZ-1 IPC-iSVZ IPC-SVZ-2 IPC-VZ/SVZ EN-IZ-1 EN-L2 EN-IZ-2 EN-oSVZ-1 EN-oSVZ-2 EN-IT-L6 EN-IT-L4 EN-IT-L4/5 EN-IT-L3/4 EN-IT-L2/3 EN-ET-SP-early EN-ET-SP-P EN-ET-L5/6 EN-ET-L6-early EN-ET-SP IN-SST IN-CGE INP-VZ/GE IN-VZ/GE IN-MGE EC Astro-1 OPC".split()
colors = "92cf52 97d159 9ed567 a9db7d c4e5a3 04ae53 10b35a 1fb766 40c27a 82d5a7 febf25 fdc823 fcce41 fdd561 fedd7d 2099d0 fca8a7 b672fb c6e42b fd2b04 00aeec 0fb4f0 d6abfc 41c2f1 80d6f7 325496 4b69a1 667fad 7d92b9 95a7c8 c797fe 6f329d 8d58b1".split()
classes = "RG IPC EN-ET IN EN-Mig EN-IT EC Glia".split()
groups = "RG IPC EN-Mig EN-IT EN-ET IN EC Glia".split()
genes = "SPARCL1 CSPG5 SOX2 GAD2 SST LHX6 CCN1 GLI3 AQP4 MOXD1 NHLH1 EOMES PENK NEUROG1 IGFBP1 NEUROD2 DISP3 MEPH1 PRSS12 SATB2 NR4A2 TRIM3 PARD3 B3GALT2 FEZF2 SV2B NEFM KCNH5".split()
refs = "Glyc Choroid Epithelial Mural Microglia Astrocyte OPC IN-CTX-CGE1 IN-CTX-CGE2 IN-CTX-MGE1 IN-CTX-MGE2 IN IN-STR RG RG-div1 vRG RG-div2 RG-early oRG IPC-EN1 IPC-div1 IPC-EN2 IPC-div2 IPC EN-early1 EN-early2 EN-late EN-ripc-3 EN-IT-2 EN-PTC-1 EN-IT-1 EN-PTC-2 EN-IT-3".split()


def generate(seed=42, n=420000):
    rng = np.random.default_rng(seed)
    cfg = dict(
        classes=dict(
            zip(
                classes,
                [
                    "#" + c
                    for c in "92cf52 00ae53 00aeec 325496 ffc400 ff0000 c797fe 6f329d".split()
                ],
            )
        ),
        types={
            g: dict(zip(names[a:b], ["#" + c for c in colors[a:b]]))
            for g, a, b in zip(
                groups, [0, 5, 10, 15, 20, 25, 30, 31], [5, 10, 15, 20, 25, 30, 31, 33]
            )
        },
        labels=dict(
            zip(
                classes,
                [
                    [540, 1008],
                    [520, 918],
                    [262, 985],
                    [478, 1060],
                    [428, 875],
                    [312, 832],
                    [565, 815],
                    [416, 733],
                ],
            )
        ),
        leaders={"Glia": [460, 768]},
        rows=["GW15", "GW20", "GW22", "GW34"],
        cols=["PFC", "PMC/M1", "Par", "V2"],
        heights=[1, 2, 2, 1],
        layers="MZ CP SP IZ oSVZ iSVZ VZ".split(),
        tiles={},
        bar_um=500,
        borders=["#eb6157", "#edd642", "#28eddf", "#524bc9"],
        order=[
            names[i]
            for i in [
                30,
                31,
                2,
                32,
                25,
                26,
                27,
                28,
                29,
                0,
                1,
                3,
                4,
                5,
                6,
                7,
                8,
                9,
                10,
                11,
                12,
                13,
                14,
                20,
                21,
                22,
                23,
                24,
                15,
                16,
                17,
                18,
                19,
            ]
        ],
        expression_range=[-2, 6],
        expression_ticks=[0, 2, 4],
        reference_colors=dict(
            zip(
                refs,
                [
                    "#" + c
                    for c in ["e6ccfa"] * 4
                    + ["bc9bd2"] * 3
                    + ["9bafcc"] * 6
                    + ["cae8ac"] * 6
                    + ["7bd7ab"] * 5
                    + ["ffe087"] * 5
                    + ["82d9f6"] * 2
                    + ["fb8282"] * 2
                ],
            )
        ),
    )
    # Each spline station holds horizontal position, depth, local spread and type index.
    paths = [
        (
            32,
            [
                (262, 1094, 2, 20),
                (254, 1030, 9, 21),
                (259, 976, 12, 20),
                (288, 932, 14, 22),
                (300, 893, 10, 16),
                (286, 855, 9, 15),
                (312, 818, 10, 17),
                (357, 845, 12, 19),
                (325, 895, 10, 16),
                (290, 928, 7, 17),
            ],
        ),
        (
            20,
            [
                (272, 862, 3, 15),
                (310, 866, 15, 16),
                (359, 852, 13, 18),
                (392, 869, 6, 13),
                (441, 866, 14, 12),
                (460, 899, 17, 10),
                (458, 955, 10, 11),
            ],
        ),
        (
            19,
            [
                (447, 960, 4, 14),
                (444, 919, 14, 11),
                (483, 875, 11, 8),
                (517, 901, 11, 7),
                (537, 931, 12, 5),
                (551, 979, 7, 1),
                (571, 1056, 4, 3),
            ],
        ),
        (
            11,
            [
                (535, 1094, 1, 3),
                (533, 1021, 7, 2),
                (560, 992, 8, 0),
                (569, 1014, 6, 1),
                (556, 1054, 9, 4),
                (577, 1092, 1, 0),
            ],
        ),
        (
            12,
            [
                (459, 1111, 1, 25),
                (470, 1070, 13, 26),
                (451, 1059, 5, 25),
                (489, 1076, 8, 29),
                (487, 1017, 10, 28),
                (471, 984, 5, 31),
            ],
        ),
        (
            3,
            [
                (439, 951, 2, 10),
                (477, 989, 12, 32),
                (520, 1050, 7, 31),
                (527, 1076, 1, 26),
            ],
        ),
        (
            1,
            [
                (333, 944, 1, 16),
                (362, 993, 5, 17),
                (371, 979, 3, 27),
                (389, 1027, 1, 29),
            ],
        ),
        (0.8, [(571, 841, 3, 30), (577, 849, 5, 30), (586, 867, 1, 30)]),
        (0.6, [(450, 766, 3, 31), (460, 773, 3, 32), (467, 734, 1, 26)]),
        (0.6, [(471, 862, 2, 6), (490, 748, 1, 15)]),
    ]
    out = []
    for weight, P in paths:
        z = rng.uniform(0, len(P) - 1, round(n * weight / 100))
        x, y, s = [np.interp(z, np.arange(len(P)), p) for p in np.array(P).T[:3]]
        t = np.array(P, int)[
            np.rint(z + rng.normal(0, 0.18, len(z))).astype(int).clip(0, len(P) - 1), 3
        ]
        out.append(
            np.c_[x + rng.normal(size=len(z)) * s, -y + rng.normal(size=len(z)) * s, t]
        )
    U = np.vstack(out)
    rng.shuffle(U)
    data = []
    for i, row in enumerate(cfg["rows"]):
        for j, col in enumerate(cfg["cols"]):
            b = np.array(
                [
                    [0, 0.07, 0.19, 0.35, 0.55, 0.85, 0.94, 1],
                    [0, 0.035, 0.11, 0.22, 0.45, 0.8, 0.94, 1],
                    [0, 0.03, 0.12, 0.28, 0.67, 0.88, 0.96, 1],
                    [0, 0.08, 0.38, 0.62, 1],
                ][i]
            )
            b[1:-1] += rng.uniform(-0.015, 0.015, len(b) - 2)
            width = [3900, 3000, 2450, 5100][i]
            cfg["tiles"][row + "/" + col] = dict(
                bounds=b.tolist(),
                width_um=width,
                center_um=[width / 2, width * cfg["heights"][i] / 2],
                size=[2.15, 2.55, 2.68, 1.4][i],
            )
            m = round(n / 16 * cfg["heights"][i] / 1.5)
            u = rng.random(m)
            r = rng.random(m)
            if i < 3:
                y = np.where(
                    r < 0.21, rng.normal(b[2] - 0.016, 0.045, m), rng.random(m)
                )
                y = np.where((r > 0.21) & (r < 0.34), rng.normal(0.885, 0.105, m), y)
                y = np.clip(y, 0.002, 0.998)
                bend = (u - 0.48) ** 2 * rng.uniform(0.07, 0.26) + 0.012 * np.sin(
                    5 * u + j
                )
                v = 0.006 + y * 0.958 + bend * (1 if i == 0 else 0.5)
                t = np.select(
                    [y < b[1], y < b[2], y < b[3], y < b[4], y < b[5], y < b[6]],
                    [30, [16, 19, 18, 19][j] if i != 2 else 19, 20, 10, 5, 1],
                    0,
                )
                t = np.where((y > b[2]) & (y < b[4]) & (rng.random(m) < 0.32), 21, t)
                t = np.where(
                    (y > b[4]) & (rng.random(m) < 0.59),
                    rng.choice([0, 3, 7, 8, 9], m),
                    t,
                )
                t = np.where(
                    (y < b[2]) & (rng.random(m) < 0.35),
                    rng.choice([15, 16, 17, 19, 11], m),
                    t,
                )
            else:
                depth = 0.43 * np.exp(-(((u - [0.39, 0.7, -1, 0.34][j]) / 0.18) ** 2))
                y = rng.random(m) ** 1.35
                v = (
                    0.025
                    + depth * (1 - np.exp(-10 * y))
                    + 0.91 * y * (1 - depth)
                    + 0.07 * np.sin(5 * u + j)
                )
                t = np.select([y < 0.08, y < 0.33, y < 0.55], [30, 16, 17], 23)
                t = np.where(
                    (y < 0.35) & (rng.random(m) < 0.42), rng.choice([19, 11, 18], m), t
                )
            t = np.where(rng.random(m) < 0.19, rng.integers(33, size=m), t)
            data.append(
                pd.DataFrame(
                    dict(
                        row=row,
                        col=col,
                        x=u * width,
                        y=v * width * cfg["heights"][i],
                        type=np.array(names)[t],
                    )
                )
            )
    D = pd.concat(data, ignore_index=True)
    # Match both views by sampling an embedding position conditional on type.
    for k, g in D.groupby("type"):
        pool = U[U[:, 2] == names.index(k), :2]
        if not len(pool):
            pool = U[
                np.isin(
                    U[:, 2],
                    next(
                        [names.index(z) for z in G]
                        for G in cfg["types"].values()
                        if k in G
                    ),
                ),
                :2,
            ]
        D.loc[g.index, ["u", "v"]] = pool[
            rng.integers(len(pool), size=len(g))
        ] + rng.normal(0, 0.75, (len(g), 2))
    ii, jj = np.indices((33, len(genes)))
    m = np.exp(-(((jj - ii * 0.84) / 0.82) ** 2)) * rng.uniform(0.62, 1, ii.shape)
    m += rng.random(ii.shape) ** 6 * 0.28 + np.isin(jj, [2, 14, 15, 19]) * 0.26
    M = pd.DataFrame(
        dict(
            type=np.repeat(cfg["order"], len(genes)),
            gene=np.tile(genes, 33),
            pct=(m * 95 + 9).clip(0, 100).ravel(),
            mean=(m * 7 - 1.65).ravel(),
        )
    )
    z = np.arange(33)
    A = rng.random((33, 33)) ** 9 * 0.035 + np.exp(
        -(((z[:, None] * 0.91 + 2 - z) / rng.uniform(0.28, 2.7, (33, 1))) ** 2)
    ) * rng.random((33, 33))
    return D, M, pd.DataFrame(A, index=cfg["order"], columns=refs), cfg


def write(folder):
    """Write cells.csv.gz, markers.csv, links.csv and style.json (the --data layout) to folder."""
    p = Path(folder)
    p.mkdir(exist_ok=True, parents=True)
    d, m, a, c = generate()
    d.to_csv(p / "cells.csv.gz", index=False, float_format="%.4f")
    m.to_csv(p / "markers.csv", index=False)
    a.to_csv(p / "links.csv", index_label="type")
    (p / "style.json").write_text(json.dumps(c, indent=2))

