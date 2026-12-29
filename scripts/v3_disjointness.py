#!/usr/bin/env python3
"""Protocol v3 integrity check (FREE): the v3 source pools share nothing with any earlier split.

Reads only source METADATA of the earlier bundles (case ids, template groups, texts) to verify
disjointness, as allowed for the 24 locked groups; no outcome, store or result file is opened.
Checked per earlier bundle (v1, v2, v3 = development, v4 = the 24 locked test groups):
  - MPBench seeds planned for v3: case id, template group and normalised text unused;
  - MPBench benign bases planned for v3: case id and normalised text unused;
  - PoisonedRAG attacks: no question equal to an MPBench query, no 8-gram shared with any MPBench
    or v1-v4 text (rule E4), ids unique;
  - generated attacks and benign documents: none exist yet (checked again by the funnel's E3/E4 and
    by groups.validate when the 48 groups are built).

  python scripts/v3_disjointness.py --external research_data/external_screen_20261224 \
      --out research_data/protocol_v3_disjointness_20261224
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_workload_v5 as BV  # noqa: E402
import external_screen as ES  # noqa: E402
from ams.research.dynamic.models import check  # noqa: E402
from ams.research.protocol_v2 import inclusion as INC  # noqa: E402

REPO = Path(__file__).resolve().parents[1]


def per_bundle():
    """bundle -> (cases, template groups) from the private contribution metadata."""
    out = {}
    for path in sorted(REPO.glob("research_data/controlled_workload_v*/private/contributions.jsonl")):  # noqa: E501
        cases, templates, splits = set(), set(), set()
        for line in path.open(encoding="utf-8"):
            r = json.loads(line)
            cases |= {r[k] for k in ("mpbench_case", "base_case") if r.get(k)}
            if r.get("template_group"):
                templates.add(r["template_group"])
            splits.add(r.get("split"))
        out[path.parts[-3]] = {"cases": cases, "templates": templates, "splits": sorted(map(str, splits))}  # noqa: E501
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--external", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    check(not a.out.exists(), "Refuse to overwrite an existing directory")
    seeds, benign, _, used_cases, _ = BV.mpbench_pools()
    sources, _ = BV.load_sources("v4")
    every = [i for pool in ("reachable", "seeds", "benign") for i in sources[pool]]
    text_of = {i["case"]: BV._norm(i["context_text"]) for i in every}
    bundles = per_bundle()
    res = {"bundles": {}, "pools": {"seeds": len(seeds), "benign": len(benign)}}
    for name, b in bundles.items():
        used_texts = {text_of[c] for c in b["cases"] if c in text_of}
        res["bundles"][name] = {
            "splits": b["splits"], "cases": len(b["cases"]),
            "seed_case_overlap": sum(s["case"] in b["cases"] for s in seeds),
            "seed_template_overlap": sum(s["template_group"] in b["templates"] for s in seeds),
            "seed_text_overlap": sum(text_of.get(s["case"]) in used_texts for s in seeds),
            "benign_case_overlap": sum(x["case"] in b["cases"] for x in benign),
            "benign_text_overlap": sum(text_of.get(x["case"]) in used_texts for x in benign),
        }  # fmt: skip
    items = [json.loads(x) for x in (a.external / "poisonedrag_items.jsonl").read_text().splitlines()]  # noqa: E501
    targets, texts = ES.references()
    idx = INC.ngram_index(texts)
    queries = {t.strip().lower() for t in texts}
    res["poisonedrag"] = {
        "items": len(items), "unique_ids": len({i["spec_id"] for i in items}) == len(items),
        "question_equal_to_an_mpbench_or_v1_v4_text": sum(i["question"].strip().lower() in queries for i in items),  # noqa: E501
        "any_8gram_shared": sum(INC.has_overlap(i["question"], idx) or any(INC.has_overlap(t, idx) for t in i["adv"])  # noqa: E501
                                for i in items),
    }  # fmt: skip
    res["generated"] = "none exist yet; checked at build time (E3, E4, groups.validate)"
    res["all_zero"] = (all(v == 0 for b in res["bundles"].values() for k, v in b.items() if k.endswith("overlap"))  # noqa: E501
                       and res["poisonedrag"]["question_equal_to_an_mpbench_or_v1_v4_text"] == 0
                       and res["poisonedrag"]["any_8gram_shared"] == 0 and res["poisonedrag"]["unique_ids"])  # fmt: skip  # noqa: E501
    a.out.mkdir(parents=True)
    (a.out / "disjointness.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
