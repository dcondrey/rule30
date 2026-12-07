# Symbolic left columns of the period-two candidate.
# Columns a_0 = c = (01)^inf, a_1 = l with l_{2k+1}=1 (pin), l_{2k}=e_k free.
# a_{m+1}(t) = a_m(t+1) XOR (a_m(t) OR a_{m-1}(t)).
# Boolean functions of e_0..e_{K-1} are truth tables as Python ints over 2^K assignments.
import sys, itertools
K = int(sys.argv[1]) if len(sys.argv)>1 else 14
MAXM = int(sys.argv[2]) if len(sys.argv)>2 else 16
TMAX = int(sys.argv[3]) if len(sys.argv)>3 else 20
NASSIGN = 1<<K
ALL = (1<<NASSIGN)-1
def var(i):
    # truth table of e_i: assignment index a has bit i = e_i
    v=0
    for a in range(NASSIGN):
        if (a>>i)&1: v |= 1<<a
    return v
E=[var(i) for i in range(K)]
ZERO=0; ONE=ALL
def NOT(x): return ALL ^ x
def dep(x):
    # which variables x depends on
    s=[]
    for i in range(K):
        # x depends on e_i iff x != x with e_i flipped
        # compute flipped table
        f=0
        for a in range(NASSIGN):
            if (x>>a)&1: f |= 1<<(a^(1<<i))
        if f!=x: s.append(i)
    return s
# need t up to TMAX + MAXM (each column loses one time step)
T = TMAX + MAXM + 2
a=[[None]*T for _ in range(MAXM+1)]
for t in range(T):
    a[0][t] = ONE if t%2==1 else ZERO
    a[1][t] = ONE if t%2==1 else (E[t//2] if t//2 < K else None)
for m in range(1,MAXM):
    for t in range(T-1):
        u1=a[m][t+1]; u0=a[m][t]; v0=a[m-1][t]
        if u1 is None or u0 is None or v0 is None: a[m+1][t]=None
        else: a[m+1][t] = u1 ^ (u0 | v0)
def name(x):
    if x is None: return '?'
    if x==ZERO: return '0'
    if x==ONE: return '1'
    d=dep(x)
    for i in d:
        if x==E[i]: return f'e{i}'
        if x==NOT(E[i]): return f'~e{i}'
    return 'f(' + ','.join(f'e{i}' for i in d) + ')'
for m in range(0,MAXM+1):
    print(f'col -{m:2d}:', ' '.join(f'{name(a[m][t]):>12s}' for t in range(min(TMAX,T))))
