"""CortexKit cell-atlas figure (six panels: workflow schematic, UMAPs, legend, spatial tiles,
dotplot, correspondence heatmap). All layout coordinates are in the 2048 x 1835 design space.

Adapted from KundishoraLab/merscope-cortical-transplant/CortexKit/atlas.py (2026-12-18).
Changes: package-relative imports; the modes that read the bundled reference image (the
exact-pixel export, `reference()` and `workflow="reference"`) were removed; Pillow is imported
only when a user-supplied workflow image is placed; the argparse main moved to
`python -m figlib.cortexkit atlas`; demo data are generated in memory (demo_atlas.generate).
Drawing code is unchanged.
"""

from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Ellipse, PathPatch
from matplotlib.path import Path as MPath

W, H = 2048, 1835
BOX = dict(
    a=(0, 0, W, 707),
    b=(0, 707, 635, 448),
    c=(635, 707, 412, 448),
    d=(1047, 707, 1001, 1128),
    legend=(0, 1155, 1047, 170),
    e=(0, 1325, 490, 510),
    f=(490, 1325, 557, 510),
)
FONT = ["Arial", "Liberation Sans", "DejaVu Sans"]
FONT = next(
    k for k in FONT if k in {f.name for f in mpl.font_manager.fontManager.ttflist}
)


def canvas(width=10.24, dpi=200):
    fig = plt.figure(figsize=(width, width * H / W), dpi=dpi, facecolor="#ffffff")
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, W), ylim=(H, 0))
    ax.axis("off")
    return ax


def pt(ax, n):
    return n * 72 * ax.figure.get_figwidth() / W


def label(ax, x, y, s, size=20, ha="center", angle=0, **kw):
    return ax.text(
        x,
        y,
        str(s),
        ha=ha,
        va="bottom" if kw.pop("va_override", False) else "center",
        rotation=angle,
        fontsize=pt(ax, size),
        fontfamily=FONT,
        zorder=8,
        **kw,
    )


def rect(ax, x, y, w, h, c, edge="none", lw=1):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=c, edgecolor=edge, lw=pt(ax, lw)))


def line(ax, x, y, X, Y, lw=1, c="k"):
    ax.plot([x, X], [y, Y], color=c, lw=pt(ax, lw), solid_capstyle="butt", zorder=4)


def letter(ax, k):
    x, y, *_ = BOX[k]
    label(ax, x + 2, y + (15 if k == "a" else 21), k, 32, "left", weight="bold")


def bitmap(ax, im, box):
    x, y, w, h = box
    ax.imshow(
        im,
        extent=(x, x + w, y + h, y),
        aspect="auto",
        interpolation="nearest",
        zorder=0,
    )


def points(ax, x, y, c, diameter, alpha=1):
    return ax.scatter(
        x,
        y,
        c=c,
        s=pt(ax, diameter) ** 2,
        alpha=alpha,
        linewidths=0,
        rasterized=True,
        zorder=2,
    )


def palette(cfg):
    return {t: g for g, group in cfg["types"].items() for t in group}, {
        t: c for group in cfg["types"].values() for t, c in group.items()
    }


def umap(ax, cells, cfg, level="H1"):
    coarse = level == "H1"
    letter(ax, "b" if coarse else "c")
    group, colors = palette(cfg)
    u, v = cells.u.to_numpy(), cells.v.to_numpy()

    def norm(a):
        return (a - a.min()) / max(float(np.ptp(a)), 1e-12)

    x = (235 if coarse else 645) + 355 * norm(u)
    y = 1114 - 383 * norm(v)
    keys = cells.type.map(group) if coarse else cells.type
    lookup = cfg["classes"] if coarse else colors
    points(
        ax,
        x,
        y,
        keys.map(lookup).to_numpy(),
        cfg.get("umap_size", 0.82),
        cfg.get("umap_alpha", 0.56),
    )
    if coarse:
        label(ax, 14, 810, "H1 cell classes", 20, "left")
        n = (len(lookup) + 1) // 2
        for i, (k, c) in enumerate(lookup.items()):
            X = 28 + 111 * (i // n)
            Y = 852 + (i % n) * min(46, 166 / max(n - 1, 1))
            ax.add_patch(Ellipse((X, Y), 27, 27, color=c, lw=0))
            label(ax, X + 20, Y, k, min(20, 91 / max(1, len(k)) / 0.53), "left")
            if k not in keys.values:
                continue
            m = (keys == k).to_numpy()
            X, Y = cfg.get("labels", {}).get(k, [np.median(x[m]), np.median(y[m])])
            if k in cfg.get("leaders", {}):
                line(ax, X + 14, Y + 10, *cfg["leaders"][k], 2)
            label(ax, X, Y, k)
    else:
        label(ax, 620, 1132, f"{len(cells):,} single cells")


def legend(ax, cfg):
    label(ax, 500, 1170, "H2 cell types")
    colors = palette(cfg)[1]
    rows = max(5, (len(colors) + 6) // 7)
    for i, (name, color) in enumerate(colors.items()):
        X = [20, 159, 310, 455, 597, 778, 920][i // rows]
        Y = 1192 + i % rows * 114 / rows
        h = 110 / rows
        rect(ax, X, Y, h, h, color)
        label(
            ax,
            X + h + 7,
            Y + h / 2,
            name,
            min(20, h * 0.93, (152 if i // rows == 4 else 116) / (0.53 * len(name))),
            "left",
        )


def spatial(ax, cells, cfg):
    """Equal physical aspect per tile. x,y in micrometres, y increasing down."""
    letter(ax, "d")
    rows, cols = cfg["rows"], cfg["cols"]
    colors = palette(cfg)[1]
    left = (
        [1146, 1392, 1636, 1881]
        if len(cols) == 4
        else np.linspace(1146, 1881, len(cols))
    )
    heights = np.array(cfg.get("heights", [1] * len(rows)), float)
    if len(heights) != len(rows) or np.any(heights <= 0):
        raise ValueError("Give each row a positive height")
    gap = 29
    heights *= (1084 - gap * (len(rows) - 1)) / heights.sum()
    if list(cfg.get("heights", [])) == [1, 2, 2, 1]:
        heights = [166, 332, 332, 166]
        tops = [746, 938, 1305, 1664]
    else:
        tops = 746 + np.r_[0, np.cumsum(heights + gap)[:-1]]
    for j, col in enumerate(cols):
        label(ax, left[j] + 83, 728, col)
    groups = cells.dropna(subset=["x", "y"]).groupby(["row", "col"], observed=True)
    labeled = False
    for i, row in enumerate(rows):
        row_width = None
        Y, h = tops[i], heights[i]
        label(ax, 1058, Y + h / 2, row, 20, angle=90)
        for j, col in enumerate(cols):
            X = left[j]
            w = 166
            meta = cfg.get("tiles", {}).get(row + "/" + col, {})
            rect(ax, X, Y, w, h, "none", cfg["borders"][j], 1.6)
            if (row, col) not in groups.groups:
                label(ax, X + w / 2, Y + h / 2, "No data", 16, color=".55")
                continue
            d = groups.get_group((row, col))
            x, y = d.x.values, d.y.values
            width = meta.get(
                "width_um", max(np.ptp(x), np.ptp(y) * w / h, 1e-9) * 1.025
            )
            cx, cy = meta.get(
                "center_um", [(x.min() + x.max()) / 2, (y.min() + y.max()) / 2]
            )
            if width <= 0:
                raise ValueError("width_um must be positive")
            scale = w / width
            artist = points(
                ax,
                X + w / 2 + (x - cx) * scale,
                Y + h / 2 + (y - cy) * scale,
                d.type.map(colors).values,
                meta.get("size", cfg.get("spatial_size", 1.55)),
                0.91,
            )
            artist.set_clip_path(Rectangle((X, Y), w, h, transform=ax.transData))
            bounds = meta.get("bounds", [])
            for k, (a, b) in enumerate(zip(bounds, bounds[1:])):
                line(ax, X - 11, Y + a * h, X, Y + a * h)
                label(
                    ax,
                    X - 21,
                    Y + h * (a + b) / 2,
                    cfg["layers"][k],
                    min(20, 1.32 * h * (b - a)),
                    "right",
                )
            if bounds:
                line(ax, X - 11, Y + h * bounds[-1], X, Y + h * bounds[-1])
            if cfg.get("bar_um") and (
                row_width is None or not np.isclose(width, row_width)
            ):
                if row_width is None:
                    row_width = width
                length = cfg["bar_um"] * scale
                if length > w - 20:
                    raise ValueError("Choose a shorter bar_um for this field")
                line(ax, X + 10, Y + h - 12, X + 10 + length, Y + h - 12, 5)
                if not labeled:
                    labeled = True
                    label(ax, X + 5, Y + h - 29, f"{cfg['bar_um']} µm", 19, "left")


def strip(ax, cfg, order, X, Y, h):
    groups, colors = palette(cfg)
    dy = h / len(order)
    label(ax, X - 7, Y - 14, "H1 H2", 12)
    line(ax, X - 5, Y - 6, X - 5, Y + h, 3)
    for i, k in enumerate(order):
        rect(ax, X, Y + i * dy, 12, dy - 0.35, colors[k])
    import itertools

    start = 0
    for g, it in itertools.groupby(order, key=groups.get):
        n = len(list(it))
        label(
            ax,
            X - 14,
            Y + (start + n / 2) * dy,
            g,
            min(14, (n * dy) / (0.66 * len(g))),
            angle=90,
        )
        start += n


def gradient(ax, x, y, w, h, cmap, lo, hi, ticks):
    ax.imshow(
        np.linspace(hi, lo, 256)[:, None],
        extent=(x, x + w, y + h, y),
        cmap=cmap,
        aspect="auto",
        vmin=lo,
        vmax=hi,
    )
    for t in ticks:
        Y = y + h * (hi - t) / (hi - lo)
        line(ax, x + w, Y, x + w + 4, Y)
        label(ax, x + w + 10, Y, f"{t:g}", 18, "left")


def dotplot(ax, markers, cfg):
    letter(ax, "e")
    order = cfg["order"]
    genes = list(markers.gene.unique())
    X, Y, w, h = 64, 1441, 316, 393
    strip(ax, cfg, order, 47, Y, h)
    label(ax, 10, 1638, "MERFISH clusters", 19, angle=90)
    dx, dy = w / len(genes), h / len(order)
    for j, g in enumerate(genes):
        label(
            ax,
            X + (j + 0.5) * dx,
            Y - 9,
            g,
            min(14, dx * 1.15, 113 / len(g)),
            angle=80,
            style="italic",
            ha="left",
            rotation_mode="anchor",
        )

    def matrix(k):
        return (
            markers.pivot(index="type", columns="gene", values=k)
            .reindex(index=order, columns=genes)
            .to_numpy()
        )

    frac, mean = matrix("pct"), matrix("mean")
    if not np.isfinite(frac + mean).all() or frac.min() < 0 or frac.max() > 100:
        raise ValueError("Need complete marker grid and pct in [0,100]")
    lo, hi = cfg.get("expression_range", [mean.min(), mean.max()])
    if hi <= lo:
        hi = lo + 1
    cmap = mpl.colors.LinearSegmentedColormap.from_list(
        "marker", ["#fff727", "#e7cf73", "#d6959b", "#a35bc9", "#3800d6"]
    )
    yy, xx = np.indices(mean.shape)
    s = pt(ax, min(dx, dy) * 1.04) ** 2
    ax.scatter(
        X + dx * (xx + 0.5),
        Y + dy * (yy + 0.5),
        s=s * frac / 100,
        c=mean,
        cmap=cmap,
        vmin=lo,
        vmax=hi,
        lw=0,
    )
    label(ax, 428, 1530, "Expressed\ncells (%)", 19)
    for i, p in enumerate([20, 40, 60, 80]):
        ax.scatter(405, 1565 + i * 18, c="k", s=s * p / 100, lw=0)
        label(ax, 419, 1565 + i * 18, p, 18, "left")
    label(ax, 431, 1657, "Mean\nexpression", 19)
    gradient(
        ax,
        398,
        1684,
        16,
        95,
        cmap,
        lo,
        hi,
        cfg.get("expression_ticks", np.linspace(lo, hi, 3).round(2)),
    )


def heatmap(ax, links, cfg):
    letter(ax, "f")
    order = cfg["order"]
    A = links.loc[order]
    if not np.isfinite(A.values).all() or A.values.min() < 0:
        raise ValueError("Invalid correspondence weights")
    A = A.div(A.sum(axis=1).replace(0, np.nan), axis=0)
    X, Y, w, h = 532, 1437, 399, 393
    strip(ax, cfg, order, 516, Y, h)
    line(ax, X, Y, X, Y + h + 4, 2)
    dx = w / A.shape[1]
    for j, k in enumerate(A.columns):
        rect(
            ax,
            X + j * dx,
            1347,
            dx + 0.15,
            90,
            cfg.get("reference_colors", {}).get(k, "#dce4ec"),
        )
        label(
            ax,
            X + (j + 0.5) * dx,
            Y - 2,
            k,
            min(14, dx * 1.1, 153 / len(k)),
            angle=90,
            va_override=True,
        )
    ax.imshow(
        A.to_numpy(),
        extent=(X, X + w, Y + h, Y),
        aspect="auto",
        cmap="RdPu",
        vmin=0,
        vmax=1,
        interpolation="nearest",
    )
    gradient(ax, 941, 1539, 9, 142, "RdPu", 0, 1, np.arange(6) / 5)
    label(ax, 1008, 1610, "Fraction of cells", 20, angle=90)


def read(folder):
    p = Path(folder)
    c = json.loads((p / "style.json").read_text())

    def load(name, **kw):
        return pd.read_csv(p / name, keep_default_na=False, **kw)

    d = load(
        "cells.csv" if (p / "cells.csv").exists() else "cells.csv.gz",
        dtype={"type": str, "row": str, "col": str},
    )
    for k in ["u", "v", "x", "y"]:
        d[k] = pd.to_numeric(d[k].replace("", np.nan))
    return (
        d,
        load("markers.csv", dtype={"type": str, "gene": str}),
        load("links.csv", dtype={"type": str}).set_index("type"),
        c,
    )


def compose(
    cells, markers, links, cfg, workflow=None, width=10.24, dpi=200, panels=tuple(BOX)
):
    ax = canvas(width, dpi)
    group, colors = palette(cfg)
    if set(group.values()) != set(cfg["classes"]) or len(group) != sum(
        map(len, cfg["types"].values())
    ):
        raise ValueError("Assign each type to exactly one class")
    if set(cfg["order"]) != set(group) or len(cfg["order"]) != len(group):
        raise ValueError("Order must contain every type once")
    if not set(cells.type) <= set(group):
        raise ValueError(f"Unknown types: {set(cells.type)-set(group)}")
    if not np.isfinite(cells[["u", "v"]]).all().all():
        raise ValueError("Invalid UMAP coordinates")
    if not 1 <= len(cfg["cols"]) <= 4:
        raise ValueError("Select 1–4 spatial columns")
    spatial_cells = cells.dropna(subset=["x", "y"])
    for key in ["row", "col"]:
        unknown = set(spatial_cells[key]) - set(cfg[key + "s"])
        if unknown:
            raise ValueError(f"Unknown {key}: {unknown}")
    if "a" in panels:
        if callable(workflow):
            workflow(ax, cfg)
        elif workflow:
            from PIL import Image  # installed with matplotlib; only needed for a workflow image

            with Image.open(workflow) as im:
                im.thumbnail((W * 4, 707 * 4))
                w, h = im.size
                s = min(W / w, 707 / h)
                bitmap(ax, im, ((W - w * s) / 2, (707 - h * s) / 2, w * s, h * s))
            letter(ax, "a")
        else:
            schematic(ax, cfg)
    if "b" in panels:
        umap(ax, cells, cfg)
    if "c" in panels:
        umap(ax, cells, cfg, "H2")
    if "c" in panels and "b" not in panels:
        ax.texts[-1].set_x(840)
    if "legend" in panels:
        legend(ax, cfg)
    if "d" in panels:
        spatial(ax, cells, cfg)
    if "e" in panels:
        dotplot(ax, markers, cfg)
    if "f" in panels:
        heatmap(ax, links, cfg)
    return ax.figure


def save(fig, path, panel=None):
    from matplotlib.transforms import Bbox

    bbox = None
    if panel:
        x, y, w, h = BOX[panel]
        bbox = Bbox.from_bounds(x, H - y - h, w, h).transformed(
            mpl.transforms.Affine2D().scale(fig.get_figwidth() / W)
        )
    with mpl.rc_context(
        {"pdf.fonttype": 42, "svg.fonttype": "none", "savefig.bbox": None}
    ):
        fig.savefig(
            path, dpi=fig.dpi, bbox_inches=bbox, pad_inches=0, facecolor="#ffffff"
        )


def schematic(ax, cfg):
    """Editable workflow. Override individual strings via cfg['workflow']."""

    def txt(x, y, s, sz=20, **kw):
        label(ax, x, y, cfg.get("workflow", {}).get(s, s), sz, **kw)

    def arr(x, y, X, Y, r=0):
        ax.annotate(
            "",
            (X, Y),
            (x, y),
            arrowprops=dict(
                arrowstyle="-|>",
                lw=pt(ax, 2),
                color="black",
                mutation_scale=pt(ax, 16),
                connectionstyle=f"arc3,rad={-r}",
            ),
        )

    def poly(P, c, lw=2):
        ax.add_patch(Polygon(P, closed=True, fc=c, ec="k", lw=pt(ax, lw)))

    def oval(x, y, w, h, c, lw=0, angle=0):
        ax.add_patch(Ellipse((x, y), w, h, angle=angle, fc=c, ec="k", lw=pt(ax, lw)))

    def curve(P, c, lw=3):
        ax.add_patch(
            PathPatch(
                MPath(P, [1] + [4] * (len(P) - 1)),
                facecolor=c,
                edgecolor="black",
                lw=pt(ax, lw),
            )
        )

    def head(x, X, y, s):
        line(ax, x, y, X, y, 2)
        txt((x + X) / 2, y - (31 if "\n" in s else 16), s)

    letter(ax, "a")
    for spec in [
        (24, 665, 47, "Sample collection and dissection"),
        (734, 1038, 61, "MERFISH acquisition"),
        (1065, 1380, 61, "Single-nucleus segmentation\nwith deep-learning model"),
        (1464, 1707, 61, "Hierarchical clustering"),
        (1765, 1977, 61, "Spatially resolved\nsingle-cell analysis"),
        (776, 943, 315, "Isolation of nuclei"),
        (1055, 1524, 315, "snRNA-seq"),
        (861, 1077, 512, "10x Visium platform"),
        (1283, 1574, 512, "In situ whole transcriptomics"),
    ]:
        head(*spec)
    for x, w, c in [(48, 121, "#00f4f5"), (170, 224, "#39b852"), (395, 225, "#ff78a6")]:
        rect(ax, x, 53, w, 30, c)
    txt(282, 68, "2nd Trimester")
    txt(506, 68, "3rd Trimester")
    arr(48, 135, 650, 135)
    txt(40, 116, "GW")
    for x, t in zip([169, 205, 297, 337, 574, 620], ["", 15, 20, 22, 34, ""]):
        line(ax, x, 129, x, 144, 2)
        txt(x, 116, t)
    grey = "#c5c5c5"
    curve(
        [
            (132, 362),
            (111, 350),
            (110, 391),
            (66, 370),
            (21, 344),
            (52, 229),
            (145, 223),
            (216, 211),
            (315, 286),
            (307, 346),
            (304, 395),
            (229, 377),
            (189, 397),
            (151, 407),
            (126, 390),
            (132, 362),
        ],
        grey,
        4,
    )
    curve([(132, 364), (144, 314), (187, 337), (207, 310)], "none")
    curve(
        [
            (112, 616),
            (63, 663),
            (4, 576),
            (69, 510),
            (135, 443),
            (273, 484),
            (300, 578),
            (321, 649),
            (216, 638),
            (188, 652),
            (147, 659),
            (125, 646),
            (125, 620),
            (123, 614),
            (119, 613),
            (112, 616),
        ],
        grey,
        4,
    )
    curve(
        [
            (219, 560),
            (164, 513),
            (88, 543),
            (108, 604),
            (134, 625),
            (136, 550),
            (191, 560),
            (198, 560),
            (215, 567),
            (219, 560),
        ],
        grey,
    )
    for x, y, w, h, ang, c, X, Y, s in [
        (98, 273, 34, 74, 24, "#ff716d", 49, 234, "PFC"),
        (137, 258, 25, 73, 19, "#ffff78", 123, 196, "PMC/M1"),
        (169, 262, 27, 81, 33, "#83ff5c", 188, 203, "S1"),
        (224, 268, 57, 30, 30, "#69ffdf", 241, 222, "Par"),
        (278, 308, 28, 52, -36, "#6dafff", 300, 266, "Occi"),
        (181, 353, 51, 43, 10, "#ffa778", 243, 361, "Temp"),
        (270, 604, 63, 46, 29, "#9761ff", 282, 515, "V2"),
        (281, 606, 31, 36, 24, "#ee77ff", 317, 560, "V1"),
    ]:
        oval(x, y, w, h, c, 3, ang)
        line(ax, x, y, x + 0.7 * (X - x), y + 0.7 * (Y - y), 2)
        txt(X, Y, s)
    curve(
        [
            (83, 541),
            (74, 477),
            (233, 478),
            (230, 527),
            (228, 557),
            (178, 501),
            (105, 544),
            (90, 552),
            (85, 548),
            (83, 541),
        ],
        "#b45f38",
    )
    curve(
        [
            (221, 552),
            (235, 593),
            (189, 621),
            (150, 610),
            (139, 577),
            (221, 617),
            (221, 552),
        ],
        "#40369f",
    )
    txt(108, 456, "Cing")
    line(ax, 110, 472, 122, 511, 2)
    txt(172, 634, "Hippo")
    line(ax, 179, 620, 181, 602, 2)
    txt(70, 392, "Lateral")
    txt(70, 650, "Medial")
    arr(344, 366, 446, 366)
    txt(390, 345, "Cryosection")

    def tissue(
        x, y, w=145, colors=("#686868", "#d4d4d4", "#8c8c8c", "#666666"), dots=False
    ):
        u, v = np.meshgrid(
            np.arange(0, 145, 5 if dots else 1), np.arange(0, 145, 5 if dots else 1)
        )
        d = ((u - 84) / 86) ** 2 + (144 - v) / 145
        ids = np.select([d > 0.91, d > 0.59, d > 0.24], [0, 1, 2], 3)
        C = np.array(colors)[ids]
        C[d > 1.0] = "#ffffff"
        if dots:
            points(ax, x + 2 + u.ravel(), y + 2 + v.ravel(), C.ravel(), 4.9)
        else:
            bitmap(
                ax,
                np.array([mpl.colors.to_rgb(s) for s in C.ravel()]).reshape(
                    145, 145, 3
                ),
                (x, y, w, w),
            )
            ax.images[-1].set_zorder(1)
        rect(ax, x, y, w, w, "none", "k", 2)

    for k in [2, 1, 0]:
        tissue(527 - 25 * k, 252 + 25 * k)
    arr(602, 251, 769, 171, 0.34)
    arr(649, 408, 791, 408)
    arr(549, 447, 836, 608, -0.31)
    txt(688, 495, "For a subset\nof samples on\nconsecutive\nsections")
    arr(516, 583, 434, 583)
    arr(484, 618, 484, 536)
    txt(484, 522, "Dorsal")
    txt(484, 633, "Ventral")
    txt(393, 583, "Anterior")
    txt(560, 583, "Posterior")
    poly([(773, 221), (902, 166), (998, 174), (918, 221)], "#d4d4d4")
    poly([(828, 220), (932, 178), (990, 176), (916, 220)], "#999999", 0)
    for x, y, c, s in [
        (853, 165, "lime", "0…101"),
        (898, 180, "red", "1…110"),
        (933, 165, "cyan", "0…100"),
        (953, 152, "red", "1…001"),
    ]:
        line(ax, x, y, x, y + 26, 2)
        line(ax, x - 6, y + 28, x + 16, y + 28, 2, "blue")
        oval(x, y, 15, 15, c)
        txt(x, y - 40, s, 18, angle=90)
    arr(993, 150, 1107, 150)
    rng = np.random.default_rng(8)
    rect(ax, 1128, 81, 146, 146, "#191a23")
    for x, y in rng.uniform([1138, 91], [1264, 217], (173, 2)):
        oval(
            x,
            y,
            19,
            13,
            rng.choice(["#ff7521", "#ff7521", "#54f42a", "#d46d99", "#5783b7"]),
            0,
            rng.uniform(0, 180),
        )
    arr(1334, 149, 1451, 149)
    txt(1383, 120, "Data\nintegration")
    for i, (c, s, n) in enumerate(
        zip(
            ["#00ffff", "#31fe39", "#ffdf32"],
            ["H1:\ncell class", "H2:\ncell type", "H3:\ncell subtype"],
            [len(cfg["classes"]), len(cfg["order"]), cfg.get("subtypes", "")],
        )
    ):
        x = 1562 - 25 * i
        y = 74 + 48 * i
        poly([(x, y), (3174 - x, y), (3199 - x, y + 48), (x - 25, y + 48)], c)
        txt(1587, y + 24, s, 19)
        txt(3203 - x + 14, y + 27, n)
    txt(1490, 96, "Input\ncells")
    txt(1697, 80, "No. of clusters", 18)
    arr(1699, 148, 1783, 148)
    bright = ["#ff2737", "#ffff52", "#38fc63", "#585eff"]
    tissue(1804, 74, 145, bright)
    tissue(1357, 532, 145, bright, True)
    poly(
        [(850, 356), (879, 356), (877, 405), (867, 446), (862, 446), (850, 404)],
        "#d4eff6",
        1,
    )
    poly([(850, 356), (822, 328), (815, 334), (843, 358)], "#ddd", 0.7)
    arr(970, 387, 1037, 387)
    for x, c in [(1126, "#9cbfe4"), (1182, "#f4eaa8")]:
        rect(ax, x, 327, 22, 122, c)
    rect(ax, 1066, 375, 200, 27, "#e0eced")
    for x in range(1083, 1268, 28):
        oval(x, 389, 10, 10, "#668fc1")
    arr(1284, 387, 1351, 387)
    for X, Y, c in [
        (1381, 350, "#239989"),
        (1382, 391, "#93c4e0"),
        (1399, 439, "#e1bd05"),
        (1422, 384, "#5577a1"),
        (1469, 362, "#b23988"),
        (1459, 423, "#895143"),
    ]:
        points(
            ax,
            X + rng.normal(0, 10, 115),
            Y + rng.normal(0, 17 if X == 1422 else 8, 115),
            c,
            2.6,
        )
    arr(1585, 232, 1700, 371, -0.46)
    arr(1574, 371, 1758, 371)
    txt(1660, 423, "Impute additional\ngenes of interest\nonto MERFISH")
    for x, y, s in [
        (1895, 314, "Gene X"),
        (1812, 403, "Gene Y"),
        (1893, 403, "Gene Z"),
    ]:
        tissue(x, y, 60, ["#eee", "#ccc", "#20bda3", "#2660c4"])
        txt(x + 30, y - 14, s)
    arr(1878, 298, 1878, 221)
    arr(1574, 602, 1881, 494, -0.18)
    txt(1805, 608, "Cross-platform\nvalidation")
    poly(
        [(882, 650), (890, 604), (960, 579), (1006, 611), (1006, 641), (929, 674)],
        "#bbb",
    )
    poly([(882, 650), (890, 604), (940, 623), (929, 674)], "#373739")
    poly([(922, 594), (945, 523), (999, 533), (975, 612)], "#56565a")
    poly([(935, 579), (949, 535), (983, 540), (969, 591)], "#e1e4e7")
    poly([(891, 605), (922, 594), (975, 612), (940, 623)], "#83868a")
    arr(1094, 596, 1245, 596)

