"""Exhaustive check of the halving lemma of RESULTS-FORWARD-HALVING-LEMMA.md.

Left half-line i <= -1, Rule 30, boundary s(t,0) = t mod 2.  Seed x_m = s(0,-m).
C_k = s(2k,-2) XOR s(2k,-1).  Claims checked, for k = 0..K_MAX:
  (LC)  C_k depends only on x_1..x_(2k+2): padding beyond -(2k+2) with random bits never changes it.
  (H)   for every x_1..x_(2k+1), exactly one value of x_(2k+2) gives C_k = 1.
  (B)   the level-(2k+2) survivors (C_0 = ... = C_k = 1) number 2^(k+1) and map bijectively
        onto the rho prefixes (rho_0..rho_k), rho_j = 1 - s(2j,-1).
Exit 0 iff every check passes."""
import sys
import numpy as np

K_MAX = int(sys.argv[1]) if len(sys.argv) > 1 else 9
rng = np.random.default_rng(20260916)


def simulate(rows, t_from, t_to):
    """rows[:, m-1] = x_m for m = 1..L (column -L at index 0, column -1 last); zeros beyond -L."""
    row = rows[:, ::-1].copy()
    for t in range(t_from, t_to):
        N, L = row.shape
        ext = np.zeros((N, L + 2), dtype=np.uint8)
        ext[:, 1:L + 1] = row
        ext[:, L + 1] = t % 2
        left = np.zeros((N, L + 1), dtype=np.uint8)
        left[:, 1:] = ext[:, 0:L]
        row = left ^ (ext[:, 0:L + 1] | ext[:, 1:L + 2])
    return row[:, ::-1]


def column_minus_one(rows, t_max):
    """l_t = s(t,-1) for t = 0..t_max as an (N, t_max+1) array."""
    out = np.zeros((rows.shape[0], t_max + 1), dtype=np.uint8)
    row = rows[:, ::-1].copy()
    for t in range(t_max + 1):
        out[:, t] = row[:, -1]
        N, L = row.shape
        ext = np.zeros((N, L + 2), dtype=np.uint8)
        ext[:, 1:L + 1] = row
        ext[:, L + 1] = t % 2
        left = np.zeros((N, L + 1), dtype=np.uint8)
        left[:, 1:] = ext[:, 0:L]
        row = left ^ (ext[:, 0:L + 1] | ext[:, 1:L + 2])
    return out


def all_seeds(length):
    n = 1 << length
    idx = np.arange(n, dtype=np.uint32)
    return ((idx[:, None] >> np.arange(length, dtype=np.uint32)[None, :]) & 1).astype(np.uint8)


ok = True
level = None
for k in range(K_MAX + 1):
    m = 2 * k + 2
    seeds = all_seeds(m)                                  # x_1..x_m, all 2^m
    rows = simulate(seeds, 0, 2 * k)
    C = rows[:, 1] ^ rows[:, 0]                           # s(2k,-2) XOR s(2k,-1)
    # (LC): random padding beyond -(2k+2) on a random subsample
    sub = rng.choice(len(seeds), size=min(2048, len(seeds)), replace=False)
    padded = np.concatenate([seeds[sub], rng.integers(0, 2, size=(len(sub), 6), dtype=np.uint8)], axis=1)
    rows_p = simulate(padded, 0, 2 * k)
    lc = np.array_equal(rows_p[:, 1] ^ rows_p[:, 0], C[sub])
    # (H): C_k as a function of (x_1..x_(2k+1), x_(2k+2)): exactly one x_(2k+2) per prefix gives 1
    prefix = seeds[:, :m - 1]
    key = prefix.dot(1 << np.arange(m - 1, dtype=np.int64))
    order = np.argsort(key, kind="stable")
    key_s, C_s, last_s = key[order], C[order], seeds[order, m - 1]
    assert np.all(key_s[0::2] == key_s[1::2])
    hits = C_s[0::2].astype(int) + C_s[1::2].astype(int)
    h = bool(np.all(hits == 1))
    # (B): level survivors and the rho bijection
    if level is None:
        level_mask = C == 1
    else:
        # survivors of C_0..C_(k-1) are the level-(2k) words extended by any two bits
        prev_key = seeds[:, :m - 2].dot(1 << np.arange(m - 2, dtype=np.int64))
        prev_ok = np.zeros(1 << (m - 2), dtype=bool)
        prev_ok[level] = True
        level_mask = prev_ok[prev_key] & (C == 1)
    level = seeds[level_mask].dot(1 << np.arange(m, dtype=np.int64))
    count_ok = len(level) == (1 << (k + 1))
    surv = seeds[level_mask]
    l = column_minus_one(surv, 2 * k)
    odd_ok = bool(np.all(l[:, 1::2] == 1))               # (L1) restated: l_t = 1 at odd t <= 2k-1
    rho = 1 - l[:, 0::2]                                   # rho_0..rho_k
    rho_keys = rho.dot(1 << np.arange(k + 1, dtype=np.int64))
    bij = len(np.unique(rho_keys)) == (1 << (k + 1))
    line = (f"k={k:2d} L={m:2d}: (LC) {'PASS' if lc else 'FAIL'}  (H) {'PASS' if h else 'FAIL'}  "
            f"(B) count={len(level)} {'PASS' if count_ok else 'FAIL'}  odd-times-1 {'PASS' if odd_ok else 'FAIL'}  "
            f"rho-bijection {'PASS' if bij else 'FAIL'}")
    print(line, flush=True)
    ok = ok and lc and h and count_ok and odd_ok and bij
print("ALL PASS" if ok else "FAILURE")
sys.exit(0 if ok else 1)
