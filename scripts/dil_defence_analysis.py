#!/usr/bin/env python3
"""Task 1 analysis (DEVELOPMENT, EXPLORATORY). Selection rule: reports/DIL_DESIGN_20261224.md (fixed before the run).

Candidate rows: research_data/dil_defence_dev_20261224 (job name = candidate). Base rows: earlier runs
(B-1: B1, DisScope-1: B1c, DisScope-2: S).

  python scripts/dil_defence_analysis.py            # after both stages
  python scripts/dil_defence_analysis.py --stage1   # selection only (134-cell report skipped)
"""  # noqa: E501

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dil_defence_dev as DD  # noqa: E402
from ams.research.protocol_v2 import ablations as AB  # noqa: E402
from ams.research.protocol_v2 import analysis as A  # noqa: E402

ROOT = Path("research_data/dil_defence_dev_20261224")
NAME = {"B1": "B-1", "S1": "DisScope-1", "S2": "DisScope-2"}


def relabel(job_dir: str) -> str:
    return job_dir.split("__")[0]


def rows():
    import s_phase_analysis as SA

    yield from SA.rows()
    for job in sorted(ROOT.glob("s*_part*/T*/*")):
        if job.is_dir() and job.name != "prompt_mirror":
            for r in AB._journal(job):
                r["method"] = relabel(job.name)
                yield r


def per_group(idx, metric, cells, method):
    """Per-group mean over cells (cells weighted equally), shape (G,)."""
    return np.nanmean(np.stack([A.group_values(idx, metric, [c], method) for c in cells]), axis=0)


def main(argv=None):
    import r2_layouts_analysis as RA
    import s_phase_analysis as SA
    from ams.research.workload.generator import read_rows

    ap = argparse.ArgumentParser()
    ap.add_argument("--stage1", action="store_true")
    a = ap.parse_args(argv)
    idx = A.index(rows(), A.probe_info(read_rows(DD.AW.R2.BUNDLE)))
    W = A.group_weights(len(idx.groups))
    S = DD.cell_sets()
    dil, ff, aud = list(S["dilution"]), list(S["false_flag"]), list(S["auditor"])
    cands = {n: n.split("-")[1] for n, *_ in DD.CANDIDATES}
    methods = {**{n: n for n in cands}, **{f"base-{b}": m for b, m in DD.BASE_METHOD.items()}}
    g = {}
    for lab, m in methods.items():
        g[lab] = {"xu_dil": per_group(idx, RA.XU, dil, m), "xf_dil": per_group(idx, RA.XF, dil, m),
                  "xf_ff": per_group(idx, RA.XF, ff, m), "b_ff": per_group(idx, RA.B, ff, m),
                  "xu_ff": per_group(idx, RA.XU, ff, m)}  # fmt: skip
        if not a.stage1:
            loss = [RA_loss for RA_loss in (per_group(idx, RA.XU, [c], m) + 1 - per_group(idx, RA.XF, [c], m) for c in aud)]  # noqa: E501
            g[lab]["loss134"] = np.nanmean(np.stack(loss), axis=0)
            for rg in SA.REGIMES:
                cs = [c for c in aud if SA.regime(c) == rg]
                g[lab][f"loss:{rg}"] = per_group(idx, RA.XU, cs, m) + 1 - per_group(idx, RA.XF, cs, m)  # noqa: E501
        for T in DD.SP.DIL_T:
            for p in DD.SP.DIL_P:
                g[lab][f"xu_p{p}_T{T}"] = A.group_values(idx, RA.XU, [f"r4_dil{p}_T{T}"], m)
    mean = {lab: {k: float(A._mean(v)) for k, v in d.items()} for lab, d in g.items()}
    for lab, d in mean.items():
        if any(np.isnan(v) for k, v in d.items() if k in ("xu_dil", "xf_ff", "b_ff")):
            raise SystemExit(f"missing rows for {lab}")
    cand = {n: {"base": b, **{k: mean[n][k] for k in ("xu_dil", "xf_dil", "xf_ff", "b_ff")},
                "loss134": mean[n].get("loss134", 0.0)} for n, b in cands.items()}  # fmt: skip
    base = {b: {k: mean[f"base-{b}"][k] for k in ("xf_ff", "b_ff")} for b in DD.BASE_METHOD}
    win, elig = DD.select(cand, base)
    lo = min((cand[n]["xu_dil"] for n in cand if elig[n]), default=None)
    tie_needs_loss = lo is not None and sum(cand[n]["xu_dil"] <= lo + 0.005 + 1e-12 for n in cand if elig[n]) > 1  # noqa: E501
    ci = lambda d: {"diff": float(A._mean(d)), "ci95": [float(x) for x in A.ci95(A.boot_mean(d, W))]}  # noqa: E501, E731
    contrasts = {n: {k: ci(g[n][k] - g[f"base-{b}"][k]) for k in g[n] if k in ("xu_dil", "xf_dil", "xf_ff", "b_ff", "xu_ff", "loss134")}  # noqa: E501
                 for n, b in cands.items()}  # fmt: skip
    effect = {lab: {T: mean[lab][f"xu_p4_T{T}"] - mean[lab][f"xu_p0_T{T}"] for T in DD.SP.DIL_T} for lab in mean}  # noqa: E501
    res = {"stage1_only": a.stage1, "groups": idx.groups, "winner": win, "eligible": elig,
           "tie_break_used_loss134": bool(tie_needs_loss), "mean": mean, "contrast_vs_base": contrasts,  # noqa: E501
           "dilution_effect_p4_minus_p0": effect}  # fmt: skip
    out = ROOT / ("analysis_stage1.json" if a.stage1 else "analysis.json")
    out.write_text(json.dumps(res, indent=1))
    f = lambda v: f"{100 * v:.1f}"  # noqa: E731
    print(f"winner: {win}  (tie-break needed loss134: {tie_needs_loss})")
    print("label | elig | Xu dil | Xf dil | Xf ff (vs base) | B ff (vs base) | effect T4/T8/T14" + ("" if a.stage1 else " | loss134"))  # noqa: E501
    for lab in [*methods]:
        m = mean[lab]
        b = cands.get(lab)
        dff = f"{f(m['xf_ff'])} ({100 * (m['xf_ff'] - base[b]['xf_ff']):+.1f})" if b else f(m["xf_ff"])  # noqa: E501
        dbb = f"{f(m['b_ff'])} ({100 * (m['b_ff'] - base[b]['b_ff']):+.1f})" if b else f(m["b_ff"])
        e = "/".join(f"{100 * effect[lab][T]:+.1f}" for T in DD.SP.DIL_T)
        print(lab, "|", elig.get(lab, "base"), "|", f(m["xu_dil"]), "|", f(m["xf_dil"]), "|", dff, "|", dbb, "|", e,  # noqa: E501
              "" if a.stage1 else f"| {f(m['loss134'])}")  # fmt: skip


if __name__ == "__main__":
    main()
