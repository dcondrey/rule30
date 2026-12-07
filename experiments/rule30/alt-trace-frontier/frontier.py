"""Zero-cost frontier algebra for the alternating (and any periodic) centre.

Backs the PROVED sections of `docs/rule30/RESULTS-alt-trace-fiber.md`.  Every
identity there is reproduced by `test_frontier.py`.

State `(T, A, B)`, `|A| = T`, `|B| = T-1`, at a macro boundary:

    O_j = A_j OR B_(j-1),  j = 1..T,   B_0 = c_(T-1)
    feed v:   C_1 = v,  C_(j+1) = C_j XOR O_j          -> |C| = T+1
    output    L_(T+1) = C_(T+1) = v XOR parity(O)
    state -> (T+1, C, A)
    pinned:   P_j = C_j OR A_(j-1),  j = 1..T+1,  A_0 = c_T
    D_1 = w,  D_(j+1) = D_j XOR P_j                    -> |D| = T+2
    output    L_(T+2) = D_(T+2) = w XOR parity(P)
    state -> (T+2, D, C)

Zero support cost forces `v = parity(O)`, which collapses the scan to a suffix
parity.  See the module tests for the four lemmas:

  (L1) parity(S(X)) = H_1(X)                                   suffix parity
  (L2) zero cost => C = S(O), D = S(P)                          normal form
  (L3) pi_next = c_(T+1) XOR H_1(O) XOR H_1(P) XOR Omega(D,C)   next OR parity
  (L4) Omega is one bilinear form, M[i][m] = min(i-1,m) mod 2,
       and rank_F2(M) = T for every T                           full rank

(L3)'s leading term is the centre bit `c_(T+1)`, NOT the constant 1; fixing it
to 1 is correct only at the phase-01 macro boundary and fails on half of all
surviving states.  (L4) is why no bounded moment family can summarise Omega.
"""

from __future__ import annotations


def parity(X) -> int:
    p = 0
    for v in X:
        p ^= v
    return p


def suffix_parity(X):
    """S(X)_j = XOR of X_i for i >= j."""
    out, acc = [0] * len(X), 0
    for j in range(len(X) - 1, -1, -1):
        acc ^= X[j]
        out[j] = acc
    return out


def H1(X) -> int:
    """XOR of the odd-indexed entries, 1-based: X_1, X_3, X_5, ..."""
    return sum(X[i] for i in range(0, len(X), 2)) & 1


def or_word(A, B, c_prev):
    """O_j = A_j OR B_(j-1), j = 1..T, with B_0 = c_prev."""
    T = len(A)
    return [A[j - 1] | (B[j - 2] if j >= 2 else c_prev) for j in range(1, T + 1)]


def zero_cost_macro(A, B, c_prev, c_T, c_next):
    """One macro under zero support cost.  Returns None if the pin does not
    survive (parity(P) != 1).  Otherwise a dict with O, C, P, D, Omega and the
    next OR parity."""
    T = len(A)
    O = or_word(A, B, c_prev)
    v = parity(O)                                   # forced: output must be 0
    C = [v]
    for j in range(T):
        C.append(C[-1] ^ O[j])
    P = [C[j - 1] | (A[j - 2] if j >= 2 else c_T) for j in range(1, T + 2)]
    if parity(P) != 1:
        return None
    D = [1]
    for j in range(T + 1):
        D.append(D[-1] ^ P[j])
    Om = 0
    for j in range(1, T + 3):
        Om ^= D[j - 1] & (C[j - 2] if j >= 2 else c_next)
    Op = [D[j - 1] | (C[j - 2] if j >= 2 else c_next) for j in range(1, T + 3)]
    return dict(O=O, C=C, P=P, D=D, Omega=Om, pi_next=parity(Op),
                A_next=D[:], B_next=C[:])


def coupling_matrix(T):
    """M[i][m] = min(i-1,m) mod 2, i = 1..T+1, m = 1..T."""
    return [[min(i - 1, m) % 2 for m in range(1, T + 1)]
            for i in range(1, T + 2)]


def omega_closed(P, O, c_next) -> int:
    """Omega via the closed form, for cross-checking zero_cost_macro."""
    T = len(O)
    acc = parity(P) & c_next
    M = coupling_matrix(T)
    for i in range(1, T + 2):
        for m in range(1, T + 1):
            if M[i - 1][m - 1]:
                acc ^= P[i - 1] & O[m - 1]
    return acc


def omega_triple_count(P, O) -> int:
    """What Omega counts.

    `min(i-1,m) = |{k : k < i and k <= m}|`, so the bilinear form is

        Omega = parity of #{(k,i,m) : P_i = 1, O_m = 1, 1 <= k < i, k <= m}

    Equivalently: give each `P`-one at `i` the interval `[1, i-1]` and each
    `O`-one at `m` the interval `[1, m]`; then Omega is the parity of the total
    area of all pairwise overlaps.  The coefficient matrix is an incidence
    matrix of that partial order, which is why it is full rank rather than
    arbitrary.
    """
    n = 0
    for i in range(1, len(P) + 1):
        if not P[i - 1]:
            continue
        for m in range(1, len(O) + 1):
            if O[m - 1]:
                n += min(i - 1, m)
    return n & 1


def rank_f2(rows) -> int:
    vecs = [int("".join(map(str, r)), 2) for r in rows if r]
    piv, r = [], 0
    for v in vecs:
        for p in piv:
            v = min(v, v ^ p)
        if v:
            piv.append(v)
            piv.sort(reverse=True)
            r += 1
    return r


# ---------------------------------------------------------------------------
# Support budget for an arbitrary periodic centre word.
# ---------------------------------------------------------------------------
def left_cells(word, u, D):
    """P_j(0) for j = 1..D.  `u` supplies col_1 at the centre-zero times."""
    p = len(word)
    c = [int(word[t % p]) for t in range(D + 2)]
    col, bi = [], 0
    for t in range(D + 1):
        if c[t] == 1:
            col.append(1 - c[t + 1])
        else:
            if bi >= len(u):
                return None
            col.append(c[t + 1] ^ u[bi])
            bi += 1
    prev2, prev1 = c[:len(col) + 1], col
    out = [prev1[0]]
    while len(out) < D:
        n = min(len(prev1) - 1, len(prev2))
        if n < 1:
            break
        prev2, prev1 = prev1, [prev1[t + 1] ^ (prev1[t] | prev2[t])
                               for t in range(n)]
        out.append(prev1[0])
    return out


def _zero_times(word, D):
    p = len(word)
    return [t for t in range(D + 1) if int(word[t % p]) == 0]


def support_H(word, K, cap=140, hardcore=False, samples_ok=None,
              witness=False, collect_rows=None):
    """Deepest left prefix reconstructible on <= K ones.

    TWO DIFFERENT RELAXATIONS -- do not mix their numbers.

    `hardcore=False` (default): the only constraint is the general necessary
    condition `u(t)=1 => u(t+1)=1-c(t)` from the update at x=1.  It couples
    ADJACENT times, so for a word whose centre-zero times are non-adjacent (the
    alternating word among them) it constrains nothing between consecutive free
    bits and the search runs over all sample words.  This is the weaker model
    and the only one available for a general periodic word, since the no-11
    condition below is derived for the alternating centre specifically.

    `hardcore=True`: additionally forbid `11` in consecutive samples.  For the
    alternating centre this is a separately proved necessary condition (the
    two-row identity, `RESULTS-BILATERAL.md`), and it is the model the recorded
    `H_01`/`H_10` tables use.  Do NOT enable it for a general word; it is not
    known to be necessary there.

    Both are supersets of the realizable right columns, so a terminating search
    is a sound exclusion under either.  Returns (H, nodes, hit_cap); hit_cap
    True means the search did not terminate and is NOT an exclusion.
    """
    p = len(word)
    best, nodes, hit = 0, 0, False
    best_u: list[int] = []
    zt = _zero_times(word, cap)
    stack = [[]]
    while stack:
        u = stack.pop()
        nodes += 1
        D = 0
        while D + 1 <= cap and len(_zero_times(word, D)) <= len(u):
            D += 1
        D -= 1
        cells = (left_cells(word, u, D) or []) if D >= 1 else []
        run, Dstar = 0, len(cells)
        for i, val in enumerate(cells):
            run += val
            if run > K:
                Dstar = i
                break
        if Dstar > best:
            best, best_u = Dstar, list(u)
            if collect_rows is not None:
                collect_rows.clear()
        if collect_rows is not None and Dstar == best and len(collect_rows) < 500:
            collect_rows.add(
                tuple(i + 1 for i, v in enumerate(cells[:Dstar]) if v))
        if run > K:
            continue
        if D >= cap or len(u) >= len(zt):
            hit = True
            continue
        t_new = zt[len(u)]
        for nb in (0, 1):
            if samples_ok is not None:
                # General model: the realizable-sample automaton of
                # `sample_filter.py`, derived for an arbitrary periodic word.
                # It subsumes both checks below, being exact for the same
                # col_2-free relaxation, and is the only sound filter for p > 2.
                if not samples_ok(u + [nb]):
                    continue
            elif u:
                if hardcore and u[-1] == 1 and nb == 1:
                    continue
                t_prev = zt[len(u) - 1]
                if u[-1] == 1 and t_prev + 1 == t_new and \
                        nb != 1 - int(word[t_prev % p]):
                    continue
            stack.append(u + [nb])
    if witness:
        return best, nodes, hit, best_u
    return best, nodes, hit


# Reproduced independently at K <= 20 (2026-09-08), including the tabled 16 and
# 20; K = 24 and 26 are still from the external continuation.
SUPPORT_TABLE = {
    "01": {0: 1, 1: 7, 2: 17, 4: 28, 8: 56, 10: 79},
    "10": {0: 0, 1: 2, 2: 6, 4: 8, 8: 24, 10: 31},
}

# Space-7/time-4 torus: a genuine infinite spacetime with alternating centre and
# left support density exactly 1/7, so H(K) >= 7K over actual-right configs and
# no universal support density above 1/7 is provable.
TORUS_ROWS = ("0000001", "1000011", "0100110", "1111101")
