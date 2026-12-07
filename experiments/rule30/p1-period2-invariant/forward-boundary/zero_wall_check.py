"""Zero-wall lemma check.  Claim: for a finite left row W, the half-line i <= -1 driven by the
alternating boundary s(t,0) = t mod 2 and the same half-line with the permanent zero wall
s(t,0) = 0 have identical cells at every time t <= T+1 whenever the driven one has s(t,-1) = 1
at every odd t <= T (the (L1) condition).  Reason: the boundary enters only cell -1, through
s(t+1,-1) = s(t,-2) XOR (s(t,-1) OR s(t,0)); at even t the boundary is 0 and contributes
nothing; at odd t it is 1 but s(t,-1) = 1 already saturates the OR.  Consequently a (PT2)
counterexample's left half is a zero-wall trajectory, and under the zero wall the wall pair
obeys s(t+1,-1) = s(t,-2) XOR s(t,-1).  Also records the near-wall identities under (L1) and
hard-core rho (rho_k = 1 - s(2k,-1)): s(2k,-2) = rho_k, s(2k+1,-2) = rho_(k+1),
s(2k,-3) = s(2k+1,-3) = 1 - rho_(k+1), s(2k,-4) = rho_k rho_(k+1), s(2k+1,-4) = rho_(k+2).
Checked on every left row of width <= 14 for as long as (L1) holds."""
import numpy as np


def evolve(W, T, boundary):
    """rows[t][m] = s(t,-m), m = 0..L-1 (m = 0 is the wall cell), for the half-line with the given
    boundary function of t."""
    L = len(W) + T + 3
    row = np.zeros(L, np.uint8)
    row[1:len(W) + 1] = W
    out = []
    for t in range(T + 1):
        row[0] = boundary(t)
        out.append(row.copy())
        new = np.zeros(L, np.uint8)
        new[1:-1] = row[2:] ^ (row[1:-1] | row[:-2])
        row = new
    return np.array(out)


def main():
    T = 40
    pairs_checked = ids_checked = 0
    for w in range(1, 15):
        for s in range(1 << (w - 1), 1 << w):
            W = np.array([(s >> j) & 1 for j in range(w)], np.uint8)  # W[m-1] = s(0,-m), leftmost 1 at -w
            A = evolve(W, T, lambda t: t & 1)
            Z = evolve(W, T, lambda t: 0)
            # (L1) survival horizon of the driven system
            k_ok = 0
            while 2 * k_ok + 1 <= T and A[2 * k_ok + 1, 1] == 1:
                k_ok += 1
            horizon = 2 * k_ok  # (L1) holds at odd t <= 2*k_ok - 1; cells agree through t <= 2*k_ok
            assert (A[:horizon + 1, 1:] == Z[:horizon + 1, 1:]).all(), (w, s)
            pairs_checked += 1
            rho = 1 - A[0::2, 1]
            for k in range(k_ok - 2):
                a = A
                assert a[2 * k, 2] == rho[k] and a[2 * k + 1, 2] == rho[k + 1]
                assert a[2 * k, 3] == 1 - rho[k + 1] and a[2 * k + 1, 3] == 1 - rho[k + 1]
                assert a[2 * k, 4] == rho[k] * rho[k + 1]
                if rho[k] * rho[k + 1] == 0 and rho[k + 1] * rho[k + 2] == 0:
                    assert a[2 * k + 1, 4] == rho[k + 2]
                    assert a[2 * k, 5] == (1 - rho[k + 1]) * (1 - rho[k + 2])
                    assert a[2 * k, 6] == (1 - rho[k + 1]) * rho[k + 2]
                ids_checked += 1
    print(f"zero-wall equivalence: {pairs_checked} left rows (all widths <= 14), driven and zero-wall half-lines "
          f"identical through the (L1) horizon: PASS")
    print(f"near-wall identities (columns -2..-6 in terms of rho): {ids_checked} (k, W) instances: PASS")


if __name__ == "__main__":
    main()
