"""Independent checker library: exact decider for R (own CNF of the right light cone,
one incremental CaDiCaL instance per max length, membership by assumptions) and an
own numpy vectorised forced-continuation kernel written from the psi_kernel peek
definitions (CONE/BOUNDARY tables imported, nothing else)."""
from __future__ import annotations

import sys

import numpy as np
from pysat.solvers import Solver

P1 = "experiments/rule30/p1-period2-invariant"
sys.path.insert(0, P1)
from psi_kernel import BOUNDARY, CONE  # noqa: E402

CONE_NP = np.array(CONE, dtype=np.int8)          # CONE_NP[l, r]
BOUNDARY_NP = np.array(BOUNDARY, dtype=np.int8)


class RDecider:
    """w in R_m  <=>  some assignment of cells 1..2m-1 at t=0 gives s(2k,1)=w_k, k<m,
    under s(t+1,i) = s(t,i-1) ^ (s(t,i) | s(t,i+1)), s(t,0) = t & 1.
    A cone built for max_len M decides any m <= M by assuming only the first m outputs:
    cells beyond 2m-1 are free and constrain nothing among the first m outputs."""

    def __init__(self, max_len: int, name: str = "cadical153") -> None:
        M = max_len
        W0 = 2 * M - 1
        T = 2 * M - 2
        self.nv = 0

        def new() -> int:
            self.nv += 1
            return self.nv

        x = [[new() for _ in range(W0 - t)] for t in range(T + 1)]  # x[t][i-1] = cell i at time t
        clauses = []
        for t in range(T):
            left_const = t & 1
            for i in range(1, W0 - t):  # cells 1..W0-t-1 at time t+1
                a = x[t][i - 1]
                b = x[t][i]
                o = new()
                clauses += [[-a, o], [-b, o], [-o, a, b]]
                y = x[t + 1][i - 1]
                if i >= 2:
                    l = x[t][i - 2]
                    clauses += [[-y, l, o], [-y, -l, -o], [y, -l, o], [y, l, -o]]
                elif left_const == 0:
                    clauses += [[-y, o], [y, -o]]
                else:
                    clauses += [[-y, -o], [y, o]]
        self.out = [x[2 * k][0] for k in range(M)]
        self.max_len = M
        self.nclauses = len(clauses)
        self.solver = Solver(name=name, bootstrap_with=clauses)
        self.calls = 0

    def member(self, bits: str) -> bool:
        assert len(bits) <= self.max_len, (len(bits), self.max_len)
        assumptions = [v if b == "1" else -v for v, b in zip(self.out, bits)]
        self.calls += 1
        return bool(self.solver.solve(assumptions=assumptions))

    def close(self) -> None:
        self.solver.delete()


def sym_to_bits(W: str) -> str:
    return "".join("1" if ch == "1" else "0" for ch in W)


def bits_to_syms(bits: str) -> str:
    return "".join("1" if b == "1" else "2" for b in bits)


class Batch:
    """N endpoints of common length, columns (N, L+1) and diagonals (N, L) as in psi_kernel.Endpoint."""

    def __init__(self, syms: np.ndarray) -> None:
        N, L = syms.shape
        self.N = N
        self.L = 0
        self.column = np.zeros((N, 0), dtype=np.int8)
        self.diagonal = np.zeros((N, 0), dtype=np.int8)
        for u in range(L):
            nc, nd = self.peek(syms[:, u].astype(np.int8))
            self.apply(nc, nd, syms[:, u].astype(np.int8))

    def peek(self, s: np.ndarray):
        L = self.L
        N = self.N
        nc = np.empty((N, L + 1), dtype=np.int8)
        nc[:, L] = BOUNDARY_NP[s]
        col = self.column
        for idx in range(L - 1, -1, -1):
            nc[:, idx] = CONE_NP[col[:, idx + 1], nc[:, idx + 1]]
        nd = np.empty((N, L + 1), dtype=np.int8)
        nd[:, 0] = nc[:, 0]
        diag = self.diagonal
        for idx in range(L):
            nd[:, idx + 1] = CONE_NP[diag[:, idx], nd[:, idx]]
        return nc, nd

    def apply(self, nc, nd, s) -> None:
        self.column = np.concatenate([nc, s[:, None]], axis=1)
        self.diagonal = nd
        self.L += 1

    def forced_step(self, n: int):
        """Append the unique binary symbol whose cut cell nd[n] has high bit 1.
        Returns (symbol array, cut cell array)."""
        nc1, nd1 = self.peek(np.ones(self.N, dtype=np.int8))
        nc2, nd2 = self.peek(np.full(self.N, 2, dtype=np.int8))
        h1 = (nd1[:, n] >> 1) == 1
        h2 = (nd2[:, n] >> 1) == 1
        assert np.all(h1 ^ h2), "high-bit forcing not unique"
        s = np.where(h1, 1, 2).astype(np.int8)
        nc = np.where(h1[:, None], nc1, nc2)
        nd = np.where(h1[:, None], nd1, nd2)
        cell = np.where(h1, nd1[:, n], nd2[:, n]).astype(np.int8)
        self.apply(nc, nd, s)
        return s, cell


def forced_continuation(syms: np.ndarray, steps: int):
    """For sources syms (N, n): forced symbols (N, steps) and cut cells (N, steps) at scale n."""
    N, n = syms.shape
    b = Batch(syms)
    Q = np.empty((N, steps), dtype=np.int8)
    C = np.empty((N, steps), dtype=np.int8)
    for j in range(steps):
        s, cell = b.forced_step(n)
        Q[:, j] = s
        C[:, j] = cell
    return Q, C


def factor_codes(factors):
    return [(len(f), int(f, 2), (1 << len(f)) - 1) for f in factors]


def first_forbidden(bits: str, factors) -> tuple[int, str] | None:
    """Earliest-starting, then shortest, factor of the list inside bits."""
    best = None
    for f in factors:
        i = bits.find(f)
        if i >= 0 and (best is None or i < best[0] or (i == best[0] and len(f) < len(best[1]))):
            best = (i, f)
    return best


def enumerate_factor_language(factors, n: int):
    """All length-n bit words avoiding every factor: returns int8 array (N, n) of bits and the
    per-length counts. Words are built by extension; a rolling 64-bit integer of the last bits
    is compared against each factor code on every append (junction-safe by construction)."""
    codes = factor_codes(factors)
    assert max(l for l, _, _ in codes) <= 62 if codes else True
    words = np.zeros((1, 0), dtype=np.int8)
    roll = np.zeros(1, dtype=np.uint64)
    counts = []
    for m in range(1, n + 1):
        cand = np.concatenate([np.concatenate([words, np.zeros((len(words), 1), np.int8)], 1),
                               np.concatenate([words, np.ones((len(words), 1), np.int8)], 1)], 0)
        croll = np.concatenate([(roll << np.uint64(1)), (roll << np.uint64(1)) | np.uint64(1)])
        dead = np.zeros(len(cand), dtype=bool)
        for l, code, mask in codes:
            if l <= m:
                dead |= (croll & np.uint64(mask)) == np.uint64(code)
        words = cand[~dead]
        roll = croll[~dead]
        counts.append(len(words))
    return words, roll, counts


def kills_by_factors(roll: np.ndarray, bit: np.ndarray, codes, m: int):
    """Update rolling ints with new bits; return (new roll, dead mask, index of killing factor or -1)."""
    nroll = (roll << np.uint64(1)) | bit.astype(np.uint64)
    dead = np.zeros(len(nroll), dtype=bool)
    which = np.full(len(nroll), -1, dtype=np.int32)
    for fi, (l, code, mask) in enumerate(codes):
        if l <= m:
            hit = ((nroll & np.uint64(mask)) == np.uint64(code)) & ~dead
            which[hit] = fi
            dead |= hit
    return nroll, dead, which
