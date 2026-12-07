"""Independent vectorised endpoint kernel for the source-residuals check.

State layout (transposed relative to psi_kernel): a batch of N words of
length L is held as col (L+1, N) uint8 with col[L] the last symbol, and
diag (L, N) uint8.  Words of length n are indexed by w in [0, 2^n) with the
k-th symbol (k = 0 first) equal to 1 + ((w >> (n-1-k)) & 1), so the word uv
has index (u << |v|) | v.

Only the CONE and BOUNDARY tables are taken from psi_kernel (the shared
oracle).  Nothing is taken from source_residuals.py or
source_residual_families.py.
"""
from __future__ import annotations

import sys

import numpy as np

P1 = "experiments/rule30/p1-period2-invariant"
if P1 not in sys.path:
    sys.path.insert(0, P1)
from psi_kernel import BOUNDARY, CONE  # noqa: E402

CONE_FLAT = np.array([CONE[l][r] for l in range(4) for r in range(4)], dtype=np.uint8)
BND = np.array(BOUNDARY, dtype=np.uint8)


def peek(col: np.ndarray, diag: np.ndarray, s: int):
    """Vectorised Endpoint.peek(s) over a batch. Returns (newcol (L+1,N), newdiag (L+1,N))."""
    L, N = diag.shape
    newcol = np.empty((L + 1, N), dtype=np.uint8)
    newcol[L] = BND[s]
    for i in range(L - 1, -1, -1):
        newcol[i] = CONE_FLAT[(col[i + 1] << 2) | newcol[i + 1]]
    newdiag = np.empty((L + 1, N), dtype=np.uint8)
    newdiag[0] = newcol[0]
    for j in range(L):
        newdiag[j + 1] = CONE_FLAT[(diag[j] << 2) | newdiag[j]]
    return newcol, newdiag


def append_fixed(col, diag, s: int):
    """State after appending the same symbol s to every word of the batch."""
    newcol, newdiag = peek(col, diag, s)
    N = col.shape[1]
    col2 = np.vstack([newcol, np.full((1, N), s, dtype=np.uint8)])
    return col2, newdiag


def extend_level(col, diag):
    """All 2N children of N words: child index 2w + (s-1)."""
    L, N = diag.shape
    c1, d1 = append_fixed(col, diag, 1)
    c2, d2 = append_fixed(col, diag, 2)
    col_out = np.empty((L + 2, 2 * N), dtype=np.uint8)
    diag_out = np.empty((L + 1, 2 * N), dtype=np.uint8)
    col_out[:, 0::2] = c1
    col_out[:, 1::2] = c2
    diag_out[:, 0::2] = d1
    diag_out[:, 1::2] = d2
    return col_out, diag_out


def empty_state():
    return np.zeros((0, 1), dtype=np.uint8), np.zeros((0, 1), dtype=np.uint8)


def all_words_state(n: int):
    col, diag = empty_state()
    for _ in range(n):
        col, diag = extend_level(col, diag)
    return col, diag


def forced_run(col, diag, depth: int, steps: int = 3):
    """Wide-grammar forced continuation at pinned cut depth `depth`.

    Returns cells (steps, N): the cut cell new_diagonal[depth] of the unique
    high-bit forcing symbol at each step; blocked (steps, N): appending that
    symbol would create the factor 11 (junction included); syms (steps, N).
    """
    N = col.shape[1]
    last = col[col.shape[0] - 1].copy()
    cells = np.empty((steps, N), dtype=np.uint8)
    blocked = np.empty((steps, N), dtype=bool)
    syms = np.empty((steps, N), dtype=np.uint8)
    for k in range(steps):
        nc1, nd1 = peek(col, diag, 1)
        nc2, nd2 = peek(col, diag, 2)
        h1 = (nd1[depth] >> 1) == 1
        h2 = (nd2[depth] >> 1) == 1
        if not np.all(h1 ^ h2):
            raise AssertionError("high-bit forcing not unique/existent")
        sym = np.where(h1, 1, 2).astype(np.uint8)
        cells[k] = np.where(h1, nd1[depth], nd2[depth])
        blocked[k] = (sym == 1) & (last == 1)
        syms[k] = sym
        col = np.vstack([np.where(h1, nc1, nc2), sym[None, :]])
        diag = np.where(h1, nd1, nd2)
        last = sym
        del nc1, nc2, nd1, nd2
    return cells, blocked, syms


def rho_from(cells, blocked, c: int):
    ok = (cells == c) & ~blocked
    rho = np.zeros(cells.shape[1], dtype=np.uint8)
    alive = np.ones(cells.shape[1], dtype=bool)
    for k in range(cells.shape[0]):
        alive &= ok[k]
        rho += alive
    return rho


def reduce_key(col, diag, mode: str = "both"):
    """Identify 1 with 3 (map 3 -> 1) in column entries other than the last, and/or diagonal."""
    col = col.copy()
    diag = diag.copy()
    if mode in ("both", "col"):
        body = col[:-1]
        body[body == 3] = 1
    if mode in ("both", "diag"):
        diag[diag == 3] = 1
    return col, diag


def count_distinct_states(col, diag):
    M = np.ascontiguousarray(np.vstack([col, diag]).T)
    return len(np.unique(M, axis=0))


def count_distinct_rows_bits(mat: np.ndarray) -> int:
    """mat: (R, K) uint8 0/1 -> number of distinct rows."""
    packed = np.packbits(mat, axis=1)
    packed = np.ascontiguousarray(packed)
    return len(np.unique(packed, axis=0))


def hardcore_ok(n: int) -> np.ndarray:
    """membership of all 2^n words in {no factor 11}; symbol 1 is bit 0."""
    w = np.arange(1 << n, dtype=np.int64)
    if n < 2:
        return np.ones(1 << n, dtype=bool)
    inv = (~w) & ((1 << n) - 1)
    two_ones = inv & (inv >> 1) & ((1 << (n - 1)) - 1)
    return two_ones == 0
