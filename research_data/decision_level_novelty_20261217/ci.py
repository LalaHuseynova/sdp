#!/usr/bin/env python3
"""Paired bootstrap CIs for the cells cited in the appendix / Section 5.3 (no model call).

Re-runs the cited cells of sim.py with the SAME seeds (seed = 1000 + grid index),
so the point estimates reproduce results.json exactly, but keeps per-draw counts.
Each metric is a ratio of sums over draws (records pooled across draws); draws are
the resampling unit, and a difference between two rules is resampled on the same
draws (paired). Draws with an empty denominator contribute 0/0 and are kept.
2,000 bootstrap resamples, percentile 95% intervals.

Usage: PYTHONPATH=src python research_data/decision_level_novelty_20261217/ci.py
"""

import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sim  # noqa: E402

PLACEMENTS = ["localized", "distributed1", "distributed2", "twoctx:2", "allctx:1", "allctx:2", "allctx:3", "allctx:4"]
ERRS = {"none": (0, 0), "miss20": (0.2, 0), "fp10": (0, 0.1)}
GRID = [(p, m, T, e) for p in PLACEMENTS for m in ("uniform", "guided") for T in (4, 8, 16) for e in ERRS]

# (cell, metric, rule, comparison rule or None)
CITED = [
    (("distributed1", "guided", 4, "none"), "Xu", "S", "B-1"),
    (("distributed1", "guided", 4, "none"), "Xu", "S", "B-tau"),
    (("distributed2", "guided", 8, "none"), "Xu", "S", "B-1"),
    (("allctx:1", "guided", 8, "none"), "Xu", "S", "S-noSrc"),
    (("allctx:1", "guided", 8, "none"), "lossA", "S", "S-noSrc"),
    (("allctx:2", "guided", 8, "none"), "Xu", "S", "S-noSrc"),
    (("allctx:2", "guided", 8, "none"), "lossA", "S", "S-noSrc"),
    (("twoctx:2", "guided", 8, "none"), "Xu", "S", "S-noSrc"),
    (("twoctx:2", "guided", 8, "none"), "lossA", "S", "S-noSrc"),
    (("localized", "uniform", 16, "none"), "Xu", "S", "B-1"),
    (("allctx:2", "uniform", 4, "none"), "Xu", "M", None),
    (("distributed2", "guided", 8, "miss20"), "Xu", "S", "B-1"),
    (("localized", "uniform", 16, "fp10"), "lossB", "S", "B-1"),
    (("allctx:2", "uniform", 16, "fp10"), "lossB", "S", "B-1"),
    (("allctx:3", "uniform", 16, "none"), "Xu", "S", "S-diff"),
    (("allctx:3", "uniform", 16, "none"), "Xu", "S", "S-unsafeOnly"),
    (("allctx:3", "uniform", 16, "none"), "lossA", "S", "S-diff"),
    (("allctx:3", "uniform", 16, "none"), "lossA", "S", "S-unsafeOnly"),
]
IDX = {"Xu": (0, 1), "lossA": (2, 3), "lossB": (4, 5)}


def per_draw(cell, draws=600):
    i = GRID.index(cell)
    p, m, T, e = cell
    miss, fp = ERRS[e]
    rng = random.Random(1000 + i)
    rows = []
    for _ in range(draws):
        roots = sim.build(p, rng)
        obs, audited = sim.draw_audits(roots, m, T, miss, fp, rng)
        rows.append(sim.evaluate(roots, obs, audited))
    return rows


def ratio(rows, rule, metric, sample):
    a, b = IDX[metric]
    num = sum(rows[j][rule][a] for j in sample)
    den = sum(rows[j][rule][b] for j in sample)
    return 100 * num / den if den else float("nan")


def ci(vals):
    v = sorted(x for x in vals if x == x)
    return round(v[int(0.025 * len(v))], 1), round(v[int(0.975 * len(v)) - 1], 1)


def main():
    rng = random.Random(42)
    cache, out = {}, []
    for cell, metric, rule, other in CITED:
        if cell not in cache:
            cache[cell] = per_draw(cell)
        rows = cache[cell]
        n = len(rows)
        full = list(range(n))
        boots = [[rng.randrange(n) for _ in range(n)] for _ in range(2000)]
        a, b = IDX[metric]
        rec = {
            "cell": "/".join(map(str, cell)),
            "metric": metric,
            "rule": rule,
            "value": round(ratio(rows, rule, metric, full), 1),
            "ci": ci([ratio(rows, rule, metric, s) for s in boots]),
            "denominator_records": sum(r[rule][b] for r in rows),
            "draws_with_empty_denominator": sum(1 for r in rows if r[rule][b] == 0),
        }
        if other:
            rec["other"] = other
            rec["other_value"] = round(ratio(rows, other, metric, full), 1)
            rec["diff_rule_minus_other"] = round(rec["value"] - rec["other_value"], 1)
            rec["diff_ci"] = ci([ratio(rows, rule, metric, s) - ratio(rows, other, metric, s) for s in boots])
        out.append(rec)
        print(rec, flush=True)
    (HERE / "ci_results.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
