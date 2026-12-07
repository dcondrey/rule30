# Angle A test: for every finite left row (via its initial block), generate the left-forced continuation
# e_j = g_j(e_<j) (odd conditions), and find (a) the first even check G_j that fails (left-finite death) and
# (b) the first index k at which the generated prefix e_0..e_k is realisable by NO right half-plane (exact, SAT).
import sys, itertools
from pysat.solvers import Cadical153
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
def first_unrealisable(e):
    K=len(e); H=2*K-2
    s=Cadical153(); nv=[0]
    def new():
        nv[0]+=1; return nv[0]
    var={}
    for t in range(H+1):
        for i in range(1,H+2-t): var[(t,i)]=new()
    for t in range(H):
        b=t%2
        for i in range(1,H+1-t):
            y=var[(t+1,i)]; q=var[(t,i)]; r=var[(t,i+1)]
            o=new()   # o = q or r
            s.add_clause([-q,o]); s.add_clause([-r,o]); s.add_clause([-o,q,r])
            if i==1:
                if b==0: s.add_clause([-y,o]); s.add_clause([y,-o])
                else:    s.add_clause([-y,-o]); s.add_clause([y,o])
            else:
                a=var[(t,i-1)]  # y = a xor o
                s.add_clause([-y,a,o]); s.add_clause([-y,-a,-o]); s.add_clause([y,-a,o]); s.add_clause([y,a,-o])
    for k in range(K):
        v=var[(2*k,1)]
        s.add_clause([-v] if e[k]==1 else [v])   # rho_{2k} = NOT e_k
        if not s.solve(): s.delete(); return k
    s.delete(); return None
for N in range(1,NMAX+1):
    j0=(N+1)//2; rows=[]
    for block in itertools.product((0,1),repeat=j0):
        e=list(block)
        if col0(e,N)!=1: continue
        gfail=None
        for j in range(j0,j0+JEXTRA):
            e.append(0)
            if col0(e,2*j+1)!=0: e[-1]=1
            if gfail is None and 2*j+2>N and col0(e,2*j+2)!=0: gfail=j+1   # even check G_{j+1} fails (column 2j+2)
        if gfail is None:
            for j in range(j0,j0+JEXTRA):
                pass
        kfail=first_unrealisable(e)
        rows.append((''.join(map(str,block)),gfail,kfail,''.join(map(str,e))))
    if not rows: continue
    kf=[k for _,_,k,_ in rows]; gf=[g for _,g,_,_ in rows]
    right_first=sum(1 for _,g,k,_ in rows if k is not None and (g is None or 2*k<2*g-1))
    print(f'N={N:2d} blocks={len(rows):3d} gen_len={j0+JEXTRA}: unrealisable index k: min={min(k for k in kf if k is not None)} '
          f'max={max(k for k in kf if k is not None)} never={sum(1 for k in kf if k is None)} | even-check death j: '
          f'min={min(g for g in gf if g is not None) if any(g is not None for g in gf) else None} never={sum(1 for g in gf if g is None)} | '
          f'right dynamics kills before the left check (2k < 2j-1): {right_first}/{len(rows)}')
    worst=max(rows,key=lambda r:(10**6 if r[2] is None else r[2]))
    print(f'      longest-realisable generated e: {worst[3]} (block {worst[0]}, unrealisable at k={worst[2]}, even check fails at j={worst[1]})')
