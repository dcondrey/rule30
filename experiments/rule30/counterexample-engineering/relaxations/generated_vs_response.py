# For each initial block e_0..e_{j0-1} (j0 = ceil(N/2)), generate e_j = g_j(e_<j) for j >= j0 (odd conditions only,
# even checks ignored) and find how far the generated prefix is realisable by ANY right data (DFS).
import sys, itertools
from r30lib import *
NMAX=int(sys.argv[1]) if len(sys.argv)>1 else 12
JEXTRA=int(sys.argv[2]) if len(sys.argv)>2 else 14
def col0(e,m):
    T=m+2
    a0=[t%2 for t in range(T)]
    a1=[1 if t%2 else (e[t//2] if t//2<len(e) else None) for t in range(T)]
    if m==0: return a0[0]
    if m==1: return a1[0]
    p2,p=a0,a1
    for i in range(2,m+1):
        cur=[None]*T
        for t in range(T-1):
            u1,u0,v0=p[t+1],p[t],p2[t]
            cur[t]=None if None in (u1,u0,v0) else u1^(u0|v0)
        p2,p=p,cur
    return p[0]
for N in range(1,NMAX+1):
    j0=(N+1)//2; stats=[]
    for block in itertools.product((0,1),repeat=j0):
        e=list(block)
        if col0(e,N)!=1: continue
        for j in range(j0,j0+JEXTRA):
            e.append(0)
            if col0(e,2*j+1)!=0: e[-1]=1
        # realisability horizon of the generated e (in e-index): first k with prefix e_0..e_k unrealisable
        cnt,_=consistent_right_prefixes(e, 2*len(e)-1)
        nempty=next((n for n,c in enumerate(cnt) if c==0), None)
        kfail=None if nempty is None else (nempty-1)//2   # coupling at even time nempty-1 -> e index
        stats.append((kfail, ''.join(map(str,e))))
    if not stats: continue
    ks=[k for k,_ in stats]
    worst=max(stats, key=lambda s: (10**6 if s[0] is None else s[0]))
    print(f'N={N:2d} j0={j0} blocks={len(stats):4d} generated length={j0+JEXTRA}: first unrealisable e-index: '
          f'min={min(k for k in ks if k is not None)} max={max(k for k in ks if k is not None) if any(k is not None for k in ks) else None} '
          f'never(unrealisable within horizon)={sum(1 for k in ks if k is None)}  example longest: {worst[1]} fails at k={worst[0]}')
