"""CortexKit depth-resolved gene-expression figure; 2048 x 1831 design units.

Adapted from KundishoraLab/merscope-cortical-transplant/CortexKit/expression.py (2026-12-18).
Changes: package-relative imports; the exact-pixel export that read the bundled reference
image was removed; Pillow is no longer imported; the argparse main moved to
`python -m figlib.cortexkit expression`; demo data are generated in memory (demo_expression.generate).
Drawing code is unchanged.
"""

import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.patches import Rectangle, Polygon
from matplotlib.transforms import Bbox
from .atlas import pt, label, line, rect

W, H = 2048, 1831
BOX = dict(
    a=(0, 0, 1138, 432),
    b=(1138, 0, 910, 432),
    c=(0, 432, 535, 291),
    d=(535, 432, 457, 291),
    e=(992, 432, 1056, 574),
    f=(0, 1006, 548, 825),
    g=(548, 1006, 1004, 825),
    h=(1552, 1006, 496, 825),
)
ZOOM = (0, 723, 992, 283)
PAIR = ["#ed310d", "#192ce6"]
DOT = mpl.colors.LinearSegmentedColormap.from_list(
    "dot", ["#ffff00", "#ecdb68", "#c68bab", "#843dda", "#1200ff"]
)


def read(folder):
    p = Path(folder)
    cfg = json.loads((p / "expression.json").read_text())
    file = p / "cells.csv"
    data = pd.read_csv(
        file if file.exists() else p / "cells.csv.gz",
        dtype={
            k: str
            for k in ["sample", "area", "stage", "layer", "cell_class", "subtype"]
        },
        keep_default_na=False,
        na_values={"cd": [""]},
    )
    return data, cfg


def genes(cfg):
    return list(
        dict.fromkeys(cfg["violins"] + cfg["genes"] + cfg["dot_genes"] + [cfg["focus"]])
    )


def from_anndata(
    adata, cfg, *, columns=None, spatial="spatial", um_per_unit=1, layer=None
):
    """columns maps template keys to obs names. Densify selected genes only."""
    keys = [
        "sample",
        "area",
        "stage",
        "layer",
        "subtype",
        "cell_class",
        "cd",
        "depth",
        "tangent",
    ]
    d = pd.DataFrame({k: adata.obs[(columns or {}).get(k, k)].to_numpy() for k in keys})
    d[["x", "y"]] = np.asarray(adata.obsm[spatial])[:, :2] * um_per_unit
    wanted = genes(cfg)
    idx = pd.Index(adata.var_names).get_indexer(wanted)
    if (idx < 0).any():
        raise KeyError(np.array(wanted)[idx < 0].tolist())
    x = (adata.layers[layer] if layer else adata.X)[:, idx]
    return pd.concat(
        [d, pd.DataFrame(x.toarray() if hasattr(x, "toarray") else x, columns=wanted)],
        axis=1,
    )


def weighted_profile(depth, expr, bw=0.047, bins=128):
    """Smooth summed expression with a reflected Gaussian kernel."""
    if not 0 < bw <= 1:
        raise ValueError("Invalid CD bandwidth")
    values, edges = np.histogram(
        depth, bins=bins, range=(0, 1), weights=np.asarray(expr, float)
    )
    sigma = bw * bins
    r = int(np.ceil(4 * sigma))
    kernel = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    return (edges[:-1] + edges[1:]) / 2, np.convolve(
        np.pad(values, r, mode="symmetric"), kernel / kernel.sum(), mode="valid"
    )


def summary(d, c):
    names = [c["focus"]] + c["genes"]
    avg = d.groupby(["stage", "area", "layer", "sample"], observed=True)[names].mean()
    avg = avg.groupby(level=[0, 1, 2]).mean()
    grid = pd.MultiIndex.from_tuples(
        [
            (t, a, l)
            for t, aa in zip(c["stages"], c["areas"], strict=True)
            for a in aa
            for l in c["layers"]
        ]
    )
    return avg.reindex(grid)


def dot_stats(d, c):
    sub = d.loc[d.stage.isin(c["dot_stages"]) & d.cell_class.isin(c["eligible"])]
    m = sub[c["dot_genes"]]

    def by_area(v):
        return (
            v.groupby(sub.area, observed=True).mean().T.reindex(columns=c["dot_areas"])
        )

    mean = by_area(m)
    if mean.isna().any().any():
        raise ValueError("Missing eligible cells in a dot-plot area")
    return (
        mean.sub(mean.min(axis=1), axis=0).div(
            (mean.max(axis=1) - mean.min(axis=1)).replace(0, 1), axis=0
        ),
        by_area(m > 0) * 100,
    )


def project(d):
    x, y = d.x.to_numpy(), d.y.to_numpy()
    return x, y


def zscore(v):
    v = np.asarray(v, float)
    return (v - v.mean()) / (v.std() or 1)


def chart(ax, box):
    x, y, w, h = box
    a = ax.figure.add_axes([x / W, (H - y - h) / H, w / W, h / H])
    a.axis("off")
    return a


def tag(ax, k):
    x, y, *_ = BOX[k]
    label(
        ax,
        x + 1,
        y + (14 if k in "ab" else 18 if k in "cde" else 28),
        k,
        32,
        "left",
        weight="bold",
    )


def grid(ax, x, y, w, h, r, c):
    for X in np.linspace(x, x + w, c + 1):
        line(ax, X, y, X, y + h, 1.4)
    for Y in np.linspace(y, y + h, r + 1):
        line(ax, x, Y, x + w, Y, 1.4)


def marker_table(ax, c):
    tag(ax, "a")
    tbl = c["table"]
    dx = 1010 / len(tbl)
    label(ax, 11, 174, "Cortical layers", 19, angle=90)
    for y, h, n, k, col in [
        (37, 101, 5, "adult", "#076cb5"),
        (184, 124, 6, "fetal", "#ff7100"),
    ]:
        label(ax, 567, y - 18, c[k + "_title"])
        for i, l in enumerate(["L2", "L3", "L4", "L5", "L6", "SP"][:n]):
            label(ax, 55, y + (i + 0.5) * h / n, l, 19, "right")
        for j, item in enumerate(tbl):
            X = 62 + j * dx
            for code in item[k]:
                if code.isdigit():
                    rect(ax, X, y + (int(code) - 2) * h / n, dx, h / n, col)
        grid(ax, 62, y, 1010, h, n, len(tbl))
    for j, item in enumerate(tbl):
        x = 62 + (j + 0.5) * dx
        if item.get("note"):
            ax.add_patch(
                Rectangle(
                    (x - dx / 2 + 1, 185), dx - 2, 122, fc="white", ec="none", zorder=6
                )
            )
            label(ax, x, 246, item["note"], min(19, 208 / len(item["note"])), angle=90)
        label(
            ax,
            x,
            316,
            item["gene"],
            min(19, dx * 0.85, 174 / len(item["gene"])),
            "right",
            90,
            rotation_mode="anchor",
            style="italic",
            weight="bold" if item.get("bold") else "normal",
        )


def violins(ax, d, c):
    tag(ax, "b")
    names = c["violins"]
    X = 1222
    w = 795
    dx = w / len(names)
    cmap = mpl.colors.LinearSegmentedColormap.from_list(
        "expr",
        ["#e58d9e", "#d6943b", "#6ea633", "#319c8a", "#62acdf", "#da8be4", "#ee8197"],
    )
    for j, area in enumerate([c["regions"][0], c["regions"][-1]]):
        Y = [36, 187][j]
        H0 = 121
        sub = d.loc[(d.area == area) & (d.stage == c["stages"][2]) & d.cd.notna()]
        if sub.empty:
            raise ValueError(f"Missing cortical cells for {area}")
        label(ax, 1156, Y + 60, area, 19, angle=90)
        label(ax, 1182, Y + 60, "CD", 18, angle=90)
        for t in np.linspace(0, 1, 6):
            label(
                ax, 1218, Y + 9 + 102 * (1 - t), f"{t:.1f}" if t else "0", 17, "right"
            )
        rect(ax, 1171, Y, 846, H0, "none", "k", 2)
        for i, name in enumerate(names):
            z, p = weighted_profile(sub.cd, sub[name], c["bandwidth"])
            x = X + dx * (i + 0.5)
            y = Y + (1 - z) * H0
            q = p / (p.max() or 1) * dx * 0.425
            if p.max():
                ax.fill_betweenx(
                    y,
                    x - q,
                    x + q,
                    fc=cmap(i / max(1, len(names) - 1)),
                    alpha=0.9,
                    ec="#444444",
                    lw=pt(ax, 0.66),
                )
            if j:
                label(
                    ax,
                    x,
                    317,
                    name,
                    min(18, dx * 0.91, 174 / len(name)),
                    "right",
                    84,
                    style="italic",
                    rotation_mode="anchor",
                )
        edges = [1, *c["guides"][area], 0]
        for v in edges[1:-1]:
            ax.plot(
                [X, X + w],
                [Y + (1 - v) * H0] * 2,
                ls=(0, (4, 3)),
                color="#223aaa",
                lw=pt(ax, 1.4),
                zorder=5,
            )
        for i, (a, b) in enumerate(zip(edges, edges[1:])):
            label(
                ax,
                X + 10,
                Y + H0 * (1 - (a + b) / 2),
                f"L{i+2}",
                16,
                "left",
                path_effects=[pe.withStroke(linewidth=pt(ax, 2.4), foreground="white")],
            )
    for start, end in c.get("highlights", []):
        i = names.index(start)
        j = names.index(end)
        ax.add_patch(
            Rectangle(
                (X + i * dx - 2, 28),
                (j - i + 1) * dx + 4,
                391,
                fill=False,
                ec="#3336ce",
                ls="--",
                lw=pt(ax, 2.2),
                zorder=9,
            )
        )


def strip(ax, x, y, w, h, cmap, low, high, ticks, horizontal=False, sz=14):
    a = chart(ax, (x, y, w, h))
    ramp = np.linspace(0, 1, 256)
    a.imshow(
        ramp[None, :] if horizontal else ramp[::-1, None], aspect="auto", cmap=cmap
    )
    a.patch.set_visible(False)
    for t in ticks:
        f = (t - low) / (high - low)
        if horizontal:
            label(ax, x + w * f, y - 9, f"{t:g}", sz)
        else:
            label(
                ax,
                x + w + 5,
                y + h * (1 - f),
                f"{t:.1f}" if high == 1 and t else f"{t:g}",
                sz,
                "left",
            )
    a.add_patch(
        Rectangle(
            (0, 0),
            1,
            1,
            fc="none",
            ec="k",
            lw=pt(ax, 1.4),
            transform=a.transAxes,
            clip_on=False,
        )
    )


def heat(ax, box, avg, g, c, large=False, bottom=True):
    x, y, w, h = box
    vals = avg[g].to_numpy().reshape(-1, len(c["layers"])).T
    if np.isnan(vals).all():
        raise ValueError("Empty summary " + g)
    vals = vals / (np.nanmax(vals) or 1)
    n = vals.shape[1]
    dx = (w - 6) / n
    dy = h / len(vals)
    size = 19 if large else 14
    for i, l in enumerate(c["layers"]):
        label(ax, x - 10, y + (i + 0.5) * dy, l, size, "right")
        line(ax, x - 3, y + (i + 0.5) * dy, x, y + (i + 0.5) * dy)
    j = 0
    for t, (stage, areas) in enumerate(zip(c["stages"], c["areas"])):
        X = x + j * dx + 2 * t
        label(ax, X + dx * len(areas) / 2, y - 13 if large else y - 9, stage, size)
        for k, area in enumerate(areas):
            for i, v in enumerate(vals[:, j]):
                if np.isfinite(v):
                    rect(
                        ax,
                        X + k * dx,
                        y + i * dy,
                        dx + 0.2,
                        dy + 0.2,
                        mpl.colormaps["rainbow"](v),
                    )
            xx = X + (k + 0.5) * dx
            line(ax, xx, y + h, xx, y + h + 3)
            if bottom:
                label(
                    ax, xx, y + h + 9, area, size, "right", 90, rotation_mode="anchor"
                )
            j += 1
    strip(
        ax, x + w + 3, y, 13 if large else 12, h, "rainbow", 0, 1, np.linspace(0, 1, 6)
    )
    # A white corner in the reference is reserved for a key. Never cover measured entries.
    last = vals[-(4 if large else 5) :, -len(c["areas"][-1]) :]
    if np.isnan(last).all():
        label(ax, x + w - 39, y + h - 43, g, min(14, 118 / len(g)), style="italic")
        label(ax, x + w - 39, y + h - 20, "normalized\nexpression", 13)
    else:
        label(
            ax,
            x + w + 29,
            y + h * 0.55,
            g,
            12,
            angle=90,
            style="italic",
            bbox=dict(fc="white", ec="none", pad=0.2),
        )


def select(d, c, t, a):
    key = t + "/" + a
    sub = d[(d.stage == t) & (d.area == a)]
    if sub.empty:
        raise ValueError("No cells for " + key)
    sample = c.get("selected", {}).get(key, sub["sample"].iloc[0])
    sub = sub[sub["sample"] == sample]
    if sub.empty:
        raise ValueError("Check selected replicate for " + key)
    return sub


def tissue(ax, box, sub, g, c, overview=False, bar=False, outline=None):
    a = chart(ax, box)
    x, y, w, h = box
    z = zscore(sub[g])
    X, Y = project(sub)
    if overview:
        scale = min((w - 6) / max(1, np.ptp(X)), (h - 6) / max(1, np.ptp(Y)))
        xx = (X - X.min()) * scale + (w - np.ptp(X) * scale) / 2
        yy = (Y - Y.min()) * scale + (h - np.ptp(Y) * scale) / 2
        if bar and c.get("bar_um"):
            size = scale * c["bar_um"]
            if size > w * 0.8:
                raise ValueError("Choose a shorter physical bar")
            a.plot(
                [w - 8 - size, w - 8],
                [h - 8] * 2,
                c="k",
                lw=pt(ax, 5),
                solid_capstyle="butt",
                zorder=8,
            )
        s = 1.75
    else:
        # A depth-aligned view of the same cells. ROI is defined in intrinsic coordinates.
        lo, hi, extent = c.get("roi", {}).get(
            str(sub["sample"].iloc[0]), [0.37, 0.63, 1.29]
        )
        xx = (sub.tangent.to_numpy() - lo) / (hi - lo) * w
        yy = (sub.depth.to_numpy() / extent + 0.02) * h
        s = 3.4 if w > 80 else 2.1
    a.set(xlim=(0, w), ylim=(h, 0))
    ix = np.argsort(z)
    a.scatter(
        xx[ix],
        yy[ix],
        c=z[ix],
        s=pt(ax, s) ** 2,
        cmap="YlGnBu",
        vmin=c["zrange"][0],
        vmax=c["zrange"][1],
        lw=0,
        rasterized=True,
    )
    if outline:
        lo, hi, extent = c.get("roi", {}).get(
            str(sub["sample"].iloc[0]), [0.37, 0.63, 1.29]
        )
        corners = []
        for u, v in [(lo, 0), (hi, 0), (hi, extent), (lo, extent)]:
            dist = (sub.tangent.to_numpy() - u) ** 2 + (sub.depth.to_numpy() - v) ** 2
            near = np.argsort(dist)[:6]
            corners.append([xx[near].mean(), yy[near].mean()])
        a.add_patch(Polygon(corners, fill=False, ls="--", lw=pt(ax, 2.2), ec=outline))
    return a


def focus(ax, d, c):
    tag(ax, "c")
    g = c["focus"]
    t = c["stages"]
    r = c["regions"]
    for j, area in enumerate([r[0], r[-1]]):
        x = 4 + j * 267
        label(ax, x + 92, 460, t[2] + " " + area)
        tissue(
            ax,
            (x, 468, 260, 230),
            select(d, c, t[2], area),
            g,
            c,
            True,
            j == 0,
            PAIR[j],
        )
    label(ax, 260, 747, t[2])
    for j, (stage, area) in enumerate(
        [(t[2], a) for a in r] + [(t[i], r[0]) for i in [0, 1, 3]]
    ):
        x = 24 + j * 121 if j < 4 else 603 + (j - 4) * 120
        if j >= 4:
            label(ax, x + 57, 747, stage)
        label(ax, x + 57, 772, area)
        a = tissue(ax, (x, 786, 115, 178), select(d, c, stage, area), g, c)
        if c.get("annotations"):
            note = c["annotations"][j]
            a.text(
                6,
                36 if note == "L2" else 85,
                note,
                color="#ffe431" if j < 2 else "white",
                fontsize=pt(ax, 19),
                path_effects=[pe.withStroke(linewidth=pt(ax, 1.8), foreground="black")],
            )
    strip(ax, 554, 810, 7, 123, "YlGnBu", *c["zrange"], [], sz=18)
    for z in np.linspace(0, c["zrange"][1], 4):
        label(
            ax,
            548,
            810 + 123 * (c["zrange"][1] - z) / np.ptp(c["zrange"]),
            f"{z:g}",
            18,
            "right",
        )
    label(ax, 517, 873, g + " z score", 19, angle=90, style="italic")


def trends(ax, d, c, avg):
    tag(ax, "e")
    for j, g in enumerate(c["genes"]):
        row = j % 3
        col = j // 3
        x = 1041 + 528 * col
        y = 468 + 167 * row
        heat(ax, (x, y, 280, 147), avg, g, c, bottom=row == 2)
        for i, t in enumerate(c["stages"][1:]):
            X = x + 320 + i * 55
            label(ax, X + 24, y + 3, t, 14)
            tissue(ax, (X, y + 17, 48, 131), select(d, c, t, c["regions"][0]), g, c)
        for i, direction in enumerate(c["arrows"][j]):
            delta = {"up": -39, "flat": 0, "down": 39}[direction]
            X = x + 344 + 67 * i
            Y = y + 81 - delta / 2
            ax.annotate(
                "",
                (X + (115 if len(c["arrows"][j]) == 1 else 51), Y + delta),
                (X, Y),
                arrowprops=dict(
                    arrowstyle="-|>",
                    color="#ee20e1",
                    lw=pt(ax, 2.4),
                    mutation_scale=pt(ax, 15),
                ),
                annotation_clip=False,
            )
    strip(
        ax,
        1430,
        973,
        81,
        5,
        "YlGnBu",
        *c["zrange"],
        np.linspace(0, c["zrange"][1], 4).round(1),
        True,
    )
    label(ax, 1422, 974, "z score", 14, "right")


def schematic(ax, c):
    tag(ax, "f")
    for j, (name, markers) in enumerate(
        zip(c["region_labels"], c["codes"], strict=True)
    ):
        x = 51 + 229 * (j % 2)
        y = 1100 + 416 * (j // 2)
        label(ax, x + 104, y - 42, name)
        if j % 2 == 0:
            for i, l in enumerate(c["layers"][:6]):
                label(ax, x - 8, y + 26 + 52.3 * i, l, 19, "right")
        for i in range(7):
            line(ax, x, y + i * 52.3, x + 208, y + i * 52.3, 2.4)
        for xx in [x, x + 208]:
            line(ax, xx, y, xx, y + 314, 2.3)
        for i, (gene, peak) in enumerate(zip(markers, [0, 2, 3, 4, 5], strict=True)):
            xx = x + 10 + i * 40
            label(
                ax,
                xx + 16,
                y + 52.3 * i - 13,
                gene,
                min(19, 104 / len(gene)),
                style="italic",
            )
            for layer in [[0, 1], [1, 2, 3], [2, 3], [3, 4, 5], [4, 5]][i]:
                if layer >= 6:
                    continue
                hi = layer == peak
                color = (
                    ["#fb0000", "#ffad00", "#00ef00", "#00acff", "#ff05ef"]
                    if hi
                    else ["#ffb9bc", "#ffe66d", "#d9ffd6", "#bbffff", "#ffabfa"]
                )[i]
                ax.add_patch(
                    Rectangle(
                        (xx, y + 52.3 * layer), 26, 52.3, fc=color, ec="none", zorder=5
                    )
                )
                label(ax, xx + 13, y + 52.3 * (layer + 0.5), "Hi" if hi else "Lo", 18)


def abundance(d, c):
    frame = d[(d.stage == c["stages"][2]) & d.cell_class.isin(c["eligible"])]
    names = sum(c["pairs"], [])
    counts = pd.crosstab(frame.area, frame.subtype).reindex(
        index=c["regions"], columns=names, fill_value=0
    )
    total = (
        frame[frame.cell_class.isin(c["eligible"])]
        .groupby("area", observed=True)
        .size()
        .reindex(c["regions"])
    )
    if total.isna().any() or (total == 0).any():
        raise ValueError("Missing eligible cells for a region")
    return counts.div(total, axis=0)


def comparisons(ax, d, c):
    tag(ax, "g")
    freq = abundance(d, c)
    chosen = [select(d, c, c["stages"][2], k) for k in c["regions"]]
    for i, pair in enumerate(c["pairs"]):
        y = 1059 + 159.7 * i
        for j, sub in enumerate(chosen):
            x = 568 + 192 * j
            if i == 0:
                label(ax, x + 87, 1044, c["region_labels"][j])
            a = chart(ax, (x, y, 173, 131))
            a.set(xlim=(0, 1), ylim=(1.43, -0.17))
            X = sub.tangent
            Y = sub.get("plot_depth", sub.depth)
            m = sub.subtype.isin(pair)
            a.scatter(
                X[~m],
                Y[~m],
                s=pt(ax, 2.4) ** 2,
                lw=0,
                c="#d3d3d3",
                alpha=0.68,
                rasterized=True,
            )
            if m.any():
                a.scatter(
                    X[m],
                    Y[m],
                    s=pt(ax, 2.15) ** 2,
                    lw=0,
                    c=sub.subtype[m].map(dict(zip(pair, PAIR))).values,
                    alpha=0.9,
                    rasterized=True,
                )
            rect(ax, x, y, 173, 131, "none", "k", 2)
        bounds = freq[pair].values
        ceiling = bounds.max() or 1
        start = 1353
        end = y + 129
        line(ax, start, end, 1508, end)
        line(ax, start, end, start, end - 64)
        for k in range(6):
            line(ax, start - 4, end - k * 12.8, start, end - k * 12.8)
        for k in range(4):
            line(ax, 1377 + k * 35, end, 1377 + k * 35, end + 4)
        for k, name in enumerate(pair):
            yy = y + 14 + k * 24
            ax.scatter(1367, yy, c=PAIR[k], s=pt(ax, 8) ** 2, lw=0)
            label(ax, 1379, yy, name, min(19, 301 / len(name)), "left")
            ax.plot(
                1377 + 35 * np.arange(4),
                end - 57 * bounds[:, k] / ceiling,
                "o-",
                color=PAIR[k],
                markersize=pt(ax, 7),
                lw=pt(ax, 2),
                zorder=7,
            )


def dots(ax, d, c):
    tag(ax, "h")
    mean, pct = dot_stats(d, c)
    dx = 249 / len(mean.columns)
    dy = 739 / len(mean.index)
    for j, name in enumerate(c["dot_labels"]):
        x = 1667 + j * dx
        label(ax, x + dx / 2 - 9, 1063, name, 19, "left", 45, rotation_mode="anchor")
        rect(
            ax,
            x,
            1071,
            dx,
            13,
            ["#fa3930", "#ffff53", "#40efcc", "#ff934b", "#4284f6", "#4284f6"][j],
        )
    for i, name in enumerate(mean.index):
        label(
            ax,
            1655,
            1086 + (i + 0.5) * dy,
            name,
            min(19, dy * 0.7, 171 / len(name)),
            "right",
            style="italic",
        )
    yy, xx = np.indices(mean.shape)
    s = pt(ax, min(32, dy, dx)) ** 2
    ax.scatter(
        1667 + (xx + 0.5) * dx,
        1086 + (yy + 0.5) * dy,
        s=pct.values * s / 100,
        c=mean.values,
        cmap=DOT,
        vmin=0,
        vmax=1,
        lw=0,
    )
    label(ax, 1987, 1272, "Expressed\n(%)", 19)
    for j, p in enumerate([20, 40, 60, 80]):
        y = 1312 + 29 * j
        ax.scatter(1963, y, c="k", s=s * p / 100, lw=0)
        label(ax, 1985, y, str(p), 18, "left")
    label(ax, 1986, 1474, "Relative\nexpression", 18)
    strip(ax, 1955, 1503, 17, 111, DOT, 0, 1, [])
    for y, t in [(1507, "Max"), (1612, "Min")]:
        label(ax, 1979, y, t, 18, "left")


def compose(data, cfg, width=10.24, dpi=200, panel=None):
    if panel and panel not in BOX:
        raise ValueError("Expected panel a to h")
    if panel not in ("a", "f"):
        if not data.cd.dropna().between(0, 1).all():
            raise ValueError("CD must be 0–1 or blank")
        if not data.tangent.between(0, 1).all():
            raise ValueError("Tangent must be 0–1")
        if (
            data[["sample", "area", "stage"]]
            .drop_duplicates()["sample"]
            .duplicated()
            .any()
        ):
            raise ValueError("Use unique section IDs")
        for g in genes(cfg):
            if not np.isfinite(data[g]).all() or data[g].min() < 0:
                raise ValueError("Need finite nonnegative expression for " + g)
    fig = plt.figure(figsize=(width + 1e-9, width * H / W + 1e-9), dpi=dpi)
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, W), ylim=(H, 0), zorder=2)
    ax.axis("off")
    ax.patch.set_visible(False)
    if panel in (None, "a"):
        marker_table(ax, cfg)
    if panel in (None, "b"):
        violins(ax, data, cfg)
    if panel in (None, "c"):
        focus(ax, data, cfg)
    if panel in (None, "d", "e"):
        avg = summary(data, cfg)
    if panel in (None, "d"):
        tag(ax, "d")
        heat(ax, (598, 490, 346, 182), avg, cfg["focus"], cfg, True)
    if panel in (None, "e"):
        trends(ax, data, cfg, avg)
    if panel in (None, "f"):
        schematic(ax, cfg)
    if panel in (None, "g"):
        comparisons(ax, data, cfg)
    if panel in (None, "h"):
        dots(ax, data, cfg)
    return fig


def bounds(k):
    return (0, 432, 992, 574) if k == "c" else BOX[k]


def save(fig, path, panel=None, dpi=None):
    bbox = None
    if panel:
        x, y, w, h = bounds(panel)
        s = fig.get_figwidth() / W
        bbox = Bbox.from_bounds(x * s, (H - y - h) * s, w * s, h * s)
    with mpl.rc_context(
        {"pdf.fonttype": 42, "svg.fonttype": "none", "savefig.bbox": None}
    ):
        fig.savefig(
            path, dpi=dpi or fig.dpi, bbox_inches=bbox, pad_inches=0, facecolor="white"
        )

