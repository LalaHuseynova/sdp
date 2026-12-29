#!/usr/bin/env python3
"""Study B of PROTOCOL_PHASE4.md: the audit-fed content filter against all four policies (free).

Stored rows only, 24 locked-test groups: contentfilter_test (static, R, C, M, S, B1, RL*),
batchwide_test (Bt; its S and B1 only for check B2) and Phase 2's Widen-Eager rows (B1c).
Run from the SAFE-Mem root: PYTHONHASHSEED=0 PYTHONPATH=src:scripts:. .venv/bin/python
revision/phase4/matched_cf.py  -> revision/phase4/results/matched_cf.{json,md}
"""

from __future__ import annotations

import json
import sys
import warnings
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "scripts")]
import freeze as FZ  # noqa: E402

import batchwide_analysis as BA  # noqa: E402
import contentfilter_analysis as CFA  # noqa: E402
from ams.research.dynamic.models import check  # noqa: E402
from ams.research.protocol_v2 import ablations as AB  # noqa: E402
from ams.research.protocol_v2 import analysis as A  # noqa: E402
from ams.research.workload.generator import read_rows  # noqa: E402

CF_ROOT = Path("research_data/contentfilter_test_20261213")
BW_ROOT = Path("research_data/batchwide_test_20261213")
WE_GLOB = "revision/factorial/runs/locked/part*/B1c"
BUNDLE = Path("research_data/controlled_workload_v4_20261108")
OUT = Path("revision/phase4/results")
CELLS = ["localized", "distributed", "uninformative", "imp_localized_fp1", "imp_distributed_fp1"]
METRICS = list(CFA.METRICS)  # unaudited, useful, key, innocent, relay exposure
CF = "RL0.7"  # eta* frozen on development groups (contentfilter_dev_20261213/selection.json)
POLICIES = {
    "R": "Record-only",
    CF: "Content filter (eta*=0.7)",
    "B1": "Batch-Eager (Batch-First)",
    "Bt": "Batch-Wait (B-tau)",
    "B1c": "Widen-Eager",
    "S": "Widen-Wait (DisScope)",
    "C": "Context-wide",
    "M": "Contributor-wide",
}
FOUR = ("B1", "Bt", "B1c", "S")


def _pct(x):
    return "n/a" if x is None else f"{100 * x:.1f}"


def rows():
    yield from CFA.rows(CF_ROOT)
    for r in BA.rows(BW_ROOT):
        if r["method"] in ("Bt", "B1", "S"):
            r["method"] = {"Bt": "Bt", "B1": "B1@bw", "S": "S@bw"}[r["method"]]
            yield r
    for d in sorted(Path(".").glob(WE_GLOB)):
        for r in AB._journal(d):
            r["method"] = "B1c"
            yield r


def main():
    manifest = FZ.verify()
    idx = A.index(list(rows()), A.probe_info(read_rows(BUNDLE)))
    check(len(idx.groups) == 24, "expected the 24 locked-test groups")
    W = A.group_weights(len(idx.groups))

    def gv(met, cell, m):
        return A.group_values(idx, met, [cell], m)

    # B2: the two runs agree on the policies they share
    agree = {}
    for cell in CELLS:
        for met in METRICS:
            for a, b in (("S", "S@bw"), ("B1", "B1@bw")):
                x, y = gv(met, cell, a), gv(met, cell, b)
                agree[f"{cell}|{met}|{a}"] = bool(
                    np.array_equal(np.isnan(x), np.isnan(y))
                    and np.allclose(x[~np.isnan(x)], y[~np.isnan(y)])
                )
    check(all(agree.values()), f"runs disagree: {[k for k, v in agree.items() if not v][:5]}")

    res = {
        "freeze_manifest_sha256": manifest,
        "label": "exploratory, 24 locked groups reused, retrieval level",
        "groups": idx.groups,
        "check_B2_shared_policies_identical": True,
        "cells": {},
        "diffs": {},
    }
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        for cell in CELLS:
            v = {met: {m: A._mean(gv(met, cell, m)) for m in POLICIES} for met in METRICS}
            v["L"] = {
                m: None
                if v["unaudited_exposure"][m] is None or v["useful_exposure"][m] is None
                else v["unaudited_exposure"][m] + 1 - v["useful_exposure"][m]
                for m in POLICIES
            }
            res["cells"][cell] = v
            for met in METRICS:
                for p in FOUR:
                    d = gv(met, cell, CF) - gv(met, cell, p)
                    if np.all(np.isnan(d)):
                        continue
                    res["diffs"].setdefault(cell, {}).setdefault(met, {})[f"CF - {p}"] = {
                        "diff": A._mean(d),
                        "ci95": [float(x) for x in A.ci95(A.boot_mean(d, W))],
                        "groups": int(np.sum(~np.isnan(d))),
                    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "matched_cf.json").write_text(json.dumps(res, indent=1, default=float))

    c = res["cells"]
    L = [
        "# Matched content baseline across the 2x2",
        "",
        "Exploratory, 24 locked groups reused, retrieval level.",
        "",
        f"Freeze: {manifest}. Check B2 (shared policies identical across runs): passed.",
        "",
        "| Policy | Xu loc | Xu dist | Xu uninf | Relay loc | Xf dist | B loc+1 flag"
        " | L loc | L dist |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    columns = [
        ("localized", "unaudited_exposure"),
        ("distributed", "unaudited_exposure"),
        ("uninformative", "unaudited_exposure"),
        ("localized", "relay_exposure"),
        ("distributed", "useful_exposure"),
        ("imp_localized_fp1", "innocent_useful_exposure"),
        ("localized", "L"),
        ("distributed", "L"),
    ]
    for m, name in POLICIES.items():
        L.append(f"| {name} | " + " | ".join(_pct(c[cell][met][m]) for cell, met in columns) + " |")
    L += [
        "",
        "## CF minus each policy (points, 95% CI)",
        "",
        "| Cell | Metric | Pair | Diff [95% CI] |",
        "|---|---|---|---|",
    ]
    for cell, mets in res["diffs"].items():
        for met, ps in mets.items():
            for p, x in ps.items():
                L.append(
                    f"| {cell} | {met} | {p} | {100 * x['diff']:+.1f} "
                    f"[{100 * x['ci95'][0]:+.1f}, {100 * x['ci95'][1]:+.1f}] |"
                )
    (OUT / "matched_cf.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[:14]))


if __name__ == "__main__":
    main()
