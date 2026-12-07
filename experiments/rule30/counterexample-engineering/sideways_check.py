# Cross-validate the sideways generate-and-check representation against forward simulation.
# Sideways: columns a_0=c=(01)^inf, a_1=l (l_odd=1, l_{2k}=e_k), a_{m+1}(t)=a_m(t+1)^(a_m(t)|a_{m-1}(t)).
# Time-0 row y(-m)=a_m(0). Left-finite at offset N: a_N(0)=1, a_m(0)=0 for m>N.
# Odd m=2j+1>N: a_m(0) is permutive in e_j -> e_j forced. Even m=2j>N: check G_j(e_<j)=0.
import sys
N=int(sys.argv[1]); JMAX=int(sys.argv[2]) if len(sys.argv)>2 else 60
def col0(e, m):
    # a_m(0) given e_0..e_{len-1}; need a_i(t) for t<=m-i
    T=m+2
    a0=[t%2 for t in range(T)]
    a1=[1 if t%2 else (e[t//2] if t//2<len(e) else None) for t in range(T)]
    prev2,prev=a0,a1
    for i in range(2,m+1):
        cur=[None]*T
        for t in range(T-1):
            u1,u0,v0=prev[t+1],prev[t],prev2[t]
            cur[t]=None if None in (u1,u0,v0) else u1^(u0|v0)
        prev2,prev=prev,cur
    return prev[0] if m>=2 else (a1[0] if m==1 else a0[0])
j0=(N+1)//2
import itertools
results=[]
for block in itertools.product((0,1),repeat=j0):
    e=list(block)
    # y(-N)=1
    if col0(e,N)!=1: continue
    # also conditions a_m(0)=0 for m<=N? no: m<=N is the row itself (free). Only m>N.
    # Generate and check
    fail=None
    for m in range(N+1, 2*JMAX+2):
        if m%2==1:
            j=m//2
            # force e_j so that a_m(0)=0
            assert len(e)==j, (len(e),j)
            e.append(0)
            if col0(e,m)!=0:
                e[-1]=1
                assert col0(e,m)==0, 'permutivity violated'
        else:
            if col0(e,m)!=0:
                fail=m; break
    results.append((block, fail, ''.join(map(str,e[:12]))))
print(f'N={N}: initial blocks with y(-N)=1: {len(results)} of {2**j0}')
# forward simulation of the time-0 row defined by y(-m)=a_m(0), m=1..N
def forward_fail(e, N, TCAP=200):
    row=[col0(e,m) for m in range(1,N+1)]  # y(-1..-N)
    S=N+TCAP+2; mask0=(1<<(S+1))-1
    x=0
    for m,b in enumerate(row, start=1):
        if b: x|=1<<(S-m)
    t=0
    while t<TCAP:
        x=((x<<1)^(x|(x>>1)))&mask0; t+=1
        if t%2==1:
            x|=1<<S
            if not (x>>(S-1))&1: return t
        else: x&=~(1<<S)
    return None
for block,fail,epre in results:
    e=list(block)
    ff=forward_fail(e,N)
    print(f'  block={"".join(map(str,block))} sideways_first_failing_column={fail} forward_first_failing_odd_time={ff} e_prefix={epre}')
