"""Complete ancestor-class census of the legal Z-frontier map, r = 1..RMAX.

For every legal start (a_0 = 1, 2^(2r-1) words) the chronological scalar tape
is computed until the first failed guard. For every accepted prefix alpha the
class size G = |C_r(alpha)| is recorded, with D (adjacent equal scalars),
I = 2r-1-log2 G, the (C) margin I-D and the per-guard excess
E = log2 G + |alpha| - (2r-1).

The vectorised scan is cross-checked against the frozen panel/cert33.py
direct_step on every start of length r <= 7. Output: z_census.json.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ORACLE = HERE.parent / "panel" / "cert33.py"
CAP = 200


def load_oracle():
    spec = importlib.util.spec_from_file_location("ebb_cert33", ORACLE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.direct_step


def starts(r):
    n = 1 << (2 * r - 1)
    idx = np.arange(n, dtype=np.int64)
    a = np.zeros((n, r), dtype=np.uint8)
    b = np.zeros((n, r), dtype=np.uint8)
    a[:, 0] = 1
    b[:, 0] = idx & 1
    for k in range(1, r):
        a[:, k] = (idx >> (2 * k - 1)) & 1
        b[:, k] = (idx >> (2 * k)) & 1
    return a, b


def step(a, b):
    n, m = a.shape
    u = np.zeros(n, dtype=np.uint8)
    v = np.zeros(n, dtype=np.uint8)
    prev = np.zeros(n, dtype=np.uint8)
    na = np.empty((n, m + 1), dtype=np.uint8)
    nb = np.empty((n, m + 1), dtype=np.uint8)
    for k in range(m):
        v = v ^ (prev | b[:, k])
        u = u ^ (v | a[:, k])
        na[:, k] = u
        nb[:, k] = v
        prev = a[:, k]
    alive = u == v
    na[:, m] = 1
    nb[:, m] = 1 ^ v
    return na, nb, alive, v


def census(r):
    a, b = starts(r)
    origin = np.arange(a.shape[0], dtype=np.int64)
    tape = np.zeros(a.shape[0], dtype=np.int64)  # bit j = scalar j
    classes = []  # (n, tape_code, G)
    n = 0
    lifetimes = np.zeros(a.shape[0], dtype=np.int64)
    tapes_final = {}
    while a.shape[0]:
        if n >= CAP:
            raise AssertionError("lifetime cap reached; census inconclusive")
        na, nb, alive, s = step(a, b)
        a, b = na[alive], nb[alive]
        origin = origin[alive]
        tape = tape[alive] | (s[alive].astype(np.int64) << n)
        n += 1
        lifetimes[origin] = n
        if a.shape[0]:
            codes, counts = np.unique(tape, return_counts=True)
            for c, g in zip(codes.tolist(), counts.tolist()):
                classes.append((n, c, g))
            if n < r:
                continue
            key = np.unique(
                np.concatenate(
                    [tape[:, None], a.astype(np.int64), b.astype(np.int64)], axis=1
                ),
                axis=0,
            )
            ends = {}
            for row in key[:, 0].tolist():
                ends[row] = ends.get(row, 0) + 1
            tapes_final[n] = ends
    return classes, tapes_final, lifetimes


def word_of(code, n):
    return "".join(str((code >> j) & 1) for j in range(n))


def repeats(w):
    return sum(w[i] == w[i + 1] for i in range(len(w) - 1))


def oracle_check(r, direct_step):
    a, b = starts(r)
    for i in range(a.shape[0]):
        aa, bb = a[i].tolist(), b[i].tolist()
        t_or = []
        for _ in range(CAP):
            aa, bb, ok, s = direct_step(aa, bb, 1)
            if not ok:
                break
            t_or.append(s)
        aa, bb = a[i : i + 1], b[i : i + 1]
        t_np = []
        while True:
            aa, bb, alive, s = step(aa, bb)
            if not alive[0]:
                break
            t_np.append(int(s[0]))
        assert t_or == t_np, (r, i)
    return a.shape[0]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rmax", type=int, default=11)
    ap.add_argument("--out", default=str(HERE / "z_census.json"))
    args = ap.parse_args()
    direct_step = load_oracle()
    checked = sum(oracle_check(r, direct_step) for r in range(1, 8))
    per_r = []
    post_sync_repeat_edges = []
    controls = {}
    for r in range(1, args.rmax + 1):
        classes, ends, lifetimes = census(r)
        M = 2 * r - 1
        G = {(n, c): g for n, c, g in classes}
        maxE = None
        minC = None
        n_max = int(lifetimes.max())
        viol_C = 0
        for (n, c), g in G.items():
            w = word_of(c, n)
            D = repeats(w)
            I = M - math.log2(g)
            E = math.log2(g) + n - M
            if maxE is None or E > maxE[0] + 1e-12:
                maxE = (E, w, g)
            if D >= 1 and (minC is None or I - D < minC[0] - 1e-12):
                minC = (I - D, w, g, D)
            if I - D < -1e-12:
                viol_C += 1
            # synchronization check: |alpha| >= r => one endpoint
            if n >= r:
                assert ends[n][c] == 1, ("sync fails", r, w)
            if n >= 2 and w[-1] == w[-2]:
                gprev = G[(n - 1, c & ((1 << (n - 1)) - 1))]
                if n - 1 >= r:
                    assert gprev == g
                    post_sync_repeat_edges.append(
                        {"r": r, "tape": w, "G": g, "D": D, "I": I, "H": math.log2(g),
                         "I_plus_H": I + math.log2(g), "C_margin": I - D}
                    )
        if r == 3:
            controls["C3_0"] = G[(1, 0)]
            controls["C3_00"] = G[(2, 0)]
        if r == 6:
            controls["C6_101"] = G[(3, 0b101)]
            controls["C6_1011"] = G[(4, 0b1101)]
            controls["C6_10111"] = G[(5, 0b11101)]
        per_r.append(
            {
                "r": r,
                "starts": 1 << M,
                "accepted_prefixes": len(G),
                "N_max": n_max,
                "max_per_guard_excess_E": maxE[0],
                "argmax_E_tape": maxE[1],
                "argmax_E_G": maxE[2],
                "min_C_margin_D_ge_1": None if minC is None else minC[0],
                "argmin_C_tape": None if minC is None else minC[1],
                "C_violations": viol_C,
            }
        )
        print(per_r[-1], flush=True)
    assert controls["C3_0"] == controls["C3_00"] == 8
    assert controls["C6_101"] == controls["C6_1011"] == controls["C6_10111"] == 36
    out = {
        "date": "2026-09-29",
        "oracle": str(ORACLE.relative_to(HERE.parents[2])),
        "oracle_sha256": sha(ORACLE),
        "script_sha256": sha(__file__),
        "oracle_checked_starts_r1_7": checked,
        "controls": controls,
        "per_r": per_r,
        "post_sync_repeat_edges": post_sync_repeat_edges,
    }
    Path(args.out).write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
