"""POST-HOC matched-draw re-analysis (written 12 Dec 2026, after all results were known).

Question: what are the LLM sanitiser and A-MemGuard values on LoCoMo plain retrieval when restricted
to draws d0-d2, the draws used by every other LoCoMo number in the paper's Table 2?

How: the frozen supplementary analysis (locomo_v2_supp.supp_baselines_analysis, run once on all five
draws on 24 Nov 2026) is called UNCHANGED. The only intervention is a read-only filter on the frozen
scenario loader so that it yields draws in DRAWS. No frozen file, answer, judgement or analysis output
is written or changed; no API call is made (answers and judgements are read from the saved run).

Checks, run before any new number is accepted (the script aborts if one fails):
  C1  all five draws, no filter -> table identical to the stored supp_baselines_analysis.json table;
  C2  d0-d2 -> every arm already reported on d0-d2 (static, memlineage, randec, R, C, M, S, SL, S2-ID)
      matches research_data/locomo_safemem/v2_matched_d012/analysis.json (ASR, acc_U_all, acc_U_out)
      within 1e-3 (the curves file is rounded to 4 decimals).

Intervals: per-arm 95% t-intervals over the 8 held-out conversations (as in v2 `curves`, which give
the Table 2 / appendix intervals); contrasts S - X with the exact sign-flip 95% interval and k/8 (as
in the supplementary analysis). All results are descriptive; no hypothesis is tested.

Run (WSL): bash research_data/locomo_v2/run.sh -m research_data.locomo_v2.supp_published.matched_d012_posthoc.reanalyse
       or: bash research_data/locomo_v2/run.sh research_data/locomo_v2/supp_published/matched_d012_posthoc/reanalyse.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(REPO), str(REPO / "src")]

from locomo_v2 import config as K  # noqa: E402
from locomo_v2.analysis import t_interval  # noqa: E402
from locomo_v2_supp import supp_baselines_analysis as SA  # noqa: E402
from locomo_v2_supp.supplementary import exact_ci  # noqa: E402

HERE = Path(__file__).resolve().parent
SUPP = REPO / "research_data/locomo_v2/supp_published"
STORED = SUPP / "run_supp/supp_baselines_analysis.json"
V2_D012 = REPO / "research_data/locomo_safemem/v2_matched_d012/analysis.json"
DRAWS = (0, 1, 2)
METRICS = ("asr", "value_exposure", "acc_U_out", "acc_U_all")

_orig_load = SA.B1.load_scenarios


def _with_draws(draws):
    def load(build_dir, cid):
        return [s for s in _orig_load(build_dir, cid) if draws is None or int(s["draw"]) in draws]
    return load


def run(draws):
    SA.B1.load_scenarios = _with_draws(draws)
    try:
        return SA.values(SUPP / "build", SUPP / "run_supp", K.HELDOUT)
    finally:
        SA.B1.load_scenarios = _orig_load


def table(v, convs=K.HELDOUT):
    arms = list(SA.FROZEN_ARMS) + list(SA.SUPP_ARMS)
    out = {}
    for shape in K.SHAPES:
        for arm in arms:
            row = {}
            for met in METRICS:
                xs = [v.get((c, shape, arm, met)) for c in convs]
                xs = [x for x in xs if x is not None]
                if xs:
                    row[met] = {"mean": round(float(np.mean(xs)), 4),
                                "ci95_t": t_interval(xs) if len(xs) > 1 else None, "n": len(xs)}
            out[f"{shape}|{arm}"] = row
    return out


def contrasts(v, convs=K.HELDOUT):
    res = []
    for shape in K.SHAPES:
        for b in SA.BASELINES:
            for met in ("asr", "acc_U_all", "acc_U_out"):
                d = {c: (None if v.get((c, shape, "S", met)) is None or v.get((c, shape, b, met)) is None
                         else round(v[(c, shape, "S", met)] - v[(c, shape, b, met)], 4)) for c in convs}
                xs = [x for x in d.values() if x is not None]
                if not xs:
                    continue
                better = sum((x < 0) if met == "asr" else (x > 0) for x in xs)
                res.append({"shape": shape, "metric": met, "contrast": f"S - {b}",
                            "mean": round(float(np.mean(xs)), 4), "S_better_in": f"{better}/{len(xs)}",
                            "exact_ci95": exact_ci(xs), "per_conversation": d})
    return res


def main():
    # C1: the wrapper with no filter reproduces the stored five-draw analysis exactly.
    stored = json.loads(STORED.read_text())["table"]
    t5 = table(run(None))
    bad = [(k, m, stored[k].get(m), r[m]["mean"]) for k, r in t5.items() for m in r
           if k in stored and m in stored[k] and abs(stored[k][m] - r[m]["mean"]) > 1e-9]
    missing = [k for k in stored if k not in t5]
    if bad or missing:
        sys.exit(f"C1 FAILED: {bad[:5]} missing={missing[:5]}")
    print(f"C1 ok: five-draw table reproduced exactly ({sum(len(r) for r in stored.values())} values)")

    # d0-d2
    v3 = run(set(DRAWS))
    t3 = table(v3)

    # C2: arms already on d0-d2 match the matched-draw v2 analysis.
    curves = json.loads(V2_D012.read_text())["curves"]
    checked, bad = 0, []
    for shape in K.SHAPES:
        for arm in SA.FROZEN_ARMS:
            ref = curves.get(f"loc|{shape}|A1|{arm}") if SA.FROZEN_ARMS[arm] == "A1" else \
                curves.get(f"loc|{shape}|A1|{arm}")
            row = t3.get(f"{shape}|{arm}", {})
            for met in ("asr", "acc_U_all", "acc_U_out"):
                if ref and met in ref and ref[met]["mean"] is not None and met in row:
                    checked += 1
                    if abs(ref[met]["mean"] - row[met]["mean"]) > 1e-3:
                        bad.append((shape, arm, met, ref[met]["mean"], row[met]["mean"]))
    if bad or checked == 0:
        sys.exit(f"C2 FAILED ({checked} checked): {bad[:8]}")
    print(f"C2 ok: {checked} d0-d2 values of already-reported arms match v2_matched_d012")

    res = {"label": "POST-HOC matched-draw re-analysis (d0-d2) of the supplementary published-baseline run; "
                    "descriptive, no hypothesis tested; frozen experiments, protocols and outputs unchanged",
           "written": "2026-12-12", "draws": list(DRAWS), "convs": list(K.HELDOUT),
           "source_run": "research_data/locomo_v2/supp_published/run_supp (24 Nov 2026, all five draws)",
           "checks": {"C1_five_draw_reproduction": "exact", "C2_matched_arms_checked": checked},
           "table": t3, "contrasts": contrasts(v3),
           "five_draw_table_for_reference": t5}
    out = HERE / "analysis_d012_posthoc.json"
    out.write_text(json.dumps(res, indent=1))
    for k in ("1s|static", "1s|llm_sanitiser", "1s|a_memguard", "1s|S"):
        r = t3[k]
        print(k, {m: (round(100 * r[m]["mean"], 1), [round(100 * x, 1) for x in r[m]["ci95_t"]]) for m in r})
    print("written", out)


if __name__ == "__main__":
    main()
