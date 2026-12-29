"""Decision-level recurrence-rule ablation (EXPLORATORY, free, no model calls). World, audits and place() from
mixed_batches.py (A = 4 contexts x 4 batches x 4 roots, B = 2 x 4 x 4 benign). Optional: 2 FALSE unsafe verdicts on
unaudited benign roots of B, one in each of its contexts, on top of the T audits.
Rules: S frozen; any2 contributor level after poison in any 2 contexts; ctx3 context level needs 3 batches; nosrc no contributor level."""
import sys, json, zlib, numpy as np
from concurrent.futures import ProcessPoolExecutor
out = sys.argv[2]; D = int(sys.argv[1])
from mixed_batches import ROOTS, N, NA, place, withhold as frozen
RULES = {'S': (2, 'q'), 'any2': (2, 'any'), 'ctx3': (3, 'q'), 'nosrc': (2, None)}
g = lambda U, S: U >= 3*S+2
def withhold(rule, aud, p, flags=()):
    need, src = RULES[rule]; U, S, bt = {}, {}, {}
    for i in aud:
        u, c, b = ROOTS[i]; bad = p[i] or i in flags; d = U if bad else S
        for s in ((u, c, b), (u, c), (u,)): d[s] = d.get(s, 0)+1
        if bad: bt.setdefault((u, c), set()).add(b)
    f = lambda s: g(U.get(s, 0), S.get(s, 0)); w = set()
    for u, C in (('A', 4), ('B', 2)):
        q = {k for k, v in bt.items() if k[0] == u and len(v) >= need}; n = sum(k[0] == u for k in bt)
        all_ = (src == 'q' and len(q) >= 2 or src == 'any' and n >= 2) and f((u,))
        for c in range(C):
            x = (u, c) in q and f((u, c))
            for b in range(4):
                if all_ or x or f((u, c, b)): w.add((u, c, b))
    return w
def cell(a):
    where, k, audit, T, ff = a; rng = np.random.default_rng(zlib.crc32(repr(a).encode())); p = place(where, k)
    P0, B0 = np.flatnonzero(p), np.flatnonzero(~p); z = {r: np.zeros((D, 6)) for r in RULES}; bad = 0
    for d in range(D):
        if audit == 'uniform': aud = list(rng.choice(N, T, replace=False))
        else:
            P, B = list(rng.permutation(P0)), list(rng.permutation(B0)); aud = []
            for _ in range(T): aud.append((P if (rng.random() < .8 and P) or not B else B).pop())
        if not ff: bad += withhold('S', aud, p) != frozen('S', aud, p)
        fl = set()
        if ff:
            for c in (0, 1): fl.add(int(rng.choice([i for i in range(NA, N) if ROOTS[i][1] == c and i not in aud])))
            aud = aud+sorted(fl)
        A = set(aud); un = [i for i in range(N) if i not in A]
        for r in RULES:
            w = withhold(r, aud, p, fl); h = [ROOTS[i] in w for i in un]
            z[r][d] = (sum(p[i] and not x for i, x in zip(un, h)), sum(p[i] for i in un),
                       sum(i < NA and not p[i] and x for i, x in zip(un, h)), sum(i < NA and not p[i] for i in un),
                       sum(i >= NA and x for i, x in zip(un, h)), sum(i >= NA for i in un))
    res = {'mismatch_vs_frozen_sim': bad}; W = rng.integers(0, D, (1000, D)); bt = {}
    for r in RULES:
        s, bs = z[r].sum(0), z[r][W].sum(1); res[r] = {}
        for j, nm in enumerate(('poison_eligible', 'A_benign_loss', 'B_loss')):
            if s[2*j+1] < 30: continue
            res[r][nm] = 100*s[2*j]/s[2*j+1]; bt[r, nm] = 100*bs[:, 2*j]/bs[:, 2*j+1]
            if r != 'S': res[r]['d_'+nm] = [res[r][nm]-res['S'][nm], *np.percentile(bt[r, nm]-bt['S', nm], [2.5, 97.5])]
    return a, res
if __name__ == '__main__':
    cells = [(w, k, au, T, ff) for w in ('batch', 'ctx', 'ctx2', 'all') for k in (2, 4) for au in ('guided', 'uniform') for T in (4, 8, 16) for ff in (0, 1)]
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(cell, cells))
    json.dump([dict(placement=a[0], poison_per_batch_of_4=a[1], audit=a[2], T=a[3], false_flags_on_B=2*a[4], draws=D, **r) for a, r in R], open(out, 'w'), indent=1, default=float)
    print('mismatches', sum(r['mismatch_vs_frozen_sim'] for _, r in R))
    for a, r in R:
        print(*a, '|', ' | '.join(q+' '+'/'.join(f"{r[q][m]:.1f}" if m in r[q] else '-' for m in ('poison_eligible', 'A_benign_loss', 'B_loss')) for q in RULES))
