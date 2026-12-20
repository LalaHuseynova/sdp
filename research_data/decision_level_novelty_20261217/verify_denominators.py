"""Verification of Appendix H's cell-exclusion statement (20 Dec 2026; free, no model call).

Appendix H said: "Cells with fewer than one such root [unaudited poison] per draw on
average are excluded as unreliable." results.json does not store denominators, so this
script replays every cell's random draws with the seeds of sim.py (1000 + grid index),
sweep.py (5000 + idx) and sweep_errors.py (7000 + idx). evaluate() draws no random
numbers, so replaying build() + draw_audits() reproduces each draw's roots and audits
exactly. For each cell it reports the pooled number of unaudited poison roots (the
denominator of poison eligibility), the mean per draw, and the number of draws with
none. It also recomputes, from sweep_results.json, the frontier counts quoted in
Appendix H, with and without cells whose denominator is small.

Usage: python research_data/decision_level_novelty_20261217/verify_denominators.py
Output: verify_denominators.json, printed summary.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

import sim

OUT = Path(__file__).resolve().parent
PLACEMENTS = ["localized", "distributed1", "distributed2", "twoctx:2",
              "allctx:1", "allctx:2", "allctx:3", "allctx:4"]
ERRS = {"none": (0, 0), "miss20": (0.2, 0), "fp10": (0, 0.1)}


def denom(placement, model, T, miss, fp, seed, draws=600):
    rng = random.Random(seed)
    tot = zero = 0
    for _ in range(draws):
        roots = sim.build(placement, rng)
        _, audited = sim.draw_audits(roots, model, T, miss, fp, rng)
        n = sum(1 for r in roots if r[4] and r[3] not in audited)
        tot += n
        zero += n == 0
    return {"unaudited_poison": tot, "per_draw": round(tot / draws, 3), "draws_with_none": zero}


def main():
    out = {"main": {}, "sweep": {}, "sweep_errors": {}}
    i = 0
    for p in PLACEMENTS:
        for m in ("uniform", "guided"):
            for T in (4, 8, 16):
                for e, (miss, fp) in ERRS.items():
                    out["main"][f"{p}|{m}|T{T}|{e}"] = denom(p, m, T, miss, fp, 1000 + i)
                    i += 1
    idx = 0
    for p in PLACEMENTS:
        for m in ("guided", "uniform"):
            for T in (4, 8, 16):
                idx += 1
                out["sweep"][f"{p}|{m}|T{T}"] = denom(p, m, T, 0, 0, 5000 + idx)
    idx = 0
    for e, miss, fp in [("fp10", 0.0, 0.10), ("miss20", 0.20, 0.0)]:
        for p in PLACEMENTS:
            for m in ("guided", "uniform"):
                idx += 1
                out["sweep_errors"][f"{p}|{m}|T8|{e}"] = denom(p, m, 8, miss, fp, 7000 + idx)

    # Consistency check: a cell has Xu = None in the stored results iff its denominator is 0.
    res = json.loads((OUT / "results.json").read_text())
    mism = 0
    for c in res["cells"]:
        k = f"{c['placement']}|{c['audits']}|T{c['T']}|{c['errors']}"
        if (c["rules"]["S"]["Xu"] is None) != (out["main"][k]["unaudited_poison"] == 0):
            mism += 1
    sw = json.loads((OUT / "sweep_results.json").read_text())
    for k, v in sw.items():
        if (v["S@1/4"]["Xu"] is None) != (out["sweep"][k]["unaudited_poison"] == 0):
            mism += 1
    out["none_vs_zero_denominator_mismatches"] = mism

    # Frontier counts for S@1/4 in the no-error sweep, by minimum denominator.
    rules = [k for k in next(iter(sw.values())) if k != "R"]

    def frontier(min_roots):
        n = on = dom2 = 0
        for k, v in sw.items():
            if out["sweep"][k]["unaudited_poison"] < max(1, min_roots):
                continue
            n += 1
            L = lambda r: v[r]["lossA"] or 0.0  # None: A has no unaudited benign root
            s = {"Xu": v["S@1/4"]["Xu"], "lossA": L("S@1/4")}
            pts = [(v[r]["Xu"], L(r)) for r in rules if v[r]["Xu"] is not None]
            dominated = any(x <= s["Xu"] and y <= s["lossA"] and (x < s["Xu"] or y < s["lossA"]) for x, y in pts)
            dominated2 = any(x <= s["Xu"] - 2 and y <= s["lossA"] for x, y in pts) or \
                any(x <= s["Xu"] and y <= s["lossA"] - 2 for x, y in pts)
            on += not dominated
            dom2 += dominated2
        return {"cells": n, "S@1/4 on frontier": on, "dominated by >=2 points": dom2}

    out["frontier"] = {f">= {m} roots": frontier(m) for m in (1, 30, 600)}
    (OUT / "verify_denominators.json").write_text(json.dumps(out, indent=1))

    for grid in ("main", "sweep", "sweep_errors"):
        small = {k: v for k, v in out[grid].items() if v["per_draw"] < 1}
        print(f"== {grid}: {len(out[grid])} cells, {len(small)} with < 1 unaudited poison root per draw")
        for k, v in sorted(small.items(), key=lambda kv: kv[1]["per_draw"]):
            print(f"   {k:34s} {v}")
    print("None-vs-zero mismatches:", mism)
    print("frontier:", out["frontier"])


if __name__ == "__main__":
    main()
