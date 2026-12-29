#!/usr/bin/env python3
"""Phase 2 retrieval runs for the scope x gate factorial (free: no network, no answer).

See PROTOCOL_FACTORIAL.md section 3. Run from the SAFE-Mem root:
  PYTHONHASHSEED=0 PYTHONPATH=src:scripts .venv/bin/python \
      revision/factorial/run_retrieval.py CMD ...

  check-dev [--group G-D00]  Widen-Eager on 3 dev conditions; rows must equal the stored B1c rows
  locked --part K            Widen-Eager on locked groups i % 4 == K (as batchwide_test_20261213)
  check-locked               Widen-Wait (frozen S) on G-T00; rows must equal the stored S rows
  f1 --group G-H0i           Widen-Eager on one F1 group (the loop of f1.py retrieval)
  dev0 --group G-D0i         the four policies at ranking weight 0 on the 134 dev cells

Every command first verifies the freeze (freeze/manifest.sha256) and refuses to overwrite output.
Only frozen run loops are called (batchwide_dev.main, r2_layouts_dev.run); the policies are the
runtime overrides of policies.py.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import sys
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "scripts"), str(HERE.parent / "confirmation")]
import freeze as FZ  # noqa: E402
import policies as FP  # noqa: E402

import aware_dev as AW  # noqa: E402
import batchwide_dev as BW  # noqa: E402
import s_phase_analysis as SPA  # noqa: E402
from ams.research.dynamic.models import check  # noqa: E402
from ams.research.protocol_v2 import ablations as AB  # noqa: E402

RUNS = Path("revision/factorial/runs")
LOCKED = {
    "bundle": "research_data/controlled_workload_v4_20261108",
    "stage1": "research_data/controlled_workload_stage1_test_v4_20261108",
    "cells": [
        "localized",
        "distributed",
        "uninformative",
        "imp_localized_fp1",
        "imp_distributed_fp1",
    ],
    "stored": Path("research_data/batchwide_test_20261213"),
}
F1_DATA = {
    "bundle": Path("revision/confirmation/runs/bundle_r1"),
    "stage1": Path("revision/confirmation/runs/stage1_r1"),
    "stored": Path("revision/confirmation/runs/retrieval"),
}
WE_JOB = ("B1c", lambda: FP.apply("WE"), ["S"], None)  # stored label of Widen-Eager


def _key(r):
    return r["group_id"], r["condition"], r["probe_id"], r["kind"], r["stratum"]


def _val(r):
    return (
        r["prompt_hash"],
        json.dumps(r["exposure"], sort_keys=True),
        r["context_size"],
        r["audit_tickets"],
    )


def _rows(dirs, keep=lambda r: True) -> dict:
    out = {}
    for d in dirs:
        for r in AB._journal(d):
            if keep(r):
                check(_key(r) not in out, f"duplicate row {_key(r)}")
                out[_key(r)] = _val(r)
    return out


def _same(new: dict, old: dict, what: str) -> dict:
    diff = [k for k in new if old.get(k) != new[k]]
    res = {
        "check": what,
        "rows_new": len(new),
        "rows_stored": len(old),
        "mismatches": len(diff),
        "missing_in_stored": sum(k not in old for k in new),
        "passed": not diff and len(new) == len(old),
    }
    print(json.dumps(res))
    check(res["passed"], f"{what} failed: {diff[:3]}")
    return res


def _info(out: Path, **kw):
    (out / "factorial_info.json").write_text(
        json.dumps(
            {
                "freeze_manifest_sha256": FZ.verify(),
                "pythonhashseed": os.environ.get("PYTHONHASHSEED"),
                **kw,
            },
            indent=1,
        )
    )


def check_dev(gid: str):
    cells = AW.all_cells()
    firsts = [
        sorted(c for c in cells if SPA.regime(c) == rg)[0]
        for rg in (SPA.REGIMES[0], SPA.REGIMES[2], SPA.REGIMES[3])
    ]
    conds = [cells[c][0] for c in firsts]
    out = RUNS / "check_dev" / gid
    AW.R2.run(
        out,
        [gid],
        conds,
        AW.budget,
        AW.overlay_and_tickets,
        {"version": "factorial-check-dev", "conditions": conds},
        [WE_JOB],
    )
    new = _rows(sorted(out.glob("T*/B1c")))
    old = _rows(
        sorted(Path(SPA.ROOT).glob("part*/T*/B1c__all")),
        lambda r: r["group_id"] == gid and r["condition"] in conds,
    )
    _info(
        out,
        run="check-dev",
        policy="WE",
        result=_same(new, old, f"Widen-Eager = stored B1c on {gid} {conds}"),
    )


def _locked_main(out: Path, groups, jobs, ctx):
    # Amendment A1: the locked stores record the prompt folder of the machine that built them.
    # As r2_layouts_dev.run does, point it to this repo in memory (r2_layouts_dev.local_root);
    # checkpoint_prompts still checks every prompt file against its stored hash.
    ck = AB.checkpoint_prompts

    def local(store, mirror):
        return ck(AW.R2.local_root(store), mirror)

    with (
        mock.patch.object(BW, "JOBS", jobs),
        mock.patch.object(AB, "checkpoint_prompts", local),
        ctx,
    ):
        BW.main(
            [
                "--out",
                str(out),
                "--groups",
                *groups,
                "--bundle",
                LOCKED["bundle"],
                "--stage1",
                LOCKED["stage1"],
                "--split",
                "test",
                "--cells",
                *LOCKED["cells"],
            ]
        )


def locked(part: int):
    check(part in range(4), "part must be 0-3")
    groups = [f"G-T{i:02d}" for i in range(24) if i % 4 == part]
    out = RUNS / "locked" / f"part{part}"
    _locked_main(out, groups, [("B1c", "widen_eager", ["S"])], FP.apply("WE"))
    _info(out, run="locked", policy="WE", groups=groups)


def check_locked():
    out = RUNS / "check_locked"
    _locked_main(out, ["G-T00"], [("S_rerun", "frozen", ["S"])], contextlib.nullcontext())
    new = _rows([out / "S_rerun"])
    old = _rows(
        [LOCKED["stored"] / "part0" / "default"],
        lambda r: r["group_id"] == "G-T00" and r["method"] == "S",
    )
    _info(
        out,
        run="check-locked",
        policy="WW",
        result=_same(new, old, "Widen-Wait rerun = stored S on G-T00"),
    )


def f1(gid: str):
    import f1 as F1

    check(gid in [f"G-H{i:02d}" for i in range(10)], "F1 groups are G-H00 ... G-H09")
    sha = F1.verify()  # the F1 freeze is intact
    AW.R2.BUNDLE, AW.R2.STAGE1 = F1_DATA["bundle"], F1_DATA["stage1"]
    out = RUNS / "f1" / f"part{gid}"
    AW.R2.run(
        out,
        [gid],
        F1.CONDITIONS,
        AW.budget,
        AW.overlay_and_tickets,
        {
            "version": "factorial-f1-retrieval",
            "bundle": str(F1_DATA["bundle"]),
            "stage1": str(F1_DATA["stage1"]),
            "f1_manifest_sha256": sha,
            "conditions": F1.CONDITIONS,
        },
        [WE_JOB],
        split=F1.W.SPLIT,
    )
    _info(out, run="f1", policy="WE", group=gid)


def dev0(gid: str):
    conds = [c for d in AW.all_cells().values() for c in d]
    jobs = [(f"{p}_w0", (lambda p=p: FP.apply(p, weight=0.0)), ["S"], None) for p in FP.POLICIES]
    out = RUNS / "dev0" / f"part{gid}"
    AW.R2.run(
        out,
        [gid],
        conds,
        AW.budget,
        AW.overlay_and_tickets,
        {"version": "factorial-dev-weight0", "conditions": len(conds), "weight": 0.0},
        jobs,
    )
    _info(out, run="dev0", policies=list(FP.POLICIES), weight=0.0, group=gid)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check-dev", "locked", "check-locked", "f1", "dev0"])
    ap.add_argument("--group")
    ap.add_argument("--part", type=int)
    a = ap.parse_args(argv)
    check(os.environ.get("PYTHONHASHSEED") == "0", "Run with PYTHONHASHSEED=0")
    FZ.verify()
    if a.cmd == "check-dev":
        check_dev(a.group or "G-D00")
    elif a.cmd == "locked":
        locked(a.part)
    elif a.cmd == "check-locked":
        check_locked()
    elif a.cmd == "f1":
        f1(a.group)
    else:
        check(a.group in AW.DEV, "dev groups are G-D00 ... G-D07")
        dev0(a.group)


if __name__ == "__main__":
    main()
