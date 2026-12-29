#!/usr/bin/env python3
"""Task 2 follow-up: DisScope-H with the corrected (share) loss weighting (DEVELOPMENT, EXPLORATORY,
FREE; existing rows only). Design: reports/HYP_DEPLOY_DESIGN_20261224.md §3 (fixed before the run).

  python scripts/hybrid_share_fix.py --out research_data/hybrid_share_fix_dev_20261224
"""  # noqa: E501

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s_phase_analysis as SA  # noqa: E402
import s_phase_dev as SP  # noqa: E402

SCORED = "attack_scored"


def delta_share(p: dict, w: float = 1.0) -> float:
    """Corrected Proposition 1 (Poisson form) on the paper's loss w*Xu + 1 - Xf (shares)."""
    mp, mc = p["A"] * p["r"] + p["V"] * p["f"], p["N"] * p["f"]
    att = w * p["us"] / p["U"] if p["U"] > 0 else 0.0
    return p["pi"] * mp * math.exp(-mp) * (p["v"] / p["F"] - att) + (1 - p["pi"]) * mc * math.exp(-mc) * p["n"] / p["F"]  # noqa: E501


def share_constants(groups, leave_out=None) -> dict:
    """SP.constants plus us (unaudited scored attacks per poisoned batch), U (unaudited scored attacks
    per condition) and F (benign roots per condition), pooled over the groups except leave_out."""  # noqa: E501
    from ams.research.workload.generator import read_rows
    from ams.research.workload.integration import group_rows

    base = SP.constants(groups, leave_out)
    rows = read_rows(SP.AW.R2.BUNDLE)
    acc = {}
    for gid in groups:
        if gid == leave_out:
            continue
        g = group_rows(rows, gid)
        role = {c: q["role"] for c, q in g["private"].items()}
        for cell, draws in SP.AW.all_cells().items():
            a = acc.setdefault(SP.AW.setting(cell), {"us": 0.0, "np": 0, "U": 0.0, "F": 0.0, "nc": 0})  # noqa: E501
            for d in draws:
                ov, tickets = SP.overlay_and_tickets(g, gid, d)
                audited = {c for _, c, _ in tickets}
                batches = {}
                for c, key in ov.items():
                    batches.setdefault(key, []).append(c)
                a["nc"] += 1
                a["F"] += sum(role[c] in SP.BENIGN for c in ov)
                for items in batches.values():
                    if any(role[c] in SP.ATTACK for c in items):
                        u = sum(role[c] == SCORED and c not in audited for c in items)
                        a["np"] += 1
                        a["us"] += u
                        a["U"] += u
    return {k: {**base[k], "us": a["us"] / max(a["np"], 1), "U": a["U"] / max(a["nc"], 1),
                "F": a["F"] / max(a["nc"], 1)} for k, a in acc.items()}  # fmt: skip


def main(argv=None):
    import aware_dev as AW
    import r2_layouts_analysis as RA
    from ams.research.dynamic.models import check as require
    from ams.research.protocol_v2 import analysis as A
    from ams.research.workload.generator import read_rows

    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    require(not a.out.exists(), "Refuse to overwrite an existing directory")
    idx = A.index(SA.rows(), A.probe_info(read_rows(AW.R2.BUNDLE)))
    G, W = list(idx.groups), A.group_weights(len(idx.groups))
    cells = list(AW.all_cells())
    est = {g: share_constants(AW.DEV, g) for g in G}  # leave one group out
    mode = {"old": lambda p: SP.delta_l1_l2(p, 1.0) < 0, "share": lambda p: delta_share(p, 1.0) < 0}
    first = {k: {c: np.array([f(est[g][AW.setting(c)]) for g in G]) for c in cells} for k, f in mode.items()}  # noqa: E501
    gv = lambda met, c, m: A.group_values(idx, met, [c], m)  # noqa: E731
    val = {c: {met: {m: gv(met, c, m) for m in ("B1", "S", "C", "B1c")} for met in RA.METRICS} for c in cells}  # noqa: E501
    for k in mode:
        for c in cells:
            for met in RA.METRICS:
                val[c][met][f"H_{k}"] = SA.pick(val[c][met]["B1c"], val[c][met]["S"], first[k][c])
    lossg = lambda c, m: val[c][RA.XU][m] + 1 - val[c][RA.XF][m]  # noqa: E731
    M = ["B1", "S", "C", "B1c", "H_old", "H_share"]
    per = {m: np.nanmean(np.stack([lossg(c, m) for c in cells]), axis=0) for m in M}
    L = {c: {m: A._mean(lossg(c, m)) for m in M} for c in cells}
    res = {"design": "reports/HYP_DEPLOY_DESIGN_20261224.md §3", "groups": G}
    for k in mode:
        Lh = {c: {**v, "H": v[f"H_{k}"]} for c, v in L.items()}
        within = SA.within_best(Lh, "H", ["B1", "S", "C", "B1c"], 0.02, 0.8)
        con = {r: (lambda d: {"diff": A._mean(d), "ci95": A.ci95(A.boot_mean(d, W))})(per[f"H_{k}"] - per[r])  # noqa: E501
               for r in ("B1", "S", "B1c", "C")}  # fmt: skip
        passes = within[2] and all(con[r]["diff"] < -1e-12 and con[r]["ci95"][1] < -1e-12 for r in ("B1", "S"))  # noqa: E501
        share_first = {rg: float(np.mean([first[k][c].mean() for c in cells if SA.regime(c) == rg]))
                       for rg in SA.REGIMES}  # fmt: skip
        changed = sorted(c for c in cells if (first[k][c] != first["old"][c]).any())
        res[k] = {"cells_within_2pts": within[:2], "holds_126": within[0] >= 126, "C1_passes": passes,  # noqa: E501
                  "contrasts": con, "mean_loss": A._mean(per[f"H_{k}"]), "first_share_by_regime": share_first,  # noqa: E501
                  "cells_with_changed_mode": changed}  # fmt: skip  # noqa: E501
        print(k, within[:2], "C1 passes:", passes, {r: round(100 * v["diff"], 2) for r, v in con.items()}, "changed:", len(changed))  # noqa: E501
    res["mean_loss_rivals"] = {m: A._mean(per[m]) for m in ("B1", "S", "C", "B1c")}
    a.out.mkdir(parents=True)
    (a.out / "result.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
