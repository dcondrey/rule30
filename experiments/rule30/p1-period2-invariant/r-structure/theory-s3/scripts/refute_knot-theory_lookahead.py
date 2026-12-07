"""Least separating cell: for each pair of distinct exact section representatives at depth n, the
least cell of F^n(u y) at which they differ, minimised over y in {0,1}^(2n). Its maximum is the
lookahead a depth-n signature needs. Reads sections_reps_n<N>.txt from the exact driver run.
Usage: uv run --no-project --with numpy python refute_knot-theory_lookahead.py
"""
import numpy as np
from collections import Counter
def tables(n, reps):
    y=np.arange(1<<(2*n),dtype=np.uint64); m=np.uint64((1<<(3*n))-1); out={}
    for u in reps:
        X=(y<<np.uint64(n))|np.uint64(u)
        for _ in range(n): X=((X>>np.uint64(1))^(X|(X<<np.uint64(1))))&m
        out[u]=(X&np.uint64((1<<(2*n))-1))
    return out
import pathlib; base=str(pathlib.Path(__file__).parent)+"/"
for n in range(2,10):
    reps=[int(w[::-1],2) for w in open(base+f"sections_reps_n{n}.txt").read().split()]
    T=tables(n,reps); dist=Counter(); ex=[]
    for i,a in enumerate(reps):
        for b in reps[i+1:]:
            d=T[a]^T[b]; nz=d[d!=0]
            low=int(np.min(nz & (~nz+np.uint64(1))) .item()).bit_length()   # least differing cell (1-based) minimized over y
            dist[low]+=1
            if low==n+1 and len(ex)<3: ex.append((format(a,f'0{n}b')[::-1],format(b,f'0{n}b')[::-1]))
    print(n, 'max needed cell',max(dist), 'hist',sorted(dist.items())[-4:], 'examples needing n+1', ex, flush=True)
