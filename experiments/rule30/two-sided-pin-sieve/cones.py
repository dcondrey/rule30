"""Step 1: right cones per open word and zero residue, by refutation.

Usage: PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with python-sat --with numpy python -B cones.py \
           [Tmax] [rule] [words.json|word,word,...] [out.json]

Right half-line, cells 1, 2, ...; cell 0 is the drive x_0(t) = w(t mod p), w the canonical (least) rotation,
started at phase 0.  x_1(T) depends on cells 1..T+1 of the row at time 0, all free, so a statement about it covers
every right row, finite or infinite.  For each zero time T <= Tmax of the drive:
  1. the empty row gives the only value a constant x_1(T) can take;
  2. 8192 random rows of densities 1/2, 1/8, 7/8 (bit-sliced simulation) discard most times;
  3. CaDiCaL on one formula of depth Tmax (truth-table clauses, one variable per cell) refutes x_1(T) = 1 - v.
UNSAT means x_1(T) = v for every right row; by the shift lemma x_1(T + jp) = v for every j >= 0.  The forced set
must be closed under T -> T + p, which is asserted.  A residue r modulo p is forced from the least forced T = r
mod p.  Moduli P = 2p, 3p are computed and add nothing, as they cannot for single-cell constancy (asserted).
Only times at which the pin reads x_1 are tested (g(c, 0) != g(c, 1)): the centre-zero times for Rules 30 and
210, every time for Rule 90.  Writes cones.json (or the named output).
"""
from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from pysat.solvers import Solver

from common import CNF, f, g

HERE = Path(__file__).resolve().parent
U = np.uint64


def table_np(rule):
    return [f(rule, l, c, r) for l in (0, 1) for c in (0, 1) for r in (0, 1)]


def apply_rule_np(rule, a, b, c):
    """Bit-sliced f(a, b, c) on uint64 arrays."""
    out = np.zeros_like(b)
    full = ~U(0)
    for l in (0, 1):
        for m in (0, 1):
            for r in (0, 1):
                if f(rule, l, m, r):
                    out |= (a if l else ~a) & (b if m else ~b) & (c if r else ~c)
    return out & full


def simulate_x1(rule, word, Tmax, K=128, seed=1):
    """Return (seen0, seen1) boolean arrays over T = 0..Tmax for random rows, and the empty-row x_1 values."""
    rng = np.random.default_rng(seed)
    W = Tmax + 3
    k3 = K // 3
    rows = rng.integers(0, 2 ** 63, size=(W, K), dtype=np.int64).astype(U) | (
        rng.integers(0, 2, size=(W, K), dtype=np.int64).astype(U) << U(63))
    sparse = rows.copy()
    for _ in range(2):
        sparse &= rng.integers(0, 2 ** 63, size=(W, K), dtype=np.int64).astype(U) << U(1)
    rows[:, :k3] = sparse[:, :k3]
    rows[:, k3:2 * k3] = ~sparse[:, k3:2 * k3]
    rows[0, :] = 0  # placeholder for the drive cell
    seen0 = np.zeros(Tmax + 1, bool)
    seen1 = np.zeros(Tmax + 1, bool)
    empty = np.zeros(W, np.uint8)
    ev = np.zeros(Tmax + 1, np.uint8)
    p = len(word)
    x = rows
    for T in range(Tmax + 1):
        x[0, :] = ~U(0) if word[T % p] == "1" else U(0)
        empty[0] = 1 if word[T % p] == "1" else 0
        col = x[1]
        seen1[T] = bool(np.any(col))
        seen0[T] = bool(np.any(~col))
        ev[T] = empty[1]
        nx = np.zeros_like(x)
        nx[1:W - 1] = apply_rule_np(rule, x[0:W - 2], x[1:W - 1], x[2:W])
        x = nx
        ne = np.zeros_like(empty)
        for i in range(1, W - 1):
            ne[i] = f(rule, int(empty[i - 1]), int(empty[i]), int(empty[i + 1]))
        empty = ne
    return seen0, seen1, ev


def cone_formula(rule, word, Tmax):
    """CNF of the right triangle; returns (clauses, x1 variable per time)."""
    cnf = CNF()
    p = len(word)
    cur = {i: cnf.new() for i in range(1, Tmax + 2)}
    x1 = {0: cur[1]}
    for t in range(Tmax):
        cur[0] = cnf.const(int(word[t % p]))
        nxt = {}
        for i in range(1, Tmax + 1 - t):
            nxt[i] = cnf.gate3(rule, cur[i - 1], cur[i], cur[i + 1])
        cur = nxt
        x1[t + 1] = cur[1]
    return cnf.clauses, x1


def analyse(args):
    rule, word, Tmax = args
    t0 = time.time()
    p = len(word)
    seen0, seen1, ev = simulate_x1(rule, word, Tmax)
    # times at which the pin reads x_1: g(c, 0) != g(c, 1) (the centre-zero times for Rules 30 and 210)
    sens = [i for i in range(p) if g(rule, int(word[i]), 0) != g(rule, int(word[i]), 1)]
    zero_times = [T for T in range(Tmax + 1) if T % p in sens]
    cands = [T for T in zero_times if not (seen0[T] and seen1[T])]
    forced = {}
    sat_calls = 0
    if cands:
        clauses, x1 = cone_formula(rule, word, Tmax)
        with Solver(name="cadical195", bootstrap_with=clauses) as s:
            for T in cands:
                v = int(ev[T])
                if (v == 1 and not seen1[T]) or (v == 0 and not seen0[T]):
                    raise AssertionError(f"empty row value {v} at T={T} not among random values for {word}")
                lit = x1[T] if v == 0 else -x1[T]  # assert the opposite value 1 - v
                sat_calls += 1
                if not s.solve(assumptions=[lit]):
                    forced[T] = v
    for T in forced:
        if T + p <= Tmax:
            assert forced.get(T + p) == forced[T], (word, T, "shift lemma closure violated")
    residues = {}
    for k in (1, 2, 3):
        P = k * p
        res = {}
        for r in range(P):
            if r % p not in sens:
                continue
            ts = [T for T in sorted(forced) if T % P == r]
            if ts:
                vals = {forced[T] for T in ts}
                assert len(vals) == 1
                res[str(r)] = {"depth": ts[0], "value": forced[ts[0]]}
            else:
                res[str(r)] = None
        residues[str(P)] = res
    n_forced_p = sum(1 for r in sens if residues[str(p)][str(r)] is not None)
    # modulus kp adds nothing for single-cell constancy (forced T implies forced T + p); checked here
    for k in (2, 3):
        assert sum(v is not None for v in residues[str(k * p)].values()) == k * n_forced_p, word
    full = bool(sens) and n_forced_p == len(sens)
    return {
        "word": word, "p": p, "rule": rule, "Tmax": Tmax,
        "sensitive_residues_mod_p": sens,
        "residues": {str(p): residues[str(p)]},
        "forced_times_count": len(forced),
        "forced_residues_mod_p": n_forced_p,
        "all_sensitive_residues_forced": full,
        "candidates_after_simulation": len(cands), "sat_calls": sat_calls,
        "seconds": round(time.time() - t0, 2),
    }


def main():
    Tmax = int(sys.argv[1]) if len(sys.argv) > 1 else 150
    rule = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    src = sys.argv[3] if len(sys.argv) > 3 else "open-words.json"
    out_path = HERE / (sys.argv[4] if len(sys.argv) > 4 else "cones.json")
    if src.endswith(".json"):
        words = json.loads((HERE / src).read_text())["open"]
    else:
        words = src.split(",")
    jobs = [(rule, w, Tmax) for w in sorted(words, key=lambda w: (-len(w), w))]
    res = {}
    t0 = time.time()
    with Pool(9) as pool:
        for r in pool.imap_unordered(analyse, jobs):
            res[r["word"]] = r
            if r["forced_times_count"]:
                print(r["word"], "forced mod p:", r["forced_residues_mod_p"], "/", len(r["sensitive_residues_mod_p"]),
                      "full", r["all_sensitive_residues_forced"], f"{r['seconds']}s", flush=True)
    summary = {
        "words": len(res),
        "with_any_forced_time": sum(1 for r in res.values() if r["forced_times_count"]),
        "fully_forced": sorted(w for w, r in res.items() if r["all_sensitive_residues_forced"]),
        "partial": sorted(w for w, r in res.items() if r["forced_times_count"] and not r["all_sensitive_residues_forced"]),
        "seconds": round(time.time() - t0, 1),
    }
    print(json.dumps(summary))
    out = {"date": "2026-10-07", "rule": rule, "Tmax": Tmax, "summary": summary,
           "words": {w: res[w] for w in sorted(res, key=lambda w: (len(w), w))}}
    out_path.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
