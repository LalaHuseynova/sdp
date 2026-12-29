#!/usr/bin/env python3
"""Relabelled copy (v10 paper, 26 Dec 2026) of scripts/falseflag_report.py.

Same data and drawing code. Changes: --out DIR (was <root>/analysis); --plain-labels: the four policy names
(Widen-Wait, Batch-Eager, Batch-Wait) instead of "DisScope (ours)", "Batch-wide (one incident)" and
"Batch-wide (tau)"; --creation-date T stores T as the PDF CreationDate. Without --plain-labels, with
--creation-date 2026-12-13T16:06:59, the PDF is byte-identical to the v8 paper's.

Original docstring:
Figure for the false-accusation sweep (DEVELOPMENT, EXPLORATORY, retrieval level).

Reads research_data/falseflag_dev_20261213/analysis.json (scripts/batchwide_analysis.py)
and writes <root>/analysis/fig_falseflag.{pdf,png}: the innocent contributor B's
useful-fact exposure against the number of false "unsafe" verdicts on B, one panel per
arrangement, localized placement (distributed is within 2.5 points; checked below).
Style as scripts/audit_coverage_report.py.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[3] / "research_data/falseflag_dev_20261213"
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
                     "font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False,
                     "legend.frameon": False, "savefig.bbox": "tight", "pdf.fonttype": 42})  # fmt: skip
COL = {"C": "#E69F00", "M": "#F0C060", "S": "#0072B2", "B1": "#009E73", "Bt": "#CC79A7"}
LS = {"C": "-", "M": "-.", "S": "-", "B1": "--", "Bt": ":"}
NAME = {"C": "Context-wide", "M": "Contributor-wide", "S": "DisScope (ours)",
        "B1": "Batch-wide (one incident)", "Bt": "Batch-wide (τ)"}  # fmt: skip
PANELS = [("same", "All flags in one B batch"), ("ctx", "Two B batches of one context"),
          ("spread", "All four B batches")]  # fmt: skip
KS = [1, 2, 4]


def cell(p, arr, k):
    return f"ffl_{p}_one_k1" if k == 1 else f"ffl_{p}_{arr}_k{k}"


NAME_PLAIN = {"C": "Context-wide", "M": "Contributor-wide", "S": "Widen-Wait", "B1": "Batch-Eager",
              "Bt": "Batch-Wait"}  # fmt: skip


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--plain-labels", action="store_true")
    ap.add_argument("--creation-date", default=None)
    a = ap.parse_args()
    names = NAME_PLAIN if a.plain_labels else NAME
    meta = {"metadata": {"CreationDate": datetime.fromisoformat(a.creation_date)}} if a.creation_date else {}
    d = json.loads((ROOT / "analysis.json").read_text())["cells"]
    v = lambda c, m: 100 * d[c]["values"]["innocent_useful_exposure"][m]  # noqa: E731
    gap = max(abs(v(cell("loc", a, k), m) - v(cell("dis", a, k), m))
              for a, _ in PANELS for k in KS for m in COL)  # fmt: skip
    assert gap <= 2.5, gap
    fig, axes = plt.subplots(1, 3, figsize=(7.0, 2.1), sharey=True)
    for ax, (arr, title) in zip(axes, PANELS):
        for m in ["M", "C", "Bt", "B1", "S"]:
            ax.plot(KS, [v(cell("loc", arr, k), m) for k in KS], LS[m], color=COL[m], marker="o",
                    ms=3, lw=1.4 if m == "S" else 1.1, label=names[m])  # fmt: skip
        ax.set_xticks(KS)
        ax.set_xlabel("false accusations of B", fontsize=7.5)
        ax.set_title(title, fontsize=8.5)
        ax.grid(color="#e6e6e6", lw=0.6)
        ax.set_ylim(-4, 100)
    axes[0].set_ylabel("B's useful facts exposed (%)")
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", bbox_to_anchor=(0.5, -0.07), ncol=5, fontsize=7)
    out = a.out
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / "fig_falseflag.pdf", **meta)
    fig.savefig(out / "fig_falseflag.png", dpi=170)
    print("wrote", out / "fig_falseflag.pdf", "max loc/dis gap", round(gap, 1))


if __name__ == "__main__":
    main()
