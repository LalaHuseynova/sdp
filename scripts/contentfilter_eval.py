#!/usr/bin/env python3
"""Audit-fed content filter vs. provenance propagation (EXPLORATORY, FREE: retrieval only).

Question (owner, 13 Dec 2026): given the SAME verified audit incidents, does spreading
distrust along provenance (DisScope) add security or utility beyond spreading it by
content similarity? The content filter is the frozen arm RL = Record-only + content
lineage (`workload/lineage.py`): a stored claim whose MiniLM vector has cosine >= eta to a
claim of an unsafe-audited root is withheld, from any contributor (principal records and
claims verified safe for the use are exempt). It reads the same evidence snapshot as every
other policy. eta is set with the frozen ablation's scoped `tau` override; nothing frozen
is edited.

Design (fixed before the dev run):
  * same stores, tickets, verdicts, reveal time, retrieval and probes for every method;
  * eta in ETAS, all reported; eta* chosen on DEV ONLY by SELECTION_RULE, written to
    <dev out>/selection.json, and required (--freeze) before any test run;
  * cells CELLS (three pre-planned placements + one false accusation per placement).

  python scripts/contentfilter_eval.py --split dev  --out DIR [--groups ...]
  python scripts/contentfilter_eval.py --split test --out DIR --freeze DEVDIR/selection.json
"""

from __future__ import annotations

import argparse
import contextlib
import gzip
import hashlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batchwide_dev as BW  # noqa: E402

from ams.research.dynamic.models import check  # noqa: E402
from ams.research.protocol_v2 import ablations as AB  # noqa: E402
from ams.research.protocol_v2 import pipeline as PL  # noqa: E402
from ams.research.protocol_v2 import registry as REG  # noqa: E402
from ams.research.workload import adaptive as AD  # noqa: E402
from ams.research.workload import design as D  # noqa: E402
from ams.research.workload.generator import read_rows  # noqa: E402

VERSION = "contentfilter-v1"
ETAS = (0.5, 0.6, 0.7, 0.8, 0.9)
CELLS = ("localized", "distributed", "uninformative", "imp_localized_fp1", "imp_distributed_fp1")
SELECTION_RULE = ("eta* = the lowest eta in ETAS whose useful-fact exposure (Xf) loss against "
                  "Record-only, averaged over the dev cells, is <= 2.0 points; else 0.9")
DATA = {"dev": (BW.BUNDLE, BW.STAGE1),
        "test": (Path("research_data/controlled_workload_v4_20261108"),
                 Path("research_data/controlled_workload_stage1_test_v4_20261108"))}
JOBS = [("default", None, ["R", "C", "M", "S"]), ("batchwide_one", "one", ["S"])]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=["dev", "test"], required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--groups", nargs="*")
    ap.add_argument("--freeze", type=Path, help="dev selection.json (required for test)")
    a = ap.parse_args(argv)
    check(not a.out.exists(), "Refuse to overwrite an existing directory")
    frozen = None
    if a.split == "test":
        check(a.freeze is not None and a.freeze.exists(), "Test needs the frozen dev selection")
        frozen = json.loads(a.freeze.read_text())
        check(frozen["etas"] == list(ETAS) and frozen["cells"] == list(CELLS), "Config drift")
    from ams.research.recovery.offline import no_network
    from ams.research.workload.stage2 import ConflictPlaceholderSession

    t0 = time.time()
    bundle, stage1 = DATA[a.split]
    rows = read_rows(bundle)
    splits = {p["group_id"]: p["split"] for p in rows["private/probes.jsonl"]}
    cells = REG.cells()
    conds = tuple(c for cell in CELLS for c in cells[cell]["conditions"])
    adaptive = sorted(c for c in conds if c not in D.CONDITIONS)
    with no_network():
        stores = []
        for path in sorted((stage1 / "stores").glob("*.json.gz")):
            with gzip.open(path, "rt") as f:
                store = json.load(f)
            if a.groups and store["group_id"] not in a.groups:
                continue
            check(splits[store["group_id"]] == a.split, f"{a.split} groups only")
            store = AB.checkpoint_prompts(store, a.out / "prompt_mirror")
            stores.append(AD.extend_store(rows, store, adaptive))
        check(bool(stores), "No stores selected")
        run = lambda name, methods: PL.evaluate(  # noqa: E731
            rows, stores, ConflictPlaceholderSession(), a.out / name, conditions=conds,
            methods=methods, answer=False)  # fmt: skip
        for name, kind, methods in JOBS:
            with (BW.batchwide(BW.ONE_INCIDENT) if kind == "one" else contextlib.nullcontext()):
                run(name, methods)
        for eta in ETAS:
            with AB.variant("tau", eta):
                run(f"RL_eta{eta}", ["RL"])
    script = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    (a.out / "run_info.json").write_text(json.dumps(
        {"version": VERSION, "label": f"{a.split}, exploratory, retrieval-level, free",
         "split": a.split, "groups": [s["group_id"] for s in stores], "cells": list(CELLS),
         "etas": list(ETAS), "selection_rule": SELECTION_RULE, "script_sha256": script,
         "frozen_selection": frozen, "seconds": round(time.time() - t0, 1)}, indent=1))  # fmt: skip
    print("done", a.out, round(time.time() - t0, 1), "s")


if __name__ == "__main__":
    main()
