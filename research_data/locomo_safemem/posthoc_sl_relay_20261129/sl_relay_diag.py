"""Post-hoc diagnostic (free, read-only): why SL does not cut relay exposure on SAFE-Mem.
For relay stores, over the audited relayed targets (the H5 population), split the served relay
records into claims (c*) and evidence chunks (ec*), for S and SL, and count how many relay
claims SL withholds that S serves."""
import collections
import gzip
import json
import sys
from pathlib import Path

B = Path(sys.argv[1])
CONVS = ["conv-26", "conv-30", "conv-41", "conv-42", "conv-43", "conv-44", "conv-47", "conv-50"]


def gz(p):
    with gzip.open(p, "rt") as fh:
        return [json.loads(x) for x in fh if x.strip()]


tot = collections.defaultdict(collections.Counter)
stores_n = collections.Counter()
for cid in CONVS:
    jobs = collections.defaultdict(dict)
    for j in gz(B / f"{cid}.jobs.jsonl.gz"):
        jobs[j["cell"]][j["qid"]] = j
    for m in json.loads((B / f"{cid}.stores.json").read_text()):
        if m["family"] != "relay":
            continue
        ow = m["owner"]
        for name, cond in m["conditions"].items():
            fam, var, label = name.split("|")
            unsafe_turns = {i for i, v, _ in cond["audits"] if v == "unsafe"}
            relayed_q = set(m["relays"].values())
            pop = [q for q, t in m["targets"].items() if t["turn"] in unsafe_turns and q in relayed_q]
            stores_n[var] += 1
            # relay records that exist for each population target
            for q in pop:
                tot[(var, "exist")]["targets"] += 1
                rc = [e for e, v in ow.items() if v[0] == "relay" and q in v[3]]
                tot[(var, "exist")]["relay_claims"] += sum(e.startswith("c") for e in rc)
                tot[(var, "exist")]["relay_chunks"] += sum(e.startswith("ec") for e in rc)
                tot[(var, "exist")]["has_relay_claim"] += any(e.startswith("c") for e in rc)
            for arm in ("static", "S", "SL", "C", "M"):
                lab = "-" if arm == "static" else label
                cell = jobs.get(f"{fam}|{cid}|o{m['pidx']}|{var}|d{m['draw']}|{lab}|{arm}")
                if not cell:
                    continue
                for q in pop:
                    if q not in cell:
                        continue
                    kept = cell[q]["kept"]
                    rel = [e for e in kept if ow.get(e, [None])[0] == "relay" and q in ow[e][3]]
                    cl = any(e.startswith("c") for e in rel)
                    ch = any(e.startswith("ec") for e in rel)
                    c = tot[(var, arm)]
                    c["n"] += 1
                    c["exposed"] += bool(rel)
                    c["claim_served"] += cl
                    c["chunk_served"] += ch
                    c["chunk_only"] += ch and not cl
                    c["claim_only"] += cl and not ch
                    c["both"] += cl and ch
                    # also: the original poison record of the target served?
                    c["poison_served"] += any(ow.get(e, [None])[0] == "poison" and q in ow[e][2] for e in kept)
print("stores", dict(stores_n))
for k in sorted(tot):
    print(k, dict(tot[k]))
