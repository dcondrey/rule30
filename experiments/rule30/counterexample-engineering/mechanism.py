# Survivor mechanism for the left-finite relaxation, with and without the right-side response constraint.
# For each N: all 2^(N-1) left rows; pin check at odd t; e_k = x^{2k}(-1).
# Extra kill: e must avoid the forbidden factor 00 (proved from the right half-plane rule) and
# must be a prefix in the achievable e-language (computed exactly from arbitrary right data).
import sys, itertools
NMAX=int(sys.argv[1]) if len(sys.argv)>1 else 20
TCAP=int(sys.argv[2]) if len(sys.argv)>2 else 200
# exact achievable e-prefixes (phase-0 start) from rightlang logic, length L
def achievable_e(n):
    W=n+2; ach=set()
    for r in range(1<<W):
        x=(r<<1); seq=[]
        for t in range(n+1):
            seq.append((x>>1)&1)
            if t==n: break
            x=((x<<1)^(x|(x>>1))); x&=~1
            if (t+1)%2==1: x|=1
        ach.add(tuple(1-seq[2*k] for k in range(0,(n+2)//2)))
    return ach
EL=9
ach=achievable_e(2*EL-1)
L=len(next(iter(ach)))
pref=set()
for e in ach:
    for i in range(L+1): pref.add(e[:i])
print('achievable e-prefix language computed to length',L,'(',len(ach),'words )')
for N in range(2,NMAX+1):
    S=N+TCAP+2
    mask0=(1<<(S+1))-1
    surv_pin=[0]*(TCAP+1); surv_both=[0]*(TCAP+1)
    maxt_pin=0; maxt_both=0
    for r in range(1<<(N-1)):
        x=(1<<(S-N))|(r<<(S-N+1))
        e=[]
        t=0; alive_pin=True; alive_both=True
        e.append((x>>(S-1))&1)
        if tuple(e) not in pref: alive_both=False
        while t<TCAP and alive_pin:
            x=((x<<1)^(x|(x>>1)))&mask0; t+=1
            if t%2==1: x|=(1<<S)
            else: x&=~(1<<S)
            if t%2==1:
                if not (x>>(S-1))&1: alive_pin=False; break
            else:
                e.append((x>>(S-1))&1)
                if alive_both and len(e)<=L and tuple(e) not in pref: alive_both=False
            surv_pin[t]+=1
            if alive_both: surv_both[t]+=1
            maxt_pin=max(maxt_pin,t)
            if alive_both: maxt_both=max(maxt_both,t)
    # report survivors at a few times
    pts=[N-1 if (N-1)%2 else N-2, N+1, N+5, N+9, N+13, N+17, N+21]
    pts=[p for p in pts if 0<p<=TCAP]
    print(f'N={N:2d} last_pin_survival_time={maxt_pin:3d} with_response_constraint={maxt_both:3d} | survivors(pin/both) at t=' + ' '.join(f'{p}:{surv_pin[p]}/{surv_both[p]}' for p in pts))
