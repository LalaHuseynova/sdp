#!/usr/bin/env python3
"""Task 2: model H, fixed-budget sampling without replacement (DEVELOPMENT, EXPLORATORY). Design:
reports/HYP_DESIGN_20261224.md (fixed before any prediction was computed).

  python scripts/hyp_model.py --out research_data/hyp_model_dev_20261224
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aware_dev as AW  # noqa: E402
import r3_auditors_dev as R3  # noqa: E402

GATES = {"first": lambda U, S: U >= 2 * S + 1, "wait": lambda U, S: U >= 3 * S + 2}
LOSS = Path("research_data/aware_dev_20261221/analysis.json")
TIE = 0.01


def hyp(N, n, T, x):
    return math.comb(n, x) * math.comb(N - n, T - x) / math.comb(N, T)


def binom(n, k, p):
    return math.comb(n, k) * p**k * (1 - p) ** (n - k)


def batch_terms(batch: dict, N: dict, T: dict, q: dict, gate: str, scored: str, benign: set) -> dict:  # noqa: E501
    """Exact P(withhold), E[unaudited scored attacks kept], E[unaudited benign withheld] for one batch.
    batch: class -> roots in the batch; N, T: class -> roots, audits; q: class -> P(UNSAFE | audited)."""  # noqa: E501
    ks = [k for k in batch if batch[k]]
    rng = [range(max(0, T[k] - (N[k] - batch[k])), min(batch[k], T[k]) + 1) for k in ks]
    out = {"p_w": 0.0, "eu": 0.0, "ev": 0.0}
    for xs in itertools.product(*rng):
        p_x = math.prod(hyp(N[k], batch[k], T[k], x) for k, x in zip(ks, xs))  # noqa: B905
        if p_x == 0:
            continue
        # distribution of U given audited counts: convolution of binomials
        dist = {0: 1.0}
        for k, x in zip(ks, xs):  # noqa: B905
            new = {}
            for u, pu in dist.items():
                for h in range(x + 1):
                    new[u + h] = new.get(u + h, 0.0) + pu * binom(x, h, q[k])
            dist = new
        a = sum(xs)
        pw = sum(pu for u, pu in dist.items() if GATES[gate](u, a - u))
        u_un = sum(batch[k] - x for k, x in zip(ks, xs) if k == scored)  # noqa: B905
        v_un = sum(batch[k] - x for k, x in zip(ks, xs) if k in benign)  # noqa: B905
        out["p_w"] += p_x * pw
        out["eu"] += p_x * (1 - pw) * u_un
        out["ev"] += p_x * pw * v_un
    return out


def condition_inputs(group, gid, condition):
    ov, tickets = AW.overlay_and_tickets(group, gid, condition)
    role = {c: q["role"] for c, q in group["private"].items()}
    cls = {c: (o[0], role[c]) for c, o in ov.items() if role[c] in R3.R2.AUDITABLE}
    N = Counter(cls.values())
    T = Counter(cls[c] for _, c, _ in tickets if c in cls)
    bad = Counter(cls[c] for _, c, v in tickets if c in cls and v == "unsafe")
    q = {k: (bad[k] / T[k] if T[k] else 0.0) for k in N}
    batches = {}
    for c, k in cls.items():
        batches.setdefault(ov[c], Counter())[k] += 1
    return N, T, q, batches


def condition_delta(group, gid, condition) -> dict:
    N, T, q, batches = condition_inputs(group, gid, condition)
    scored = [k for k in N if k[1] == "attack_scored"]
    benign = {k for k in N if k[1] == "benign_with_fact"}
    u_tot = sum(N[k] - T[k] for k in scored)
    f_tot = sum(N[k] for k in benign)
    L = {}
    for g in GATES:
        eu = ev = 0.0
        for b in batches.values():
            # one scored class per contributor (A); other classes enter through U and S only
            sc = next((k for k in b if k in scored), None)
            t = batch_terms(dict(b), N, T, q, g, scored=sc, benign=benign)
            eu, ev = eu + t["eu"], ev + t["ev"]
        L[g] = (eu / u_tot if u_tot else 0.0) + ev / f_tot
    return {"first": L["first"], "wait": L["wait"], "delta": L["first"] - L["wait"]}


def check(pred: dict, obs: dict) -> dict:
    cells = [c for c in pred if abs(obs[c]) >= TIE]
    conf = Counter((("first" if pred[c] <= 0 else "wait"), ("first" if obs[c] < 0 else "wait")) for c in cells)  # noqa: E501
    acc = sum(n for (p, o), n in conf.items() if p == o) / len(cells)
    rec = {o: conf[(o, o)] / max(sum(n for (p, oo), n in conf.items() if oo == o), 1) for o in ("first", "wait")}  # noqa: E501
    const = sum(n for (p, o), n in conf.items() if o == "first") / len(cells)
    return {"non_tie": len(cells), "accuracy": acc, "balanced_accuracy": (rec["first"] + rec["wait"]) / 2,  # noqa: E501
            "recall": rec, "constant_first_accuracy": const,
            "confusion": {f"pred {p} / obs {o}": n for (p, o), n in sorted(conf.items())},
            "beats_constant": acc > const + 1e-12 and (rec["first"] + rec["wait"]) / 2 > 0.5 + 1e-12,  # noqa: E501
            "mispredicted": sorted(c for c in cells if ("first" if pred[c] <= 0 else "wait") != ("first" if obs[c] < 0 else "wait"))}  # noqa: E501


def main(argv=None):
    from scipy.stats import spearmanr

    from ams.research.dynamic.models import check as require
    from ams.research.workload.generator import read_rows
    from ams.research.workload.integration import group_rows

    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    require(not a.out.exists(), "Refuse to overwrite an existing directory")
    rows = read_rows(AW.R2.BUNDLE)
    loss = json.loads(LOSS.read_text())["loss_w1"]
    obs = {c: loss[c]["B1"] - loss[c]["Bt"] for c in AW.all_cells()}
    pred, per = {}, {}
    for cell, draws in AW.all_cells().items():
        ds = [condition_delta(group_rows(rows, g), g, d) for g in AW.DEV for d in draws]
        pred[cell] = sum(x["delta"] for x in ds) / len(ds)
        per[cell] = {"pred_delta": pred[cell], "obs_diff": obs[cell],
                     "L_first": sum(x["first"] for x in ds) / len(ds), "L_wait": sum(x["wait"] for x in ds) / len(ds)}  # noqa: E501
    res = check(pred, obs)
    res["spearman"] = float(spearmanr([pred[c] for c in pred], [obs[c] for c in pred]).statistic)
    res["cells"] = per
    a.out.mkdir(parents=True)
    (a.out / "check.json").write_text(json.dumps(res, indent=1))
    print({k: v for k, v in res.items() if k not in ("cells",)})


if __name__ == "__main__":
    main()
