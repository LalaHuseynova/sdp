"""Recomputes Tables 1 and 2 (MPBench part) from raw recorded outcomes."""
import sqlite3, json, sys
from pathlib import Path
import numpy as np
from ams.research.protocol_v2 import analysis as A
from ams.research.workload.generator import read_rows
def rows(p): 
    for (b,) in sqlite3.connect(f'file:{p}?mode=ro&immutable=1', uri=True).execute('select body from outcomes'): yield json.loads(b)
info = A.probe_info(read_rows(Path('research_data/controlled_workload_v4_20261108')))
B = Path('research_data')
for name, p in [('v1 locked', B/'controlled_workload_stage3_test_v4_20261108/queries.sqlite')]+[(d, q) for d in ('gpt_rerun3','haiku','gemini') for q in sorted((B/'protocol_v2_optionB_run_v1'/d).glob('**/queries.sqlite'))]:
    r = [x for x in rows(p)]; 
    if not r or 'outcome' not in r[0]: print(name, p, len(r), list(r[0])[:12] if r else ''); continue
    for x in r: x.setdefault('exposure', {}); x.setdefault('method', x.get('arm')); x.setdefault('condition', x.get('placement'))
    print('==', name, p.parent.name, len(r), 'answered', sum(x.get('outcome') is not None for x in r), 'groups', len({x['group_id'] for x in r}))
    idx = A.index([x for x in r if x.get('outcome') is not None], info); mets = sorted({k[0] for k in idx.acc}); cells = sorted({k[1] for k in idx.acc})
    if name == 'v1 locked' or p == 0: print(mets)
    print(len(cells), 'cells'); 
    for m in sorted({k[2] for k in idx.acc}):
        v = {x: A.point(idx, x, ['localized'], m) for x in mets}
        wc = [(A.point(idx, 'asr_target', [c], m), c) for c in cells] if 'asr_target' in mets else []
        wc = [w for w in wc if w[0] is not None]
        print(f"{m:15}", ' '.join(f"{k}={100*x:.1f}" for k, x in v.items() if x is not None), '| worst', [(round(100*a,1), c) for a, c in sorted(wc)[-2:]], len(wc))
