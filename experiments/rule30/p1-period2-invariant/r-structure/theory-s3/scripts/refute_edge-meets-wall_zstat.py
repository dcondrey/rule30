"""Independent census for L5 and the (Z) statistic of attempt-edge-meets-wall.md.

Reconstruction as a 2D cell array s[t, m] = s(t, -m) from the wall column c_(2k) = 1 - rho_k,
c_(2k+1) = 1, via s[t, m+1] = s[t+1, m] XOR (s[t, m] OR s[t, m-1]) (the relation validated
against forward simulation in refute_edge-meets-wall_forward.py).

Part 1  L5 windows: for every hard-core word of length 14 and every k with both pairs inside the
        light cone, the set of windows rho_k..rho_{k+4} giving a 11 at (2k,2k+1) in column -8 and
        rho_{k+1}..rho_{k+4} giving one at (2k+1,2k+2), collected per k (translation invariance),
        then the direct test rho = 0101 0^16 (0101 at index 0 only).
Part 2  Column -12 on the gap>=3 class (words of length 18) and column -16 on 000001000.
Part 3  (Z) statistic max_m (m - L(m) - 1) and the no-11 columns for fresh random hard-core,
        HC5 and unrestricted demands, for structured non-periodic demands (Fibonacci word,
        Thue-Morse derived, period-5 with one defect), and for every periodic hard-core demand of
        period <= PMAX.

usage: uv run --no-project --with numpy python refute_edge-meets-wall_zstat.py [M] [PMAX]
"""
import sys
import numpy as np

M = int(sys.argv[1]) if len(sys.argv) > 1 else 600
PMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 14
rng = np.random.default_rng(90917)


def recon(rho, mmax):
    """s[t, m] for t < 2n - m + 1 (light cone), m = 0..mmax; cells outside the cone are set to 2."""
    n = len(rho)
    T = 2 * n
    s = np.full((T, mmax + 1), 2, dtype=np.uint8)
    s[:, 0] = 0
    s[0::2, 1] = 1 - rho
    s[1::2, 1] = 1
    for m in range(1, mmax):
        Tm = T - m
        s[:Tm, m + 1] = s[1:Tm + 1, m] ^ (s[:Tm, m] | s[:Tm, m - 1])
    return s


def elevens(s, m):
    col = s[:, m]
    valid = np.nonzero(col != 2)[0]
    n = len(valid)
    col = col[:n]
    return np.nonzero((col[:-1] == 1) & (col[1:] == 1))[0]


def zstat(rho, mmax):
    s = recon(rho, mmax)
    best, bestm, no11 = 0, None, []
    for m in range(1, mmax + 1):
        e = elevens(s, m)
        if len(e) == 0:
            no11.append(m)
            L = -1
        else:
            L = int(e[-1])
        if m - L - 1 > best:
            best, bestm = m - L - 1, m
    return best, bestm, no11


def words(n):
    v = np.arange(1 << n)
    return ((v[:, None] >> np.arange(n)[None, :]) & 1).astype(np.uint8)


def has(bits, pat):
    L = len(pat)
    hit = np.zeros(bits.shape[0], dtype=bool)
    for i in range(bits.shape[1] - L + 1):
        m = np.ones(bits.shape[0], dtype=bool)
        for j, b in enumerate(pat):
            m &= bits[:, i + j] == b
        hit |= m
    return hit


def part1():
    n = 14
    W = words(n)
    W = W[~has(W, [1, 1])]
    print(f"Part 1: hard-core words of length {n}: {len(W)}")
    even, odd = {}, {}
    for w in W:
        s = recon(w, 8)
        col = s[:, 8]
        for k in range(0, 5):
            t = 2 * k
            if col[t + 2] == 2:
                break
            if col[t] == 1 and col[t + 1] == 1:
                even.setdefault(k, set()).add("".join(map(str, w[k:k + 5])))
            if col[t + 1] == 1 and col[t + 2] == 1:
                odd.setdefault(k, set()).add("".join(map(str, w[k + 1:k + 5])))
    for k in range(0, 5):
        print(f"  k={k}: 11 at (2k,2k+1) <- rho[k..k+4] in {sorted(even.get(k, []))}; 11 at (2k+1,2k+2) <- rho[k+1..k+4] in {sorted(odd.get(k, []))}")
    rho = np.array([0, 1, 0, 1] + [0] * 16, dtype=np.uint8)
    s = recon(rho, 8)
    e = elevens(s, 8)
    print(f"  rho = 0101 0^16 (0101 at index 0 only, no 0101 from index 1): column -8 11s at t = {e.tolist()}")
    print("  => 'zero wall iff rho avoids 0101 from index 1' is off by one; the correct index is 0" if len(e) else "  => attempt's index-1 statement holds")


def part2():
    n = 18
    W = words(n)
    hc = ~has(W, [1, 1])
    gap3 = hc & ~has(W, [1, 0, 1]) & ~has(W, [1, 0, 0, 1])
    G = W[gap3]
    bad12 = 0
    bad16 = 0
    for w in G:
        s = recon(w, 16)
        if len(elevens(s, 12)):
            bad12 += 1
        if len(elevens(s, 16)):
            bad16 += 1
    print(f"Part 2: gap>=3 words of length {n}: {len(G)}; words with a 11 in column -12: {bad12}; in column -16: {bad16}")
    rho = np.array([0, 0, 0, 0, 0, 1, 0, 0, 0] + [0] * 11, dtype=np.uint8)
    s = recon(rho, 16)
    print(f"  rho = 000001000 0^11: column -16 11s at t = {elevens(s, 16).tolist()}")
    for k in range(1, 4):
        rho = np.array([0] * k + [0, 0, 0, 0, 0, 1, 0, 0, 0] + [0] * 11, dtype=np.uint8)
        s = recon(rho, 16)
        print(f"  shifted by {k}: column -16 11s at t = {elevens(s, 16).tolist()}")


def random_hc(n, no5=False):
    out = np.zeros(n, dtype=np.uint8)
    run0 = 0
    for i in range(n):
        if i > 0 and out[i - 1] == 1:
            out[i] = 0
        elif no5 and run0 == 4:
            out[i] = 1
        else:
            out[i] = rng.integers(0, 2)
        run0 = run0 + 1 if out[i] == 0 else 0
    return out


def fibonacci_word(n):
    a, b = "0", "01"
    while len(b) < n:
        a, b = b, b + a
    return np.array([int(ch) for ch in b[:n]], dtype=np.uint8)


def thue_morse_hc(n):
    """1 exactly where the Thue-Morse word has 1 preceded by 0 (isolated 1s, hard-core)."""
    tm = np.array([bin(i).count("1") & 1 for i in range(n + 1)], dtype=np.uint8)
    out = np.zeros(n, dtype=np.uint8)
    for i in range(1, n):
        if tm[i] == 1 and tm[i - 1] == 0:
            out[i] = 1
    return out


def part3():
    N = 3 * M
    print(f"Part 3: M={M}, rho length {N}")
    rows = []
    for name, gen in [("random hard-core", lambda: random_hc(N)),
                      ("random HC5", lambda: random_hc(N, True)),
                      ("random unrestricted", lambda: rng.integers(0, 2, N).astype(np.uint8))]:
        for i in range(4):
            best, bestm, no11 = zstat(gen(), M)
            rows.append((f"{name} #{i}", best, bestm, no11))
    fib = fibonacci_word(N)
    assert not has(fib[None, :], [1, 1]).any() and not has(fib[None, :], [0, 0, 0]).any()
    rows.append(("Fibonacci word (HC5, Sturmian)", *zstat(fib, M)))
    tm = thue_morse_hc(N)
    rows.append(("Thue-Morse rising edges (hard-core)", *zstat(tm, M)))
    p5 = np.tile(np.array([0, 0, 0, 0, 1], dtype=np.uint8), N // 5 + 1)[:N]
    d = p5.copy()
    d[52] = 1  # one defect at index 52 (neighbours 51, 53 are 0), eventually periodic
    rows.append(("period 5 with one defect at 52", *zstat(d, M)))
    for name, best, bestm, no11 in rows:
        print(f"  {name}: max_m (m-L(m)-1) = {best} at m={bestm}; no-11 columns = {no11[:10]}{' ...' if len(no11) > 10 else ''} (count {len(no11)})")
    print(f"  periodic hard-core demands, primitive period p <= {PMAX} (Lyndon representatives), M={M}:")
    fails = []
    total = 0
    for p in range(1, PMAX + 1):
        for v in range(1 << p):
            w = [(v >> j) & 1 for j in range(p)]
            rots = [tuple(w[i:] + w[:i]) for i in range(p)]
            if tuple(w) != min(rots) or len(set(rots)) != p:
                continue
            ww = w + w
            if any(ww[i] == 1 and ww[i + 1] == 1 for i in range(p)):
                continue
            total += 1
            rho = np.array(ww * (N // (2 * p) + 1), dtype=np.uint8)[:N]
            best, bestm, no11 = zstat(rho, M)
            if len(no11) < 3 or best < M // 2:
                fails.append(("".join(map(str, w)), best, len(no11)))
    print(f"    {total} periodic hard-core demands tested; those with fewer than 3 no-11 columns to depth {M} or max stat < {M // 2}: {fails if fails else 'none'}")


if __name__ == "__main__":
    part1()
    part2()
    part3()
