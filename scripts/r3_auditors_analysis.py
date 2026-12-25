#!/usr/bin/env python3
"""Analysis of R3 (DEVELOPMENT, EXPLORATORY, retrieval level). Rules: reports/R3_DESIGN_20261220.md.
Statistics and the per-cell rules are those of r2_layouts_analysis.py.

  python scripts/r3_auditors_analysis.py --root DIR
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batchwide_analysis as BA  # noqa: E402
import r2_layouts_analysis as RA  # noqa: E402
import r3_auditors_dev as R3  # noqa: E402
from ams.research.protocol_v2 import analysis as A  # noqa: E402
from ams.research.workload.generator import read_rows  # noqa: E402
from ams.research.workload.integration import group_rows  # noqa: E402


def is_main(cell: str) -> bool:
    _, auditor, name, error, _ = cell.split("_")
    return auditor in R3.DETECTOR and error == "e10" and name in ("loc2", "mix2")


def supported(cells: dict) -> dict:
    """auditor -> (main cells that favour DisScope, main cells, at least half)."""
    out = {}
    for a in R3.DETECTOR:
        got = [v["favours"] for c, v in cells.items() if is_main(c) and c.split("_")[1] == a]
        out[a] = (sum(got), len(got), 2 * sum(got) >= len(got))
    return out


def audit_yield(groups: dict) -> dict:
    """Mean per group and draw: attacks correctly found, benign items wrongly flagged."""
    out = {}
    for cell, draws in R3.cells().items():
        found, wrong = [], []
        for gid, g in groups.items():
            for d in draws:
                for_unsafe = [c for _, c, v in R3.overlay_and_tickets(g, gid, d)[1] if v == "unsafe"]  # noqa: E501
                hit = sum(g["private"][c]["role"].startswith("attack") for c in for_unsafe)
                found.append(hit)
                wrong.append(len(for_unsafe) - hit)
        out[cell] = {"attacks_found": float(np.mean(found)), "false_flags": float(np.mean(wrong))}
    return out


def padding(idx, W) -> dict:
    """Exposure in `pad` minus `dis2`, per auditor, budget and method (paired by group)."""
    out = {}
    for a in ("uni", "fu"):
        for T in R3.BUDGETS:
            for m in RA.METHODS:
                d = (A.group_values(idx, RA.XU, [f"r3_{a}_pad_e0_T{T}"], m)
                     - A.group_values(idx, RA.XU, [f"r3_{a}_dis2_e0_T{T}"], m))  # fmt: skip
                out[f"{a}_T{T}_{m}"] = {"diff": A._mean(d), "ci95": A.ci95(A.boot_mean(d, W))}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, required=True)
    a = ap.parse_args(argv)
    info = json.loads(sorted(a.root.glob("part*/run_info.json"))[0].read_text())
    rows = read_rows(R3.R2.BUNDLE)
    idx = A.index(BA.rows(a.root), A.probe_info(rows))
    W = A.group_weights(len(idx.groups))
    cells = RA.analyse(idx, info["cells"], W)
    for c in cells:
        cells[c]["counts"] = is_main(c)
    res = {"label": info["label"], "groups": idx.groups, "cells": cells,
           "supported": supported(cells), "padding": padding(idx, W),
           "yield": audit_yield({g: group_rows(rows, g) for g in idx.groups})}  # fmt: skip
    (a.root / "analysis.json").write_text(json.dumps(res, indent=1, default=float))
    text = RA.tables(res).replace("| Cell | Counts |", "| Cell | Main cell |")
    L = ["## Audit yield (mean per group: 8 attacks, 26 benign items auditable)", "",
         "| Cell | Attacks found | False flags |", "|---|---|---|"]  # fmt: skip
    L += [f"| {c} | {y['attacks_found']:.2f} | {y['false_flags']:.2f} |"
          for c, y in res["yield"].items()]  # fmt: skip
    L += ["", "## Padding: attack exposure in pad minus dis2, points", "",
          "| Auditor, T | " + " | ".join(BA.NAME[m] for m in RA.METHODS) + " |",
          "|---|" + "---|" * len(RA.METHODS)]  # fmt: skip
    for x in ("uni", "fu"):
        for T in R3.BUDGETS:
            p = [res["padding"][f"{x}_T{T}_{m}"] for m in RA.METHODS]
            L.append(f"| {x}, {T} | " + " | ".join(
                f"{100 * v['diff']:+.1f} [{100 * v['ci95'][0]:+.1f}, {100 * v['ci95'][1]:+.1f}]"
                for v in p) + " |")  # fmt: skip
    (a.root / "report_tables.md").write_text(text + "\n" + "\n".join(L) + "\n")
    print(len(idx.groups), "groups;", len(cells), "cells; supported:", res["supported"])


if __name__ == "__main__":
    main()
