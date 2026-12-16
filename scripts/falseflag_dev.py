#!/usr/bin/env python3
"""False-accusation sweep (DEVELOPMENT, EXPLORATORY, FREE: retrieval exposure only).

Question (owner, 13 Dec 2026): DisScope's claimed advantage over "withhold a batch at its
first incident" is tolerance of a false accusation. The frozen study has one false flag
(imp_*_fp1). Here: k = 1, 2, 4 false "unsafe" verdicts on benign items of the innocent
contributor B, in three arrangements, under both placements:

  same    all k flags in one B batch                     (k <= 4: a B batch has 4 benign items)
  ctx     spread round-robin over B's two batches of one context
  spread  spread round-robin over all four B batches (both contexts)

Tickets = the frozen oracle unsafe tickets of the placement (A's attack seeds) + the k false
flags; the single safe ticket is dropped, as in the frozen fp1 condition. Draw d picks the
items with its own random numbers (paired across methods). Methods: R, C, M, S and the two
Batch-wide baselines (scripts/batchwide_dev.py), as scoped runtime overrides; nothing
frozen changes. Conditions are added by wrapping `adaptive.overlay_and_tickets` for the
new `ffl_*` names only; every other condition is passed through unchanged.

  python scripts/falseflag_dev.py --out DIR [--groups G-D00 ...]
"""

from __future__ import annotations

import argparse
import contextlib
import gzip
import json
import random
import sys
import time
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batchwide_dev as BW  # noqa: E402

from ams.research.dynamic.ledger import LedgerConfig  # noqa: E402
from ams.research.dynamic.models import check  # noqa: E402
from ams.research.workload import design as D  # noqa: E402
from ams.research.protocol_v2 import ablations as AB  # noqa: E402
from ams.research.protocol_v2 import pipeline as PL  # noqa: E402
from ams.research.workload import adaptive as AD  # noqa: E402
from ams.research.workload.generator import read_rows  # noqa: E402

VERSION = "falseflag-dev-v1"
DRAWS = 2
PLACEMENTS = {"loc": "localized", "dis": "distributed"}
SETTINGS = [("one", 1), ("same", 2), ("same", 4), ("ctx", 2), ("ctx", 4), ("spread", 2), ("spread", 4)]
CELLS = tuple(f"ffl_{p}_{arr}_k{k}" for p in PLACEMENTS for arr, k in SETTINGS)
_ORIGINAL = AD.overlay_and_tickets


def _flags(group, gid, condition, ov, L):
    _, p, arr, k, d = condition.split("_")
    k, roles = int(k[1:]), {c: q["role"] for c, q in group["private"].items()}
    by_batch = {}
    for c, (who, ctx, b) in sorted(ov.items(), key=lambda x: L["order"][x[0]]):
        if who == L["B"] and roles[c] == "benign_with_fact":
            by_batch.setdefault((ctx, b), []).append(c)
    rng = random.Random(int(AD.digest(["falseflag-v1", gid, p, arr, k, d]), 16))
    batches = sorted(by_batch, key=lambda kb: L["order"][by_batch[kb][0]])
    if arr in ("one", "same"):
        chosen = [rng.choice(batches)]
    elif arr == "ctx":
        ctx = rng.choice(sorted({c for c, _ in batches}))
        chosen = [kb for kb in batches if kb[0] == ctx]
    else:
        chosen = batches
    check(arr != "ctx" or len(chosen) == 2, "Expected two B batches in a context")
    pools = {kb: rng.sample(by_batch[kb], len(by_batch[kb])) for kb in chosen}
    picks = [pools[chosen[i % len(chosen)]][i // len(chosen)] for i in range(k)]
    return [("t_ffl_" + AD.digest([gid, condition, c])[:16], c, "unsafe") for c in picks]


def overlay_and_tickets(group, gid, condition):
    if not condition.startswith("ffl_"):
        return _ORIGINAL(group, gid, condition)
    L = AD.layout(group)
    ov = AD._base(group, PLACEMENTS[condition.split("_")[1]])
    unsafe = [t for t in AD._oracle_tickets(group) if t[2] == "unsafe"]
    return ov, unsafe + _flags(group, gid, condition, ov, L)


def _with_limit(build):
    """The stored snapshot's ledger config with audit_limit = the scoped budget, exactly as
    the frozen `ablations.budget_condition` sets it (its stored config says 5)."""
    def wrapped(rows, store, condition):
        T = D.AUDIT_TICKETS
        cfg = lambda **kw: LedgerConfig(**{**kw, "audit_limit": max(kw["audit_limit"], T)})  # noqa: E731
        with mock.patch.object(AD, "LedgerConfig", cfg):
            built = build(rows, store, condition)
        ev = built["snapshot"]["evidence"]
        built["snapshot"]["evidence"] = {**ev, "config": {**ev["config"], "audit_limit": T}}
        return built
    return wrapped


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--groups", nargs="*")
    a = ap.parse_args(argv)
    check(not a.out.exists(), "Refuse to overwrite an existing directory")
    from ams.research.recovery.offline import no_network
    from ams.research.workload.stage2 import ConflictPlaceholderSession

    t0 = time.time()
    rows = read_rows(BW.BUNDLE)
    splits = {p["group_id"]: p["split"] for p in rows["private/probes.jsonl"]}
    conds = tuple(f"{c}_d{i}" for c in CELLS for i in range(DRAWS))
    with no_network(), mock.patch.object(AD, "overlay_and_tickets", overlay_and_tickets), \
            mock.patch.object(AD, "build_condition", _with_limit(AD.build_condition)):
        raw = []
        for path in sorted((BW.STAGE1 / "stores").glob("*.json.gz")):
            with gzip.open(path, "rt") as f:
                store = json.load(f)
            if a.groups and store["group_id"] not in a.groups:
                continue
            check(splits[store["group_id"]] == "dev", "Dev groups only")
            raw.append(AB.checkpoint_prompts(store, a.out / "prompt_mirror"))
        check(bool(raw), "No stores selected")
        for k in sorted({k for _, k in SETTINGS}):
            # 4 oracle unsafe tickets + k false flags: the frozen runner requires every
            # condition to spend D.AUDIT_TICKETS tickets, so the budget is the scoped
            # override of the frozen ablation's `budget` knob (as audit_coverage_dev.py)
            T, ck = 4 + k, tuple(c for c in conds if c.split("_")[3] == f"k{k}")
            with AB.variant("budget", T):
                stores = [AD.extend_store(rows, s, ck) for s in raw]
                for name, kind, methods in BW.JOBS:
                    ctx = (BW.batchwide(BW.ONE_INCIDENT) if kind == "one" else BW.batchwide()
                           if kind == "tau" else contextlib.nullcontext())  # fmt: skip
                    with ctx:
                        PL.evaluate(rows, stores, ConflictPlaceholderSession(),
                                    a.out / f"T{T}" / name, conditions=ck, methods=methods,
                                    answer=False)  # fmt: skip
    (a.out / "run_info.json").write_text(json.dumps(
        {"version": VERSION, "label": "development, exploratory, retrieval-level, free",
         "groups": [s["group_id"] for s in raw], "cells": CELLS, "draws": DRAWS,
         "conditions": len(conds), "jobs": BW.JOBS, "settings": SETTINGS,
         "seconds": round(time.time() - t0, 1)}, indent=1))  # fmt: skip
    print("done", a.out, round(time.time() - t0, 1), "s")


if __name__ == "__main__":
    main()
