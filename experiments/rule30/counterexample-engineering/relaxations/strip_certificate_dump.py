# Dump the adversarial-input certificate for R=1001011 (strip 1..19, input at 20, from t0=8) as JSON.
import json
from r30lib import right_run
R='1001011'; w=19; t0=8; PH=8
x=0
for i,ch in enumerate(R):
    if ch=='1': x|=1<<(i+1)
rows=[]
for t in range(t0+1):
    if t%2==1: x|=1
    else: x&=~1
    rows.append(x); x=(x<<1)^(x|(x>>1))
def step(s,b,u):
    full=(s<<1)|b|(u<<(w+1)); nxt=(full<<1)^(full|(full>>1)); return (nxt>>1)&((1<<w)-1)
s0=(rows[t0]>>1)&((1<<w)-1)
seen={(t0%PH,s0)}; frontier=[(t0%PH,s0)]
while frontier:
    nf=[]
    for r,s in frontier:
        for u in (0,1):
            k=((r+1)%PH,step(s,r%2,u))
            if k not in seen: seen.add(k); nf.append(k)
    frontier=nf
col1={}
for r,s in seen: col1.setdefault(r,set()).add(s&1)
table=[sorted(v) for r,v in sorted(col1.items())]
assert all(len(v)==1 for v in table)
rho=right_run(R,64)
out=dict(seed=R, orientation="string lists y(1..M) in increasing position; position 0 is the driven cell x^t(0)=t mod 2",
         strip="positions 1..19", input="position 20, arbitrary bit each step", start_time=t0, phase_modulus=PH,
         initial_strip_state_bits=format(s0,'019b')[::-1], reachable_pairs=len(seen),
         column1_by_phase=[v[0] for v in table], rho_0_to_63=rho,
         reachable=[dict(phase=r, state=format(s,'019b')[::-1]) for r,s in sorted(seen)])
json.dump(out, open('strip_certificate_1001011.json','w'), indent=1)
print('written', len(seen), out['column1_by_phase'], out['initial_strip_state_bits'])
