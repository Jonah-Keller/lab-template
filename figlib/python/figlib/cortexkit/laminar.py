"""CortexKit laminar organisation figure (spatial maps, ridgelines and violins by cortical depth); 1999 x 2048 design units.
Physical cell maps, count profiles and cortical-depth violins.

Adapted from KundishoraLab/merscope-cortical-transplant/CortexKit/laminar.py (2026-12-18).
Changes: package-relative imports; the exact-pixel export that read the bundled reference
image was removed; Pillow is no longer imported; the argparse main moved to
`python -m figlib.cortexkit laminar`; demo data are generated in memory (demo_laminar.generate).
Drawing code is unchanged.
"""

import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.transforms import Bbox
from matplotlib.patches import Rectangle
from .atlas import FONT

W, H = 1999, 2048
BOX = dict(
    a=(0, 0, 665, 344),
    b=(665, 0, 1334, 344),
    c=(0, 344, W, 407),
    d=(0, 751, 990, 658),
    e=(990, 751, 1009, 658),
    f=(0, 1409, 948, 639),
    g=(948, 1409, 1051, 639),
)
BLUE = "#176990"


def units(fig, value):
    return value * 72 * fig.get_figwidth() / W


def text(fig, x, y, s, size=20, align="center", **kw):
    return fig.text(
        x / W,
        1 - y / H,
        s,
        ha=align,
        va=kw.pop("va", "center"),
        fontsize=units(fig, size),
        fontfamily=FONT,
        **kw,
    )


def axes(fig, box, weight=1.3):
    x, y, w, h = box
    a = fig.add_axes([x / W, 1 - (y + h) / H, w / W, h / H])
    a.set(xticks=[], yticks=[])
    for edge in a.spines.values():
        edge.set_linewidth(units(fig, weight))
        edge.set_zorder(9)
    return a


def read(folder):
    p = Path(folder)
    cfg = json.loads((p / "laminar.json").read_text())
    fp = p / "cells.csv"
    return (
        pd.read_csv(
            fp if fp.exists() else p / "cells.csv.gz",
            dtype={"sample": str, "subtype": str},
            keep_default_na=False,
            na_values={"cd": [""]},
        ),
        cfg,
    )


def from_anndata(
    adata,
    *,
    sample="sample",
    subtype="subtype",
    cd="cd",
    spatial="spatial",
    um_per_unit=1.0,
):
    xy = np.asarray(adata.obsm[spatial]) * um_per_unit
    return pd.DataFrame(
        dict(
            sample=adata.obs[sample].values,
            subtype=adata.obs[subtype].values,
            x=xy[:, 0],
            y=xy[:, 1],
            cd=adata.obs[cd].values,
        )
    )


def profile(values, bandwidth=0.025, bins=256):
    """Gaussian-smoothed bin counts with reflection at both CD limits."""
    if not 0 < bandwidth <= 1:
        raise ValueError("Use bandwidth in (0,1]")
    hist, edges = np.histogram(values, bins=bins, range=(0.0, 1.0))
    sigma = bins * bandwidth
    r = int(np.ceil(4 * sigma))
    kernel = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    smooth = np.convolve(
        np.pad(hist, r, mode="symmetric"), kernel / kernel.sum(), mode="valid"
    )
    return (edges[:-1] + edges[1:]) / 2, smooth


def estimate(data, sets, bandwidth=0.025):
    """Midpoints between adjacent modes in superficial-to-deep order."""
    peaks = []
    for names in sets:
        v = data.loc[data.subtype.isin(names), "cd"].dropna()
        if not len(v):
            raise ValueError(f"No depth values for {names}")
        z, p = profile(v, bandwidth)
        peaks.append(float(z[p.argmax()]))
    if any(np.diff(peaks) >= 0):
        raise ValueError(
            f"Modes are not ordered from superficial to deep: {peaks}. Supply reviewed bounds."
        )
    return [(a + b) / 2 for a, b in zip(peaks, peaks[1:])]


def colors(cfg, key):
    return dict(zip(cfg["groups"][key], cfg["colors"][key], strict=True))


def legend(fig, pal, x, y, step, size, ncol=1, dx=190, solid=False, fontsize=19):
    n = int(np.ceil(len(pal) / ncol))
    for i, (name, c) in enumerate(pal.items()):
        X = x + dx * (i // n)
        Y = y + step * (i % n)
        fig.add_artist(
            Rectangle(
                (X / W, 1 - (Y + size / 2) / H),
                size / W,
                size / H,
                transform=fig.transFigure,
                facecolor=mpl.colors.to_rgba(c, 1 if solid else 0.31),
                edgecolor=c,
                lw=units(fig, 0 if solid else 1.5),
            )
        )
        text(
            fig,
            X + size + 7,
            Y,
            name,
            min(fontsize, (dx - size - 9) / (0.51 * len(name))),
            "left",
        )


def spatial(fig, box, d, pal, meta, bar=0, diameter=4):
    """Draw a fixed physical viewport. Crop affects the map only."""
    x, y, w, h = box
    a = axes(fig, box, 2.2)
    X, Y, width = meta.get(
        "view",
        [
            d.x.min(),
            d.y.min(),
            max(np.ptp(d.x.values), np.ptp(d.y.values) * w / h) * 1.01,
        ],
    )
    if width <= 0:
        raise ValueError("Invalid field width")
    height = width * h / w
    a.set(xlim=(X, X + width), ylim=(Y + height, Y))
    sub = d.subtype.isin(pal)
    for mask, c, alpha in [
        (~sub, "#d4d4d4", 0.68),
        (sub, d.loc[sub, "subtype"].map(pal).values, 0.81),
    ]:
        if mask.any():
            a.scatter(
                d.x[mask],
                d.y[mask],
                s=units(fig, diameter) ** 2,
                c=c,
                alpha=alpha,
                lw=0,
                rasterized=True,
            )
    if bar:
        if not 0 < bar < width * 0.9:
            raise ValueError("Check physical scale and bar_um")
        a.plot(
            [0.04, 0.04 + bar / width],
            [0.054] * 2,
            transform=a.transAxes,
            color="k",
            lw=units(fig, 5.3),
            solid_capstyle="butt",
        )
    return a


def guides(fig, a, box, meta, ticks=True, axis=False, violin=False):
    x, y, w, h = box
    edges = [1, *meta["bounds"], 0]
    for b in edges[1:-1]:
        a.axhline(b, color=BLUE, ls=(0, (3, 2.3)), lw=units(fig, 1.8), zorder=6)
    for i, name in enumerate(meta["layers"]):
        text(
            fig,
            x + 3,
            y + h * (1 - (edges[i] + edges[i + 1]) / 2),
            name,
            min(19, h * (edges[i] - edges[i + 1]) * 1.03),
            "left",
        )
    if ticks:
        for t in np.linspace(0, 1, 6 if violin else 5):
            s = "0" if not t else f"{t:.1f}" if violin else f"{t:.2f}"
            text(fig, x - 8, y + h * (1 - t), s, 19, "right")
    if axis:
        text(fig, x - (57 if not violin else 55), y + h / 2, "CD", 20, rotation=90)


def ridge(fig, box, d, pal, meta, bw=0.025, title="", ticks=True, axis=True):
    x, y, w, h = box
    a = axes(fig, box)
    if title:
        text(fig, x + w / 2, y - 24, title)
    curves = []
    for name, c in pal.items():
        v = d.loc[d.subtype == name, "cd"].dropna()
        if len(v):
            z, p = profile(v, bw)
            curves.append((p, c))
    if not curves:
        raise ValueError(f"No matching cells with CD for {list(pal)}")
    peak = max(p.max() for p, c in curves)
    a.set(xlim=(peak * 1.045, 0), ylim=(0, 1))
    for p, c in curves:
        a.fill_betweenx(z, 0, p, color=c, alpha=0.28, lw=0)
        a.plot(p, z, color=c, lw=units(fig, 1.3))
    guides(fig, a, box, meta, ticks, axis)
    text(fig, x + w / 2, y + h + 14, "Count")
    return a


def violins(fig, box, d, pal, meta, bw, labels=False):
    x, y, w, h = box
    a = axes(fig, box)
    a.set(xlim=(-0.5, len(pal) - 0.5), ylim=(0, 1))
    text(fig, x + w / 2, y - 16, meta["stage"])
    for i, (name, c) in enumerate(pal.items()):
        v = d.loc[d.subtype == name, "cd"].dropna()
        if len(v) > 1:
            z, p = profile(v, bw)
            q = 0.4 * p / p.max()
            a.fill_betweenx(
                z,
                i - q,
                i + q,
                where=(z >= v.min()) & (z <= v.max()),
                color=c,
                alpha=0.92,
                edgecolor="#555555",
                lw=units(fig, 0.55),
            )
        elif len(v):
            a.scatter(i, v.iloc[0], s=units(fig, 3) ** 2, c=c)
        if labels:
            text(
                fig,
                x + (i + 0.5) * w / len(pal),
                y + h + 9,
                name,
                min(19, 218 / len(name)),
                "center",
                rotation=90,
                va="top",
            )
        if name in meta.get("arrows", {}) and len(v):
            dep = meta["arrows"][name]
            a.annotate(
                "",
                (i - 0.12, dep),
                (i + 0.65, dep),
                arrowprops=dict(
                    arrowstyle="-|>",
                    mutation_scale=units(fig, 17),
                    color="#36221c",
                    lw=units(fig, 2),
                ),
                zorder=8,
            )
    guides(fig, a, box, meta, True, True, True)
    return a


def prepare(cells, cfg, auto=False):
    import copy

    cfg = copy.deepcopy(cfg)
    if (
        cells[["sample", "subtype"]].isna().any().any()
        or not np.isfinite(cells[["x", "y"]]).all().all()
    ):
        raise ValueError("Need complete sample, subtype and spatial coordinates")
    if not cells.cd.dropna().between(0, 1).all():
        raise ValueError("CD must lie in [0,1] or be blank")
    groups = dict(tuple(cells.groupby("sample", observed=True)))
    for key, meta in cfg["samples"].items():
        if key not in groups:
            raise ValueError(f"Missing sample {key}")
        if auto or "bounds" not in meta:
            meta["bounds"] = estimate(groups[key], meta["markers"], cfg["bandwidth"])
        if len(meta["layers"]) != len(meta["bounds"]) + 1 or not np.all(
            np.diff([1, *meta["bounds"], 0]) < 0
        ):
            raise ValueError(f"Check descending boundaries and layer labels for {key}")
    return groups, cfg


def compose(cells, cfg, width=W / 200, dpi=200, panel=None, auto=False):
    D, C = prepare(cells, cfg, auto)
    F = plt.figure(
        figsize=(width + 1e-9, width * H / W + 1e-9), dpi=dpi, facecolor="white"
    )
    S = C["samples"]
    bw = C["bandwidth"]
    bar = C["bar_um"]
    early, mid, late = C["series"]
    other = C["comparison"]
    adult = C["last"]
    mature, young, et, deep, upper, inter = [
        colors(C, k) for k in ["mature", "young", "et", "deep", "upper", "inter"]
    ]

    def draw(k):
        if panel and panel != k:
            return False
        x, y, w, h = BOX[k]
        text(
            F,
            x + 1,
            y + dict(a=14, b=14, c=24, d=27, e=27, f=27, g=27)[k],
            k,
            32,
            "left",
            weight="bold",
        )
        return True

    def rid(box, key, pal, **kw):
        ridge(F, box, D[key], pal, S[key], bw, **kw)

    def field(box, key, pal, size, withbar=True):
        spatial(
            F,
            box,
            D[key],
            pal,
            S[key],
            bar if withbar else 0,
            S[key].get("diameter", size),
        )

    if draw("a"):
        field((4, 39, 288, 288), adult, mature, 2.25)
        rid((371, 53, 124, 252), adult, mature)
        legend(F, mature, 504, 76, 51.5, 27, dx=163, solid=True)
    if draw("b"):
        for X, pal, title in zip([741, 1317, 1697], [et, deep, upper], C["titles"]):
            rid((X, 53, 124, 252), adult, pal)
            text(F, X + 151 if X == 741 else X + 105, 25, title)
        legend(F, et, 880, 93, 16.7, 15, 2, 182, fontsize=18.5)
        legend(F, deep, 1449, 97, 17.3, 16, dx=189, fontsize=18.5)
        legend(F, upper, 1832, 60, 18, 16, dx=169, fontsize=18.5)
    if draw("c"):
        for key, X, w, R in zip(
            C["series"], [4, 411, 811], [378, 378, 400], [1329, 1564, 1799]
        ):
            text(F, X + w / 2, 377, S[key]["stage"])
            field((X, 392, w, 253), key, young, 3.5)
            rid((R, 401, 133, 267), key, young, title=S[key]["stage"])
        text(F, 9, 672, C["marker_title"], 19, "left")
        for i, ((name, c), x) in enumerate(
            zip(
                young.items(),
                (
                    [9, 143, 308, 470, 636]
                    if len(young) == 5
                    else np.linspace(9, 1050, len(young))
                ),
            )
        ):
            legend(F, {name: c}, x, 709, 0, 34, solid=True)
    for k, pal, x, y, r, t in [
        ("d", et, 4, 805, 98, 1104),
        ("e", deep, 996, 801, 1106, 1107),
        ("f", upper, 4, 1462, 91, 1763),
    ]:
        if not draw(k):
            continue
        for j, key in enumerate([late, other]):
            X = x + j * (483 if k == "e" else 486)
            text(F, X + 220, y - 18, S[key]["area"])
            field(
                (X, y, 441, 245),
                key,
                pal,
                4.1,
                (j == 0 and k != "e")
                or S[late].get("view", [0, 0, None])[2]
                != S[other].get("view", [0, 0, None])[2]
                or "view" not in S[key],
            )
            rid(
                (r + j * 146, t, 129, 261),
                key,
                pal,
                title=S[key]["area"],
                ticks=j == 0,
                axis=j == 0,
            )
        if k == "d":
            legend(F, et, 401, 1090, 26.1, 24, 2, 239)
        if k == "e":
            legend(F, deep, 1422, 1135, 42, 35, 2, 242)
        if k == "f":
            legend(F, upper, 410, 1759, 41, 34, 2, 227)
    if draw("g"):
        for j, key in enumerate([late, adult]):
            violins(
                F,
                (1016, 1503 + 249 * j, 878, 151),
                D[key],
                inter,
                S[key],
                C.get("violin_bandwidth", 0.075),
                bool(j),
            )
    return F


def save(fig, path, panel=None, dpi=None):
    bbox = None
    if panel:
        x, y, w, h = BOX[panel]
        s = fig.get_figwidth() / W
        bbox = Bbox.from_bounds(x * s, (H - y - h) * s, w * s, h * s)
    with mpl.rc_context(
        {"pdf.fonttype": 42, "svg.fonttype": "none", "savefig.bbox": None}
    ):
        fig.savefig(
            path, dpi=dpi or fig.dpi, bbox_inches=bbox, pad_inches=0, facecolor="white"
        )

