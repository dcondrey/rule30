# Angle A: spatially periodic / zero right environments versus the best arbitrary environment, L of width <= NMAX.
import sys
from r30lib import *
NMAX=int(sys.argv[1]) if len(sys.argv)>1 else 11
QMAX=int(sys.argv[2]) if len(sys.argv)>2 else 6
TCAP=120
envs={}
for q in range(1,QMAX+1):
    for p in range(1<<q):
        pat=''.join(str((p>>i)&1) for i in range(q))
        R=(pat*((TCAP+4)//q+1))[:TCAP+4]
        rho=right_run(R,TCAP)
        envs[(q,pat)]=[1-rho[2*k] for k in range(TCAP//2)]
print(f'{len(envs)} periodic environments, periods <= {QMAX}')
overall=0
for N in range(1,NMAX+1):
    bestper=0; bestarb=0; info=None
    for r in range(1<<(N-1)):
        L='1'+''.join(str((r>>i)&1) for i in range(N-1))
        l,tpin=left_only(L,TCAP)
        e=[l[2*k] for k in range(0,(len(l)+1)//2) if 2*k<len(l)]
        cnt,_=consistent_right_prefixes(e,tpin+1)
        nempty=next((n for n,c in enumerate(cnt) if c==0), None)
        darb=tpin if nempty is None else nempty-1
        for key,ee in envs.items():
            k=next((k for k in range(len(e)) if ee[k]!=e[k]), None)
            d=tpin if k is None else min(tpin,2*k)
            if d>bestper: bestper=d; info=(L,key)
        bestarb=max(bestarb,darb)
    print(f'N={N:2d}: best death time with periodic env = {bestper:3d} {info}   best with arbitrary env = {bestarb:3d}')
