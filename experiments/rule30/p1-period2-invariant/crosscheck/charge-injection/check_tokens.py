#!/usr/bin/env python3
"""Independent checker for the corrected token set of charge inequality (12).

Second implementation, written without reading charge-injection/injection_tokens.py.
The cut is computed from the triangle recurrence directly, not from
psi_kernel.Endpoint.peek:

    T[u][-u-1] = e_u,  T[u][-u] = e_u XOR 3,  T[u][d+1] = CONE[T[u-1][d]][T[u][d]]

with cut_j(W Q) = T[n+j][n], n = |W|, e = W Q.  Column u is stored as a list
indexed by k = d + u + 1, truncated at d = n (nothing deeper feeds the cut).

Gate 1: (run, forced word) equals seam_history_inheritance.run for every hard-core
W with n <= 12 and both c.  Gate 2: min(m_2 - run) at n = 8..16 equals the values
recorded in charge-injection/injection_probe_n8-16.log.
"""
from __future__ import annotations

import json
import sys
import time
from itertools import product
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
P1 = HERE.parent.parent
sys.dont_write_bytecode = True

CONE = ((0, 1, 3, 2), (3, 2, 1, 0), (3, 2, 0, 1), (3, 2, 1, 0))


def next_column(prev: list[int] | None, e: int, cap: int, u: int) -> list[int]:
    """Column u of the triangle from column u-1; entries d = -u-1 .. min(u, cap)."""
    top = min(u, cap)
    col = [e, e ^ 3]
    if prev is None:
        return col
    for k in range(1, top + u + 1):
        col.append(CONE[prev[k - 1]][col[k]])
    return col


def columns(word: tuple[int, ...], cap: int, start: int = 0, prefix: list[list[int]] | None = None):
    cols = list(prefix[:start]) if prefix else []
    prev = cols[-1] if cols else None
    for u in range(start, len(word)):
        prev = next_column(prev, word[u], cap, u)
        cols.append(prev)
    return cols


def cell(cols: list[list[int]], u: int, d: int) -> int:
    return cols[u][d + u + 1]


def forced_run(W: tuple[int, ...], c: int, maxrows: int):
    """Wide-grammar forced run: (run, forced word, columns of W Q)."""
    n = len(W)
    cols = columns(W, n)
    Q: list[int] = []
    prev_symbol = W[-1]
    for _ in range(maxrows):
        hit = None
        for s in (1, 2):
            col = next_column(cols[-1], s, n, len(cols))
            if cell([*cols, col], len(cols), n) == c:
                hit = (s, col)
                break
        if hit is None:
            break
        s, col = hit
        if prev_symbol == 1 and s == 1:
            break
        Q.append(s)
        cols.append(col)
        prev_symbol = s
    return len(Q), tuple(Q), cols


def dependency_sets(W: tuple[int, ...], Q: tuple[int, ...], c: int, cols: list[list[int]]):
    """D_j = {i < n : flipping W_i changes T[n+j][n] with Q[:j+1] held fixed}."""
    n = len(W)
    run = len(Q)
    D = [set() for _ in range(run)]
    if run == 0:
        return D
    full = W + Q
    for i in range(n):
        flipped = full[:i] + (3 - full[i],) + full[i + 1:]
        fcols = columns(flipped, n, start=i, prefix=cols)
        for j in range(run):
            if cell(fcols, n + j, n) != c:
                D[j].add(i)
    return D


def max_matching(adj: list[list[int]], n_right: int) -> int:
    """Kuhn augmenting-path matching of left vertices 0..len(adj)-1 into 0..n_right-1."""
    match_right = [-1] * n_right

    def augment(u: int, seen: list[bool]) -> bool:
        for v in adj[u]:
            if seen[v]:
                continue
            seen[v] = True
            if match_right[v] == -1 or augment(match_right[v], seen):
                match_right[v] = u
                return True
        return False

    size = 0
    for u in range(len(adj)):
        if augment(u, [False] * n_right):
            size += 1
    return size


def analyse(args):
    W, c = args
    n = len(W)
    run, Q, cols = forced_run(W, c, n + 4)
    D = dependency_sets(W, Q, c, cols)
    twos = [i for i in range(n) if W[i] == 2]
    pairs = [i for i in range(n - 1) if W[i] == 2 and W[i + 1] == 2]
    adj2 = [[k for k, i in enumerate(twos) if i in D[j]] for j in range(run)]
    m2 = max_matching(adj2, len(twos))
    universal = 3 if c == 3 else 0
    n_tokens = len(twos) + len(pairs) + universal
    adj_f = []
    for j in range(run):
        row = list(adj2[j])
        row += [len(twos) + k for k, i in enumerate(pairs) if i in D[j] or i + 1 in D[j]]
        row += [len(twos) + len(pairs) + k for k in range(universal)]
        adj_f.append(row)
    m_factor = max_matching(adj_f, n_tokens)
    credit = universal if c == 3 else int(bool(pairs))
    return {
        "W": "".join(map(str, W)),
        "c": c,
        "run": run,
        "Q": "".join(map(str, Q)),
        "m_2": m2,
        "m_factor": m_factor,
        "n2": len(twos),
        "n22": len(pairs),
        "deficit_universal": m2 + credit - run,
        "deficit_factor": m_factor - run,
        "D": [sorted(d) for d in D],
    }


def hardcore(n: int):
    for W in product((1, 2), repeat=n):
        if all(not (W[i] == 1 and W[i + 1] == 1) for i in range(n - 1)):
            yield W


def gate1(log) -> None:
    sys.path.insert(0, str(P1))
    import seam_history_inheritance as shi

    checked = 0
    for n in range(1, 13):
        for W in hardcore(n):
            e = shi.Endpoint()
            for s in W:
                e.append(s)
            for c in (2, 3):
                ref = shi.run(e, W, n, c, "wide", n + 4)
                mine = forced_run(W, c, n + 4)[:2]
                if ref != mine:
                    log(f"GATE1 FAIL n={n} c={c} W={''.join(map(str, W))} ref={ref} mine={mine}")
                    raise SystemExit(1)
                checked += 1
    log(f"gate1: run and forced word agree with seam_history_inheritance.run on {checked} (W, c) pairs, n <= 12")


GATE2 = {2: {n: 0 for n in range(8, 17)},
         3: dict(zip(range(8, 17), [-1, -3, -1, 0, 0, 0, 0, 0, 0]))}


def main() -> None:
    log_path = HERE / "check_tokens_n8-18.log"
    json_path = HERE / "check_tokens_n17-18.json"
    lines: list[str] = []

    def log(msg: str) -> None:
        print(msg, flush=True)
        lines.append(msg)
        log_path.write_text("\n".join(lines) + "\n")

    log(f"check_tokens.py start {time.strftime('%Y-%m-%d %H:%M:%S')} CONE={CONE}")
    gate1(log)
    records = {17: [], 18: []}
    gate2_ok = True
    with Pool(3) as pool:
        for n in range(8, 19):
            words = list(hardcore(n))
            for c in (2, 3):
                t0 = time.time()
                results = pool.map(analyse, [(W, c) for W in words], chunksize=64)
                min_mr = min(r["m_2"] - r["run"] for r in results)
                min_u = min(r["deficit_universal"] for r in results)
                min_f = min(r["deficit_factor"] for r in results)
                arg_u = [r["W"] for r in results if r["deficit_universal"] == min_u]
                arg_f = [r["W"] for r in results if r["deficit_factor"] == min_f]
                short = [r for r in results if r["m_2"] < r["run"]]
                mean_D = sum(len(d) for r in results for d in r["D"]) / max(1, sum(r["run"] for r in results))
                log(f"n={n} c={c}: words={len(words)} min(m_2-run)={min_mr} "
                    f"min deficit_universal={min_u} argmin={arg_u[:6]}{'...' if len(arg_u) > 6 else ''} "
                    f"min deficit_factor={min_f} argmin={arg_f[:6]}{'...' if len(arg_f) > 6 else ''} "
                    f"words with m_2<run={len(short)} mean|D_j|={mean_D:.1f} "
                    f"maxrun={max(r['run'] for r in results)} {time.time() - t0:.1f}s")
                for r in short:
                    log(f"    m_2<run: W={r['W']} run={r['run']} Q={r['Q']} m_2={r['m_2']} "
                        f"m_factor={r['m_factor']} #2={r['n2']} n22={r['n22']} D={r['D']}")
                if n <= 16:
                    if min_mr == GATE2[c][n]:
                        log(f"    gate2 n={n} c={c}: min(m_2-run)={min_mr} matches injection_probe_n8-16.log")
                    else:
                        gate2_ok = False
                        log(f"    GATE2 FAIL n={n} c={c}: min(m_2-run)={min_mr} expected {GATE2[c][n]}")
                if n in records:
                    records[n].extend({k: r[k] for k in ("W", "c", "run", "m_2", "m_factor", "n2", "n22")}
                                      for r in results)
    json_path.write_text(json.dumps(records, indent=0))
    log(f"wrote {json_path.name}: {len(records[17])} records at n=17, {len(records[18])} at n=18")
    log(f"gate2 {'passed' if gate2_ok else 'FAILED'}; end {time.strftime('%Y-%m-%d %H:%M:%S')}")
    if not gate2_ok:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
