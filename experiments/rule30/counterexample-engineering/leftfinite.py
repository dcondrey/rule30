# Left-finite relaxation of the period-two candidate.
# Left half-line i<=-1, boundary x^t(0)=c_t=t mod 2, finite initial left row of width N (y(-N)=1).
# Requirement: x^t(-1)=1 at every odd t (equivalently x^t(-1) xor x^t(-2) = 1 at even t).
# For each N, simulate all 2^(N-1) rows; record first odd failure time; count survivors by time.
import sys
NMAX=int(sys.argv[1]) if len(sys.argv)>1 else 18
TCAP=int(sys.argv[2]) if len(sys.argv)>2 else 400
def run(N):
    # bit b <-> position b - S ; S = N + TCAP + 2 so the left edge never goes below bit 0
    S=N+TCAP+2
    # positions -N..-1 : bits S-N .. S-1 ; position 0: bit S
    fails={}
    surv=[0]*(TCAP+1)
    best=(-1,None)
    for r in range(1<<(N-1)):
        # y(-N)=1 at bit S-N, free bits for positions -N+1..-1
        x = (1<<(S-N)) | (r<<(S-N+1))
        # position 0 at time 0: c_0=0 (bit S clear)
        mask0=(1<<(S+1))-1   # keep positions <= 0
        t=0; ok=True
        while t<TCAP:
            # step
            x = ((x<<1) ^ (x | (x>>1))) & mask0
            t+=1
            # impose boundary c_t
            if t%2==1: x |= (1<<S)
            else: x &= ~(1<<S)
            if t%2==1:
                if not (x>>(S-1))&1:
                    ok=False; break
            surv[t]+=1
        T = t if not ok else TCAP
        fails[T]=fails.get(T,0)+1
        if T>best[0]: best=(T,r)
    return fails,surv,best
for N in range(1,NMAX+1):
    fails,surv,best=run(N)
    mx=max(fails)
    alive=sum(v for k,v in fails.items() if k>=TCAP)
    # survivors still alive at times 2N, 2N+10, 2N+20 (odd checks only matter)
    print(f'N={N:2d} rows={1<<(N-1):7d} max_fail_time={mx:4d} alive_at_cap={alive} last_survivor_row_bits={best[1]:0{max(N-1,1)}b}' if N>1 else f'N={N:2d} rows=1 max_fail_time={mx} alive_at_cap={alive}')
