# Seed '1': is the response independent of everything right of column w after t0=6 (where x^6 = 0^6 1 on [1,7])?
# Set-sequence S_t of strip states reachable at time t under arbitrary input at w+1; check column-1 invariance per t,
# and look for a repeat of (t mod 2, S_t), which would prove eventual periodicity of the response.
import sys
from r30lib import *
t0=6; TMAX=int(sys.argv[1]) if len(sys.argv)>1 else 3000
for w in [int(a) for a in sys.argv[2:]] or [7,9,11,13]:
    # actual strip at t0
    x=0; x|=1<<1
    for t in range(t0):
        if t%2==1: x|=1
        else: x&=~1
        x=(x<<1)^(x|(x>>1))
    if t0%2==1: x|=1
    else: x&=~1
    s0=(x>>1)&((1<<w)-1)
    def step(s,b,u):
        full=(s<<1)|b|(u<<(w+1)); nxt=(full<<1)^(full|(full>>1)); return (nxt>>1)&((1<<w)-1)
    S={s0}; hist={}; maxsize=0; inv=True; firstbad=None; repeat=None
    for t in range(t0,TMAX):
        bits={s&1 for s in S}
        if len(bits)>1 and inv: inv=False; firstbad=t
        key=(t%2,frozenset(S))
        if key in hist: repeat=(hist[key],t); break
        hist[key]=t
        b=t%2
        S={step(s,b,u) for s in S for u in (0,1)}
        maxsize=max(maxsize,len(S))
    print(f'w={w:2d}: column 1 input-independent through t={firstbad if firstbad else TMAX} (first violation {firstbad}); max |S_t|={maxsize}; repeat of (t mod 2, S_t): {repeat}')
