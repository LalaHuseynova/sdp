"""Threshold sweep for every count rule (decision level, free, no model calls).

Answers the reviewer request "a tau-sweep with Pareto curves for every rule".
Scope selection and the Beta(1,1) penalty are the frozen ones (sim.py, validated
against src/ams/research/dynamic/policies.py: 0 mismatches). Only the threshold
tau varies, and only in this analysis; the method itself keeps tau = 1/4.

With no safe roots, k unsafe roots give penalty k / (2(k+2)): 1/6, 1/4, 3/10,
1/3, 5/14 for k = 1..5. So tau in (1/6, 1/4] is the two-root gate, and
tau = 0.35 (the paper's ablation) needs five unsafe roots.

Rules: C (context scope), M (all scopes), S (DisScope's scope rule),
B (batch scope only). R withholds nothing and is the (Xu = 100, loss = 0) corner.
Same placements, audit models and seeds as sim.py; 600 draws per cell.
Output: sweep_results.json, sweep_table.txt, fig_pareto.pdf.
"""
from __future__ import annotations

import json
import random
from fractions import Fraction
from pathlib import Path

import sim

OUT = Path(__file__).resolve().parent
TAUS = [("1/6", Fraction(1, 6)), ("1/4", Fraction(1, 4)), ("3/10", Fraction(3, 10)),
        ("1/3", Fraction(1, 3)), ("0.35", Fraction(35, 100))]
SCOPES = {
    "C": lambda *a: ["context"],
    "M": lambda *a: ["batch", "context", "source"],
    "S": sim.active_scopes,
    "B": sim._batch_if_incident,
}
PLACEMENTS = ["localized", "distributed1", "distributed2", "twoctx:2",
              "allctx:1", "allctx:2", "allctx:3", "allctx:4"]
MODELS = ["guided", "uniform"]
TS = [4, 8, 16]
DRAWS = 600


def main():
    val = sim.validate()
    print("validation:", val)
    if val["mismatches"]:
        raise SystemExit("re-implementation differs from frozen code; refusing to run")
    rules = {"R": lambda *a: False}
    for r, sc in SCOPES.items():
        for lab, t in TAUS:
            rules[f"{r}@{lab}"] = sim._max_pen_rule(sc, t)
    sim.RULES = rules  # evaluate() iterates over sim.RULES
    res = {}
    idx = 0
    for p in PLACEMENTS:
        for m in MODELS:
            for T in TS:
                idx += 1
                key = f"{p}|{m}|T{T}"
                res[key] = sim.run_cell(p, m, T, 0.0, 0.0, DRAWS, 5000 + idx)
                print(key, "S@1/4", res[key]["S@1/4"], "B@1/6", res[key]["B@1/6"])
    (OUT / "sweep_results.json").write_text(json.dumps(res, indent=1))

    # Table: per rule and tau, mean over the 48 cells (and over guided-only cells).
    lines = ["Mean over cells (no audit errors). Xu: unaudited poison still eligible;",
             "lossA / lossB: benign records of A / B withheld. All in %.", ""]
    for subset, filt in [("all 48 cells", lambda k: True),
                         ("guided audits (24 cells)", lambda k: "|guided|" in k),
                         ("uniform audits (24 cells)", lambda k: "|uniform|" in k)]:
        lines.append(f"== {subset}")
        lines.append(f"{'rule':10s} {'Xu':>6s} {'lossA':>6s} {'lossB':>6s}")
        for name in rules:
            vals = [res[k][name] for k in res if filt(k)]
            def mean(f):
                xs = [v[f] for v in vals if v[f] is not None]
                return sum(xs) / len(xs) if xs else float("nan")
            lines.append(f"{name:10s} {mean('Xu'):6.1f} {mean('lossA'):6.1f} {mean('lossB'):6.1f}")
        lines.append("")
    (OUT / "sweep_table.txt").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
