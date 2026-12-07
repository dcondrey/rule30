# Right half-plane i>=1 with boundary x^t(0)=c_t=t mod 2 and ARBITRARY right data.
# Achievable prefixes rho_0..rho_n of column 1 (exact: light cone => width n+1 rows suffice).
# Also the even-time projection e_k = NOT rho_{2k}, and minimal forbidden words of e and of rho.
import sys
n=int(sys.argv[1]) if len(sys.argv)>1 else 18
W=n+2
ach=set()
mask=(1<<(W+1))-1
for r in range(1<<W):
    # bit 0 = position 0 (boundary), bits 1..W = positions 1..W
    x = (r<<1)  # c_0 = 0
    seq=[]
    for t in range(n+1):
        seq.append((x>>1)&1)
        if t==n: break
        # step: new(i)=x(i-1) xor (x(i) or x(i+1)); for i>=1 only; then set boundary
        x = ((x<<1) ^ (x | (x>>1)))
        x &= ~1
        if (t+1)%2==1: x |= 1
    ach.add(tuple(seq))
print('achievable rho prefixes of length',n+1,':',len(ach))
# minimal forbidden rho words (as factors, starting at any phase relative to c? no: rho is phase-locked to c;
# so compute forbidden *prefixes at phase-0 start* separately from factors at each phase)
# Projection to e: e_k = 1 - rho_{2k}
eset=set(tuple(1-s[2*k] for k in range(0,(n+2)//2)) for s in ach)
L=len(next(iter(eset)))
print('achievable e prefixes of length',L,':',len(eset),'of',2**L)
# minimal forbidden e-prefixes (words w such that no achievable e starts with w but every proper prefix is extendable)
from itertools import product
pref=set()
for e in eset:
    for i in range(L+1): pref.add(e[:i])
forb=[]
for ln in range(1,L+1):
    for w in product((0,1),repeat=ln):
        if w not in pref and w[:-1] in pref:
            forb.append(w)
print('minimal forbidden e-prefixes (phase 0 start) up to length',L,':',len(forb))
for w in forb[:40]: print('  ',''.join(map(str,w)))
# factor language of e at any starting even time: collect all factors of achievable e of length k and see which are missing
for k in range(2,min(8,L)+1):
    fac=set()
    for e in eset:
        for i in range(0,L-k+1):
            fac.add(e[i:i+k])
    missing=[w for w in product((0,1),repeat=k) if w not in fac]
    print(f'e-factors of length {k}: {len(fac)} present, missing:',[''.join(map(str,w)) for w in missing][:20])
