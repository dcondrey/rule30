"""Potential/current identity for the control family p XOR g(q,r), and its singleton orbits.

For g with g(0,0)=0, g(0,1)=1 (Rules 210, 90, 150, 30 for (g10,g11) = (0,0),(0,1),(1,0),(1,1)),
write c = g11 - g10 - g01 and, over the integers,

    (Fx)_i = x_(i-1) + g10 x_i + x_(i+1) - q_(i-1),
    q_j    = 2 x_j g(x_(j+1), x_(j+2)) - c x_(j+1) x_(j+2).

Any one-sided weight v (v_j = 0 for j <= 0) with  v_(j+1) + (g10-1) v_j + v_(j-1) = [j=0]  gives

    x_0 = P_v(Fx) - P_v(x) + K_v(x),   P_v = sum_j v_j x_j,   K_v = sum_(j>=0) v_(j+1) q_j.

g10 = 1 (Rules 30, 150): v = quarter wave 0,1,0,-1,...  (the archive's identity, K = sum cos(pi j/2) q_j).
g10 = 0 (Rules 90, 210): v = sixth wave 0,1,1,0,-1,-1,...; with the quarter-wave weight instead one gets
                          x_0 = P(Fx) + K(x)  (no -P(x) term; nothing telescopes).

The script checks both identities exactly on random finite rows for all four rules, then evolves each
singleton and reports P_t, K_t, the telescoped sum and the growth of max|P_t|/t.
"""
import argparse
import random
import sys

import numpy as np

RULES = {30: (1, 1), 150: (1, 0), 90: (0, 1), 210: (0, 0)}  # rule -> (g10, g11)


def g_of(rule, q, r):
    g10, g11 = RULES[rule]
    return (q & r) * g11 + (q & (1 - r)) * g10 + ((1 - q) & r)


def step(rule, x):
    """x: int8/int64 numpy row with zero padding of >=1 on the left and >=2 on the right."""
    p = np.roll(x, 1)
    q = x
    r = np.roll(x, -1)
    return p ^ g_of(rule, q, r)


def charges(rule, x):
    """q_j for every j (array aligned with x), q_j = 2 x_j g(x_(j+1),x_(j+2)) - c x_(j+1) x_(j+2)."""
    g10, g11 = RULES[rule]
    c = g11 - g10 - 1
    x1 = np.roll(x, -1)
    x2 = np.roll(x, -2)
    return 2 * x * g_of(rule, x1, x2) - c * x1 * x2


def weights(kind, n):
    if kind == "quarter":
        base = [0, 1, 0, -1]
        w = np.array([base[j % 4] for j in range(n)], dtype=np.int64)
    else:
        base = [0, 1, 1, 0, -1, -1]
        w = np.array([base[j % 6] for j in range(n)], dtype=np.int64)
    return w


def potential(w, x, origin):
    """sum_(j>=1) w_j x_(origin+j)."""
    n = len(x) - origin
    return int(np.dot(w[:n], x[origin:origin + n]))


def current(w, q, origin):
    """sum_(j>=0) w_(j+1) q_(origin+j)."""
    n = len(q) - origin
    return int(np.dot(w[1:n + 1], q[origin:origin + n]))


def check_identities(trials, seed=1):
    rng = random.Random(seed)
    L = 64
    wq = weights("quarter", 2 * L)
    w6 = weights("sixth", 2 * L)
    report = {}
    for rule, (g10, g11) in RULES.items():
        ok_q = ok_6 = ok_q_noP = 0
        for _ in range(trials):
            x = np.zeros(L, dtype=np.int64)
            for i in range(8, L - 8):
                x[i] = rng.random() < rng.choice((0.2, 0.5, 0.8))
            origin = rng.randint(8, L - 12)
            fx = step(rule, x)
            q = charges(rule, x)
            # g10 = 1 form (archive form) and the g10 = 0 form, both with quarter-wave weight
            lhs = int(x[origin])
            rhs_q = potential(wq, fx, origin) - g10 * potential(wq, x, origin) + current(wq, q, origin)
            ok_q += lhs == rhs_q
            rhs_6 = potential(w6, fx, origin) - (1 if g10 == 0 else 0) * potential(w6, x, origin) \
                + (current(w6, q, origin) if g10 == 0 else 0)
            # for g10 = 1 the sixth-wave is not an extraction weight; only test it for g10 = 0
            ok_6 += (rhs_6 == lhs) if g10 == 0 else True
            # the archive identity verbatim (with -P(x)) on the g10 = 0 rules must FAIL somewhere
            rhs_verbatim = potential(wq, fx, origin) - potential(wq, x, origin) + current(wq, q, origin)
            ok_q_noP += lhs == rhs_verbatim
        report[rule] = {"g10": g10, "g11": g11,
                        "own_quarter_form_ok": ok_q == trials,
                        "sixth_wave_difference_form_ok": ok_6 == trials,
                        "archive_form_with_minus_P_holds_on": f"{ok_q_noP}/{trials}"}
    return report


def singleton(rule, T, sixth=False):
    n = 2 * T + 8
    x = np.zeros(n, dtype=np.int64)
    origin = T + 3
    x[origin] = 1
    wq = weights("quarter", T + 8)
    w6 = weights("sixth", T + 8)
    P = np.zeros(T + 1, dtype=np.int64)
    K = np.zeros(T + 1, dtype=np.int64)
    P6 = np.zeros(T + 1, dtype=np.int64)
    K6 = np.zeros(T + 1, dtype=np.int64)
    A = np.zeros(T + 2, dtype=np.int64)
    ones = np.zeros(T + 1, dtype=np.int64)
    for t in range(T + 1):
        P[t] = potential(wq, x, origin)
        q = charges(rule, x)
        K[t] = current(wq, q, origin)
        if sixth:
            P6[t] = potential(w6, x, origin)
            K6[t] = current(w6, q, origin)
        A[t + 1] = A[t] + x[origin]
        ones[t] = int(x.sum())
        if t < T:
            x = step(rule, x)
    return P, K, P6, K6, A, ones


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--T", type=int, default=1 << 14)
    ap.add_argument("--trials", type=int, default=400)
    args = ap.parse_args()
    print("# identity checks on random finite rows")
    for rule, rep in check_identities(args.trials).items():
        print(f"rule {rule}: {rep}")
    print()
    T = args.T
    for rule in (30, 150, 90, 210):
        g10, g11 = RULES[rule]
        P, K, P6, K6, A, ones = singleton(rule, T, sixth=(g10 == 0))
        t = np.arange(T + 1)
        print(f"## rule {rule} singleton, T={T}, g10={g10}, g11={g11}, density A(T)/T={A[T]/T:.4f}")
        # telescoped identity checks
        if g10 == 1:
            lhs = A[1:T + 1] - 0.5 * np.arange(1, T + 1)
            rhs = P[1:T + 1] + np.cumsum(K[:T] - 0.5)
            print(f"  A(T)-T/2 = P_T + sum_(t<T)(K_t-1/2): exact at every T<= {T}: {bool(np.all(np.abs(lhs-rhs)<1e-9))}")
        else:
            lhs = A[1:T + 1]
            rhs = np.cumsum(P[1:T + 1] + K[:T])
            print(f"  A(T) = sum_(t<T)(P_(t+1)+K_t): exact at every T<= {T}: {bool(np.all(lhs==rhs))}")
            print(f"  x_0^t = P_(t+1)+K_t, so K_t = -P_(t+1) for t>=1: {bool(np.all(K[1:T]==-P[2:T+1]))}")
            lhs6 = A[1:T + 1]
            rhs6 = P6[1:T + 1] + np.cumsum(K6[:T])
            print(f"  sixth-wave: A(T) = P6_T + sum_(t<T) K6_t exact: {bool(np.all(lhs6==rhs6))}; "
                  f"max|P6_t| = {int(np.abs(P6).max())}, P6_T={int(P6[T])}, sum K6 = {int(K6[:T].sum())}")
        print(f"  P_T={int(P[T])}, max|P_t|={int(np.abs(P).max())} at t={int(np.abs(P).argmax())}, "
              f"sum_(t<T)K_t={int(K[:T].sum())}, sum_(t<T)(K_t-1/2)={K[:T].sum()-T/2:.1f}")
        # growth of max |P_t| / t over dyadic windows
        parts = []
        k = 4
        while (1 << k) <= T:
            lo, hi = 1 << (k - 1), 1 << k
            seg = np.abs(P[lo:hi + 1]) / t[lo:hi + 1]
            parts.append(f"[{lo},{hi}]:{seg.max():.4f}")
            k += 1
        print("  max|P_t|/t on dyadic windows: " + " ".join(parts))
        # potential at powers of two and 2^k-1
        pts = []
        k = 2
        while (1 << k) <= T:
            pts.append(f"P_{(1<<k)-1}={int(P[(1<<k)-1])},P_{1<<k}={int(P[1<<k])}")
            k += 1
        print("  " + " ".join(pts))
        if rule in (90, 210):
            print(f"  ones in row t = 2^(s2(t)) check: {bool(np.all(ones == 2**np.array([bin(i).count('1') for i in range(T+1)])))}")
        print()


if __name__ == "__main__":
    sys.exit(main())
