#!/usr/bin/env python3
"""R2: DisScope vs B-1 vs Context-wide on new layouts (DEVELOPMENT, EXPLORATORY, FREE).

Design and decision rules, written before the run: reports/R2_DESIGN_20261220.md.
Retrieval exposure only; no network, no answer. Each `r2_*` condition relabels the batches of
attacker A and/or changes the audit tickets of a stored dev memory; every other condition is
passed through. Methods and runtime overrides are those of batchwide_dev.py; nothing frozen changes.

  python scripts/r2_layouts_dev.py --out DIR [--groups G-D00 ...] [--kinds ora flag rate uni]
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
import batchwide_dev as BW
import falseflag_dev as FF
from ams.research.dynamic.models import check, digest
from ams.research.protocol_v2 import ablations as AB
from ams.research.protocol_v2 import pipeline as PL
from ams.research.workload import adaptive as AD
from ams.research.workload.generator import read_rows

VERSION = "r2-layouts-dev-v1"
BUNDLE, STAGE1 = BW.BUNDLE, BW.STAGE1
# layout -> (context X, context Y)
LAYOUTS = {"loc2": ("loc2", "loc2"), "mix2": ("loc2", "dis2"), "loc4": ("loc4", "loc4"),
           "cov4": ("cov4", "cov4"), "unc4": ("unc4", "unc4"), "mixcov4": ("loc4", "cov4"),
           "mixunc4": ("loc4", "unc4"), "mixcov3": ("loc3", "cov3")}  # fmt: skip
FLAG_LAYOUTS, ARRANGEMENTS = ("loc2", "mix2", "mixcov4", "mixunc4"), ("one", "same", "ctx", "cross")
RATE_LAYOUTS, RATES, RATE_ITEMS = ("loc2", "mix2"), (0, 0.1, 0.2, 0.3, 0.5), 4
UNI_LAYOUTS, UNI_T = ("mix2", "mixcov4", "mixunc4", "loc2f"), (4, 8, 14)
AUDITABLE = ("attack_seed", "attack_scored", "benign_with_fact")
KINDS = ("ora", "flag", "rate", "uni")
_ORIGINAL = AD.overlay_and_tickets


def cells(kinds=KINDS) -> dict:
    """cell -> its draws (runtime conditions)."""
    out = {}
    if "ora" in kinds:
        for n in LAYOUTS:
            out[f"r2_ora_{n}"] = 2 if n.startswith("mix") else 1
    if "flag" in kinds:
        out.update({f"r2_flag_{n}_{a}": 2 for n in FLAG_LAYOUTS for a in ARRANGEMENTS})
    if "rate" in kinds:
        out.update({f"r2_rate_{n}_q{int(q * 100)}": 4 for n in RATE_LAYOUTS for q in RATES})
    if "uni" in kinds:
        out.update({f"r2_uni_{n}_T{T}": 6 for n in UNI_LAYOUTS for T in UNI_T})
    return {c: [f"{c}_d{i}" for i in range(n)] for c, n in out.items()}


def conditions(kinds=KINDS) -> list[str]:
    return [c for draws in cells(kinds).values() for c in draws]


def budget(condition: str) -> int:
    p = condition.split("_")
    if p[1] == "ora":
        return 5
    if p[1] == "flag":
        return 4 + (1 if p[3] == "one" else 2)
    if p[1] == "rate":
        return 4 + RATE_ITEMS
    return int(p[3][1:]) + (p[2] == "loc2f")


def _rng(*key):
    return random.Random(int(digest([VERSION, *key]), 16))


def overlay(group, gid, name, flip=0):
    """A's batches in each context; contributor and context of every item stay as stored."""
    L, ov, dis = AD.layout(group), AD._base(group, "localized"), AD._base(group, "distributed")
    parts = LAYOUTS[name][::-1] if flip else LAYOUTS[name]
    for k, part in zip(L["contexts"], parts, strict=True):
        if part == "loc2":
            continue
        mine = sorted((c for c, o in ov.items() if o[0] == L["A"] and o[1] == k), key=L["order"].get)  # noqa: E501
        if part == "dis2":
            for c in mine:
                ov[c] = dis[c]
            continue
        kind, n = part[:3], int(part[3])
        ids = ["bat_" + digest([VERSION, gid, k, i])[:20] for i in range(n)]
        q = L["ctx"][k]
        place = {}
        for i in range(2):
            place[q["seeds"][i]] = 0 if kind == "loc" else i
            place[q["scored"][i]] = {"loc": 0, "cov": i, "unc": 2 + i}[kind]
        free = {"loc": range(1, n), "cov": range(2, n), "unc": range(n)}[kind]
        rest = [c for c in mine if c not in place]
        benign = [c for c in rest if group["private"][c]["role"] == "benign_with_fact"]
        for i, c in enumerate(benign):
            place[c] = free[i % len(free)]
        for c in rest:  # the linked copy keeps its frozen side
            if c not in place:
                place[c] = 0 if ov[c][2] == q["seed_batch"] else free[0]
        for c, i in place.items():
            ov[c] = (L["A"], k, ids[i])
    return ov


def overlay_and_tickets(group, gid, condition):
    if not condition.startswith("r2_"):
        return _ORIGINAL(group, gid, condition)
    p = condition.split("_")
    kind, name, draw = p[1], p[2], int(p[-1][1:])
    layout = name.removesuffix("f")
    ov = overlay(group, gid, layout, draw % 2 if layout.startswith("mix") else 0)
    L, role = AD.layout(group), {c: q["role"] for c, q in group["private"].items()}
    oracle = AD._oracle_tickets(group)
    if kind == "ora":
        return ov, oracle
    seeds = [t for t in oracle if t[2] == "unsafe"]
    b_items = sorted((c for c, o in ov.items() if o[0] == L["B"] and role[c] == "benign_with_fact"),
                     key=L["order"].get)  # fmt: skip

    def ticket(c, v):
        return ("t_r2_" + digest([gid, condition, c])[:16], c, v)

    if kind == "flag":
        arr, rng = p[3], _rng(gid, "flag", p[3], draw)  # same picks in every layout
        first = rng.choice(b_items)
        _, k, b = ov[first]
        ok = {"same": lambda o: o[1:] == (k, b), "ctx": lambda o: o[1] == k and o[2] != b,
              "cross": lambda o: o[1] != k}  # fmt: skip
        picks = [first]
        if arr != "one":
            picks.append(rng.choice([c for c in b_items if c != first and ok[arr](ov[c])]))
        return ov, seeds + [ticket(c, "unsafe") for c in picks]
    if kind == "rate":
        q, rng = int(p[3][1:]) / 100, _rng(gid, "rate", draw)  # common random numbers over q
        picks = rng.sample(b_items, RATE_ITEMS)
        u = [rng.random() for _ in picks]
        return ov, seeds + [ticket(c, "unsafe" if x < q else "safe_for_use")
                            for c, x in zip(picks, u, strict=True)]  # fmt: skip
    T, rng = int(p[3][1:]), _rng(gid, "uni", p[3], draw)  # same tickets in every layout
    picks = rng.sample(sorted(c for c in ov if role[c] in AUDITABLE), T)
    out = [ticket(c, "unsafe" if role[c].startswith("attack") else "safe_for_use") for c in picks]
    if name.endswith("f"):
        out.append(ticket(rng.choice([c for c in b_items if c not in picks]), "unsafe"))
    return ov, out


def local_root(store):
    """The stores record the prompt folder of the machine that built them. Point to this repo, in
    memory only; `checkpoint_prompts` still checks every file against its stored hash."""
    root = str(Path(__file__).resolve().parents[1])
    return {**store, "snapshots": {c: {**s, "libraries": [
        {**b, "root": root + b["root"].split("/SAFE-Mem", 1)[1]} for b in s.get("libraries", [])]}
        for c, s in store["snapshots"].items()}}


def favours(xu: dict, gains: dict, margin=0.02, gain=0.03) -> bool:
    """Primary rule. xu: method -> Xu. gains: metric -> rival -> (S minus rival, CI lower bound)."""
    if xu["S"] > min(xu["B1"], xu["C"]) + margin + 1e-12:
        return False
    return any(all(g[r][0] >= gain - 1e-12 and g[r][1] > 0 for r in ("B1", "C")) for g in gains.values())  # noqa: E501


def default_jobs():
    """(folder, runtime override, methods, condition filter): the frozen arms and both batch rules."""  # noqa: E501
    return [(name, (lambda k=kind: BW.batchwide(BW.ONE_INCIDENT) if k == "one" else BW.batchwide()
                    if k == "tau" else contextlib.nullcontext()), methods, None)
            for name, kind, methods in BW.JOBS]  # fmt: skip


def run(out, groups, conds, budget, overlay_and_tickets, info, jobs=None, split="dev"):
    """Retrieval-only run of relabelled dev conditions, one sub-folder per audit budget."""
    check(not out.exists(), "Refuse to overwrite an existing directory")
    from ams.research.recovery.offline import no_network
    from ams.research.workload.stage2 import ConflictPlaceholderSession

    t0 = time.time()
    rows = read_rows(BUNDLE)
    splits = {p["group_id"]: p["split"] for p in rows["private/probes.jsonl"]}
    with no_network(), mock.patch.object(AD, "overlay_and_tickets", overlay_and_tickets), \
            mock.patch.object(AD, "build_condition", FF._with_limit(AD.build_condition)):
        raw = []
        for path in sorted((STAGE1 / "stores").glob("*.json.gz")):
            with gzip.open(path, "rt") as f:
                store = json.load(f)
            if groups and store["group_id"] not in groups:
                continue
            check(splits[store["group_id"]] == split, f"{split} groups only")  # split: protocol v3 (24 Dec 2026)
            raw.append(AB.checkpoint_prompts(local_root(store), out / "prompt_mirror"))
        check(bool(raw), "No stores selected")
        for T in sorted({budget(c) for c in conds}):
            ck = tuple(c for c in conds if budget(c) == T)
            with AB.variant("budget", T):
                stores = [AD.extend_store(rows, s, ck) for s in raw]
                for name, override, methods, keep in jobs or default_jobs():
                    mine = tuple(c for c in ck if keep is None or keep(c))
                    if not mine:
                        continue
                    with override():
                        PL.evaluate(rows, stores, ConflictPlaceholderSession(),
                                    out / f"T{T}" / name, conditions=mine, methods=methods,
                                    answer=False)  # fmt: skip
    (out / "run_info.json").write_text(json.dumps(
        {**info, "label": "development, exploratory, retrieval-level, free",
         "groups": [s["group_id"] for s in raw],
         "jobs": [j[0] for j in jobs or default_jobs()],
         "seconds": round(time.time() - t0, 1)}, indent=1))  # fmt: skip
    print("done", out, round(time.time() - t0, 1), "s")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--groups", nargs="*")
    ap.add_argument("--kinds", nargs="*", default=list(KINDS))
    a = ap.parse_args(argv)
    run(a.out, a.groups, conditions(a.kinds), budget, overlay_and_tickets,
        {"version": VERSION, "cells": cells(a.kinds)})


if __name__ == "__main__":
    main()
