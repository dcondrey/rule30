"""Right-front (completed-time) replays for the control family p XOR g(q,r).

With E_j(t) = x_(t-j)^t and zero negative depths the one-sided map is

    (R_g E)_j = E_j XOR g(E_(j-1), E_(j-2)),

which is triangular with unit diagonal for every g with g(0,0) = 0, so it is a bijection on every
finite prefix and R_g^(2^j) fixes depths <= j (column-blind).  Over the integers

    (R_g E)_j = E_j + g10 E_(j-1) + E_(j-2) - Q_j,   Q_j = 2 E_j g(E_(j-1),E_(j-2)) - c E_(j-1) E_(j-2),

and with s_n = sin(pi n/2), c_n = cos(pi n/2), P_[a,b](t) = sum s_(t-j) E_j, K_[a,b](t) = sum c_(t-j) Q_j,
the block law is  P_[a,b](t+1) - g10 P_[a,b](t) + K_[a,b](t) = flux at a minus flux at b+1.

Replays: (1) R^(-15) delta_0 for each rule, its eventual period and depth-quarter mean (the archive's
Rule 30 value is -1/12);  (2) coherent nilpotent ring words and the finite seeds a = R^k b^+ with
unbounded coherent prefixes (the archive's mass-eleven Rule 30 seed);  (3) the singleton eight-bit
prefix cycle and the compensated drift of the blocks [0,3] and [4,7] (the archive's -16 per 32 steps).
"""
import sys
from fractions import Fraction

RULES = {30: (1, 1), 150: (1, 0), 90: (0, 1), 210: (0, 0)}


def g_of(rule, q, r):
    g10, g11 = RULES[rule]
    return (q & r) * g11 + (q & (1 - r)) * g10 + ((1 - q) & r)


def R(rule, E):
    """one-sided step on a list E (index = depth), zero negative depths."""
    out = list(E)
    for j in range(len(E)):
        a = E[j - 1] if j >= 1 else 0
        b = E[j - 2] if j >= 2 else 0
        out[j] = E[j] ^ g_of(rule, a, b)
    return out


def R_inv(rule, E):
    out = [0] * len(E)
    for j in range(len(E)):
        a = out[j - 1] if j >= 1 else 0
        b = out[j - 2] if j >= 2 else 0
        out[j] = E[j] ^ g_of(rule, a, b)
    return out


def R_ring(rule, b):
    n = len(b)
    return [b[j] ^ g_of(rule, b[(j - 1) % n], b[(j - 2) % n]) for j in range(n)]


def eventual_period(seq, max_pre=64, max_per=64):
    for pre in range(max_pre):
        for per in range(1, max_per + 1):
            if all(seq[i] == seq[i + per] for i in range(pre, len(seq) - per)):
                return pre, per
    return None


def depth_quarter(E, lo, hi):
    """sum over lo <= j < hi of ([j=0 mod 4] - [j=2 mod 4]) E_j, weights by true depth."""
    return sum((1 if j % 4 == 0 else -1 if j % 4 == 2 else 0) * E[j] for j in range(lo, hi))


def backward_image(rule, k=15, L=256):
    E = [0] * L
    E[0] = 1
    for _ in range(k):
        E = R_inv(rule, E)
    pre, per = eventual_period(E)
    word = "".join(map(str, E[:pre])) + "(" + "".join(map(str, E[pre:pre + per])) + ")^inf"
    per4 = per if per % 4 == 0 else 4 * per
    mean = Fraction(depth_quarter(E, pre, pre + per4), per4) if per else None
    return E, pre, per, word, mean


def prefix_period_check(rule, rmax=9):
    ok = True
    for r in range(rmax + 1):
        E = [1] + [0] * r
        F = E
        for _ in range(1 << r):
            F = R(rule, F)
        ok &= F == E
    return ok


def coherent_ring_words(rule, n=12, steps=64):
    """ring words of length n with b_j=1 at j=0 mod 4, b_j=0 at j=2 mod 4 that reach zero under R_g."""
    found = []
    free = [j for j in range(n) if j % 2 == 1]
    for mask in range(1 << len(free)):
        b = [1 if j % 4 == 0 else 0 for j in range(n)]
        for i, j in enumerate(free):
            b[j] = (mask >> i) & 1
        w = b
        for s in range(1, steps + 1):
            w = R_ring(rule, w)
            if not any(w):
                found.append(("".join(map(str, b)), s))
                break
    return found


def seed_from_word(rule, b, k, L=None):
    n = len(b)
    L = L or (2 * k + 4 * n)
    bp = [b[j % n] for j in range(L)]
    a = bp
    for _ in range(k):
        a = R(rule, a)
    support = [j for j in range(L) if a[j]]
    return a, support


def coherent_prefix_returns(rule, a, b, k, rs):
    """At t_r = 2^r - k the prefix through depth r equals b; report the first differing depth and
    whether the physical odd sites of [t_r - r, t_r] are 1 at residue 1 and 0 at residue 3 mod 4."""
    n = len(b)
    out = []
    for r in rs:
        t = (1 << r) - k
        if t < 0:
            continue
        E = a
        for _ in range(t):
            E = R(rule, E)
        agree = all(E[j] == b[j % n] for j in range(r + 1))
        first_diff = next((j for j in range(len(E)) if E[j] != b[j % n]), None)
        phys = all(E[j] == (1 if (t - j) % 4 == 1 else 0) for j in range(r + 1) if (t - j) % 2 == 1)
        out.append((r, t, agree, first_diff, phys))
    return out


def block_drift(rule, depths=8, t0=8, horizon=4096):
    g10, g11 = RULES[rule]
    c = g11 - g10 - 1
    s = [0, 1, 0, -1]
    co = [1, 0, -1, 0]
    E = [1] + [0] * (depths - 1)
    hist = []
    for t in range(horizon):
        Q = [2 * E[j] * g_of(rule, E[j - 1] if j >= 1 else 0, E[j - 2] if j >= 2 else 0)
             - c * (E[j - 1] if j >= 1 else 0) * (E[j - 2] if j >= 2 else 0) for j in range(depths)]
        hist.append((tuple(E), tuple(Q)))
        E = R(rule, E)
    # joint period of (prefix, t mod 4) from t0
    def key(t):
        return (hist[t][0], t % 4)
    per = next(p for p in range(1, horizon - t0) if all(key(t) == key(t + p) for t in range(t0, horizon - p)))
    res = {"prefix_period_with_phase": per, "prefix_cycle_len": len({h[0] for h in hist[t0:]})}
    for (a, b) in ((0, 3), (4, 7), (0, 7)):
        def P(t):
            return sum(s[(t - j) % 4] * hist[t][0][j] for j in range(a, b + 1))
        def K(t):
            return sum(co[(t - j) % 4] * hist[t][1][j] for j in range(a, b + 1))
        drift = sum(P(t + 1) - g10 * P(t) + K(t) for t in range(t0, t0 + per))
        res[f"block[{a},{b}] charge per period"] = drift
    return res


def main():
    for rule in (30, 150, 90, 210):
        print(f"## rule {rule} (g10,g11)={RULES[rule]}")
        print(f"  R^(2^r) fixes prefix through r, r<=9: {prefix_period_check(rule)}")
        E, pre, per, word, mean = backward_image(rule)
        print(f"  R^(-15) delta_0 = {word}; depth-quarter mean of tail = {mean}")
        words = coherent_ring_words(rule, 12)
        print(f"  coherent nilpotent ring words (n=12): {len(words)} e.g. {words[:3]}")
        words4 = coherent_ring_words(rule, 4)
        print(f"  coherent nilpotent ring words (n=4): {words4}")
        cands = words4 or words
        if cands:
            bstr, sN = cands[0]
            b = [int(ch) for ch in bstr]
            k = sN
            while k % 4 != 3:  # t_r = 2^r - k must be 1 mod 4 so depth 0 mod 4 is physical residue 1
                k += 1
            a, supp = seed_from_word(rule, b, k)
            print(f"  seed a=R^{k} b^+ for b={bstr}: mass {len(supp)}, depth support {supp}")
            rets = coherent_prefix_returns(rule, a, b, k, range(5, 11))
            print(f"  prefix returns at 2^r-{k}: " + " ".join(
                f"r={r}:t={t}:{'ok' if ok else 'FAIL'}:diff@{d}:phys-coherent={ph}" for r, t, ok, d, ph in rets))
        print(f"  singleton block drift: {block_drift(rule)}")
        print()


if __name__ == "__main__":
    sys.exit(main())
