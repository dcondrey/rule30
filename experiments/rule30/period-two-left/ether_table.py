"""Ether table for a periodic demand: the wall-compatible row E = xhat(rho^omega) and its evolution.

E is the left row reconstructed by left permutivity from the demand s(2k,-1) = 1 - rho_(k mod p),
s(odd,-1) = 1 (zero wall), so E keeps (L1) forever and F^(2p) E = E.  The script computes E to depth
M, finds the least m0 and q such that every time slice s_E(t, .), t < 2p, is spatially periodic with
period q from cell m0 (else it stops), and prints the table read by ether_profile.c:
    first line: 2p q m0 ;  then 2p lines of m0 - 1 + q bits, line t = s_E(t, 1 .. m0 - 1 + q).
usage: ether_table.py RHO [M] > table.txt        e.g. ether_table.py 00001
"""
import sys


def xhat(rho, M):
    T = 2 * M + 4
    col1 = [1 if t % 2 else 1 - rho[(t // 2) % len(rho)] for t in range(T)]
    cols = [[0] * T, col1]
    for _ in range(1, M):
        a, b = cols[-2], cols[-1]
        cols.append([b[t + 1] ^ (b[t] | a[t]) for t in range(len(b) - 1)])
    return [cols[m][0] for m in range(1, M + 1)]


def step(x):
    return (x >> 1) ^ (x | (x << 1))


def main():
    rho = [int(c) for c in sys.argv[1]]
    M = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
    p = len(rho)
    E = xhat(rho, M)
    X = sum(c << i for i, c in enumerate(E))
    rows = []
    for t in range(2 * p + 1):
        rows.append([(X >> i) & 1 for i in range(M - 2 * p - 2)])
        X = step(X)
    n = len(rows[0])
    assert rows[0][: n - 1] == rows[2 * p][: n - 1], "not time periodic with period 2p"
    best = None
    for m0 in range(1, 40):
        for cand in range(1, n // 3):
            if all(rows[t][i] == rows[t][i + cand] for t in range(2 * p) for i in range(m0 - 1, n - cand - 2 * p)):
                best = (m0, cand)
                break
        if best:
            break
    assert best is not None, "no common spatial period from any cell below 40"
    m0, q = best
    print(2 * p, q, m0)
    for t in range(2 * p):
        print("".join(map(str, rows[t][:m0 - 1 + q])))


if __name__ == "__main__":
    main()
