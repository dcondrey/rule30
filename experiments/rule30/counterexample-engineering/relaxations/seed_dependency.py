# R=1001011. (1) screened backward dependency closure of the response cell (t,1): which cells actually determine it;
# (2) per-phase periodicity of columns 14..40 (mod 8); (3) rows at times t and t+8 compared: periodic prefix width.
import sys
from r30lib import *
R='1001011'; T=int(sys.argv[1]) if len(sys.argv)>1 else 3000
W=T+10
grid=[]   # grid[t] = int row (bit i = position i), position 0 = boundary
x=0
for i,ch in enumerate(R):
    if ch=='1': x|=1<<(i+1)
for t in range(T+1):
    if t%2==1: x|=1
    else: x&=~1
    grid.append(x)
    x=(x<<1)^(x|(x>>1))
def val(t,i): return (grid[t]>>i)&1
def closure(t0):
    # backward screened closure of (t0,1); returns dict level->max column, and total size
    frontier={1}; maxcol={}; total=0
    for t in range(t0,0,-1):
        nxt=set()
        for i in frontier:
            if i-1>=1: nxt.add(i-1)
            nxt.add(i)
            if val(t-1,i)==0: nxt.add(i+1)
        frontier=nxt; maxcol[t-1]=max(frontier); total+=len(frontier)
    return maxcol,total
for t0 in (100,500,1000,2000,3000):
    mc,tot=closure(t0)
    print(f'closure of (t={t0}, col 1): max column over all levels = {max(mc.values())}, at level t={max(mc,key=mc.get)}; cells={tot}; '
          f'max column at levels t0-8..t0-1: {[mc[t] for t in range(t0-8,t0)]}; at level 0: {mc[0]}')
print('per-phase (mod 8) periodicity of columns 13..30 on t in [200, T]: period found (<=64) per phase, or -')
for i in range(13,31):
    res=[]
    for r in range(8):
        seq=[val(t,i) for t in range(200+r,T+1,8)]
        p=next((p for p in range(1,65) if all(seq[k]==seq[k+p] for k in range(len(seq)-p))), None)
        res.append('-' if p is None else str(p))
    print(f'  col {i:2d}: phases 0..7 -> {" ".join(res)}')
# periodic prefix width between rows t and t+8
pw=[]
for t in range(0,T-8,100):
    w=0
    while w<W and val(t,w)==val(t+8,w): w+=1
    pw.append((t,w))
print('width of agreement between rows t and t+8:', pw)
