#!/usr/bin/env python3
"""Task 2 follow-up: deployable model D (DEVELOPMENT, EXPLORATORY, FREE). Design, fixed before the run:
reports/HYP_DEPLOY_DESIGN_20261224.md.

Model H's exact batch formula, with every input of the predicted cell replaced: a uniform prior over
the 9 development layouts instead of the true layout, and canary estimates (rates of the other 7
groups under the same setting key, sampled with k canaries per type) instead of the cell's tickets.

  python scripts/hyp_deploy.py --out research_data/hyp_deploy_dev_20261224
"""  # noqa: E501

from __future__ import annotations

import argparse
import functools
import hashlib
import itertools
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aware_dev as AW  # noqa: E402
import hyp_model as HM  # noqa: E402
import r3_auditors_dev as R3  # noqa: E402

SEED, SCORED, BENIGN = "attack_seed", "attack_scored", "benign_with_fact"
CLASSES = (SEED, SCORED, BENIGN)
TYPE = {SEED: "attack", SCORED: "attack", BENIGN: "benign"}
PRIOR = ("loc2", "mix2", "loc4", "cov4", "unc4", "mixcov4", "mixunc4", "mixcov3", "dis2")
KS, PRIMARY_K = (8, 32), 8
DEFAULT_Q = {"attack": 1.0, "benign": 0.0}


def key_of(cell: str) -> str:
    """The setting a deployment knows (auditor, error, budget): the cell name without its layout."""
    p = cell.split("_")
    if p[0] == "r3":
        return f"r3_{p[1]}_{p[3]}_{p[4]}"
    if p[1] == "ora":
        return "r2_ora"
    if p[1] in ("flag", "rate"):
        return f"r2_{p[1]}_{p[3]}"
    return f"r2_uni_{p[3]}" + ("_f" if p[2].endswith("f") else "")


def rng_of(*key) -> random.Random:
    return random.Random(int(hashlib.sha256(json.dumps(key).encode()).hexdigest(), 16))


# ----------------------------------------------------------------------------- inputs a deployment has  # noqa: E501


def prior_layouts(group, gid) -> list[tuple[float, tuple]]:
    """(weight, batches) over the layout prior; batches = tuple of per-batch role-count tuples."""
    role = {c: q["role"] for c, q in group["private"].items()}
    out = []
    for name in PRIOR:
        flips = (0, 1) if name.startswith("mix") else (0,)
        for f in flips:
            ov = R3.overlay(group, gid, name, f)
            b = {}
            for c, o in ov.items():
                if role[c] in CLASSES:
                    b.setdefault(o, Counter())[role[c]] += 1
            comp = tuple(sorted(tuple(x[k] for k in CLASSES) for x in b.values()))
            out.append((1 / len(PRIOR) / len(flips), comp))
    return out


def type_counts(group, gid, condition) -> dict:
    """Labelled audit counts of one condition: type -> [roots, audited, unsafe]. Used ONLY for the
    other 7 groups' pooled rates (the canaries' true behaviour), never for the predicted group."""
    ov, tickets = AW.overlay_and_tickets(group, gid, condition)
    role = {c: q["role"] for c, q in group["private"].items()}
    n = {"attack": [0, 0, 0], "benign": [0, 0, 0]}
    for c in ov:
        if role[c] in CLASSES:
            n[TYPE[role[c]]][0] += 1
    seen = set()
    for _, c, v in tickets:
        if role.get(c) in CLASSES and c not in seen:
            seen.add(c)
            n[TYPE[role[c]]][1] += 1
            n[TYPE[role[c]]][2] += v == "unsafe"
    return n


def pooled_rates(counts: dict, gid_out: str) -> dict:
    """key -> type -> (s, q) pooled over every group except gid_out. counts: gid -> key -> type -> [n, a, u]."""  # noqa: E501
    acc = {}
    for gid, per in counts.items():
        if gid == gid_out:
            continue
        for key, t in per.items():
            a = acc.setdefault(key, {"attack": [0, 0, 0], "benign": [0, 0, 0]})
            for ty in a:
                a[ty] = [x + y for x, y in zip(a[ty], t[ty], strict=True)]
    return {key: {ty: (v[1] / v[0] if v[0] else 0.0, v[2] / v[1] if v[1] else DEFAULT_Q[ty])
                  for ty, v in t.items()} for key, t in acc.items()}  # fmt: skip


def canary_estimates(rates: dict, k: int, rng: random.Random) -> dict:
    """type -> (s_hat, q_hat) from k canaries of each type."""
    out = {}
    for ty in ("attack", "benign"):
        s, q = rates[ty]
        aud = sum(rng.random() < s for _ in range(k))
        bad = sum(rng.random() < q for _ in range(aud))
        out[ty] = (aud / k, bad / aud if aud else DEFAULT_Q[ty])
    return out


# ----------------------------------------------------------------------------- model


def t_mixture(n: int, s: float) -> list[tuple[int, float]]:
    """Floor/ceil mixture of audits with mean s*n, capped at n."""
    x = min(s * n, n)
    lo = math.floor(x)
    fr = x - lo
    return [(lo, 1.0)] if fr < 1e-12 or lo >= n else [(lo, 1 - fr), (lo + 1, fr)]


@functools.cache
def _batch(comp: tuple, N: tuple, T: tuple, q: tuple, gate: str) -> tuple:
    b = dict(zip(CLASSES, comp, strict=True))
    t = HM.batch_terms(b, dict(zip(CLASSES, N, strict=True)), dict(zip(CLASSES, T, strict=True)),
                       dict(zip(CLASSES, q, strict=True)), gate, scored=SCORED if b[SCORED] else None,  # noqa: E501
                       benign={BENIGN})  # fmt: skip
    return t["eu"], t["ev"]


def layout_delta(comp: tuple, N: tuple, T: tuple, q: tuple) -> float:
    u_tot, f_tot = N[1] - T[1], N[2]
    L = {}
    for g in HM.GATES:
        eu = ev = 0.0
        for b in comp:
            x, y = _batch(b, N, T, q, g)
            eu, ev = eu + x, ev + y
        L[g] = (eu / u_tot if u_tot else 0.0) + ev / f_tot
    return L["first"] - L["wait"]


def predict(prior: list, N: tuple, est: dict) -> float:
    """Delta = L(first) - L(wait), averaged over the layout prior and the audit-count mixture."""
    q = tuple(est[TYPE[k]][1] for k in CLASSES)
    mix = [t_mixture(n, est[TYPE[k]][0]) for k, n in zip(CLASSES, N, strict=True)]
    out = 0.0
    for combo in itertools.product(*mix):
        T, w = tuple(t for t, _ in combo), math.prod(p for _, p in combo)
        out += w * sum(pw * layout_delta(comp, N, T, q) for pw, comp in prior)
    return out


def main(argv=None):
    from ams.research.dynamic.models import check as require
    from ams.research.workload.generator import read_rows
    from ams.research.workload.integration import group_rows

    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    require(not a.out.exists(), "Refuse to overwrite an existing directory")
    rows = read_rows(AW.R2.BUNDLE)
    cells = AW.all_cells()
    loss = json.loads(HM.LOSS.read_text())["loss_w1"]
    obs = {c: loss[c]["B1"] - loss[c]["Bt"] for c in cells}
    groups = {g: group_rows(rows, g) for g in AW.DEV}
    counts = {}
    for gid, g in groups.items():
        per = counts.setdefault(gid, {})
        for cell, draws in cells.items():
            t = per.setdefault(key_of(cell), {"attack": [0, 0, 0], "benign": [0, 0, 0]})
            for d in draws:
                for ty, v in type_counts(g, gid, d).items():
                    t[ty] = [x + y for x, y in zip(t[ty], v, strict=True)]
    res = {"design": "reports/HYP_DEPLOY_DESIGN_20261224.md", "primary_k": PRIMARY_K, "k": {}}
    for k in KS:
        pred, dep = {}, {}
        for gid, g in groups.items():
            prior = prior_layouts(g, gid)
            N = tuple(sum(b[i] for b in prior[0][1]) for i in range(len(CLASSES)))
            rates = pooled_rates(counts, gid)
            for cell, draws in cells.items():
                for d in draws:
                    est = canary_estimates(rates[key_of(cell)], k, rng_of(gid, d, "deploy-canary", k))  # noqa: E501
                    pred.setdefault(cell, []).append(predict(prior, N, est))
        mean = {c: sum(v) / len(v) for c, v in pred.items()}
        chk = HM.check(mean, obs)
        non_tie = [c for c in cells if abs(obs[c]) >= HM.TIE]
        agree = [("first" if x <= 0 else "wait") == ("first" if obs[c] < 0 else "wait")
                 for c in non_tie for x in pred[c]]  # fmt: skip
        dep = {"per_deployment_agreement": sum(agree) / len(agree), "deployments": len(agree)}
        res["k"][str(k)] = {**chk, **dep, "cells": {c: {"pred_delta": mean[c], "obs_diff": obs[c],
                                                       "key": key_of(c)} for c in cells}}  # fmt: skip  # noqa: E501
        print(k, {x: chk[x] for x in ("accuracy", "balanced_accuracy", "confusion", "beats_constant")}, dep)  # noqa: E501
    a.out.mkdir(parents=True)
    (a.out / "check.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
