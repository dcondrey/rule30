"""Width-2 column-trace language of Rule 30 on the full shift.

Library used by a_enumerate.py, b_extension.py, c_followers.py, d_synchronizing.py.
Run `uv run --offline --no-project --with numpy python trace_lang.py` for the self-test.

A height-n block (a, b) = (column 0, column 1) over times 0..n-1 is packed as two uint64
with bit t = value at time t. L2(n) is returned as a sorted uint64 array of keys
a | (b << 32).

Exact recursion (proved in RESULTS.md section 2): (a, b) in L2(n) iff there is
c in {0,1}^(n-1) with (b[0..n-2], c) in L2(n-1) and
a(t) = b(t+1) XOR (b(t) OR c(t)) for t < n-1, a(n-1) free.
"""
import sys
import time

import numpy as np

SHIFT = 32
LOW = np.uint64((1 << SHIFT) - 1)


def mask(n):
    return np.uint64((1 << n) - 1)


def pack(a, b):
    return a | (b << np.uint64(SHIFT))


def unpack(keys):
    return keys & LOW, keys >> np.uint64(SHIFT)


def step_l2(keys_prev, n):
    """L2(n) from L2(n-1)."""
    bprev, c = unpack(keys_prev)
    out = []
    m = mask(n - 1)
    for b_last in (0, 1):
        b = bprev | np.uint64(b_last << (n - 1))
        a_low = ((b >> np.uint64(1)) ^ (b | c)) & m
        for a_last in (0, 1):
            a = a_low | np.uint64(a_last << (n - 1))
            out.append(pack(a, b))
    return np.unique(np.concatenate(out))


def l2_all(nmax, verbose=False, cache=None):
    """Return dict n -> sorted key array for n = 1..nmax."""
    keys = np.array([pack(np.uint64(a), np.uint64(b)) for a in (0, 1) for b in (0, 1)],
                    dtype=np.uint64)
    res = {1: np.sort(keys)}
    for n in range(2, nmax + 1):
        t0 = time.time()
        res[n] = step_l2(res[n - 1], n)
        if verbose:
            print(f"L2({n}) = {len(res[n])}  [{time.time() - t0:.1f}s]", file=sys.stderr)
    return res


def rule30_rows(window_bits, width, steps):
    """Evolve every row of a (N, width) uint8 array `steps` times with open boundaries
    (cells outside the window are unknown, so the valid width shrinks by 2 per step).
    Returns list of arrays row_t of shape (N, width - 2t)."""
    rows = [window_bits]
    cur = window_bits
    for _ in range(steps):
        left, mid, right = cur[:, :-2], cur[:, 1:-1], cur[:, 2:]
        cur = left ^ (mid | right)
        rows.append(cur)
    return rows


def l2_bruteforce(n):
    """All height-n width-2 blocks from every window of width 2n (cells -(n-1)..n)."""
    width = 2 * n
    N = 1 << width
    idx = np.arange(N, dtype=np.uint64)
    bits = ((idx[:, None] >> np.arange(width, dtype=np.uint64)[None, :]) & np.uint64(1)).astype(np.uint8)
    rows = rule30_rows(bits, width, n - 1)
    a = np.zeros(N, dtype=np.uint64)
    b = np.zeros(N, dtype=np.uint64)
    for t, r in enumerate(rows):
        # at time t the row covers cells -(n-1)+t .. n-t ; column 0 is at index (n-1)-t
        off = (n - 1) - t
        a |= r[:, off].astype(np.uint64) << np.uint64(t)
        b |= r[:, off + 1].astype(np.uint64) << np.uint64(t)
    return np.unique(pack(a, b))


def drive_fibre_even(keys, n):
    """Column-1 words at even times among blocks whose column 0 is 0,1,0,1,... (t mod 2).
    Height n must be odd (n = 2m-1); returns the number of distinct decimated words."""
    a, b = unpack(keys)
    drive = np.uint64(sum(1 << t for t in range(1, n, 2)))
    sel = b[a == drive]
    m = (n + 1) // 2
    dec = np.zeros(len(sel), dtype=np.uint64)
    for k in range(m):
        dec |= ((sel >> np.uint64(2 * k)) & np.uint64(1)) << np.uint64(k)
    return len(np.unique(dec))


if __name__ == "__main__":
    L = l2_all(8)
    for n in range(1, 9):
        bf = l2_bruteforce(n)
        assert np.array_equal(L[n], bf), n
        print(f"n={n}: recursion == brute force, {len(bf)} blocks")
    print("self-test OK")
