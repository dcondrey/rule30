"""m(L): the longest prefix of cells 1..m determined (equal for every infinite right row) after L steps of the all-ones
drive, by refutation.

Usage: PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with python-sat python -B capture.py LMIN LMAX > capture.txt
"""
import itertools, sys
from pysat.solvers import Cadical153
def build(T, drive):
    var={}; n=[0]
    def V(t,j):
        if (t,j) not in var: n[0]+=1; var[(t,j)]=n[0]
        return var[(t,j)]
    cl=[]
    J=40
    for t in range(T):
        for j in range(1, J+T-t):
            out=V(t+1,j); a=V(t,j-1) if j>1 else None; b=V(t,j); c=V(t,j+1)
            for bits in itertools.product((0,1),repeat=3):
                if j==1 and bits[0]!=drive(t): continue
                o=bits[0]^(bits[1]|bits[2]); lits=[]
                for lit,bv in zip((a,b,c),bits):
                    if lit is None: continue
                    lits.append(-lit if bv else lit)
                lits.append(out if o else -out); cl.append(lits)
    return cl,V
for L in range(int(sys.argv[1]), int(sys.argv[2])+1):
    cl,V=build(L, lambda t:1)
    s=Cadical153(bootstrap_with=cl); m=0; pat=''
    for j in range(1,30):
        ok0=s.solve(assumptions=[-V(L,j)]); ok1=s.solve(assumptions=[V(L,j)])
        if ok0 and ok1: break
        m=j; pat+='0' if ok0 else '1'
    s.delete(); print(L,m,pat,flush=True)
