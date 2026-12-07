# Shared helpers. Rule 30: x^{t+1}(i) = x^t(i-1) XOR (x^t(i) OR x^t(i+1)). Boundary c_t = t mod 2.
# Strings are read left to right in increasing position: Lstr = y(-N..-1), Rstr = y(1..M).
import random

def left_only(Lstr, TCAP):
    """Left half-line i<=-1 driven by the boundary x^t(0)=c_t. Independent of the right side.
    Returns (l, fail): l[t]=x^t(-1) for t<=stop, fail = first odd t with x^t(-1)=0, or None."""
    N=len(Lstr); S=N+TCAP+2; x=0
    for i,ch in enumerate(Lstr):
        if ch=='1': x|=1<<(S-N+i)
    mask0=(1<<(S+1))-1; l=[]; fail=None
    for t in range(TCAP+1):
        if t%2==1: x|=1<<S
        else: x&=~(1<<S)
        lt=(x>>(S-1))&1; l.append(lt)
        if t%2==1 and lt==0: fail=t; break
        x=((x<<1)^(x|(x>>1)))&mask0
    return l,fail

def right_run(Rstr, TCAP):
    """Right half-plane i>=1 driven by the boundary. Returns rho[0..TCAP], rho_t = x^t(1)."""
    x=0
    for i,ch in enumerate(Rstr):
        if ch=='1': x|=1<<(i+1)
    rho=[]
    for t in range(TCAP+1):
        if t%2==1: x|=1
        else: x&=~1
        rho.append((x>>1)&1)
        x=(x<<1)^(x|(x>>1))
    return rho

def completion_tail(e, D):
    """Lambda from a_0=c, a_1=l with l_{2k}=e_k, l_{2k+1}=1. Returns tau with tau[m]=a_m(0), m=1..D.
    Requires len(e) >= D//2 + 2."""
    T=2*len(e)
    c=sum(1<<t for t in range(T) if t%2==1)
    l=c
    for k,ek in enumerate(e):
        if ek: l|=1<<(2*k)
    prev2,prev=c,l; tau=[None, l&1]; Tm=T
    for m in range(2,D+1):
        cur=(prev>>1)^(prev|prev2); Tm-=1; cur&=(1<<Tm)-1
        tau.append(cur&1); prev2,prev=prev,cur
    return tau

def full_centre(Lstr, Rstr, TCAP):
    """Orbit of the finite row (Lstr, 0, Rstr); returns (centre, lcol) through time TCAP (exact, no boundary imposed)."""
    N=len(Lstr); S=N+TCAP+2; x=0
    for i,ch in enumerate(Lstr):
        if ch=='1': x|=1<<(S-N+i)
    for i,ch in enumerate(Rstr):
        if ch=='1': x|=1<<(S+1+i)
    cen=[]; lc=[]
    for t in range(TCAP+1):
        cen.append((x>>S)&1); lc.append((x>>(S-1))&1)
        x=(x<<1)^(x|(x>>1))
    return cen,lc

def consistent_right_prefixes(target_e, nmax):
    """DFS over right rows on [1,n]: keep those whose rho_t (exact for t<=n-1) satisfies rho_{2k} = NOT target_e[k]
    for all even 2k <= n-1. Returns list cnt[n] = number of consistent rows of width n, and one witness of the
    last nonempty width. target_e[k] must be defined for 2k <= nmax-1."""
    cur=['']; cnt=[1]; witness=''
    for n in range(1,nmax+1):
        nxt=[]
        for p in cur:
            for b in '01':
                q=p+b
                rho=right_run(q, n-1)
                ok=True
                for t in range(0,n,2):
                    if rho[t]!=1-target_e[t//2]: ok=False; break
                if ok: nxt.append(q)
        cnt.append(len(nxt))
        if not nxt: break
        cur=nxt; witness=cur[0]
    return cnt,witness
