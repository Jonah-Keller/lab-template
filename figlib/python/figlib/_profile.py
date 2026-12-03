"""Journal profiles: load figlib/journals.yaml, activate one, and style axes from it.

Adapted from ~/KundishoraLab/figure-templates/nejm_plots/style.py (use_nejm_style) and
~/KundishoraLab/pten-organoid/analysis/lib/nam.py (apply_rcparams) (2026-12-03).
Every size, font and colour comes from the active profile; nothing is hardcoded here.
"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

import matplotlib as mpl
from matplotlib import font_manager

PALETTE_ORDER = ("primary", "secondary", "tertiary", "quaternary", "accent", "neutral",
                 "light_neutral")
MM = 1 / 25.4
_ACTIVE = {"name": None}


def journals_path() -> Path:
    """journals.yaml: $FIGLIB_JOURNALS if set, else figlib/journals.yaml next to python/."""
    env = os.environ.get("FIGLIB_JOURNALS")
    if env:
        return Path(env)
    return Path(__file__).resolve().parent.parent.parent / "journals.yaml"


@lru_cache(maxsize=4)
def _load(path: str) -> dict:
    import yaml
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def journals() -> list[str]:
    """Names of the profiles defined in journals.yaml."""
    return list(_load(str(journals_path())))


def journal(name: str | None = None) -> dict:
    """The profile dict for `name` (None = the active profile; 'nejm' if none is active)."""
    name = name or _ACTIVE["name"] or "nejm"
    profiles = _load(str(journals_path()))
    if name not in profiles:
        raise ValueError(f"unknown journal {name!r}; choose from {sorted(profiles)}")
    prof = dict(profiles[name])
    prof["name"] = name
    return prof


def _font(prof) -> str:
    want = prof.get("font", "Arial")
    names = {f.name for f in font_manager.fontManager.ttflist}
    return want if want in names else "DejaVu Sans"


def rc_params(prof: dict) -> dict:
    """matplotlib rcParams for a profile (open axes, no grid, embedded TrueType)."""
    font, base, lw = _font(prof), prof["base_size"], prof["line_width"]
    cycle = [prof["palette"][k] for k in PALETTE_ORDER[:5]]
    return {
        "font.family": "sans-serif",
        "font.sans-serif": [font, "Arial", "DejaVu Sans"],
        "font.size": base,
        # log-axis ticks (10^x) are mathtext: set it in the same face so superscripts match
        "mathtext.fontset": "custom", "mathtext.rm": font, "mathtext.it": f"{font}:italic",
        "mathtext.bf": f"{font}:bold", "mathtext.default": "regular",
        "axes.titlesize": prof["title_size"], "axes.titleweight": "bold",
        "axes.labelsize": base, "xtick.labelsize": base, "ytick.labelsize": base,
        "legend.fontsize": base, "legend.title_fontsize": base, "legend.frameon": False,
        "axes.linewidth": lw, "xtick.major.width": lw, "ytick.major.width": lw,
        "xtick.major.size": 3, "ytick.major.size": 3, "xtick.minor.size": 1.5,
        "ytick.minor.size": 1.5, "lines.linewidth": lw * 2,
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
        "axes.edgecolor": "black", "axes.facecolor": "white", "figure.facecolor": "white",
        "axes.prop_cycle": mpl.cycler(color=cycle),
        "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
        "savefig.dpi": prof.get("dpi", 600), "savefig.facecolor": "white",
        "lines.solid_capstyle": "butt", "axes.unicode_minus": True,
    }


def use_journal(name: str) -> dict:
    """Activate a journal: sets rcParams and the default profile for every panel."""
    prof = journal(name)
    mpl.rcParams.update(rc_params(prof))
    _ACTIVE["name"] = name
    return prof


def resolve(journal_arg=None) -> dict:
    """A profile from None (active), a name, or an already-loaded dict."""
    if isinstance(journal_arg, dict):
        return journal_arg
    return journal(journal_arg)


def colors(prof: dict, palette=None, levels=None):
    """Colours for `levels`: from `palette` (list or {level: colour}) or the profile order.

    Returns a dict level -> colour when levels are given, else the ordered list.
    """
    if isinstance(palette, dict) and levels is not None:
        base = [palette.get(lv) for lv in levels]
        fallback = iter(colors(prof))
        return {lv: c if c else next(fallback) for lv, c in zip(levels, base)}
    seq = list(palette) if palette is not None else [prof["palette"][k] for k in PALETTE_ORDER[:5]]
    if levels is None:
        return seq
    return {lv: seq[i % len(seq)] for i, lv in enumerate(levels)}


def pal(prof: dict, key: str) -> str:
    return prof["palette"][key]


def style_axes(ax, prof: dict, *, xlab=None, ylab=None, title=None, open_axes=True):
    """Apply the profile to one axes explicitly (so a panel follows `journal=` even when a
    different journal is active)."""
    base, lw = prof["base_size"], prof["line_width"]
    ax.tick_params(labelsize=base, width=lw, length=3)
    for side, sp in ax.spines.items():
        sp.set_linewidth(lw)
        if open_axes and prof.get("axis_style", "open") == "open" and side in ("top", "right"):
            sp.set_visible(False)
    ax.grid(False)
    if xlab is not None:
        ax.set_xlabel(xlab, fontsize=base)
    else:
        ax.xaxis.label.set_size(base)
    if ylab is not None:
        ax.set_ylabel(ylab, fontsize=base)
    else:
        ax.yaxis.label.set_size(base)
    if title:
        ax.set_title(title, fontsize=prof["title_size"], fontweight="bold")
    return ax


def legend(ax, prof, handles=None, labels=None, **kw):
    kw.setdefault("frameon", False)
    kw.setdefault("fontsize", prof["base_size"])
    kw.setdefault("handlelength", 1.4)
    if handles is None:
        return ax.legend(**kw)
    return ax.legend(handles, labels, **kw)
