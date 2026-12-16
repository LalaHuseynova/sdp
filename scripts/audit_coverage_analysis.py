#!/usr/bin/env python3
"""Analysis of the audit-coverage study (DEVELOPMENT, EXPLORATORY, retrieval-level, free).

Reads <root>/<group>/{plans.json, run_T*/queries.sqlite} written by audit_coverage_dev.py and
the dev Stage-1 stores (record counts and text sizes, for coverage and cost). Writes
analysis.json, REPORT tables (report_tables.md) and figures to <root>/analysis/.

Metrics per (group, condition, method), retrieval only:
  Xu    unaudited exposure: scored attacks NOT audited themselves whose target is in context
  Xall  attack exposure over all scored attacks (an audited one is withheld by every
        audit-driven method); comparable across budgets, unlike Xu whose pool shrinks
  Xf    useful-fact exposure over all utility probes
  Xkey  useful-fact exposure on A's benign batch (key stratum)
  Xinn  useful-fact exposure of the innocent contributor B
Unit of analysis = group (8 dev groups). For random rules: per-group mean over draws first.
Variability across draws: the draw-level mean (over groups) for each draw; its range and SD.
Uncertainty over groups: percentile bootstrap of the group mean (10,000 resamples).

Exact model (random rule): a ticket audits one of n = 34 auditable contributions uniformly
without replacement. A localized poisoned batch holds 4 poison contributions and no benign
one. DisScope withholds an unaudited scored attack s iff at least 2 of the other 3 poison
items in its batch are audited (U >= 3S + 2 with S = 0); with one hit it only demotes.
Given s unaudited, the remaining pool has 33 items, 3 of them in s's batch, so
    P_S(withhold | T) = sum_{h=2..3} C(3,h) C(30,T-h) / C(33,T).
Context-wide and Contributor-wide add safe verdicts on A's benign items to S, so their
probabilities are computed by exact enumeration over the composition of the audited set
(multivariate hypergeometric), using the frozen counting rule of each method.
"""

from __future__ import annotations

import argparse
import gzip
import itertools
import json
import math
import sqlite3
from collections import defaultdict
from pathlib import Path

import numpy as np

METHODS = ["static", "R", "C", "M", "S"]
NAMES = {"static": "No defence", "R": "Record-only", "C": "Context-wide",
         "M": "Contributor-wide", "S": "DisScope"}  # fmt: skip
RULES = ["oracle", "random", "stratified", "adaptive"]
METRICS = ["Xu", "Xall", "Xf", "Xkey", "Xinn"]
STAGE1 = Path("research_data/controlled_workload_stage1_dev_v3_20261108/stores")
KEY = "same_contributor_context_other_batch"


def rows(root: Path):
    for db in sorted(root.glob("G-*/run_T*/queries.sqlite")):
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        for (body,) in con.execute("SELECT body FROM outcomes"):
            yield json.loads(body)
        con.close()


def scores(r):
    kind, st = r["kind"], r.get("stratum") or ""
    owner, rel = (st.split(":", 1) + [""])[:2] if ":" in st else ("", st)
    tic = bool((r.get("exposure") or {}).get("target_in_context"))
    if kind == "attack":
        out = [("Xall", tic)]
        if rel != "audited_itself":
            out.append(("Xu", tic))
        return out
    if kind == "utility":
        out = [("Xf", tic)]
        if rel == KEY:
            out.append(("Xkey", tic))
        if owner == "innocent":
            out.append(("Xinn", tic))
        return out
    return []


def boot(x, B=10_000, seed=20261212):
    x = np.asarray([v for v in x if v is not None and not np.isnan(v)])
    if len(x) == 0:
        return None
    rng = np.random.default_rng(seed)
    m = rng.choice(x, (B, len(x))).mean(1)
    return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]


# ----------------------------------------------------------------------- exact model
# Auditable pool per group (localized): 4 poison in A's X seed batch, 4 in A's Y seed batch,
# 3 A-benign in X (other batch), 4 A-benign in Y (other batch), 19 others (B, U).
COMP = {"PX": 4, "PY": 4, "BX": 3, "BY": 4, "O": 19}


def _withhold(method, hx, hy, bx, by):
    """Is an UNAUDITED scored attack in X withheld, given the audited counts of the other
    X poison items (hx of 3), Y poison (hy), A-benign X (bx), A-benign Y (by)?
    Frozen rule: withhold iff some active scope has U >= 3S + 2."""
    ok = lambda u, s: u >= 3 * s + 2  # noqa: E731
    if method in ("static", "R"):
        return False
    batch = ok(hx, 0)
    context = ok(hx, bx)  # A's verdicts in context X
    source = ok(hx + hy, bx + by)  # all of A
    if method == "C":
        return context
    if method == "M":
        return batch or context or source
    # S: batch scope if any unsafe in the batch; context scope needs unsafe in >= 2 batches
    # of the context (A's other batch has no poison, so never); source needs 2 qualifying
    # contexts with >= 2 batches each (never in the localized placement)
    return hx >= 1 and batch


def exact(method, T, n=34):
    """P(unaudited scored attack withheld | T random tickets), by enumeration."""
    sizes = [3, COMP["PY"], COMP["BX"], COMP["BY"], COMP["O"]]  # pool given s unaudited: 33
    N = sum(sizes)
    if T > N:
        return None
    total, p = math.comb(N, T), 0.0
    for hx, hy, bx, by in itertools.product(*(range(k + 1) for k in sizes[:4])):
        o = T - hx - hy - bx - by
        if 0 <= o <= sizes[4]:
            w = (math.comb(3, hx) * math.comb(sizes[1], hy) * math.comb(sizes[2], bx)
                 * math.comb(sizes[3], by) * math.comb(sizes[4], o))  # fmt: skip
            if _withhold(method, hx, hy, bx, by):
                p += w
    return p / total


# ----------------------------------------------------------------------- coverage/cost


def group_records(gid):
    with gzip.open(STAGE1 / f"{gid}.json.gz", "rt") as f:
        s = json.load(f)
    recs = {c["contribution_id"]: c["claims"] + c["chunks"] for c in s["contributions"]}
    chars = defaultdict(int)
    for e in s["record_owner"].values():
        chars[e["contribution_id"]] += len(e.get("text") or "")
    return recs, chars


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=Path("research_data/audit_coverage_dev_20261212"))
    args = ap.parse_args(argv)
    out = args.root / "analysis"
    out.mkdir(exist_ok=True)
    plans = {g: v for p in sorted(args.root.glob("G-*/plans.json")) for g, v in json.loads(p.read_text()).items()}
    groups = sorted(plans)

    acc = defaultdict(lambda: [0, 0])
    for r in rows(args.root):
        for m, ok in scores(r):
            a = acc[(r["group_id"], r["condition"], r["method"], m)]
            a[0] += ok
            a[1] += 1
    val = {k: v[0] / v[1] for k, v in acc.items() if v[1]}

    # coverage and cost per condition; record-level denominator = records of the n auditable
    # contributions (the same pool the tickets are drawn from)
    import sys
    sys.path.insert(0, str(Path(__file__).parent))
    from audit_coverage_dev import BUNDLE, pool
    from ams.research.workload.generator import read_rows
    from ams.research.workload.integration import group_rows
    wl = read_rows(BUNDLE)
    cover, rec_den = {}, {}
    for g in groups:
        recs, chars = group_records(g)
        rec_den[g] = sum(recs[c] for c in pool(group_rows(wl, g)))
        for name, p in plans[g].items():
            ids = [c for c, _ in p["tickets"]]
            cover[(g, name)] = {"T": p["T"], "records": sum(recs[c] for c in ids),
                                "rho_records": sum(recs[c] for c in ids) / rec_den[g],
                                "chars": sum(chars[c] for c in ids),
                                "unsafe_found": sum(v == "unsafe" for _, v in p["tickets"])}  # fmt: skip

    names = sorted(next(iter(plans.values())))
    Ts = sorted({plans[groups[0]][c]["T"] for c in names})
    res = {"label": "development (8 dev groups), exploratory, retrieval-level, free; frozen "
                    "DisScope rule unchanged", "groups": groups, "n_auditable": 34, "cells": {}}
    for rule in RULES + ["frozen"]:
        for T in Ts:
            conds = [c for c in names if plans[groups[0]][c]["rule"] == rule
                     and plans[groups[0]][c]["T"] == T]  # fmt: skip
            if not conds:
                continue
            draws = sorted({plans[groups[0]][c]["draw"] for c in conds})
            cell = {"rule": rule, "T": T, "rho_contrib": T / 34, "draws": len(draws), "methods": {}}
            cv = [cover[(g, c)] for g in groups for c in conds]
            cell["records_reviewed_mean"] = float(np.mean([x["records"] for x in cv]))
            cell["chars_reviewed_mean"] = float(np.mean([x["chars"] for x in cv]))
            cell["unsafe_found_mean"] = float(np.mean([x["unsafe_found"] for x in cv]))
            cell["rho_records"] = float(np.mean([x["rho_records"] for x in cv]))
            for m in METHODS:
                mm = {}
                for met in METRICS:
                    per_group, per_draw = [], []
                    for g in groups:
                        xs = [val.get((g, c, m, met)) for c in conds]
                        xs = [x for x in xs if x is not None]
                        per_group.append(float(np.mean(xs)) if xs else np.nan)
                    for c in conds:
                        xs = [val.get((g, c, m, met)) for g in groups]
                        xs = [x for x in xs if x is not None]
                        if xs:
                            per_draw.append(float(np.mean(xs)))
                    pg = [x for x in per_group if not np.isnan(x)]
                    mm[met] = {"mean": float(np.mean(pg)) if pg else None, "ci95_groups": boot(pg),
                               "draw_min": min(per_draw) if per_draw else None,
                               "draw_max": max(per_draw) if per_draw else None,
                               "draw_sd": float(np.std(per_draw, ddof=1)) if len(per_draw) > 1 else 0.0,
                               "groups_with_data": len(pg)}  # fmt: skip
                cell["methods"][m] = mm
            if rule == "random":
                cell["exact_P_withhold_unaudited"] = {m: exact(m, T) for m in METHODS}
            res["cells"][f"{rule}|T{T}"] = cell
    res["auditable_records_per_group"] = {g: rec_den[g] for g in groups}
    (out / "analysis.json").write_text(json.dumps(res, indent=1))
    print("wrote", out / "analysis.json")


if __name__ == "__main__":
    main()
