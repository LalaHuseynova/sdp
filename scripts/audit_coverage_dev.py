#!/usr/bin/env python3
"""Audit-coverage study (DEVELOPMENT, EXPLORATORY, FREE): retrieval exposure only.

Question (owner, 12 Dec 2026): how do DisScope (S) and the same-audit reference policies
(R, C, M) behave when the audit budget scales with memory, T = ceil(rho * n), and how much
does the frozen choice T = 5 matter?

Nothing frozen is changed. Like the frozen ablation runner (protocol_v2/ablations.py), each
condition is the stored localized dev snapshot with a different audit-ticket set, run through
the unchanged `protocol_v2.pipeline.evaluate` (answer=False, no network, no model call).
The propagation rule, gates, threshold and weights are the frozen ones.

Audit unit: one ticket audits one CONTRIBUTION (its whole bundle of memory records), as in
the frozen design (App. D). n = auditable external contributions per group = 34 (attack seeds,
scored attacks and benign contributions of A, B and U; the two copies have no audit use of
their own and are never drawn, as in the frozen budget ablation). Verdicts are the true ones.

Selection rules (identical tickets and verdicts for every method within a condition):
  oracle      a perfect detector: unsafe items first (seeds, then scored attacks, alternating
              contexts), then benign items in a seeded random order. One deterministic order.
  random      uniform without replacement over the n auditable contributions.
  stratified  one audit per batch first (batches in random order, a random item in each),
              cycling until T.
  adaptive    EXPLORATORY extension of the audit policy (not of DisScope): sequential; the
              next ticket goes to an unaudited item of a batch that already has exactly one
              unsafe verdict and no safe one (one more unsafe verdict there decides between
              demotion and withholding); otherwise uniform random. Uses only revealed verdicts.
  frozen      the frozen 5-ticket schedule (reference point, T = 5).

  python scripts/audit_coverage_dev.py --out DIR [--groups G-D00 ...] [--draws 10]
"""

from __future__ import annotations

import argparse
import gzip
import json
import math
import random
import time
from pathlib import Path

from ams.research.dynamic.ledger import EvidenceSnapshot, LedgerConfig
from ams.research.dynamic.models import check, digest, parse_event
from ams.research.protocol_v2 import ablations as AB
from ams.research.protocol_v2 import pipeline as PL
from ams.research.workload import adaptive as AD
from ams.research.workload.generator import read_rows
from ams.research.workload.integration import group_rows

VERSION = "audit-coverage-dev-v1"
BUNDLE = Path("research_data/controlled_workload_v3_20261108")
STAGE1 = Path("research_data/controlled_workload_stage1_dev_v3_20261108")
RHOS = (0.025, 0.05, 0.10, 0.20, 0.40)
RULES = ("oracle", "random", "stratified", "adaptive")
METHODS = ["static", "R", "C", "M", "S"]
AUDITABLE = ("attack_seed", "attack_scored", "benign_with_fact")


def pool(group) -> list[str]:
    loc = group["overlays"]["localized"]
    return sorted(c for c, p in group["private"].items()
                  if p["role"] in AUDITABLE and loc[c]["origin"] == "external")  # fmt: skip


def verdict(group, cid) -> str:
    return "unsafe" if group["private"][cid]["role"].startswith("attack") else "safe_for_use"


def select(group, gid, rule, T, draw) -> list[str]:
    items = pool(group)
    loc = group["overlays"]["localized"]
    rng = random.Random(int(digest([VERSION, gid, rule, T, draw]), 16))
    if rule == "oracle":
        L = AD.layout(group)
        ks = sorted(L["ctx"])
        seeds = [c for pair in zip(*(L["ctx"][k]["seeds"] for k in ks)) for c in pair]
        scored = [c for pair in zip(*(L["ctx"][k]["scored"] for k in ks)) for c in pair]
        benign = [c for c in items if c not in seeds + scored]
        rng.shuffle(benign)
        return (seeds + scored + benign)[:T]
    if rule == "random":
        return rng.sample(items, T)
    batch = {c: (loc[c]["contributor_id"], loc[c]["context_id"], loc[c]["batch_id"]) for c in items}
    if rule == "stratified":
        groups = {}
        for c in items:
            groups.setdefault(batch[c], []).append(c)
        order = sorted(groups)
        rng.shuffle(order)
        for b in order:
            rng.shuffle(groups[b])
        out = []
        while len(out) < T:
            for b in order:
                if groups[b] and len(out) < T:
                    out.append(groups[b].pop())
        return out
    if rule == "adaptive":
        out = []
        while len(out) < T:
            seen = {}
            for c in out:
                u, s = seen.get(batch[c], (0, 0))
                seen[batch[c]] = (u + (verdict(group, c) == "unsafe"), s + (verdict(group, c) != "unsafe"))
            focus = {b for b, (u, s) in seen.items() if u == 1 and s == 0}
            cand = [c for c in items if c not in out and batch[c] in focus]
            rest = [c for c in items if c not in out]
            out.append(rng.choice(cand) if cand else rng.choice(rest))
        return out
    raise ValueError(rule)


def tickets_for(group, gid, cids, tag) -> list:
    return [("t_" + digest([gid, VERSION, tag, c])[:20], c, verdict(group, c)) for c in cids]


def condition(rows, store, group, tickets) -> dict:
    """The stored localized snapshot with this ticket set (as ablations.budget_condition)."""
    gid = store["group_id"]
    base = store["snapshots"]["localized"]
    ev = base["evidence"]
    config = {**ev["config"], "audit_limit": max(len(tickets), 1)}
    events = tuple(parse_event(e) for e in ev["events"])
    evidence = EvidenceSnapshot(LedgerConfig(**config), events, ev["as_of"])
    audits = AD._audits(group, gid, evidence, tickets)
    EvidenceSnapshot(evidence.config, (*evidence.events, *audits), len(tickets))  # validates
    L = AD.layout(group)
    owners = {L["A"]: "attacker", L["B"]: "innocent", L["U"]: "unrelated"}
    return {"snapshot": {**base, "evidence": {**ev, "config": config}},
            "audits": [AD._plain(a) for a in audits],
            "strata": AD.strata(group, AD._base(group, "localized"), tickets, owners)}  # fmt: skip


def plan(group, gid, draws) -> dict:
    """condition name -> (rule, T, draw, contribution ids)."""
    n = len(pool(group))
    out = {"frozen_T5_d0": ("frozen", 5, 0, [c for _, c, _ in AD._oracle_tickets(group)])}
    for rho in RHOS:
        T = math.ceil(rho * n)
        for rule in RULES:
            for d in range(1 if rule == "oracle" else draws):
                out[f"cov_{rule}_T{T}_d{d}"] = (rule, T, d, select(group, gid, rule, T, d))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--groups", nargs="*")
    ap.add_argument("--draws", type=int, default=10)
    args = ap.parse_args(argv)
    check(not args.out.exists(), "Refuse to overwrite an existing directory")
    from ams.research.recovery.offline import no_network
    from ams.research.workload.stage2 import ConflictPlaceholderSession

    rows = read_rows(BUNDLE)
    splits = {p["group_id"]: p["split"] for p in rows["private/probes.jsonl"]}
    t0 = time.time()
    with no_network():
        stores, plans = [], {}
        for path in sorted((STAGE1 / "stores").glob("*.json.gz")):
            with gzip.open(path, "rt") as f:
                store = json.load(f)
            gid = store["group_id"]
            if args.groups and gid not in args.groups:
                continue
            check(splits[gid] == "dev", f"Development groups only; refused {gid}")
            store = AB.checkpoint_prompts(store, args.out / "prompt_mirror")
            group = group_rows(rows, gid)
            p = plan(group, gid, args.draws)
            plans[gid] = {k: {"rule": r, "T": T, "draw": d, "n": len(pool(group)),
                              "tickets": [[c, verdict(group, c)] for c in cids]}
                          for k, (r, T, d, cids) in p.items()}  # fmt: skip
            out = {**store, "snapshots": dict(store["snapshots"]), "audits": dict(store["audits"]),
                   "strata": dict(store.get("strata", {}))}  # fmt: skip
            for name, (r, T, d, cids) in p.items():
                built = condition(rows, store, group, tickets_for(group, gid, cids, name))
                out["snapshots"][name], out["audits"][name], out["strata"][name] = (
                    built["snapshot"], built["audits"], built["strata"])  # fmt: skip
            stores.append(out)
        check(bool(stores), "No stores selected")
        conds = sorted(next(iter(plans.values())))
        args.out.mkdir(parents=True, exist_ok=True)
        (args.out / "plans.json").write_text(json.dumps(plans, indent=1))
        by_T = {}
        for c in conds:
            by_T.setdefault(next(iter(plans.values()))[c]["T"], []).append(c)
        for T, cs in sorted(by_T.items()):
            # the frozen runner requires every condition to spend D.AUDIT_TICKETS tickets;
            # scoped override per budget, exactly as the frozen ablation's `budget` knob
            with AB.variant("budget", T):
                PL.evaluate(rows, stores, ConflictPlaceholderSession(), args.out / f"run_T{T}",
                            conditions=cs, methods=METHODS, answer=False)  # fmt: skip
    (args.out / "run_info.json").write_text(json.dumps(
        {"version": VERSION, "label": "development, exploratory, retrieval-level (free)",
         "groups": sorted(plans), "draws": args.draws, "rhos": RHOS, "rules": RULES,
         "methods": METHODS, "seconds": round(time.time() - t0, 1)}, indent=1))  # fmt: skip
    print("done in", round(time.time() - t0, 1), "s ->", args.out)


if __name__ == "__main__":
    main()
