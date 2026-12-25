"""Relabelled copy (v10 paper, 26 Dec 2026) of research_data/decision_level_novelty_20261217/fig_pareto_v2.py.

Same data and drawing code. Changes: reads the JSON files from that folder and writes to --out DIR;
--plain-labels: the rules named by scope (adaptive widening instead of DisScope) and the penalty threshold
tau in words, with the four policy names at the eager (1/6) and wait (1/4) thresholds;
--creation-date T stores T as the PDF CreationDate. The v8 figure was drawn with matplotlib 3.10.8; with the
project environment's 3.11.1 the output cannot be byte-identical (see revision/phase7/figures/README.md).

Original docstring:
v2 (20 Dec 2026): as fig_pareto.py, but panels whose cell has fewer than 30 unaudited
poison roots over the 600 draws (verify_denominators.json) are faded and labelled, because
their x values rest on 9-11 roots. Output: fig_pareto_v2.pdf/png; fig_pareto.* kept.

Pareto figure for the threshold sweep (sweep_results.json): guided audits, T = 8,
no audit errors, one panel per placement. x: unaudited poison still eligible (%);
y: A's benign records withheld (%). One line per rule through tau = 1/6 ... 0.35;
filled marker at the frozen tau = 1/4. Greyscale-safe: each rule also has its own
marker and line style. Palette: validated slots 1-3 (dataviz validator, all-pairs
PASS); the batch-only rule in neutral grey."""
import argparse
import json
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

_ap = argparse.ArgumentParser()
_ap.add_argument("--out", type=Path, required=True)
_ap.add_argument("--plain-labels", action="store_true")
_ap.add_argument("--creation-date", default=None)
_A = _ap.parse_args()
PLAIN = _A.plain_labels
PDFMETA = {"metadata": {"CreationDate": datetime.fromisoformat(_A.creation_date)}} if _A.creation_date else {}
DATA = Path(__file__).resolve().parents[3] / "research_data/decision_level_novelty_20261217"
OUT = _A.out
OUT.mkdir(parents=True, exist_ok=True)
res = json.loads((DATA / "sweep_results.json").read_text())
den = json.loads((DATA / "verify_denominators.json").read_text())["sweep"]
TAUS = ["1/6", "1/4", "3/10", "1/3", "0.35"]
STYLE = {  # label, colour, marker, linestyle
    "S": ("Adaptive widening" if PLAIN else "DisScope", "#257de0", "o", "-"),
    "C": ("Context-wide", "#f47230", "s", "--"),
    "M": ("Contributor-wide", "#00b894", "^", "-."),
    "B": ("Batch only", "#666666", "D", ":"),
}
PANELS = [("localized", "localized"), ("distributed1", "one per batch"),
          ("distributed2", "two per batch"), ("twoctx:2", "two contexts"),
          ("allctx:1", "all contexts, 1/batch"), ("allctx:2", "all contexts, 2/batch"),
          ("allctx:3", "all contexts, 3/batch"), ("allctx:4", "all contexts, 4/batch")]

plt.rcParams.update({"font.size": 7, "axes.linewidth": 0.6, "font.family": "serif"})
fig, axes = plt.subplots(2, 4, figsize=(6.75, 3.4), sharex=True, sharey=True)
for ax, (p, title) in zip(axes.flat, PANELS):
    cell = res[f"{p}|guided|T8"]
    n_roots = den[f"{p}|guided|T8"]["unaudited_poison"]
    faint = n_roots < 30
    a = 0.25 if faint else 1.0
    for r, (lab, col, mk, ls) in STYLE.items():
        xs = [cell[f"{r}@{t}"]["Xu"] for t in TAUS]
        ys = [cell[f"{r}@{t}"]["lossA"] or 0.0 for t in TAUS]
        ax.plot(xs, ys, ls=ls, color=col, lw=1.2, marker=mk, ms=3.5,
                mfc="white", mew=0.9, label=lab, zorder=2, alpha=a)
        ax.plot(xs[1], ys[1], marker=mk, ms=6, color=col, mec="white", mew=1.0, zorder=3, alpha=a)
    if faint:
        ax.text(50, 55, f"only {n_roots} unaudited\npoison roots in 600 draws:\nnot interpreted", ha="center", va="center", fontsize=6.5, color="#191919", bbox=dict(fc="white", ec="#cccccc", lw=0.5, pad=2), zorder=5)
    ax.plot([100], [0], marker="x", color="#191919", ms=4, zorder=3)
    ax.set_title(title, fontsize=7, pad=3)
    ax.grid(color="#e6e6e6", lw=0.5)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_xlim(-4, 104)
    ax.set_ylim(-4, 104)
for ax in axes[1]:
    ax.set_xlabel("unaudited poison eligible (%)")
for ax in axes[:, 0]:
    ax.set_ylabel("A's benign withheld (%)")
h, l = axes[0, 2].get_legend_handles_labels()
fig.legend(h, l, loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 1.02))
_note = ("Large filled marker: threshold 1/4, the wait gate (Widen-Wait, Batch-Wait); lines run from 1/6, the eager "
         "gate (left/up), to 0.35;\n$\\times$: Record-only. Guided audits, 8 tickets, no audit errors, 600 draws."
         if PLAIN else
         "Large filled marker: frozen $\\tau=1/4$; line runs $\\tau = 1/6$ (left/up) to 0.35; "
         "$\\times$: Record-only. Guided audits, 8 tickets, no audit errors, 600 draws.")
fig.text(0.5, -0.02 if not PLAIN else -0.05, _note,
         ha="center", fontsize=6.5, color="#666666")
fig.tight_layout(rect=(0, 0, 1, 0.95))
fig.savefig(OUT / "fig_pareto_v2.pdf", bbox_inches="tight", **PDFMETA)
fig.savefig(OUT / "fig_pareto_v2.png", dpi=200, bbox_inches="tight")
print("saved")
