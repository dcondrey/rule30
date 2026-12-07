# Unconditional probability that the even check G_j = a_{2j}(0) vanishes for uniform e, j<=8,
# and membership of the N=8 candidate's e-prefix in the exact achievable response language.
K=9; NA=1<<K; ALL=(1<<NA)-1
def var(i):
    v=0
    for a in range(NA):
        if (a>>i)&1: v|=1<<a
    return v
E=[var(i) for i in range(K)]
MAXM=18; T=MAXM+3
a=[[None]*T for _ in range(MAXM+1)]
for t in range(T):
    a[0][t]=ALL if t%2 else 0
    a[1][t]=ALL if t%2 else (E[t//2] if t//2<K else None)
for m in range(1,MAXM):
    for t in range(T-1):
        u1,u0,v0=a[m][t+1],a[m][t],a[m-1][t]
        a[m+1][t]=None if None in (u1,u0,v0) else u1^(u0|v0)
for j in range(1,9):
    x=a[2*j][0]
    zeros=NA-bin(x).count('1')
    print(f'P[G_{j}=0] = {zeros}/{NA} = {zeros/NA:.4f}   (G_j = y(-{2*j}))')
# response language membership
def achievable_e(n):
    W=n+2; ach=set()
    for r in range(1<<W):
        x=(r<<1); seq=[]
        for t in range(n+1):
            seq.append((x>>1)&1)
            if t==n: break
            x=((x<<1)^(x|(x>>1))); x&=~1
            if (t+1)%2==1: x|=1
        ach.add(tuple(1-seq[2*k] for k in range(0,(n+2)//2)))
    return ach
ach=achievable_e(17)
pref=set()
for e in ach:
    for i in range(len(e)+1): pref.add(e[:i])
for s in ['101010110','0010100100','1','10','101','1010','10101','101010','1010101','10101011']:
    print(s, 'achievable prefix' if tuple(int(c) for c in s) in pref else 'NOT achievable')
