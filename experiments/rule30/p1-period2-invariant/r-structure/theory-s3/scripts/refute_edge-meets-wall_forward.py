"""Forward-simulation checks of attempt-edge-meets-wall.md, independent of the reconstruction code.

Ground truth: Rule 30 on i <= -1 with s(t,0) = 0, simulated forward from every seed of width
1..WMAX (leftmost cell is 1). Checks, each reported PASS/FAIL:
  A  reconstruction relation col_{-m-1}(t) = col_{-m}(t+1) XOR (col_{-m}(t) OR col_{-m+1}(t))
     reproduces the simulated diagram from the simulated column -1 alone (light cone), no (L1) needed
  B  wall lemma L1, unconditional half: 11 at (t,t+1) in column -m  <=>  s(t,-m)=1 and s(t,-m-1)=0
  C  wall lemma L1, dynamic half: if column -m has no 11 on [t0,T-1], the region i <= -m-1 evolves
     from its row at t0 exactly as an independent zero-wall system (checked on all seeds, all m, t0 = 0
     and t0 = last 11 + 1)
  D  near-wall identities and L2 on the k for which (L1) holds through k+3
  E  L4 edge form: for every J >= w_L column -J has 11 at (J-w_L, J-w_L+1); hence m - L_obs(m) - 1 <= w_L - 1
  F  step 5 for w_L <= 4 and the setting's measured fact: every seed of width <= WMAX loses (L1)

usage: uv run --no-project --with numpy python refute_edge-meets-wall_forward.py [WMAX] [T]
"""
import sys
import numpy as np

WMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 12
T = int(sys.argv[2]) if len(sys.argv) > 2 else 64


def simulate(seed, T):
    """seed[0] is cell -w_L, seed[-1] is cell -1. Returns hist[t, m] = s(t, -m), m = 0..w_L+T+1."""
    wL = len(seed)
    width = wL + T + 2
    hist = np.zeros((T + 1, width), dtype=np.uint8)
    hist[0, 1:wL + 1] = seed[::-1]
    for t in range(T):
        r = hist[t]
        left = np.concatenate((r[1:], [0]))      # s(t, -m-1) sits at index m+1
        right = np.concatenate(([0], r[:-1]))    # s(t, -m+1) sits at index m-1
        nxt = left ^ (r | right)
        nxt[0] = 0
        hist[t + 1] = nxt
    return hist


def reconstruct_from_c(c, mmax):
    """cols[m][t] for m = 0..mmax, each column shorter by one per depth."""
    cols = [np.zeros(len(c), dtype=np.uint8), np.array(c, dtype=np.uint8)]
    for m in range(1, mmax):
        cur, prev = cols[m], cols[m - 1]
        n = len(cur) - 1
        cols.append(cur[1:n + 1] ^ (cur[:n] | prev[:n]))
    return cols


def seeds(wmax):
    for w in range(1, wmax + 1):
        for v in range(1 << (w - 1)):
            s = np.zeros(w, dtype=np.uint8)
            s[0] = 1
            for j in range(w - 1):
                s[j + 1] = (v >> j) & 1
            yield s


def main():
    print(f"WMAX={WMAX} T={T}")
    okA = okB = okC = okD = okE = True
    lost = True
    max_survival = 0
    cntD = 0
    cntC = 0
    for seed in seeds(WMAX):
        wL = len(seed)
        h = simulate(seed, T)
        # A: reconstruction from column -1
        c = h[:, 1]
        mm = min(T, wL + T)
        cols = reconstruct_from_c(c, mm)
        for m in range(2, mm + 1):
            n = len(cols[m])
            if not np.array_equal(cols[m], h[:n, m]):
                okA = False
        # B: 11 <=> (1 above, 0 to the left)
        a = h[:-1, :-1]
        b = h[1:, :-1]
        left = h[:-1, 1:]
        if not np.array_equal((a == 1) & (b == 1), (a == 1) & (left == 0)):
            okB = False
        # C: dynamic half of L1
        for m in range(1, wL + 4):
            col = h[:, m]
            e = np.nonzero((col[:-1] == 1) & (col[1:] == 1))[0]
            t0 = 0 if len(e) == 0 else int(e[-1]) + 1
            if t0 >= T:
                continue
            row = h[t0, m + 1:]           # cells -m-1, -m-2, ... (deepest last)
            nz = np.nonzero(row)[0]
            if len(nz) == 0:
                sub = np.zeros((T - t0 + 1, 1), dtype=np.uint8)
                same = not h[t0:, m + 1:].any()
            else:
                sub_seed = row[:nz[-1] + 1][::-1]   # leftmost cell first
                sub = simulate(sub_seed, T - t0)
                depth = min(sub.shape[1] - 1, h.shape[1] - m - 1)
                same = np.array_equal(sub[:, 1:depth + 1], h[t0:, m + 1:m + 1 + depth])
            cntC += 1
            if not same:
                okC = False
        # D: identities where (L1) holds through k+3
        K = 0
        while 2 * K + 1 <= T and h[2 * K + 1, 1] == 1:
            K += 1
        max_survival = max(max_survival, K)
        if K * 2 + 1 > T:
            lost = False
        rho = 1 - h[0::2, 1]
        for k in range(0, K - 3):
            if 2 * k + 6 > T:
                break
            r0, r1, r2 = int(rho[k]), int(rho[k + 1]), int(rho[k + 2])
            checks = [
                (h[2 * k, 2], r0), (h[2 * k + 1, 2], r1),
                (h[2 * k, 3], 1 - r1), (h[2 * k + 1, 3], 1 - r1),
                (h[2 * k, 4], r0 & r1), (h[2 * k + 1, 4], r2),
                (h[2 * k + 1, 5], 1 - r1),
                (h[2 * k, 5], (1 - r1) * (1 - r2) + r1 * (r0 ^ r2)),
            ]
            if r0 & r1 == 0 and r1 & r2 == 0:
                checks.append((h[2 * k, 6], (1 - r1) * r2))
            for got, want in checks:
                cntD += 1
                if int(got) != int(want):
                    okD = False
        # E: edge 11 in every column -J, J >= w_L
        for J in range(wL, wL + T - 1):
            t = J - wL
            if h[t, J] != 1 or h[t + 1, J] != 1:
                okE = False
            col = h[:, J]
            e = np.nonzero((col[:-1] == 1) & (col[1:] == 1))[0]
            if len(e) and J - int(e[-1]) - 1 > wL - 1:
                okE = False
    print("A reconstruction relation == forward simulation:", "PASS" if okA else "FAIL")
    print("B 11 at (t,t+1) in column -m <=> s(t,-m)=1 and s(t,-m-1)=0:", "PASS" if okB else "FAIL")
    print(f"C no-11 column => region beyond it is an autonomous zero-wall system ({cntC} cases):", "PASS" if okC else "FAIL")
    print(f"D near-wall identities + L2 under (L1) ({cntD} cell checks):", "PASS" if okD else "FAIL")
    print("E every column -J, J>=w_L, carries the edge 11 at (J-w_L, J-w_L+1); m-L(m)-1 <= w_L-1:", "PASS" if okE else "FAIL")
    print(f"F every seed of width <= {WMAX} loses (L1) within T={T}: {'PASS' if lost else 'FAIL'}; max (L1) survival (odd steps) = {max_survival}")


if __name__ == "__main__":
    main()
