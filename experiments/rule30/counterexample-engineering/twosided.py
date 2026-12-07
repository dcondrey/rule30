# Two-sided finite rows y on [-N, M], y(-N)=y(M)=1, y(0)=0 (c_0=0): longest prefix of (01)^inf in the centre trace.
# Reports, per (N,M) with N+M<=WMAX, the maximal sustained length and the row attaining it, and the failing cell type.
import sys
WMAX=int(sys.argv[1]) if len(sys.argv)>1 else 18
TCAP=int(sys.argv[2]) if len(sys.argv)>2 else 200
best_overall=(0,None)
for W in range(2,WMAX+1):
    bestW=(0,None)
    for N in range(1,W):
        M=W-N
        S=N+TCAP+2
        free=[p for p in range(-N+1,M) if p!=0]
        nb=len(free)
        for r in range(1<<nb):
            x=(1<<(S-N))|(1<<(S+M))
            for i,p in enumerate(free):
                if (r>>i)&1: x|=1<<(S+p)
            t=0
            while t<TCAP:
                x=((x<<1)^(x|(x>>1))); t+=1
                if ((x>>S)&1)!=(t&1): break
            if t>bestW[0]:
                row=''.join(str((x>>0)&0) for _ in range(0))
                bestW=(t,(N,M,r))
    N,M,r=bestW[1]
    free=[p for p in range(-N+1,M) if p!=0]
    bits={p:0 for p in range(-N,M+1)}; bits[-N]=1; bits[M]=1
    for i,p in enumerate(free):
        if (r>>i)&1: bits[p]=1
    rowstr=''.join(str(bits[p]) for p in range(-N,M+1))
    print(f'W={W:2d} (N={N:2d},M={M:2d}) first mismatch at t={bestW[0]:3d}  row[-N..M]={rowstr}')
