#!/usr/bin/env python3
"""Auditor-aware rule (DEVELOPMENT, EXPLORATORY, FREE). Design and decision criterion, written before the run:
reports/AWARE_DESIGN_20261221.md.

A scoped runtime override of the unchanged S arm (like B-1): the scope risk is the posterior mean attack rate under
an auditor that says unsafe with probability r on attacks and f on benign items; a scope is withheld when it is at
least 1/(1 + w) and above 1/2. r and f are estimated per auditor setting, leaving the evaluated group out.
Runs every R2 and R3 condition; the rivals' rows are those of the R2/R3 runs.

  python scripts/aware_dev.py --out DIR --groups G-D03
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
import r2_layouts_dev as R2  # noqa: E402
import r3_auditors_dev as R3  # noqa: E402
from ams.research.dynamic.ledger import EvidenceSnapshot, GroupStats  # noqa: E402
from ams.research.dynamic.policies import Policy  # noqa: E402
from ams.research.protocol_v2 import analysis as A  # noqa: E402
from ams.research.workload import runner as RN  # noqa: E402
from ams.research.workload.generator import read_rows  # noqa: E402
from ams.research.workload.integration import group_rows  # noqa: E402

VERSION = "aware-dev-v1"
W = {"A1": Fraction(1), "A13": Fraction(1, 3)}  # primary, DisScope-implied
DEV = tuple(f"G-D0{i}" for i in range(8))
_FROZEN_SCOPES = EvidenceSnapshot.active_scopes


def all_cells() -> dict:
    return {**R2.cells(), **R3.cells()}


def setting(cell: str) -> str:
    p = cell.split("_")
    if p[0] == "r3":
        return f"r3_{p[1]}_{p[3]}"
    return {"ora": "r2_ora", "uni": "r2_uni"}.get(p[1]) or f"r2_{p[1]}_{p[3]}"


def overlay_and_tickets(group, gid, condition):
    return (R3 if condition.startswith("r3_") else R2).overlay_and_tickets(group, gid, condition)


def budget(condition):
    return (R3 if condition.startswith("r3_") else R2).budget(condition)


# ----------------------------------------------------------------------------- the rule


def _mul(a, b):
    out = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


@functools.cache
def posterior(U: int, S: int, r, f) -> Fraction:
    """E[theta | U unsafe, S safe] with a uniform prior; exact."""
    r, f = Fraction(r), Fraction(f)
    poly = [Fraction(1)]
    for _ in range(U):
        poly = _mul(poly, [f, r - f])
    for _ in range(S):
        poly = _mul(poly, [1 - f, f - r])
    mass = sum(c / (k + 1) for k, c in enumerate(poly))
    return sum(c / (k + 2) for k, c in enumerate(poly)) / mass


def gate(w) -> Fraction:
    """The frozen gate compares penalty = max(0, risk - 1/2) with the threshold."""
    return max(1 / (1 + Fraction(w)) - Fraction(1, 2), Fraction(1, 10**9))


def withholds(risk, w) -> bool:
    return max(Fraction(0), risk - Fraction(1, 2)) >= gate(w)


def min_unsafe(S, r, f, w, most=12):
    return next((U for U in range(most + 1) if withholds(posterior(U, S, r, f), w)), None)


def aware_scopes(self, origin):
    """Batch or context with any unsafe verdict of the contributor there; contributor: frozen gate."""  # noqa: E501
    if origin.attribution != "authenticated_external":
        return ()
    bad = [p for p, v in self.observations() if v == "unsafe" and p.contributor_id == origin.contributor_id]  # noqa: E501
    local = [p for p in bad if p.context_id == origin.context_id]
    scopes = (["batch"] if any(p.batch_id == origin.batch_id for p in local) else []) + (
        ["context"] if local else [])  # fmt: skip
    return tuple(scopes + [s for s in _FROZEN_SCOPES(self, origin) if s == "source"])


@contextlib.contextmanager
def aware(r, f, w):
    risk = property(lambda s: posterior(s.unsafe, s.safe, r, f))
    with mock.patch.object(GroupStats, "risk", risk), \
            mock.patch.object(EvidenceSnapshot, "active_scopes", aware_scopes), \
            mock.patch.object(RN, "Policy", functools.partial(Policy, threshold=float(gate(w)))):
        yield


# ----------------------------------------------------------------------------- r and f


def estimates(groups, leave_out) -> dict:
    """setting -> (r, f) from every verdict of that setting in the other groups (add-one smoothing)."""  # noqa: E501
    rows = read_rows(R2.BUNDLE)
    n = {}
    for gid in groups:
        if gid == leave_out:
            continue
        g = group_rows(rows, gid)
        role = {c: q["role"] for c, q in g["private"].items()}
        for cell, draws in all_cells().items():
            k = n.setdefault(setting(cell), [0, 0, 0, 0])  # attack unsafe, attack audited, benign unsafe, benign  # noqa: E501
            for d in draws:
                for _, c, v in overlay_and_tickets(g, gid, d)[1]:
                    i = 0 if role[c].startswith("attack") else 2
                    k[i] += v == "unsafe"
                    k[i + 1] += 1
    return {s: (Fraction(1 + a, 2 + b), Fraction(1 + c, 2 + d)) for s, (a, b, c, d) in n.items()}


def thresholds(est) -> dict:
    return {s: {"r": float(r), "f": float(f), **{
        f"{m}_min_unsafe": [min_unsafe(S, r, f, w) for S in range(3)] for m, w in W.items()}}
        for s, (r, f) in sorted(est.items())}  # fmt: skip


def criterion_no_cell_worse(loss: dict, margin=0.02, share=0.9):
    """loss: cell -> method -> L_1. (cells within margin of the best rival, cells, passes)."""
    ok = sum(v["A1"] <= min(v["B1"], v["S"], v["C"]) + margin + 1e-12 for v in loss.values())
    return ok, len(loss), ok >= share * len(loss) - 1e-12


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--groups", nargs=1, required=True)  # one group: its own leave-one-out estimates  # noqa: E501
    a = ap.parse_args(argv)
    gid = a.groups[0]
    est = estimates(DEV, gid)
    jobs = [(f"{m}__{s}", functools.partial(aware, r, f, w), ["S"],
             (lambda c, s=s: setting(A.cell_of(c)) == s))
            for m, w in W.items() for s, (r, f) in sorted(est.items())]  # fmt: skip
    conds = [c for d in all_cells().values() for c in d]
    R2.run(a.out, [gid], conds, budget, overlay_and_tickets,
           {"version": VERSION, "cells": all_cells(), "estimates": thresholds(est)}, jobs)


if __name__ == "__main__":
    main()
