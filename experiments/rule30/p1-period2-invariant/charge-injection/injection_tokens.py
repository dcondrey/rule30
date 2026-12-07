"""Maximum matching of forced steps into the token set of charge inequality (12), n = 8..18.
Tokens (R-universal): 2-positions i in D_j, plus credit universal tokens ([22 in W] at c=2, 3 at c=3).
Tokens (R-factor): 2-positions i in D_j, plus one token per occurrence of 22 at (i,i+1), adjacent to
step j iff i in D_j or i+1 in D_j, plus 3 universal tokens at c=3.
D_j as in injection_probe.py: single-flip dependency of cut_j with the forced prefix held fixed.
Pre-registration: PREREGISTRATION-CHARGE-INJECTION-TOKENS.md."""
import sys
from multiprocessing import Pool
sys.path.insert(0, "experiments/rule30/p1-period2-invariant")
import seam_history_inheritance as shi
from psi_kernel import Endpoint
def s(t): return "".join(map(str, t))
def words(n):
    out = []
    def rec(w):
        if len(w) == n: out.append(tuple(w)); return
        for x in (1, 2):
            if x == 1 and w and w[-1] == 1: continue
            rec(w + [x])
    rec([]); return out
def endpoint(seq):
    e = Endpoint()
    for x in seq: e.append(x)
    return e
def cut(Wp, Q, j, n):
    e = endpoint(tuple(Wp) + tuple(Q[:j]))
    return e.peek(Q[j])[1][n]
def max_matching(adj, nsteps):
    match_pos = {}
    def try_step(j, seen):
        for i in adj[j]:
            if i in seen: continue
            seen.add(i)
            if i not in match_pos or try_step(match_pos[i], seen):
                match_pos[i] = j
                return True
        return False
    return sum(1 for j in range(nsteps) if try_step(j, set()))
def analyse(W):
    n = len(W)
    e = endpoint(W)
    pairs = [i for i in range(n - 1) if W[i] == 2 and W[i + 1] == 2]
    n2 = sum(1 for x in W if x == 2)
    out = {}
    for c in (2, 3):
        r, Q = shi.run(e, W, n, c, "wide", n + 4)
        if r == 0:
            out[c] = None
            continue
        adj2, adjf, dsizes = [], [], []
        for j in range(r):
            base = cut(W, Q, j, n)
            assert base == c
            D = [i for i in range(n) if cut(W[:i] + (3 - W[i],) + W[i + 1:], Q, j, n) != c]
            Dset = set(D)
            dsizes.append(len(D))
            two = [i for i in D if W[i] == 2]
            adj2.append(two)
            toks = list(two) + [("p", i) for i in pairs if i in Dset or i + 1 in Dset]
            if c == 3:
                toks += [("u", k) for k in range(3)]
            adjf.append(toks)
        m2 = max_matching(adj2, r)
        mf = max_matching(adjf, r)
        credit = (1 if pairs else 0) if c == 2 else 3
        out[c] = dict(run=r, m2=m2, mf=mf, credit=credit, du=m2 + credit - r, df=mf - r,
                      n2=n2, n22=len(pairs), dsizes=dsizes, adj2=[sorted(a) for a in adj2])
    return s(W), out
def fmt(w, d):
    return (f"W={w} run={d['run']} m_2={d['m2']} #2={d['n2']} #22={d['n22']} "
            f"credit={d['credit']} m_factor={d['mf']} d_univ={d['du']} d_factor={d['df']}")
if __name__ == "__main__":
    NMIN = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    NMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 18
    with Pool(4) as pool:
        for n in range(NMIN, NMAX + 1):
            ws = words(n)
            results = pool.map(analyse, ws, chunksize=16)
            for c in (2, 3):
                recs = [(w, o[c]) for w, o in results if o[c] is not None]
                ds = [x for _, d in recs for x in d["dsizes"]]
                wu = min(recs, key=lambda t: t[1]["du"])
                wf = min(recs, key=lambda t: t[1]["df"])
                m2min = min(d["m2"] - d["run"] for _, d in recs)
                print(f"n={n} c={c}: words={len(ws)} nonzero_run={len(recs)} min(m_2 - run) = {m2min} | "
                      f"min d_univ = {wu[1]['du']} at {fmt(*wu)} | min d_factor = {wf[1]['df']} at {fmt(*wf)} | "
                      f"mean |D_j| = {sum(ds)/len(ds):.1f}, min {min(ds)}")
                users = [(w, d) for w, d in recs if d["m2"] < d["run"]]
                print(f"      credit users (m_2 < run): {len(users)}")
                for w, d in users:
                    print(f"      {fmt(w, d)}")
                    print(f"        2-token adjacency per step: {d['adj2']}")
            sys.stdout.flush()
