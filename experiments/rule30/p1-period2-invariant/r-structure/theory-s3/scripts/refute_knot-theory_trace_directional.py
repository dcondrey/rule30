"""F8: exact uniform-measure column block entropies for the directional-entropy reduction h(G) >= 2 (h(R) - 1).

G(y)_j = y_j XOR (y_(j-1) OR y_(j-2)); R = sigma G, R(y)_j = y_(j+1) XOR (y_j OR y_(j-1)) (mirrored Rule 30);
S2 = sigma^2 G, S2(y)_j = y_(j+2) XOR (y_(j+1) OR y_j).
Every configuration of the cells a length-T column word reads is enumerated (bit-sliced, 64 per uint64), so
the block distributions are exact. H_n = entropy of the first n time steps, h_n = H_(n+1) - H_n, N_n = support size.
(a) R width-1 column 0     control: H_n = n
(b) R width-2 column -1, 0 the quantity under test
(c) G width-1 column 0     control: N_n = W(n) of E1; h_12 near F6's sampled 0.675
(d) S2 width-2 column 0, 1 control: H_n = 2n
Pre-registration: refute_knot-theory_trace_directional.prereg.md
Usage: uv run --no-project --with numpy python refute_knot-theory_trace_directional.py
"""
import numpy as np

T = 14
W_E1 = (2, 4, 8, 16, 30, 54, 96, 170, 302, 536, 924, 1576, 2670, 4518)
RULES = {  # name: (update, left shrink, right shrink)
    "G": (lambda y, j: y[j] ^ (y[j - 1] | y[j - 2]), 2, 0),
    "R": (lambda y, j: y[j + 1] ^ (y[j] | y[j - 1]), 1, 1),
    "S2": (lambda y, j: y[j + 2] ^ (y[j + 1] | y[j]), 0, 2),
}


def planes(lo, hi):
    """Bit plane of each cell in [lo, hi] over all 2^(hi-lo+1) configurations, 64 configurations per word."""
    k = hi - lo + 1
    assert 6 <= k <= 28
    lanes = np.arange(1 << (k - 6), dtype=np.uint64)
    low = [np.uint64(sum(1 << b for b in range(64) if (b >> i) & 1)) for i in range(6)]
    y = {}
    for i in range(k):
        if i < 6:
            y[lo + i] = np.full(lanes.shape, low[i], dtype=np.uint64)
        else:
            y[lo + i] = np.where((lanes >> np.uint64(i - 6)) & np.uint64(1), ~np.uint64(0), np.uint64(0))
    return y


def column_counts(rule, cols, lo, hi):
    """Exact counts of the time-major column word (bit t*len(cols)+c) over T steps."""
    upd, dl, dr = RULES[rule]
    y, rows = planes(lo, hi), []
    a, b = lo, hi
    for t in range(T):
        rows.append([y[j] for j in cols])
        if t + 1 < T:
            a, b = a + dl, b - dr
            y = {j: upd(y, j) for j in range(a, b + 1)}
    assert all(lo + dl * (T - 1) <= j <= hi - dr * (T - 1) for j in cols), "window too small"
    bits = len(cols) * T
    word = np.zeros(64 << (hi - lo + 1 - 6), dtype=np.uint32)
    for t, row in enumerate(rows):
        for c, p in enumerate(row):
            word |= np.unpackbits(p.view(np.uint8), bitorder="little").astype(np.uint32) << np.uint32(t * len(cols) + c)
    return np.bincount(word, minlength=1 << bits), len(cols)


def entropies(counts, w):
    out, total = [], counts.sum()
    for n in range(1, T + 1):
        m = counts.reshape(-1, 1 << (w * n)).sum(axis=0)
        p = m[m > 0] / total
        out.append((float(-(p * np.log2(p)).sum()), int((m > 0).sum())))
    return out


def report(tag, res):
    H = [h for h, _ in res]
    print(f"F8 {tag} H_n: " + " ".join(f"{h:.5f}" for h in H), flush=True)
    print(f"F8 {tag} h_n: " + " ".join(f"{H[n] - H[n - 1]:.5f}" for n in range(1, T)), flush=True)
    print(f"F8 {tag} N_n: " + " ".join(str(s) for _, s in res), flush=True)
    return H


if __name__ == "__main__":
    a = entropies(*column_counts("R", [0], -T, T - 1))
    Ha = report("(a) R width-1", a)
    assert all(abs(Ha[n] - (n + 1)) < 1e-9 for n in range(T)), "control (a) failed"
    b = entropies(*column_counts("R", [-1, 0], -T, T - 1))
    Hb = report("(b) R width-2", b)
    c = entropies(*column_counts("G", [0], -2 * (T - 1), 0))
    Hc = report("(c) G width-1", c)
    assert tuple(s for _, s in c) == W_E1, "control (c) failed: N_n != W(n)"
    d = entropies(*column_counts("S2", [0, 1], 0, 2 * T - 1))
    Hd = report("(d) S2 width-2", d)
    assert all(abs(Hd[n] - 2 * (n + 1)) < 1e-9 for n in range(T)), "control (d) failed"
    print("F8 d_n = 2 (h_n(b) - 1) - h_n(c): " + " ".join(
        f"n={n}:{2 * (Hb[n] - Hb[n - 1] - 1) - (Hc[n] - Hc[n - 1]):+.5f}" for n in range(1, T)), flush=True)
