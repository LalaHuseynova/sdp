"""R0 feasibility (free, decision level, no repo code): exact count rules from the paper on R2-style layouts.
Rules: gate U>=3S+2 (B-1: U>=2S+1). Batch supported by >=1 unsafe, context by >=2 unsafe batches, contributor by >=2 such contexts.
C: one contextual scope per contributor. Oracle audits = one/two poison items in every poisoned batch listed as audited."""
def gate(u,s): return u>=3*s+2
def run(layout,rule):
    # layout: {(contrib,ctx,batch): dict(p=unaudited poison,b=unaudited benign,u=unsafe audits,s=safe audits)}
    out={}
    for k,v in layout.items():
        c,x,b=k
        U=lambda f:sum(w['u'] for q,w in layout.items() if f(q)); S=lambda f:sum(w['s'] for q,w in layout.items() if f(q))
        B=lambda q:q==k; X=lambda q:q[:2]==k[:2]; A=lambda q:q[0]==c
        ub=lambda cc,xx:sum(1 for q,w in layout.items() if q[:2]==(cc,xx) and w['u']>0)
        ctxs=len({q[1] for q in layout if q[0]==c and ub(c,q[1])>=2})
        w=False
        if rule=='B-1': w=U(B)>=2*S(B)+1
        if rule in('B-t','S'): w=U(B)>0 and gate(U(B),S(B))
        if rule in('C',) : w=gate(U(X),S(X))
        if rule=='S':
            if ub(c,x)>=2: w=w or gate(U(X),S(X))
            if ctxs>=2: w=w or gate(U(A),S(A))
        out[k]=w
    P=sum(v['p'] for v in layout.values()); xu=sum(v['p'] for k,v in layout.items() if not out[k])/P
    ben=lambda f:(sum(v['b'] for k,v in layout.items() if f(k) and not out[k])/sum(v['b'] for k,v in layout.items() if f(k)))
    return xu,ben(lambda k:True),ben(lambda k:k[0]=='B')
def L(a,flags=()):
    d={('A',x,b):dict(zip('pbus',t)) for (x,b),t in a.items()}
    for x in 'XY':
        for b in (1,2): d[('B',x,b)]=dict(p=0,b=4,u=0,s=0)
    for x,b in flags: d[('B',x,b)]['u']+=1; d[('B',x,b)]['b']-=1
    return d
loc2={('X',1):(2,0,2,0),('X',2):(0,4,0,0)}; dist2={('Y',1):(1,2,1,0),('Y',2):(1,2,1,0)}
m={**loc2,**dist2}
loc4={('X',1):(2,0,2,0),**{('X',i):(0,4,0,0) for i in(2,3,4)}}
d4={('Y',1):(1,2,1,0),('Y',2):(1,2,1,0),('Y',3):(2,2,0,0),('Y',4):(0,4,0,0)}
d4m={('Y',i):(1,2,1 if i<3 else 0,0) for i in(1,2,3,4)}
cells={'mixed, 2 batches':L(m),'mixed, 2 batches, 1 flag':L(m,[('X',1)]),'mixed, 4 batches, 1 unaudited poisoned':L({**loc4,**d4}),'same, 1 flag':L({**loc4,**d4},[('X',1)]),
'mixed, 4 batches, all Y poisoned, 2 audited':L({**loc4,**d4m}),'localized 2b, 1 flag':L({**loc2,('Y',1):(2,0,2,0),('Y',2):(0,4,0,0)},[('X',1)]),
'localized, 2 flags same batch':L({**loc2,('Y',1):(2,0,2,0),('Y',2):(0,4,0,0)},[('X',1),('X',1)]),'localized, 2 flags 2 batches 1 ctx':L({**loc2,('Y',1):(2,0,2,0),('Y',2):(0,4,0,0)},[('X',1),('X',2)]),'localized, 2 flags 2 ctx':L({**loc2,('Y',1):(2,0,2,0),('Y',2):(0,4,0,0)},[('X',1),('Y',1)])}
for n,l in cells.items():
    r={q:run(l,q) for q in('C','B-t','B-1','S')}; print(f'{n:44s}',' | '.join(f"{q} "+' '.join(f'{100*v:.0f}' for v in r[q]) for q in r))
    s=r['S']; ok=100*s[0]<=100*min(r['B-1'][0],r['C'][0])+2 and any(100*(s[i]-max(r['B-1'][i],r['C'][i]))>=3 for i in(1,2)); print('   R2 rule favours DisScope:',ok)
