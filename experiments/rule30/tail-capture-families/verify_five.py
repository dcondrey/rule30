"""Independent recheck of the five necklaces excluded by ../two-sided-pin-sieve (Theorem 1 there): every zero-residue
certificate re-refuted with Glucose 3 and CaDiCaL on this directory's own truth-table encoding (cone_lib.py), and the
left column recursion recomputed from the two pinned columns, reporting its cycle and the latest first one.

Usage: PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with python-sat python -B verify_five.py > verify_five.txt
"""
from pysat.solvers import Glucose3, Cadical153
from cone_lib import forced

CERT = {
 "00000011": {0:(40,1),1:(17,1),2:(18,1),3:(19,1),4:(12,1),5:(13,1)},
 "00000001011": {0:(33,0),1:(56,1),2:(57,1),3:(14,1),4:(15,1),5:(16,1),6:(17,1),8:(19,0)},
 "01011111111": {0:(22,0),2:(13,0)},
 "000000000101": {0:(36,0),1:(37,1),2:(38,1),3:(39,1),4:(40,1),5:(41,1),6:(30,1),7:(19,1),8:(20,1),10:(22,0)},
 "010111111111": {0:(12,0),2:(14,0)},
}
ok=True
for w,res in CERT.items():
    p=len(w); zeros=[r for r in range(p) if w[r]=='0']
    assert sorted(res)==zeros, (w, zeros)
    for r,(T,v) in res.items():
        assert T%p==r, (w,r,T)
        a=forced(w,T,v,Glucose3); b=forced(w,T,v,Cadical153)
        ok&=a and b
        print(w,r,T,v,a,b,flush=True)
    # column recursion: columns -1 (centre c) and 0 (x_-1) p-periodic; derive further left columns
    col0=[]
    for s in range(p):
        if w[s]=='1': col0.append(1^int(w[(s+1)%p]))
        else: col0.append(int(w[(s+1)%p])^res[s][1])
    cm1=[int(x) for x in w]; c0=col0; seen={}; j=0; worst=0
    while (tuple(cm1),tuple(c0)) not in seen:
        seen[(tuple(cm1),tuple(c0))]=j
        # x_t(j+1) = x_{t+1}(j) XOR (x_t(j) OR x_t(j-1))
        c1=[c0[(t+1)%p]^(c0[t]|cm1[t]) for t in range(p)]
        if 1 not in c1: ok=False; print(w,'column without a one at depth',j+1)
        worst=max(worst,c1.index(1)) if 1 in c1 else worst
        cm1,c0=c0,c1; j+=1
    print(w,'col0',''.join(map(str,col0)),'cycle start',seen[(tuple(cm1),tuple(c0))],'len',j-seen[(tuple(cm1),tuple(c0))],'max first-one',worst)
print('ALL_OK',ok)
