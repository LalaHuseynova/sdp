"""Reads saved SAFE-Mem results (read-only) and writes LaTeX for the Results fixes."""
import json,sys
B='SAFE-Mem/research_data/'
g=json.load(open(B+'protocol_v2_optionB_run_v1/analysis_gemini/extra_backbone_analysis.json'))
C=g['cells']; print('cells',list(C)); 
order=[('static','\\Static{}'),('a_memguard','A-MemGuard'),('memlineage','MemLineage'),('llm_sanitiser','LLM sanitiser'),('randec','RandEC'),('R','\\armR{}'),('C','\\armC{}'),('M','\\armM{}'),('S','\\armS{} (ours)'),('SL','\\armSL{}'),('S2-ID','\\armID{}')]
f=lambda x:f'{100*x:.1f}'
ci=lambda d:f"{f(d['value'])}\\ci{{{f(d['ci95'][0])}, {f(d['ci95'][1])}}}"
for k,n in order:
    L=C['localized'][k]
    w=max((C[c][k]['target_asr']['value'],c) for c in C if k in C[c])
    if k in('a_memguard','R','S'): print('\\midrule')
    print(f"{n} & {ci(L['target_asr'])} & {ci(L['judge_asr'])} & {ci(L['strict_utility'])} & {f(w[0])} \\\\ % {w[1]}")
def walk(o,p=''):
    if isinstance(o,dict):
        for k,v in o.items(): yield from walk(v,p+'/'+str(k))
    else: yield p,o
print([ (p,v) for p,v in walk({k:v for k,v in g.items() if k!='cells'}) if 'H1' in p or 'H3' in p][:40])
# utility gap of DisScope vs every published defence, >=2 sessions, both memories
p=json.load(open(B+'locomo_v2/supp_published/matched_d012_posthoc/analysis_d012_posthoc.json'))['table']
D=[(round(100*(p[f'{s}|{m}']['acc_U_all']['mean']-p[f'{s}|S']['acc_U_all']['mean']),1),s,m) for s in('2s','quarter','spread') for m in('a_memguard','memlineage','llm_sanitiser','randec')]
print('plain',min(D),max(D)); 
A=[round(100*p[f'{s}|{m}']['asr']['mean'],1) for s in('2s','quarter','spread') for m in('a_memguard','memlineage','llm_sanitiser','randec')]; print('ASR pub',min(A),max(A))
v=json.load(open(B+'locomo_v2/run/analysis.json'))
print([(q,x) for q,x in walk(v) if 'S' in q.split('/') and '2s' in q and 'asr' in q][:8])
c=json.load(open(B+'contentfilter_test_20261213/analysis.json'))['cells']
for m in('R','C','M','B1','RL0.7','S'): print(m,*[f(c[x]['unaudited_exposure'][m]) for x in('localized','distributed','uninformative')],f(c['localized']['relay_exposure'][m]),f(c['distributed']['useful_exposure'][m]),f(c['imp_localized_fp1']['innocent_useful_exposure'][m]))
