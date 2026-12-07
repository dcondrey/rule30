# Right-edge frame D_k[t]=s(t,t-k) for the singleton: D_k[t]=D_k[t-1]^(D_{k-1}[t-1]|D_{k-2}[t-1]), D_k[0]=[k==0], D_-1=0.
# Pure period at most 2M, M=max(P_{k-1},P_{k-2}); reduced to the minimal power-of-two period; cross-checked against simulation.
import sys
K=int(sys.argv[1]); CAP=1<<int(sys.argv[2])
cols={-1:[0],0:[1]}
P={-1:1,0:1}
rows=[]
for k in range(1,K+1):
    M=max(P[k-1],P[k-2])
    if M>CAP: break
    a=[cols[k-1][t%P[k-1]] for t in range(M)]; b=[cols[k-2][t%P[k-2]] for t in range(M)]
    g=[x|y for x,y in zip(a,b)]
    par=sum(g)&1; L=M*(2 if par else 1)
    d=[0]*L
    for t in range(1,L): d[t]=d[t-1]^g[(t-1)%M]
    assert d[0]==0 and (d[L-1]^g[(L-1)%M])==0
    while L>1 and d[:L//2]==d[L//2:]:
        L//=2; d=d[:L]
    cols[k]=d; P[k]=L
    rows.append((k,L.bit_length()-1,sum(d)/L))
# cross-check against direct simulation
T=600; W=T+2; mask=(1<<(2*W+1))-1; row=1<<W; bad=0
for t in range(T):
    for k in range(1,min(len(rows),40)+1):
        if ((row>>(W+t-k))&1 if t-k>=-t else 0)!=cols[k][t%P[k]]: bad+=1
    row=((row<<1)^(row|(row>>1)))&mask
print('sim mismatches',bad)
print(' '.join(f'{k}:2^{e}' for k,e,_ in rows))
print('densities',' '.join(f'{k}:{d:.4f}' for k,_,d in rows))
dbl=[k for k in range(1,len(rows)+1) if P[k]>max(P[k-1],P[k-2])]
print('doubling steps',len(dbl),'of',len(rows),':',dbl)
print('non-doubling densities exactly 1/2:',[k for k,_,d in rows if k not in dbl and d==0.5])
print('first k with P_k>2k thereafter:',min(k for k in range(1,len(rows)+1) if all(P[j]>2*j for j in range(k,len(rows)+1))))
