# Scan all finite right rows of width <= MMAX for eventually periodic even-time responses e(R).
import sys
from r30lib import *
MMAX=int(sys.argv[1]) if len(sys.argv)>1 else 12
DEPTH=int(sys.argv[2]) if len(sys.argv)>2 else 3000
PMAX=int(sys.argv[3]) if len(sys.argv)>3 else 128
def ev_period(seq,pmax):
    n=len(seq); start=n//2
    for p in range(1,pmax+1):
        if all(seq[i]==seq[i+p] for i in range(start,n-p)):
            # preperiod
            pre=start
            while pre>0 and all(seq[i]==seq[i+p] for i in range(pre-1,start)): pre-=1
            return p,pre
    return None
found=[]
def check(R):
    rho=right_run(R,DEPTH); e=[1-rho[2*k] for k in range(DEPTH//2)]
    r=ev_period(e,PMAX)
    if r: found.append((R,r[0],r[1],''.join(map(str,e[:24]))))
check('')
for M in range(1,MMAX+1):
    for r in range(1<<(M-1)):
        check(''.join(str((r>>i)&1) for i in range(M-1))+'1')
print(f'rows with eventually periodic e (period<={PMAX}, depth {DEPTH}): {len(found)}')
from collections import Counter
print('by (period, preperiod):', Counter((p,pre) for _,p,pre,_ in found).most_common(12))
for R,p,pre,pref in found[:25]: print(f'  R={R:14s} period={p} preperiod={pre} e={pref}...')
