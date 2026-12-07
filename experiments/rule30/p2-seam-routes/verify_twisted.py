"""Independent gates for twisted_conservation.py.

G1: every primitive root of each order p, not one per order (m <= 9).
G2: null vectors of the solver's system, checked by direct summation of
    sum_i omega^i rho(window_i) on random finite rows before and after one
    Rule step; a random non-null vector must fail (the check has teeth).
"""

from __future__ import annotations

import json
import pathlib
import random

import numpy as np

from twisted_conservation import local, prime_factors, rank_mod, system

HERE = pathlib.Path(__file__).resolve().parent
Q = 1000000009


def primitive_roots(p: int, q: int) -> list[int]:
    if p == 1:
        return [1]
    rs = prime_factors(p)
    out = set()
    for a in range(2, 2000):
        w = pow(a, (q - 1) // p, q)
        if all(pow(w, p // r, q) != 1 for r in rs):
            out.add(w)
    return sorted(out)


def nullspace_mod(A: np.ndarray, q: int) -> np.ndarray:
    A = A.copy() % q
    rows, cols = A.shape
    pivots, r = [], 0
    for c in range(cols):
        if r == rows:
            break
        nz = np.nonzero(A[r:, c])[0]
        if nz.size == 0:
            continue
        piv = r + int(nz[0])
        A[[r, piv]] = A[[piv, r]]
        A[r] = (A[r] * pow(int(A[r, c]), q - 2, q)) % q
        others = np.nonzero(A[:, c])[0]
        others = others[others != r]
        if others.size:
            A[others] = (A[others] - (A[others, c][:, None] * A[r]) % q) % q
        pivots.append(c)
        r += 1
    free = [c for c in range(cols) if c not in set(pivots)]
    basis = []
    for f in free:
        v = np.zeros(cols, dtype=np.int64)
        v[f] = 1
        for i, pc in enumerate(pivots):
            v[pc] = (-A[i, f]) % q
        basis.append(v)
    return np.array(basis, dtype=np.int64)


def phi(row: np.ndarray, rho: np.ndarray, m: int, w: int, q: int) -> int:
    total, wp = 0, 1
    for i in range(row.size - m + 1):
        idx = 0
        for b in row[i : i + m]:
            idx = (idx << 1) | int(b)
        total = (total + wp * int(rho[idx])) % q
        wp = (wp * w) % q
    return total


def step(rule: int, row: np.ndarray) -> np.ndarray:
    out = np.zeros_like(row)
    for i in range(1, row.size - 1):
        out[i] = local(rule, int(row[i - 1]), int(row[i]), int(row[i + 1]))
    return out


def conserved(rule: int, rho: np.ndarray, m: int, w: int, rng: random.Random, trials: int = 40) -> bool:
    for _ in range(trials):
        width = rng.randint(1, 12)
        pad = m + 4
        row = np.zeros(width + 2 * pad, dtype=np.uint8)
        row[pad : pad + width] = [rng.randint(0, 1) for _ in range(width)]
        if phi(step(rule, row), rho, m, w, Q) != phi(row, rho, m, w, Q):
            return False
    return True


def main() -> None:
    rng = random.Random(20260919)
    report = {"G1": [], "G2": []}
    for p in (1, 2, 3, 4, 6, 8):
        for w in primitive_roots(p, Q):
            for m in range(1, 10):
                A = system(30, m, w, Q)
                d = A.shape[1] - rank_mod(A, Q) - (1 if p == 1 else 0)
                report["G1"].append({"p": p, "omega": w, "m": m, "d": d, "trivial": 1 << (m - 1)})
    g1_ok = all(r["d"] == r["trivial"] for r in report["G1"])
    print(f"G1: {len(report['G1'])} (root, m) rows, all trivial: {g1_ok}", flush=True)

    for rule, p, m in ((236, 4, 3), (236, 4, 4), (184, 1, 3), (30, 4, 4), (30, 2, 5)):
        for w in primitive_roots(p, Q):
            basis = nullspace_mod(system(rule, m, w, Q), Q)
            n_rho = 1 << m
            combo = np.zeros(basis.shape[1], dtype=np.int64)
            for v in basis:
                combo = (combo + rng.randrange(1, Q) * v) % Q
            ok_null = conserved(rule, combo[:n_rho], m, w, rng)
            junk = np.array([rng.randrange(Q) for _ in range(n_rho)], dtype=np.int64)
            ok_junk = conserved(rule, junk, m, w, rng)
            report["G2"].append({"rule": rule, "p": p, "m": m, "omega": w, "null_dim": int(basis.shape[0]),
                                 "null_combo_conserved": ok_null, "random_rho_conserved": ok_junk})
            print(json.dumps(report["G2"][-1]), flush=True)
    g2_ok = all(r["null_combo_conserved"] and not r["random_rho_conserved"] for r in report["G2"])
    report["verdict"] = {"G1_all_primitive_roots_trivial": g1_ok, "G2_null_vectors_conserved_and_junk_not": g2_ok}
    (HERE / "verify-twisted.json").write_text(json.dumps(report, indent=1) + "\n")
    print("verdict:", json.dumps(report["verdict"]))


if __name__ == "__main__":
    main()
