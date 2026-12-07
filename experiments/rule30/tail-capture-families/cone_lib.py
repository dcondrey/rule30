"""Right-cone refutation: forced(w, T, v, Solver) is True when x_1(T) = v for every right row under the drive
x_0(t) = w(t mod len(w)), that is, when x_1(T) = 1 - v is UNSAT. Truth-table clauses over cells (t, j),
1 <= j <= T - t + 1, Rule 30 x'(j) = x(j-1) XOR (x(j) OR x(j+1)), cell 0 the drive."""
import itertools


def forced(w, T, v, Solver):
    p=len(w); var={}; n=[0]
    def V(t,j):
        if j==0: return None
        if (t,j) not in var: n[0]+=1; var[(t,j)]=n[0]
        return var[(t,j)]
    cl=[]
    for t in range(T):
        for j in range(1, T-t+1):
            out=V(t+1,j); a=V(t,j-1); b=V(t,j); c=V(t,j+1)
            for bits in itertools.product((0,1),repeat=3):
                if j-1==0 and bits[0]!=int(w[t%p]): continue
                o=bits[0]^(bits[1]|bits[2])
                lits=[]
                for lit,bv in zip((a,b,c),bits):
                    if lit is None: continue
                    lits.append(-lit if bv else lit)
                lits.append(out if o else -out)
                cl.append(lits)
    with Solver(bootstrap_with=cl) as s:
        return not s.solve(assumptions=[V(T,1) if v==0 else -V(T,1)])
