# Angle B: all finite right rows of width M <= MMAX (and the empty row): longest zero run of tau(R) to depth D.
import sys
from r30lib import *
MMAX=int(sys.argv[1]) if len(sys.argv)>1 else 12
D=int(sys.argv[2]) if len(sys.argv)>2 else 240
def analyse(R):
    rho=right_run(R,D+6); e=[1-rho[2*k] for k in range(D//2+3)]
    tau=completion_tail(e,D)
    best=(0,0); run=0
    for m in range(1,D+1):
        if tau[m]==0:
            run+=1
            if run>best[0]: best=(run,m-run+1)
        else: run=0
    last1=max(m for m in range(1,D+1) if tau[m]==1)
    return best,last1,sum(tau[1:])/D
b,l1,dens=analyse('')
print(f'M= 0 (empty R): longest zero run {b[0]} at m={b[1]}, last one at {l1}/{D}, density {dens:.3f}')
for M in range(1,MMAX+1):
    rec=(0,None,None); minlast=D; suffix=[]
    for r in range(1<<(M-1)):
        R=''.join(str((r>>i)&1) for i in range(M-1))+'1'
        b,l1,dens=analyse(R)
        if b[0]>rec[0]: rec=(b[0],b[1],R)
        minlast=min(minlast,l1)
        if D-l1>=40: suffix.append((R,l1))
    print(f'M={M:2d}: rows={1<<(M-1):5d} longest zero run {rec[0]:3d} (start m={rec[1]}, R={rec[2]}) earliest last-one position {minlast}/{D}; rows with zero suffix >=40: {len(suffix)}')
