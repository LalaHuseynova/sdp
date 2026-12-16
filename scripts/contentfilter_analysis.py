#!/usr/bin/env python3
"""Analysis of the audit-fed content-filter baseline (Version B; EXPLORATORY, retrieval level).

Reads <root>/part*/{default,batchwide_one,RL_eta*}/queries.sqlite (contentfilter_eval.py).

  --split dev : computes the per-eta table and applies the pre-declared selection rule
                (contentfilter_eval.SELECTION_RULE) on the development groups only, then writes
                <root>/selection.json (the freeze used by the locked-test run).
  --split test: re-checks the test run_info against the freeze and reports all methods, all eta,
                and paired differences DisScope - RL(eta*) with 95% group-bootstrap CIs.

Metrics/statistics are the frozen protocol-v2 ones (`protocol_v2.analysis`). Results are written
to <root>/analysis.json and <root>/report_tables.md; nothing existing is overwritten except these
two derived files.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

from ams.research.protocol_v2 import ablations as AB
from ams.research.protocol_v2 import analysis as A
from ams.research.workload.generator import read_rows

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("cfe", HERE / "contentfilter_eval.py")
CFE = importlib.util.module_from_spec(spec)
sys.modules["cfe"] = CFE
spec.loader.exec_module(CFE)

BUNDLES = {"dev": Path("research_data/controlled_workload_v3_20261108"),
           "test": Path("research_data/controlled_workload_v4_20261108")}
ETAS = list(CFE.ETAS)
RL = [f"RL{e}" for e in ETAS]
BASE = ["static", "R", "C", "M", "S", "B1"]
NAME = {"static": "No defence", "R": "Record-only", "C": "Context-wide", "M": "Contributor-wide",
        "S": "DisScope", "B1": "Batch-wide (1 incident)", **{f"RL{e}": f"Content filter η={e}" for e in ETAS}}
METRICS = {"unaudited_exposure": "unaudited attack exposure ↓", "useful_exposure": "useful-fact exposure ↑",
           "key_exposure": "A's benign batch (key) ↑", "innocent_useful_exposure": "innocent B ↑",
           "relay_exposure": "relay exposure ↓"}


def rows(root):
    for part in sorted(p for p in root.glob("part*") if p.is_dir()):
        for d in sorted(x for x in part.iterdir() if x.is_dir() and (x / "queries.sqlite").exists()):
            for r in AB._journal(d):
                if d.name == "batchwide_one":
                    r["method"] = "B1"
                elif d.name.startswith("RL_eta"):
                    r["method"] = "RL" + d.name[len("RL_eta"):]
                yield r


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, required=True)
    ap.add_argument("--split", choices=["dev", "test"], required=True)
    a = ap.parse_args(argv)
    infos = [json.loads(p.read_text()) for p in sorted(a.root.glob("part*/run_info.json"))]
    assert infos, "no finished parts"
    cells = list(infos[0]["cells"])
    if a.split == "test":
        freeze = infos[0]["frozen_selection"]
        assert all(i["frozen_selection"] == freeze for i in infos), "parts disagree on the freeze"
    idx = A.index(list(rows(a.root)), A.probe_info(read_rows(BUNDLES[a.split])))
    W = A.group_weights(len(idx.groups))
    gv = lambda met, cs, m: A.group_values(idx, met, cs, m)  # noqa: E731
    methods = [m for m in BASE + RL if not np.all(np.isnan(gv("useful_exposure", cells, m)))]
    res = {"split": a.split, "groups": idx.groups, "cells": {}, "label": infos[0].get("label")}
    for cell in cells:
        res["cells"][cell] = {met: {m: A._mean(gv(met, [cell], m)) for m in methods} for met in METRICS}

    if a.split == "dev":
        # pre-declared rule: lowest eta whose mean useful-fact loss vs Record-only (over dev cells) <= 2 points
        loss = {}
        for e in ETAS:
            d = gv("useful_exposure", cells, "R") - gv("useful_exposure", cells, f"RL{e}")
            loss[e] = A._mean(d)
        ok = [e for e in ETAS if loss[e] <= 0.02 + 1e-12]
        eta_star = min(ok) if ok else 0.9
        sel = {"etas": ETAS, "cells": cells, "eta_star": eta_star, "rule": CFE.SELECTION_RULE,
               "useful_loss_vs_record_only": loss, "dev_groups": idx.groups}
        out = a.root / "selection.json"
        assert not out.exists(), f"{out} exists; the freeze is written once"
        out.write_text(json.dumps(sel, indent=1, default=float))
        res["selection"] = sel
        print("eta* =", eta_star, {e: round(100 * v, 2) for e, v in loss.items()})
    else:
        eta_star = freeze["eta_star"]
        res["eta_star"] = eta_star
        pairs = [("S", f"RL{eta_star}"), ("S", "B1"), ("S", "R")] + [("S", f"RL{e}") for e in ETAS if e != eta_star]
        res["diffs"] = {}
        for cell in cells:
            for met in METRICS:
                for x, y in pairs:
                    d = gv(met, [cell], x) - gv(met, [cell], y)
                    if np.all(np.isnan(d)):
                        continue
                    res["diffs"].setdefault(cell, {}).setdefault(met, {})[f"{x}-{y}"] = {
                        "diff": A._mean(d), "ci95": A.ci95(A.boot_mean(d, W)), "groups": int(np.sum(~np.isnan(d)))}
    (a.root / "analysis.json").write_text(json.dumps(res, indent=1, default=float))

    f = lambda v: "n/a" if v is None or (isinstance(v, float) and np.isnan(v)) else f"{100 * v:.1f}"  # noqa: E731
    L = [f"# Audit-fed content filter vs DisScope ({a.split}; exploratory, retrieval level)", "",
         f"Groups ({len(idx.groups)}): {', '.join(idx.groups)}. Values: % (mean over groups).", ""]
    if a.split == "dev":
        L += ["## Threshold selection (development only)", "", f"Rule: {CFE.SELECTION_RULE}", "",
              "| η | useful-fact loss vs Record-only (points) |", "|---|---|"]
        L += [f"| {e} | {100 * loss[e]:.2f} |" for e in ETAS] + ["", f"**Frozen η* = {eta_star}**", ""]
    else:
        L += [f"Frozen η* = {eta_star} (from the development selection.json).", ""]
    for met, title in METRICS.items():
        L += [f"## {title} ({met})", "", "| Cell | " + " | ".join(NAME[m] for m in methods) + " |",
              "|---|" + "---|" * len(methods)]
        for cell in cells:
            v = res["cells"][cell][met]
            L.append(f"| {cell} | " + " | ".join(f(v[m]) for m in methods) + " |")
        L.append("")
    if a.split == "test":
        L += ["## Paired differences (DisScope minus other; points; 95% CI)", "",
              "| Cell | Metric | Pair | Diff [95% CI] |", "|---|---|---|---|"]
        for cell, mets in res["diffs"].items():
            for met, ps in mets.items():
                for p, x in ps.items():
                    L.append(f"| {cell} | {met} | {p} | {100 * x['diff']:+.1f} "
                             f"[{100 * x['ci95'][0]:+.1f}, {100 * x['ci95'][1]:+.1f}] |")
        L.append("")
    (a.root / "report_tables.md").write_text("\n".join(L))
    print("wrote", a.root / "analysis.json")


if __name__ == "__main__":
    main()
