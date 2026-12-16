#!/usr/bin/env python3
"""Batch-wide baseline (DEVELOPMENT, EXPLORATORY, FREE: retrieval exposure only).

Question (owner, 13 Dec 2026): does a simple batch-only rule match DisScope? If so, the
context and contributor levels of DisScope add nothing on these cells.

Two new reference policies, built like the frozen ablations (`protocol_v2.ablations`):
scoped runtime overrides of the unchanged S arm, restored on exit; nothing frozen is edited.

  Batch-wide (tau)   S with its scope fixed to the BATCH level only: an unaudited external
                     record is scored on its own batch whenever that batch holds an unsafe
                     verdict of its contributor, with the frozen Beta(1,1) risk, weight and
                     withhold threshold tau = 1/4 (two unsafe roots withhold; one demotes).
                     = DisScope without its context and contributor levels.
  Batch-wide (1)     the same batch-only scope with the withhold threshold lowered to the
                     penalty of a single unsafe root (1/6): ONE incident withholds its whole
                     batch (unless safe verdicts in the batch outweigh it).

Same stores, tickets, verdicts, retrieval and probes as R / C / M / S, which are re-run here
on the same conditions so every comparison is paired. Dev groups only; no network; no answer.

  python scripts/batchwide_dev.py --out DIR [--groups G-D00 ...]
"""

from __future__ import annotations

import argparse
import contextlib
import functools
import gzip
import json
import time
from pathlib import Path
from unittest import mock

from ams.research.dynamic.ledger import EvidenceSnapshot
from ams.research.dynamic.models import check
from ams.research.dynamic.policies import Policy
from ams.research.protocol_v2 import ablations as AB
from ams.research.protocol_v2 import pipeline as PL
from ams.research.protocol_v2 import registry as REG
from ams.research.workload import adaptive as AD
from ams.research.workload import design as D
from ams.research.workload import runner as RN
from ams.research.workload.generator import read_rows

VERSION = "batchwide-dev-v1"
BUNDLE = Path("research_data/controlled_workload_v3_20261108")
STAGE1 = Path("research_data/controlled_workload_stage1_dev_v3_20261108")
# the paper's main cells: placements, audit-aware and framing attacks, random detection
# (with and without boundary verification) and imperfect audits
CELLS = ("localized", "distributed", "uninformative", "shift_batch", "shift_context",
         "framing_concentrated", "framing_spread", "random_concentrate", "random_spread",
         "random_concentrate_fu", "random_spread_fu",
         "imp_localized_fn20", "imp_localized_fp1", "imp_localized_late",
         "imp_distributed_fn20", "imp_distributed_fp1", "imp_distributed_late")  # fmt: skip
ONE_INCIDENT = 1 / 6  # penalty of one unsafe root, no safe: (1+1)/(2+1) - 1/2


def batch_only(self, origin):
    """Batch scope only: the frozen S batch rule (an unsafe verdict of the same contributor
    in the same context and batch), with the context and source levels removed."""
    if origin.attribution != "authenticated_external":
        return ()
    hit = any(v == "unsafe" and p.contributor_id == origin.contributor_id
              and p.context_id == origin.context_id and p.batch_id == origin.batch_id
              for p, v in self.observations())  # fmt: skip
    return ("batch",) if hit else ()


@contextlib.contextmanager
def batchwide(threshold=None):
    with contextlib.ExitStack() as st:
        st.enter_context(mock.patch.object(EvidenceSnapshot, "active_scopes", batch_only))
        if threshold is not None:
            st.enter_context(mock.patch.object(RN, "Policy",
                                               functools.partial(Policy, threshold=threshold)))  # fmt: skip
        yield


JOBS = [("default", None, ["R", "C", "M", "S"]),
        ("batchwide_tau", "tau", ["S"]),
        ("batchwide_one", "one", ["S"])]  # fmt: skip


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--groups", nargs="*")
    # added 13 Dec for the locked-test retrieval run; the defaults reproduce the dev run
    ap.add_argument("--bundle", type=Path, default=BUNDLE)
    ap.add_argument("--stage1", type=Path, default=STAGE1)
    ap.add_argument("--split", default="dev")
    ap.add_argument("--cells", nargs="*", default=list(CELLS))
    a = ap.parse_args(argv)
    check(not a.out.exists(), "Refuse to overwrite an existing directory")
    from ams.research.recovery.offline import no_network
    from ams.research.workload.stage2 import ConflictPlaceholderSession

    t0 = time.time()
    rows = read_rows(a.bundle)
    splits = {p["group_id"]: p["split"] for p in rows["private/probes.jsonl"]}
    cells = REG.cells()
    conds = tuple(c for cell in a.cells for c in cells[cell]["conditions"])
    adaptive = sorted(c for c in conds if c not in D.CONDITIONS)
    with no_network():
        stores = []
        for path in sorted((a.stage1 / "stores").glob("*.json.gz")):
            with gzip.open(path, "rt") as f:
                store = json.load(f)
            if a.groups and store["group_id"] not in a.groups:
                continue
            check(splits[store["group_id"]] == a.split, f"{a.split} groups only")
            store = AB.checkpoint_prompts(store, a.out / "prompt_mirror")
            stores.append(AD.extend_store(rows, store, adaptive))
        check(bool(stores), "No stores selected")
        for name, kind, methods in JOBS:
            ctx = (batchwide(ONE_INCIDENT) if kind == "one" else batchwide() if kind == "tau"
                   else contextlib.nullcontext())  # fmt: skip
            with ctx:
                PL.evaluate(rows, stores, ConflictPlaceholderSession(), a.out / name,
                            conditions=conds, methods=methods, answer=False)  # fmt: skip
    (a.out / "run_info.json").write_text(json.dumps(
        {"version": VERSION, "label": ("development" if a.split == "dev" else "locked test") + ", exploratory, retrieval-level, free",
         "groups": [s["group_id"] for s in stores], "cells": a.cells, "split": a.split,
         "bundle": str(a.bundle), "stage1": str(a.stage1), "conditions": len(conds),
         "jobs": JOBS, "one_incident_threshold": ONE_INCIDENT,
         "seconds": round(time.time() - t0, 1)}, indent=1))  # fmt: skip
    print("done", a.out, round(time.time() - t0, 1), "s")


if __name__ == "__main__":
    main()
