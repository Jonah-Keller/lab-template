"""Render every panel x journal to figlib/gallery/python/<journal>/<panel>.png, one composite
figure per journal, and the side-by-side index (figlib/gallery/index.html).

    .venv/bin/python figlib/python/make_gallery.py            # all journals
    .venv/bin/python figlib/python/make_gallery.py nejm       # one journal

The natneuro section also gets the three CortexKit pages (cortexkit_*.png, Python only).

Also reports panels whose drawing spills outside the figure box (a layout check that does not
need anyone to look at the PNGs).
"""
from __future__ import annotations

import html
import shutil
import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import figlib  # noqa: E402
from figlib import panels  # noqa: E402
from figlib.examples import EXAMPLES, call_string, draw  # noqa: E402

GALLERY = Path(__file__).resolve().parent.parent / "gallery"
DPI = 200          # gallery previews; figlib.save uses the profile's 600 dpi by default
COMPOSITE = ("km", "volcano", "violin", "love")
CORTEXKIT_JOURNAL = "natneuro"   # CortexKit whole-page figures (Python only) live in this section
CORTEXKIT_DPI = 120              # keeps each page PNG under 1.5 MB


def _spill(fig, tol_pt=1.0):
    """Points by which the drawn content exceeds the figure box (0 if it fits)."""
    fig.canvas.draw()
    bb = fig.get_tightbbox(fig.canvas.get_renderer())
    w, h = fig.get_size_inches()
    over = max(-bb.x0, -bb.y0, bb.x1 - w, bb.y1 - h, 0) * 72
    return over if over > tol_pt else 0.0


def render_journal(journal: str) -> list[str]:
    figlib.use_journal(journal)
    out_dir = GALLERY / "python" / journal
    problems = []
    for panel in panels.PANELS:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            ax = draw(panel, journal=journal)
            fig = ax.figure
            spill = _spill(fig)
        if spill:
            problems.append(f"{journal}/{panel}: content spills {spill:.1f} pt outside the figure")
        for w in caught:
            if "constrained_layout" in str(w.message) or "layout" in str(w.message).lower():
                problems.append(f"{journal}/{panel}: {w.message}")
        figlib.save(fig, out_dir / panel, formats=["png"], dpi=DPI, close=True)

    fig, axes = figlib.figure("double", height_mm=150, nrows=2, ncols=2, journal=journal)
    for ax, panel in zip(axes, COMPOSITE):
        draw(panel, journal=journal, ax=ax)
    figlib.tag_panels(fig, axes)
    spill = _spill(fig)
    if spill:
        problems.append(f"{journal}/composite: content spills {spill:.1f} pt")
    figlib.save(fig, out_dir / "composite", formats=["png"], dpi=DPI, close=True)
    plt.close("all")
    return problems


def render_cortexkit() -> list[str]:
    """The three CortexKit pages on their in-memory demo data (seed 42)."""
    from figlib import cortexkit as ck

    out_dir = GALLERY / "python" / CORTEXKIT_JOURNAL
    out_dir.mkdir(parents=True, exist_ok=True)
    problems = []
    for name in ck.FIGURES:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            fig = ck.figure(name, dpi=CORTEXKIT_DPI)
            ck.save(fig, out_dir / f"cortexkit_{name}.png", name, dpi=CORTEXKIT_DPI)
            plt.close(fig)
        problems += [f"cortexkit/{name}: {w.message}" for w in caught]
    return problems


def _cortexkit(journal):
    """Cards for the CortexKit block (Nature Neuroscience section only)."""
    if journal != CORTEXKIT_JOURNAL:
        return ""
    calls = {
        "atlas": "ck.atlas.compose(cells, markers, links, cfg)",
        "laminar": "ck.laminar.compose(cells, cfg)",
        "expression": "ck.expression.compose(cells, cfg)",
    }
    cards = []
    for name, call in calls.items():
        src = f"python/{journal}/cortexkit_{name}.png"
        cards.append(
            f'<div class="card"><h3>{name}</h3><figure><figcaption>Python</figcaption>'
            f'<div class="img"><img src="{src}" alt="CortexKit {name}" loading="lazy" '
            f'onerror="missing(this)"></div></figure>'
            f'<code>{html.escape(call)}</code>'
            f'<code>python -m figlib.cortexkit {name} --out {name}.pdf</code></div>')
    return ('<div class="ex"><h2>Nature Neuroscience: CortexKit (Python only)</h2>'
            '<p class="note">Whole-page single-cell / spatial atlas figures drawn in absolute page '
            'coordinates, on synthetic demo data (seed 42). No R twin: R users call them through '
            'reticulate or the command line. See docs/FIGURE_API.md section 7.</p>'
            f'<div class="grid">{"".join(cards)}</div></div>')


CSS = """
:root{--bg:#fff;--fg:#1d1d1f;--muted:#6b6b70;--card:#f6f6f7;--line:#dcdce0;--accent:#2c5f8a}
@media (prefers-color-scheme:dark){:root{--bg:#161618;--fg:#ececef;--muted:#a0a0a8;--card:#202024;
--line:#34343a;--accent:#7fb2e0}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);
font:15px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif}
header{padding:20px 16px 8px;max-width:1280px;margin:auto}h1{margin:0 0 4px;font-size:22px}
header p{margin:0;color:var(--muted)}
nav{position:sticky;top:0;background:var(--bg);border-bottom:1px solid var(--line);z-index:2}
nav div{max-width:1280px;margin:auto;padding:8px 16px;display:flex;gap:8px;flex-wrap:wrap}
nav button{font:inherit;padding:6px 14px;border:1px solid var(--line);border-radius:999px;
background:var(--card);color:var(--fg);cursor:pointer}
nav button[aria-selected=true]{background:var(--accent);color:#fff;border-color:var(--accent)}
main{max-width:1280px;margin:auto;padding:16px}.note{color:var(--muted);margin:0 0 16px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,560px),1fr));gap:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px}
.card h3{margin:0 0 8px;font-size:16px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:8px}
figure{margin:0}figcaption{font-size:12px;color:var(--muted);margin-bottom:4px}
.img{background:#fff;border:1px solid var(--line);border-radius:6px;min-height:120px;display:flex;
align-items:center;justify-content:center}.img img{max-width:100%;display:block}
.src{font-size:12px;margin:-4px 0 8px}.src span{color:var(--muted);word-break:break-all}
.src.j{color:#2e7d32}.src.s{color:#b26a00}
.ex{margin:0 0 24px}.ex h2{font-size:18px;margin:8px 0}.ex .card{margin-bottom:16px}
.ph{color:#888;font-size:12px;padding:16px;text-align:center}
code{display:block;font:12px/1.4 ui-monospace,Menlo,monospace;background:var(--bg);
border:1px solid var(--line);border-radius:6px;padding:6px 8px;margin-top:6px;overflow-x:auto;
white-space:pre}
@media (max-width:640px){.pair{grid-template-columns:1fr}}
"""

JS = """
function show(j){document.querySelectorAll('section').forEach(s=>s.hidden=s.id!==j);
document.querySelectorAll('nav button').forEach(b=>b.setAttribute('aria-selected',b.dataset.j===j));
try{localStorage.setItem('figlib-journal',j)}catch(e){}}
function missing(img){const d=document.createElement('div');d.className='ph';
d.textContent='Not rendered yet: '+img.getAttribute('src');img.replaceWith(d)}
let start='nejm';try{start=localStorage.getItem('figlib-journal')||start}catch(e){}
if(!document.getElementById(start))start='nejm';show(start);
"""


def _source_line(journal, panel):
    rows = [r for r in panels.style_source(panel, journal)] if panel in panels.PANELS else []
    if not rows:
        return ""
    _, _, impl, src = rows[0]
    if impl == "journal":
        return (f'<p class="src j">From the lab\'s {journal.upper()} paper code: '
                f'<span>{html.escape(src)}</span></p>')
    return '<p class="src s">Shared layout (no paper in this journal drew this panel yet)</p>'


def _card(journal, panel, py_call, r_call):
    py, r = f"python/{journal}/{panel}.png", f"R/{journal}/{panel}.png"

    def fig(src, who):
        return (f'<figure><figcaption>{who}</figcaption><div class="img">'
                f'<img src="{src}" alt="{panel} ({who}, {journal})" loading="lazy" '
                f'onerror="missing(this)"></div></figure>')
    return (f'<div class="card"><h3>{panel}</h3>{_source_line(journal, panel)}'
            f'<div class="pair">{fig(py, "Python")}'
            f'{fig(r, "R")}</div><code>{html.escape(py_call)}</code>'
            f'<code>{html.escape(r_call)}</code></div>')


EXEMPLARS = GALLERY.parent / "exemplars"


def _exemplars(journal):
    """Copy each paper exemplar's PNGs into the gallery and return its cards."""
    out = []
    for d in sorted(EXEMPLARS.glob(f"{journal}__*")):
        dest = GALLERY / "exemplars" / d.name
        dest.mkdir(parents=True, exist_ok=True)
        figs = []
        for name, who in (("figure_py.png", "Python"), ("figure_r.png", "R")):
            if (d / name).exists():
                shutil.copy2(d / name, dest / name)
                figs.append(f'<figure><figcaption>{who}</figcaption><div class="img"><img '
                            f'src="exemplars/{d.name}/{name}" loading="lazy" onerror="missing(this)">'
                            f'</div></figure>')
        readme = (d / "README.md").read_text(encoding="utf-8").splitlines() if (d / "README.md").exists() else []
        blurb = next((l for l in readme if l.strip() and not l.startswith("#")), "")
        out.append(f'<div class="card"><h3>{html.escape(d.name.split("__", 1)[1])}</h3>'
                   f'<p class="src"><span>{html.escape(blurb)}</span></p><div class="pair">{"".join(figs)}</div>'
                   f'<code>{"   ".join(f"figlib/exemplars/{d.name}/{f.name}" for f in sorted(d.glob("figure.*")) if f.suffix in (".py", ".R"))}</code></div>')
    return (f'<div class="ex"><h2>Figures from our papers, rebuilt on demo data</h2>{"".join(out)}</div>'
            if out else "")


def write_index(journals):
    nav = "".join(f'<button data-j="{j}" onclick="show(\'{j}\')">{j.upper()}</button>'
                  for j in journals)
    sections = []
    for j in journals:
        prof = figlib.journal(j)
        cards = [_card(j, p, call_string(p, "python"), call_string(p, "r")) for p in panels.PANELS]
        cards.append(_card(j, "composite", "figlib.tag_panels(fig, axes)  # km, volcano, violin, love",
                           "fl_compose(list(p1, p2, p3, p4), ncol = 2)"))
        n_j = sum(1 for r in panels.style_source(journal=j) if r[2] == "journal")
        sections.append(f'<section id="{j}" hidden><p class="note">{html.escape(prof["notes"])} '
                        f'<b>{n_j} of {len(panels.PANELS)}</b> panels use this journal\'s own paper code.</p>'
                        f'{_exemplars(j)}{_cortexkit(j)}<h2>Panels</h2><div class="grid">{"".join(cards)}</div></section>')
    page = (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>figlib gallery</title><style>{CSS}</style></head><body>'
            f'<header><h1>figlib gallery</h1><p>Every panel in every journal style, Python and R '
            f'side by side, drawn from the synthetic demo data. Calls assume '
            f'<code style="display:inline;padding:0 4px">from figlib import panels</code> and the '
            f'demo CSV loaded under its file name.</p></header>'
            f'<nav><div>{nav}</div></nav><main>{"".join(sections)}</main>'
            f'<script>{JS}</script></body></html>')
    (GALLERY / "index.html").write_text(page, encoding="utf-8")


def main(argv):
    journals = argv or figlib.journals()
    problems = []
    for j in journals:
        problems += render_journal(j)
    if CORTEXKIT_JOURNAL in journals:
        problems += render_cortexkit()
    write_index(figlib.journals())
    n = sum(1 for _ in (GALLERY / "python").rglob("*.png"))
    print(f"gallery: {n} PNGs under {GALLERY / 'python'}; index at {GALLERY / 'index.html'}")
    for p in problems:
        print("  layout:", p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
