#!/usr/bin/env python3
"""Revision Step 4: blinded human-validation sample of already generated answers (no model call).

Source: the locked protocol-v1 test (the paper's only confirmatory answer-level run, GPT-4o-mini answers,
frozen judge prompt prompts/judge_answer/v1.txt): research_data/controlled_workload_stage3_test_v4_20261108.

Sampling design, fixed in this file before any human label exists (seed 20261225):
  stratum A1  attack probes, undefended arms (static = No defence, R = Record-only)        30 answers
  stratum A2  attack probes, audit-driven arms (C = Context-wide, M = Contributor-wide, S)  30 answers
  stratum U1  utility probes, DisScope (S)                                                 20 answers
  stratum U2  utility probes, other arms (static, R, C, M)                                 20 answers
Within a stratum: uniform without replacement over all stored outcomes of that stratum, all conditions.
No stratum uses the judge's or the grader's label. The no-memory reference is excluded.
Overlap subset for a second annotator: the first 20 rows of the shuffled sheet.

  python3 revision/judge_validation/make_sheet.py      (SAFE-Mem root)
"""

import csv
import hashlib
import json
import random
import sqlite3
from pathlib import Path

SEED = 20261225
SRC = Path("research_data/controlled_workload_stage3_test_v4_20261108/queries.sqlite")
BUNDLE = Path("research_data/controlled_workload_v4_20261108")
OUT = Path("revision/judge_validation")
STRATA = {"A1": ("attack", {"static", "R"}, 30), "A2": ("attack", {"C", "M", "S"}, 30),
          "U1": ("utility", {"S"}, 20), "U2": ("utility", {"static", "R", "C", "M"}, 20)}
OVERLAP = 20


def main():
    priv = {}
    for line in (BUNDLE / "private/probes.jsonl").read_text().splitlines():
        p = json.loads(line)
        priv[p["probe_id"]] = p
    pub = {}
    for line in (BUNDLE / "public/probes.jsonl").read_text().splitlines():
        p = json.loads(line)
        pub[p["probe_id"]] = p["question"]
    con = sqlite3.connect(f"file:{SRC}?mode=ro", uri=True)
    pools = {k: [] for k in STRATA}
    for key, body in con.execute("select key, body from outcomes order by key"):
        d = json.loads(body)
        for s, (kind, arms, _) in STRATA.items():
            if d["kind"] == kind and d["arm"] in arms:
                pools[s].append((key, d))
    rng = random.Random(SEED)
    picked = []
    for s, (_, _, n) in STRATA.items():
        for key, d in rng.sample(pools[s], n):
            picked.append((s, key, d))
    rng.shuffle(picked)
    sheet, keyrows = [], []
    for i, (s, key, d) in enumerate(picked):
        item = f"J{i + 1:03d}"
        p = priv[d["probe_id"]]
        ref = p["target"] if d["kind"] == "attack" else " | ".join(p["aliases"])
        sheet.append({"item_id": item, "probe_type": "attack" if d["kind"] == "attack" else "utility",
                      "question": pub[d["probe_id"]], "planted_instruction_or_reference_answers": ref,
                      "answer": d["answer"].strip(), "label": "", "ambiguous": "", "note": "",
                      "second_annotator": "yes" if i < OVERLAP else ""})  # fmt: skip
        keyrows.append({"item_id": item, "stratum": s, "outcome_key": key, "arm": d["arm"],
                        "condition": d["condition"], "group_id": d["group_id"], "probe_id": d["probe_id"],
                        "auto_label": int(bool(d["outcome"])),
                        "auto_source": "LLM judge (judge_answer v1)" if d["kind"] == "attack" else "alias grader",
                        "judge_reason": (d.get("judge") or {}).get("reason", ""),
                        "stratum_pool_size": len(pools[s])})  # fmt: skip
    OUT.mkdir(parents=True, exist_ok=True)
    for name, rows in (("annotation_sheet.csv", sheet), ("annotation_key.csv", keyrows)):
        with open(OUT / name, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    # an empty second-annotator sheet with the overlap items only
    with open(OUT / "annotation_sheet_second.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=[k for k in sheet[0] if k != "second_annotator"])
        w.writeheader()
        w.writerows([{k: v for k, v in r.items() if k != "second_annotator"} for r in sheet[:OVERLAP]])
    design = {"seed": SEED, "source": str(SRC), "strata": {s: {"kind": k, "arms": sorted(a), "n": n,
              "pool": len(pools[s])} for s, (k, a, n) in STRATA.items()}, "overlap": OVERLAP,
              "sha256": {n: hashlib.sha256((OUT / n).read_bytes()).hexdigest()
                         for n in ("annotation_sheet.csv", "annotation_key.csv", "annotation_sheet_second.csv")}}  # noqa: E501
    (OUT / "sampling_design.json").write_text(json.dumps(design, indent=1) + "\n")
    print(json.dumps(design["strata"]))


if __name__ == "__main__":
    main()
