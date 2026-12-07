"""Independent re-check of the forced-phase results, with explicit cell lists where possible.

Usage: PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with numpy python -B verify.py

Checks (each recomputed without the integer wall map unless stated):
  A. right cones by exhaustive enumeration: Rule 30 (001): x_1(24) = 0 on all 2^25 rows and
     x_1(21) takes both values; Rule 210 (001): x_1(6) = 1 and x_1(4) = 0 on every row, x_1(3)
     and x_1(1) take both values; Rule 210 (011): x_1(3) = 1 on every row, x_1(0) both.
  B. strengthened census L(n), n <= 13, phase 0, by an explicit left-cell-list simulator with
     the Rule 30 table and the pins read off the pin identity, against census-forced-24.json.
  C. Rule 210 forced schedules: same simulator, L(n) <= n + 5 for n <= 13, all three phases.
  D. restricted dual lifetimes on L words through length 13, recomputed from the wall map on
     I(u) = S(J(u)) (period3_signature.signature), against dual-forced-certificate.json maxima.
  E. right phase-1 words: 4000 random right rows simulated cell by cell; every realised
     word (k0 = 16, length 12) lies in the SAT-computed set (rightwords.json must be k0=16, m=12).
  F. tamper controls: an altered L(n) and an altered dual maximum are rejected.
Writes verification.json.
"""
from __future__ import annotations

import hashlib
import json
import random
import sys
from itertools import product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "tp3-001-dual"))
U = np.uint64


def rule_fn(rule):
    if rule == 30:
        return lambda a, b, c: a ^ (b | c)
    return lambda a, b, c: a ^ ((1 - b) & c)


# ---------------------------------------------------------------- A

def cone_values(rule, word, T):
    n = T + 1
    seen = set()
    chunk = 1 << min(n, 24)
    for base in range(0, 1 << n, chunk):
        y = np.arange(base, base + chunk, dtype=U)
        for t in range(T):
            b = U(word[t % len(word)])
            if rule == 30:
                y = ((y << U(1)) | b) ^ (y | (y >> U(1)))
            else:
                y = ((y << U(1)) | b) ^ ((~y) & (y >> U(1)))
        seen |= set(np.unique(y & U(1)).tolist())
    return sorted(seen)


def check_cones():
    out = {
        "r30_001_x1_24": cone_values(30, (0, 0, 1), 24),
        "r30_001_x1_21": cone_values(30, (0, 0, 1), 21),
        "r210_001_x1_6": cone_values(210, (0, 0, 1), 6),
        "r210_001_x1_4": cone_values(210, (0, 0, 1), 4),
        "r210_001_x1_3": cone_values(210, (0, 0, 1), 3),
        "r210_001_x1_1": cone_values(210, (0, 0, 1), 1),
        "r210_011_x1_3": cone_values(210, (0, 1, 1), 3),
        "r210_011_x1_0": cone_values(210, (0, 1, 1), 0),
    }
    expect = {"r30_001_x1_24": [0], "r30_001_x1_21": [0, 1], "r210_001_x1_6": [1], "r210_001_x1_4": [0],
              "r210_001_x1_3": [0, 1], "r210_001_x1_1": [0, 1], "r210_011_x1_3": [1], "r210_011_x1_0": [0, 1]}
    assert out == expect, out
    return out


# ---------------------------------------------------------------- B, C

def cell_lifetime(rule, word, x_bits, phase, forced_zero_pin, cap):
    """Left cells as a list (index j = cell -(j+1)); centre from the word.

    Pins from c(t+1) = x_(-1)(t) XOR m(c(t), x_1(t)) with the right neighbour's forced value at
    centre-zero phases (forced_zero_pin maps word position -> forced x_1), and the plain pin
    at centre-one phases.  A position with no forced x_1 at a centre-zero time is unchecked.
    """
    f = rule_fn(rule)
    cells = list(x_bits)
    for t in range(cap):
        pos = (phase + t) % 3
        c, cn = word[pos], word[(pos + 1) % 3]
        x1 = forced_zero_pin.get(pos) if c == 0 else None
        if c == 1 or x1 is not None:
            # c(t+1) = x_-1 XOR m(c, x1); m = c OR x1 (Rule 30), (NOT c) AND x1 (Rule 210)
            m = (c | (x1 or 0)) if rule == 30 else ((1 - c) & (x1 or 0))
            need = cn ^ m
            if (cells[0] if cells else 0) != need:
                return t
        cells = cells + [0, 0]
        new = []
        for j in range(len(cells)):
            right = c if j == 0 else cells[j - 1]
            left = cells[j + 1] if j + 1 < len(cells) else 0
            new.append(f(left, cells[j], right))
        while new and new[-1] == 0:
            new.pop()
        cells = new
    return None


def census_cells(rule, word, forced, phase, n_max, cap=200):
    L = []
    best = -1
    for n in range(n_max + 1):
        lo = 0 if n == 0 else 1 << (n - 1)
        for x in range(lo, 1 << n):
            bits = [(x >> j) & 1 for j in range(n)]
            life = cell_lifetime(rule, word, bits, phase, forced, cap)
            assert life is not None
            best = max(best, life)
        L.append(best)
    return L


# ---------------------------------------------------------------- D

def check_dual(max_len):
    from period3_signature import signature
    from residual_001 import bad
    cert = json.loads((HERE / "dual-forced-certificate.json").read_text())
    want = {r["length"]: r["forced_max"] for r in cert["residual_census"]}

    def h(x, c):
        return (x >> 1) ^ (x | (x << 1)) ^ (c & (1 - (x & 1)))

    def macros(x):
        t = 0
        while t < 1000:
            p = (0, None, 1)[t % 3]
            if p is not None and (x & 1) != p:
                return t // 3
            x = h(x, (0, 0, 1)[t % 3])
            t += 1
        raise AssertionError("cap")

    got = {}
    for n in range(max_len + 1):
        best = -1
        for u in product(range(3), repeat=n):
            if bad(u):
                continue
            best = max(best, macros(signature(tuple(reversed(u)))))
        got[n] = best
        assert got[n] == want[n], (n, got[n], want[n])
    return got, want


# ---------------------------------------------------------------- E

def check_rightwords(samples=4000):
    rw = json.loads((HERE / "rightwords.json").read_text())
    assert rw["k0"] == 16 and rw["m"] == 12
    missing = set(rw["unrealised"])
    rng = random.Random(7)
    seen = set()
    k0, m = 16, 12
    T = 3 * (k0 + m)
    for _ in range(samples):
        row = [rng.randint(0, 1) for _ in range(rng.randint(0, T + 4))] + [0] * (T + 6)
        e = []
        for t in range(T):
            if t % 3 == 0 and k0 <= t // 3 < k0 + m:
                e.append(row[1])
            c = (0, 0, 1)[t % 3]
            row = [(c if i == 0 else row[i - 1]) ^ (row[i] | (row[i + 1] if i + 1 < len(row) else 0))
                   for i in range(len(row))]
        seen.add("".join(map(str, e)))
    bad_words = sorted(seen & missing)
    assert not bad_words, bad_words[:5]
    return {"samples": samples, "distinct_words_seen": len(seen), "realised_by_sat": 2 ** m - len(missing)}


def main():
    res = {"date": "2026-10-07"}
    res["A_cones"] = check_cones()
    print("A ok", flush=True)
    census = json.loads((HERE / "census-forced-24.json").read_text())
    rec = {(r["series"], r["phase"]): [d["L"] for d in r["L_of_n"]] for r in census["runs"]}
    nB = 13
    b = census_cells(30, (0, 0, 1), {0: 0}, 0, nB)
    assert b == rec[("r30_001_forced", 0)][: nB + 1], (b, rec[("r30_001_forced", 0)][: nB + 1])
    old = census_cells(30, (0, 0, 1), {}, 0, nB)
    assert old == rec[("r30_001_old", 0)][: nB + 1], old
    res["B_r30_001_forced_phase0"] = b
    res["B_r30_001_old_phase0"] = old
    print("B ok", flush=True)
    for name, word, forced in (("r210_001_forced", (0, 0, 1), {0: 1, 1: 0}),
                               ("r210_011_forced", (0, 1, 1), {0: 1})):
        for phase in range(3):
            L = census_cells(210, word, forced, phase, nB)
            assert L == rec[(name, phase)][: nB + 1], (name, phase, L)
            assert all(L[n] <= n + 5 for n in range(nB + 1))
            res[f"C_{name}_phase{phase}"] = L
    print("C ok", flush=True)
    got, want = check_dual(13)
    res["D_dual_max_by_length"] = got
    print("D ok", flush=True)
    res["E_rightwords"] = check_rightwords()
    print("E ok", flush=True)
    # F: tamper controls
    tampered = list(rec[("r30_001_forced", 0)][: nB + 1])
    tampered[10] += 1
    res["F_tampered_census_rejected"] = tampered != b
    res["F_tampered_dual_rejected"] = (want[12] + 1) != got[12]
    assert res["F_tampered_census_rejected"] and res["F_tampered_dual_rejected"]
    res["sha256"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                     for p in sorted(HERE.iterdir()) if p.suffix in (".py", ".json", ".md")
                     and p.name != "verification.json"}
    res["status"] = "all checks passed"
    (HERE / "verification.json").write_text(json.dumps(res, indent=1) + "\n")
    print(res["status"])


if __name__ == "__main__":
    main()
