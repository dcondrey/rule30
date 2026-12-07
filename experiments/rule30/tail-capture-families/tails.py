"""For each tail v (length 1..6, starting and ending with 0 so that 1^L v has its one-run maximal), and L = 1..Lfam-1
where Lfam = 9*ceil(|v|/2) is where the capture family r30-reset-mask-periodic-word-families takes over,
test whether every zero residue of w = 1^L v is right-cone forced within depth 4p+10.  Output JSON lines.

Usage: PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with python-sat python -B tails.py tails.jsonl
"""
import itertools, json, sys
from cone_lib import forced
from pysat.solvers import Cadical153
def least(w, r, Tmax):
    p=len(w)
    for T in range(r, Tmax+1, p):
        for v in (0,1):
            if forced(w,T,v,Cadical153): return [T,v]
    return None
def primitive(w):
    p=len(w); return all(w!=w[d:]+w[:d] for d in range(1,p) if p%d==0)
out=open(sys.argv[1],'a')
for m in range(1,7):
    for v in itertools.product('01',repeat=m):
        v=''.join(v)
        if v[0]!='0' or v[-1]!='0': continue
        Lfam=9*((m+1)//2)
        for L in range(1,Lfam):
            w='1'*L+v
            if not primitive(w): continue
            res={r:least(w,r,4*len(w)+10) for r in range(len(w)) if w[r]=='0'}
            rec=dict(v=v,L=L,w=w,closed=all(res.values()),res=res)
            out.write(json.dumps(rec)+'\n'); out.flush()
