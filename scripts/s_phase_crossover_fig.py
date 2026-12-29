#!/usr/bin/env python3
"""Crossover figure (Phase B): theory vs the 134 development cells. Reads theory_check.json only.

  python scripts/s_phase_crossover_fig.py
"""

from __future__ import annotations

import json
import statistics as st
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s_phase_dev as SP  # noqa: E402

D = Path("research_data/s_phase_theory_canary_20261223")
COL = {"B1": "#257de0", "Bt": "#f47230", "tie": "#999999"}
LAB = {"B1": "act at first incident wins", "Bt": "waiting wins", "tie": "tie (< 1 point)"}
MRK = {"B1": "o", "Bt": "^", "tie": "s"}


def main():
    cells = json.loads((D / "theory_check.json").read_text())["cells"]
    keys = ("pi", "A", "V", "u", "v", "N", "n")
    med = {k: st.median(v[k] for v in cells.values()) for k in keys}
    plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#666666", "axes.labelcolor": "#191919",
                         "xtick.color": "#666666", "ytick.color": "#666666"})  # fmt: skip
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.75, 2.25), constrained_layout=True)
    rr = np.linspace(0.01, 0.55, 200)
    bf = [SP.boundary_f(med, r, 1.0) for r in rr]
    xs = [r for r, f in zip(rr, bf) if f is not None]  # noqa: B905
    ys = [f for f in bf if f is not None]
    a.plot(xs, ys, color="#191919", lw=1.5, zorder=1)
    a.fill_between(xs, ys, 0.1, color="#efefef", zorder=0)
    a.text(0.30, 0.072, "theory: wait", color="#666666", ha="center")
    a.text(0.42, 0.004, "theory: act at first incident", color="#666666", ha="center")
    for obs in ("B1", "Bt", "tie"):
        for ok in (True, False):
            pts = [v for v in cells.values() if v["obs"] == obs and ((v["pred"] == obs) == ok or obs == "tie")]  # noqa: E501
            if obs == "tie" and not ok:
                continue
            kw = dict(s=22, marker=MRK[obs], linewidths=1.0, zorder=2)
            face = COL[obs] if ok else "white"
            a.scatter([v["r"] for v in pts], [v["f"] for v in pts], c=face, edgecolors=COL[obs] if not ok else "white", **kw)  # noqa: E501
            pd = [SP.delta_l1_l2(v, 1.0) for v in pts]
            b.scatter(pd, [100 * v["obs_diff"] for v in pts], c=face, edgecolors=COL[obs] if not ok else "white",  # noqa: E501
                      label=(LAB[obs] + ("" if ok else ", mispredicted")) if pts else None, **kw)  # fmt: skip  # noqa: E501
    a.set(xlim=(0, 0.55), ylim=(0, 0.08), xlabel="recall r (attack items flagged, selection included)",  # noqa: E501
          ylabel="false-flag rate f")  # fmt: skip
    a.set_title("(a) boundary at median constants", fontsize=8, loc="left")
    b.axhline(0, color="#cccccc", lw=0.8, zorder=0)
    b.axvline(0, color="#cccccc", lw=0.8, zorder=0)
    b.set(xlabel="predicted $L_1 - L_2$ (per batch, Poisson model)", ylabel="observed B-1 − B-τ (points)")  # noqa: E501
    b.set_title("(b) prediction vs observation, per cell", fontsize=8, loc="left")
    fig.legend(*b.get_legend_handles_labels(), frameon=False, fontsize=6.5, loc="outside lower center", ncol=3)  # noqa: E501
    for ext in ("pdf", "png"):
        fig.savefig(D / f"crossover.{ext}", dpi=200)
    print(D / "crossover.png", med)


if __name__ == "__main__":
    main()
