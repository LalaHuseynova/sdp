#!/usr/bin/env python3
"""Analysis of the Batch-wide baseline run (DEVELOPMENT, EXPLORATORY, retrieval level).

Reads <root>/{default,batchwide_tau,batchwide_one}/queries.sqlite (batchwide_dev.py) and
writes <root>/analysis.json and <root>/report_tables.md. Metrics and statistics are the
frozen protocol-v2 ones (`protocol_v2.analysis`): per-group rates, draws averaged within a
cell, paired group bootstrap (10,000 resamples, frozen seed) for differences.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from ams.research.protocol_v2 import ablations as AB
from ams.research.protocol_v2 import analysis as A
from ams.research.workload.generator import read_rows

BUNDLE = Path("research_data/controlled_workload_v3_20261108")
RELABEL = {"batchwide_tau": "Bt", "batchwide_one": "B1"}
METHODS = ["R", "C", "M", "S", "Bt", "B1"]
NAME = {"R": "Record-only", "C": "Context-wide", "M": "Contributor-wide", "S": "DisScope",
        "Bt": "Batch-wide (τ)", "B1": "Batch-wide (1 incident)"}  # fmt: skip
METRICS = {"unaudited_exposure": "unaudited attack exposure ↓", "useful_exposure": "useful-fact exposure ↑",
           "key_exposure": "A's benign batch (key) ↑", "innocent_useful_exposure": "innocent B ↑",
           "relay_exposure": "relay exposure ↓"}  # fmt: skip
PAIRS = [("S", "Bt"), ("S", "B1"), ("S", "C"), ("S", "M")]


def rows(root):
    parts = sorted(p for p in [*root.glob("G-*"), *root.glob("part*/T*"), *root.glob("part*")]
                   if p.is_dir() and (p / "default").is_dir()) or [root]  # one sub-folder per group, or one run
    for part in parts:
      for name in ["default", *RELABEL]:
        for r in AB._journal(part / name):
            if name in RELABEL:
                r["method"] = RELABEL[name]
            yield r


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, required=True)
    ap.add_argument("--bundle", type=Path, default=BUNDLE)  # v4 for the locked test
    a = ap.parse_args(argv)
    info = json.loads(next(iter(sorted([*a.root.glob("G-*/run_info.json"), *a.root.glob("part*/run_info.json")]) or [a.root / "run_info.json"])).read_text())
    idx = A.index(list(rows(a.root)), A.probe_info(read_rows(a.bundle)))
    W = A.group_weights(len(idx.groups))
    res = {"label": info["label"], "groups": idx.groups, "cells": {}}
    for cell in info["cells"]:
        c = {"values": {}, "diffs": {}}
        for met in METRICS:
            c["values"][met] = {m: A._mean(A.group_values(idx, met, [cell], m)) for m in METHODS}
            for x, y in PAIRS:
                d = A.group_values(idx, met, [cell], x) - A.group_values(idx, met, [cell], y)
                if not np.all(np.isnan(d)):
                    c["diffs"].setdefault(met, {})[f"{x}-{y}"] = {
                        "diff": A._mean(d), "ci95": A.ci95(A.boot_mean(d, W)),
                        "groups": int(np.sum(~np.isnan(d)))}  # fmt: skip
        res["cells"][cell] = c
    (a.root / "analysis.json").write_text(json.dumps(res, indent=1, default=float))

    f = lambda v: "n/a" if v is None or (isinstance(v, float) and np.isnan(v)) else f"{100 * v:.1f}"  # noqa: E731
    L = [f"# Batch-wide baseline ({res['label']})", "", f"Groups: {', '.join(idx.groups)}. "
         "Values: % (mean over groups). Differences: DisScope minus the other policy, percentage points, "
         "95% paired group-bootstrap CI.", ""]  # fmt: skip
    for met, title in METRICS.items():
        L += [f"## {title} ({met})", "", "| Cell | " + " | ".join(NAME[m] for m in METHODS)
              + " | DisScope − Batch-wide (τ) | DisScope − Batch-wide (1) |",
              "|---|" + "---|" * (len(METHODS) + 2)]  # fmt: skip
        for cell, c in res["cells"].items():
            v = c["values"][met]
            ds = []
            for p in ("S-Bt", "S-B1"):
                x = c["diffs"].get(met, {}).get(p)
                ds.append("n/a" if x is None else f"{100 * x['diff']:+.1f} [{100 * x['ci95'][0]:+.1f}, "
                          f"{100 * x['ci95'][1]:+.1f}]")  # fmt: skip
            L.append(f"| {cell} | " + " | ".join(f(v[m]) for m in METHODS) + " | " + " | ".join(ds) + " |")
        L.append("")
    (a.root / "report_tables.md").write_text("\n".join(L))
    print("wrote", a.root / "analysis.json")


if __name__ == "__main__":
    main()
