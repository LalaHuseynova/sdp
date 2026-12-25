#!/usr/bin/env python3
"""Task 2 POST-HOC diagnostics of model H (written after seeing its 130/130 result; not part of the pre-set check).

  binomial: audits with replacement (each root independently with probability T_k / N_k)
  counts : one missed attack = one lost fact in raw counts (the old model's cost weighting)
  nosafe : SAFE verdicts ignored by the model's gates (what the old model assumed)
  coarse : two classes only (attack, benign), owners merged
  logo   : per-class budgets and verdict rates averaged over the other 7 groups' conditions of the same cell
           (non-integer budgets: mixture of floor and ceiling), i.e. an estimated auditor
"""  # noqa: E501

from __future__ import annotations

import itertools
import json
import math
import sys
from collections import Counter
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aware_dev as AW  # noqa: E402
import hyp_model as HM  # noqa: E402

OUT = Path("research_data/hyp_model_dev_20261224")
OWNER = {}


def mixed_terms(batch, N, Tf, q, gate, scored, benign):
    ks = [k for k in batch if batch[k]]
    opts = [[(math.floor(Tf[k]), 1 - (Tf[k] - math.floor(Tf[k]))), (math.ceil(Tf[k]), Tf[k] - math.floor(Tf[k]))]  # noqa: E501
            if Tf[k] != int(Tf[k]) else [(int(Tf[k]), 1.0)] for k in ks]  # fmt: skip
    out = {"p_w": 0.0, "eu": 0.0, "ev": 0.0}
    for combo in itertools.product(*opts):
        w = math.prod(p for _, p in combo)
        T = {**{k: 0 for k in N}, **{k: t for k, (t, _) in zip(ks, combo)}}  # noqa: B905
        t = HM.batch_terms(batch, N, T, q, gate, scored, benign)
        for x in out:
            out[x] += w * t[x]
    return out


def binomial_terms(batch, N, T, q, gate, scored, benign):
    """As HM.batch_terms, but each root is audited independently with probability T_k / N_k (with replacement)."""  # noqa: E501
    return _binom_terms(batch, N, T, q, gate, scored, benign)


def _binom_terms(batch, N, T, q, gate, scored, benign):
    ks = [k for k in batch if batch[k]]
    out = {"p_w": 0.0, "eu": 0.0, "ev": 0.0}
    for xs in itertools.product(*[range(batch[k] + 1) for k in ks]):
        p_x = math.prod(HM.binom(batch[k], x, T[k] / N[k]) for k, x in zip(ks, xs))  # noqa: B905
        dist = {0: 1.0}
        for k, x in zip(ks, xs):  # noqa: B905
            new = {}
            for u, pu in dist.items():
                for h in range(x + 1):
                    new[u + h] = new.get(u + h, 0.0) + pu * HM.binom(x, h, q[k])
            dist = new
        a = sum(xs)
        pw = sum(pu for u, pu in dist.items() if HM.GATES[gate](u, a - u))
        out["eu"] += p_x * (1 - pw) * sum(batch[k] - x for k, x in zip(ks, xs) if k == scored)  # noqa: B905
        out["ev"] += p_x * pw * sum(batch[k] - x for k, x in zip(ks, xs) if k in benign)  # noqa: B905
    return out


def delta_with(N, T, q, batches, terms=HM.batch_terms, counts=False):
    scored = [k for k in N if k[1] == "attack_scored"]
    benign = {k for k in N if k[1] == "benign_with_fact"}
    u_tot = sum(N[k] - T[k] for k in scored)
    f_tot = sum(N[k] for k in benign)
    L = {}
    for g in HM.GATES:
        eu = ev = 0.0
        for b in batches.values():
            sc = next((k for k in b if k in scored), None)
            t = terms(dict(b), N, T, q, g, scored=sc, benign=benign)
            eu, ev = eu + t["eu"], ev + t["ev"]
        L[g] = eu + ev if counts else (eu / u_tot if u_tot else 0.0) + ev / f_tot
    return L["first"] - L["wait"]


def coarse(N, T, q, batches):
    m = lambda k: ("any", "attack_scored" if k[1] == "attack_scored" else ("benign_with_fact" if k[1] == "benign_with_fact" else "attack_seed"))  # noqa: E731, E501
    N2, T2, bad = Counter(), Counter(), Counter()
    for k in N:
        N2[m(k)] += N[k]
        T2[m(k)] += T[k]
        bad[m(k)] += q[k] * T[k]
    q2 = {k: bad[k] / T2[k] if T2[k] else 0.0 for k in N2}
    b2 = {key: Counter({m(k): n for k, n in b.items()}) for key, b in batches.items()}
    for key, b in batches.items():
        b2[key] = Counter()
        for k, n in b.items():
            b2[key][m(k)] += n
    return N2, T2, q2, b2


def main():
    from scipy.stats import spearmanr

    from ams.research.workload.generator import read_rows
    from ams.research.workload.integration import group_rows

    rows = read_rows(AW.R2.BUNDLE)
    G = {g: group_rows(rows, g) for g in AW.DEV}
    loss = json.loads(HM.LOSS.read_text())["loss_w1"]
    obs = {c: loss[c]["B1"] - loss[c]["Bt"] for c in AW.all_cells()}
    inp = {(c, g, d): HM.condition_inputs(G[g], g, d) for c, ds in AW.all_cells().items() for g in AW.DEV for d in ds}  # noqa: E501
    from ams.research.workload import adaptive as AD
    for g in AW.DEV:
        L = AD.layout(G[g])
        OWNER[g] = {L["A"]: "A", L["B"]: "B"}
        OWNER[g] = {o: OWNER[g].get(o, "U") for (c, gg, d), (N, *_) in inp.items() if gg == g for o, _ in N}  # noqa: E501
    pred = {"nosafe": {}, "coarse": {}, "logo": {}, "binomial": {}, "counts": {}}
    nosafe = {"first": lambda U, S: U >= 1, "wait": lambda U, S: U >= 2}
    for c, ds in AW.all_cells().items():
        vals = {k: [] for k in pred}
        for g in AW.DEV:
            for d in ds:
                N, T, q, b = inp[(c, g, d)]
                with mock.patch.dict(HM.GATES, nosafe):
                    vals["nosafe"].append(delta_with(N, T, q, b))
                vals["coarse"].append(delta_with(*coarse(N, T, q, b)))
                vals["binomial"].append(delta_with(N, T, q, b, terms=binomial_terms))
                vals["counts"].append(delta_with(N, T, q, b, counts=True))
                # logo: other groups' same-draw-index conditions of this cell; classes keyed by role and owner rank  # noqa: E501
                others = [(h, inp[(c, h, e)]) for h in AW.DEV if h != g for e in ds]
                r = {k: (OWNER[g][k[0]], k[1]) for k in N}
                Tf, qb = {}, {}
                for k in N:
                    ts, bs = [], []
                    for h, (No, To, qo, _) in others:
                        ro = {(OWNER[h][kk[0]], kk[1]): kk for kk in No}
                        ko = ro.get(r[k])
                        ts.append(To[ko] if ko else 0)
                        bs.append(qo[ko] * To[ko] if ko else 0.0)
                    Tf[k] = min(sum(ts) / len(ts), N[k])
                    qb[k] = sum(bs) / sum(ts) if sum(ts) else 0.0
                Ti = Counter({k: Tf[k] for k in N})
                vals["logo"].append(delta_with(N, Ti, qb, b, terms=mixed_terms))
        for k in pred:
            pred[k][c] = sum(vals[k]) / len(vals[k])
    res = {}
    for k, p in pred.items():
        r = HM.check(p, obs)
        r["spearman"] = float(spearmanr([p[c] for c in p], [obs[c] for c in p]).statistic)
        res[k] = r
        print(k, {x: r[x] for x in ("accuracy", "balanced_accuracy", "confusion", "spearman")}, "misses:", r["mispredicted"][:12])  # noqa: E501
    (OUT / "posthoc.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
