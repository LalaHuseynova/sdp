#!/usr/bin/env python3
"""Relabelled copy (v10 paper, 26 Dec 2026) of scripts/audit_coverage_report.py.

Same data and drawing code. Changes: --out DIR (was <root>/analysis); --plain-labels: Widen-Wait instead of
"DisScope (ours)" and words instead of the symbols Xall, Xf, Xu and rho; --creation-date T stores T as the PDF
CreationDate. Without --plain-labels, with --creation-date 2026-12-13T11:19:04 (fig_security), 11:19:05
(fig_utility_key) or 11:19:06 (fig_model_check), each PDF is byte-identical to the v8 paper's.

Original docstring:
Figures and tables for the audit-coverage study (DEVELOPMENT, EXPLORATORY, retrieval-level).

Reads <root>/analysis/analysis.json (written by audit_coverage_analysis.py) and writes, to the
same folder: fig_security.{pdf,png}, fig_utility.{pdf,png}, fig_model_check.{pdf,png},
fig_cost.{pdf,png} and report_tables.md. No network, no paid call, frozen code untouched.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import sys  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from audit_coverage_analysis import exact  # noqa: E402

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
                     "font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False,
                     "legend.frameon": False, "savefig.bbox": "tight", "pdf.fonttype": 42})  # fmt: skip
BLUE, ORANGE, GREY = "#0072B2", "#E69F00", "#7a7a7a"
COL = {"static": GREY, "R": "#b8b8b8", "C": ORANGE, "M": "#F0C060", "S": BLUE}
NAME = {"static": "No defence", "R": "Record-only", "C": "Context-wide", "M": "Contributor-wide",
        "S": "DisScope (ours)"}  # fmt: skip
LS = {"static": ":", "R": "--", "C": "-", "M": "-.", "S": "-"}
RULES = [("oracle", "Oracle selection"), ("random", "Random (uniform)"),
         ("stratified", "Random, one per batch first"), ("adaptive", "Adaptive (exploratory)")]  # fmt: skip
METHODS = ["static", "R", "C", "M", "S"]
PLAIN = False
PDFMETA: dict = {}
COV = "contribution coverage ρ (%)"
PRICE = 0.15  # illustrative USD per 1M input tokens (GPT-4o-mini list price); estimate only


def series(D, rule, method, metric):
    xs, ys, lo, hi = [], [], [], []
    for c in sorted((c for c in D["cells"].values() if c["rule"] == rule), key=lambda c: c["T"]):
        v = c["methods"][method][metric]
        if v["mean"] is None:
            continue
        xs.append(100 * c["rho_contrib"])
        ys.append(100 * v["mean"])
        ci = v["ci95_groups"] or [v["mean"], v["mean"]]
        lo.append(100 * ci[0])
        hi.append(100 * ci[1])
    return xs, ys, lo, hi


def panel_fig(D, metric, ylabel, stem, out, methods=METHODS):
    fig, axes = plt.subplots(1, 4, figsize=(7.0, 2.1), sharey=True)
    fz = D["cells"]["frozen|T5"]
    for ax, (rule, title) in zip(axes, RULES):
        for m in methods:
            x, y, lo, hi = series(D, rule, m, metric)
            ax.plot(x, y, LS[m], color=COL[m], marker="o", ms=2.6, lw=1.2, label=NAME[m])
            if m not in ("static", "R"):  # bands only for the audit-propagating methods
                ax.fill_between(x, lo, hi, color=COL[m], alpha=0.13, lw=0)
        for m in methods:
            ax.plot(100 * fz["rho_contrib"], 100 * fz["methods"][m][metric]["mean"], "*",
                    color=COL[m], ms=6, mec="black", mew=0.3)  # fmt: skip
        ax.set_xscale("log")
        ax.set_xticks([2.9, 5.9, 11.8, 20.6, 41.2], ["2.9", "5.9", "11.8", "20.6", "41.2"], fontsize=7)
        ax.minorticks_off()
        ax.set_title(title, fontsize=8.5)
        ax.set_xlabel(COV, fontsize=7.5)
        ax.grid(color="#e6e6e6", lw=0.6)
        ax.set_ylim(-3, 103)
    axes[0].set_ylabel(ylabel)
    h, lab = axes[0].get_legend_handles_labels()
    h.append(plt.Line2D([], [], ls="", marker="*", color="#999", mec="black", mew=0.3, ms=6))
    lab.append("frozen schedule (T = 5)")
    fig.legend(h, lab, loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=6, fontsize=7)
    fig.savefig(out / f"{stem}.pdf", **PDFMETA)
    fig.savefig(out / f"{stem}.png", dpi=170)
    plt.close(fig)


def model_check(D, out):
    fig, ax = plt.subplots(figsize=(3.4, 2.3))
    Ts = list(range(0, 34))
    for m in ["C", "M", "S"]:
        ax.plot([100 * t / 34 for t in Ts], [100 * exact(m, t) for t in Ts], LS[m], color=COL[m], lw=1.1,
                label=f"{NAME[m]}: exact P(withhold)")  # fmt: skip
        cells = sorted((c for c in D["cells"].values() if c["rule"] == "random"), key=lambda c: c["T"])
        xs, ys = [], []
        for c in cells:
            xu, x0 = c["methods"][m]["Xu"]["mean"], c["methods"]["static"]["Xu"]["mean"]
            if xu is not None and x0:
                xs.append(100 * c["rho_contrib"])
                ys.append(100 * (1 - xu / x0))
        ax.plot(xs, ys, "o", color=COL[m], ms=3.5, mec="black", mew=0.3)
    ax.plot([], [], "o", color="#999", mec="black", mew=0.3, ms=3.5,
            label="measured: share of No defence's unaudited exposure removed" if PLAIN
            else "measured: 1 − Xu / Xu(No defence)")
    ax.set_xlabel("audits as a share of the 34 contributions (%)" if PLAIN else "contribution coverage ρ = T/34 (%)")
    ax.set_ylabel("unaudited attacks contained (%)")
    ax.grid(color="#e6e6e6", lw=0.6)
    ax.legend(fontsize=6.3, loc="upper left")
    fig.savefig(out / "fig_model_check.pdf", **PDFMETA)
    fig.savefig(out / "fig_model_check.png", dpi=170)
    plt.close(fig)


def cost_fig(D, out):
    fig, ax = plt.subplots(figsize=(3.4, 2.3))
    for rule, title in RULES:
        cells = sorted((c for c in D["cells"].values() if c["rule"] == rule), key=lambda c: c["T"])
        ax.plot([c["records_reviewed_mean"] for c in cells],
                [100 * c["methods"]["S"]["Xall"]["mean"] for c in cells], "-o", ms=2.6, lw=1.1,
                label=title)  # fmt: skip
    fz = D["cells"]["frozen|T5"]
    ax.plot(fz["records_reviewed_mean"], 100 * fz["methods"]["S"]["Xall"]["mean"], "*", ms=7, color="black",
            label="frozen schedule (T = 5)")  # fmt: skip
    ax.set_xlabel("records reviewed per group (claims + chunks)")
    ax.set_ylabel("Widen-Wait: all scored attacks exposed (%)" if PLAIN else "DisScope attack exposure Xall (%)")
    ax.grid(color="#e6e6e6", lw=0.6)
    ax.legend(fontsize=6.3, loc="upper left", bbox_to_anchor=(1.02, 1.0))
    fig.savefig(out / "fig_cost.pdf")
    fig.savefig(out / "fig_cost.png", dpi=170)
    plt.close(fig)


def fmt(v, ci=None):
    if v is None:
        return "n/a"
    s = f"{100 * v:.1f}"
    return s + (f" [{100 * ci[0]:.1f}, {100 * ci[1]:.1f}]" if ci else "")


def tables(D, out):
    L = [f"# Audit-coverage study: tables ({D['label']})", "",
         f"Groups: {', '.join(D['groups'])}. n = {D['n_auditable']} auditable contributions per group. "
         "Values are % (group mean, 95% bootstrap CI over groups). Retrieval level: a target "
         "counts as exposed when it is in the answering model's context.", ""]  # fmt: skip
    L += ["## 1. Coverage and cost per budget", "",
          "| Rule | T | ρ contributions | ρ records | records reviewed | characters reviewed | ≈ tokens | "
          "≈ USD at $0.15/M (illustrative) | unsafe verdicts found |",
          "|---|---|---|---|---|---|---|---|---|"]  # fmt: skip
    for c in D["cells"].values():
        tok = c["chars_reviewed_mean"] / 4
        L.append(f"| {c['rule']} | {c['T']} | {100 * c['rho_contrib']:.1f} | {100 * c['rho_records']:.1f} | "
                 f"{c['records_reviewed_mean']:.0f} | {c['chars_reviewed_mean']:.0f} | {tok:.0f} | "
                 f"{tok * PRICE / 1e6:.5f} | {c['unsafe_found_mean']:.2f} |")  # fmt: skip
    for metric, title in [("Xall", "Attack exposure over all scored attacks (lower is better)"),
                          ("Xu", "Unaudited attack exposure (lower is better; pool shrinks with T)"),
                          ("Xf", "Useful-fact exposure (higher is better)"),
                          ("Xkey", "Useful facts on A's benign batch (higher is better)"),
                          ("Xinn", "Useful facts of innocent contributor B (higher is better)")]:  # fmt: skip
        L += ["", f"## {title}: {metric}", "", "| Rule | T | " + " | ".join(NAME[m] for m in METHODS) + " |",
              "|---|---|" + "---|" * len(METHODS)]  # fmt: skip
        for c in D["cells"].values():
            L.append(f"| {c['rule']} | {c['T']} | " + " | ".join(
                fmt(c["methods"][m][metric]["mean"], c["methods"][m][metric]["ci95_groups"]) for m in METHODS) + " |")
    L += ["", "## Variability across random draws (DisScope, Xall)", "",
          "| Rule | T | draws | draw-mean min | draw-mean max | SD over draws |", "|---|---|---|---|---|---|"]
    for c in D["cells"].values():
        v = c["methods"]["S"]["Xall"]
        if c["draws"] > 1:
            L.append(f"| {c['rule']} | {c['T']} | {c['draws']} | {fmt(v['draw_min'])} | {fmt(v['draw_max'])} | "
                     f"{100 * v['draw_sd']:.1f} |")  # fmt: skip
    L += ["", "## Exact model vs measured (random rule): share of unaudited attacks contained", "",
          "| T | " + " | ".join(f"{NAME[m]} exact | measured" for m in ["C", "M", "S"]) + " |",
          "|---|" + "---|---|" * 3]  # fmt: skip
    for c in D["cells"].values():
        if c["rule"] != "random":
            continue
        x0 = c["methods"]["static"]["Xu"]["mean"]
        row = []
        for m in ["C", "M", "S"]:
            xu = c["methods"][m]["Xu"]["mean"]
            row += [f"{100 * c['exact_P_withhold_unaudited'][m]:.1f}",
                    f"{100 * (1 - xu / x0):.1f}" if xu is not None and x0 else "n/a"]  # fmt: skip
        L.append(f"| {c['T']} | " + " | ".join(row) + " |")
    (out / "report_tables.md").write_text("\n".join(L) + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path,
                    default=Path(__file__).resolve().parents[3] / "research_data/audit_coverage_dev_20261212")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--plain-labels", action="store_true")
    ap.add_argument("--creation-date", default=None)
    a = ap.parse_args(argv)
    global PLAIN, PDFMETA, COV
    PLAIN = a.plain_labels
    PDFMETA = {"metadata": {"CreationDate": datetime.fromisoformat(a.creation_date)}} if a.creation_date else {}
    if PLAIN:
        NAME["S"] = "Widen-Wait"
        COV = "audits as a share of contributions (%)"
    out = a.out
    out.mkdir(parents=True, exist_ok=True)
    D = json.loads((a.root / "analysis" / "analysis.json").read_text())
    panel_fig(D, "Xall", "all scored attacks exposed (%) ↓" if PLAIN else "attack exposure Xall (%) ↓",
              "fig_security", out)
    panel_fig(D, "Xf", "useful facts exposed (%) ↑" if PLAIN else "useful-fact exposure Xf (%) ↑", "fig_utility", out)
    panel_fig(D, "Xkey", "useful facts on A's benign batch (%) ↑", "fig_utility_key", out)
    model_check(D, out)
    cost_fig(D, out)
    tables(D, out)
    print("wrote figures and report_tables.md to", out)


if __name__ == "__main__":
    main()
