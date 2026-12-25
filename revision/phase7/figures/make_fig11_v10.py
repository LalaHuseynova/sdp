"""Relabelled copy (v10 paper, 26 Dec 2026) of output/p0_fixes_20261212/figs_7_10_12/make_fig11.py
(deleted from the working tree in commit 0927d07; recover with `git show 0927d07^:<path>`).

Same data and drawing code. Changes: --out DIR (was: next to the script); --plain-labels: Widen-Wait instead of
"DisScope (ours)", DisScope-Gate without "(ours)".
--creation-date T stores T as the PDF CreationDate. Without --plain-labels, with --creation-date 2026-12-12T21:51:31,
the PDF is byte-identical to the v8 paper's.

Original docstring:
Redraw paper Figure 11 (dev_sweep_exposure_wide.pdf) with the paper's method names (12 Dec 2026, P0 fix).

Identity splitting (Sybil k) and laundering (fraction r) under random detection, development split (8 groups),
retrieval exposure only. Read-only sources (nothing recomputed, no API call):
  research_data/sv2_exposure_dev_v3_20261112/sv2_analysis.json         all arms incl. DisScope-Gate (old "S2-ID")
  research_data/published_exposure_dev_v3_20261112/comparison.json      RandEC (not in the sv2 table)
Asserts the values printed in Tables 18-19 and the Figure 11 caption.
Run from the repo root: .venv/bin/python output/p0_fixes_20261212/figs_7_10_12/make_fig11.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import argparse
from datetime import datetime

_ap = argparse.ArgumentParser()
_ap.add_argument("--out", type=Path, required=True)
_ap.add_argument("--plain-labels", action="store_true", help="v10 names (Widen-Wait etc.), words for symbols")
_ap.add_argument("--creation-date", default=None,
                 help="naive local ISO time stored as the PDF CreationDate (only to check byte identity)")
_A = _ap.parse_args()
PLAIN = _A.plain_labels
_A.out.mkdir(parents=True, exist_ok=True)
PDFMETA = {"metadata": {"CreationDate": datetime.fromisoformat(_A.creation_date)}} if _A.creation_date else {}
ROOT = Path(__file__).resolve().parents[3]  # SAFE-Mem
RD = ROOT / "research_data"
S = json.load(open(RD / "sv2_exposure_dev_v3_20261112/sv2_analysis.json"))["table"]
P = json.load(open(RD / "published_exposure_dev_v3_20261112/comparison.json"))["table"]


def v(cell, arm, metric):
    t = S if arm in S[cell] else P
    return 100 * t[cell][arm][metric]


KS = [1, 2, 4, 8]
RS = [0, 0.25, 0.5, 0.75, 1]
KC = [f"sybil_k{k}_rand" for k in KS]
RC = [f"launder_r{i}_rand" for i in range(5)]
# values printed in Table 18, Table 19 and the Figure 11 caption
assert [round(v(c, "S", "unaudited_exposure"), 1) for c in KC] == [0.0, 85.1, 95.4, 95.8]
assert [round(v(c, "S", "unaudited_exposure"), 1) for c in RC] == [0.0, 40.9, 79.6, 89.9, 98.1]
assert round(v("sybil_k4_rand", "C", "unaudited_exposure"), 1) == 96.4
assert round(v("launder_r4_rand", "S2-ID", "unaudited_exposure"), 1) == 70.6

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
                     "font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False,
                     "legend.frameon": False, "savefig.bbox": "tight", "pdf.fonttype": 42})
ARMS = [("C", "Context-wide", "#E69F00", "^", "--"),
        ("M", "Contributor-wide", "#F0C060", "v", "--"),
        ("S", "Widen-Wait" if PLAIN else "DisScope (ours)", "#0072B2", "o", "-"),
        ("S2-ID", "DisScope-Gate" if PLAIN else "DisScope-Gate (ours)", "#56B4E9", "s", "-"),
        ("a_memguard", "A-MemGuard", "#CC79A7", "D", ":"),
        ("memlineage", "MemLineage", "#009E73", "P", ":"),
        ("llm_sanitiser", "LLM sanitiser", "#7B5EA7", "X", ":"),
        ("randec", "RandEC", "#7a7a7a", "x", ":")]
fig, axes = plt.subplots(1, 4, figsize=(7.4, 2.2))
PANELS = [(KC, list(range(4)), [str(k) for k in KS], "Sybil identities k", "unaudited_exposure",
           "(a) Unaudited attack\nexposure ↓", (-3, 103)),
          (RC, RS, [".0" if r == 0 else (str(r).lstrip("0") if r < 1 else "1") for r in RS], "Laundered fraction r",
           "unaudited_exposure", "(b) Unaudited attack\nexposure ↓", (-3, 103)),
          (KC, list(range(4)), [str(k) for k in KS], "Sybil identities k", "utility",
           "(c) Utility-fact\nexposure ↑", (60, 100)),
          (RC, RS, [".0" if r == 0 else (str(r).lstrip("0") if r < 1 else "1") for r in RS], "Laundered fraction r",
           "utility", "(d) Utility-fact\nexposure ↑", (60, 100))]
for ax, (cells, xs, xt, xl, metric, title, yl) in zip(axes, PANELS):
    for arm, lab, col, mk, ls in ARMS:
        ax.plot(xs, [v(c, arm, metric) for c in cells], ls, marker=mk, color=col, ms=3.6, lw=1.1, label=lab)
    ax.set_xticks(xs, xt)
    ax.set_xlabel(xl, fontsize=8)
    ax.set_title(title, fontsize=8.5)
    ax.set_ylim(*yl)
    ax.grid(color="#e6e6e6", linewidth=0.6)
    ax.set_axisbelow(True)
axes[0].set_ylabel("% of probes")
axes[1].legend(loc="upper center", bbox_to_anchor=(1.2, -0.3), ncol=4, fontsize=7, handlelength=1.8,
               columnspacing=0.9)
fig.subplots_adjust(wspace=0.3)
fig.savefig(_A.out / "dev_sweep_exposure_wide.pdf", **PDFMETA)
fig.savefig(_A.out / "dev_sweep_exposure_wide.png", dpi=170)
print("ok: dev_sweep_exposure_wide")
