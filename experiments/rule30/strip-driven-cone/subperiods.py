import json
drive=(0,0,0,1)
ROOT="experiments/rule30"
CAPS={c["name"]:c for c in json.load(open(f"{ROOT}/safe-invariant-multi/caps.json"))}
Zs=frozenset(2*u for u in CAPS["X"]["states"]); LZ=15; D=0b0000100
def step(row,c): return ((row<<1)|c)^(row|(row>>1))
def member(row,avail):
    for pre0 in (0,1):
        r=row
        if pre0:
            if r&1: continue
            r>>=1
        m=0
        while LZ+7*m+pre0+4<=avail:
            if (r&((1<<LZ)-1)) in Zs: return m
            if (r&127)!=D: break
            r>>=7; m+=1
    return None
def run(Aw,Bw,P,T=6000):
    row=(Aw&1)|((Bw&1)<<1); last=-1; entry=-1
    for t in range(1,T+1):
        row=(step(row,drive[(t-1)%4])&((1<<t)-1))|(((Aw>>(t%P))&1)<<t)|(((Bw>>(t%P))&1)<<(t+1))
        if t%4==0:
            if (row&15)==0b1110: last=t//4
            if member(row,t+2) is not None: entry=t//4; break
    return last,entry
for P in (1,2,4):
    res=[(run(a,b,P),a,b) for a in range(1<<P) for b in range(1<<P)]
    g=max(r[0][0] for r in res); e=max(r[0][1] for r in res); never=sum(r[0][1]<0 for r in res)
    arg=[(f"{a:0{P}b}"[::-1],f"{b:0{P}b}"[::-1]) for (le,en),a,b in res if le==g]
    print(f"P={P}: {len(res)} strips, never entered {never}, g({P})={g} at (A,B)={arg}, max entry block {e}")
