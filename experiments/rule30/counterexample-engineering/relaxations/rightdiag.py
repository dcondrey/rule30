import sys
from r30lib import *
def rows(Rstr, T, W):
    x=0
    for i,ch in enumerate(Rstr):
        if ch=='1': x|=1<<(i+1)
    out=[]
    for t in range(T+1):
        if t%2==1: x|=1
        else: x&=~1
        out.append(''.join(str((x>>i)&1) for i in range(0,W+1)))
        x=(x<<1)^(x|(x>>1))
    return out
for R in sys.argv[1:]:
    T=int(44); print(f'=== R={R!r}: rows t=0..{T}, positions 0..{T+8} (position 0 = boundary)')
    for t,row in enumerate(rows(R,T,T+8)): print(f'{t:3d} {row}')
