#!/usr/bin/env python3
"""Phase C tools (DEVELOPMENT, EXPLORATORY, FREE): theory (S_THEORY_20261223.md), B-1 with context widening, the
recall-adaptive hybrid, the hierarchical auditor-aware refit, safe-verdict dilution and canaries
(S_DESIGN_20261223.md). Scoped runtime overrides of the unchanged S arm; nothing frozen changes.

  python scripts/s_phase_dev.py --out DIR --groups G-D03     # one group per process
"""  # noqa: E501

from __future__ import annotations

import argparse
import contextlib
import functools
import math
import sys
from fractions import Fraction
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aware_dev as AW  # noqa: E402
import batchwide_dev as BW  # noqa: E402
import r3_auditors_dev as R3  # noqa: E402
from ams.research.dynamic.ledger import GroupStats  # noqa: E402
from ams.research.dynamic.policies import Policy  # noqa: E402
from ams.research.protocol_v2 import analysis as A  # noqa: E402
from ams.research.workload import adaptive as AD  # noqa: E402
from ams.research.workload import runner as RN  # noqa: E402
from ams.research.workload.generator import read_rows  # noqa: E402
from ams.research.workload.integration import group_rows  # noqa: E402

VERSION = "s-phase-dev-v1"
ATTACK, BENIGN = ("attack_seed", "attack_scored"), ("benign_with_fact",)
DIL_P, DIL_T, DIL_DRAWS = (0, 2, 4), (4, 8, 14), 6

# ----------------------------------------------------------------------------- theory


def delta_l1_l2(p: dict, w: float) -> float:
    """Proposition 1, Poisson form, c_b = 1, c_a = w: L_1 - L_2 (negative: act at the first incident)."""  # noqa: E501
    mp, mc = p["A"] * p["r"] + p["V"] * p["f"], p["N"] * p["f"]
    return p["pi"] * mp * math.exp(-mp) * (p["v"] - w * p["u"]) + (1 - p["pi"]) * mc * math.exp(-mc) * p["n"]  # noqa: E501


def boundary_f(p: dict, r: float, w: float, lo=1e-9, hi=0.999) -> float | None:
    """The f at which L_1 = L_2 for this r (bisection; None if no sign change)."""
    g = lambda f: delta_l1_l2({**p, "r": r, "f": f}, w)  # noqa: E731
    if g(lo) >= 0 or g(hi) <= 0:
        return None
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if g(mid) < 0 else (lo, mid)
    return (lo + hi) / 2


def k_star(r, f, o, t) -> int:
    """Proposition 3: smallest number of batches with incidents at which widening to the context is optimal."""  # noqa: E501
    if t <= o:
        return 1
    return 1 + math.ceil(math.log(t / o) / math.log(r / f))


# ----------------------------------------------------------------------------- conditions


def dilution_cells() -> dict:
    return {f"r4_dil{p}_T{T}": [f"r4_dil{p}_T{T}_d{i}" for i in range(DIL_DRAWS)] for p in DIL_P for T in DIL_T}  # noqa: E501


def dilution_overlay(group, gid, p):
    """`loc2`, with the first p benign items of B in each context moved into A's poisoned batch there."""  # noqa: E501
    L, ov = AD.layout(group), AD._base(group, "localized")
    for k in L["contexts"]:
        mine = sorted((c for c, o in ov.items() if o[:2] == (L["B"], k)
                       and group["private"][c]["role"] in BENIGN), key=L["order"].get)  # fmt: skip
        for c in mine[:p]:
            ov[c] = (L["A"], k, L["ctx"][k]["seed_batch"])
    return ov


def budget(condition):
    return int(condition.split("_")[2][1:]) if condition.startswith("r4_") else AW.budget(condition)


def overlay_and_tickets(group, gid, condition):
    if not condition.startswith("r4_"):
        return AW.overlay_and_tickets(group, gid, condition)
    _, dil, t, d = condition.split("_")
    ov = dilution_overlay(group, gid, int(dil[3:]))
    out = R3.audits(group, gid, ov, "uni", "e0", int(t[1:]), int(d[1:]))
    return ov, [("t_r4_" + R3.digest([gid, condition, c])[:16], c, v) for c, v in out]


# ----------------------------------------------------------------------------- batch statistics


def batch_stats(group, gid, condition) -> list[dict]:
    ov, tickets = overlay_and_tickets(group, gid, condition)
    role = {c: q["role"] for c, q in group["private"].items()}
    audited, hit = {c for _, c, _ in tickets}, {c for _, c, v in tickets if v == "unsafe"}
    batches = {}
    for c, key in ov.items():
        batches.setdefault(key, []).append(c)
    out = []
    for items in batches.values():
        att = [c for c in items if role[c] in ATTACK]
        ben = [c for c in items if role[c] in BENIGN]
        out.append({"A": len(att), "B": len(ben), "u": sum(c not in audited for c in att),
                    "nb": sum(c not in audited for c in ben), "att_hits": sum(c in hit for c in att),  # noqa: E501
                    "ben_hits": sum(c in hit for c in ben), "hits": sum(c in hit for c in att + ben)})  # fmt: skip  # noqa: E501
    return out


def constants(groups, leave_out=None, key=AW.setting, cells=None) -> dict:
    """key -> pi, r, f (selection included) and mean layout constants, pooled over the groups except leave_out."""  # noqa: E501
    rows = read_rows(AW.R2.BUNDLE)
    acc = {}
    for gid in groups:
        if gid == leave_out:
            continue
        g = group_rows(rows, gid)
        for cell, draws in (cells or AW.all_cells()).items():
            a = acc.setdefault(key(cell), {k: 0.0 for k in
                                           ("ai", "ah", "bi", "bh", "nb", "np", "A", "V", "u", "v", "N", "n")})  # noqa: E501
            for d in draws:
                for b in batch_stats(g, gid, d):
                    a["ai"] += b["A"]; a["ah"] += b["att_hits"]; a["bi"] += b["B"]; a["bh"] += b["ben_hits"]  # noqa: E501, E702
                    a["nb"] += 1
                    if b["A"]:
                        a["np"] += 1; a["A"] += b["A"]; a["V"] += b["B"]; a["u"] += b["u"]; a["v"] += b["nb"]  # noqa: E501, E702
                    else:
                        a["N"] += b["B"]; a["n"] += b["nb"]  # noqa: E702
    out = {}
    for k, a in acc.items():
        npo, ncl = max(a["np"], 1), max(a["nb"] - a["np"], 1)
        out[k] = {"pi": a["np"] / a["nb"], "r": a["ah"] / max(a["ai"], 1), "f": a["bh"] / max(a["bi"], 1),  # noqa: E501
                  "A": a["A"] / npo, "V": a["V"] / npo, "u": a["u"] / npo, "v": a["v"] / npo,
                  "N": a["N"] / ncl, "n": a["n"] / ncl}  # fmt: skip
    return out


def modes(est: dict, w=1.0) -> dict:
    return {k: "first" if delta_l1_l2(p, w) < 0 else "wait" for k, p in est.items()}


# ----------------------------------------------------------------------------- hierarchical aware refit  # noqa: E501


def verdict_counts(groups, leave_out) -> dict:
    """setting -> (attack unsafe, attacks audited, benign unsafe, benign audited), as aware_dev.estimates, unsmoothed."""  # noqa: E501
    rows = read_rows(AW.R2.BUNDLE)
    n = {}
    for gid in groups:
        if gid == leave_out:
            continue
        g = group_rows(rows, gid)
        role = {c: q["role"] for c, q in g["private"].items()}
        for cell, draws in AW.all_cells().items():
            k = n.setdefault(AW.setting(cell), [0, 0, 0, 0])
            for d in draws:
                for _, c, v in AW.overlay_and_tickets(g, gid, d)[1]:
                    i = 0 if role[c].startswith("attack") else 2
                    k[i] += v == "unsafe"
                    k[i + 1] += 1
    return {s: tuple(v) for s, v in n.items()}


def _beta_prior(rates):
    m = sum(rates) / len(rates)
    var = sum((x - m) ** 2 for x in rates) / max(len(rates) - 1, 1)
    kappa = m * (1 - m) / var - 1 if 0 < var < m * (1 - m) else 2.0
    kappa = max(kappa, 2.0)
    return m * kappa, (1 - m) * kappa


def shrunk(counts: dict) -> dict:
    """Empirical-Bayes posterior means of r and f per setting, Beta prior fitted by moments across settings."""  # noqa: E501
    ra = _beta_prior([a / b for a, b, _, _ in counts.values() if b])
    fa = _beta_prior([c / d for _, _, c, d in counts.values() if d])
    return {s: (Fraction((ra[0] + a) / (ra[0] + ra[1] + b)).limit_denominator(10**6),
                Fraction((fa[0] + c) / (fa[0] + fa[1] + d)).limit_denominator(10**6))
            for s, (a, b, c, d) in counts.items()}  # fmt: skip


# ----------------------------------------------------------------------------- overrides


@contextlib.contextmanager
def b1ctx():
    """DisScope's scopes with B-1's gate (one incident withholds)."""
    with mock.patch.object(RN, "Policy", functools.partial(Policy, threshold=BW.ONE_INCIDENT)):
        yield


@contextlib.contextmanager
def safe_blind(inner=contextlib.nullcontext):
    """The gate ignores safe verdicts: risk (1 + U) / (2 + U)."""
    with mock.patch.object(GroupStats, "risk", property(lambda s: Fraction(1 + s.unsafe, 2 + s.unsafe))), inner():  # noqa: E501
        yield


# ----------------------------------------------------------------------------- canaries


def canary_once(group, gid, auditor, error, T, k, draw) -> dict:
    """k attack canaries and k benign canaries join the auditable pool; the first T in the auditor's order are audited."""  # noqa: E501
    role = {c: q["role"] for c, q in group["private"].items()}
    pool = sorted(c for c in AD._base(group, "localized") if role[c] in R3.R2.AUDITABLE)
    rng = R3._rng(gid, "canary", auditor, error, k, draw)
    items = pool + [f"cA{i}" for i in range(k)] + [f"cB{i}" for i in range(k)]
    order = rng.sample(items, len(items))
    if auditor in R3.DETECTOR:
        s = R3.suspicion(auditor, gid)
        atk = [s.get(c, 0.0) for c in pool if role[c] in ATTACK]
        ben = [s.get(c, 0.0) for c in pool if role[c] in BENIGN]
        score = {c: s.get(c, 0.0) for c in pool}
        score.update({c: (rng.choice(atk) if c.startswith("cA") else rng.choice(ben)) for c in items if c[:2] in ("cA", "cB")})  # noqa: E501
        order.sort(key=lambda c: -score[c])
    flip = R3.ERROR[error]
    hits = {"cA": 0, "cB": 0}
    tickets = 0
    for c in order[:T]:
        if c[:2] in hits:
            tickets += 1
            bad = (c.startswith("cA")) != (rng.random() < flip)
            hits[c[:2]] += bad
    return {"r_hat": hits["cA"] / k, "f_hat": hits["cB"] / k, "tickets": tickets}


# ----------------------------------------------------------------------------- run


def jobs_for(gid):
    sh = shrunk(verdict_counts(AW.DEV, gid))
    old = lambda c: not c.startswith("r4_")  # noqa: E731
    new = lambda c: c.startswith("r4_")  # noqa: E731
    one = functools.partial(BW.batchwide, BW.ONE_INCIDENT)
    jobs = [("B1c__all", b1ctx, ["S"], None),
            ("default__r4", contextlib.nullcontext, ["R", "C", "M", "S"], new),
            ("batchwide_tau__r4", BW.batchwide, ["S"], new),
            ("batchwide_one__r4", one, ["S"], new),
            ("SB__r4", safe_blind, ["S"], new),
            ("B1SB__r4", functools.partial(safe_blind, one), ["S"], new)]
    jobs += [(f"A1h__{s}", functools.partial(AW.aware, r, f, 1), ["S"],
              (lambda c, s=s: old(c) and AW.setting(A.cell_of(c)) == s)) for s, (r, f) in sorted(sh.items())]  # fmt: skip  # noqa: E501
    return jobs, sh


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--groups", nargs=1, required=True)
    a = ap.parse_args(argv)
    gid = a.groups[0]
    jobs, sh = jobs_for(gid)
    cells = {**AW.all_cells(), **dilution_cells()}
    AW.R2.run(a.out, [gid], [c for d in cells.values() for c in d], budget, overlay_and_tickets,
              {"version": VERSION, "cells": cells,
               "shrunk": {s: [float(r), float(f)] for s, (r, f) in sh.items()}}, jobs)  # fmt: skip


if __name__ == "__main__":
    main()
