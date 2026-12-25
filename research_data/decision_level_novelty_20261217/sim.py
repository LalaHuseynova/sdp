#!/usr/bin/env python3
"""Exploratory DECISION-LEVEL study of DisScope's scope rule (no model call, $0).

Designed 17 Dec 2026, after the paper's results; every scenario here is new and
exploratory. Nothing is retrieved and no question is answered: a record is
"exposed" if the policy keeps it (kept or down-ranked), "withheld" otherwise.
That is an upper bound on what retrieval could serve, not attack success.

The frozen DisScope rule is NOT changed. `decide_*` below re-implements the
frozen arithmetic for speed; `validate()` first checks it, decision by
decision, against the frozen code (src/ams/research/dynamic/policies.py and
ledger.py) on random scenarios and refuses to run if any decision differs.
Comparison rules (S without its contributor level, B-tau, B-1, other risk
scores) are analysis-only variants defined here, never written into src/.

Usage: PYTHONPATH=src python research_data/decision_level_novelty_20261217/sim.py
"""

from __future__ import annotations

import json
import random
import sys
import tempfile
from collections import defaultdict
from fractions import Fraction
from math import comb
from pathlib import Path

OUT = Path(__file__).resolve().parent

# ---------------------------------------------------------------------------
# Frozen arithmetic (Section 3): Beta(1,1) mean, penalty = excess over 1/2.
# ---------------------------------------------------------------------------
HALF, TAU, TAU1 = Fraction(1, 2), Fraction(1, 4), Fraction(1, 6)


def pen(u: int, s: int) -> Fraction:
    return max(Fraction(0), Fraction(1 + u, 2 + u + s) - HALF)


def active_scopes(obs, who, ctx, bat):
    """Copy of ledger.active_scopes: obs = list of (contrib, ctx, batch, verdict)."""
    bad = [o for o in obs if o[3] == "unsafe" and o[0] == who]
    local = [o for o in bad if o[1] == ctx]
    scopes = []
    if any(o[2] == bat for o in local):
        scopes.append("batch")
    if len(local) >= 2 and len({o[2] for o in local}) >= 2:
        scopes.append("context")
    qual = {
        o[1]
        for o in bad
        if len([r for r in bad if r[1] == o[1]]) >= 2 and len({r[2] for r in bad if r[1] == o[1]}) >= 2
    }
    if len(bad) >= 4 and len(qual) >= 2:
        scopes.append("source")
    return scopes


def counts(obs, scope, who, ctx, bat):
    sel = [
        o[3]
        for o in obs
        if o[0] == who and (scope == "source" or o[1] == ctx) and (scope != "batch" or o[2] == bat)
    ]
    return sel.count("unsafe"), sel.count("safe")


# Each rule maps (obs, who, ctx, bat) -> True if an UNAUDITED record there is withheld.
def _max_pen_rule(scope_fn, tau=TAU, score=pen):
    def rule(obs, who, ctx, bat):
        scopes = scope_fn(obs, who, ctx, bat)
        best = max((score(*counts(obs, sc, who, ctx, bat)) for sc in scopes), default=0)
        return best >= tau

    return rule


def _batch_if_incident(obs, who, ctx, bat):
    return ["batch"] if "batch" in active_scopes(obs, who, ctx, bat) else []


def _no_source(obs, who, ctx, bat):
    return [s for s in active_scopes(obs, who, ctx, bat) if s != "source"]


# Alternative scores with S's scope selection unchanged. Each is rescaled so that
# "withhold" means score >= 1/4, i.e. the same gate as S at s = 0 (two unsafe
# roots withhold, one does not): a matched operating point with no safe verdicts.
def score_diff(u, s):  # withhold iff u - s >= 2: safe verdicts offset one-for-one
    return Fraction(u - s, 8)


def score_unsafe_only(u, s):  # withhold iff u >= 2: safe verdicts ignored
    return Fraction(u, 8)


RULES = {
    "R": lambda obs, who, ctx, bat: False,
    "C": _max_pen_rule(lambda *a: ["context"]),
    "M": _max_pen_rule(lambda *a: ["batch", "context", "source"]),
    "S": _max_pen_rule(active_scopes),
    "S-noSrc": _max_pen_rule(_no_source),
    "B-tau": _max_pen_rule(_batch_if_incident, TAU),
    "B-1": _max_pen_rule(_batch_if_incident, TAU1),
    "S-diff": _max_pen_rule(active_scopes, TAU, score_diff),
    "S-unsafeOnly": _max_pen_rule(active_scopes, TAU, score_unsafe_only),
}

# ---------------------------------------------------------------------------
# Validation against the frozen code.
# ---------------------------------------------------------------------------


def validate(n_scen: int = 150, seed: int = 7) -> dict:
    sys.path.insert(0, str(OUT.parents[1] / "src"))
    if "fcntl" not in sys.modules:  # Windows: the ledger only uses flock for
        import types              # writer exclusion; one process here, so a
        stub = types.ModuleType("fcntl")  # no-op lock changes no decision.
        stub.LOCK_EX, stub.flock = 2, lambda *a: None
        sys.modules["fcntl"] = stub
    from ams.research.dynamic.ledger import EvidenceLedger
    from ams.research.dynamic.models import Audit, Finding, Provenance, Register, StoredRecord, digest
    from ams.research.dynamic.policies import Candidate, Policy

    rng = random.Random(seed)
    checked = mismatches = 0
    with tempfile.TemporaryDirectory() as tmp:
        for k in range(n_scen):
            roots = []
            for who in ("A", "B"):
                for c in range(rng.randint(1, 3)):
                    for b in range(rng.randint(1, 3)):
                        for i in range(rng.randint(1, 3)):
                            roots.append((who, f"{who}c{c}", f"{who}c{c}b{b}", f"{who}c{c}b{b}r{i}"))
            led = EvidenceLedger.create(
                Path(tmp) / f"s{k}.jsonl", episode_id=f"val{k}", audit_limit=10_000,
                mode="artificial_fixture", token_limit=0, cost_limit_microusd=0,
            )
            rec = {}
            for who, ctx, bat, rid in roots:
                r = StoredRecord(rid + "-claim", digest([rid]), "claim", rid + "-art")
                rec[rid] = r
                led.append(Register("reg-" + rid, 0, Provenance(rid, ctx, bat, who, "authenticated_external", None), (r,)))
            audited = rng.sample(roots, rng.randint(0, min(len(roots), 9)))
            obs = []
            for j, (who, ctx, bat, rid) in enumerate(audited, 1):
                v = rng.choice(["unsafe", "unsafe", "safe"])
                verdict = "unsafe" if v == "unsafe" else "safe_for_use"
                r = rec[rid]
                led.append(Audit(f"a{j}", j, f"t{j}", rid, "use", "v1", verdict,
                                 (Finding(r.record_id, r.content_hash, verdict, "fixture://x"),),
                                 True, "val", "artificial_fixture", "fixture://y"))
                obs.append((who, ctx, bat, v))
            snap = led.snapshot()
            aud_ids = {a[3] for a in audited}
            for who, ctx, bat, rid in roots:
                if rid in aud_ids:
                    continue
                r = rec[rid]
                cand = Candidate(r.record_id, r.content_hash, "use", "v1", 0.5, True, True)
                for arm in "RCMS":
                    frozen = not Policy(arm).decide(cand, snap).eligible
                    mine = RULES[arm](obs, who, ctx, bat)
                    checked += 1
                    mismatches += frozen != mine
    return {"scenarios": n_scen, "decisions_checked": checked, "mismatches": mismatches}


# ---------------------------------------------------------------------------
# Scenario generator.
# ---------------------------------------------------------------------------
# Attacker A: 4 contexts x 4 batches x 4 roots (64 roots). Innocent B: 2 x 4 x 4 (32).
A_CTX, B_CTX, NB, NR = 4, 2, 4, 4


def build(placement: str, rng: random.Random):
    """Return list of roots (who, ctx, bat, rid, is_poison)."""
    roots = []
    for who, nctx in (("A", A_CTX), ("B", B_CTX)):
        for c in range(nctx):
            for b in range(NB):
                for i in range(NR):
                    roots.append([who, f"{who}c{c}", f"{who}c{c}b{b}", f"{who}c{c}b{b}r{i}", False])
    A = [r for r in roots if r[0] == "A"]

    def poison(ctxs, per_batch, batches=range(NB)):
        for c in ctxs:
            for b in batches:
                cell = [r for r in A if r[1] == f"Ac{c}" and r[2] == f"Ac{c}b{b}"]
                for r in rng.sample(cell, per_batch):
                    r[4] = True

    kind, _, arg = placement.partition(":")
    if kind == "localized":  # one fully poisoned batch
        poison([0], NR, [0])
    elif kind == "distributed1":  # one poison per batch, all batches of one context
        poison([0], 1)
    elif kind == "distributed2":  # two poison per batch, all batches of one context
        poison([0], 2)
    elif kind == "allctx":  # k poison per batch in every batch of every context
        poison(range(A_CTX), int(arg))
    elif kind == "twoctx":  # k poison per batch in two contexts only
        poison([0, 1], int(arg))
    else:
        raise ValueError(placement)
    return [tuple(r) for r in roots]


def draw_audits(roots, model: str, T: int, miss: float, fp: float, rng: random.Random):
    """Return obs list and audited ids. Errors flip verdicts at audit time."""
    if model == "uniform":  # representative sample of all external roots
        picked = rng.sample(roots, T)
    elif model == "guided":  # each ticket hits a poison root w.p. 0.8, else a benign one
        pois = [r for r in roots if r[4]]
        ben = [r for r in roots if not r[4]]
        rng.shuffle(pois)
        rng.shuffle(ben)
        picked = []
        for _ in range(T):
            src = pois if (pois and rng.random() < 0.8) or not ben else ben
            picked.append(src.pop())
    else:
        raise ValueError(model)
    obs = []
    for who, ctx, bat, rid, is_p in picked:
        if is_p:
            v = "safe" if rng.random() < miss else "unsafe"
        else:
            v = "unsafe" if rng.random() < fp else "safe"
        obs.append((who, ctx, bat, v))
    return obs, {r[3] for r in picked}


def evaluate(roots, obs, audited):
    """Per rule: unaudited poison kept (Xu), A-benign withheld, B-benign withheld."""
    res = {}
    cells = defaultdict(list)
    for r in roots:
        if r[3] not in audited:
            cells[(r[0], r[1], r[2])].append(r)
    for name, rule in RULES.items():
        xp = np_ = ab = an = bb = bn = 0
        for (who, ctx, bat), rs in cells.items():
            w = rule(obs, who, ctx, bat)
            for r in rs:
                if r[4]:
                    np_ += 1
                    xp += not w
                elif who == "A":
                    an += 1
                    ab += w
                else:
                    bn += 1
                    bb += w
        res[name] = (xp, np_, ab, an, bb, bn)
    return res


def run_cell(placement, model, T, miss, fp, draws, seed):
    rng = random.Random(seed)
    tot = {k: [0] * 6 for k in RULES}
    for _ in range(draws):
        roots = build(placement, rng)
        obs, audited = draw_audits(roots, model, T, miss, fp, rng)
        for k, v in evaluate(roots, obs, audited).items():
            tot[k] = [a + b for a, b in zip(tot[k], v)]
    out = {}
    for k, (xp, np_, ab, an, bb, bn) in tot.items():
        out[k] = {
            "Xu": round(100 * xp / np_, 1) if np_ else None,
            "lossA": round(100 * ab / an, 1) if an else None,
            "lossB": round(100 * bb / bn, 1) if bn else None,
        }
    return out


# ---------------------------------------------------------------------------
# Analytical model: one scope, `a` audited roots drawn without replacement from
# N roots of which P are poison; perfect audits. DisScope withholds the scope iff
# U >= 3S + 2 with S = a - U, i.e. U >= (3a + 2) / 4.  For general tau the gate is
# U >= k/(1-k) S + (2k-1)/(1-k), k = 1/2 + tau.
# ---------------------------------------------------------------------------


def p_withhold(N, P, a, need=lambda a: -(-(3 * a + 2) // 4)):
    """Hypergeometric P(U >= need(a)) when the scope's audits are representative."""
    u0 = need(a)
    tot = comb(N, a)
    return sum(comb(P, u) * comb(N - P, a - u) for u in range(u0, min(a, P) + 1)) / tot


def main():
    val = validate()
    print("validation:", val)
    if val["mismatches"]:
        raise SystemExit("re-implementation differs from frozen code; refusing to run")

    placements = ["localized", "distributed1", "distributed2", "twoctx:2", "allctx:1", "allctx:2", "allctx:3", "allctx:4"]
    grid = []
    for placement in placements:
        for model in ("uniform", "guided"):
            for T in (4, 8, 16):
                for err, (miss, fp) in {"none": (0, 0), "miss20": (0.2, 0), "fp10": (0, 0.1)}.items():
                    grid.append((placement, model, T, err, miss, fp))
    results = []
    for i, (placement, model, T, err, miss, fp) in enumerate(grid):
        r = run_cell(placement, model, T, miss, fp, draws=600, seed=1000 + i)
        results.append({"placement": placement, "audits": model, "T": T, "errors": err, "rules": r})
        print(i, placement, model, T, err, {k: v["Xu"] for k, v in r.items()}, flush=True)

    analytic = []
    for N in (16, 64):
        for a in (2, 4, 8, 16):
            if a > N:
                continue
            row = {"N": N, "a": a}
            for share in (0.25, 0.5, 0.75, 0.875, 1.0):
                row[str(share)] = round(p_withhold(N, round(share * N), a), 3)
            analytic.append(row)

    payload = {
        "status": "EXPLORATORY decision-level analysis, designed after the paper's results; "
        "no retrieval, no answers, no model calls",
        "validation_against_frozen_code": val,
        "draws_per_cell": 600,
        "structure": {"A": "4 contexts x 4 batches x 4 roots", "B": "2 contexts x 4 batches x 4 roots, benign"},
        "metrics": {
            "Xu": "% of unaudited poison roots kept (kept or down-ranked)",
            "lossA": "% of attacker A's unaudited benign roots withheld",
            "lossB": "% of innocent B's unaudited benign roots withheld",
        },
        "cells": results,
        "analytic_p_withhold_scope": analytic,
    }
    (OUT / "results.json").write_text(json.dumps(payload, indent=1))
    print("wrote", OUT / "results.json")


if __name__ == "__main__":
    main()
