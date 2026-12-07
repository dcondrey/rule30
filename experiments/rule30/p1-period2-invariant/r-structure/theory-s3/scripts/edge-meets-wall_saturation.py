"""Which columns of the zero-wall half-line are themselves zero walls under (L1)?

Zero-wall system: Rule 30 on i <= -1 with s(t,0) = 0. Under (L1) the wall column is
c_t = s(t,-1) with c_(2k+1) = 1, c_(2k) = 1 - rho_k, and every column is reconstructed
leftward: s(t,-2) = c_(t+1) XOR c_t, s(t,-m-1) = s(t+1,-m) XOR (s(t,-m) OR s(t,-m+1)).

Lemma (checked here as a gate): column -m is a zero wall for the half-line i <= -m-1
(that half-line evolves exactly as if s(t,-m) were 0) iff column -m has no two
consecutive 1s in time.

For each column m and each demand class (all rho, hard-core rho, hard-core with no 00000)
this script counts the rho words and times at which column -m carries a 11, over every
rho word of length N, and prints the columns with no violation at all.

usage: uv run --no-project --with numpy python edge-meets-wall_saturation.py [N] [MMAX]
"""
import sys
import numpy as np

N = int(sys.argv[1]) if len(sys.argv) > 1 else 22
MMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 20


def words(n):
    v = np.arange(1 << n, dtype=np.int64)
    bits = (v[:, None] >> np.arange(n)[None, :]) & 1
    return bits.astype(np.uint8)


def has_factor(bits, pat):
    L = len(pat)
    n = bits.shape[1]
    hit = np.zeros(bits.shape[0], dtype=bool)
    for i in range(n - L + 1):
        m = np.ones(bits.shape[0], dtype=bool)
        for j, b in enumerate(pat):
            m &= bits[:, i + j] == b
        hit |= m
    return hit


def reconstruct(rho, mmax):
    """rho: (W, N). Returns cols[m][t] arrays: cols[m] has shape (W, T_m), m = 0..mmax."""
    W, n = rho.shape
    T = 2 * n
    c = np.ones((W, T), dtype=np.uint8)
    c[:, 0::2] = 1 - rho
    cols = {0: np.zeros((W, T), dtype=np.uint8), 1: c}
    for m in range(1, mmax):
        a = cols[m]
        b = cols[m - 1]
        Tm = a.shape[1] - 1
        nxt = a[:, 1:Tm + 1] ^ (a[:, :Tm] | b[:, :Tm])
        cols[m + 1] = nxt
    return cols


def gate_identities(rho, cols):
    k = np.arange(rho.shape[1] - 3)
    ok = True
    ok &= np.array_equal(cols[2][:, 2 * k], rho[:, k])
    ok &= np.array_equal(cols[2][:, 2 * k + 1], rho[:, k + 1])
    ok &= np.array_equal(cols[3][:, 2 * k], 1 - rho[:, k + 1])
    ok &= np.array_equal(cols[3][:, 2 * k + 1], 1 - rho[:, k + 1])
    ok &= np.array_equal(cols[4][:, 2 * k], rho[:, k] & rho[:, k + 1])
    ok &= np.array_equal(cols[4][:, 2 * k + 1], rho[:, k + 2])
    ok &= np.array_equal(cols[5][:, 2 * k + 1], 1 - rho[:, k + 1])
    return ok


def gate_wall_lemma(rho, cols, mmax):
    """column -m has 11 at (t,t+1) iff s(t,-m)=1 and s(t,-m-1)=0 (saturation fails)."""
    for m in range(1, mmax):
        a, b = cols[m], cols[m + 1]
        T = b.shape[1]
        eleven = (a[:, :T] == 1) & (a[:, 1:T + 1] == 1)
        unsat = (a[:, :T] == 1) & (b[:, :T] == 0)
        if not np.array_equal(eleven, unsat):
            return False
    return True


def main():
    rho_all = words(N)
    hc = ~has_factor(rho_all, [1, 1])
    hc5 = hc & ~has_factor(rho_all, [0, 0, 0, 0, 0])
    gap2 = hc & ~has_factor(rho_all, [1, 0, 1])
    gap3 = gap2 & ~has_factor(rho_all, [1, 0, 0, 1])
    gap4 = gap3 & ~has_factor(rho_all, [1, 0, 0, 0, 1])
    classes = [("all rho", np.ones(len(rho_all), dtype=bool)), ("hard-core", hc), ("hard-core no 00000", hc5),
               ("gap>=2 (no 11, no 101)", gap2), ("gap>=3 (also no 1001)", gap3), ("gap>=4 (also no 10001)", gap4)]
    print(f"N={N} rho words: all={len(rho_all)} hc={hc.sum()} hc5={hc5.sum()} MMAX={MMAX}")
    cols = reconstruct(rho_all, MMAX + 1)
    print("gate identities (cols -2..-5 vs rho):", "PASS" if gate_identities(rho_all, cols) else "FAIL")
    print("gate wall lemma (11 in column -m <=> saturation of -m fails):", "PASS" if gate_wall_lemma(rho_all, cols, MMAX) else "FAIL")
    for name, mask in classes:
        print(f"\n== class: {name} ({mask.sum()} words) ==")
        clean = []
        for m in range(1, MMAX + 1):
            a = cols[m][mask]
            T = a.shape[1] - 1
            eleven = (a[:, :T] == 1) & (a[:, 1:] == 1)
            nviol = int(eleven.sum())
            nwords = int(eleven.any(axis=1).sum())
            if nviol == 0:
                clean.append(m)
                print(f"column -{m:2d}: no 11 in time over {T + 1} steps for every word  <-- zero wall")
            else:
                w, t = np.nonzero(eleven)
                i = np.argmin(t)
                t0 = t[i]
                lo, hi = (t0 + 1) // 2, (t0 + m) // 2
                win = "".join(str(x) for x in rho_all[mask][w[i], lo:hi + 1])
                print(f"column -{m:2d}: 11 at {nviol} (word,t) pairs, {nwords} words; earliest t={t0}, rho[{lo}..{hi}]={win}")
        print(f"zero-wall columns in class '{name}':", clean)


if __name__ == "__main__":
    main()
