# Adversarial-input certificate for the response of a seed. Strip = positions 1..w; position 0 = boundary c_t = t mod 2;
# position w+1 = arbitrary input u_t. BFS over reachable (t mod PH, strip state) from the actual strip state at t0.
# If every reachable state has the same column-1 value for its phase, the actual response is phase-determined for all
# t >= t0, whatever the chaotic region does (proved invariant, not a repeated prefix).
import sys
from r30lib import *
R=sys.argv[1] if len(sys.argv)>1 else '1001011'
t0=int(sys.argv[2]) if len(sys.argv)>2 else 8
PH=int(sys.argv[3]) if len(sys.argv)>3 else 8
widths=[int(a) for a in sys.argv[4:]] or [14,15,16,17,18,20]
# actual rows
x=0
for i,ch in enumerate(R):
    if ch=='1': x|=1<<(i+1)
rows=[]
for t in range(t0+PH+1):
    if t%2==1: x|=1
    else: x&=~1
    rows.append(x); x=(x<<1)^(x|(x>>1))
rho_actual=right_run(R,4*PH+t0+40)
def step(s,w,b,u):
    # s: int with bit (i-1) = position i, i=1..w
    full=(s<<1)|b|(u<<(w+1))          # bit i = position i, i=0..w+1
    nxt=(full<<1)^(full|(full>>1))
    return (nxt>>1)&((1<<w)-1)
for w in widths:
    s0=(rows[t0]>>1)&((1<<w)-1)
    seen={(t0%PH,s0)}; frontier=[(t0%PH,s0)]
    col1={}
    ok=True
    while frontier:
        nf=[]
        for r,s in frontier:
            col1.setdefault(r,set()).add(s&1)
            b=r%2
            for u in (0,1):
                s2=step(s,w,b,u); key=((r+1)%PH,s2)
                if key not in seen: seen.add(key); nf.append(key)
        frontier=nf
        if len(seen)>3_000_000: ok=False; break
    phase_vals={r:sorted(v) for r,v in sorted(col1.items())}
    invariant=all(len(v)==1 for v in col1.values())
    print(f'w={w:2d}: reachable (phase,state) pairs = {len(seen)}{"(aborted)" if not ok else ""}; column-1 value sets by phase t mod {PH}: {phase_vals}; '
          f'column 1 phase-determined for all inputs: {invariant and ok}')
    if invariant and ok:
        claimed=[phase_vals[r][0] for r in range(PH)]
        # compare with actual rho for t>=t0 and report initial segment
        agree=all(rho_actual[t]==claimed[t%PH] for t in range(t0,len(rho_actual)))
        print(f'   => rho_t = {claimed}[t mod {PH}] for all t >= {t0} (proved); actual rho_0..rho_{t0+7} = {rho_actual[:t0+8]}; agreement check {agree}')
        break
