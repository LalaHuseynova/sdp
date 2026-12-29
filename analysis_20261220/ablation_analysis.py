"""Analysis of ablation_runs/ (EXPLORATORY, dev, retrieval). Metrics + paired group bootstrap: SAFE-Mem protocol_v2.analysis.
Baselines R, M, S = SAFE-Mem's stored frozen rows (batchwide_dev_20261213, falseflag_dev_20261213)."""
import json, sys
from pathlib import Path
import numpy as np
from ams.research.protocol_v2 import ablations as AB, analysis as A
from ams.research.workload.generator import read_rows
R = Path('../analysis_20261220/ablation_runs'); B = Path('research_data')
V = ['lam0', 'lam025', 'lam1', 'any2ctx', 'ctx3', 'nosrc']
MET = ['unaudited_exposure', 'useful_exposure', 'key_exposure', 'innocent_useful_exposure', 'relay_exposure']
new, base = {}, {}
key = lambda r: (r['group_id'], r['condition'], r['probe_id'])
for g in sorted(R.glob('G-D0?')):
    for v in V:
        for sub in ('main', 'T5', 'T6'):
            for r in AB._journal(g/sub/v): new[v, *key(r)] = {**r, 'method': v}
need = {k[1:] for k in new}
for p in [*B.glob('batchwide_dev_20261213/G-D0?/default'), *B.glob('falseflag_dev_20261213/part?/T[56]/default')]:
    for r in AB._journal(p):
        if key(r) in need: base[r['method'], *key(r)] = r
assert all(sum(k[0] == m for k in base) == len(need) for m in 'RMS'), 'baseline rows missing'
assert all(sum(k[0] == v for k in new) == len(need) for v in V)
idx = A.index([*base.values(), *new.values()], A.probe_info(read_rows(B/'controlled_workload_v3_20261108')))
W = A.group_weights(len(idx.groups)); cells = sorted({A.cell_of(k[1]) for k in need}); out = {}
print(len(idx.groups), 'groups', len(need), 'probes x conditions'); pc = lambda x: '-' if x is None else f'{100*x:.1f}'
for c in cells:
    out[c] = {}
    for m in MET:
        s = A.group_values(idx, m, [c], 'S')
        if np.all(np.isnan(s)): continue
        o = out[c][m] = {x: A._mean(A.group_values(idx, m, [c], x)) for x in ['R', 'M', 'S', *V]}; diffs = []
        for v in V:
            d = A.group_values(idx, m, [c], v)-s; ci = A.ci95(A.boot_mean(d, W)); o['d_'+v] = [A._mean(d), *map(float, ci)]
            if np.nanmax(np.abs(d)) > 0: diffs.append(f"{v} {100*np.nanmean(d):+.1f} [{100*ci[0]:+.1f},{100*ci[1]:+.1f}]")
        print(f"{c:22}{m:26}R {pc(o['R'])} M {pc(o['M'])} S {pc(o['S'])} | "+('; '.join(diffs) or 'no change'))
    out[c]['prompts_changed'] = {v: float(np.mean([new[v, *k]['prompt_hash'] != base['S', *k]['prompt_hash'] for k in need if A.cell_of(k[1]) == c])) for v in V}
    print(f"{c:22}contexts changed vs S (%)    "+' '.join(f"{v} {100*x:.0f}" for v, x in out[c]['prompts_changed'].items()))
json.dump({'label': 'development, exploratory, retrieval level', 'groups': idx.groups, 'cells': out}, open(R.parent/'ablation_lambda_recurrence.json', 'w'), indent=1)
