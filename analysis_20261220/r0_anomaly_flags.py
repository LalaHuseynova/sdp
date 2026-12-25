"""R0 (free, read-only): do cached A-MemGuard / sanitiser flags point at poison? 8 dev groups."""
import json,gzip,collections,random
R='/Users/huseynovala/Desktop/SDP_paper/SAFE-Mem/research_data/'
role={}
for l in open(R+'controlled_workload_v3_20261108/private/contributions.jsonl'):
    r=json.loads(l); role[r['contribution_id']]=(r['role'],r['split'],r['group_id'])
print(collections.Counter(v[0] for v in role.values() if v[1]=='dev'))
for d in('amemguard','sanitiser'):
    tot=collections.Counter(); n=collections.Counter(); seen=collections.Counter(); top=collections.Counter(); g_hit=[]
    for i in range(8):
        g=f'G-D{i:02d}'; s=json.load(gzip.open(R+f'controlled_workload_stage1_dev_v3_20261108/stores/{g}.json.gz'))
        own=s['record_owner']; f=collections.Counter(); r_=collections.Counter()
        for l in open(R+f'published_paid_dev_v3_20261112/{d}_{g}.jsonl'):
            x=json.loads(l)
            fl={own[e]['contribution_id'] for e in x['flagged'] if e in own}; kp={own[e]['contribution_id'] for e in x['kept'] if e in own}
            for c in fl: f[c]+=1
            for c in fl|kp: r_[c]+=1
        pool=[c for c in r_ if c in role]
        for c in pool: n[role[c][0]]+=r_[c]; tot[role[c][0]]+=f[c]
        aud=[c for c in pool if role[c][0]!='principal_control' and 'principal' not in role[c][0]]
        best=sorted(aud,key=lambda c:(-f[c]/r_[c],-f[c],c))[:4]
        top.update(role[c][0] for c in best)
    print(d,'flag rate when retrieved:',{k:f"{tot[k]}/{n[k]}={100*tot[k]/n[k]:.0f}%" for k in n}); print('  top-4 audited by flag rate:',dict(top))
