"""Centre-only forcing: which cells does a centre column word determine?

Three engines, in decreasing strength.  `exact_forced` is authoritative; the
other two are labelled approximations and neither may report "not forced".

    exact_forced(c, k)      exhaustive over the 2^k initial right rows
    run_forced(c, k)        run-of-ones identity; sufficient, never necessary
    relaxed_forced(c, k)    one-step right-column relaxation; lower bound only

History, because both earlier characterizations are still quoted elsewhere.
The original "one-column reach" lemma (no cell of col_-2 is ever forced by the
centre alone) saturated the wrong argument of the OR and is retracted.  Its
replacement asserted forcing holds *exactly when* the centre carries a run of k
ones; that converse is also false -- 116 of the 256 length-8 centre words force
deeper than their run prefix, and `01010` forces col_-4 while leaving depths
1..3 free.  Neither retraction licenses an O(log t) reach bound.

Why enumerating the right row is exhaustive.  Fix a centre word c_0..c_k and
arbitrary initial right cells r_1..r_k.  Evolving the right cone with the centre
pinned as its left boundary yields the right column u(0..k-1); leftward
reconstruction by

    a_j(T) = a_{j-1}(T+1) XOR (a_{j-1}(T) OR a_{j-2}(T)),   a_0 = c, a_-1 = u

then supplies the unique matching left row.  Every complete cone with that
centre arises from exactly one right word, so forcing at depth k depends only on
c_0..c_k: a longer centre window can expose deeper cells but never revises a
verdict already reached at a fixed depth.

    uv run --with numpy python reach.py            # certificates + comparison
    uv run --with numpy python reach.py 4096       # lone-seed survey
"""

from __future__ import annotations

import sys

import numpy as np

_MASKS = (0xAAAAAAAAAAAAAAAA, 0xCCCCCCCCCCCCCCCC, 0xF0F0F0F0F0F0F0F0,
          0xFF00FF00FF00FF00, 0xFFFF0000FFFF0000, 0xFFFFFFFF00000000)

_FULL = np.uint64(0xFFFFFFFFFFFFFFFF)


class Incomplete(Exception):
    """Raised instead of returning a verdict a computation did not establish."""


def _var(i: int, lanes: int) -> np.ndarray:
    if i < 6:
        return np.full(lanes, _MASKS[i], dtype=np.uint64)
    blk = (np.arange(lanes, dtype=np.uint64) >> np.uint64(i - 6)) & np.uint64(1)
    return np.where(blk == 1, _FULL, np.uint64(0))


def _const(bit: int, lanes: int) -> np.ndarray:
    return np.full(lanes, _FULL if bit else np.uint64(0), dtype=np.uint64)


def exact_forced(c, k: int, chunk_bits: int = 24, max_bits: int = 34):
    """Is the initial cell at depth k forced by the centre word c?

    Returns (True, value) or (False, None).  Exhaustive over all 2^k initial
    right rows, carried 64 configurations per uint64 lane.  Raises Incomplete
    rather than guessing when the enumeration would exceed `max_bits`.
    """
    c = [int(v) for v in c]
    if len(c) < k + 1:
        raise ValueError(f"need c_0..c_{k}, got {len(c)} centre bits")
    if k > max_bits:
        raise Incomplete(f"depth {k} needs 2^{k} right rows, over the "
                         f"2^{max_bits} cap; raise max_bits deliberately")
    hi = max(0, k - chunk_bits)
    low = k - hi
    lanes = max(1, (1 << low) // 64)
    values = set()
    for top in range(1 << hi):
        row = [_const(c[0], lanes)]
        row += [_var(i, lanes) if i < low else _const((top >> (i - low)) & 1, lanes)
                for i in range(k)]
        u = []
        cur = row
        for t in range(k):
            u.append(cur[1])
            nxt = [_const(c[t + 1], lanes)]
            nxt += [cur[x - 1] ^ (cur[x] | cur[x + 1]) for x in range(1, len(cur) - 1)]
            cur = nxt
            if len(nxt) < 2:
                break
        prev = [_const(c[t], lanes) for t in range(k + 1)]          # col_0
        cols = [prev[t + 1] ^ (prev[t] | u[t])                       # col_-1
                for t in range(min(len(prev) - 1, len(u)))]
        for _ in range(2, k + 1):
            n = min(len(cols) - 1, len(prev))
            if n < 1:
                raise Incomplete(f"centre word too short for depth {k}")
            prev, cols = cols, [cols[t + 1] ^ (cols[t] | prev[t]) for t in range(n)]
        w = cols[0]
        if np.any(w != np.uint64(0)):
            values.add(1)
        if np.any(w != _FULL):
            values.add(0)
        if len(values) > 1:
            return False, None
    return True, values.pop()


def run_forced(c, k: int):
    """Run-of-ones identity: SUFFICIENT only.

    c(t)..c(t+k-1) all 1  =>  col_-k(t) = c(t+k) XOR (k mod 2).
    Returns (True, value) when the run is present, else (None, None) meaning
    "this test says nothing" -- never (False, None).
    """
    c = [int(v) for v in c]
    if len(c) < k + 1 or not all(c[i] == 1 for i in range(k)):
        return None, None
    return True, c[k] ^ (k % 2)


def relaxed_forced(c, k: int):
    """One-step right-column relaxation u(t)=1 => u(t+1)=1-c(t).

    A superset of the realizable right columns, so constancy here implies
    genuine forcing but freedom here implies nothing.  Returns (True, value) or
    (None, None); never (False, None).  Recovers none of the depth>=15
    certificates below, so do not use it to bound reach from above.
    """
    c = np.asarray([int(v) for v in c], dtype=np.uint8)
    w = np.zeros((1, 0), dtype=np.uint8)
    for t in range(len(c) - 1):
        if t == 0:
            w = np.array([[0], [1]], dtype=np.uint8)
            continue
        last = w[:, -1]
        free, pinned = w[last == 0], w[last == 1]
        parts = []
        if len(free):
            parts.append(np.hstack([free, np.zeros((len(free), 1), np.uint8)]))
            parts.append(np.hstack([free, np.ones((len(free), 1), np.uint8)]))
        if len(pinned):
            parts.append(np.hstack([pinned, np.full((len(pinned), 1),
                                                    np.uint8(1 - c[t - 1]), np.uint8)]))
        w = np.vstack(parts)
    cur = np.broadcast_to(c, (len(w), len(c))).copy()
    rgt = w
    for j in range(1, k + 1):
        m = cur.shape[1] - 1
        if m < 1:
            return None, None
        nxt = cur[:, 1:] ^ (cur[:, :-1] | rgt[:, :m])
        if j == k:
            col = nxt[:, 0]
            return (True, int(col[0])) if col.min() == col.max() else (None, None)
        rgt, cur = cur[:, :m], nxt
    return None, None


def lone_seed(T: int):
    g = np.zeros((T + 1, 2 * T + 3), dtype=np.uint8)
    z = T + 1
    g[0, z] = 1
    for t in range(1, T + 1):
        g[t, 1:-1] = g[t - 1, :-2] ^ (g[t - 1, 1:-1] | g[t - 1, 2:])
    return g, z


# Exhaustively verified certificates; each is (t, depth, centre word, value).
# Every one is missed by relaxed_forced.
CERTIFICATES = (
    (61,   15, "0111111000011110", 0),
    (243,  23, "110010101111111011010110", 0),
    (170,  27, "1001111001111110000001111111", 0),
    (171,  27, "0011110011111100000011111110", 0),
    (1046, 31, "10100001111111110001100001001111", 1),
    (1987, 31, "00011011111111100000001000010110", 0),
)


def _main() -> None:
    if len(sys.argv) > 1:
        T = int(sys.argv[1])
        g, z = lone_seed(T + 40)
        c = g[:, z]
        print(f"lone seed, exact reach by horizon (depths tested to 24)")
        best = {}
        for t in range(T):
            for k in range(24, 0, -1):
                f, _ = exact_forced(c[t:t + k + 1], k, chunk_bits=24)
                if f:
                    best[t] = k
                    break
            else:
                best[t] = 0
        for lim in (100, 500, 1000, 2000, 4096):
            if lim > T:
                break
            print(f"  t<{lim:5d}: max exact reach {max(best[t] for t in range(lim))}")
        return

    print("exhaustive certificates (authoritative engine)")
    for t, k, word, val in CERTIFICATES:
        f, v = exact_forced([int(x) for x in word], k)
        rf, rv = relaxed_forced([int(x) for x in word], k)
        nf, nv = run_forced([int(x) for x in word], k)
        print(f"  t={t:5d} depth {k:2d}: exact {'forced=%d' % v if f else 'free':10s}"
              f" claim {val}  {'OK' if f and v == val else 'FAIL'}"
              f" | relaxed {'forced=%d' % rv if rf else 'says nothing':13s}"
              f" | run-of-ones {'forced=%d' % nv if nf else 'says nothing'}")

    print("\n01010 forces col_-4 while depths 1-3 stay free")
    for k in (1, 2, 3, 4, 5):
        f, v = exact_forced([0, 1, 0, 1, 0, 0], k)
        print(f"  depth {k}: {'FORCED = %d' % v if f else 'free'}")

    print("\nRule 90 control on the same word: col_-4 must be free")
    g = np.zeros((1 << 13, 13), dtype=np.uint8)
    idx = np.arange(1 << 13, dtype=np.uint32)
    for b in range(13):
        g[:, b] = (idx >> (12 - b)) & 1
    row, mid, ctr = g.copy(), 6, []
    for _ in range(5):
        ctr.append(row[:, mid])
        nxt = np.zeros_like(row)
        nxt[:, 1:-1] = row[:, :-2] ^ row[:, 2:]
        row = nxt
    sel = np.all(np.stack(ctr, 1) == np.array([0, 1, 0, 1, 0], np.uint8), axis=1)
    print(f"  rule 90: col_-4 takes values {sorted(set(int(v) for v in g[sel, mid-4]))}"
          f" over {int(sel.sum())} matching rows")


if __name__ == "__main__":
    _main()
