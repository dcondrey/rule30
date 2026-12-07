"""Three knot-theory bridges to S3, each gated by one decisive necessary condition.

Pre-registered before the first run (2026-09-18). Zero-wall half-line, x in {0,1}^N,
F(x)_1 = x_2 XOR x_1, F(x)_m = x_(m+1) XOR (x_m OR x_(m-1)); wall trace c_t(x) = F^t(x)_1.

T1 braid / pseudo-Anosov. A pA stretch factor is an algebraic unit. The merge automaton of
   attempt-backward-tree.md Lemma 2 grows at the largest root of x^3 - x^2 - 2 (refute pass
   factorisation of x^4 - 2x^3 + x^2 - 2x + 2). KILL if that cubic is irreducible with
   constant term not +-1.
T2 knot colourings. A biquandle (the structure behind colouring invariants of knots, needing
   Reidemeister II) requires an invertible braiding R: X^2 -> X^2. X = cyclic columns of
   length n, T(a,b)[t] = a[t+1] XOR (a[t] OR b[t]) is the left-permutive column recursion.
   KILL if neither R1(b,a) = (a, T(a,b)) nor R2(a,b) = (T(a,b), a) is a bijection for any
   n <= 6. The Yang-Baxter equation is reported too (a positive-braid-monoid action would
   still be information), but invertibility is the gate.
T3 iterated monodromy / kneading. c is a tree automorphism of {0,1}^N (c_t = x_(t+1) XOR
   K_t(x_1..x_t)). Automaton-group, IMG and kneading-order machinery all need it finite-state,
   i.e. boundedly many distinct sections g|_u. KILL if the distinct-section count at depth n,
   truncated to depth L (a lower bound, exact when it hits 2^n), grows without bound.
   Controls: binary odometer (known 2 sections) must read 2; Rule 90 on the zero wall
   (linear) is reported for comparison.

usage: uv run --no-project --with numpy python knot_bridges.py [NMAX=11] [L=10]
"""
import itertools
import sys

import numpy as np

EXACT = len(sys.argv) > 1 and sys.argv[1] == "--exact"
NMAX = int(sys.argv[1]) if len(sys.argv) > 1 and not EXACT else 11
L = int(sys.argv[2]) if len(sys.argv) > 2 and not EXACT else 10


def t1_unit_check():
    cubic = np.array([1, -1, 0, -2])
    quartic = np.polymul([1, -1], cubic)
    roots = np.roots(cubic)
    lam = max(roots, key=lambda r: r.real).real
    rational_roots = [r for r in (1, -1, 2, -2) if np.polyval(cubic, r) == 0]
    print("T1 braid / pseudo-Anosov")
    print(f"  (x-1)(x^3-x^2-2) = {quartic.tolist()}  (want [1,-2,1,-2,2]): "
          f"{'PASS' if quartic.tolist() == [1, -2, 1, -2, 2] else 'FAIL'}")
    print(f"  largest root lambda = {lam:.6f}; rational roots of the cubic: {rational_roots} "
          f"(none means irreducible over Q)")
    print(f"  norm of lambda = product of roots = {np.prod(roots).real:+.6f}; constant term -2")
    unit = abs(round(np.prod(roots).real)) == 1
    print(f"  algebraic unit: {unit} -> {'SURVIVES' if unit else 'KILLED'} "
          f"(a pA stretch factor must be a unit)")
    return not unit


def t2_biquandle(nmax=6, ybe_nmax=4):
    print("T2 knot colourings (biquandle gate) on cyclic columns of length n")
    killed = True
    for n in range(1, nmax + 1):
        size = 1 << n
        mask = size - 1

        def T(a, b):
            rot = ((a >> 1) | ((a & 1) << (n - 1))) & mask
            return rot ^ (a | b)

        R1 = {(b, a): (a, T(a, b)) for a in range(size) for b in range(size)}
        R2 = {(a, b): (T(a, b), a) for a in range(size) for b in range(size)}
        bij1 = len(set(R1.values())) == size * size
        bij2 = len(set(R2.values())) == size * size
        assert len(set(R1.values())) == len(set(R2.values())) == 3 ** n, n
        killed &= not (bij1 or bij2)
        line = f"  n={n}: R1 bijective={bij1} (image {len(set(R1.values()))}/{size * size}), " \
               f"R2 bijective={bij2} (image {len(set(R2.values()))}/{size * size})"
        if n <= ybe_nmax:
            for name, R in (("R1", R1), ("R2", R2)):
                bad = 0
                for x, y, z in itertools.product(range(size), repeat=3):
                    a, b = R[(x, y)]; b, c = R[(b, z)]; a, b = R[(a, b)]
                    p, q = R[(y, z)]; x2, p = R[(x, p)]; p, q = R[(p, q)]
                    bad += (a, b, c) != (x2, p, q)
                line += f", {name} YBE violations={bad}/{size ** 3}"
        print(line)
    print(f"  -> {'KILLED' if killed else 'SURVIVES'} (no invertible braiding on column pairs)")
    return killed


def rule30_trace(X):
    """X (rows, N) uint8, X[:, i] = x_(i+1). Returns C (rows, N), C[:, t] = F^t(x)_1."""
    X = X.copy()
    rows, N = X.shape
    C = np.empty_like(X)
    for t in range(N):
        C[:, t] = X[:, 0]
        left = np.concatenate([np.zeros((rows, 1), np.uint8), X[:, :-1]], axis=1)
        right = np.concatenate([X[:, 1:], np.zeros((rows, 1), np.uint8)], axis=1)
        X = right ^ (X | left)
    return C


def rule90_trace(X):
    X = X.copy()
    rows, N = X.shape
    C = np.empty_like(X)
    for t in range(N):
        C[:, t] = X[:, 0]
        left = np.concatenate([np.zeros((rows, 1), np.uint8), X[:, :-1]], axis=1)
        right = np.concatenate([X[:, 1:], np.zeros((rows, 1), np.uint8)], axis=1)
        X = right ^ left
    return C


def odometer(X):
    """Binary adding machine, x_1 least significant; tree automorphism with sections {a, id}."""
    Y = X.copy()
    carry = np.ones(X.shape[0], np.uint8)
    for i in range(X.shape[1]):
        Y[:, i] = X[:, i] ^ carry
        carry = carry & X[:, i]
    return Y


def all_words(k):
    idx = np.arange(1 << k, dtype=np.int64)
    return ((idx[:, None] >> np.arange(k)) & 1).astype(np.uint8)


def is_automorphism(fn, N):
    W = all_words(N)
    out = fn(W)
    for k in range(1, N + 1):
        pre = out[:, :k]
        codes = pre @ (1 << np.arange(k))
        src = W[:, :k] @ (1 << np.arange(k))
        if len(set(zip(src.tolist(), codes.tolist()))) != (1 << k):
            return False
        if len(np.unique(codes)) != (1 << k):
            return False
    return True


def section_count(fn, n, Ld):
    U = all_words(n)
    Y = all_words(Ld)
    rows = np.concatenate([np.repeat(U, len(Y), axis=0), np.tile(Y, (len(U), 1))], axis=1)
    out = fn(rows)[:, n:n + Ld]
    packed = np.packbits(out.reshape(len(U), -1), axis=1)
    return len({bytes(r) for r in packed})


def t3_sections(nmax, Ld):
    print(f"T3 iterated monodromy / kneading: distinct sections g|_u at depth n, truncated to depth {Ld}")
    for name, fn in (("rule30", rule30_trace), ("rule90", rule90_trace), ("odometer", odometer)):
        auto = is_automorphism(fn, 12)
        print(f"  {name}: tree automorphism on words of length <= 12: {auto}")
    counts = {}
    for name, fn in (("odometer", odometer), ("rule90", rule90_trace), ("rule30", rule30_trace)):
        row = []
        for n in range(0, nmax + 1):
            row.append(section_count(fn, n, Ld))
        counts[name] = row
        print(f"  {name:8s} n=0..{nmax}: {row}   (2^n max: {[1 << n for n in range(nmax + 1)]})")
    gate = counts["odometer"][1:] == [2] * nmax
    print(f"  control gate (odometer reads 2 at every n >= 1): {'PASS' if gate else 'FAIL'}")
    r30 = counts["rule30"]
    saturated = all(r30[n] == 1 << n for n in range(nmax + 1))
    print(f"  rule30 saturates 2^n at every n <= {nmax}: {saturated}")
    killed = r30[-1] > 4 * r30[len(r30) // 2]
    print(f"  -> {'KILLED' if killed else 'SURVIVES'} (section count unbounded on the tested range)")
    return gate, killed


def rule30_rows(X, steps):
    X = X.copy()
    rows = X.shape[0]
    z = np.zeros((rows, 1), np.uint8)
    for _ in range(steps):
        left = np.concatenate([z, X[:, :-1]], axis=1)
        right = np.concatenate([X[:, 1:], z], axis=1)
        X = right ^ (X | left)
    return X


def exact_rule30_sections(nmax):
    """g|_u = g|_u' iff F^n(uy) = F^n(u'y) for all y (the trace map is a bijection), and only
    cells 1..2n of F^n depend on u, through y_1..y_2n. So the count is exact, not a bound."""
    out = []
    for n in range(0, nmax + 1):
        Y = all_words(2 * n) if n else np.zeros((1, 0), np.uint8)
        seen = set()
        for u in range(1 << n):
            ub = np.array([(u >> i) & 1 for i in range(n)], np.uint8)
            X = np.concatenate([np.tile(ub, (len(Y), 1)), Y, np.zeros((len(Y), n + 1), np.uint8)], axis=1)
            img = rule30_rows(X, n)[:, :2 * n]
            seen.add(np.packbits(img).tobytes())
        out.append(len(seen))
    return out


if __name__ == "__main__":
    if EXACT:
        nmax = int(sys.argv[2]) if len(sys.argv) > 2 else 9
        cnt = exact_rule30_sections(nmax)
        # independent route: trace-based sections truncated at depth 2n, exact by the criterion
        for n in range(0, min(nmax, 6) + 1):
            ref = section_count(rule30_trace, n, max(2 * n, 1))
            assert ref == cnt[n], (n, ref, cnt[n])
        print(f"cross-check vs trace-based count at depth 2n, n <= {min(nmax, 6)}: PASS")
        print(f"T3-exact rule30 distinct sections n=0..{nmax}: {cnt}")
        print("  ratios: " + " ".join(f"{cnt[i] / cnt[i - 1]:.4f}" for i in range(1, len(cnt))))
        sys.exit(0)
    print(f"knot_bridges.py NMAX={NMAX} L={L}\n")
    k1 = t1_unit_check()
    print()
    k2 = t2_biquandle()
    print()
    gate, k3 = t3_sections(NMAX, L)
    print()
    print(f"SUMMARY T1={'KILLED' if k1 else 'SURVIVES'} T2={'KILLED' if k2 else 'SURVIVES'} "
          f"T3={'KILLED' if k3 else 'SURVIVES'} control={'PASS' if gate else 'FAIL'}")
    sys.exit(0 if gate else 2)
