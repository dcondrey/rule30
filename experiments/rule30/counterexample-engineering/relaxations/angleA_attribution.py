# Angle A over all finite left rows of width N <= NMAX: best-environment death and its cause.
# death_best = min(t_pin, t_real), t_real = first even time whose coupling no right data can realise.
import sys
from r30lib import *
NMAX=int(sys.argv[1]) if len(sys.argv)>1 else 12
TCAP=200
print('zero left row: pin at t=1 needs x^1(-1)=x^0(-2) XOR (x^0(-1) OR c_0) = 0: fails for every right environment.')
for N in range(1,NMAX+1):
    bypin=0; byreal=0; best=0; bestL=None; realgap=[]
    for r in range(1<<(N-1)):
        bits=['1']+[str((r>>i)&1) for i in range(N-1)]
        L=''.join(bits)
        l,tpin=left_only(L,TCAP)
        e=[l[2*k] for k in range(0,(len(l)+1)//2) if 2*k<len(l)]
        cnt,_=consistent_right_prefixes(e,tpin+1)
        nempty=next((n for n,c in enumerate(cnt) if c==0), None)
        if nempty is None: d=tpin; bypin+=1
        else: d=nempty-1; byreal+=1; realgap.append(tpin-d)
        if d>best: best=d; bestL=L
    print(f'N={N:2d}: rows={1<<(N-1):5d} killed_by_pin={bypin:5d} killed_earlier_by_right_dynamics={byreal:5d} '
          f'best_death_time={best:3d} (row {bestL}) mean_gap_when_right_kills={sum(realgap)/len(realgap) if realgap else 0:.1f}')
