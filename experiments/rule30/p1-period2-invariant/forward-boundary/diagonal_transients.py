"""Transient law of the left-moving edge diagonals D_d(t) = s(t, -w_L - t + d).
PREREGISTRATION-DIAGONAL-TRANSIENTS.md.  (A) single-cell seed, two-sided; (B) pinned left
half-line from width-40 seeds.  For each diagonal: minimal eventual period P_d, transient
tau_d, crossing time t_d = d - w_L; report tau_d - t_d."""
import sys
import numpy as np


def evolve_two_sided(cells, T):
    """cells: dict position -> 1.  Returns rows (T+1, span) and the index of position 0."""
    lo, hi = min(cells), max(cells)
    off = T - lo + 1
    span = off + hi + T + 2
    row = np.zeros(span, dtype=np.uint8)
    for p in cells:
        row[p + off] = 1
    rows = np.zeros((T + 1, span), dtype=np.uint8)
    rows[0] = row
    for t in range(T):
        left = np.zeros(span, dtype=np.uint8); left[1:] = row[:-1]
        right = np.zeros(span, dtype=np.uint8); right[:-1] = row[1:]
        row = left ^ (row | right)
        rows[t + 1] = row
    return rows, off


def evolve_pinned_left(seed, T):
    """seed: string, leftmost cell at -len(seed), rightmost at -1; boundary s(t,0) = t mod 2.
    Returns rows (T+1, L) with column index j <-> position j - L, L = len(seed) + T + 2."""
    w = len(seed)
    L = w + T + 2
    row = np.zeros(L, dtype=np.uint8)
    row[L - w:] = np.array([int(c) for c in seed], dtype=np.uint8)
    rows = np.zeros((T + 1, L), dtype=np.uint8)
    rows[0] = row
    for t in range(T):
        ext = np.zeros(L + 2, dtype=np.uint8)
        ext[1:L + 1] = row
        ext[L + 1] = t % 2
        left = np.zeros(L + 1, dtype=np.uint8); left[1:] = ext[0:L]
        row = (left ^ (ext[0:L + 1] | ext[1:L + 2]))[1:]   # index i <-> position i - L, as at t = 0
        rows[t + 1] = row
    return rows, L


def diagonal(rows, col_of_pos0, w_L, d):
    """D_d(t) = s(t, -w_L - t + d) for t = 0..T."""
    T = rows.shape[0] - 1
    t = np.arange(T + 1)
    idx = col_of_pos0 - w_L - t + d
    ok = (idx >= 0) & (idx < rows.shape[1])
    out = np.zeros(T + 1, dtype=np.uint8)
    out[ok] = rows[t[ok], idx[ok]]
    return out


def period_and_transient(x, pmax):
    """Minimal period P on the second half of x and the least T with x[t] = x[t+P] for t >= T.
    Requires the tail to hold at least 8 periods; returns None otherwise."""
    n = len(x)
    tail = x[n // 2:]
    for P in range(1, pmax + 1):
        if 8 * P > len(tail):
            return None
        if np.array_equal(tail[:-P], tail[P:]):
            bad = np.nonzero(x[:-P] != x[P:])[0]
            tau = 0 if len(bad) == 0 else int(bad[-1]) + 1
            return P, tau
    return None


def survival(rows, L):
    """Even steps k from 0 keeping l_{2k+1} = s(2k+1,-1) = 1 (the pin on the left half-line)."""
    T = rows.shape[0] - 1
    M = 0
    for k in range(T // 2):
        if 2 * k + 1 > T or rows[2 * k + 1, L - 1] != 1:
            break
        M += 1
    return M


def analyse(rows, col0, w_L, d_max, pmax, label):
    T = rows.shape[0] - 1
    recs = []
    for d in range(d_max + 1):
        x = diagonal(rows, col0, w_L, d)
        pt = period_and_transient(x, pmax)
        if pt is None:
            recs.append((d, None, None))
            continue
        P, tau = pt
        recs.append((d, P, tau))
    return recs


def summarise_A(recs):
    firsts = {}
    for d, P, tau in recs:
        if P is not None and P not in firsts:
            firsts[P] = d
    print("first depth with period P:", dict(sorted(firsts.items())))
    ds = np.array([d for d, P, tau in recs if P is not None and d >= 50])
    taus = np.array([tau for d, P, tau in recs if P is not None and d >= 50])
    slope = float((ds * taus).sum() / (ds * ds).sum())
    above = int(np.sum(taus > ds)); total = len(ds)
    print(f"tau_d vs d on d >= 50 with a resolved period: slope (LSQ through origin) = {slope:.3f}; "
          f"tau_d > t_d = d on {above} of {total} depths; unresolved (tail < 8 periods) {sum(1 for r in recs if r[1] is None)} of {len(recs)}")
    for d in (3, 8, 29, 100, 200, 400, 800, 1200, 1600, 2000):
        r = recs[d] if d < len(recs) else None
        if r: print(f"  d={d:5d} P={r[1]} tau={r[2]}  tau-d={None if r[2] is None else r[2]-d}")
    # regular-region width at time t: largest d with tau_d <= t
    for t in (256, 512, 1024, 2048, 4096):
        width = max([d for d, P, tau in recs if tau is not None and tau <= t] + [0])
        print(f"  regular width at t={t}: {width} depths  (ratio {width / t:.3f})")


def main():
    T_A = int(sys.argv[1]) if len(sys.argv) > 1 else 8192
    D_A = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
    print(f"(A) single-cell seed, two-sided, T={T_A}, d <= {D_A}")
    rows, off = evolve_two_sided({0: 1}, T_A)
    recs = analyse(rows, off, 0, D_A, 512, "A")
    summarise_A(recs)
    firsts = {}
    for d, P, tau in recs:
        if P is not None and P not in firsts: firsts[P] = d
    gate = [firsts.get(P) for P in (2, 4, 8, 16)]
    print("GATE first depths for P=2,4,8,16:", gate, "expected [3, 8, 29, 400]:", "PASS" if gate == [3, 8, 29, 400] else "FAIL")
    del rows

    T_B = 4096; D_B = 1500
    print(f"\n(B) pinned left half-line, T={T_B}, d <= {D_B}")
    hc = {30: "110011010000011011011001000001", 31: "1110110000101011111110100010101",
          32: "11010001011100010110110010000001", 33: "101110101111110000010010101000001",
          34: "1110001101010000001000000101000001", 35: "11101101101100011101011101000100101",
          36: "101011111111010101011011011001000001", 37: "1101111001111100111110011110100010101",
          38: "10101110011111001111100111101000100101", 39: "110100010111110100111000110110010000001",
          40: "1010100001000001000010001110011001000001"}
    l1 = {30: "100001011001011001001101111010", 32: "11111001110100011101001110101010",
          34: "1101001000000010110111101001101010", 36: "100100010100011010111100001100100101",
          38: "10111011110110111110101110000101101010", 39: "100001010010001011011011110010100111010",
          40: "1101110100000110100000000000101001000001"}
    rng = np.random.default_rng(20260916)
    seeds = [("hc-argmax", w, s) for w, s in hc.items()] + [("L1-argmax", w, s) for w, s in l1.items()]
    for i in range(20):
        s = "1" + "".join(str(int(b)) for b in rng.integers(0, 2, size=39))
        seeds.append(("random", 40, s))
    print("kind      w   M(pin kept)  pinned range d in [w, w+2M]: n | median(tau-t_d) | frac tau<=t_d || all resolved d>=w: slope tau/d | frac tau<=t_d")
    groups = {}
    for kind, w, s in seeds:
        rows, L = evolve_pinned_left(s, T_B)
        M = survival(rows, L)
        recs = analyse(rows, L, w, D_B, 512, "B")
        pinned = [(d, P, tau) for d, P, tau in recs if P is not None and w <= d <= w + 2 * M]
        allr = [(d, P, tau) for d, P, tau in recs if P is not None and d >= w]
        exc = np.array([tau - (d - w) for d, P, tau in pinned]) if pinned else np.array([np.nan])
        frac = float(np.mean([tau <= d - w for d, P, tau in pinned])) if pinned else float("nan")
        ds = np.array([d for d, P, tau in allr]); taus = np.array([tau for d, P, tau in allr])
        slope = float((ds * taus).sum() / (ds * ds).sum()) if len(ds) else float("nan")
        frac_all = float(np.mean(taus <= ds - w)) if len(ds) else float("nan")
        print(f"{kind:9s} {w:3d}  {M:4d}          {len(pinned):4d} | {np.nanmedian(exc):8.1f} | {frac:5.3f} || {slope:6.3f} | {frac_all:5.3f}")
        groups.setdefault(kind, []).append((M, np.nanmedian(exc), frac, slope, frac_all))
    print("\ngroup medians (M, median excess on pinned range, frac tau<=t_d pinned, slope, frac tau<=t_d all):")
    for kind, v in groups.items():
        a = np.array(v, dtype=float)
        print(f"  {kind:9s} n={len(v):2d}: " + "  ".join(f"{np.nanmedian(a[:, j]):8.2f}" for j in range(5)))


if __name__ == "__main__":
    main()
