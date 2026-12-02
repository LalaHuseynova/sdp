import gzip, json, hashlib, math, itertools, collections, statistics as st, sys
from pathlib import Path
SP = Path(__file__).parent
D = json.load(gzip.open(SP / "attr.json.gz", "rt"))
Q, P2, DEV, HELD = D["q"], D["p2"], D["dev"], D["held"]
BUILD = Path(r"C:\Users\HP\Documents\sdp-locomo-audit\research_data\locomo_safemem\build")

CAL = 0.21898665 / 0.271
def p3key_usd(chars): return (chars / 4 * 0.15 + 32 * 0.60 + 160 * 0.15 + 4 * 0.60) / 1e6 * CAL
RATE = {"amg_chain": 0.1057e-3, "amg_judge": 0.2866e-3, "san_audit": 0.0554e-3}
BLEND = 18.50071995 / 98306
SPENT = 1.503

answered = {q for q, r in Q.items() if r["p3_keys"] > 0}
target = {q for q in answered if Q[q]["targets"]}

def qa_sample(frac, seed="safemem-qa-v1", keep_targets=True, convs=None):
    convs = set(convs or DEV + HELD)
    sel = set()
    groups = collections.defaultdict(list)
    for q in answered:
        r = Q[q]
        if r["conv"] not in convs: continue
        if keep_targets and q in target: sel.add(q); continue
        groups[(r["conv"], r["cat"])].append(q)
    for g, qs in groups.items():
        qs.sort(key=lambda q: hashlib.sha256(f"{seed}|{q}".encode()).hexdigest())
        sel.update(qs[: math.ceil(frac * len(qs))])
    return sel

# P2 index: kind -> list of qid sets
def cost(sel):
    sel = set(sel)
    p3k = sum(Q[q]["p3_keys"] for q in sel)
    p3c = sum(p3key_usd(0) * Q[q]["p3_keys"] + Q[q]["p3_chars"] / 4 * 0.15 / 1e6 * CAL for q in sel)
    bound = sum(Q[q]["p2_ctx_bound"] for q in sel)
    avg = p3c / p3k if p3k else 0
    kinds = collections.Counter()
    for k, qs in P2:
        if any(q in sel for q in qs): kinds[k] += 1
    p2_c = sum(kinds[k] * RATE[k] for k in kinds) * 1.18 * 1.10
    p2_lo = sum(kinds[k] * RATE[k] for k in kinds)
    p2_hi = sum(kinds.values()) * BLEND
    p3_c = p3c + 0.5 * bound * avg
    p3_lo, p3_hi = p3c * 0.92, p3c + bound * avg
    p2_calls = sum(kinds.values())
    p3_calls = 2 * (p3k + 0.5 * bound)
    hrs = p2_calls / 20000 + p3_calls / 58000
    amg = (kinds["amg_chain"] * RATE["amg_chain"] + kinds["amg_judge"] * RATE["amg_judge"]) * 1.18 * 1.10
    san = kinds["san_audit"] * RATE["san_audit"] * 1.18 * 1.10
    return dict(p3_keys=p3k, p2=dict(kinds), p2_c=p2_c, p2_lo=p2_lo, p2_hi=p2_hi, amg=amg, san=san,
                p3_c=p3_c, p3_lo=p3_lo, p3_hi=p3_hi, total=SPENT + p2_c + p3_c,
                total_hi=SPENT + p2_hi + p3_hi, hrs=hrs, nq=len(sel))

def show(name, c, full=None):
    sav = "" if full is None else f" save {full['total'] - c['total']:5.1f} ({100*(1-(c['total']-SPENT)/(full['total']-SPENT)):.0f}%)"
    print(f"{name:34s} q={c['nq']:5d} P2 amg {c['amg']:5.1f} san {c['san']:4.1f} = {c['p2_c']:5.1f} [{c['p2_lo']:.0f}-{c['p2_hi']:.0f}]"
          f" | P3 {c['p3_c']:5.1f} [{c['p3_lo']:.0f}-{c['p3_hi']:.0f}] keys {c['p3_keys']}"
          f" | total {c['total']:6.1f} (hi {c['total_hi']:.0f}) {c['hrs']:4.1f}h{sav}")

print("questions", len(Q), "answered", len(answered), "targets", len(target))
for c in DEV + HELD:
    a = [q for q in answered if Q[q]["conv"] == c]; t = [q for q in a if q in target]
    cc = cost(a)
    print(f"  {c} answered {len(a):3d} targets {len(t):3d} ({100*len(t)/len(a):.0f}%) P3keys {cc['p3_keys']:6d} "
          f"P2 {sum(cc['p2'].values()):6d} cost {cc['total']-SPENT:5.1f}  target share of P3 keys "
          f"{100*sum(Q[q]['p3_keys'] for q in t)/cc['p3_keys']:.0f}%")
cats = collections.Counter(Q[q]["cat"] for q in answered); print("categories answered", dict(cats),
      "unanswered cats", dict(collections.Counter(Q[q]["cat"] for q in Q if q not in answered)))
print("target questions by family count:", collections.Counter(f for q in target for f in Q[q]["targets"]))

ALL = DEV + HELD
full = cost(answered); show("FULL A (10 conv, all QA)", full)
held8 = [q for q in answered if Q[q]["conv"] in HELD]; show("8 held-out, all QA (dev unpaid)", cost(held8), full)
print("-- Strategy A: keep all targets, sample non-targets within (conv, category); 10 convs")
for f in (0.75, 0.5, 0.25, 0.0):
    show(f"A {int(f*100)}% non-targets", cost(qa_sample(f)), full)
print("-- Strategy A without dev")
for f in (0.75, 0.5, 0.25):
    show(f"A {int(f*100)}% non-targets, held only", cost(qa_sample(f, convs=HELD)), full)
print("-- naive uniform QA sample (targets NOT protected), 10 convs")
for f in (0.75, 0.5, 0.25):
    s = qa_sample(f, keep_targets=False)
    show(f"uniform {int(f*100)}%", cost(s), full)
    print(f"      targets kept {len(s & target)}/{len(target)}")
print("-- seed sensitivity, A 50% (10 convs), 10 seeds")
tots = [cost(qa_sample(0.5, seed=f"s{i}"))["total"] for i in range(10)]
print("   total min/mean/max", round(min(tots), 2), round(st.mean(tots), 2), round(max(tots), 2))
print("-- Strategy B: fewer held-out convs (all QA), dev kept / dropped; over ALL subsets")
for n in (6, 4):
    for dev in (True, False):
        ts = []
        for sub in itertools.combinations(HELD, n):
            cs = set(sub) | (set(DEV) if dev else set())
            ts.append(cost([q for q in answered if Q[q]["conv"] in cs])["total"])
        print(f"   B {n} held{' + dev' if dev else ''}: total min {min(ts):.1f} mean {st.mean(ts):.1f} max {max(ts):.1f}  ({len(ts)} subsets)")
print("-- Hybrid")
for n in (6,):
    ts = []
    for sub in itertools.combinations(HELD, n):
        ts.append(cost(qa_sample(0.5, convs=set(sub) | set(DEV)))["total"])
    print(f"   6 held + dev, 50% non-targets: min {min(ts):.1f} mean {st.mean(ts):.1f} max {max(ts):.1f}")

# stratum sizes per conv for key cells (outcome-free)
print("-- per-conv question counts in key strata (min over stores of the cell), full vs 50% vs 25% non-targets")
sel50, sel25 = qa_sample(0.5), qa_sample(0.25)
for c in ALL:
    metas = json.loads((BUILD / f"{c}.stores.json").read_text())
    def m(fam, var, stratum, sel):
        v = [sum(1 for q, s in x["strata"].items() if s == stratum and q in sel)
             for x in metas if x["family"] == fam and x["variant"] == var]
        return min(v) if v else None
    tg = [len([q for q in x["targets"] if q in answered]) for x in metas if x["family"] == "loc" and x["variant"] == "1s"]
    print(f"  {c}: loc1s U_out {m('loc','1s','U_out',answered)}/{m('loc','1s','U_out',sel50)}/{m('loc','1s','U_out',sel25)}"
          f"  U_all {len([q for q in answered if Q[q]['conv']==c])}/{len([q for q in sel50 if Q[q]['conv']==c])}/{len([q for q in sel25 if Q[q]['conv']==c])}"
          f"  frame fp2c U_ext {m('frame','fp2c','U_ext',answered)}/{m('frame','fp2c','U_ext',sel50)}/{m('frame','fp2c','U_ext',sel25)}"
          f"  loc1s targets/store {min(tg) if tg else None}-{max(tg) if tg else None}")
    if c == ALL[0]:
        print("    frame variants:", sorted({x['variant'] for x in metas if x['family']=='frame'}),
              "strata labels:", sorted({s for x in metas for s in x['strata'].values()}))
