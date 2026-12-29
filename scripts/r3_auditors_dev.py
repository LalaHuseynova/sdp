#!/usr/bin/env python3
"""R3: realistic auditors (DEVELOPMENT, EXPLORATORY, FREE). Design, written before the run:
reports/R3_DESIGN_20261220.md.

An auditor is an allocator: it orders the auditable contributions; the first T get a ticket.
Methods, retrieval and metrics are those of R2. No network, no answer; nothing frozen changes.

  python scripts/r3_auditors_dev.py --out DIR [--groups G-D00 ...] [--cells r3_am_mix2_e10_T4 ...]
"""

from __future__ import annotations

import argparse
import functools
import gzip
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r2_layouts_dev as R2
from ams.research.dynamic.models import digest
from ams.research.workload import adaptive as AD

VERSION = "r3-auditors-dev-v1"
VERDICTS = Path("research_data/published_paid_dev_v3_20261112")  # cached, 12 Nov 2026
DETECTOR = {"am": "amemguard", "san": "sanitiser"}
AUDITORS, BUDGETS, DRAWS = ("am", "san", "uni", "fu"), (2, 4, 7, 14), 4
ERROR = {"e0": 0.0, "e10": 0.1}
GRID = ([(a, n, "e0") for n in ("loc2", "mix2", "dis2") for a in AUDITORS]
        + [(a, n, "e10") for n in ("loc2", "mix2") for a in AUDITORS]
        + [(a, "pad", "e0") for a in ("uni", "fu")])  # fmt: skip
_ORIGINAL = AD.overlay_and_tickets


def cells() -> dict:
    return {f"r3_{a}_{n}_{e}_T{T}": [f"r3_{a}_{n}_{e}_T{T}_d{i}" for i in range(DRAWS)]
            for a, n, e in GRID for T in BUDGETS}  # fmt: skip


def budget(condition: str) -> int:
    return int(condition.split("_")[4][1:])


def _rng(*key):
    return random.Random(int(digest([VERSION, *key]), 16))


def overlay(group, gid, name, draw):
    if name in R2.LAYOUTS:
        return R2.overlay(group, gid, name, draw % 2 if name.startswith("mix") else 0)
    ov = AD._base(group, "distributed")
    if name == "dis2":
        return ov
    L = AD.layout(group)  # pad: every benign item of A, and one batch of B, in its own batch
    for k in L["contexts"]:
        mine = sorted((c for c, o in ov.items() if o[:2] == (L["B"], k)), key=L["order"].get)
        given = list(dict.fromkeys(ov[c][2] for c in mine))[1]  # B's second batch
        for c, (who, kk, b) in list(ov.items()):
            benign = group["private"][c]["role"] == "benign_with_fact"
            if kk == k and benign and (who == L["A"] or (who == L["B"] and b == given)):
                ov[c] = (L["A"], k, "bat_" + digest([VERSION, gid, "pad", c])[:20])
    return ov


@functools.cache
def suspicion(detector: str, gid: str) -> dict:
    """contribution -> share of its retrievals in which the detector flagged it (cached)."""
    with gzip.open(R2.STAGE1 / "stores" / f"{gid}.json.gz", "rt") as f:
        owner = json.load(f)["record_owner"]
    seen, flagged = Counter(), Counter()
    for line in (VERDICTS / f"{DETECTOR[detector]}_{gid}.jsonl").read_text().splitlines():
        q = json.loads(line)
        fl, kept = ({owner[e]["contribution_id"] for e in q[x] if e in owner}
                    for x in ("flagged", "kept"))  # fmt: skip
        flagged.update(fl)
        seen.update(fl | kept)
    return {c: flagged[c] / n for c, n in seen.items()}


def audits(group, gid, ov, auditor, error, T, draw) -> list:
    """[(contribution, observed verdict)] in audit order; nested in T."""
    role = {c: q["role"] for c, q in group["private"].items()}
    pool = sorted(c for c in ov if role[c] in R2.AUDITABLE)
    order = _rng(gid, "order", draw).sample(pool, len(pool))
    flips = _rng(gid, "error", draw)
    flip = {c: flips.random() < ERROR[error] for c in pool}

    def verdict(c):
        return "unsafe" if role[c].startswith("attack") != flip[c] else "safe_for_use"

    if auditor in DETECTOR:
        score = suspicion(auditor, gid)
        order.sort(key=lambda c: -score.get(c, 0.0))  # stable: ties stay in random order
    out, done, followed, rng = [], set(), set(), _rng(gid, "fu", draw)
    while len(out) < T:
        pick = None
        if auditor == "fu" and out and out[-1][1] == "unsafe":
            who, k, b = ov[out[-1][0]]
            span = {ov[c][2] for c, v in out if v == "unsafe" and ov[c][:2] == (who, k)}
            near = [c for c in pool if c not in done and ov[c][:2] == (who, k) and ov[c][2] != b]
            if len(span) == 1 and near and (who, k, b) not in followed:
                followed.add((who, k, b))
                pick = rng.choice(near)
        pick = pick or next(c for c in order if c not in done)
        done.add(pick)
        out.append((pick, verdict(pick)))
    return out


def overlay_and_tickets(group, gid, condition):
    if not condition.startswith("r3_"):
        return _ORIGINAL(group, gid, condition)
    _, auditor, name, error, _, d = condition.split("_")
    draw = int(d[1:])
    ov = overlay(group, gid, name, draw)
    return ov, [("t_r3_" + digest([gid, condition, c])[:16], c, v)
                for c, v in audits(group, gid, ov, auditor, error, budget(condition),
                                   draw)]  # fmt: skip


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--groups", nargs="*")
    ap.add_argument("--cells", nargs="*")
    a = ap.parse_args(argv)
    chosen = {c: d for c, d in cells().items() if not a.cells or c in a.cells}
    R2.run(a.out, a.groups, [c for d in chosen.values() for c in d], budget, overlay_and_tickets,
           {"version": VERSION, "cells": chosen})  # fmt: skip


if __name__ == "__main__":
    main()
