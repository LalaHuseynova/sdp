#!/usr/bin/env python3
"""v8 paper figure (relabelled copy of scripts/section4_fig.py; same inputs, same plot): (a) decision model vs observed per cell; (b) padding theorem vs dilution cells.

python revision/phase6/section4_fig_v8.py --out ../drafts/paper_v8_20261225/figures
python revision/phase6/section4_fig_v8.py --out ../drafts/paper_v9_20261225/figures --plain-labels  (v9: axis words)
"""  # noqa: E501

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import padding_theorem as PT  # noqa: E402

BLUE, ORANGE, GRAY, INK, MUTED = "#257de0", "#f47230", "#999999", "#191919", "#666666"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--plain-labels", action="store_true", help="v9: words, not the symbols P, T")
    a = ap.parse_args(argv)
    H = json.loads(Path("research_data/hyp_model_dev_20261224/check.json").read_text())["cells"]
    D = json.loads(Path("research_data/s_phase_dev_20261223/analysis.json").read_text())["dilution"]
    plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED})  # fmt: skip  # noqa: E501
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(6.75, 2.3), constrained_layout=True)
    for lab, col, mk, keep in (("eager gate wins", BLUE, "o", lambda o: o <= -0.01),
                               ("wait gate wins", ORANGE, "^", lambda o: o >= 0.01),
                               ("tie (< 1 point)", GRAY, "s", lambda o: abs(o) < 0.01)):  # fmt: skip  # noqa: E501
        pts = [v for v in H.values() if keep(v["obs_diff"])]
        ax.scatter([100 * v["pred_delta"] for v in pts], [100 * v["obs_diff"] for v in pts], s=18, marker=mk,  # noqa: E501
                   c=col, edgecolors="white", linewidths=0.8, label=lab, zorder=2)  # fmt: skip
    lim = [-105, 45]
    ax.plot(lim, lim, color="#cccccc", lw=0.8, zorder=0)
    ax.axhline(0, color="#cccccc", lw=0.8, zorder=0)
    ax.axvline(0, color="#cccccc", lw=0.8, zorder=0)
    ax.set(
        xlim=lim,
        ylim=lim,
        xlabel="decision model: predicted Batch-Eager − Batch-Wait",
        ylabel="observed (points)",
    )  # noqa: E501
    ax.set_title("(a) 134 development cells", fontsize=8, loc="left")
    ax.legend(frameon=False, fontsize=6.5, loc="upper left")
    shades = {4: "#9dc8f7", 8: "#519ced", 14: "#1757ac"}
    for T, col in shades.items():
        Ps = list(range(0, 13))
        lab = f"{T} audits" if a.plain_labels else f"T = {T}"
        bx.plot(Ps, [PT.pi(33, 3, P, T, 2, 1) for P in Ps], color=col, lw=1.6, label=lab)
        xr = D[str(T)]["R"]["xu"]
        meas = [1 - D[str(T)]["B1"]["xu"][str(p)] / xr[str(p)] for p in (0, 2, 4)]
        bx.scatter([0, 2, 4], meas, s=22, c=col, edgecolors="white", linewidths=0.8, zorder=3)
    bx.axhline(0.05, color=MUTED, lw=0.8, ls=":")
    bx.text(12, 0.07, "ε = 0.05", color=MUTED, ha="right", fontsize=7)
    bx.set(xlim=(-0.3, 12.3), ylim=(0, 1), xlabel="benign padding roots in the poisoned batch" if a.plain_labels else "padding roots P in the poisoned batch",  # noqa: E501
           ylabel="Pr(eager gate reached)")  # fmt: skip
    bx.set_title("(b) padding: theory (lines) vs dilution cells (dots)", fontsize=8, loc="left")  # noqa: E501
    bx.legend(frameon=False, fontsize=6.5, loc="upper right")
    for ext in ("pdf", "png"):
        fig.savefig(a.out / f"section4.{ext}", dpi=200)
    print(a.out / "section4.png")


if __name__ == "__main__":
    main()
