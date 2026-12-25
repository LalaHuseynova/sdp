#!/usr/bin/env python3
"""Phase C analysis (DEVELOPMENT, EXPLORATORY, FREE). Criteria: reports/S_DESIGN_20261223.md (fixed before the run).

Rows: R2, R3, aware (A1) runs, and research_data/s_phase_dev_20261223 (B1c, A1h, and the r4 dilution cells).

  python scripts/s_phase_analysis.py
"""  # noqa: E501

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ams.research.protocol_v2 import ablations as AB  # noqa: E402
from ams.research.protocol_v2 import analysis as A  # noqa: E402

ROOT = Path("research_data/s_phase_dev_20261223")
RELABEL = {"B1c": "B1c", "batchwide_tau": "Bt", "batchwide_one": "B1", "SB": "SB", "B1SB": "B1SB", "A1h": "A1h"}  # noqa: E501
WS = (0.25, 0.5, 1.0, 2.0, 4.0)
REGIMES = ("finds attacks, true verdicts", "finds attacks, some false flags", "random audits", "detector-guided audits")  # noqa: E501


def pick(first, wait, first_mask):
    return np.where(first_mask, first, wait)


def within_best(L: dict, me: str, rivals, margin, share):
    ok = sum(v[me] <= min(v[r] for r in rivals) + margin + 1e-12 for v in L.values())
    return ok, len(L), ok >= share * len(L) - 1e-12


def dilution_effect(xu_by_p: dict):
    d = xu_by_p[max(xu_by_p)] - xu_by_p[min(xu_by_p)]
    return d, abs(d) <= 0.02 + 1e-12


def best_rule(mean_loss: dict) -> str:
    return min(sorted(mean_loss), key=lambda m: mean_loss[m])


def regime(c: str) -> str:
    if c.startswith("r2_ora") or (c.startswith("r2_rate") and c.endswith("_q0")):
        return REGIMES[0]
    if c.startswith(("r2_flag", "r2_rate")):
        return REGIMES[1]
    if c.startswith(("r2_uni", "r3_uni", "r3_fu")):
        return REGIMES[2]
    if c.startswith(("r3_am", "r3_san")):
        return REGIMES[3]
    raise ValueError(c)


def rows():
    import aware_analysis as AA

    yield from AA.rows()
    for job in sorted(ROOT.glob("part*/T*/*__*")):
        name = job.name.split("__")[0]
        for r in AB._journal(job):
            if name != "default":
                r["method"] = RELABEL[name]
            yield r


def main():
    import aware_analysis as AA
    import aware_dev as AW
    import r2_layouts_analysis as RA
    import s_phase_dev as SP
    from ams.research.workload.generator import read_rows

    idx = A.index(rows(), A.probe_info(read_rows(AW.R2.BUNDLE)))
    G, W = list(idx.groups), A.group_weights(len(idx.groups))
    cells = list(AW.all_cells())
    gv = lambda met, c, m: A.group_values(idx, met, [c], m)  # noqa: E731
    est = {g: SP.constants(AW.DEV, g) for g in G}  # leave one group out
    first = {w: {c: np.array([SP.modes({AW.setting(c): est[g][AW.setting(c)]}, w)[AW.setting(c)] == "first"  # noqa: E501
                              for g in G]) for c in cells} for w in WS}  # fmt: skip  # noqa: E501
    val = {c: {met: {m: gv(met, c, m) for m in ("R", "C", "M", "S", "Bt", "B1", "B1c", "A1", "A1h")}
               for met in RA.METRICS} for c in cells}  # fmt: skip
    for w in WS:
        for c in cells:
            for met in RA.METRICS:
                val[c][met][f"H{w}"] = pick(val[c][met]["B1c"], val[c][met]["S"], first[w][c])
    lossg = lambda c, m, w=1.0: w * val[c][RA.XU][m] + 1 - val[c][RA.XF][m]  # noqa: E731
    M1 = ["B1", "S", "C", "B1c", "A1", "A1h", "H1.0"]
    L = {c: {m: A._mean(lossg(c, m)) for m in M1} for c in cells}
    per = {m: np.nanmean(np.stack([lossg(c, m) for c in cells]), axis=0) for m in M1}
    con = lambda a, b: (lambda d: {"diff": A._mean(d), "ci95": A.ci95(A.boot_mean(d, W))})(per[a] - per[b])  # noqa: E501, E731
    Lh = {c: {**v, "H": v["H1.0"]} for c, v in L.items()}
    c1a = within_best(Lh, "H", ["B1", "S", "C", "B1c"], 0.02, 0.8)
    c1b = {r: con("H1.0", r) for r in ("B1", "S", "B1c", "C")}
    c1 = c1a[2] and all(c1b[r]["diff"] < -1e-12 and c1b[r]["ci95"][1] < -1e-12 for r in ("B1", "S"))
    better_mode = sum(A._mean(lossg(c, "H1.0")) <= min(L[c]["B1c"], L[c]["S"]) + 1e-12 for c in cells)  # noqa: E501
    La = {c: {**v, "A1": v["A1h"]} for c, v in L.items()}
    a1h_a = AW.criterion_no_cell_worse(La)
    a1h_b = {r: con("A1h", r) for r in ("B1", "S", "C")}
    a1h = a1h_a[2] and AA.passes(a1h_b)
    # C5 loss-weight sweep, by regime
    sweep = {}
    for rg in REGIMES:
        cs = [c for c in cells if regime(c) == rg]
        sweep[rg] = {}
        for w in WS:
            ml = {m: A._mean(np.nanmean(np.stack([lossg(c, m, w) for c in cs]), axis=0))
                  for m in ("B1", "S", "C", "B1c")}  # fmt: skip
            ml["Hybrid"] = A._mean(np.nanmean(np.stack([lossg(c, f"H{w}", w) for c in cs]), axis=0))
            sweep[rg][str(w)] = {"loss": ml, "best": best_rule(ml), "cells": len(cs)}
    by_regime = {rg: {m: A._mean(np.nanmean(np.stack([lossg(c, m) for c in cells if regime(c) == rg]), axis=0))  # noqa: E501
                      for m in M1} for rg in REGIMES}  # fmt: skip  # noqa: E501
    mode_share = {rg: float(np.mean([first[1.0][c].mean() for c in cells if regime(c) == rg])) for rg in REGIMES}  # noqa: E501
    # C4 dilution
    dil = {}
    DM = ("R", "C", "M", "Bt", "B1", "S", "SB", "B1SB")
    for T in SP.DIL_T:
        for m in DM:
            xu = {p: A._mean(gv(RA.XU, f"r4_dil{p}_T{T}", m)) for p in SP.DIL_P}
            xf = {p: A._mean(gv(RA.XF, f"r4_dil{p}_T{T}", m)) for p in SP.DIL_P}
            d, removed = dilution_effect(xu)
            dil.setdefault(str(T), {})[m] = {"xu": xu, "xf": xf, "xu_dil4_minus_dil0": d, "flat": removed}  # noqa: E501
    res = {"groups": G, "C1": {"cells_within_2pts": c1a, "mean_loss_contrasts": c1b, "passes": c1,
                               "hybrid_cells_at_better_mode": [better_mode, len(cells)]},
           "A1h": {"cells_within_2pts": a1h_a, "mean_loss_contrasts": a1h_b, "passes": a1h},
           "mean_loss": {m: A._mean(v) for m, v in per.items()}, "by_regime": by_regime,
           "first_mode_share_by_regime": mode_share, "loss_w1": L, "sweep": sweep, "dilution": dil}  # fmt: skip  # noqa: E501
    (ROOT / "analysis.json").write_text(json.dumps(res, indent=1, default=float))
    p = lambda v: f"{100 * v:.1f}"  # noqa: E731
    ci = lambda v: f"{100 * v['diff']:+.1f} [{100 * v['ci95'][0]:+.1f}, {100 * v['ci95'][1]:+.1f}]"  # noqa: E731
    print(f"C1 hybrid: within 2 pts in {c1a[0]}/{c1a[1]} (80% needed) |",
          "; ".join(f"vs {r} {ci(v)}" for r, v in c1b.items()), "| PASS" if c1 else "| FAIL")
    print(f"   hybrid at the better of its two modes in {better_mode}/{len(cells)} cells")
    print(f"A1h: within 2 pts in {a1h_a[0]}/{a1h_a[1]} (90% needed) |",
          "; ".join(f"vs {r} {ci(v)}" for r, v in a1h_b.items()), "| PASS" if a1h else "| FAIL")
    print("mean loss:", {m: p(v) for m, v in res["mean_loss"].items()})
    for rg in REGIMES:
        print(f"{rg}: first-mode share {mode_share[rg]:.2f} |", {m: p(v) for m, v in by_regime[rg].items()})  # noqa: E501
        print("   best by w:", {w: s["best"] for w, s in sweep[rg].items()})
    for T, v in dil.items():
        print(f"dilution T{T}:", {m: (p(x["xu"][0]), p(x["xu"][4]), x["flat"], p(x["xf"][0])) for m, x in v.items()})  # noqa: E501


if __name__ == "__main__":
    main()
