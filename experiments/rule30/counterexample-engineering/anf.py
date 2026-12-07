# Closed forms of the time-0 left row a_m(0) (= y(-m)) as GF(2) polynomials in e_0..e_{K-1},
# plus machine verification of the window lemma and permutivity lemma for m <= MAXM, t <= TMAX.
import sys
K=int(sys.argv[1]) if len(sys.argv)>1 else 9
MAXM=int(sys.argv[2]) if len(sys.argv)>2 else 17
TMAX=int(sys.argv[3]) if len(sys.argv)>3 else 6
NA=1<<K; ALL=(1<<NA)-1
def var(i):
    v=0
    for a in range(NA):
        if (a>>i)&1: v|=1<<a
    return v
E=[var(i) for i in range(K)]
T=TMAX+MAXM+2
a=[[None]*T for _ in range(MAXM+1)]
for t in range(T):
    a[0][t]=ALL if t%2 else 0
    a[1][t]=ALL if t%2 else (E[t//2] if t//2<K else None)
for m in range(1,MAXM):
    for t in range(T-1):
        u1,u0,v0=a[m][t+1],a[m][t],a[m-1][t]
        a[m+1][t]=None if None in (u1,u0,v0) else u1^(u0|v0)
def table_to_list(x): return [(x>>i)&1 for i in range(NA)]
def anf(x):
    f=table_to_list(x)
    # Moebius transform
    f=f[:]
    for i in range(K):
        for a_ in range(NA):
            if (a_>>i)&1: f[a_]^=f[a_^(1<<i)]
    terms=[]
    for mono in range(NA):
        if f[mono]:
            if mono==0: terms.append('1')
            else: terms.append('*'.join(f'e{i}' for i in range(K) if (mono>>i)&1))
    return ' + '.join(terms) if terms else '0'
def deps(x):
    d=[]
    for i in range(K):
        fl=0
        for a_ in range(NA):
            if (x>>a_)&1: fl|=1<<(a_^(1<<i))
        if fl!=x: d.append(i)
    return d
def permutive_in(x,i):
    fl=0
    for a_ in range(NA):
        if (x>>a_)&1: fl|=1<<(a_^(1<<i))
    return fl==ALL^x
print('time-0 left row y(-m)=a_m(0) in algebraic normal form over GF(2):')
for m in range(1,MAXM+1):
    x=a[m][0]
    if x is None: break
    d=deps(x)
    print(f'  y(-{m:2d}) = {anf(x)}')
# verify window + permutivity lemmas
ok=True
for m in range(1,MAXM+1):
    for t in range(TMAX+1):
        x=a[m][t]
        if x is None: continue
        d=deps(x); j,k=m//2,t//2
        if m%2==0 and t%2==0: lo,hi=k,k+j-1
        if m%2==0 and t%2==1: lo,hi=k+1,k+j
        if m%2==1 and t%2==0: lo,hi=k,k+j
        if m%2==1 and t%2==1: lo,hi=k+1,k+j
        if hi>=K: continue
        if any(i<lo or i>hi for i in d): ok=False; print('WINDOW VIOLATION',m,t,d,(lo,hi))
        # permutivity in top variable for (odd m, even t) and (even m, odd t)
        if (m%2==1 and t%2==0) or (m%2==0 and t%2==1):
            top=k+j
            if top<K and not permutive_in(x,top): ok=False; print('PERMUTIVITY VIOLATION',m,t,top)
print('window+permutivity lemmas verified for m<=%d,t<=%d within K=%d:'%(MAXM,TMAX,K), ok)
