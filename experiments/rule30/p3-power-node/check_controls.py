"""Machine checks of the control constructions in RESULTS.md Part B1.

(a) d_log: d_(2n+b) = c_(ell(n)) for every n >= 1, b in {0,1}, i.e. floor(log2(2n+b)) = ell(n);
    checked for n < 2^22 and at random n < 2^200 (the identity is about the index map only).
(b) e_n = bit floor(ell(n)/2) of n: the explicit refuting pair of the proof, built for
    R in 0..2000 and k in 0..16, checked literally against the definition of e.
These check the written proofs' constructions; the proofs themselves are in RESULTS.md.
Run from 13-rule30: uv run python experiments/rule30/p3-power-node/check_controls.py
"""
from __future__ import annotations

import json
import random
from pathlib import Path


def ell(n: int) -> int:
    return n.bit_length()


def e(n: int) -> int:
    return (n >> (ell(n) // 2)) & 1 if n else 0


def floor_log2(m: int) -> int:
    return m.bit_length() - 1


def check_dlog() -> int:
    count = 0
    for n in range(1, 1 << 22):
        for b in (0, 1):
            assert floor_log2(2 * n + b) == ell(n)
            count += 1
    rng = random.Random(20261012)
    for _ in range(100000):
        n = rng.randrange(1, 1 << 200)
        b = rng.randrange(2)
        assert floor_log2(2 * n + b) == ell(n)
        count += 1
    return count


def pair(R: int, k: int) -> tuple[int, int, int]:
    """n (u=0), n' (u=1) with equal ell, residue mod 2^k, radius-R window of e, and
    e_(2n+b) != e_(2n'+b) for both b."""
    M = max(k, R.bit_length()) + 3
    L = 2 * M
    z = 1 << (M - 2)  # low bits 0..M-2; z +- R stays inside [0, 2^(M-1))
    base = (1 << (L - 1)) | z  # bit M (v) = 0, bits M+1..L-2 = 0
    return base, base | (1 << (M - 1)), L


def check_e() -> int:
    count = 0
    for R in range(0, 2001):
        for k in range(0, 17):
            n0, n1, L = pair(R, k)
            assert ell(n0) == ell(n1) == L
            assert n0 % (1 << k) == n1 % (1 << k)
            assert all(e(n0 + j) == e(n1 + j) for j in range(-R, R + 1))
            assert all(e(2 * n0 + b) != e(2 * n1 + b) for b in (0, 1))
            count += 1
    return count


if __name__ == "__main__":
    out = {"dlog_identity_checks": check_dlog(), "ebit_pairs_checked": check_e(),
           "ebit_R_range": [0, 2000], "ebit_k_range": [0, 16]}
    Path(__file__).with_name("check_controls.json").write_text(json.dumps(out, indent=1))
    print(out)
