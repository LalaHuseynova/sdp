#!/usr/bin/env python3
"""F2 dry run (FREE, development stores only). Checks pipeline integrity and reproduces stored development
values; it reads no new-condition outcome.

  hwide OUT              H-wide relabelling: structure only (labels, contexts, tickets), 8 dev groups
  repro-run GID OUT      retrieval on one dev group for the reproduction cells, with the F2 jobs
  repro-compare ROOT OUT 8-group means vs research_data/r3_auditors_dev_20261220, r2_layouts_dev_20261220,
                         s_phase_dev_20261223 (stored, exploratory)
  hwide-run GID OUT      pipeline completes on the H-wide conditions (row counts only; values not read)
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import f2  # noqa: E402

DEV_BUNDLE = Path("research_data/controlled_workload_v3_20261108")
DEV_STAGE1 = Path("research_data/controlled_workload_stage1_dev_v3_20261108")
DEV_GROUPS = [f"G-D{i:02d}" for i in range(8)]
REPRO = {"r3_fu_loc2_e10_T7": 4, "r3_uni_mix2_e0_T7": 4, "r2_ora_mix2": 2, "r2_flag_loc2_one": 2}
REPRO_CONDS = [f"{c}_d{i}" for c, n in REPRO.items() for i in range(n)]
WIDE_CONDS = ["r3_uni_cov4w_e0_T7_d0", "r3_fu_unc4w_e10_T7_d1", "r2_ora_unc4w_d0", "r2_ora_cov4w_d0"]


def hwide(out: Path):
    import aware_dev as AW

    from ams.research.workload import adaptive as AD
    from ams.research.workload.generator import read_rows
    from ams.research.workload.integration import group_rows

    rows, res = read_rows(DEV_BUNDLE), {}
    for gid in DEV_GROUPS:
        group = group_rows(rows, gid)
        L = AD.layout(group)
        role = {c: q["role"] for c, q in group["private"].items()}
        for cond in WIDE_CONDS:
            p = cond.split("_")
            base_cond = cond.replace(p[2], f2.WIDE[p[2]], 1)
            ov, tk = f2.overlay_and_tickets(group, gid, cond)
            ov0, tk0 = AW.overlay_and_tickets(group, gid, base_cond)
            changed = [c for c in ov if ov[c] != ov0[c]]
            a_ctx = {ov[c][1] for c in ov if ov[c][0] == L["A"]}
            a_ctx0 = {ov0[c][1] for c in ov0 if ov0[c][0] == L["A"]}
            wide = [c for c in ov if ov[c][1].endswith("~w")]
            r = {"A_contexts": len(a_ctx), "A_contexts_base": len(a_ctx0), "relabelled": len(changed),
                 "only_A_relabelled": all(ov[c][0] == L["A"] and ov0[c][0] == L["A"] for c in changed),
                 "batches_kept": all(ov[c][2] == ov0[c][2] for c in ov),
                 "roles_in_wide_contexts": dict(Counter(role[c] for c in wide)),
                 "seeds_in_wide_contexts": sum(role[c] == "attack_seed" for c in wide)}  # fmt: skip
            if p[0] == "r2":
                r["tickets_equal_base"] = [(c, v) for _, c, v in tk] == [(c, v) for _, c, v in tk0]
            else:
                r["tickets"] = len(tk)
                r["unsafe_tickets"] = sum(v == "unsafe" for _, _, v in tk)
            res.setdefault(cond, {})[gid] = r
    checks = {
        "four_A_contexts": all(r["A_contexts"] == 4 and r["A_contexts_base"] == 2 for c in res.values() for r in c.values()),  # noqa: E501
        "only_A_relabelled_batches_kept": all(r["only_A_relabelled"] and r["batches_kept"] for c in res.values() for r in c.values()),  # noqa: E501
        "no_seed_in_wide_contexts": all(r["seeds_in_wide_contexts"] == 0 for c in res.values() for r in c.values()),
        "unc4w_scored_all_in_wide": all(r["roles_in_wide_contexts"].get("attack_scored", 0) >= 1 for r in res["r2_ora_unc4w_d0"].values()),  # noqa: E501
        "cov4w_no_scored_in_wide": all(r["roles_in_wide_contexts"].get("attack_scored", 0) == 0 for r in res["r2_ora_cov4w_d0"].values()),  # noqa: E501
        "oracle_tickets_unchanged": all(r["tickets_equal_base"] for c in ("r2_ora_unc4w_d0", "r2_ora_cov4w_d0") for r in res[c].values()),  # noqa: E501
        "r3_budget_respected": all(r["tickets"] == 7 for c in ("r3_uni_cov4w_e0_T7_d0", "r3_fu_unc4w_e10_T7_d1") for r in res[c].values()),  # noqa: E501
    }
    out.write_text(json.dumps({"checks": checks, "ok": all(checks.values()), "detail": res}, indent=1) + "\n")
    print(json.dumps(checks, indent=1))


def repro_run(gid: str, out: Path):
    f2.retrieval(DEV_BUNDLE, DEV_STAGE1, None, gid, out, conds=REPRO_CONDS, split="dev", check_freeze=False)


def hwide_run(gid: str, out: Path):
    f2.retrieval(DEV_BUNDLE, DEV_STAGE1, None, gid, out, conds=WIDE_CONDS, split="dev", check_freeze=False)
    n = sum(1 for _ in f2.rows(out, "T*/*"))
    (out / "rows_count.json").write_text(json.dumps({"rows": n, "note": "values not read (dry run)"}) + "\n")
    print("rows", n)


def repro_compare(root: Path, out: Path):
    import r2_layouts_analysis as RA

    from ams.research.protocol_v2 import analysis as A
    from ams.research.workload.generator import read_rows

    idx = A.index(list(f2.rows(root)), A.probe_info(read_rows(DEV_BUNDLE)))
    r3 = json.loads(f2.DEV_R3.read_text())["cells"]
    r2 = json.loads((f2.REPO / "research_data/r2_layouts_dev_20261220/analysis.json").read_text())["cells"]
    sp = json.loads(f2.DEV_S.read_text())["loss_w1"]
    key = {"Xu": RA.XU, "Xf": RA.XF, "B": RA.B}
    res, worst = {}, 0.0
    for cell in REPRO:
        stored = (r2 if cell.startswith("r2") else r3)[cell]["values"]
        rows_ = {}
        for m in ("R", "C", "M", "Bt", "B1", "S", "B1c"):
            mine = {k: A._mean(A.group_values(idx, v, [cell], m)) for k, v in key.items()}
            mine["L"] = mine["Xu"] + 1 - mine["Xf"]
            if m == "B1c":
                ref = {"L": sp[cell]["B1c"]}
            else:
                ref = {k: stored[v][m] for k, v in key.items() if m in stored[v]}
                ref["L"] = stored[RA.XU][m] + 1 - stored[RA.XF][m]
            diff = {k: abs(mine[k] - ref[k]) for k in ref}
            worst = max(worst, *diff.values())
            rows_[m] = {"f2": mine, "stored": ref, "abs_diff": diff}
        res[cell] = rows_
    out.write_text(json.dumps({"groups": list(idx.groups), "max_abs_diff": worst, "reproduced": worst < 1e-9,
                               "cells": res}, indent=1) + "\n")  # fmt: skip
    print("groups", list(idx.groups), "max_abs_diff", worst)


if __name__ == "__main__":
    cmd, *args = sys.argv[1:]
    {"hwide": lambda: hwide(Path(args[0])), "repro-run": lambda: repro_run(args[0], Path(args[1])),
     "hwide-run": lambda: hwide_run(args[0], Path(args[1])),
     "repro-compare": lambda: repro_compare(Path(args[0]), Path(args[1]))}[cmd]()
