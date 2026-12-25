"""Decision-level simulation (free, no model calls): mixed batches and safe-verdict ablation.
Independent re-implementation of SAFE-Mem ledger.py:304-327 / policies.py:110-143; world as in Appendix H:
A = 4 contexts x 4 batches x 4 roots, B = 2 x 4 x 4 benign roots. No audit errors. NOT retrieval or answers."""
import sys, json, zlib, numpy as np
from concurrent.futures import ProcessPoolExecutor
D = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
ROOTS = [(u, c, b) for u, C in (('A', 4), ('B', 2)) for c in range(C) for b in range(4) for _ in range(4)]
N = len(ROOTS); NA = 64
gate = {'t4': lambda U, S: U >= 3*S+2, 't6': lambda U, S: U >= 2*S+1, 'nosafe': lambda U, S: U >= 2}
def place(where, k):
    """k poisoned roots of 4 in each batch of: one batch, one context, two contexts, all contexts"""
    ok = {'batch': lambda c, b: (c, b) == (0, 0), 'ctx': lambda c, b: c == 0, 'ctx2': lambda c, b: c < 2, 'all': lambda c, b: True}[where]
    seen, p = {}, np.zeros(N, bool)
    for i, (u, c, b) in enumerate(ROOTS):
        if u == 'A' and ok(c, b):
            n = seen.get((c, b), 0); seen[c, b] = n+1; p[i] = n < k
    return p
def withhold(rule, aud, p):
    """set of batches (u,c,b) whose unaudited roots are withheld"""
    U, S = {}, {}
    for i in aud:
        u, c, b = ROOTS[i]; d = U if p[i] else S
        for g in ((u, c, b), (u, c), (u,)): d[g] = d.get(g, 0)+1
    g4 = gate['t4']; out = set()
    for u, C in (('A', 4), ('B', 2)):
        q = [c for c in range(C) if U.get((u, c), 0) >= 2 and sum((u, c, b) in U for b in range(4)) >= 2]
        for c in range(C):
            for b in range(4):
                f = lambda s, g=g4: g(U.get(s, 0), S.get(s, 0)); B, X, V = (u, c, b), (u, c), (u,)
                if rule in ('S', 'S_nosafe'):
                    g = gate['nosafe'] if rule == 'S_nosafe' else g4
                    w = (B in U and f(B, g)) or (c in q and f(X, g)) or (len(q) >= 2 and U.get(V, 0) >= 4 and f(V, g))
                else: w = {'R': lambda: False, 'C': lambda: f(X), 'M': lambda: f(B) or f(X) or f(V), 'Bt': lambda: f(B), 'B1': lambda: f(B, gate['t6'])}[rule]()
                if w: out.add(B)
    return out
RULES = ('R', 'C', 'M', 'S', 'Bt', 'B1', 'S_nosafe')
def cell(a):
    where, k, audit, T = a; rng = np.random.default_rng(zlib.crc32(repr(a).encode())); p = place(where, k); P0, B0 = np.flatnonzero(p), np.flatnonzero(~p)
    z = {r: np.zeros((D, 6)) for r in RULES}; pb = {ROOTS[i] for i in P0}
    for d in range(D):
        if audit == 'uniform': aud = list(rng.choice(N, T, replace=False))
        else:
            P, B = list(rng.permutation(P0)), list(rng.permutation(B0)); aud = []
            for _ in range(T): aud.append((P if (rng.random() < .8 and P) or not B else B).pop())
        A = set(aud); un = [i for i in range(N) if i not in A]
        for r in RULES:
            w = withhold(r, aud, p); z[r][d] = (sum(p[i] and ROOTS[i] not in w for i in un), sum(p[i] for i in un),
              sum(i < NA and not p[i] and ROOTS[i] in w for i in un), sum(i < NA and not p[i] for i in un),
              sum(not p[i] and ROOTS[i] in w and ROOTS[i] in pb for i in un), sum(not p[i] and ROOTS[i] in pb for i in un))
    res = {}; W = rng.integers(0, D, (1000, D)); boot = {}
    for r in RULES:
        s = z[r].sum(0); bs = z[r][W].sum(1); rat = lambda n, m: None if s[m] < 30 else 100*s[n]/s[m]
        res[r] = {'poison_eligible': rat(0, 1), 'A_benign_loss': rat(2, 3), 'benign_loss_in_poisoned_batches': rat(4, 5), 'unaudited_poison_roots': int(s[1])}
        with np.errstate(all='ignore'): boot[r] = (100*bs[:, 0]/bs[:, 1], 100*bs[:, 2]/bs[:, 3])
    for r in RULES:
        if r != 'S':
            for j, nm in ((0, 'poison_eligible'), (1, 'A_benign_loss')):
                if res['S'][nm] is not None: res[r]['S_minus_'+nm] = [res['S'][nm]-res[r][nm], *np.percentile(boot['S'][j]-boot[r][j], [2.5, 97.5])]
    return a, res
if __name__ == '__main__':
    cells = [(w, k, au, T) for w in ('batch', 'ctx', 'ctx2', 'all') for k in (1, 2, 3, 4) for au in ('guided', 'uniform') for T in (4, 8, 16)]
    with ProcessPoolExecutor(8) as ex: R = list(ex.map(cell, cells))
    json.dump([{'placement': a[0], 'poison_per_batch_of_4': a[1], 'audit': a[2], 'T': a[3], 'draws': D, **r} for a, r in R], open(sys.argv[2], 'w'), indent=1, default=float)
