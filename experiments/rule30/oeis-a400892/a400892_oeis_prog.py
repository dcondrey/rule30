# Requires python-sat (pip install python-sat).
from pysat.solvers import Cadical153
def A400892_list(nmax):
    w = 2*nmax - 1; v = {}
    for t in range(2*nmax - 1):
        for i in range(1, w - t + 1): v[t, i] = len(v) + 1
    s = Cadical153()
    for t in range(2*nmax - 2):
        for i in range(1, w - t):
            for l in (0, 1):
                if i == 1 and l != t % 2: continue
                for c in (0, 1):
                    for r in (0, 1):
                        cl = [-v[t, i] if c else v[t, i], -v[t, i+1] if r else v[t, i+1]]
                        if i > 1: cl.append(-v[t, i-1] if l else v[t, i-1])
                        s.add_clause(cl + [v[t+1, i] if l ^ (c | r) else -v[t+1, i]])
    words, out = [""], []
    for n in range(1, nmax + 1):
        words = [u + b for u in words for b in "01" if s.solve(
            assumptions=[v[2*k, 1] if d == "1" else -v[2*k, 1] for k, d in enumerate(u + b)])]
        out.append(len(words))
    return out
print(A400892_list(30))
