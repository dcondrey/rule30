# Independent re-implementation of the adversarial strip certificate (lists, explicit rule), plus membership check
# of the actual trajectory in the reachable set, for R=1001011, strip 1..19, input at 20, from t0=8.
R='1001011'; w=19; t0=8; PH=8
def rule(a,b,c): return a ^ (b | c)
# actual evolution as lists
TMAX=4000
row=[0]*(TMAX+w+40)
for i,ch in enumerate(R):
    if ch=='1': row[i+1]=1
actual=[]
for t in range(TMAX+1):
    row[0]=t%2
    actual.append(tuple(row[1:w+1]))
    new=[0]*len(row)
    for i in range(1,len(row)-1): new[i]=rule(row[i-1],row[i],row[i+1])
    row=new
def step(state,b,u):
    full=(b,)+state+(u,)
    return tuple(rule(full[i-1],full[i],full[i+1]) for i in range(1,w+1))
start=(t0%PH, actual[t0])
seen={start}; frontier=[start]
while frontier:
    nf=[]
    for r,s in frontier:
        for u in (0,1):
            k=((r+1)%PH, step(s,r%2,u))
            if k not in seen: seen.add(k); nf.append(k)
    frontier=nf
byphase={}
for r,s in seen: byphase.setdefault(r,set()).add(s[0])
print('reachable pairs:',len(seen),' column-1 by phase:',{r:sorted(v) for r,v in sorted(byphase.items())})
print('actual strip states for t in [8,4000] all inside the reachable set:', all((t%PH,actual[t]) in seen for t in range(t0,TMAX+1)))
print('distinct actual (phase,state) pairs visited:', len({(t%PH,actual[t]) for t in range(t0,TMAX+1)}))
# minimal width: is 19 the least w that certifies? (recompute quickly for w=18 with this code)
