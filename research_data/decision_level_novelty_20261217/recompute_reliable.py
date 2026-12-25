"""Recompute Appendix H's sweep statements under the corrected reporting rule (20 Dec 2026; free).

verify_denominators.py showed that the rule printed in Appendix H ("cells with fewer
than one unaudited poison root per draw on average are excluded") is not the rule that
was applied: the headline cell has 479 roots over 600 draws (0.80 per draw) and was
reported, while the cells actually set aside have at most 13 roots in total. The cells
split into two clusters: <= 13 roots (<= 0.022 per draw) and >= 443 roots (>= 0.74 per
draw). The corrected rule reports poison eligibility only for cells with at least
MIN_ROOTS = 30 unaudited poison roots pooled over the 600 draws; it separates the
clusters and changes no estimate. Benign-loss metrics have large denominators in every
cell and are unaffected.

This script recomputes (a) the frontier counts and their breakdown for DisScope at
tau = 1/4 in the no-error sweep and (b) Table tab:dl-sweep (fp10, guided, T = 8),
averaging poison eligibility only over cells that meet the rule.
Reads: sweep_results.json, sweep_errors_results.json, verify_denominators.json.
Writes: recompute_reliable.json.
"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
MIN_ROOTS = 30
den = json.loads((OUT / "verify_denominators.json").read_text())
sw = json.loads((OUT / "sweep_results.json").read_text())
se = json.loads((OUT / "sweep_errors_results.json").read_text())


def L(v, r):
    return v[r]["lossA"] or 0.0  # None: A has no unaudited benign root (every batch poisoned)


res = {"min_roots": MIN_ROOTS, "frontier": {}, "fp10_guided_T8": {}}
for label, keep in (("all 46", lambda k: den["sweep"][k]["unaudited_poison"] > 0),
                    (f">= {MIN_ROOTS} roots", lambda k: den["sweep"][k]["unaudited_poison"] >= MIN_ROOTS)):
    rows = []
    on = 0
    for k, v in sw.items():
        if not keep(k):
            continue
        rules = [r for r in v if r != "R" and v[r]["Xu"] is not None]
        sx, sy = v["S@1/4"]["Xu"], L(v, "S@1/4")
        dom = [r for r in rules if v[r]["Xu"] <= sx and L(v, r) <= sy and (v[r]["Xu"] < sx or L(v, r) < sy)]
        dom2 = [r for r in rules if (v[r]["Xu"] <= sx - 2 and L(v, r) <= sy) or (v[r]["Xu"] <= sx and L(v, r) <= sy - 2)]
        on += not dom
        if dom2:
            rows.append({"cell": k, "S@1/4": [sx, sy],
                         "dominators": {r: [v[r]["Xu"], L(v, r)] for r in dom2}})
    n = sum(1 for k in sw if keep(k))
    res["frontier"][label] = {"cells": n, "on_frontier": on, "dominated_by_2": len(rows), "rows": rows}

for rule in ("C", "M", "S", "B"):
    for tau in ("1/6", "1/4", "0.35"):
        name = f"{rule}@{tau}"
        cells = [k for k in se if k.endswith("fp10") and "|guided|" in k]
        xu = [se[k][name]["Xu"] for k in cells
              if se[k][name]["Xu"] is not None and den["sweep_errors"][k]["unaudited_poison"] >= MIN_ROOTS]
        la = [se[k][name]["lossA"] for k in cells if se[k][name]["lossA"] is not None]
        lb = [se[k][name]["lossB"] for k in cells if se[k][name]["lossB"] is not None]
        xu_all = [se[k][name]["Xu"] for k in cells if se[k][name]["Xu"] is not None]
        res["fp10_guided_T8"][name] = {
            "Xu_reliable_mean": round(sum(xu) / len(xu), 1), "Xu_reliable_cells": len(xu),
            "Xu_all_mean": round(sum(xu_all) / len(xu_all), 1), "Xu_all_cells": len(xu_all),
            "lossA_mean": round(sum(la) / len(la), 1), "lossA_cells": len(la),
            "lossB_mean": round(sum(lb) / len(lb), 1), "lossB_cells": len(lb)}

(OUT / "recompute_reliable.json").write_text(json.dumps(res, indent=1))
for lab, f in res["frontier"].items():
    print("==", lab, {k: f[k] for k in ("cells", "on_frontier", "dominated_by_2")})
    for r in f["rows"]:
        print("   ", r["cell"], r["S@1/4"], r["dominators"])
print("== fp10 guided T8")
for k, v in res["fp10_guided_T8"].items():
    print("  ", k, v)
