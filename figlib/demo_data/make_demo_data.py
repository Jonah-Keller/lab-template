"""Write small SYNTHETIC demo datasets for the figlib galleries. No real participants.

Run: .venv/bin/python figlib/demo_data/make_demo_data.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent
rng = np.random.default_rng(42)

# survival: two arms, exponential times, administrative censoring at 60 months
n = 400
group = np.repeat(["Treatment", "Control"], n // 2)
rate = np.where(group == "Treatment", 0.018, 0.028)
t_event = rng.exponential(1 / rate)
t_cens = rng.uniform(12, 60, n)
pd.DataFrame({"id": range(1, n + 1), "group": group,
              "time": np.round(np.minimum(t_event, t_cens), 2),
              "event": (t_event <= t_cens).astype(int),
              "age": np.round(rng.normal(62, 11, n), 0),
              "female": rng.integers(0, 2, n)}).to_csv(OUT / "survival.csv", index=False)

# subgroups: hazard ratios for a forest plot
rows = [("Overall", None, 400), ("Age <65 yr", "Age", 220), ("Age ≥65 yr", "Age", 180),
        ("Female", "Sex", 196), ("Male", "Sex", 204), ("Diabetes", "Comorbidity", 92),
        ("No diabetes", "Comorbidity", 308)]
est = np.exp(rng.normal(np.log(0.68), 0.12, len(rows)))
se = 0.9 / np.sqrt([r[2] for r in rows])
pd.DataFrame({"label": [r[0] for r in rows], "group": [r[1] or "" for r in rows], "n": [r[2] for r in rows],
              "estimate": est.round(2), "lower": (est * np.exp(-1.96 * se)).round(2),
              "upper": (est * np.exp(1.96 * se)).round(2)}).to_csv(OUT / "subgroups.csv", index=False)

# continuous: group comparison + x/y relationship, with paired ids
m = 180
grp = np.repeat(["Control", "Mild", "Severe"], m // 3)
x = rng.normal(50, 12, m)
y = 0.6 * x + np.select([grp == "Control", grp == "Mild"], [0, 6], 12) + rng.normal(0, 8, m)
pd.DataFrame({"id": np.tile(range(1, m // 3 + 1), 3), "group": grp, "x": x.round(2),
              "y": y.round(2)}).to_csv(OUT / "continuous.csv", index=False)

# diffexp: volcano / heatmap input
g = 2000
lfc = rng.normal(0, 0.8, g)
lfc[:60] += rng.choice([-2.2, 2.2], 60)
p = 10 ** -np.abs(lfc * rng.uniform(1.0, 3.0, g))
pd.DataFrame({"feature": [f"GENE{i:04d}" for i in range(g)], "effect": lfc.round(3),
              "p": p.clip(1e-30, 1)}).to_csv(OUT / "diffexp.csv", index=False)

# balance: SMDs before / after matching, plus propensity scores
cov = ["Age", "Female sex", "Hypertension", "Diabetes", "Smoking", "Prior stroke", "Statin use", "BMI"]
pd.DataFrame({"covariate": cov, "smd_before": rng.uniform(-0.35, 0.45, len(cov)).round(3),
              "smd_after": rng.uniform(-0.06, 0.06, len(cov)).round(3)}).to_csv(OUT / "balance.csv", index=False)
tr = rng.integers(0, 2, 600)
ps = np.clip(rng.beta(np.where(tr == 1, 3, 2), np.where(tr == 1, 2, 3)), 0.01, 0.99)
pd.DataFrame({"treatment": tr, "ps": ps.round(4)}).to_csv(OUT / "propensity.csv", index=False)

# ordinal: mRS 0-6 distribution by arm (Grotta)
mrs = {"Treatment": [0.12, 0.18, 0.17, 0.16, 0.15, 0.08, 0.14],
       "Control": [0.07, 0.12, 0.15, 0.18, 0.19, 0.11, 0.18]}
pd.DataFrame([{"group": k, "category": i, "proportion": v} for k, vs in mrs.items()
              for i, v in enumerate(vs)]).to_csv(OUT / "ordinal.csv", index=False)

# trajectory: mean with CI over follow-up visits; spline: dose-response
times = [0, 3, 6, 12, 18, 24]
recs = []
for k, slope in [("Treatment", -0.9), ("Control", -0.3)]:
    for t in times:
        e = 30 + slope * t + rng.normal(0, 0.6)
        recs.append({"group": k, "time": t, "estimate": round(e, 2), "lower": round(e - 2.1, 2), "upper": round(e + 2.1, 2)})
pd.DataFrame(recs).to_csv(OUT / "trajectory.csv", index=False)
xs = np.linspace(10, 90, 60)
hr = np.exp(0.0006 * (xs - 40) ** 2 - 0.01 * (xs - 40))
pd.DataFrame({"x": xs.round(2), "estimate": hr.round(3), "lower": (hr * 0.82).round(3),
              "upper": (hr * 1.22).round(3)}).to_csv(OUT / "spline.csv", index=False)

# consort steps as JSON-able CSV
pd.DataFrame([{"step": 1, "label": "Patients screened", "n": 1240, "reason": "", "excluded": ""},
              {"step": 1, "label": "", "n": "", "reason": "Missing imaging", "excluded": 210},
              {"step": 1, "label": "", "n": "", "reason": "Age <18 yr", "excluded": 30},
              {"step": 2, "label": "Eligible", "n": 1000, "reason": "", "excluded": ""},
              {"step": 2, "label": "", "n": "", "reason": "No follow-up", "excluded": 600},
              {"step": 3, "label": "Analysed", "n": 400, "reason": "", "excluded": ""}]).to_csv(OUT / "consort.csv", index=False)
print("demo data written to", OUT)

# prediction: outcome with two risk scores and a predicted probability (ROC / calibration)
k = 600
lin = rng.normal(0, 1, k)
outcome = rng.binomial(1, 1 / (1 + np.exp(-(lin - 0.6))))
pd.DataFrame({"outcome": outcome, "score": (lin + rng.normal(0, 0.6, k)).round(3),
              "score_simple": (lin + rng.normal(0, 1.4, k)).round(3),
              "prob": (1 / (1 + np.exp(-(0.9 * lin - 0.5)))).round(4),
              "cohort": rng.choice(["Development", "Validation"], k)}).to_csv(OUT / "prediction.csv", index=False)

# heatmap: top 20 features by P x 8 synthetic samples (4 control, 4 case), each row z-scored.
# Written once here so R and Python draw the same matrix (their random generators differ).
hrng = np.random.default_rng(42)
de = pd.read_csv(OUT / "diffexp.csv").nsmallest(20, "p")
shift = np.repeat([-0.5, 0.5], 4)
mat = np.outer(de["effect"].to_numpy(), shift) + hrng.normal(0, 0.4, (len(de), 8))
mat = (mat - mat.mean(1, keepdims=True)) / mat.std(1, ddof=1, keepdims=True)
pd.DataFrame(mat.round(4), index=de["feature"].to_numpy(),
             columns=[f"Control {i}" for i in range(1, 5)] + [f"Case {i}" for i in range(1, 5)]) \
    .rename_axis("feature").to_csv(OUT / "heatmap.csv")

# group_means: mean outcome with 95% CI per group of continuous.csv (bar_ci demo)
cont = pd.read_csv(OUT / "continuous.csv")
gm = cont.groupby("group", sort=False)["y"].agg(["mean", "std", "count"])
half = 1.96 * gm["std"] / np.sqrt(gm["count"])
pd.DataFrame({"group": gm.index, "estimate": gm["mean"].round(3), "lower": (gm["mean"] - half).round(3),
              "upper": (gm["mean"] + half).round(3)}).to_csv(OUT / "group_means.csv", index=False)

# ---- single-cell, network, overlap and GWAS panels (own generator, so the files above never change)
r2 = np.random.default_rng(42)
types = ["Endothelial", "Pericyte", "Smooth muscle", "Fibroblast", "Astrocyte", "Microglia", "Neuron"]

# cells: a made-up embedding (x, y), tissue position in micrometres and one gene's expression
centre = np.array([[-6, 4], [-3, 6], [-1, 3.5], [-6, -1], [3, 5], [2, -4], [7, 0]])
share = [0.12, 0.08, 0.07, 0.06, 0.22, 0.12, 0.33]
nc = 2400
ct = r2.choice(len(types), nc, p=share)
xy = centre[ct] + r2.normal(0, 0.75, (nc, 2))
vessel = np.array([[420, 380], [1080, 700], [1500, 260]])
near = ct < 4                                   # vascular cells sit in rings around three vessels
which, ang = r2.integers(0, 3, nc), r2.uniform(0, 2 * np.pi, nc)
rad = np.array([60, 70, 82, 98])[np.minimum(ct, 3)] + r2.normal(0, 5, nc)
tissue = np.where(near[:, None], vessel[which] + rad[:, None] * np.c_[np.cos(ang), np.sin(ang)],
                  np.c_[r2.uniform(0, 1900, nc), r2.uniform(0, 1000, nc)])
inside = ~near & (np.min(np.linalg.norm(tissue[:, None] - vessel[None], axis=2), axis=1) < 110)
expr = r2.gamma(2.0, np.array([0.5, 1.0, 1.3, 1.6, 0.25, 0.15, 0.1])[ct])
expr[r2.random(nc) > np.array([0.7, 0.85, 0.9, 0.95, 0.4, 0.3, 0.2])[ct]] = 0
pd.DataFrame({"cell_type": np.array(types)[ct], "umap1": xy[:, 0].round(3), "umap2": xy[:, 1].round(3),
              "x_um": tissue[:, 0].round(1), "y_um": tissue[:, 1].round(1),
              "expression": expr.round(3)})[~inside].to_csv(OUT / "cells.csv", index=False)

# markers: percent expressing and log2 fold change per gene and cell type
genes = [f"GENE{i:02d}" for i in range(1, 11)]
rows = []
for i, gene in enumerate(genes):
    for j, t in enumerate(types):
        hit = j == i % len(types)
        fc = r2.normal(1.6 if hit else 0, 0.35) * (1 if i < 7 else -1)
        rows.append({"gene": gene, "cell_type": t, "pct": round(float(r2.uniform(55, 95) if hit else r2.uniform(3, 40)), 1),
                     "log2fc": round(fc, 3), "fdr": round(float(10 ** -(abs(fc) * 2)), 5)})
pd.DataFrame(rows).to_csv(OUT / "markers.csv", index=False)

# enrichment: normalized enrichment scores for ten made-up gene sets
nes = np.r_[np.linspace(2.4, 1.0, 6), np.linspace(-0.9, -2.1, 4)] + r2.normal(0, 0.08, 10)
pd.DataFrame({"term": [f"Gene set {c}" for c in "ABCDEFGHIJ"], "nes": nes.round(2),
              "n_genes": r2.integers(12, 140, 10),
              "fdr": (10 ** -(np.abs(nes) * 1.6 - 1)).clip(1e-6, 1).round(5)}).to_csv(OUT / "enrichment.csv", index=False)

# nodes / edges: 18 made-up proteins in three modules, more links within a module than between
nn = 18
module = np.repeat(["Module 1", "Module 2", "Module 3"], nn // 3)
names = [f"PROT{i:02d}" for i in range(1, nn + 1)]
pd.DataFrame({"node": names, "module": module, "log2fc": r2.normal(0, 1, nn).round(2)}).to_csv(OUT / "nodes.csv", index=False)
pairs = [(i, j) for i in range(nn) for j in range(i + 1, nn)
         if r2.random() < (0.6 if module[i] == module[j] else 0.06)]
pd.DataFrame({"source": [names[i] for i, _ in pairs], "target": [names[j] for _, j in pairs],
              "score": r2.uniform(0.4, 1, len(pairs)).round(3)}).to_csv(OUT / "edges.csv", index=False)

# membership: which assays each of 400 synthetic participants has
have = {"Proteomics": 0.75, "MRI": 0.55, "Genotype": 0.6, "Cognition": 0.35}
pd.DataFrame({"id": range(1, 401), **{k: (r2.random(400) < v).astype(int) for k, v in have.items()}}) \
    .to_csv(OUT / "membership.csv", index=False)

# flow: counts moving through three stages
pd.DataFrame([("Referred", "MRI", "Included", 140), ("Referred", "MRI", "Excluded", 35),
              ("Referred", "No MRI", "Excluded", 45), ("Screened", "MRI", "Included", 95),
              ("Screened", "MRI", "Excluded", 25), ("Screened", "No MRI", "Included", 6),
              ("Screened", "No MRI", "Excluded", 54)],
             columns=["source", "imaging", "status", "n"]).to_csv(OUT / "flow.csv", index=False)

# gwas: 22 made-up chromosomes with four loci
length = np.linspace(240, 50, 22)
chrom = r2.choice(22, 6000, p=length / length.sum())
pos = r2.uniform(0, length[chrom])
logp = -np.log10(r2.uniform(0, 1, 6000))
gene = np.full(6000, "", dtype=object)
for c, at, peak, name in [(1, 90, 14, "LOCUS1"), (5, 60, 9.5, "LOCUS2"), (10, 70, 34, "LOCUS3"), (18, 30, 8.2, "LOCUS4")]:
    d = np.where(chrom == c, np.abs(pos - at), np.inf)
    hit = d < 4
    logp[hit] = np.maximum(logp[hit], peak * np.exp(-d[hit]) * r2.uniform(0.5, 1, hit.sum()))
    top = int(np.argmin(d))
    logp[top], gene[top] = peak, name
pd.DataFrame({"chrom": chrom + 1, "pos": (pos * 1e6).astype(int), "p": [f"{10 ** -v:.3g}" for v in logp],
              "gene": gene}).sort_values(["chrom", "pos"]).to_csv(OUT / "gwas.csv", index=False)
