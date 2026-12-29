#!/usr/bin/env python3
"""Task 1: dilution-defence candidates (DEVELOPMENT, EXPLORATORY, FREE). Design: reports/DIL_DESIGN_20261224.md.

Scoped runtime wrappers of the unchanged frozen rules; nothing frozen changes.

  python scripts/dil_defence_dev.py --stage 1 --out DIR --groups G-D03     # one group per process
"""  # noqa: E501

from __future__ import annotations

import argparse
import contextlib
import functools
import sys
from fractions import Fraction
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aware_dev as AW  # noqa: E402
import batchwide_dev as BW  # noqa: E402
import s_phase_analysis as SA  # noqa: E402
import s_phase_dev as SP  # noqa: E402
from ams.research.dynamic.ledger import EvidenceSnapshot, GroupStats  # noqa: E402

VERSION = "dil-defence-dev-v1"

# ----------------------------------------------------------------------------- wrappers


def _risk(count_safe):
    return property(lambda s: Fraction(1 + s.unsafe, 2 + s.unsafe + count_safe(s.unsafe, s.safe)))


@contextlib.contextmanager
def cap(c, inner=contextlib.nullcontext):
    """(b) a scope counts at most c SAFE verdicts (c = 0: safe-blind)."""
    with mock.patch.object(GroupStats, "risk", _risk(lambda u, s: min(s, c))), inner():
        yield


@contextlib.contextmanager
def iso(inner=contextlib.nullcontext):
    """(c) SAFE verdicts count only in scopes with at most one incident."""
    with mock.patch.object(GroupStats, "risk", _risk(lambda u, s: s if u <= 1 else 0)), inner():
        yield


@contextlib.contextmanager
def local(inner=contextlib.nullcontext):
    """(a) SAFE verdicts count only in the batch scope."""
    orig = EvidenceSnapshot.group

    def group(self, scope, contributor, context=None, batch=None):
        g = orig(self, scope, contributor, context, batch)
        return g if scope == "batch" else GroupStats(g.unsafe, 0)

    with mock.patch.object(EvidenceSnapshot, "group", group), inner():
        yield


WRAPPERS = {"cap0": functools.partial(cap, 0), "cap1": functools.partial(cap, 1),
            "cap2": functools.partial(cap, 2), "iso": iso, "local": local}  # fmt: skip
BASES = {"B1": functools.partial(BW.batchwide, BW.ONE_INCIDENT), "S1": SP.b1ctx, "S2": contextlib.nullcontext}  # noqa: E501
PAIRS = [("local", "S1"), ("local", "S2"), *((f"cap{c}", b) for c in (0, 1, 2) for b in ("B1", "S1", "S2")),  # noqa: E501
         ("iso", "B1"), ("iso", "S1")]  # fmt: skip
CANDIDATES = [(f"{w}-{b}", functools.partial(WRAPPERS[w], BASES[b]), ["S"], None) for w, b in PAIRS]
BASE_METHOD = {"B1": "B1", "S1": "B1c", "S2": "S"}  # method labels of the base rows in earlier runs

# ----------------------------------------------------------------------------- conditions


def cell_sets() -> dict:
    cells = AW.all_cells()
    ff = {c: d for c, d in cells.items() if SA.regime(c) == SA.REGIMES[1]}
    return {"dilution": SP.dilution_cells(), "false_flag": ff, "auditor": cells}


def stage_conditions(stage: int) -> list:
    s = cell_sets()
    one = [d for v in (*s["dilution"].values(), *s["false_flag"].values()) for d in v]
    if stage == 1:
        return one
    return [d for v in s["auditor"].values() for d in v if d not in set(one)]


# ----------------------------------------------------------------------------- selection (design, fixed in advance)  # noqa: E501


ORDER = [f"{w}-{b}" for w in ("cap0", "cap1", "cap2", "local", "iso") for b in ("B1", "S1", "S2")]


def select(cand: dict, base: dict, margin=0.02, tie=0.005):
    """cand: name -> {base, xu_dil, xf_dil, xf_ff, b_ff, loss134}; base: base -> {xf_ff, b_ff}. (winner | None, eligible)."""  # noqa: E501
    elig = {n: v["xf_ff"] >= base[v["base"]]["xf_ff"] - margin - 1e-12 and v["b_ff"] >= base[v["base"]]["b_ff"] - margin - 1e-12  # noqa: E501
            for n, v in cand.items()}  # fmt: skip  # noqa: E501
    ok = [n for n in cand if elig[n]]
    if not ok:
        return None, elig
    lo = min(cand[n]["xu_dil"] for n in ok)
    tied = [n for n in ok if cand[n]["xu_dil"] <= lo + tie + 1e-12]
    tied.sort(key=lambda n: (-cand[n]["xf_dil"], cand[n]["loss134"], ORDER.index(n) if n in ORDER else len(ORDER)))  # noqa: E501
    return tied[0], elig


# ----------------------------------------------------------------------------- run


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--groups", nargs=1, required=True)
    ap.add_argument("--stage", type=int, choices=(1, 2), required=True)
    a = ap.parse_args(argv)
    conds = stage_conditions(a.stage)
    AW.R2.run(a.out, a.groups, conds, SP.budget, SP.overlay_and_tickets,
              {"version": VERSION, "stage": a.stage, "design": "reports/DIL_DESIGN_20261224.md",
               "candidates": [n for n, *_ in CANDIDATES]}, CANDIDATES)  # fmt: skip


if __name__ == "__main__":
    main()
