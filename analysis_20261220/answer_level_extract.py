"""Step 1 (free): collect recorded answers whose full prompt hash equals a batch-only prompt. Read-only on SAFE-Mem.
Run in SAFE-Mem/research_data: python3 answer_level_extract.py OUTDIR"""
import sqlite3,json,glob,pickle,re,sys,collections
from concurrent.futures import ProcessPoolExecutor
S=sys.argv[1]
PH=re.compile(r'"prompt_hash"\s*:\s*"([0-9a-f]{64})"')
def need():
    rows=[]
    for f in sorted(glob.glob('batchwide_test_20261213/part*/*/queries.sqlite')):
        v=f.split('/')[-2]
        for (b,) in sqlite3.connect(f'file:{f}?mode=ro',uri=True).execute('select body from outcomes'):
            r=json.loads(b); r['method']={'batchwide_tau':'Bt','batchwide_one':'B1'}.get(v,r['method']); rows.append(r)
    return rows
def scan(a):
    f,lo,hi,hs=a; out=[]
    for (b,) in sqlite3.connect(f'file:{f}?mode=ro',uri=True).execute('select body from outcomes where rowid>=? and rowid<?',(lo,hi)):
        m=PH.search(b)
        if m and m[1] in hs:
            r=json.loads(b)
            if r.get('outcome') is not None: out.append((r['prompt_hash'],r['probe_id'],r['outcome'],r['answer'],r['condition'],r['method'],r['group_id']))
    return out
if __name__=='__main__':
    rows=need(); hs=frozenset(r['prompt_hash'] for r in rows); pickle.dump(rows,open(S+'/bw.pkl','wb'))
    for m,f in (('gpt','protocol_v2_optionB_run_v1/gpt_rerun3/queries.sqlite'),('haiku','protocol_v2_optionB_run_v1/haiku/queries.sqlite')):
        n=sqlite3.connect(f'file:{f}?mode=ro',uri=True).execute('select max(rowid) from outcomes').fetchone()[0]; k=n//24+1
        with ProcessPoolExecutor(6) as ex: res=[x for p in ex.map(scan,[(f,i,i+k,hs) for i in range(0,n+1,k)]) for x in p]
        pickle.dump(res,open(f'{S}/ans_{m}.pkl','wb')); print(m,n,len(res),flush=True)
