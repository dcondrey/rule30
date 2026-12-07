"""Certify a record of the trace language of A400892 (counts, minimal forbidden factors, words of the last length).

The language L is the set of words x(0,1), x(2,1), ..., x(2n-2,1) over all initial rows (see RESULTS.md).  L is
prefix-closed and suffix-closed.  Let F be the record's list of forbidden words and W its words of length N.

  combinatorics  Avoid(F)_m, the words of length m with no factor in F, built level by level, has the recorded
                 count for every m <= N, Avoid(F)_N = W, and every f in F has both proper factors in Avoid(F).
  witness        every w in W is realized: a SAT model gives an initial row, and plain integer simulation of
                 Rule 30 on that row returns w.  This proves |L_m| >= recorded count for every m <= N (the
                 length-m prefixes of W lie in L_m).  The SAT solver is not trusted, the simulation is.
  unsat          every f in F is unrealizable, decided by the chosen solver family on a freshly written encoding.
                 Then L_m is contained in Avoid(F)_m, so |L_m| <= recorded count.  Here the solver is trusted.

    uv run --with python-sat python certify.py RECORD.json PHASE [--solver glucose4] [--workers 10] [--max-len N]
"""
import argparse
import json
import sys
import time
from multiprocessing import Pool

from pysat.solvers import Solver

_cone = {}


def cone(m, solver_name):
    key = (m, solver_name)
    if key in _cone:
        return _cone[key]
    width = 2 * m - 1
    var = {}
    for t in range(2 * m - 1):
        for i in range(1, width - t + 1):
            var[t, i] = len(var) + 1
    clauses = []
    for t in range(2 * m - 2):
        for i in range(1, width - t):
            for left in (0, 1):
                if i == 1 and left != t % 2:
                    continue
                for centre in (0, 1):
                    for right in (0, 1):
                        out = left ^ (centre | right)
                        clause = [(-1 if centre else 1) * var[t, i], (-1 if right else 1) * var[t, i + 1]]
                        if i > 1:
                            clause.append((-1 if left else 1) * var[t, i - 1])
                        clause.append((1 if out else -1) * var[t + 1, i])
                        clauses.append(clause)
    _cone.clear()  # one cone per process at a time
    _cone[key] = (Solver(name=solver_name, bootstrap_with=clauses), var)
    return _cone[key]


def simulate_word(row_bits, n):
    """Plain integer Rule 30 on the half-line; bit j of x is cell j+1; returns the word as a string."""
    x, out = row_bits, []
    for t in range(2 * n - 1):
        if t % 2 == 0:
            out.append(str(x & 1))
        x = ((x << 1) | (t & 1)) ^ (x | (x >> 1))
    return "".join(out)


def witness_chunk(job):
    words, = job
    n = len(words[0])
    solver, var = cone(n, "cadical153")
    bad = []
    for w in words:
        a = [(1 if d == "1" else -1) * var[2 * k, 1] for k, d in enumerate(w)]
        if not solver.solve(assumptions=a):
            bad.append((w, "no model"))
            continue
        model = solver.get_model()
        row = sum(1 << (i - 1) for i in range(1, 2 * n) if model[var[0, i] - 1] > 0)
        if simulate_word(row, n) != w:
            bad.append((w, "simulation differs"))
    return len(words), bad


def unsat_chunk(job):
    words, solver_name = job
    m = len(words[0])
    solver, var = cone(m, solver_name)
    res = []
    t0 = time.time()
    for w in words:
        a = [(1 if d == "1" else -1) * var[2 * k, 1] for k, d in enumerate(w)]
        res.append((w, bool(solver.solve(assumptions=a))))
    return m, res, time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("record")
    ap.add_argument("phase", choices=["combinatorics", "witness", "unsat"])
    ap.add_argument("--solver", default="glucose4")
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--min-len", type=int, default=1)
    ap.add_argument("--max-len", type=int, default=0)
    ap.add_argument("--chunk", type=int, default=400)
    args = ap.parse_args()
    rec = json.load(open(args.record))
    counts, F, W = rec["counts"], rec["forbidden"], rec["words_last_length"]
    N = len(counts)
    if args.phase == "combinatorics":
        byfinal = {}
        for f in F:
            byfinal.setdefault(len(f), set()).add(f)
        level, ok = [""], True
        levels = {}
        for m in range(1, N + 1):
            level = [u + c for u in level for c in "01"
                     if not any(len(u + c) >= k and (u + c)[-k:] in fs for k, fs in byfinal.items())]
            levels[m] = set(level)
            if len(level) != counts[m - 1]:
                print("COUNT MISMATCH", m, len(level), counts[m - 1]); ok = False
        if levels[N] != set(W):
            print("LAST LEVEL DIFFERS"); ok = False
        for f in F:
            if len(f) > 1 and (f[1:] not in levels[len(f) - 1] or f[:-1] not in levels[len(f) - 1]):
                print("NOT MINIMAL", f); ok = False
        print(f"combinatorics: |F|={len(F)}, N={N}, Avoid(F) counts equal record at every length, Avoid(F)_N == W: {ok}")
        sys.exit(0 if ok else 1)
    t0 = time.time()
    with Pool(args.workers) as pool:
        if args.phase == "witness":
            jobs = [(W[i:i + args.chunk],) for i in range(0, len(W), args.chunk)]
            done, bad = 0, []
            for k, (n, b) in enumerate(pool.imap_unordered(witness_chunk, jobs), 1):
                done += n; bad += b
                if k % 20 == 0 or k == len(jobs):
                    print(f"witness {done}/{len(W)} bad {len(bad)} elapsed {time.time() - t0:.0f}s", flush=True)
            print(f"witness: {done} words, {len(bad)} failures; length-{N} words realized and re-simulated: {not bad}")
            sys.exit(0 if not bad else 1)
        jobs = []
        for m in sorted({len(f) for f in F}):
            if m < args.min_len or (args.max_len and m > args.max_len):
                continue
            ws = [f for f in F if len(f) == m]
            for i in range(0, len(ws), max(1, min(args.chunk, 8 if m > 40 else args.chunk))):
                jobs.append((ws[i:i + max(1, min(args.chunk, 8 if m > 40 else args.chunk))], args.solver))
        jobs.sort(key=lambda j: -len(j[0][0]))
        n_unsat, bad = 0, []
        for k, (m, res, secs) in enumerate(pool.imap_unordered(unsat_chunk, jobs), 1):
            for w, sat in res:
                if sat: bad.append(w)
                else: n_unsat += 1
            print(f"unsat[{args.solver}] chunk {k}/{len(jobs)} m={m} n={len(res)} {secs:.0f}s total {n_unsat} unsat, {len(bad)} sat, elapsed {time.time() - t0:.0f}s", flush=True)
        print(f"unsat[{args.solver}]: {n_unsat} unrealizable, {len(bad)} realizable (should be 0): {bad[:5]}")
        sys.exit(0 if not bad else 1)


if __name__ == "__main__":
    main()
