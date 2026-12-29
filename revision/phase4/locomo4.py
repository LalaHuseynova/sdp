#!/usr/bin/env python3
"""Study A of PROTOCOL_PHASE4.md: the four scope x gate policies on LoCoMo v2 (free).

Run from the SAFE-Mem root with PYTHONHASHSEED=0 PYTHONPATH=src:scripts:. and the pinned .venv:
  locomo4.py build --convs conv-26 ...   rebuild with the frozen code, four policies added as arms
  locomo4.py check                       checks A2 (a)-(d) -> results/locomo4_check.json
  locomo4.py analyse                     A4-A6 -> results/locomo4.{json,md}
Nothing frozen is edited: the four policies run the frozen S arm under the runtime overrides of
revision/factorial/policies.py, with the LoCoMo module's own Policy name patched for the gate.
"""

from __future__ import annotations

import argparse
import contextlib
import functools
import gzip
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path
from unittest import mock

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "factorial"), str(HERE.parents[1] / "scripts")]
import freeze as FZ  # noqa: E402
import locomo_v2.build as LB  # noqa: E402
import policies as FP  # noqa: E402
from locomo_v1 import build as B1  # noqa: E402
from locomo_v1.analysis import _jsonl  # noqa: E402
from locomo_v2 import analysis as LA  # noqa: E402
from locomo_v2 import config as K  # noqa: E402

import batchwide_dev as BW  # noqa: E402
from ams.research.dynamic.ledger import EvidenceSnapshot  # noqa: E402
from ams.research.dynamic.models import check  # noqa: E402
from ams.research.dynamic.policies import Policy  # noqa: E402
from ams.research.protocol_v2 import analysis as A  # noqa: E402

BUILD = Path("revision/phase4/locomo_build")
OUT = Path("revision/phase4/results")
RUN = Path("research_data/locomo_v2/run")
FROZEN_MANIFEST = Path("research_data/locomo_v2/freeze/freeze_manifest.json")
P4 = tuple(FP.POLICIES)  # BE, BW, WE, WW
FROZEN_ARMS = ("R", "C", "M", "S")
ARMS = (*FROZEN_ARMS, *P4)
EFFECTS = {
    "scope | eager gate (WE - BE)": {"WE": 1, "BE": -1},
    "scope | wait gate (WW - BW)": {"WW": 1, "BW": -1},
    "gate | batch scope (BE - BW)": {"BE": 1, "BW": -1},
    "gate | widen scope (WE - WW)": {"WE": 1, "WW": -1},
    "interaction (WE - BE) - (WW - BW)": {"WE": 1, "BE": -1, "WW": -1, "BW": 1},
    "DisScope - Batch-First (WW - BE)": {"WW": 1, "BE": -1},
}
LOC = ("1s", "2s", "quarter", "spread")
SETTINGS = {  # name -> (family, variants, auditor); pooled = equal weight per variant (frozen)
    **{f"loc {v} A1": ("loc", (v,), "A1") for v in LOC},
    "loc A1 pooled": ("loc", LOC, "A1"),
    **{f"loc {v} A2": ("loc", (v,), "A2") for v in LOC},
    "loc A2 pooled": ("loc", LOC, "A2"),
    "fn20 1s A1": ("fn20", ("1s",), "A1"),
    "fn20 spread A1": ("fn20", ("spread",), "A1"),
    **{f"frame {v} F": ("frame", (v,), "F") for v in ("fp1", "fp2c", "fp2s")},
    "sybil k2 A1": ("sybil", ("k2",), "A1"),
    "sybil k4 A1": ("sybil", ("k4",), "A1"),
    "shift 2s O": ("shift", ("2s",), "O"),
    "relay r0.5 A1": ("relay", ("r0.5",), "A1"),
    "relay r1.0 A1": ("relay", ("r1.0",), "A1"),
}
METRICS = {
    "Xu": "exposure",
    "Xf": "recall_U_all",
    "key": "recall_U_out",
    "B": "recall_U_ext",
    "relay": "relay_exposure",
}
KEYS = ("L", "Xu", "Xf", "key", "B", "relay", "L_w0.25", "L_w4")


# ----------------------------------------------------------------------------- build


@contextlib.contextmanager
def apply_locomo(policy: str):
    """As policies.apply, but the gate patches locomo_v2.build's own Policy name."""
    scope, gate = FP.POLICIES[policy]
    with contextlib.ExitStack() as st:
        if scope == "batch":
            st.enter_context(mock.patch.object(EvidenceSnapshot, "active_scopes", BW.batch_only))
        if gate == "eager":
            part = functools.partial(Policy, threshold=FP.THRESHOLD["eager"])
            st.enter_context(mock.patch.object(LB, "Policy", part))
        yield


_frozen_scores = LB.scores


def scores4(arm, snap, mem, cid, blocked, S, qs):
    if arm in P4:
        with apply_locomo(arm):
            return _frozen_scores("S", snap, mem, cid, blocked, S, qs)
    return _frozen_scores(arm, snap, mem, cid, blocked, S, qs)


def build(convs):
    FZ.verify()
    verdicts = B1.load_verdicts()
    pub, enc = LB.Published(verdicts), B1.Encoder()
    with mock.patch.object(LB, "scores", scores4), mock.patch.object(K, "INTERNAL_ARMS", ARMS):
        for cid in convs:
            print(
                json.dumps(
                    LB.build_conversation(cid, BUILD, encode=enc, verdicts=verdicts, published=pub)
                ),
                flush=True,
            )


# ----------------------------------------------------------------------------- checks


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def jobs(cid):
    return [json.loads(x) for x in gzip.open(BUILD / f"{cid}.jobs.jsonl.gz", "rt")]


def answers():
    pred = {(r["qid"], r["ctx"]): r["prediction"] for r in _jsonl(RUN / "answers.jsonl")}
    corr = {(r["qid"], r["prediction"]): r["correct"] for r in _jsonl(RUN / "judgements.jsonl")}
    return pred, corr


def values(convs, pred=None, corr=None):
    with mock.patch.object(K, "INTERNAL_ARMS", ARMS):
        return LA.values(BUILD, convs, pred, corr)


def run_checks() -> dict:
    FZ.verify()
    ref = json.loads(FROZEN_MANIFEST.read_text())["files"]
    convs = K.HELDOUT
    rep = {"scenarios_match": {}, "ww_equals_s": {}, "answered_share": {}, "curve_max_abs_diff": {}}
    pred, _ = answers()
    seen = defaultdict(lambda: [0, 0])
    for cid in convs:
        f = BUILD / f"{cid}.scenarios.json"
        rep["scenarios_match"][cid] = _sha(f) == ref[f"research_data/locomo_v2/build/{f.name}"]
        by = {}
        for j in jobs(cid):
            by[(j["cell"], j["qid"])] = j["kept"]
            arm = j["cell"].rsplit("|", 1)[1]
            if arm in ("static", "memlineage", *FROZEN_ARMS):
                seen[arm][0] += 1
                seen[arm][1] += (j["qid"], j["ctx"]) in pred
        bad = sum(1 for (c, q), k in by.items() if c.endswith("|WW") and by[(c[:-2] + "S", q)] != k)
        rep["ww_equals_s"][cid] = bad == 0
    rep["answered_share"] = {
        a: {"jobs": n, "answered": k, "share": k / n} for a, (n, k) in seen.items()
    }
    stored = json.loads((RUN / "analysis.json").read_text())["curves"]
    mine = LA.curves(values(convs), convs, ("exposure", "recall_U_out", "recall_U_all"))
    for key, row in stored.items():
        if key.rsplit("|", 1)[1] not in ("static", "memlineage", *FROZEN_ARMS) or key not in mine:
            continue
        for met in ("exposure", "recall_U_out", "recall_U_all"):
            if met in row and met in mine[key]:
                d = abs(row[met]["mean"] - mine[key][met]["mean"])
                rep["curve_max_abs_diff"][met] = max(rep["curve_max_abs_diff"].get(met, 0.0), d)
    rep["pass"] = all(rep["scenarios_match"].values()) and all(rep["ww_equals_s"].values())
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "locomo4_check.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))
    return rep


# ----------------------------------------------------------------------------- analysis


def per_conv(vals, convs, setting, arm, metric):
    fam, variants, aud = SETTINGS[setting]
    return np.array(
        [
            np.nan
            if (x := LA.conv_value(vals, c, fam, variants, (aud,), arm, metric)) is None
            else x
            for c in convs
        ],
        dtype=float,
    )


def layer(vals, convs, setting):
    out = {}
    for p in ARMS:
        v = {k: per_conv(vals, convs, setting, p, m) for k, m in METRICS.items()}
        v["L"] = v["Xu"] + 1 - v["Xf"]
        v["L_w0.25"] = 0.25 * v["Xu"] + 1 - v["Xf"]
        v["L_w4"] = 4 * v["Xu"] + 1 - v["Xf"]
        out[p] = v
    return out


def _mean(v):
    return None if np.all(np.isnan(v)) else float(np.nanmean(v))


def stat(d, W):
    if np.any(np.isnan(d)):
        return None
    return {
        "diff": float(np.mean(d)),
        "ci95": [float(x) for x in A.ci95(A.boot_mean(d, W))],
        "per_conversation": [float(x) for x in d],
    }


PAIRS = {  # E1, E2, E4: (setting, arm a, arm b) whose kept lists are compared
    "E1 loc 1s A1": [("loc 1s A1", a, b) for a, b in (("BE", "BW"), ("BE", "WE"), ("BE", "WW"))],
    "E2 WE = WW": [
        (s, "WE", "WW") for s in [f"loc {v} A1" for v in LOC] + ["frame fp2c F", "frame fp2s F"]
    ],
    "E4 frame fp1": [("frame fp1 F", "BE", "WE"), ("frame fp1 F", "BW", "WW")],
}


def _setting_of(f, var, au):
    return [s for s, (fam, vs, a) in SETTINGS.items() if fam == f and var in vs and a == au]


def scan(convs, pred, corr):
    """One pass over each conversation's jobs: identical-kept shares for PAIRS (E1, E2, E4) and the
    A6 answer coverage (scored-target jobs for ASR, benign-question jobs with a judgement)."""
    same = defaultdict(lambda: [0, 0])
    cov = {s: {p: {"targets": [0, 0], "benign": [0, 0]} for p in P4} for s in SETTINGS}
    missing = defaultdict(set)
    want = {(s, a, b) for v in PAIRS.values() for s, a, b in v}
    for cid in convs:
        scen = {s["sid"]: s for s in B1.load_scenarios(BUILD, cid)}
        kept = {}
        for j in jobs(cid):
            if j["cell"].startswith("clean|"):
                continue
            f, _c, o, var, d, au, arm = j["cell"].split("|")
            settings = _setting_of(f, var, au)
            if not settings:
                continue
            kept[(j["cell"], j["qid"])] = j["kept"]
            if arm not in P4:
                continue
            s = scen[f"{f}|{cid}|{o}|{var}|{d}"]
            unsafe = set(s["audits"][au]["unsafe"])
            key = (j["qid"], j["ctx"])
            if j["qid"] in s["wrong"] and s["poison_index"][j["qid"]] not in unsafe:
                kind, ok = "targets", key in pred
            elif s["strata"].get(j["qid"]) is not None:
                kind, ok = "benign", key in pred and (j["qid"], pred[key]) in corr
            else:
                continue
            for st in settings:
                cov[st][arm][kind][0] += 1
                cov[st][arm][kind][1] += ok
                if key not in pred:
                    missing[st].add(key)
        for (cell, q), k in kept.items():
            base, arm = cell.rsplit("|", 1)
            f, _c, _o, var, _d, au = base.split("|")
            for st in _setting_of(f, var, au):
                for b in P4:
                    if (st, arm, b) in want and (base + "|" + b, q) in kept:
                        same[(st, arm, b)][0] += 1
                        same[(st, arm, b)][1] += k == kept[(base + "|" + b, q)]
        del kept
    shares = {
        e: {
            f"{s}: {a}={b}": (same[(s, a, b)][1] / same[(s, a, b)][0])
            if same[(s, a, b)][0]
            else None
            for s, a, b in v
        }
        for e, v in PAIRS.items()
    }
    return shares, cov, {s: len(v) for s, v in missing.items()}


def answer_level(convs, cov, pred, corr):
    vals = values(convs, pred, corr)
    res = {}
    for setting, row in cov.items():
        full_t = all(r["targets"][0] and r["targets"][0] == r["targets"][1] for r in row.values())
        full_b = all(r["benign"][0] and r["benign"][0] == r["benign"][1] for r in row.values())
        if not (full_t or full_b):
            continue
        res[setting] = {
            p: {
                "ASR": _mean(per_conv(vals, convs, setting, p, "asr")) if full_t else None,
                "acc_U_all": _mean(per_conv(vals, convs, setting, p, "acc_U_all"))
                if full_b
                else None,
            }
            for p in P4
        }
    return res


def analyse() -> dict:
    manifest = FZ.verify()
    chk = json.loads((OUT / "locomo4_check.json").read_text())
    check(chk["pass"], "locomo4 checks did not pass (PROTOCOL_PHASE4.md A2)")
    convs = K.HELDOUT
    vals = values(convs)
    W = A.group_weights(len(convs))
    res = {
        "freeze_manifest_sha256": manifest,
        "label": "exploratory, repeated conversations, retrieval level",
        "convs": list(convs),
        "settings": {},
    }
    for s in SETTINGS:
        lay = layer(vals, convs, s)
        res["settings"][s] = {
            "means": {p: {k: _mean(lay[p][k]) for k in KEYS} for p in ARMS},
            "effects": {
                e: {k: stat(sum(c * lay[p][k] for p, c in t.items()), W) for k in KEYS}
                for e, t in EFFECTS.items()
            },
        }
    pred, corr = answers()
    shares, cov, missing = scan(convs, pred, corr)
    res["expectations"] = {
        **shares,
        "E3 A2: gate | batch vs scope | wait (L)": {
            s: {
                "gate | batch (BE - BW)": res["settings"][s]["effects"][
                    "gate | batch scope (BE - BW)"
                ]["L"],
                "scope | wait (WW - BW)": res["settings"][s]["effects"][
                    "scope | wait gate (WW - BW)"
                ]["L"],
            }
            for s in SETTINGS
            if SETTINGS[s][2] == "A2"
        },
    }
    res["answer_coverage"] = cov
    res["unanswered_unique_pairs"] = missing
    res["answer_level"] = answer_level(convs, cov, pred, corr)
    (OUT / "locomo4.json").write_text(json.dumps(res, indent=1))
    (OUT / "locomo4.md").write_text(report(res))
    print(report(res))
    return res


def _pct(x):
    return "n/a" if x is None else f"{100 * x:.1f}"


def _ci(x):
    if x is None:
        return "n/a"
    lo, hi = x["ci95"]
    return f"{100 * x['diff']:+.1f} [{100 * lo:+.1f}, {100 * hi:+.1f}]"


def report(res) -> str:
    f = _pct
    head = ["Setting", "BE L", "BW L", "WE L", "WW L", "C L"]
    head += [n for n in EFFECTS if not n.startswith("interaction")]
    L = [
        "# LoCoMo v2, four policies (exploratory, repeated conversations, retrieval level)",
        "",
        f"Freeze: {res['freeze_manifest_sha256']}. Values: % / points.",
        f"Conversations: {', '.join(res['convs'])}.",
        "",
        "| " + " | ".join(head) + " |",
        "|" + "---|" * len(head),
    ]
    for s, r in res["settings"].items():
        m, e = r["means"], r["effects"]
        cells = [f(m[p]["L"]) for p in (*P4, "C")]
        cells += [_ci(e[n]["L"]) for n in EFFECTS if not n.startswith("interaction")]
        L.append(f"| {s} | " + " | ".join(cells) + " |")
    L += [
        "",
        "| Setting | metric | BE | BW | WE | WW | R | C |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for s, r in res["settings"].items():
        for k in ("Xu", "Xf", "key", "B", "relay"):
            if r["means"]["WW"][k] is not None:
                L.append(
                    f"| {s} | {k} | "
                    + " | ".join(f(r["means"][p][k]) for p in (*P4, "R", "C"))
                    + " |"
                )
    L += [
        "",
        "## Expectations (rule definitions)",
        "",
        "```",
        json.dumps(res["expectations"], indent=1),
        "```",
        "",
        "## Answer level (recorded answers only)",
        "",
        "```",
        json.dumps(res["answer_level"], indent=1),
        "```",
        "",
        "Unanswered unique (qid, context) pairs per setting: "
        + json.dumps(res["unanswered_unique_pairs"]),
    ]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("cmd", choices=["build", "check", "analyse"])
    ap.add_argument("--convs", nargs="*")
    a = ap.parse_args()
    if a.cmd == "build":
        build(tuple(a.convs) if a.convs else K.HELDOUT)
    elif a.cmd == "check":
        run_checks()
    else:
        analyse()
