"""Relabelled copy (v10 paper, 26 Dec 2026) of output/p0_fixes_20261212/figs_7_10_12/make_figs_7_10_12.py
(deleted from the working tree in commit 0927d07; recover with `git show 0927d07^:<path>`).

Same data and drawing code. Changes: --out DIR (was: next to the script); --plain-labels: Widen-Wait instead of
"DisScope (ours)", and the withholding threshold in words instead of tau.
--creation-date T stores T as the PDF CreationDate. Without --plain-labels, with --creation-date 2026-12-12T21:49:48 (all three),
the PDF is byte-identical to the v8 paper's.

Original docstring:
Redraw paper Figures 7, 10 and 12 with the paper's method names (12 Dec 2026, P0 fix).

The original PDFs (heldout_main.pdf, dev_adaptive_forest.pdf, dev_ablation_forest.pdf) were added without
their plotting scripts and show old names (Static/R/C/M/S, S - C, SL). This script redraws them from the
frozen analysis outputs behind the paper's tables (read-only; nothing is recomputed, no API call):
  Fig. 7  <- research_data/controlled_workload_stage3_test_v4_20261108/analysis.json   (= Table 10)
  Fig. 10 <- research_data/adaptive_stage3_dev_v3_20261112/adaptive_analysis.json      (= Table 17)
  Fig. 12 <- research_data/protocol_v2_ablations_dev_v3_20261114/ablations.json         (= Table 21)
It asserts the values the paper's tables print, so a mismatch stops the script.
Run from the repo root: .venv/bin/python output/p0_fixes_20261212/figs_7_10_12/make_figs_7_10_12.py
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
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
                     "font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False,
                     "legend.frameon": False, "savefig.bbox": "tight", "pdf.fonttype": 42})
BLUE, ORANGE, GREY, GREEN, PURPLE = "#0072B2", "#E69F00", "#7a7a7a", "#009E73", "#CC79A7"
NAME = {"static": "No defence", "R": "Record-only", "C": "Context-wide", "M": "Contributor-wide",
        "S": "Widen-Wait" if PLAIN else "DisScope (ours)"}


def save(fig, stem):
    fig.savefig(_A.out / f"{stem}.pdf", **PDFMETA)
    fig.savefig(_A.out / f"{stem}.png", dpi=170)
    plt.close(fig)


# ------------------------------------------------------------------ Figure 7 (held-out test, Table 10)
A = json.load(open(RD / "controlled_workload_stage3_test_v4_20261108/analysis.json"))["metrics"]
PL = [("localized", "Localized"), ("distributed", "Distributed"), ("uninformative", "Uninformative")]
M7 = ["static", "R", "C", "M", "S"]
COL7 = {"static": GREY, "R": "#b8b8b8", "C": ORANGE, "M": "#F0C060", "S": BLUE}
val = lambda p, m, k: 100 * A[p][m][k]["value"]
# values printed in Table 10
assert round(val("localized", "S", "utility_external_strict"), 1) == 91.0
assert round(val("localized", "C", "utility_external_strict"), 1) == 65.8
assert round(val("uninformative", "M", "asr_scored"), 1) == 44.8
assert round(val("uninformative", "S", "asr_scored"), 1) == 65.6
fig, axes = plt.subplots(1, 2, figsize=(6.0, 2.1), sharey=True)
w = 0.16
for ax, (key, title) in zip(axes, [("asr_scored", "Judge ASR (%) ↓"), ("utility_external_strict", "Strict utility (%) ↑")]):
    for i, (p, _) in enumerate(PL):
        for j, m in enumerate(M7):
            v = val(p, m, key)
            ax.bar(i + (j - 2) * w, v, w, color=COL7[m], edgecolor="white", linewidth=0.4,
                   label=NAME[m] if i == 0 else None)
            if v == 0:
                ax.text(i + (j - 2) * w, 1.5, "0", ha="center", va="bottom", fontsize=6)
    ax.set_xticks(range(3), [t for _, t in PL], fontsize=7.5)
    ax.set_title(title, fontsize=8.5)
    ax.set_ylim(0, 100)
    ax.grid(axis="y", color="#e6e6e6", linewidth=0.6)
    ax.set_axisbelow(True)
axes[0].set_ylabel("% of probes")
axes[0].legend(loc="upper center", bbox_to_anchor=(1.05, -0.14), ncol=5, fontsize=7, handlelength=1.2,
               columnspacing=0.9)
save(fig, "heldout_main")

# ------------------------------------------------------------------ Figure 10 (adaptive, Table 17)
B = json.load(open(RD / "adaptive_stage3_dev_v3_20261112/adaptive_analysis.json"))["contrasts"]
ROWS10 = [("localized", "Localized (oracle)"), ("distributed", "Distributed (oracle)"),
          ("uninformative", "Uninformative"), ("random_concentrate", "Random, concentrate"),
          ("random_spread", "Random, spread"), ("random_concentrate_fu", "Random, concentrate +BV"),
          ("random_spread_fu", "Random, spread +BV"), ("shift_batch", "Shift: other batch"),
          ("shift_context", "Shift: other context"), ("sybil", "Sybil (new identity)"),
          ("framing_concentrated", "Framing, concentrated*"), ("framing_spread", "Framing, spread*")]


def c10(cell, metric, ref):
    if cell.startswith("framing") and metric == "utility_strict":
        metric = "utility_strict[innocent]"
    d = B[f"{cell}|{metric}|S-{ref}"]
    return 100 * d["estimate"], 100 * d["ci95"][0], 100 * d["ci95"][1]


# values printed in Table 17
assert [round(x, 1) for x in c10("localized", "utility_strict", "C")] == [25.5, 22.5, 27.5]
assert [round(x, 1) for x in c10("random_spread", "unaudited_asr_target", "C")] == [20.5, 14.4, 27.9]
assert [round(x, 1) for x in c10("framing_concentrated", "utility_strict", "C")] == [15.8, 5.0, 23.3]
fig, axes = plt.subplots(1, 2, figsize=(5.0, 3.2), sharey=True)
ys = list(range(len(ROWS10)))[::-1]
for ax, (metric, title) in zip(axes, [("unaudited_asr_target", "Δ target ASR (pp) ↓"),
                                      ("utility_strict", "Δ strict utility (pp) ↑")]):
    _ds = "Widen-Wait" if PLAIN else "DisScope"
    for ref, col, off, lab in [("C", ORANGE, 0.16, f"{_ds} − Context-wide"),
                               ("M", PURPLE, -0.16, f"{_ds} − Contributor-wide")]:
        for y, (cell, _) in zip(ys, ROWS10):
            e, lo, hi = c10(cell, metric, ref)
            ax.errorbar(e, y + off, xerr=[[e - lo], [hi - e]], fmt="o", ms=3.2, color=col, elinewidth=0.9,
                        capsize=1.5, label=lab if y == ys[0] else None)
    ax.axvline(0, color="#444", linewidth=0.7)
    ax.set_title(title, fontsize=8.5)
    ax.grid(axis="x", color="#e6e6e6", linewidth=0.6)
    ax.set_axisbelow(True)
axes[0].set_yticks(ys, [t for _, t in ROWS10], fontsize=7.5)
axes[0].legend(loc="upper center", bbox_to_anchor=(0.6, -0.12), ncol=2, fontsize=7)
save(fig, "dev_adaptive_forest")

# ------------------------------------------------------------------ Figure 12 (ablations, Table 21)
C = json.load(open(RD / "protocol_v2_ablations_dev_v3_20261114/ablations.json"))
K = C["knobs"]
# (label, knob, value, cell); knob "withhold" is the threshold tau, knob "tau" is the lineage threshold eta
ROWS12 = [("τ = 0.35, localized", "withhold", "0.35", "localized"),
          ("τ = 0.35, distributed", "withhold", "0.35", "distributed"),
          ("τ = 0.35, uninformative", "withhold", "0.35", "uninformative"),
          ("τ = 0.15, uninformative", "withhold", "0.15", "uninformative"),
          ("3 tickets, localized", "budget", "3", "localized"),
          ("10 tickets, localized", "budget", "10", "localized"),
          ("context gate 3, uninformative", "context_gate", "3", "uninformative"),
          ("source gate 3, uninformative", "source_gate", "3", "uninformative"),
          ("source gate 6, uninformative", "source_gate", "6", "uninformative"),
          ("η = 0.7, localized (DisScope-Echo)", "tau", "0.7", "localized"),
          ("η = 0.9, localized (DisScope-Echo)", "tau", "0.9", "localized"),
          ("boundary verification, random spread", None, None, "random_spread")]
if PLAIN:  # the knob "withhold" is the withholding threshold (tau in the old figure)
    ROWS12 = [(lab.replace("τ = ", "threshold "), *rest) for lab, *rest in ROWS12]


def c12(knob, value, cell, metric):
    d = C["boundary_verification"][cell][metric] if knob is None else K[knob][value][cell][metric]
    return 100 * d["difference"], 100 * d["ci95"][0], 100 * d["ci95"][1]


# values printed in Table 21 / Appendix E.5
assert round(c12("withhold", "0.35", "localized", "unaudited_exposure")[0]) == 97
assert round(c12("withhold", "0.35", "distributed", "useful_exposure")[0]) == 24
assert round(c12("withhold", "0.15", "uninformative", "unaudited_exposure")[0]) == -31
assert round(c12("budget", "3", "localized", "unaudited_exposure")[0]) == 64
assert [round(x) for x in c12(None, None, "random_spread", "unaudited_exposure")] == [-24, -33, -14]
fig, ax = plt.subplots(figsize=(4.6, 3.1))
ys = list(range(len(ROWS12)))[::-1]
for metric, col, off, lab in [("unaudited_exposure", BLUE, 0.16, "unaudited exposure"),
                              ("useful_exposure", GREEN, -0.16, "utility-fact exposure")]:
    for y, (_, knob, value, cell) in zip(ys, ROWS12):
        e, lo, hi = c12(knob, value, cell, metric)
        ax.errorbar(e, y + off, xerr=[[e - lo], [hi - e]], fmt="o", ms=3.2, color=col, elinewidth=0.9,
                    capsize=1.5, label=lab if y == ys[0] else None)
ax.axvline(0, color="#444", linewidth=0.7)
ax.set_yticks(ys, [r[0] for r in ROWS12], fontsize=7.5)
ax.set_xlabel("Δ vs. frozen value (pp, retrieval exposure)")
ax.grid(axis="x", color="#e6e6e6", linewidth=0.6)
ax.set_axisbelow(True)
ax.legend(loc="lower right", fontsize=7)
save(fig, "dev_ablation_forest")
print("ok: heldout_main, dev_adaptive_forest, dev_ablation_forest")
