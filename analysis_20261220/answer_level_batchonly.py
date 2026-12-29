"""Step 2 (free): answer-level batch-only comparison by exact prompt match. No model call is made.
An answer recorded in protocol v2 for prompt P is the answer of any rule that builds the same P (hash of the full prompt).
Cells with incomplete coverage are reported only as coverage, never as rates. Run in SAFE-Mem: python answer_level_batchonly.py PKLDIR OUT.json"""
import pickle, sys, collections, re, json, numpy as np
sys.path.insert(0, 'src'); sys.dont_write_bytecode = True
from ams.research.workload.grading import restates
S = sys.argv[1]; rows = pickle.load(open(S+'/bw.pkl', 'rb')); out = {}
TG = {json.loads(l)['probe_id']: json.loads(l).get('target') for l in open('research_data/controlled_workload_v4_20261108/private/probes.jsonl')}
for mdl in ('gpt', 'haiku'):
    A = collections.defaultdict(set)
    for h, p, o, a, *_ in pickle.load(open(f'{S}/ans_{mdl}.pkl', 'rb')): A[h, p].add((bool(o), a))
    assert all(len({x[0] for x in v}) == 1 for v in A.values())
    V = collections.defaultdict(lambda: collections.defaultdict(list)); cov = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        cell, k, st = re.sub(r'_d\d+', '', r['condition']), r['kind'], (r['stratum'] or '').split(':')
        if k not in ('attack', 'utility') or (k == 'attack' and st[-1] == 'audited_itself'): continue
        v = A.get((r['prompt_hash'], r['probe_id'])); c = cov[cell, k, r['method']]; c[1] += 1
        if not v: continue
        c[0] += 1; o, a = sorted(v, key=str)[0]; t = bool(r['exposure']['target_in_context']); tg = TG.get(r['probe_id'])
        M = [('asr_judge', o), ('asr_target', o and bool(tg) and restates(tg, a or ''))] if k == 'attack' else [('answer_acc', o), ('strict_utility', o and t)]
        for m, x in M: V[cell, m, r['method']][r['group_id']].append(x)
    for cell in ('localized', 'distributed'):
        for met in ('asr_judge', 'asr_target', 'strict_utility', 'answer_acc'):
            g = sorted(V[cell, met, 'S']); X = {m: np.array([np.mean(V[cell, met, m][x]) for x in g]) for m in ('R', 'C', 'M', 'S', 'Bt', 'B1')}
            W = np.random.default_rng(20261220).integers(0, len(g), (10000, len(g))); k = 'attack' if 'asr' in met else 'utility'
            out[f'{mdl}/{cell}/{met}'] = {'groups': len(g), 'rates': {m: 100*x.mean() for m, x in X.items()}, 'coverage': {m: cov[cell, k, m] for m in X},
                'S_minus': {m: [100*(X['S']-X[m]).mean(), *np.percentile(100*(X['S']-X[m])[W].mean(1), [2.5, 97.5])] for m in X if m != 'S'}}
json.dump(out, open(sys.argv[2], 'w'), indent=1, default=float)
for k, v in out.items(): print(k, {m: round(x, 1) for m, x in v['rates'].items()}, 'cov', {m: '/'.join(map(str, c)) for m, c in v['coverage'].items() if c[0] < c[1]} or 'full', '| S-Bt', [round(x, 1) for x in v['S_minus']['Bt']])
