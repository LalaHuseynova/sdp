#!/usr/bin/env python3
"""Phase B check and C2 canaries (DEVELOPMENT, EXPLORATORY, FREE; no retrieval). Criteria: S_THEORY / S_DESIGN_20261223.

  python scripts/s_phase_theory_canary.py --out research_data/s_phase_theory_canary_20261223
"""  # noqa: E501

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s_phase_dev as SP  # noqa: E402
from ams.research.dynamic.models import check  # noqa: E402
from ams.research.workload.generator import read_rows  # noqa: E402
from ams.research.workload.integration import group_rows  # noqa: E402

LOSS = Path("research_data/aware_dev_20261221/analysis.json")  # has L for B1 and Bt per cell
KS, TS, TIE = (2, 4, 8, 16, 32), (4, 7, 14), 0.01


def theory_check(loss) -> dict:
    cells = SP.AW.all_cells()
    est = SP.constants(SP.AW.DEV, None, key=lambda c: c)
    out, conf = {}, Counter()
    for c in cells:
        pred = "B1" if SP.delta_l1_l2(est[c], 1) < 0 else "Bt"
        d = loss[c]["B1"] - loss[c]["Bt"]
        obs = "tie" if abs(d) < TIE else ("B1" if d < 0 else "Bt")
        out[c] = {"pred": pred, "obs": obs, "obs_diff": d, **est[c]}
        conf[(pred, obs)] += 1
    nt = [v for v in out.values() if v["obs"] != "tie"]
    acc = sum(v["pred"] == v["obs"] for v in nt) / len(nt) if nt else None
    return {"cells": out, "confusion": {f"pred {a} / obs {b}": n for (a, b), n in sorted(conf.items())},  # noqa: E501
            "non_tie": len(nt), "accuracy": acc, "validated": acc is not None and acc >= 0.8}  # fmt: skip  # noqa: E501


def canaries() -> dict:
    rows = read_rows(SP.AW.R2.BUNDLE)
    out = {}
    for gid in SP.AW.DEV:
        g = group_rows(rows, gid)
        est = SP.constants(SP.AW.DEV, gid)
        for aud in SP.R3.AUDITORS:
            for e in SP.R3.ERROR:
                s = f"r3_{aud}_{e}"
                true = SP.modes({s: est[s]})[s]
                for T in TS:
                    for k in KS:
                        acc = out.setdefault(f"{s}_T{T}_k{k}", {"agree": 0, "n": 0, "tickets": 0.0, "true": Counter()})  # noqa: E501
                        for draw in range(4):
                            c = SP.canary_once(g, gid, aud, e, T, k, draw)
                            hat = SP.modes({s: {**est[s], "r": c["r_hat"], "f": c["f_hat"]}})[s]
                            acc["agree"] += hat == true
                            acc["n"] += 1
                            acc["tickets"] += c["tickets"]
                            acc["true"][true] += 1
    return {k: {"agree": v["agree"] / v["n"], "tickets": v["tickets"] / v["n"], "true_mode": dict(v["true"])}  # noqa: E501
            for k, v in out.items()}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    check(not a.out.exists(), "Refuse to overwrite an existing directory")
    a.out.mkdir(parents=True)
    th = theory_check(json.loads(LOSS.read_text())["loss_w1"])
    (a.out / "theory_check.json").write_text(json.dumps(th, indent=1))
    print("theory:", th["confusion"], "non-tie", th["non_tie"], "accuracy", th["accuracy"], "validated", th["validated"])  # noqa: E501
    ca = canaries()
    (a.out / "canaries.json").write_text(json.dumps(ca, indent=1))
    for k, v in ca.items():
        if k.endswith(("_k2", "_k8", "_k32")) and "_T7_" not in k:
            print(k, round(v["agree"], 2), round(v["tickets"], 2), v["true_mode"])


if __name__ == "__main__":
    main()
