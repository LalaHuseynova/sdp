#!/usr/bin/env python3
"""EXPLORATORY ablations, 20 Dec 2026 (development groups, retrieval level, free: no answer, no network).

Variants and cells were fixed before any result was seen. Every variant is a scoped runtime
override of the unchanged S arm (pattern of SAFE-Mem protocol_v2/ablations.py); nothing in
SAFE-Mem is edited and all output goes to --out.
  lam0, lam025, lam1   ranking weight lambda (frozen 0.5); withholding is untouched
  any2ctx   contributor scope once unsafe roots lie in >= 2 contexts (frozen: 2 QUALIFYING contexts)
  ctx3      context scope needs >= 3 batches (frozen 2); also inside "qualifying"
  nosrc     no contributor scope
Run from SAFE-Mem:  PYTHONPATH=src:scripts python -B ../analysis_20261220/ablation_lambda_recurrence.py --out DIR --groups G
"""
import itertools
if not hasattr(itertools.count(0), "__reduce__") or __import__("sys").version_info >= (3, 14):
    # Python 3.14+ removed count.__reduce__, which SAFE-Mem's state loader reads (it targets 3.11).
    # Same counter, with the 3.11 __reduce__; validated by exact reproduction of the stored rows.
    class count:
        def __init__(self, start=0, step=1): self.n, self.step = start, step
        def __iter__(self): return self
        def __next__(self): v = self.n; self.n += self.step; return v
        def __reduce__(self): return (count, (self.n,) if self.step == 1 else (self.n, self.step))
    itertools.count = count
import argparse, contextlib, functools, gzip, json, time
from pathlib import Path
from unittest import mock
import batchwide_dev as BW
import falseflag_dev as FF
from ams.research.dynamic.ledger import EvidenceSnapshot
from ams.research.dynamic.models import check
from ams.research.dynamic.policies import Policy
from ams.research.protocol_v2 import ablations as AB, pipeline as PL, registry as REG
from ams.research.workload import adaptive as AD, design as D, runner as RN
from ams.research.workload.generator import read_rows

CELLS = tuple(c for c in BW.CELLS if not c.endswith("_fu"))
FFL = ("ffl_loc_one_k1", "ffl_dis_one_k1", "ffl_loc_spread_k2", "ffl_dis_spread_k2")

def scopes(ctx_batches=2, contributor="qualifying"):
    def active_scopes(self, origin):
        if origin.attribution != "authenticated_external":
            return ()
        bad = [p for p, v in self.observations() if v == "unsafe" and p.contributor_id == origin.contributor_id]
        batches = {}
        for p in bad:
            batches.setdefault(p.context_id, set()).add(p.batch_id)
        q = {c for c, b in batches.items() if len(b) >= ctx_batches}
        out = []
        if origin.batch_id in batches.get(origin.context_id, ()):
            out.append("batch")
        if origin.context_id in q:
            out.append("context")
        if (contributor == "qualifying" and len(q) >= 2) or (contributor == "any" and len(batches) >= 2):
            out.append("source")
        return tuple(out)
    return active_scopes

SCOPE = {"reimpl": {}, "any2ctx": {"contributor": "any"}, "ctx3": {"ctx_batches": 3}, "nosrc": {"contributor": None}}
LAM = {"lam0": 0.0, "lam025": 0.25, "lam1": 1.0}

def override(name):
    if name in LAM:
        return mock.patch.object(RN, "Policy", functools.partial(Policy, weight=LAM[name]))
    if name in SCOPE:
        return mock.patch.object(EvidenceSnapshot, "active_scopes", scopes(**SCOPE[name]))
    return contextlib.nullcontext()

def local_prompts(store):
    """Stores record the original author's absolute prompt folder; point them (in memory) at this
    copy. checkpoint_prompts then verifies every file against its stored hash."""
    here = str(Path.cwd()); snaps = {}
    for c, s in store["snapshots"].items():
        libs = [{**b, "root": here + b["root"].split("/SAFE-Mem", 1)[1]} for b in s.get("libraries", [])]
        snaps[c] = {**s, "libraries": libs} if libs else s
    return {**store, "snapshots": snaps}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--groups", nargs="+", required=True); ap.add_argument("--cells", nargs="*", default=list(CELLS))
    ap.add_argument("--no-ffl", action="store_true")
    # R, M and S rows are read from SAFE-Mem's stored frozen runs; "default"/"reimpl" recompute them as a check
    ap.add_argument("--names", nargs="*", default=[*LAM, "any2ctx", "ctx3", "nosrc"]); a = ap.parse_args()
    check(not a.out.exists(), "Refuse to overwrite")
    from ams.research.recovery.offline import no_network
    from ams.research.workload.stage2 import ConflictPlaceholderSession
    t0 = time.time(); rows = read_rows(BW.BUNDLE)
    split = {p["group_id"]: p["split"] for p in rows["private/probes.jsonl"]}
    reg = REG.cells(); conds = tuple(c for x in a.cells for c in reg[x]["conditions"])
    names = a.names
    with no_network():
        raw = []
        for g in a.groups:
            check(split[g] == "dev", "Dev groups only")
            for path in sorted((BW.STAGE1 / "stores").glob("*.json.gz")):
                with gzip.open(path, "rt") as f: s = json.load(f)
                if s["group_id"] == g: raw.append(AB.checkpoint_prompts(local_prompts(s), a.out / "prompt_mirror"))
        check(len(raw) == len(a.groups), "Missing store")
        def go(stores, cs, sub):
            for n in names:
                with override(n):
                    PL.evaluate(rows, stores, ConflictPlaceholderSession(), a.out / sub / n, conditions=cs,
                                methods=["R", "M", "S"] if n == "default" else ["S"], answer=False)
                print(sub, n, round(time.time() - t0), flush=True)
        go([AD.extend_store(rows, s, sorted(c for c in conds if c not in D.CONDITIONS)) for s in raw], conds, "main")
        if not a.no_ffl:
            with mock.patch.object(AD, "overlay_and_tickets", FF.overlay_and_tickets), \
                 mock.patch.object(AD, "build_condition", FF._with_limit(AD.build_condition)):
                for k in (1, 2):
                    cs = tuple(f"{c}_d{i}" for c in FFL if c.endswith(f"k{k}") for i in range(FF.DRAWS))
                    with AB.variant("budget", 4 + k):
                        go([AD.extend_store(rows, s, cs) for s in raw], cs, f"T{4+k}")
    (a.out / "run_info.json").write_text(json.dumps({"groups": a.groups, "cells": a.cells, "ffl": FFL, "conditions": len(conds), "variants": names, "seconds": time.time() - t0}))
    print("done", flush=True)
main()
