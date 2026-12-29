#!/usr/bin/env python3
"""Phase 2 analysis of the scope x gate factorial (PROTOCOL_FACTORIAL.md sections 4-6). Free.

Run from the SAFE-Mem root with PYTHONHASHSEED=0 PYTHONPATH=src:scripts:
  analyse.py check   reproduce the published Batch-First / B-tau / DisScope numbers (Tables 46,
                     44 and 56) from the stored rows; reads no new Widen-Eager row
  analyse.py run     the full factorial -> revision/factorial/results/factorial.{json,md}
"""

from __future__ import annotations

import json
import sys
import warnings
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "scripts"), str(HERE.parent / "confirmation")]
import f1 as F1  # noqa: E402
import freeze as FZ  # noqa: E402
import policies as FP  # noqa: E402

import aware_dev as AW  # noqa: E402
import batchwide_analysis as BA  # noqa: E402
import r2_layouts_analysis as RA  # noqa: E402
import s_phase_analysis as SPA  # noqa: E402
from ams.research.dynamic.models import check  # noqa: E402
from ams.research.protocol_v2 import ablations as AB  # noqa: E402
from ams.research.protocol_v2 import analysis as A  # noqa: E402
from ams.research.workload.generator import read_rows  # noqa: E402

RUNS, OUT = Path("revision/factorial/runs"), Path("revision/factorial/results")
P4 = tuple(FP.POLICIES)  # BE, BW, WE, WW
LABEL = dict(FP.STORED_LABEL)  # policy -> method label in the rows
ZERO = {p: f"{p}0" for p in P4}  # weight-0 rows
TIE = 0.02
KEYS = ("L", "Xu", "Xf", "B", "L_w0.25", "L_w4")
EFFECTS = {
    "scope | eager gate (WE - BE)": {"WE": 1, "BE": -1},
    "scope | wait gate (WW - BW)": {"WW": 1, "BW": -1},
    "gate | batch scope (BE - BW)": {"BE": 1, "BW": -1},
    "gate | widen scope (WE - WW)": {"WE": 1, "WW": -1},
    "interaction (WE - BE) - (WW - BW)": {"WE": 1, "BE": -1, "WW": -1, "BW": 1},
    "DisScope - Batch-First (WW - BE)": {"WW": 1, "BE": -1},
}
LOCKED_BUNDLE = Path("research_data/controlled_workload_v4_20261108")


# ----------------------------------------------------------------------------- rows


def _relabel(dirs, label):
    for d in dirs:
        for r in AB._journal(d):
            r["method"] = label
            yield r


def dev_index(new: bool):
    rows = list(SPA.rows())
    if new:
        for p in P4:
            rows += list(_relabel(sorted(RUNS.glob(f"dev0/part*/T*/{p}_w0")), ZERO[p]))
    idx = A.index(rows, A.probe_info(read_rows(AW.R2.BUNDLE)))
    cells = list(AW.all_cells())
    settings = {rg: [c for c in cells if SPA.regime(c) == rg] for rg in SPA.REGIMES}
    settings["all 134 author-chosen cells (not a deployment estimate)"] = cells
    return idx, settings


def locked_index(new: bool):
    rows = list(BA.rows(Path("research_data/batchwide_test_20261213")))
    if new:
        rows += list(_relabel(sorted(RUNS.glob("locked/part*/B1c")), "B1c"))
    idx = A.index(rows, A.probe_info(read_rows(LOCKED_BUNDLE)))
    cells = [
        "localized",
        "distributed",
        "uninformative",
        "imp_localized_fp1",
        "imp_distributed_fp1",
    ]
    return idx, {c: [c] for c in cells}


def f1_index(new: bool):
    rows = list(F1.rows(Path("revision/confirmation/runs/retrieval")))
    if new:
        rows += list(_relabel(sorted(RUNS.glob("f1/partG-H*/T*/B1c")), "B1c"))
    idx = A.index(rows, A.probe_info(read_rows(Path("revision/confirmation/runs/bundle_r1"))))
    return idx, dict(F1.SETTINGS)


# ----------------------------------------------------------------------------- statistics


def layer(idx, cells, labels: dict) -> dict:
    """Per policy and key: per-group values, cells weighted equally (Tables 2, 46, 56)."""
    out = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        for p, m in labels.items():
            v = {
                k: np.nanmean(np.stack([A.group_values(idx, met, [c], m) for c in cells]), axis=0)
                for k, met in (("Xu", RA.XU), ("Xf", RA.XF), ("B", RA.B))
            }
            v["L"] = v["Xu"] + 1 - v["Xf"]
            v["L_w0.25"] = 0.25 * v["Xu"] + 1 - v["Xf"]
            v["L_w4"] = 4 * v["Xu"] + 1 - v["Xf"]
            out[p] = v
    return out


def stat(d, W):
    if np.all(np.isnan(d)):
        return None
    return {
        "diff": A._mean(d),
        "ci95": [float(x) for x in A.ci95(A.boot_mean(d, W))],
        "per_group": [None if np.isnan(x) else float(x) for x in d],
    }


def _mean(v):
    return None if np.all(np.isnan(v)) else float(np.nanmean(v))


def summarise(lay: dict, W) -> dict:
    res = {"means": {p: {k: _mean(lay[p][k]) for k in KEYS} for p in lay}}
    if set(P4) <= set(lay):
        res["effects"] = {
            e: {k: stat(sum(s * lay[p][k] for p, s in t.items()), W) for k in KEYS}
            for e, t in EFFECTS.items()
        }
        res["questions"] = questions(res, lay, W)
    return res


def questions(res, lay, W) -> dict:
    m = {p: res["means"][p]["L"] for p in P4}
    e = res["effects"]
    q = {}
    up = [
        e[k]["L"]["ci95"] for k in ("scope | eager gate (WE - BE)", "scope | wait gate (WW - BW)")
    ]
    helps, hurts = [c[1] < 0 for c in up], [c[0] > 0 for c in up]
    if all(helps):
        q1 = "yes"
    elif all(hurts):
        q1 = "widening hurts"
    elif any(helps) or any(hurts):
        q1 = "mixed"
    else:
        q1 = "no clear effect"
    q["Q1 widening under both gates"] = q1
    d = e["DisScope - Batch-First (WW - BE)"]["L"]
    if d["ci95"][0] > 0:
        gate_part, scope_part = m["WW"] - m["WE"], m["WE"] - m["BE"]
        share = gate_part / (m["WW"] - m["BE"])
        q["Q2 DisScope deficit"] = {
            "WW - BE": d,
            "from waiting (WW - WE)": gate_part,
            "from widening at the eager gate (WE - BE)": scope_part,
            "gate share": share,
            "verdict": "mainly the gate" if share >= 0.5 else "mainly the scope",
        }
    else:
        q["Q2 DisScope deficit"] = "not asked: WW - BE has no CI lower bound above 0"
    q["Q3 Widen-Eager keeps widening without waiting's cost"] = (
        m["WE"] <= min(m["BE"], m["WW"]) + TIE + 1e-12
    )
    if res["means"]["WW"]["B"] is not None:
        q["Q4 innocent-contributor utility B"] = {p: res["means"][p]["B"] for p in P4}
    best = min(P4, key=m.get)
    other = min((p for p in P4 if p != "BE"), key=m.get)
    q["best policy (L)"] = best
    q["within 2 points of the best"] = [p for p in P4 if m[p] <= m[best] + TIE + 1e-12]
    q["Q5 Batch-Eager sufficient"] = m["BE"] <= m[best] + TIE + 1e-12
    q["Batch-Eager - best other"] = {"other": other, **stat(lay["BE"]["L"] - lay[other]["L"], W)}
    return q


# ----------------------------------------------------------------------------- check and run


def _close(a, b, tol=1e-9):
    return a is not None and b is not None and abs(a - b) < tol


def check_published() -> dict:
    """Reproduce stored-policy numbers already published, without reading any new row."""
    three = {p: LABEL[p] for p in ("BE", "BW", "WW")}
    rep = {}
    # dev: revision/step1_baselines.json (Table 46)
    ref = json.loads(Path("revision/step1_baselines.json").read_text())["regimes"]
    idx, st = dev_index(False)
    W = A.group_weights(len(idx.groups))
    name = {"BE": "B1", "BW": "Bt", "WW": "S"}
    ok = []
    for rg, cells in st.items():
        r = ref["all" if rg.startswith("all") else rg]
        lay = layer(idx, cells, three)
        for p in three:
            ok += [_close(_mean(lay[p][k]), r["methods"][name[p]][k]) for k in ("L", "Xu", "Xf")]
        for k, (a, b) in {
            "gate: B-1 - B-tau": ("BE", "BW"),
            "scope: DisScope - B-tau": ("WW", "BW"),
            "DisScope - B-1": ("WW", "BE"),
        }.items():
            s = stat(lay[a]["L"] - lay[b]["L"], W)
            ok += [
                _close(s["diff"], r["contrasts"][k]["L"]["diff"]),
                _close(s["ci95"][0], r["contrasts"][k]["L"]["ci95"][0]),
            ]
    rep["dev (Table 46)"] = {"values": len(ok), "match": all(ok)}
    # locked: research_data/batchwide_test_20261213/analysis.json (Table 44)
    ref = json.loads(Path("research_data/batchwide_test_20261213/analysis.json").read_text())[
        "cells"
    ]
    idx, st = locked_index(False)
    ok = []
    for c, cells in st.items():
        lay = layer(idx, cells, three)
        for p in three:
            for k, met in (("Xu", RA.XU), ("Xf", RA.XF), ("B", RA.B)):
                want = ref[c]["values"].get(met, {}).get(name[p])
                if want is not None:
                    ok.append(_close(_mean(lay[p][k]), want))
    rep["locked (Table 44)"] = {"values": len(ok), "match": all(ok)}
    # F1: revision/confirmation/runs/analysis.json (Table 56)
    ref = json.loads(Path("revision/confirmation/runs/analysis.json").read_text())["settings"]
    idx, st = f1_index(False)
    ok = []
    for s_, cells in st.items():
        lay = layer(idx, cells, three)
        for p in three:
            ok += [
                _close(_mean(lay[p][k]), ref[s_]["methods"][name[p]][k]) for k in ("L", "Xu", "Xf")
            ]
    rep["F1 (Table 56)"] = {"values": len(ok), "match": all(ok)}
    print(json.dumps(rep, indent=1))
    check(all(v["match"] and v["values"] for v in rep.values()), "published numbers not reproduced")
    return rep


def complete(idx, settings, labels):
    """Widen-Eager (and weight-0) rows exist wherever the stored Widen-Wait rows do."""
    for cells in settings.values():
        for c in cells:
            base = A.group_values(idx, RA.XU, [c], LABEL["WW"])
            for m in labels:
                v = A.group_values(idx, RA.XU, [c], m)
                check(np.array_equal(np.isnan(base), np.isnan(v)), f"missing rows for {m} in {c}")


def run() -> dict:
    out = {"freeze_manifest_sha256": FZ.verify(), "check": check_published(), "sets": {}}
    for name, fn in (("dev", dev_index), ("locked", locked_index), ("F1", f1_index)):
        idx, settings = fn(True)
        W = A.group_weights(len(idx.groups))
        labels = [LABEL["WE"]] + ([ZERO[p] for p in P4] if name == "dev" else [])
        complete(idx, settings, labels)
        res = {
            "groups": idx.groups,
            "label": {
                "dev": "exploratory, repeated analysis",
                "locked": "repeated evaluation (post-hoc)",
                "F1": "retrospective comparison on the F1 groups",
            }[name],
            "settings": {},
        }
        for st, cells in settings.items():
            lay = layer(idx, cells, LABEL)
            r = {"cells": len(cells), **summarise(lay, W)}
            if name == "dev":
                lay0 = layer(idx, cells, ZERO)
                r["weight0"] = summarise(lay0, W)
                r["gate effect from down-ranking (weight 0.5 minus weight 0)"] = {
                    g: stat((lay[a]["L"] - lay[b]["L"]) - (lay0[a]["L"] - lay0[b]["L"]), W)
                    for g, (a, b) in {
                        "batch scope (BE - BW)": ("BE", "BW"),
                        "widen scope (WE - WW)": ("WE", "WW"),
                    }.items()
                }
            res["settings"][st] = r
        out["sets"][name] = res
    OUT.mkdir(parents=True, exist_ok=True)
    check(not (OUT / "factorial.json").exists(), "Refuse to overwrite results")
    (OUT / "factorial.json").write_text(json.dumps(out, indent=1) + "\n")
    (OUT / "factorial.md").write_text(report(out))
    print(report(out))
    return out


def report(out) -> str:
    def pt(v):
        return "–" if v is None else f"{100 * v:.1f}"

    def ci(s):
        if s is None:
            return "–"
        lo, hi = s["ci95"]
        return f"{100 * s['diff']:+.1f} [{100 * lo:+.1f}, {100 * hi:+.1f}]"

    lines = [
        "# Scope x gate factorial (generated by revision/factorial/analyse.py run)",
        "",
        f"Freeze manifest: `{out['freeze_manifest_sha256']}`.",
        "Points; 95% paired group-bootstrap CIs.",
        "",
    ]
    for name, res in out["sets"].items():
        lines += [f"## {name}: {res['label']} ({len(res['groups'])} groups)", ""]
        for st, r in res["settings"].items():
            lines += [
                f"### {st} ({r['cells']} cells)",
                "",
                "| Policy | Xu | Xf | L | B | L(w=0.25) | L(w=4) |",
                "|---|---|---|---|---|---|---|",
            ]
            for p in P4:
                v = r["means"][p]
                lines.append(
                    f"| {FP.NAMES[p]} | "
                    + " | ".join(pt(v[k]) for k in ("Xu", "Xf", "L", "B", "L_w0.25", "L_w4"))
                    + " |"
                )
            lines += ["", "| Effect | L | Xu | Xf | B |", "|---|---|---|---|---|"]
            for e, v in r["effects"].items():
                lines.append(
                    f"| {e} | " + " | ".join(ci(v[k]) for k in ("L", "Xu", "Xf", "B")) + " |"
                )
            if "weight0" in r:
                lines += [
                    "",
                    "Weight 0 (withholding only): "
                    + "; ".join(
                        f"{e.split(' (')[0]} {ci(v['L'])}"
                        for e, v in r["weight0"]["effects"].items()
                    ),
                ]
                lines.append(
                    "Gate effect from down-ranking: "
                    + "; ".join(
                        f"{g} {ci(v)}"
                        for g, v in r[
                            "gate effect from down-ranking (weight 0.5 minus weight 0)"
                        ].items()
                    )
                )
            lines += [
                "",
                "Questions: "
                + json.dumps(
                    {
                        k: (v if not isinstance(v, dict) or "diff" not in v else ci(v))
                        for k, v in r["questions"].items()
                    },
                    default=lambda o: ci(o) if isinstance(o, dict) and "diff" in o else str(o),
                ),
                "",
            ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    import os

    check(os.environ.get("PYTHONHASHSEED") == "0", "Run with PYTHONHASHSEED=0")
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "check":
        FZ.verify()
        check_published()
    elif cmd == "run":
        run()
    else:
        raise SystemExit(__doc__)
