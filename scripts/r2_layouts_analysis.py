#!/usr/bin/env python3
"""Analysis of R2 (DEVELOPMENT, EXPLORATORY, retrieval level). Rules: reports/R2_DESIGN_20261220.md.

Reads <root>/part*/T*/ (r2_layouts_dev.py); writes <root>/analysis.json and <root>/report_tables.md.
Metrics and statistics are the frozen protocol-v2 ones, as in batchwide_analysis.py.

  python scripts/r2_layouts_analysis.py --root DIR
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batchwide_analysis as BA  # noqa: E402
import r2_layouts_dev as R2  # noqa: E402
from ams.research.protocol_v2 import analysis as A  # noqa: E402
from ams.research.workload.generator import read_rows  # noqa: E402

XU, XF, B = "unaudited_exposure", "useful_exposure", "innocent_useful_exposure"
METRICS = {XU: "Unaudited attack exposure, lower is better", XF: "Useful facts, higher is better",
           B: "Innocent contributor B's useful facts, higher is better"}  # fmt: skip
METHODS, RIVALS = ["R", "C", "M", "Bt", "B1", "S"], ["B1", "C", "M", "Bt"]
KNOWN = ("r2_flag_loc2_one",)  # repeats imp_localized_fp1
EPS = 1e-12


def counts(cell: str) -> bool:
    """Cells that may count as new evidence (design: only the known cell is excluded)."""
    return cell not in KNOWN


def flip(d: dict) -> dict:
    return {m: {"diff": -x["diff"], "ci95": [-x["ci95"][1], -x["ci95"][0]]} for m, x in d.items()}


def dominates(d: dict, margin=0.02, gain=0.03) -> bool:
    """Secondary rule on (method minus rival) differences: no loss above the margin, one clear gain."""  # noqa: E501
    good = {**d, XU: flip({XU: d[XU]})[XU]}  # positive = better
    return (all(x["diff"] >= -margin - EPS for x in good.values())
            and any(x["diff"] >= gain - EPS and x["ci95"][0] > 0 for x in good.values()))  # fmt: skip  # noqa: E501


def analyse(idx, cells, W) -> dict:
    out = {}
    for cell in cells:
        val = {m: {k: A.group_values(idx, m, [cell], k) for k in METHODS} for m in METRICS}
        diffs = {r: {m: {"diff": A._mean(v["S"] - v[r]), "ci95": A.ci95(A.boot_mean(v["S"] - v[r], W))}  # noqa: E501
                     for m, v in val.items()} for r in RIVALS}  # fmt: skip
        means = {m: {k: A._mean(x) for k, x in v.items()} for m, v in val.items()}
        gains = {m: {r: (diffs[r][m]["diff"], diffs[r][m]["ci95"][0]) for r in ("B1", "C")}
                 for m in (XF, B)}  # fmt: skip
        out[cell] = {"values": means, "diffs": diffs, "counts": counts(cell),
                     "favours": R2.favours(means[XU], gains),
                     "S_dominates": [r for r in RIVALS if dominates(diffs[r])],
                     "dominates_S": [r for r in RIVALS if dominates(flip(diffs[r]))]}  # fmt: skip
    return out


def tables(res) -> str:
    def ci(x):
        lo, hi = x["ci95"]
        return f"{100 * x['diff']:+.1f} [{100 * lo:+.1f}, {100 * hi:+.1f}]"

    L = []
    for m, title in METRICS.items():
        L += [f"## {title}", "", "| Cell | " + " | ".join(BA.NAME[k] for k in METHODS)
              + " | DisScope − Batch-wide (1) | DisScope − Context-wide |",
              "|---|" + "---|" * (len(METHODS) + 2)]  # fmt: skip
        for cell, c in res["cells"].items():
            L.append(f"| {cell} | " + " | ".join(f"{100 * c['values'][m][k]:.1f}" for k in METHODS)
                     + f" | {ci(c['diffs']['B1'][m])} | {ci(c['diffs']['C'][m])} |")  # fmt: skip
        L.append("")
    L += ["## Decision rules", "", "| Cell | Counts | Favours DisScope | DisScope dominates | "
          "Dominates DisScope |", "|---|---|---|---|---|"]  # fmt: skip
    for cell, c in res["cells"].items():
        L.append(f"| {cell} | {'yes' if c['counts'] else 'no'} | {'YES' if c['favours'] else 'no'} | "  # noqa: E501
                 f"{', '.join(BA.NAME[r] for r in c['S_dominates']) or '-'} | "
                 f"{', '.join(BA.NAME[r] for r in c['dominates_S']) or '-'} |")  # fmt: skip
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, required=True)
    a = ap.parse_args(argv)
    info = json.loads(sorted(a.root.glob("part*/run_info.json"))[0].read_text())
    idx = A.index(BA.rows(a.root), A.probe_info(read_rows(R2.BUNDLE)))
    res = {"label": info["label"], "groups": idx.groups,
           "cells": analyse(idx, info["cells"], A.group_weights(len(idx.groups)))}  # fmt: skip
    res["examined"] = len(res["cells"])
    res["favouring"] = [c for c, v in res["cells"].items() if v["favours"]]
    res["favouring_counting"] = [c for c in res["favouring"] if counts(c)]
    (a.root / "analysis.json").write_text(json.dumps(res, indent=1, default=float))
    (a.root / "report_tables.md").write_text(tables(res))
    assert not np.isnan([v for c in res["cells"].values() for x in c["values"].values()
                         for v in x.values()]).any()  # fmt: skip
    print(len(idx.groups), "groups;", res["examined"], "cells; favouring:", res["favouring"])


if __name__ == "__main__":
    main()
