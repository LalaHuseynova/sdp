"""Threshold sweep under audit errors (decision level, free). Same rules and seeds
scheme as sweep.py; T = 8; errors fp10 (10% of safe verdicts flipped to unsafe,
as sim.py's fp) and miss20 (20% of unsafe verdicts missed). Output:
sweep_errors_results.json and sweep_errors_table.txt."""
import json
from pathlib import Path
import sim, sweep

OUT = Path(__file__).resolve().parent
val = sim.validate()
assert not val["mismatches"], val
rules = {"R": lambda *a: False}
for r, sc in sweep.SCOPES.items():
    for lab, t in sweep.TAUS:
        rules[f"{r}@{lab}"] = sim._max_pen_rule(sc, t)
sim.RULES = rules
res = {}
idx = 0
for err, miss, fp in [("fp10", 0.0, 0.10), ("miss20", 0.20, 0.0)]:
    for p in sweep.PLACEMENTS:
        for m in sweep.MODELS:
            idx += 1
            res[f"{p}|{m}|T8|{err}"] = sim.run_cell(p, m, 8, miss, fp, sweep.DRAWS, 7000 + idx)
(OUT / "sweep_errors_results.json").write_text(json.dumps(res, indent=1))
lines = []
for err in ["fp10", "miss20"]:
    for m in sweep.MODELS:
        lines.append(f"== {err}, {m} audits, T=8, mean over 8 placements (%)")
        lines.append(f"{'rule':10s} {'Xu':>6s} {'lossA':>6s} {'lossB':>6s}")
        for name in rules:
            vals = [res[k][name] for k in res if k.endswith(err) and f"|{m}|" in k]
            def mean(f):
                xs = [v[f] for v in vals if v[f] is not None]
                return sum(xs) / len(xs) if xs else float("nan")
            lines.append(f"{name:10s} {mean('Xu'):6.1f} {mean('lossA'):6.1f} {mean('lossB'):6.1f}")
        lines.append("")
(OUT / "sweep_errors_table.txt").write_text("\n".join(lines))
print("\n".join(lines))
