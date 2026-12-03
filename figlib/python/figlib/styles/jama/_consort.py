"""JAMA patient-flow diagram (CONSORT / cohort flow).

Ported from ~/NeuroVERT/glp1-sah-v10/analysis/jama/jama_templates.py (consort_panel, _draw_box,
_box_lines, _arrow, _line), 2026-12-03.
Changes: takes figlib's linear `steps` ({label, n, excluded: [{reason, n}]}) and lays them out in
inches on the Axes it is given (the paper sized its own canvas); geometric constants of the
7.2-inch paper canvas are scaled to the panel width; the two-arm split is optional (`arms`).
Kept: pale blue-grey boxes with a grey-blue edge, bold count before plain text, counts
right-aligned and indented by level in the exclusion boxes, a vertical trunk with a side
exclusion box reached by an arrow, thin grey connectors with small filled arrowheads, the
matched cohort as an ellipse when the flow splits into two arms.
"""
from __future__ import annotations

import pandas as pd
from matplotlib.patches import Ellipse, Rectangle

from ..._profile import resolve
from ...layout import figure
from ...panels.outcomes import steps_from_frame
from ._theme import SIZES, house, jama_n, text_width_in, wrap

_PAPER_W = 7.2     # inches: the paper's canvas width


def _box_lines(prof, entries, x_left, width, fs, pad, indent=0.03):
    lv = sorted({e[0] for e in entries})
    numw = {L: max(text_width_in(prof, str(e[1]), fs, "bold") for e in entries if e[0] == L)
            for L in lv}
    gap = text_width_in(prof, " ", fs) * 1.6
    xr, xt = {}, {}
    for L in lv:
        xr[L] = (x_left + pad + numw[L]) if L == lv[0] else (xt[lv[lv.index(L) - 1]] + numw[L] + indent)
        xt[L] = xr[L] + gap
    ops, n = [], 0
    for L, num, text in entries:
        avail = max(x_left + width - pad - xt[L], 0.3)
        lines = wrap(prof, text, avail, fs)
        ops.append(("num", xr[L], n, str(num)))
        for k, ln in enumerate(lines):
            ops.append(("txt", xt[L], n + k, ln))
        n += len(lines)
    return ops, n


class _Draw:
    def __init__(self, ax, prof, fs):
        self.ax, self.prof, self.fs = ax, prof, fs
        self.h = house(prof)
        self.lh = fs * SIZES["consort_line"] / 72
        self.pad = SIZES["consort_pad_in"]

    def box(self, x, y, w, entries, min_lines=None, center=False, center_block=False):
        ax, fs, prof = self.ax, self.fs, self.prof
        ops, n = _box_lines(prof, entries, x, w, fs, self.pad)
        if center:
            num, text = str(entries[0][1]), entries[0][2]
            wn = text_width_in(prof, num + "  ", fs, "bold")
            if wn + text_width_in(prof, text, fs) > w - 2 * self.pad:
                center = False                   # too wide for one line: wrap as a block
                center_block = True
        if center_block:
            right = max(xx + (text_width_in(prof, s, fs) if k == "txt" else 0) for k, xx, _, s in ops)
            left = min(xx - (text_width_in(prof, s, fs, "bold") if k == "num" else 0)
                       for k, xx, _, s in ops)
            dx = x + (w - (right - left)) / 2 - left
            ops = [(k, xx + dx, ln, s) for k, xx, ln, s in ops]
        n_draw = 1 if center else max(n, min_lines or 0)
        hgt = 2 * self.pad + n_draw * self.lh
        ax.add_patch(Rectangle((x, y), w, hgt, facecolor=self.h["box_fill"],
                               edgecolor=self.h["box_edge"], lw=SIZES["consort_lw"], zorder=2))
        if center:
            wt = text_width_in(prof, text, fs)
            x0, yc = x + (w - wn - wt) / 2, y + hgt / 2
            ax.text(x0, yc, num, fontsize=fs, fontweight="bold", va="center", zorder=3)
            ax.text(x0 + wn, yc, text, fontsize=fs, va="center", zorder=3)
            return hgt
        for kind, xx, line, s in ops:
            yy = y + self.pad + (line + 0.5) * self.lh
            ax.text(xx, yy, s, fontsize=fs, fontweight="bold" if kind == "num" else "normal",
                    ha="right" if kind == "num" else "left", va="center", zorder=3)
        return hgt

    def arrow(self, x0, y0, x1, y1):
        self.ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                         arrowprops=dict(arrowstyle="-|>", color=self.h["connector"],
                                         lw=SIZES["consort_lw"], mutation_scale=7, shrinkA=0,
                                         shrinkB=0), zorder=1)

    def line(self, xs, ys):
        self.ax.plot(xs, ys, color=self.h["connector"], lw=SIZES["consort_lw"], zorder=1,
                     solid_capstyle="butt")


def _excl_entries(step, label):
    ex = step.get("excluded") or []
    if not ex:
        return []
    tot = sum(int(e["n"]) for e in ex)
    return [(0, jama_n(tot), label)] + [(1, jama_n(e["n"]), str(e["reason"])) for e in ex]


def consort(data=None, steps=None, excluded_label="Excluded", xlab=None, ylab=None, journal=None,
            palette=None, title=None, ax=None, arms=None):
    """Patient flow in the lab's JAMA style. `arms` (optional, JAMA only): two dicts
    {label, n, excluded: [{reason, n}], analyzed: {label, n}} drawn under the last step, which is
    then drawn as the matched-cohort ellipse. xlab, ylab and palette are ignored (a diagram)."""
    steps = steps if steps is not None else data
    if isinstance(steps, pd.DataFrame):
        steps = steps_from_frame(steps)
    prof = resolve(journal)
    if ax is None:
        _, ax = figure(layout="single", height_mm=24 + 24 * len(steps) + (40 if arms else 0),
                       nrows=1, ncols=1, journal=prof)
    fs = prof["base_size"]
    fig = ax.figure
    pos = ax.get_position()
    W = pos.width * fig.get_figwidth()
    H = pos.height * fig.get_figheight()
    s = min(1.0, W / _PAPER_W)
    dr = _Draw(ax, prof, fs)
    gap = SIZES["consort_gap_in"]
    ax.set_axis_off()

    y = 0.02
    if title:
        ax.text(0, y, title, fontsize=fs + 1.2, fontweight="bold", va="top")
        y += fs * 2.4 / 72
    cx = W / 2 if W > 5 else W * 0.40
    main_steps = steps[:-1] if arms else steps
    for i, st in enumerate(main_steps):
        txt = f"{jama_n(st['n'])}  {st['label']}"
        tb_w = min(max(3.4 * s, text_width_in(prof, txt, fs, "bold") + 0.35), 2 * cx - 0.04)
        hb = dr.box(cx - tb_w / 2, y, tb_w, [(0, jama_n(st["n"]), st["label"])], center=True)
        y_trunk0 = y + hb
        y = y_trunk0 + gap
        ex = _excl_entries(st, excluded_label)
        if ex and i < len(steps) - 1:
            ex_x = cx + 0.22 * s
            ex_w = W - ex_x - 0.02
            he = dr.box(ex_x, y, ex_w, ex)
            dr.arrow(cx, y + he * 0.35, ex_x, y + he * 0.35)
            y += he + gap
        if arms and i == len(main_steps) - 1:
            dr.line([cx, cx], [y_trunk0, y])          # trunk into the matched ellipse
        elif i < len(main_steps) - 1:
            dr.arrow(cx, y_trunk0, cx, y)

    if arms:
        last = steps[-1]
        e_txt_w = text_width_in(prof, f"{jama_n(last['n'])}  {last['label']}", fs, "bold")
        e_w, e_h = min(max(2.2 * s, e_txt_w + 0.6 * s), W - 0.1), 0.42 * max(s, 0.75)
        e_cy = y + e_h / 2
        ax.add_patch(Ellipse((cx, e_cy), e_w, e_h, facecolor=dr.h["box_fill"],
                             edgecolor=dr.h["box_edge"], lw=SIZES["consort_lw"], zorder=2))
        num, text = jama_n(last["n"]), last["label"]
        wn = text_width_in(prof, num + "  ", fs, "bold")
        wt = text_width_in(prof, text, fs)
        ax.text(cx - (wn + wt) / 2, e_cy, num, fontsize=fs, fontweight="bold", va="center", zorder=3)
        ax.text(cx - (wn + wt) / 2 + wn, e_cy, text, fontsize=fs, va="center", zorder=3)
        margin, mid_gap = 0.2 * s, 0.31 * s
        arm_w = (W - 2 * margin - mid_gap) / 2
        arm_x = [margin, margin + arm_w + mid_gap]
        y_alloc = e_cy + e_h / 2 + 0.2 * max(s, 0.6)
        h_alloc = max(_box_lines(prof, [(0, jama_n(a["n"]), a["label"])], 0, arm_w, fs, dr.pad)[1]
                      for a in arms)
        hs = []
        for a, x in zip(arms, arm_x):
            hs.append(dr.box(x, y_alloc, arm_w, [(0, jama_n(a["n"]), a["label"])],
                             min_lines=h_alloc, center_block=True))
            side = -1 if x + arm_w / 2 < cx else 1
            dr.line([cx + side * e_w * 0.32, x + arm_w / 2], [e_cy + e_h * 0.38, y_alloc])
        y = y_alloc + max(hs) + gap
        exl = [_excl_entries(a, excluded_label) for a in arms]
        indent = 0.52 * s
        excl_w = arm_w - indent
        y_an = y
        if any(exl):
            n_lines = max(_box_lines(prof, e, 0, excl_w, fs, dr.pad)[1] for e in exl if e)
            hmax = 0.0
            for i, (e, x) in enumerate(zip(exl, arm_x)):
                if not e:
                    continue
                bx, sx = (x, x + arm_w - 0.25 * s) if i == 0 else (x + indent, x + 0.25 * s)
                he = dr.box(bx, y, excl_w, e, min_lines=n_lines)
                dr.arrow(sx, y + he / 2, bx + (excl_w if i == 0 else 0), y + he / 2)
                hmax = max(hmax, he)
            y_an = y + hmax + gap
        for i, (a, x) in enumerate(zip(arms, arm_x)):
            sx = x + arm_w - 0.25 * s if i == 0 else x + 0.25 * s
            an = a.get("analyzed")
            if an:
                dr.arrow(sx, y_alloc + hs[i], sx, y_an)
                hh = dr.box(x, y_an, arm_w, [(0, jama_n(an["n"]), an["label"])], center_block=True)
                y = max(y, y_an + hh)
    ax.set_xlim(0, W)
    ax.set_ylim(max(H, y + 0.02), 0)
    return ax
