# Structure of the even checks G_j = a_{2j}(0) and forced bits: implications among G_{j-1}, G_j, e_{j-1}, e_{j-2}.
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
G={j:a[2*j][0] for j in range(1,9)}
F={j:a[2*j+1][0] for j in range(0,8)}   # F_j = e_j + g_j
def implies(p,q): return (p & ~q & ALL)==0   # p=1 => q=1
def P(x): return bin(x).count('1')/NA
for j in range(2,9):
    Gj0=ALL^G[j]; Gjm0=ALL^G[j-1]
    print(f'j={j}: P[G_j=0]={P(Gj0):.3f} | e_{j-1}=1 => G_j=0: {implies(E[j-1],Gj0)} | G_j=0 => e_{j-1}=1: {implies(Gj0,E[j-1])} '
          f'| G_j=0 => G_{j-1}=0: {implies(Gj0,Gjm0)} | G_{j-1}=0 & e_{j-1}=1 => G_j=0: {implies(Gjm0&E[j-1],Gj0)} '
          f'| P[G_j=0 | e_{j-1}=1]={P(Gj0&E[j-1])/P(E[j-1]):.3f} P[G_j=0 | e_{j-1}=0]={P(Gj0&(ALL^E[j-1]))/0.5:.3f}')
# along generated sequences: for j>=1, substitute e_j := g_j(e_<j) (i.e. F_j=0) and ask about G_{j+1}
# Build the generated map: for every assignment of e_0..e_{K-1}, the generated sequence from block e_0..e_{j0-1}
print('check pairs: P[G_j=0 and G_{j+1}=0] vs product, uniform e:')
for j in range(2,8):
    both=(ALL^G[j])&(ALL^G[j+1])
    print(f'  j={j}: joint {P(both):.3f}, product {P(ALL^G[j])*P(ALL^G[j+1]):.3f}')
