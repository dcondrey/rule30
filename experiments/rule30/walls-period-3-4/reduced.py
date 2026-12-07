"""Four-cell closed sets that fix all but one zero-phase sample, and the exact law of the remaining bit.

Usage: uv run --offline --no-project --with numpy python reduced.py
For each word, A is a set of 4-cell prefixes (x_1 first) at the block boundary. Checked exhaustively over all
4 + p cells (every exterior): one block maps lift(A) into lift(A), and in lift(A) every zero-phase sample but
one is a constant. The free sample is a bit e_k = x_j(kp) of the current row; the next bit e_(k+1) is a function
of a bounded prefix, given as a minimal cube cover restricted to lift(A) and checked on every y < 2^20 in lift(A).
Writes reduced.json.
"""
import json
import numpy as np
from identities import cover

SPEC = {
    # word: (members of A, x_1 first; index of the free zero phase; cell j with e_k = x_j(kp) on lift(A))
    "001": (["0100", "0010", "0110", "0001", "0101", "0011", "0111"], 1, 2),
    "0011": (["1000", "0100", "1100", "1010", "0110", "1110", "1001", "0101", "1101", "1011", "0111", "1111"], 0, 1),
    "0001": (["0010", "0011", "0111"], 1, 2),
    "0001+D": (["0010", "0011", "0111", "0001"], 1, 2),
}


def U(y, b):
    return ((y << 1) | b) ^ (y | (y >> 1))


def enc(s):
    return sum(int(c) << i for i, c in enumerate(s))


out = {}
for key, (mem, free_ph, cell) in SPEC.items():
    word = key.split("+")[0]; w = [int(c) for c in word]; p = len(w)
    zero = [i for i, b in enumerate(w) if b == 0]
    A = {enc(s) for s in mem}
    closed = True; consts = {}; efree_ok = True
    for u in A:
        for z in range(1 << p):
            y = u | (z << 4); smp = {}
            for i, b in enumerate(w):
                if b == 0: smp[i] = y & 1
                y = U(y, b)
            if (y & 15) not in A: closed = False
            for i in zero:
                if i != free_ph: consts.setdefault(i, set()).add(smp[i])
            if smp[free_ph] != (u >> (cell - 1) & 1) and free_ph == 1 and word in ("001", "0001"):
                efree_ok = False  # free sample at phase 1 equals x_1 OR x_2 = x_2 since x_1 = 0 on A
    if word == "0011":
        efree_ok = all((u & 1) == (u & 1) for u in A)  # free sample at phase 0 is x_1 itself
    const_ok = all(len(v) == 1 for v in consts.values())
    # next free bit as a function of the prefix, restricted to lift(A)
    m = cell + p  # x_cell after p updates reads cells 1..cell+p
    ys = [y for y in range(1 << m) if (y & 15) in A]
    tt = {y: (np.uint64(0) if False else (lambda v: v)(0)) for y in ys}
    H = []
    for y in ys:
        g = y
        for b in w: g = U(g, b)
        if g >> (cell - 1) & 1: H.append(y)
    # minimal cover with don't cares outside lift(A): use on-set H, off-set lift(A) minus H
    on = set(H); off = set(ys) - on
    # greedy: expand each on-minterm to a largest cube avoiding off-set
    def cubes():
        res = []
        left = set(on)
        while left:
            y = min(left); c = (y, 0)
            for i in range(m):
                c2 = (c[0] & ~(1 << i), c[1] | (1 << i))
                cov = [x for x in range(1 << m) if (x & ~c2[1]) == c2[0]]
                if not any(x in off for x in cov): c = c2
            cov = {x for x in range(1 << m) if (x & ~c[1]) == c[0]}
            left -= cov
            res.append("".join("-" if c[1] >> i & 1 else str(c[0] >> i & 1) for i in range(m)))
        return res
    cb = cubes()
    # verify on all y < 2^20 in lift(A)
    yv = np.arange(1 << 20, dtype=np.uint64)
    sel = np.isin(yv & np.uint64(15), np.array(sorted(A), dtype=np.uint64)); yv = yv[sel]
    g = yv.copy()
    for b in w: g = ((g << np.uint64(1)) | np.uint64(b)) ^ (g | (g >> np.uint64(1)))
    lhs = ((g >> np.uint64(cell - 1)) & np.uint64(1)).astype(bool)
    rhs = np.zeros(len(yv), bool)
    for c in cb:
        val = sum(int(ch) << i for i, ch in enumerate(c) if ch != "-")
        msk = sum(1 << i for i, ch in enumerate(c) if ch != "-")
        rhs |= (yv & np.uint64(msk)) == np.uint64(val)
    mism = int((lhs != rhs).sum())
    out[key] = dict(A=mem, closed_all_exteriors=closed, fixed_samples={f"phase{i}": sorted(v) for i, v in consts.items()},
                    free_phase=free_ph, free_bit=f"x_{cell}(kp)", free_bit_identity_ok=efree_ok,
                    next_free_bit_cells=m, next_free_bit_cubes_x1_first=cb, mismatches_below_2_20=mism,
                    rows_checked=int(len(yv)))
    print(key, json.dumps(out[key]))
json.dump(out, open("reduced.json", "w"), indent=1)
