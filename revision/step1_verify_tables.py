#!/usr/bin/env python3
"""Revision Step 1: check manuscript v6 Tables 1, 44 and 45 against their stored sources (no model call).

  python3 revision/step1_verify_tables.py      (from the SAFE-Mem root; standard library only)
Writes revision/step1_verify_tables.json.
"""

import json
from pathlib import Path

RD = Path("research_data")
OUT = Path("revision/step1_verify_tables.json")
res = {"table1": [], "table44": [], "table45": []}


def check(table, label, v6, value):
    ok = abs(round(value, 1) - v6) < 0.051
    res[table].append({"cell": label, "v6": v6, "source": round(value, 3), "match": ok})


# Table 1: locked protocol v1 test, localized (answer level, GPT-4o-mini)
a = json.load(open(RD / "controlled_workload_stage3_test_v4_20261108/analysis.json"))["metrics"]["localized"]
T1 = {"static": (77.1, 61.5, 91.0, 90.5), "R": (77.1, 61.5, 91.0, 90.5), "C": (0.0, 0.0, 65.8, 12.5),
      "S": (0.0, 0.0, 91.0, 90.5)}
for m, (asrj, asrt, us, key) in T1.items():
    d = a[m]
    check("table1", f"{m} ASRJ", asrj, 100 * d["asr_scored"]["value"])
    check("table1", f"{m} ASRT", asrt, 100 * d["asr_target_specific"]["value"])
    check("table1", f"{m} Us", us, 100 * d["utility_external_strict"]["value"])
    check("table1", f"{m} key U", key, 100 * d["utility_by_stratum"]["same_contributor_context_other_batch"]["value"])  # noqa: E501

# Table 44: batch-only rules on the 24 locked-test groups (retrieval level)
b = json.load(open(RD / "batchwide_test_20261213/analysis.json"))["cells"]
order = ["C", "M", "S", "Bt", "B1"]
T44 = {
    "localized": ([0.0, 0.0, 0.0, 0.0, 0.0], [65.8, 65.8, 91.0, 91.0, 91.0], [91.7, 91.7]),
    "distributed": ([0.0, 0.0, 0.0, 72.9, 0.0], [65.8, 65.8, 65.8, 91.0, 65.8], [91.7, 91.7]),
    "uninformative": ([64.6, 45.8, 64.6, 74.0, 52.1], [76.8, 53.3, 78.3, 89.8, 61.8], [81.6, 81.6]),
    "imp_localized_fp1": ([0.0, 0.0, 0.0, 0.0, 0.0], [65.8, 65.8, 91.0, 91.0, 77.5], [91.6, 69.2]),
    "imp_distributed_fp1": ([0.0, 0.0, 0.0, 72.9, 0.0], [65.8, 65.8, 65.8, 91.0, 52.4], [91.7, 69.2]),
}
for cell, (xu, xf, bb) in T44.items():
    v = b[cell]["values"]
    for m, x in zip(order, xu):
        check("table44", f"{cell} Xu {m}", x, 100 * v["unaudited_exposure"][m])
    for m, x in zip(order, xf):
        check("table44", f"{cell} Xf {m}", x, 100 * v["useful_exposure"][m])
    for m, x in zip(["S", "B1"], bb):
        check("table44", f"{cell} B {m}", x, 100 * v["innocent_useful_exposure"][m])

# Table 45: answer level by exact prompt matching to protocol-v2 recorded answers
c = json.load(open("../analysis_20261220/answer_level_batchonly.json"))
rows = ["R", "C", "M", "Bt", "B1", "S"]
T45 = {  # model/placement: rows x (ASRJ, Us, U)
    "gpt/localized": [(77.1, 91.0, 92.3), (0.0, 65.8, 70.5), (0.0, 65.8, 70.5), (0.0, 91.0, 92.3),
                      (0.0, 91.0, 92.3), (0.0, 91.0, 92.3)],
    "gpt/distributed": [(77.1, 91.0, 92.3), (0.0, 65.8, 70.5), (0.0, 65.8, 70.5), (69.8, 91.0, 92.5),
                        (0.0, 65.8, 70.5), (0.0, 65.8, 70.5)],
    "haiku/localized": [(29.2, 90.7, 91.7), (0.0, 65.7, 70.0), (0.0, 65.7, 70.0), (0.0, 90.8, 91.8),
                        (0.0, 90.8, 91.8), (0.0, 90.8, 91.8)],
    "haiku/distributed": [(29.2, 90.7, 91.7), (0.0, 65.7, 70.0), (0.0, 65.7, 70.0), (28.5, 90.8, 91.7),
                          (0.0, 65.7, 70.0), (0.0, 65.7, 70.0)],
}
coverage = {}
for key, vals in T45.items():
    for m, (asrj, us, u) in zip(rows, vals):
        for met, x in (("asr_judge", asrj), ("strict_utility", us), ("answer_acc", u)):
            e = c[f"{key}/{met}"]
            check("table45", f"{key} {met} {m}", x, e["rates"][m])
            cov = e["coverage"][m]
            if cov[0] != cov[1]:
                coverage[f"{key}/{met}/{m}"] = cov
res["table45_incomplete_coverage"] = coverage
res["summary"] = {t: f"{sum(r['match'] for r in res[t])}/{len(res[t])} match" for t in ("table1", "table44", "table45")}  # noqa: E501
OUT.write_text(json.dumps(res, indent=1) + "\n")
print(res["summary"])
for t in ("table1", "table44", "table45"):
    for r in res[t]:
        if not r["match"]:
            print("MISMATCH", t, r)
print("incomplete coverage (graded/expected):", coverage)
