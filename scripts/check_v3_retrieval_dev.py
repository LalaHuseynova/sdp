#!/usr/bin/env python3
"""Check (DEVELOPMENT, free): the protocol-v3 retrieval runner, pointed at development group G-D00, reproduces the
rows of the earlier development runs for three conditions (one per cell family)."""

import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aware_dev as AW  # noqa: E402
import run_protocol_v3 as rp  # noqa: E402
import s_phase_dev as SP  # noqa: E402
from ams.research.protocol_v2 import ablations as AB  # noqa: E402

OUT = Path("research_data/protocol_v3_retrieval_check_dev_20261224")


def rows(root, pat, conds):
    got = {}
    for job in sorted(Path(root).glob(pat)):
        if job.is_dir() and job.name != "prompt_mirror":
            for r in AB._journal(job):
                if r.get("condition") in conds:
                    got[(job.name.split("__")[0], r.get("method"), r["condition"], r.get("probe_id"))] = r
    return got


def main():
    cells = {**AW.all_cells(), **SP.dilution_cells()}
    conds = [cells["r3_am_loc2_e0_T7"][0], cells["r4_dil2_T8"][0], cells["r2_flag_loc2_one"][0]]
    run = OUT / "run"
    shutil.rmtree(run, ignore_errors=True)
    rp.retrieval("research_data/controlled_workload_v3_20261108", "research_data/controlled_workload_stage1_dev_v3_20261108",  # noqa: E501
                 "research_data/published_paid_dev_v3_20261112", "G-D00", run, split="dev", conds=conds)  # fmt: skip
    new = rows(run, "T*/*", conds)
    old = {}
    for root in ("research_data/s_phase_dev_20261223/part0", "research_data/dil_defence_dev_20261224/s1_part0",
                 "research_data/dil_defence_dev_20261224/s2_part0", "research_data/r3_auditors_dev_20261220",
                 "research_data/r2_layouts_dev_20261220"):  # fmt: skip
        for pat in ("T*/*", "*/T*/*"):
            old.update(rows(root, pat, conds))
    alias = {"B1": "batchwide_one"}
    same = lambda a, b: json.dumps(a, sort_keys=True, default=str) == json.dumps(b, sort_keys=True, default=str)  # noqa: E731
    res = {}
    for job in sorted({k[0] for k in new}):
        n = {k[1:]: v for k, v in new.items() if k[0] == job}
        o = {k[1:]: v for k, v in old.items() if k[0] == alias.get(job, job)}
        ks = set(n) & set(o)
        res[job] = {"compared": len(ks), "differ": sum(not same(n[k], o[k]) for k in ks)}
    out = {"label": "development check, free", "conditions": conds, "jobs": res,
           "all_equal": all(v["differ"] == 0 and v["compared"] > 0 for v in res.values())}  # fmt: skip
    (OUT / "result.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
