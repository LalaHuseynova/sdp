#!/usr/bin/env python3
"""Analysis of the auditor-aware rule (DEVELOPMENT, EXPLORATORY). Criterion: reports/AWARE_DESIGN_20261221.md.

Rivals' rows: the R2 and R3 runs; the rule's rows: research_data/aware_dev_20261221 (method A1: w = 1, A13: w = 1/3).

  python scripts/aware_analysis.py
"""  # noqa: E501

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aware_dev as AW  # noqa: E402
import batchwide_analysis as BA  # noqa: E402
import r2_layouts_analysis as RA  # noqa: E402
from ams.research.protocol_v2 import ablations as AB  # noqa: E402
from ams.research.protocol_v2 import analysis as A  # noqa: E402
from ams.research.workload.generator import read_rows  # noqa: E402

ROOTS = [Path("research_data/r2_layouts_dev_20261220"), Path("research_data/r3_auditors_dev_20261220")]  # noqa: E501
AWARE = Path("research_data/aware_dev_20261221")
METHODS, RIVALS = ["R", "C", "M", "Bt", "B1", "S", "A1", "A13"], ["B1", "S", "C"]
NAME = {**BA.NAME, "A1": "Auditor-aware (w=1)", "A13": "Auditor-aware (w=1/3)"}


def rows():
    for root in ROOTS:
        yield from BA.rows(root)
    for job in sorted(AWARE.glob("part*/T*/*__*")):
        for r in AB._journal(job):
            r["method"] = job.name.split("__")[0]
            yield r


def loss(idx, cell, m, w=1.0):
    """Per group: w Xu + (1 - Xf)."""
    return (w * A.group_values(idx, RA.XU, [cell], m) + 1 - A.group_values(idx, RA.XF, [cell], m))


def mean_loss_contrasts(per_method: dict, W) -> dict:
    """per_method: method -> per-group loss averaged over cells."""
    out = {}
    for r in RIVALS:
        d = per_method["A1"] - per_method[r]
        out[r] = {"diff": A._mean(d), "ci95": A.ci95(A.boot_mean(d, W))}
    return out


def passes(contrasts) -> bool:
    return all(v["diff"] < -1e-12 and v["ci95"][1] < -1e-12 for v in contrasts.values())  # noqa: E501 (ties fail)


def main():
    idx = A.index(rows(), A.probe_info(read_rows(AW.R2.BUNDLE)))
    W = A.group_weights(len(idx.groups))
    cells = AW.all_cells()
    est = [json.loads(p.read_text())["estimates"] for p in sorted(AWARE.glob("part*/run_info.json"))]  # noqa: E501
    L = {c: {m: A._mean(loss(idx, c, m)) for m in METHODS} for c in cells}
    L13 = {c: {m: A._mean(loss(idx, c, m, 1 / 3)) for m in METHODS} for c in cells}
    per = {m: np.nanmean(np.stack([loss(idx, c, m) for c in cells]), axis=0) for m in METHODS}
    first = AW.criterion_no_cell_worse(L)
    second = mean_loss_contrasts(per, W)
    rules = {}
    for c in cells:
        val = {met: {m: A.group_values(idx, met, [c], m) for m in METHODS} for met in RA.METRICS}
        rules[c] = {}
        for a in ("A1", "A13"):
            diffs = {r: {met: {"diff": A._mean(v[a] - v[r]), "ci95": A.ci95(A.boot_mean(v[a] - v[r], W))}  # noqa: E501
                         for met, v in val.items()} for r in ("B1", "C", "S")}  # fmt: skip
            xu = {"S": A._mean(val[RA.XU][a]), "B1": A._mean(val[RA.XU]["B1"]), "C": A._mean(val[RA.XU]["C"])}  # noqa: E501
            gains = {met: {r: (diffs[r][met]["diff"], diffs[r][met]["ci95"][0]) for r in ("B1", "C")}  # noqa: E501
                     for met in (RA.XF, RA.B)}  # fmt: skip
            rules[c][a] = {"favours": AW.R2.favours(xu, gains),
                           "dominates": [r for r in diffs if RA.dominates(diffs[r])],
                           "dominated_by": [r for r in diffs if RA.dominates(RA.flip(diffs[r]))]}  # fmt: skip  # noqa: E501
    res = {"groups": idx.groups, "loss_w1": L, "loss_w13": L13, "criterion_1": first,
           "criterion_2": second, "useful_replacement": first[2] and passes(second),
           "mean_loss": {m: A._mean(v) for m, v in per.items()}, "rules": rules,
           "estimates_by_left_out_group": est}  # fmt: skip
    (AWARE / "analysis.json").write_text(json.dumps(res, indent=1, default=float))
    f = lambda v: f"{100 * v:.1f}"  # noqa: E731
    T = ["# Auditor-aware rule: loss L = w Xu + (1 - Xf), points (lower is better)", "",
         f"Criterion 1 (within 2 points of the best of B-1, DisScope, Context-wide): {first[0]} of {first[1]} cells, "  # noqa: E501
         f"{'pass' if first[2] else 'fail'} (90% needed).",
         "Criterion 2 (mean loss over all cells, A1 minus rival): " + "; ".join(
             f"{NAME[r]} {100 * v['diff']:+.1f} [{100 * v['ci95'][0]:+.1f}, {100 * v['ci95'][1]:+.1f}]"  # noqa: E501
             for r, v in second.items()) + f": {'pass' if passes(second) else 'fail'}.",
         f"Useful replacement: {'YES' if res['useful_replacement'] else 'NO'}.", "",
         "| Cell | " + " | ".join(NAME[m] for m in METHODS) + " | A1 favours | A1 dominated by | A13 favours |",  # noqa: E501
         "|---|" + "---|" * (len(METHODS) + 3)]  # fmt: skip
    for c in cells:
        T.append(f"| {c} | " + " | ".join(f(L[c][m]) for m in METHODS) + f" | {'YES' if rules[c]['A1']['favours'] else '-'}"  # noqa: E501
                 f" | {', '.join(rules[c]['A1']['dominated_by']) or '-'} | {'YES' if rules[c]['A13']['favours'] else '-'} |")  # noqa: E501
    (AWARE / "report_tables.md").write_text("\n".join(T) + "\n")
    print("\n".join(T[:5]))


if __name__ == "__main__":
    main()
