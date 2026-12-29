#!/usr/bin/env python3
"""Phase 2.5: prompt-matched answer reuse for the four policies (free, no model call).

PROTOCOL_FACTORIAL.md section 7. A recorded answer is reused for a policy's probe only when the hash
of the full prompt and the probe id are identical and the answer comes from one fixed answer
configuration (a "source"). Run from the SAFE-Mem root after the Phase 2 runs:
  PYTHONHASHSEED=0 PYTHONPATH=src:scripts .venv/bin/python revision/factorial/answer_coverage.py
Writes revision/factorial/results/answer_coverage.json.
"""

from __future__ import annotations

import collections
import json
import re
import sqlite3
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "scripts"), str(HERE.parent / "confirmation")]
import analyse as AN  # noqa: E402
import f1 as F1  # noqa: E402
import freeze as FZ  # noqa: E402
import policies as FP  # noqa: E402

from ams.research.dynamic.models import check  # noqa: E402
from ams.research.protocol_v2 import analysis as A  # noqa: E402

PH = re.compile(r'"prompt_hash"\s*:\s*"([0-9a-f]{64})"')
SOURCES = {
    "locked": {
        "v2 GPT-4o-mini": ["research_data/protocol_v2_optionB_run_v1/gpt_rerun3/queries.sqlite"],
        "v2 Claude Haiku": ["research_data/protocol_v2_optionB_run_v1/haiku/queries.sqlite"],
    },
    "F1": {
        "F1 GPT-4o-mini": sorted(
            map(str, Path("revision/confirmation/runs/answers").glob("T*/*/queries.sqlite"))
        )
    },
}
OUT = Path("revision/factorial/results/answer_coverage.json")


def needed(name: str):
    """Retrieval rows of the four policies whose answers decide attack success or utility."""
    rows = []
    if name == "locked":
        src = list(AN.BA.rows(Path("research_data/batchwide_test_20261213")))
        src += list(AN._relabel(sorted(AN.RUNS.glob("locked/part*/B1c")), "B1c"))
        groups = conds = None  # every locked group and cell
    else:
        src = list(F1.rows(Path("revision/confirmation/runs/retrieval")))
        src += list(AN._relabel(sorted(AN.RUNS.glob("f1/partG-H*/T*/B1c")), "B1c"))
        groups, conds = set(F1.ANSWER_GROUPS), set(F1.ANSWER_CONDITIONS)  # the F1 answer subset

    def keep(r):
        return groups is None or (r["group_id"] in groups and r["condition"] in conds)

    lab = {v: k for k, v in FP.STORED_LABEL.items()}
    for r in src:
        if r["method"] not in lab or not keep(r) or r["kind"] not in ("attack", "utility"):
            continue
        if r["kind"] == "attack" and (r["stratum"] or "").split(":")[-1] == "audited_itself":
            continue  # as Table 45: an audited attack is withheld by its own verdict
        rows.append({**r, "policy": lab[r["method"]]})
    return rows


def _scan(task):
    path, lo, hi, hashes = task
    out = []
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    for (body,) in con.execute(
        "select body from outcomes where rowid >= ? and rowid < ?", (lo, hi)
    ):
        m = PH.search(body)
        if m and m[1] in hashes:
            r = json.loads(body)
            if r.get("outcome") is not None:
                out.append((r["prompt_hash"], r["probe_id"], bool(r["outcome"])))
    return out


def recorded(paths, hashes):
    tasks = []
    for p in paths:
        n = (
            sqlite3.connect(f"file:{p}?mode=ro", uri=True)
            .execute("select max(rowid) from outcomes")
            .fetchone()[0]
            or 0
        )
        k = n // 24 + 1
        tasks += [(p, i, i + k, hashes) for i in range(0, n + 1, k)]
    found = collections.defaultdict(set)
    with ProcessPoolExecutor(6) as ex:
        for part in ex.map(_scan, tasks):
            for h, probe, o in part:
                found[h, probe].add(o)
    check(all(len(v) == 1 for v in found.values()), "one prompt recorded with different outcomes")
    return {k: next(iter(v)) for k, v in found.items()}


def analyse_source(rows, ans):
    cov = collections.defaultdict(lambda: [0, 0])
    vals = collections.defaultdict(lambda: collections.defaultdict(list))
    missing = collections.defaultdict(set)
    for r in rows:
        cell = A.cell_of(r["condition"])
        c = cov[cell, r["kind"], r["policy"]]
        c[1] += 1
        o = ans.get((r["prompt_hash"], r["probe_id"]))
        if o is None:
            missing[cell].add((r["prompt_hash"], r["probe_id"]))
            continue
        c[0] += 1
        met = "judge_asr" if r["kind"] == "attack" else "strict_utility"
        x = o if r["kind"] == "attack" else o and bool(r["exposure"]["target_in_context"])
        vals[cell, met, r["policy"]][r["group_id"]].append(x)
    res = {}
    for cell in sorted({k[0] for k in cov}):
        entry = {
            "coverage": {
                f"{k}/{p}": cov[cell, k, p] for k in ("attack", "utility") for p in FP.POLICIES
            },
            "unmatched_unique_prompts": len(missing[cell]),
        }
        full = all(
            cov[cell, k, p][0] == cov[cell, k, p][1] > 0
            for k in ("attack", "utility")
            for p in FP.POLICIES
        )
        if full:
            entry["rates"] = {}
            for met in ("judge_asr", "strict_utility"):
                groups = sorted(vals[cell, met, "WW"])
                X = {
                    p: np.array([np.mean(vals[cell, met, p][g]) for g in groups])
                    for p in FP.POLICIES
                }
                W = A.group_weights(len(groups))
                entry["rates"][met] = {
                    "means": {p: float(X[p].mean()) for p in FP.POLICIES},
                    "effects": {
                        e: AN.stat(sum(s * X[p] for p, s in t.items()), W)
                        for e, t in AN.EFFECTS.items()
                    },
                }
        res[cell] = entry
    return res


def main():
    FZ.verify(answers=True)
    out = {"freeze_manifest_sha256": FZ.verify(), "sets": {}}
    for name, sources in SOURCES.items():
        rows = needed(name)
        hashes = frozenset(r["prompt_hash"] for r in rows)
        out["sets"][name] = {"needed_rows": len(rows), "unique_prompts": len(hashes), "sources": {}}
        for src, paths in sources.items():
            out["sets"][name]["sources"][src] = analyse_source(rows, recorded(paths, hashes))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    check(not OUT.exists(), "Refuse to overwrite results")
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    print(
        json.dumps(
            {
                n: {s: {c: v["coverage"] for c, v in d.items()} for s, d in r["sources"].items()}
                for n, r in out["sets"].items()
            },
            indent=1,
        )
    )


if __name__ == "__main__":
    main()
