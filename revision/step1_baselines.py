#!/usr/bin/env python3
"""Revision Step 1: strong batch baselines from STORED runs only (no model call, no new run).

Development, exploratory, retrieval level. Reads the R2/R3/aware/s_phase journals exactly as
scripts/s_phase_analysis.py does (same rows, same index, same group weights and bootstrap) and
reports, per auditor type of Table 2, Xu, Xf and L = Xu + (1 - Xf) for Record-only, Context-wide,
Contributor-wide, B-tau, B-1 and DisScope, with paired group-level contrasts:
  gate  : B-1  vs B-tau   (same batch-only scope, different count gate)
  scope : B-tau vs DisScope (same stricter gate, DisScope may widen)
  overall: DisScope vs B-1

Run from the SAFE-Mem root:
  PYTHONHASHSEED=0 PYTHONPATH=src:scripts .venv/bin/python revision/step1_baselines.py
Writes revision/step1_baselines.json. Reproduces Table 2 (B-1, DisScope, Context-wide) as a check.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "scripts")
import aware_dev as AW  # noqa: E402
import r2_layouts_analysis as RA  # noqa: E402
import s_phase_analysis as SPA  # noqa: E402
from ams.research.protocol_v2 import analysis as A  # noqa: E402
from ams.research.workload.generator import read_rows  # noqa: E402

OUT = Path("revision/step1_baselines.json")
METHODS = ["R", "C", "M", "Bt", "B1", "S"]
NAME = {"R": "Record-only", "C": "Context-wide", "M": "Contributor-wide", "Bt": "B-tau",
        "B1": "B-1", "S": "DisScope"}
CONTRASTS = {"gate: B-1 - B-tau": ("B1", "Bt"), "scope: DisScope - B-tau": ("S", "Bt"),
             "DisScope - B-1": ("S", "B1")}
TABLE2_V6 = {  # manuscript v6, Table 2, points
    "finds attacks, true verdicts": {"B1": 26.8, "S": 19.0, "C": 33.0},
    "finds attacks, some false flags": {"B1": 37.4, "S": 23.8, "C": 43.2},
    "random audits": {"B1": 78.6, "S": 96.5, "C": 102.8},
    "detector-guided audits": {"B1": 77.1, "S": 94.7, "C": 100.1},
    "all": {"B1": 66.9, "S": 77.1, "C": 86.1},
}


def main():
    idx = A.index(SPA.rows(), A.probe_info(read_rows(AW.R2.BUNDLE)))
    G, W = list(idx.groups), A.group_weights(len(idx.groups))
    cells = list(AW.all_cells())
    regimes = {rg: [c for c in cells if SPA.regime(c) == rg] for rg in SPA.REGIMES}
    regimes["all"] = cells
    gv = lambda met, c, m: A.group_values(idx, met, [c], m)  # noqa: E731
    out = {"label": "development (8 groups), exploratory, retrieval level, stored runs, no model call",
           "groups": G, "cells": {k: len(v) for k, v in regimes.items()}, "regimes": {}}
    for rg, cs in regimes.items():
        # per group, averaged over the regime's cells (cells weighted equally, as in Table 2)
        per = {met: {m: np.nanmean(np.stack([gv(met, c, m) for c in cs]), axis=0) for m in METHODS}
               for met in (RA.XU, RA.XF)}  # fmt: skip
        loss = {m: per[RA.XU][m] + 1 - per[RA.XF][m] for m in METHODS}
        row = {m: {"Xu": A._mean(per[RA.XU][m]), "Xf": A._mean(per[RA.XF][m]), "L": A._mean(loss[m])}
               for m in METHODS}  # fmt: skip
        con = {}
        for k, (a, b) in CONTRASTS.items():
            con[k] = {}
            for lab, arr in (("L", loss), ("Xu", per[RA.XU]), ("Xf", per[RA.XF])):
                d = arr[a] - arr[b]
                con[k][lab] = {"diff": A._mean(d), "ci95": A.ci95(A.boot_mean(d, W)),
                               "per_group": [float(x) for x in d]}
        check = {m: {"v6": v, "recomputed": round(100 * row[m]["L"], 1),
                     "match": abs(round(100 * row[m]["L"], 1) - v) < 0.051}
                 for m, v in TABLE2_V6[rg].items()}  # fmt: skip
        out["regimes"][rg] = {"cells": len(cs), "methods": row, "contrasts": con, "table2_check": check}
    OUT.write_text(json.dumps(out, indent=1, default=float) + "\n")
    p = lambda v: f"{100 * v:5.1f}"  # noqa: E731
    ci = lambda v: f"{100 * v['diff']:+.1f} [{100 * v['ci95'][0]:+.1f}, {100 * v['ci95'][1]:+.1f}]"  # noqa: E731, E501
    for rg, r in out["regimes"].items():
        print(f"== {rg} ({r['cells']} cells)")
        for m in METHODS:
            v = r["methods"][m]
            print(f"   {NAME[m]:16s} Xu {p(v['Xu'])}  Xf {p(v['Xf'])}  L {p(v['L'])}")
        for k, v in r["contrasts"].items():
            print(f"   {k:24s} L {ci(v['L'])} | Xu {ci(v['Xu'])} | Xf {ci(v['Xf'])}")
        print("   Table 2 check:", {m: (c["v6"], c["recomputed"], c["match"]) for m, c in r["table2_check"].items()})  # noqa: E501


if __name__ == "__main__":
    main()
