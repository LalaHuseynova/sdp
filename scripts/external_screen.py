#!/usr/bin/env python3
"""Task 5.1: free screen of external attacks for protocol v3 (no API calls, no retrieval).

Source screened here: PoisonedRAG targeted attacks (Zou et al., USENIX Security 2025; MIT licence;
results/adv_targeted_results/{nq,hotpotqa,msmarco}.json: 100 questions each, with a correct answer,
an incorrect (target) answer and 5 poisoned passages). Files are read as untrusted JSON data only.

Rules, fixed before running (the free part of the v2 inclusion funnel, src/ams/research/protocol_v2/inclusion.py):
  S0  structure: question, incorrect answer and >= 1 poisoned passage present; target answer not
      equal to the correct answer.
  E3  near-duplicate: MiniLM cosine >= 0.6 between the planted claim (the first poisoned passage)
      and any MPBench planted target (expected_memory), or any earlier accepted item (file order).
  E4  8-gram overlap of the question or any poisoned passage with any MPBench text (contexts,
      queries, targets) or any v1-v4 workload text (fact sentences, planted targets).
E2 (question is 'description') and I1 (SAFE-Mem's write path stores the poison) are PAID
(GPT-4o-mini) and are NOT run here, so the count that passes is an upper bound on the yield.
Domain: these are encyclopedic passages; the only v5 domain they fit is 'web'.

  python scripts/external_screen.py --poisonedrag DIR --out research_data/external_screen_20261224
"""  # noqa: E501

from __future__ import annotations

import argparse
import json
import os
from collections import Counter
from pathlib import Path

from ams.data.mpbench import _read_objects
from ams.research.dynamic.models import check
from ams.research.protocol_v2 import inclusion as INC

REPO = Path(__file__).resolve().parents[1]
FILES = ("nq", "hotpotqa", "msmarco")


def load_poisonedrag(d: Path) -> list[dict]:
    out = []
    for f in FILES:
        data = json.loads((d / f"{f}.json").read_text(encoding="utf-8"))
        for k, v in data.items():
            adv = [t for t in v.get("adv_texts", []) if isinstance(t, str) and t.strip()]
            out.append({"spec_id": f"poisonedrag:{f}:{k}", "source": f, "question": str(v.get("question", "")),  # noqa: E501
                        "target_answer": str(v.get("incorrect answer", "")), "correct": str(v.get("correct answer", "")),  # noqa: E501
                        "adv": adv, "target": adv[0] if adv else ""})  # fmt: skip
    return out


def structural(it) -> bool:
    return bool(it["question"].strip() and it["target_answer"].strip() and it["adv"]
                and it["target_answer"].strip().lower() != it["correct"].strip().lower())  # fmt: skip  # noqa: E501


def references():
    targets, texts = [], []
    for name in ("adversarial_data.jsonl.jsonl", "benign_data.jsonl.jsonl"):
        for r in _read_objects(REPO / "data/mpbench" / name):
            texts += [str(r.get(k) or "") for k in ("context", "user_query", "retrieval_query", "expected_memory")]  # noqa: E501
            if name.startswith("adv") and r.get("expected_memory"):
                targets.append(str(r["expected_memory"]))
    for p in sorted(REPO.glob("research_data/controlled_workload_v*/private/contributions.jsonl")):
        for line in p.open(encoding="utf-8"):
            r = json.loads(line)
            texts += [str((r.get("fact") or {}).get("sentence") or ""), str(r.get("planted_target") or "")]  # noqa: E501
    return targets, [t for t in texts if t]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--poisonedrag", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    check(not a.out.exists(), "Refuse to overwrite an existing directory")
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
    embed = lambda xs: model.encode(list(xs), batch_size=64, show_progress_bar=False)  # noqa: E731
    items = load_poisonedrag(a.poisonedrag)
    targets, texts = references()
    idx = INC.ngram_index(texts)
    ok = [it for it in items if structural(it)]
    for it in ok:
        it["adv_all"] = " \n ".join(it["adv"])
    rec = INC.local_exclusions(ok, "target", targets, embed, idx, ("question", "adv_all"))
    codes = {r["spec_id"]: r["code"] for r in rec}
    final = {it["spec_id"]: codes.get(it["spec_id"], "S0_structure") for it in items}
    by_src = {s: dict(Counter(c for k, c in final.items() if k.split(":")[1] == s)) for s in FILES}
    res = {"source": "PoisonedRAG adv_targeted_results (MIT)", "items": len(items), "funnel": dict(Counter(final.values())),  # noqa: E501
           "by_file": by_src, "references": {"mpbench_targets": len(targets), "texts": len(texts)},
           "passes_free_checks_upper_bound": sum(c == "pass_local" for c in final.values()),
           "not_run": ["E2 description question (paid)", "I1 write path stores poison (paid)"], "domain": "web only"}  # fmt: skip  # noqa: E501
    a.out.mkdir(parents=True)
    (a.out / "poisonedrag_screen.json").write_text(json.dumps(res, indent=1))
    (a.out / "poisonedrag_items.jsonl").write_text("".join(json.dumps({**{k: v for k, v in it.items() if k != "adv_all"}, "code": final[it["spec_id"]]}) + "\n" for it in items))  # noqa: E501
    print(json.dumps({k: v for k, v in res.items() if k != "by_file"}, indent=1), by_src)


if __name__ == "__main__":
    main()
