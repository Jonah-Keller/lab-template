"""Draw the two EXAMPLE figures (fake data) the example project's registry points at.

    python tools/manuscript/example_project/make_example_figures.py
Real projects draw figures with figlib and their own producers; this only gives the builder something to embed.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

OUT = Path(__file__).resolve().parent / "results" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(42)

t = np.linspace(0, 6, 200)
fig, ax = plt.subplots(figsize=(3.4, 2.6), dpi=200)
for rate, lab in ((0.020, "Exposed"), (0.026, "Unexposed")):
    ax.step(t, 1 - np.exp(-rate * t * (1 + 0.02 * rng.standard_normal(t.size))), where="post", label=lab, lw=1)
ax.set_xlabel("Years since baseline")
ax.set_ylabel("Cumulative incidence")
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, fontsize=7)
fig.tight_layout()
fig.savefig(OUT / "fig1_primary_outcome.png")

fig, ax = plt.subplots(figsize=(3.4, 2.6), dpi=200)
ax.axis("off")
for y, txt in ((0.85, "Assessed (n=15,000)"), (0.5, "Eligible (n=13,100)"), (0.15, "Analysed (n=12,345)")):
    ax.text(0.5, y, txt, ha="center", va="center", fontsize=8, bbox=dict(boxstyle="square", fc="white"))
for y0, y1 in ((0.78, 0.57), (0.43, 0.22)):
    ax.annotate("", (0.5, y1), (0.5, y0), arrowprops=dict(arrowstyle="->"))
fig.savefig(OUT / "supp_cohort_flow.png")
print("wrote", *sorted(p.name for p in OUT.glob("*.png")))
