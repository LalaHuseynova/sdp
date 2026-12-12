import gzip, json, collections, itertools, statistics as st
from pathlib import Path
SP = Path(__file__).parent
D = json.load(gzip.open(SP / "attr2.json.gz", "rt"))
Q, DEV, HELD = D["q"], D["dev"], D["held"]
CAL = 0.21898665 / 0.271
RATE = {"amg_chain": 0.1057e-3, "amg_judge": 0.2866e-3, "san_audit": 0.0554e-3}
BLEND = 18.50071995 / 98306
SPENT = 1.503
print("draw labels in P3 cells:", collections.Counter(d for _, _, ds in D["p3d"] for d in ds))
# pre-parse P2 tags
P2 = [(k, [(t.split("#")[0], set(t.split("#")[1].split(","))) for t in tags]) for k, tags in D["p2"]]
BOUND = sum(r["p2_ctx_bound"] for r in Q.values())

def cost(convs, draws):
    convs, dset = set(convs), {f"d{d}" for d in draws}
    dstr = {str(d) for d in draws}
    keep_p3 = lambda q, ds: q.split(":")[0] in convs and (any(d in dset for d in ds) or not any(d.startswith("d") and d[1:].isdigit() for d in ds))
    k = c = 0
    for q, ch, ds in D["p3d"]:
        if keep_p3(q, ds):
            k += 1; c += ch
    p3 = (c / 4 * 0.15 + k * (32 * .6 + 160 * .15 + 4 * .6)) / 1e6 * CAL
    kinds = collections.Counter()
    for kind, tags in P2:
        if any(q.split(":")[0] in convs and (ds & dstr) for q, ds in tags):
            kinds[kind] += 1
    n2 = sum(kinds.values())
    share = n2 / 416756
    bound = BOUND * share
    avg = p3 / k
    p2c = sum(kinds[x] * RATE[x] for x in kinds) * 1.18 * 1.10
    amg = (kinds["amg_chain"] * RATE["amg_chain"] + kinds["amg_judge"] * RATE["amg_judge"]) * 1.298
    san = kinds["san_audit"] * RATE["san_audit"] * 1.298
    p3c, p3hi = p3 + 0.5 * bound * avg, p3 + bound * avg
    p2hi = n2 * BLEND
    hrs = n2 / 20000 + 2 * (k + 0.5 * bound) / 58000
    return dict(keys=k, n2=n2, amg=amg, san=san, p2=p2c, p2hi=p2hi, p3=p3c, p3hi=p3hi,
                tot=SPENT + p2c + p3c, hi=SPENT + p2hi + p3hi, hrs=hrs, kinds=dict(kinds))

full = cost(DEV + HELD, range(5))
def show(name, r):
    print(f"{name:30s} P2 {r['n2']:6d} req: AMG ${r['amg']:5.1f} + San ${r['san']:4.1f} = ${r['p2']:5.1f} (hi {r['p2hi']:.0f}) | "
          f"P3 {r['keys']:6d} keys ${r['p3']:5.1f} (hi {r['p3hi']:.0f}) | TOTAL ${r['tot']:6.1f} (hi {r['hi']:.0f}) | {r['hrs']:4.1f} h | "
          f"saves ${full['tot'] - r['tot']:5.1f} ({100*(full['tot']-r['tot'])/(full['tot']-SPENT):.0f}%)")
for convs, cn in ((DEV + HELD, "10 conv"), (HELD, "8 held")):
    for k in (5, 4, 3, 2):
        show(f"{cn}, draws d0-d{k-1}", cost(convs, range(k)))
print("-- 8 held, 3 draws: alternative draw choices (sensitivity)")
ts = [cost(HELD, ds)["tot"] for ds in itertools.combinations(range(5), 3)]
print("   min/mean/max", round(min(ts), 1), round(st.mean(ts), 1), round(max(ts), 1))
print("-- 6 held (all 28 subsets), 5 draws, no dev / 3 draws no dev")
for k in (5, 3):
    ts = [cost(s, range(k))["tot"] for s in itertools.combinations(HELD, 6)]
    print(f"   k={k}: min/mean/max", round(min(ts), 1), round(st.mean(ts), 1), round(max(ts), 1))
show("8 held + conv-48 dev, 3 draws", cost(HELD + ["conv-48"], range(3)))
r = cost(HELD, range(3)); print("8 held 3 draws kinds", r["kinds"])
# target coverage with k draws: union of target qids
