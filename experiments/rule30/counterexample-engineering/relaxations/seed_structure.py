# R = 1001011: per-column eventual periodicity (period <= PMAX) of the right half-plane under the alternating drive.
import sys
from r30lib import *
R=sys.argv[1] if len(sys.argv)>1 else '1001011'
T=int(sys.argv[2]) if len(sys.argv)>2 else 4000
IMAX=int(sys.argv[3]) if len(sys.argv)>3 else 300
PMAX=int(sys.argv[4]) if len(sys.argv)>4 else 64
x=0
for i,ch in enumerate(R):
    if ch=='1': x|=1<<(i+1)
cols=[0]*(IMAX+2)   # column i as int over t
for t in range(T+1):
    if t%2==1: x|=1
    else: x&=~1
    for i in range(IMAX+2):
        if (x>>i)&1: cols[i]|=1<<t
    x=(x<<1)^(x|(x>>1))
def col_period(ci):
    seq=[(ci>>t)&1 for t in range(T+1)]
    n=len(seq)
    for p in range(1,PMAX+1):
        if all(seq[t]==seq[t+p] for t in range(n//2,n-p)):
            on=n//2
            while on>0 and seq[on-1]==seq[on-1+p]: on-=1
            return p,on
    return None,None
out=[]
for i in range(0,IMAX+1):
    p,on=col_period(cols[i]); out.append((i,p,on))
print('column: period, onset   (R=%s, horizon %d)'%(R,T))
print(' '.join(f'{i}:{p}@{on}' for i,p,on in out[:60]))
print('...')
print(' '.join(f'{i}:{p}@{on}' for i,p,on in out[60:IMAX+1:5]))
nonper=[i for i,p,on in out if p is None]
print('columns with no period <= %d within horizon:'%PMAX, nonper[:20], '... count', len(nonper))
