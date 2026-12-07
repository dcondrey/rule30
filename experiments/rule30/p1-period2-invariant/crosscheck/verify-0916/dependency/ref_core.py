"""Referee's independent core for RESULTS-DEPENDENCY-LAW.md.

Nothing here is copied from propagation_law.py / dependency_laws.py / injection_probe.py.
CONE is re-derived from the carry action written in psi_kernel's docstring and asserted equal to
psi_kernel.CONE; the triangle is built directly from the recurrence
    T[u][-u-1] = e_u,  T[u][-u] = e_u XOR 3,  T[u][d+1] = CONE[T[u-1][d]][T[u][d]]  (d in [-u, u-1])
and cross-checked once against psi_kernel.Endpoint on random sequences (see check_moore.py).
Column u is stored as a list col with col[d + u + 1] = T[u][d], d in [-u-1, u]."""
import sys
P1 = "experiments/rule30/p1-period2-invariant"
sys.path.insert(0, P1)


def _carry(sym, st):
    a, b = sym >> 1, sym & 1
    c, d = st >> 1, st & 1
    return 2 * (c ^ (a | b)) + (d ^ (c | a))


FWD = [[_carry(s, t) for t in range(4)] for s in range(4)]
INV = []
for _s in range(4):
    _inv = [None] * 4
    for _t in range(4):
        assert _inv[FWD[_s][_t]] is None
        _inv[FWD[_s][_t]] = _t
    INV.append(_inv)
BND = INV[3]


def _swap(x):
    return 2 * (x & 1) + (x >> 1)


CONE = [[INV[_swap(l)][r] for r in range(4)] for l in range(4)]

from psi_kernel import CONE as K_CONE, BOUNDARY as K_BND, Endpoint  # noqa: E402

assert [list(r) for r in K_CONE] == CONE, "CONE re-derivation differs from psi_kernel"
assert list(K_BND) == BND == [3, 2, 1, 0], "BOUNDARY re-derivation differs from psi_kernel"


def Hb(x):
    return x >> 1


def Lo(x):
    return x & 1


def Eb(x):
    return (1 + (x >> 1) + (x & 1)) & 1


def qa(x):
    return 1 if x == 0 else 0


def qb(x):
    return 1 if (x & 1) == 0 else 0


def next_column(prev, u, x):
    """Column u from column u-1 (prev, indexed d + u) and the new symbol x."""
    col = [0] * (2 * u + 2)
    col[0] = x
    col[1] = x ^ 3
    for k in range(2 * u):          # k = d + u, d in [-u, u-1]
        col[k + 2] = CONE[prev[k]][col[k + 1]]
    return col


def triangle(seq):
    T = []
    for u, x in enumerate(seq):
        if u == 0:
            T.append([x, x ^ 3])
        else:
            T.append(next_column(T[u - 1], u, x))
    return T


def cell(T, u, d):
    return T[u][d + u + 1]


def forced_run(W, c, maxrows=None):
    """Replicates seam_history_inheritance.run semantics (wide grammar) on the referee's triangle:
    at each step take the FIRST s in (1, 2) with T[u][n] == c, stop if none or if s makes a 11."""
    n = len(W)
    if maxrows is None:
        maxrows = n + 4
    seq = list(W)
    T = triangle(seq)
    Q = []
    for _ in range(maxrows):
        u = len(seq)
        hit = None
        for s in (1, 2):
            col = next_column(T[u - 1], u, s)
            if col[n + u + 1] == c:
                hit = (s, col)
                break
        if hit is None:
            break
        s, col = hit
        if s == 1 and seq[-1] == 1:
            break
        seq.append(s)
        T.append(col)
        Q.append(s)
    return len(Q), tuple(Q), T


def dep_sets(W, Q, c):
    """D_j = {i < n : T'[n+j][n] != c} for the triangle T' of (W with W_i flipped) Q[:j+1]."""
    n = len(W)
    r = len(Q)
    D = [[] for _ in range(r)]
    for i in range(n):
        Wp = list(W)
        Wp[i] = 3 - Wp[i]
        T = triangle(Wp + list(Q))
        for j in range(r):
            if T[n + j][n + (n + j) + 1] != c:
                D[j].append(i)
    return D


def max_matching(adj, nsteps):
    """Maximum bipartite matching steps -> positions by augmenting paths (referee's own writing)."""
    owner = {}

    def augment(j, visited):
        for i in adj[j]:
            if i in visited:
                continue
            visited.add(i)
            if i not in owner or augment(owner[i], visited):
                owner[i] = j
                return True
        return False

    size = 0
    for j in range(nsteps):
        if augment(j, set()):
            size += 1
    return size


def hall_deficiency(adj, nsteps):
    """max over subsets S of steps of |S| - |N(S)|, brute force; matching = nsteps - deficiency (Konig/Hall)."""
    from itertools import combinations
    best = 0
    for k in range(1, nsteps + 1):
        for S in combinations(range(nsteps), k):
            N = set()
            for j in S:
                N.update(adj[j])
            best = max(best, k - len(N))
    return best


def greedy(adj, step_order, pick):
    r = len(adj)
    if step_order == "forward":
        order = list(range(r))
    elif step_order == "reverse":
        order = list(range(r - 1, -1, -1))
    elif step_order == "size":
        order = sorted(range(r), key=lambda j: (len(adj[j]), j))
    else:
        raise ValueError(step_order)
    used = set()
    size = 0
    for j in order:
        cand = [i for i in adj[j] if i not in used]
        if cand:
            used.add(min(cand) if pick == "oldest" else max(cand))
            size += 1
    return size


ORDERS = [(so, pk) for so in ("forward", "reverse", "size") for pk in ("oldest", "newest")]


def fresh_first_fail(D, adj):
    seen = set()
    for j in range(len(D)):
        if not any(i not in seen for i in adj[j]):
            return j
        seen.update(D[j])
    return None


def nested_first_fail(adj):
    for j in range(1, len(adj)):
        if set(adj[j]) <= set(adj[j - 1]):
            return j
    return None


def hardcore_words(n):
    out = []

    def rec(w):
        if len(w) == n:
            out.append(tuple(w))
            return
        for x in (1, 2):
            if x == 1 and w and w[-1] == 1:
                continue
            rec(w + [x])

    rec([])
    return out


def analyse(W, c):
    n = len(W)
    r, Q, T = forced_run(W, c)
    if r == 0:
        return None
    for j in range(r):
        assert cell(T, n + j, n) == c
    D = dep_sets(W, Q, c)
    adj = [[i for i in Dj if W[i] == 2] for Dj in D]
    m = max_matching(adj, r)
    return dict(W=W, c=c, r=r, Q=Q, D=D, adj=adj, m=m,
                fresh=fresh_first_fail(D, adj), nested=nested_first_fail(adj),
                greedy={o: greedy(adj, *o) for o in ORDERS})


def s(t):
    return "".join(map(str, t))
