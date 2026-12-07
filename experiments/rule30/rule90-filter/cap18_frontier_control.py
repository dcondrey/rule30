"""Auxiliary Z-frontier for every rule p XOR g(q,r) in the control family.

The Rule 30 frontier (Rule30SurvivalBridge.lean, RESULTS-variable-length-episode-composition.md
section 1) is the reading of a left-finite space-time diagram along two adjacent diagonals,
a_k(n) = x(q+1+n+k, -(p+n-k)), b_k(n) = x(q+n+k, -(p+n-k)), so each scan step is the rule at one
cell and the guard is the rule at the single cell (T0+2n+1, -1) under an alternating centre.
Substituting g for OR in that dictionary gives, for any g with g(1,0) = g(1,1) = c1:

    scan:   v' = v XOR g(alpha, b),  u' = u XOR g(v', a),  memory (u', v', a), start (0,0,0)
    guard:  b_new = v XOR g(alpha, 1);  passes iff u XOR g(b_new, 0) = c1;  append (c1, b_new)

For Rule 30 (c1 = 1, g(q,0) = q) this is the Lean Z: pass iff u = v, append (1, 1 XOR v).
For Rule 210 (c1 = 0, g(q,0) = 0) it is: pass iff u = 0, append (0, v XOR NOT alpha).
Rules 90 and 150 have g(1,0) != g(1,1): the centre condition c_{t+1} = 0 given c_t = 1 then
involves x(t,+1), so no left-only frontier guard exists and no analogue is constructed.

Checks performed: the generic Z at g = OR agrees with aperiodic_mortality_audit.step on every
word of length <= 7; the dictionary is verified on random left-finite rows for Rule 30 and Rule
210; lifetimes and longest no-repeat runs of every legal Rule 210 frontier of small length are
censused; finite rows whose centre alternates from time zero are searched exhaustively for all
four rules.
"""
import argparse
import importlib.util
import json
import random
import sys
import time
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
G = {30: {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 1},
     210: {(0, 0): 0, (0, 1): 1, (1, 0): 0, (1, 1): 0},
     90: {(0, 0): 0, (0, 1): 1, (1, 0): 0, (1, 1): 1},
     150: {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 0}}


def has_left_guard(g):
    return g[(1, 0)] == g[(1, 1)]


def zstep(word, g):
    """Generic Z on a word of symbols 2a+b. Returns (new word, scalar) or None."""
    c1 = g[(1, 0)]
    u = v = alpha = 0
    out = []
    for s in word:
        a, b = s >> 1, s & 1
        v ^= g[(alpha, b)]
        u ^= g[(v, a)]
        out.append(2 * u + v)
        alpha = a
    b_new = v ^ g[(alpha, 1)]
    if (u ^ g[(b_new, 0)]) != c1:
        return None
    return tuple(out + [2 * c1 + b_new]), 1 ^ b_new


def run(word, g, cap):
    tape = []
    w = tuple(word)
    while len(tape) < cap:
        r = zstep(w, g)
        if r is None:
            return len(tape), tape, False
        w, s = r
        tape.append(s)
    return len(tape), tape, True


def repeats(tape):
    return sum(a == b for a, b in zip(tape, tape[1:]))


def evolve(row, g, steps, width):
    """Exact finite-support evolution. row: dict pos->bit. Returns list of rows (dicts)."""
    rows = [dict(row)]
    lo = min(row) - 1
    hi = max(row) + 1
    cur = dict(row)
    for _ in range(steps):
        nxt = {}
        for i in range(lo, hi + 1):
            val = cur.get(i - 1, 0) ^ g[(cur.get(i, 0), cur.get(i + 1, 0))]
            if val:
                nxt[i] = 1
        cur = nxt
        rows.append(cur)
        lo -= 1
        hi += 1
    return rows


def dictionary_check(rule, trials, seed):
    """Random left-finite rows with alternating centre: read w_n along the diagonals and check
    w_{n+1} = Z(w_n) with the guard passing, exactly as Rule30AlternatingTraceBridge.lean states."""
    g = G[rule]
    rng = random.Random(seed)
    steps = 60
    stats = dict(rows=0, rows_with_alternation=0, frontier_steps_checked=0, legal_failures=0,
                 step_mismatches=0, guard_failures=0, parity_even=0, parity_odd=0, max_n=0)
    for _ in range(trials):
        support = rng.randint(1, 9)
        left = -rng.randint(1, 9)
        row = {left + i: rng.randint(0, 1) for i in range(support)}
        row[left] = 1
        rows = evolve(row, g, steps, None)
        stats['rows'] += 1
        d = -left
        c = [r.get(0, 0) for r in rows]
        # choose T0 with c_T0 = 0 and at least one alternation after it
        found = False
        for T0 in range(0, 20):
            if T0 < 1 or c[T0 - 1] != 1 or c[T0] != 0 or c[T0 + 1] != 1:
                continue  # the birth symbol after update n reads c_{T0+2n-1} = 1, so n = 0 needs c_{T0-1} = 1
            p = (d + T0) // 2
            q = T0 - p - 1
            if q < 0 or p < 1:
                continue
            # number of n with alternation through T0+2n+2
            nmax = -1
            t = T0
            while t + 2 < steps and c[t + 1] == 1 - c[t] and c[t + 2] == c[t]:
                t += 2
                nmax += 1
            # alternation through T0+2n+2 holds for n <= nmax
            if nmax < 0:
                continue
            found = True
            stats['parity_even' if (d + T0) % 2 == 0 else 'parity_odd'] += 1
            def read(n):
                return tuple(2 * rows[q + 1 + n + k].get(-(p + n - k), 0) + rows[q + n + k].get(-(p + n - k), 0)
                             for k in range(p + n))
            for n in range(0, nmax + 1):
                w = read(n)
                if not w or w[0] not in legal_origins(g):
                    stats['legal_failures'] += 1
                r = zstep(w, g)
                stats['frontier_steps_checked'] += 1
                if r is None:
                    stats['guard_failures'] += 1
                    continue
                if r[0] != read(n + 1):
                    stats['step_mismatches'] += 1
                stats['max_n'] = max(stats['max_n'], n)
            break
        if found:
            stats['rows_with_alternation'] += 1
    return stats


def legal_origins(g):
    """Even parity of d+T0 puts the front cell at index 0: symbol (1,0) = 2. Odd parity puts the
    front cell at b_0 and the cell to its right, 0 XOR g(1,.) = c1, at a_0: symbol 2*c1+1."""
    return (2, 2 * g[(1, 0)] + 1)


def lifetime_census(rule, max_len, cap, first):
    g = G[rule]
    out = {}
    for L in range(1, max_len + 1):
        best_n = best_d = best_run = 0
        n_immortal = 0
        hist = {}
        count = 0
        for rest in product(range(4), repeat=L - 1):
            for f in first:
                w = (f,) + rest
                count += 1
                N, tape, alive = run(w, g, cap)
                D = repeats(tape)
                if alive:
                    n_immortal += 1
                best_n = max(best_n, N)
                best_d = max(best_d, D)
                # longest no-repeat (alternating) prefix run
                k = 1 if tape else 0
                while k < len(tape) and tape[k] != tape[k - 1]:
                    k += 1
                best_run = max(best_run, k)
                hist[N] = hist.get(N, 0) + 1
        out[L] = dict(frontiers=count, max_N=best_n, max_D=best_d, max_no_repeat_run=best_run,
                      survive_cap=n_immortal, lifetime_histogram={str(k): v for k, v in sorted(hist.items())})
    return out


def alternating_row_search(rule, max_half_width, steps):
    """Exhaustive search of rows with support in [-w, w] for a centre trace 0,1,0,1,... or
    1,0,1,0,... through `steps` steps (nonconstant period two from time zero). Rows are filtered
    step by step; only survivors are advanced. Vectorised over rows with numpy."""
    import numpy as np
    g = G[rule]
    table = np.zeros((2, 2, 2), dtype=np.uint8)
    for p_ in (0, 1):
        for q_ in (0, 1):
            for r_ in (0, 1):
                table[p_, q_, r_] = p_ ^ g[(q_, r_)]
    res = {}
    for w in range(1, max_half_width + 1):
        ncell = 2 * w + 1
        n = 1 << ncell
        idx = np.arange(n, dtype=np.int64)
        rows = ((idx[:, None] >> np.arange(ncell)) & 1).astype(np.uint8)
        rows = rows[1:]  # drop the zero row
        pad = steps + 1
        width = ncell + 2 * pad
        cur = np.zeros((rows.shape[0], width), dtype=np.uint8)
        cur[:, pad:pad + ncell] = rows
        centre = pad + w
        c0 = cur[:, centre].copy()
        alive = np.ones(cur.shape[0], dtype=bool)
        survivors_by_t = []
        for t in range(1, steps + 1):
            nxt = np.zeros_like(cur)
            nxt[:, 1:-1] = table[cur[:, :-2], cur[:, 1:-1], cur[:, 2:]]
            cur = nxt
            want = c0 ^ (t & 1)
            alive &= cur[:, centre] == want
            survivors_by_t.append(int(alive.sum()))
            if not alive.any():
                break
            # compress
            keep = np.nonzero(alive)[0]
            if len(keep) < cur.shape[0]:
                cur = cur[keep]
                c0 = c0[keep]
                rows = rows[keep]
                alive = alive[keep]
        witnesses = ["".join(map(str, r)) for r in rows[:5]] if alive.any() else []
        res[w] = dict(rows=int(n - 1), survivors_by_step=survivors_by_t,
                      last_step_with_survivor=len(survivors_by_t) if alive.any() else
                      (max([i + 1 for i, s in enumerate(survivors_by_t) if s > 0], default=0)),
                      alive_after_all_steps=int(alive.sum()), witnesses=witnesses)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--max-len', type=int, default=9)
    ap.add_argument('--cap', type=int, default=200)
    ap.add_argument('--trials', type=int, default=4000)
    ap.add_argument('--half-width', type=int, default=9)
    ap.add_argument('--alt-steps', type=int, default=40)
    ap.add_argument('--output', type=Path, default=HERE / 'cap18_frontier_control.json')
    args = ap.parse_args()
    t0 = time.monotonic()
    result = {'date': '2026-09-29', 'g': {str(k): {f'{q}{r}': v for (q, r), v in g.items()} for k, g in G.items()},
              'left_guard_exists': {str(k): has_left_guard(g) for k, g in G.items()}}

    # 1. Generic Z at g = OR equals the repository's Rule 30 step on every word of length <= 7.
    spec = importlib.util.spec_from_file_location('ama', ROOT / 'experiments/rule30/aperiodic_mortality_audit.py')
    ama = importlib.util.module_from_spec(spec)
    sys.argv = [sys.argv[0]]
    spec.loader.exec_module(ama)
    mism = 0
    total = 0
    for L in range(1, 8):
        for w in product(range(4), repeat=L):
            total += 1
            a = ama.step(w)
            b = zstep(w, G[30])
            if (a is None) != (b is None) or (a is not None and (tuple(a[0]), a[1]) != b):
                mism += 1
    result['rule30_generic_equals_repository_step'] = dict(words=total, mismatches=mism)

    # 2. Dictionary check on random left-finite rows, Rule 30 and Rule 210.
    result['dictionary_check'] = {str(r): dictionary_check(r, args.trials, seed=r) for r in (30, 210)}

    # 3. Lifetime census of Rule 210 legal frontiers by origin symbol, and Rule 30 for comparison.
    result['legal_origins'] = {str(r): legal_origins(G[r]) for r in (30, 210)}
    result['lifetime_census'] = {
        '210_origin_2': lifetime_census(210, args.max_len, args.cap, [2]),
        '210_origin_1': lifetime_census(210, min(args.max_len, 8), args.cap, [1]),
        '210_origin_3_not_legal': lifetime_census(210, min(args.max_len, 7), args.cap, [3]),
        '30_origins_2_3': lifetime_census(30, min(args.max_len, 8), args.cap, [2, 3])}

    # 4. Exhaustive search for finite rows with an alternating centre from time zero.
    result['alternating_row_search'] = {str(r): alternating_row_search(r, args.half_width, args.alt_steps)
                                        for r in (30, 210, 90, 150)}
    result['seconds'] = round(time.monotonic() - t0, 1)
    args.output.write_text(json.dumps(result, indent=1))
    print(json.dumps({k: v for k, v in result.items() if k not in ('lifetime_census', 'alternating_row_search')}, indent=1))
    for key, cen in result['lifetime_census'].items():
        print(key, {L: (d['max_N'], d['max_D'], d['max_no_repeat_run'], d['survive_cap']) for L, d in cen.items()})
    for r, s in result['alternating_row_search'].items():
        print('rule', r, {w: (d['last_step_with_survivor'], d['alive_after_all_steps']) for w, d in s.items()})
    print('seconds', result['seconds'])


if __name__ == '__main__':
    main()
