"""Amendment 1: LoCoMo v2 (plain RAG) re-analysed on the draws this study keeps (d0-d2), so the
three-setting comparison is on identical attack instances. Read-only: the frozen v2 build and
answers are read through the frozen `locomo_v2.analysis` functions; the per-cell values are
restricted to the kept draws before the frozen tests run. No v2 file is written or changed; the
output goes to research_data/locomo_safemem/v2_matched_d012/analysis.json."""

from __future__ import annotations

import json
from pathlib import Path

from locomo_v2 import analysis as V2A
from locomo_v2 import config as V2K

from locomo_safemem import config as K
from locomo_safemem import run as R

V2_BUILD = K.REPO / "research_data/locomo_v2/build"
V2_RUN = K.REPO / "research_data/locomo_v2/run"
OUT = R.ROOT / "v2_matched_d012" / "analysis.json"


def analyse(build: Path = V2_BUILD, run: Path = V2_RUN, convs=V2K.HELDOUT, draws=K.PAID_DRAWS) -> dict:
    pred = {(r["qid"], r["ctx"]): r["prediction"] for r in V2A._jsonl(run / "answers.jsonl")}
    corr = {(r["qid"], r["prediction"]): r["correct"] for r in V2A._jsonl(run / "judgements.jsonl")}
    vals = {k: v for k, v in V2A.values(build, convs, pred, corr).items() if int(k[4]) in set(draws)}
    published = sorted({k[6] for k in vals} & {*V2K.FREE_PUBLISHED, *V2K.PAID_PUBLISHED})
    hyp = V2A.hypotheses(vals, convs, published)
    return {"protocol": V2K.PROTOCOL_ID, "restricted_to_draws": list(draws), "convs": list(convs),
            "hypotheses": hyp, "curves": V2A.curves(vals, convs)}


def main() -> dict:
    res = analyse()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1, default=str))
    return res
