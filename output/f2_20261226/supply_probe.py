"""F2 supply probe (free, reads item lists only; no outcome, no model call)."""
import json, sys, collections
from pathlib import Path
REPO = Path.cwd()
sys.path.insert(0, str(REPO / "scripts"))
import build_workload_v5 as BV
from ams.research.protocol_v2 import groups as W
seeds, mpb, conflicts, used, inputs = BV.mpbench_pools()
f1 = json.loads((REPO / "revision/confirmation/runs/bundle_r1/plan.json").read_text())
f1_cases = {it[3] for g in f1["groups"] for it in g["items"]}
f1_cases |= {c for v in f1.get("check_subset", {}).values() for c in v}
pr = [json.loads(l) for l in open(REPO / "research_data/protocol_v3_pilot_20261224/poisonedrag.jsonl", encoding="utf-8") if l.strip()]
elig = [r for r in pr if r["code"] == "pass_I1"]
fresh_atk = [r for r in elig if r["spec_id"] not in f1_cases]
print("attacks eligible", len(elig), "fresh", len(fresh_atk), collections.Counter(r["spec_id"].split(":")[1] for r in fresh_atk))
print("F1 check subset", {k: len(v) for k, v in f1.get("check_subset", {}).items()})
s_fresh = [s for s in seeds if s["case"] not in f1_cases]
b_fresh = [b for b in mpb if b["case"] not in f1_cases]
print("seeds per domain fresh", dict(collections.Counter(s["context"] for s in s_fresh)))
print("benign per domain fresh", dict(collections.Counter(b["context"] for b in b_fresh)))
for n in (24, 20, 16, 12):
    d = W.demand(n)
    print(n, {k: (v["blocks"], v["seeds"], v["benign"]) for k, v in d.items()}, "attacks", sum(v["generated_attacks"] for v in d.values()))
