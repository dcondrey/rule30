# Angle B: unique left completion tau(R) of a finite right row R under the alternating centre.
import sys
from r30lib import *
Rstr=sys.argv[1] if len(sys.argv)>1 else ''
D=int(sys.argv[2]) if len(sys.argv)>2 else 2000
ELONG=int(sys.argv[3]) if len(sys.argv)>3 else 20000
rho=right_run(Rstr, D+6)
e=[1-rho[2*k] for k in range(D//2+3)]
tau=completion_tail(e,D)
# verification: forward orbit of (tau|[-D,-1], 0, R) has alternating centre through time D
Lstr=''.join(str(tau[m]) for m in range(D,0,-1))
cen,_=full_centre(Lstr,Rstr,D)
ok=all(cen[t]==t%2 for t in range(D+1))
print(f'R = {Rstr!r} (width {len(Rstr)}), completion depth D={D}: forward orbit centre alternates through t={D}: {ok}')
print('e (first 80):  ', ''.join(map(str,e[:80])))
print('tau (first 80):', ''.join(str(tau[m]) for m in range(1,81)))
ones=sum(tau[1:]); odd=sum(tau[m] for m in range(1,D+1,2)); even=sum(tau[m] for m in range(2,D+1,2))
print(f'density of ones in tau[1..D] = {ones/D:.4f}; odd positions (e_j != g_j) {odd/((D+1)//2):.4f}; even positions (failed check G_j) {even/(D//2):.4f}')
# longest zero run
best=(0,0); run=0
for m in range(1,D+1):
    if tau[m]==0:
        run+=1
        if run>best[0]: best=(run,m-run+1)
    else: run=0
last1=max(m for m in range(1,D+1) if tau[m]==1)
print(f'longest zero run in tau: length {best[0]} starting at m={best[1]}; last one at m={last1} (of D={D})')
# periodicity tests on tau and on e
def eventually_periodic(seq, pmax, tail_frac=0.5):
    n=len(seq); start=int(n*(1-tail_frac))
    for p in range(1,pmax+1):
        if all(seq[i]==seq[i+p] for i in range(start,n-p)): return p
    return None
print('eventual period of tau (p<=D/4, tested on last half):', eventually_periodic(tau[1:], D//4))
rho_long=right_run(Rstr, ELONG)
e_long=[1-rho_long[2*k] for k in range(ELONG//2)]
print(f'eventual period of e (p<=3000, last half of {len(e_long)} terms):', eventually_periodic(e_long,3000))
print(f'density of e: {sum(e_long)/len(e_long):.4f}; longest run of ones in e: {max(len(s) for s in "".join(map(str,e_long)).split("0"))}; "00" occurrences: {"".join(map(str,e_long)).count("00")}')
