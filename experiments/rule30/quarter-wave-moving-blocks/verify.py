"""Verify the exact moving-block cycle and its independent physical controls."""
import hashlib
import json
import re
from fractions import Fraction
from pathlib import Path

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[2]

SIN=(0,1,0,-1)
COS=(1,0,-1,0)
RULE=(0,1,1,1,1,0,0,0)

def step_set(row):
    return {i for i in range(min(row)-1,max(row)+2)
            if RULE[4*(i-1 in row)+2*(i in row)+(i+1 in row)]}

def bits(word,n):
    return [(word>>j)&1 for j in range(n)]

def step_prefix(word,n):
    return (word^((word<<1)|(word<<2)))&((1<<n)-1)

def q(E,j):
    get=lambda k: E[k] if 0<=k<len(E) else 0
    return 2*get(j)*(get(j-1)|get(j-2))+get(j-1)*get(j-2)

def pk(E,t,a,b,physical=False):
    p=sum(SIN[(t-j)%4]*E[j] for j in range(a,b+1)
          if not physical or t-j>=1)
    k=sum(COS[(t-j)%4]*q(E,j) for j in range(a,b+1)
          if not physical or t-j>=0)
    return p,k

def flux(E,t,h):
    get=lambda k: E[k] if 0<=k<len(E) else 0
    return COS[(t-h)%4]*get(h-2)+(COS[(t-h)%4]+SIN[(t-h)%4])*get(h-1)

rows=[{0}]
for t in range(96): rows.append(step_set(rows[-1]))
word=1
edge=[]
cum=Fraction()
for t,row in enumerate(rows):
    E=[int(t-j in row) for j in range(2*t+9)]
    assert bits(word,len(E))==E
    assert E[:4]==[1,t%2,t%2,(t//2)%2]
    p,k=pk(E,t,0,3,True)
    eta=p+cum
    expect=(0,Fraction(1,2),1)[t] if t<3 else 1-Fraction(t%2,2)-int(t%4==2)
    assert eta==expect
    assert k==(2 if t==1 else t%2)
    assert 0<=eta<=1
    edge.append({'t':t,'p':p,'k':k,'twice_eta':int(2*eta)})
    cum+=Fraction(2*k-1,2)
    if t<96:
        pfull=sum(SIN[i%4] for i in row if i>=1)
        kn=sum(COS[i%4]*(2*(i in row)*((i+1 in row)or(i+2 in row))+(i+1 in row)*(i+2 in row)) for i in range(t+1))
        pnext=sum(SIN[i%4] for i in rows[t+1] if i>=1)
        assert int(0 in row)==pnext-pfull+kn
    word=word^((word<<1)|(word<<2))

# Complete finite prefix cycle: return proves every later repetition.
w=1
cycle=[]
for t in range(32):
    E=bits(w,8)
    P0,K0=pk(E,t,0,3)
    P1,K1=pk(E,t,4,7)
    cycle.append({'t':t,'prefix':''.join(map(str,E)), 'P0':P0,'K0':K0,'P1':P1,'K1':K1,'J4':flux(E,t,4),'J8':flux(E,t,8)})
    w=step_prefix(w,8)
assert w==1
assert sum(r['K0'] for r in cycle)==16
assert sum(r['K1'] for r in cycle)==-16
assert sum(r['J4'] for r in cycle)==-16
assert sum(r['J8'] for r in cycle)==0
printed=[(int(t),prefix,int(p),int(k)) for t,prefix,p,k in re.findall(
    r'^([0-9]+)\s+([01]{8})\s+(-?[0-9]+)\s+(-?[0-9]+)$',
    (BASE/'RESULTS.md').read_text(),re.M)]
assert printed==[(r['t'],r['prefix'],r['P1'],r['K1']) for r in cycle]
for t in range(8,65):
    assert sum(pk([int(s-j in rows[s]) for j in range(8)],s,4,7,True)[1] for s in range(t,t+32))==-16
    assert pk([int((t+32)-j in rows[t+32]) for j in range(8)],t+32,4,7,True)[0]==pk([int(t-j in rows[t]) for j in range(8)],t,4,7,True)[0]

# Exhaustive one-step divergence certificate for arbitrary eight-bit input,
# arbitrary phase, and all intervals inside the prefix.
checks=0
for w in range(256):
    E=bits(w,8)
    En=bits(step_prefix(w,8),8)
    for t in range(4):
        for a in range(8):
            for b in range(a,8):
                p,k=pk(E,t,a,b)
                pn,_=pk(En,t+1,a,b)
                assert pn-p+k==flux(E,t,a)-flux(E,t,b+1)
                checks+=1

certificate={'cycle_length':32,'cycle':cycle,'edge_initial':edge[:9],
             'block_4_7_period_current':-16,'J4_period_sum':-16,'J8_period_sum':0}
(BASE/'cycle-certificate.json').write_text(json.dumps(certificate,indent=2)+'\n')
paths=[BASE/name for name in ['RESULTS.md','SCOPE.md','verify.py','cycle-certificate.json']]
paths += [ROOT/'docs/rule30/RESULTS-other/RESULTS-quarter-wave-current-target.md',
          ROOT/'experiments/rule30/quarter-wave-global-energy/RESULTS.md']
out={'status':'PASS','physical_rows':len(rows),'divergence_checks':checks,
     'cycle_length':32,'physical_period_starts':57,
     'block_4_7_period_current':-16,'J4_period_sum':-16,'J8_period_sum':0,
     'source_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
(BASE/'verification.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
