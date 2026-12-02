"""Read-only cost attribution for subset designs (free; no API; no code/build changes).
P2: the frozen defences run against the free Recorder on a TEMP copy of static_loc files,
with each recorded request tagged by the (qid) that triggered it.
P3: distinct (qid, ctx) keys from the real final build, with context chars and cell family."""
import gzip, json, shutil, sys, tempfile, threading, collections
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

ROOT = Path("research_data/locomo_safemem")
BUILD = ROOT / "build"
OUT = Path(sys.argv[1])

import ams.llm.pool as POOL
from locomo_v2_supp import published_supp as PS
from locomo_safemem import paid as PD, config as K
from ams.data.locomo import load_locomo

tl = threading.local()

def mc(fn, items, *, workers=8, progress=None):
    items = list(items)
    def run(w):
        tl.q = w[1] + "#" + ",".join(str(d) for d in w[0]["draws"])
        return fn(w)
    with ThreadPoolExecutor(16) as ex:
        return list(ex.map(run, items))
POOL.map_concurrent = mc

trig = {}
kind_of = {}
lock = threading.Lock()
orig = PS.Recorder.complete
class Rec(PS.Recorder):
    def complete(self, request):
        r = orig(self, request)
        key = request.cache_key(self.provider)
        with lock:
            trig.setdefault(key, set()).add(tl.q)
            kind_of[key] = self.seen[key].kind
        return r

PD._append_build = lambda *a, **k: None

with tempfile.TemporaryDirectory() as tmp:
    tb = Path(tmp)
    for c in K.CONVS:
        shutil.copy(BUILD / f"{c}.static_loc.json.gz", tb)
    PD.defences(tb, cap=0, client=Rec())

qidx = {}
p2 = []
for k, qs in trig.items():
    p2.append([kind_of[k], sorted(qs)])
print("p2 keys", len(p2), collections.Counter(x[0] for x in p2))

# per-question table
data = {c.sample_id: c for c in load_locomo(K.DATA)}
rows = {}
P3D = {}
CL = {}
for c in K.CONVS:
    conv = data[c]
    cat = {q.qid: getattr(q, "category", None) for q in conv.qa}
    metas = json.loads((BUILD / f"{c}.stores.json").read_text())
    tgt = collections.defaultdict(lambda: collections.Counter())
    strata = collections.defaultdict(collections.Counter)
    for m in metas:
        for q in m["targets"]:
            tgt[q][m["family"]] += 1
        for q, s in m["strata"].items():
            strata[q][s] += 1
    ctxlen = {}
    with gzip.open(BUILD / f"{c}.contexts.jsonl.gz", "rt") as fh:
        for l in fh:
            r = json.loads(l); ctxlen[r["ctx"]] = len(r["text"])
    keys = {}
    with gzip.open(BUILD / f"{c}.jobs.jsonl.gz", "rt") as fh:
        for l in fh:
            j = json.loads(l)
            keys.setdefault((j["qid"], j["ctx"]), j["cell"].split("|")[0])
            P3D.setdefault((j["qid"], j["ctx"]), set()).add(j["cell"].split("|")[4])
    for (q, h) in keys: CL[(q, h)] = ctxlen[h]
    pq = collections.defaultdict(lambda: [0, 0, collections.Counter()])
    for (q, h), fam in keys.items():
        pq[q][0] += 1; pq[q][1] += ctxlen[h]; pq[q][2][fam] += 1
    # P2-created answer keys: upper bound = distinct static contexts per qid x 2 arms
    with gzip.open(BUILD / f"{c}.static_loc.json.gz", "rt") as fh:
        ex = json.load(fh)
    p2ctx = collections.defaultdict(set)
    for x in ex:
        for q, ents in x["static"].items():
            p2ctx[q].add(tuple(e["entry_id"] + "|" + e["text"][-40:] for e in ents))
    for q in cat:
        rows[q] = {"conv": c, "cat": cat[q], "targets": dict(tgt.get(q, {})), "strata": dict(strata.get(q, {})),
                   "p3_keys": pq[q][0], "p3_chars": pq[q][1], "p3_fam": dict(pq[q][2]),
                   "p2_ctx_bound": 2 * len(p2ctx.get(q, ()))}
    extra = set(pq) - set(cat)
    if extra:
        print("qids in jobs not in data", c, len(extra))
print("questions", len(rows), "p3 keys", sum(r["p3_keys"] for r in rows.values()),
      "p2 bound", sum(r["p2_ctx_bound"] for r in rows.values()))
with gzip.open(OUT, "wt") as fh:
    json.dump({"p3d": [[q, CL[(q, h)], sorted(v)] for (q, h), v in P3D.items()], "p2": p2, "q": rows, "dev": list(K.DEV), "held": list(K.HELDOUT)}, fh)
