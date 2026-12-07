"""The 001 zero-tail dual restricted to the forced phase-zero parity d0 = 0.

Usage: PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with scipy python -B dual_forced.py [xcheck_len] [census_len]

With d0 = 0 only the branches 00 (block 4, prefix 222) and 01 (block 6, prefix 212)
of ../tp3-001-dual remain.  Since at most one of the four blocks is mapped to zero by
a generator word, the restricted dual D_F(u) is defined iff the unique zero-emitting
branch is 00 or 01, and then D_F(u) = D(u).

Computes:
  1. lifetime agreement: restricted dual lifetime of u equals the number of complete
     accepted phase-0 macros of the wall map under pins (phase 0 -> 0, phase 2 -> 1)
     from I(u) = S(J(u)), for every word u through xcheck_len;
  2. residual lifetime census on the language L (avoid 01, 11, 220) through census_len,
     with the unrestricted four-branch and the 011 values alongside;
  3. realized branch words (over {00,01}) of length 1..6 from L words through length 12;
  4. the tight-edge lexicographic closure (greedy) on the four branch-pair graphs;
  5. LP feasibility of an additive trigram-count rank that drops by at least one on every
     accepted transition followed by another accepted transition;
  6. the restricted successor language: L intersected with {222,212}{0,1,2}*.
Writes dual-forced-certificate.json.
"""
from __future__ import annotations

import json
import sys
import time
from collections import Counter
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "tp3-001-dual"))

from period3_011_zero_tail_dual import BRANCH_BLOCK, BRANCH_SECTION, word_action  # noqa: E402
from residual_001 import bad, language_state  # noqa: E402
from tp3_001_dual import (BLOCK, PREFIX, TRIGRAMS, build_graph, consumed_trigrams,  # noqa: E402
                          greedy, weight)

BLOCK_F = BLOCK[:2]
PREFIX_F = PREFIX[:2]
assert BLOCK_F == (4, 6) and PREFIX_F == ((2, 2, 2), (2, 1, 2))


def step(word, block, prefix):
    """Unique zero-emitting branch over all four 001 blocks; restricted to the given set."""
    for d, v in enumerate(block):
        out, sec = word_action(word, v)
        if out == 0:
            return d, prefix[d] + sec
    return None


def lifetime(word, block, prefix, cap=400):
    n = 0
    while n < cap:
        s = step(word, block, prefix)
        if s is None:
            return n
        word = s[1]
        n += 1
    return None


def h30(x, c):
    return (x >> 1) ^ (x | (x << 1)) ^ (c & (1 - (x & 1)))


def macro_count_forced(x, cap=400):
    pins = {0: 0, 2: 1}
    word = (0, 0, 1)
    t = 0
    while t < 3 * cap + 3:
        p = pins.get(t % 3)
        if p is not None and (x & 1) != p:
            return t // 3
        x = h30(x, word[t % 3])
        t += 1
    return None


def crosscheck(max_len):
    from period3_signature import signature
    rows = []
    cache = {}
    for n in range(max_len + 1):
        longest = -1
        for u in product(range(3), repeat=n):
            x = signature(tuple(reversed(u)))
            if x not in cache:
                cache[x] = macro_count_forced(x)
            a = cache[x]
            b = lifetime(u, BLOCK_F, PREFIX_F)
            if a != b:
                raise AssertionError(("lifetime mismatch", u, x, a, b))
            longest = max(longest, b)
        rows.append({"length": n, "words": 3 ** n, "max_macros": longest})
    return {"rows": rows, "distinct_signatures": len(cache)}


def residual_census(max_len):
    rows = []
    for n in range(max_len + 1):
        t0 = time.time()
        hist_f, words = Counter(), 0
        best = {"forced": (-1, ""), "four_branch": (-1, ""), "r011": (-1, "")}
        do_old = n <= 15
        for w in product(range(3), repeat=n):
            if bad(w):
                continue
            words += 1
            lf = lifetime(w, BLOCK_F, PREFIX_F)
            hist_f[lf] += 1
            if lf > best["forced"][0]:
                best["forced"] = (lf, "".join(map(str, w)))
            if do_old:
                lo = lifetime(w, BLOCK, PREFIX)
                if lo > best["four_branch"][0]:
                    best["four_branch"] = (lo, "".join(map(str, w)))
                l1 = lifetime(w, BRANCH_BLOCK, BRANCH_SECTION)
                if l1 > best["r011"][0]:
                    best["r011"] = (l1, "".join(map(str, w)))
        row = {"length": n, "words": words,
               "forced_max": best["forced"][0], "forced_witness": best["forced"][1],
               "forced_histogram": {str(k): hist_f[k] for k in sorted(hist_f)}}
        if do_old:
            row.update({"four_branch_max": best["four_branch"][0], "r011_max": best["r011"][0]})
        rows.append(row)
        print(n, words, row["forced_max"], row.get("four_branch_max"), row.get("r011_max"),
              f"{time.time() - t0:.1f}s", flush=True)
    return rows


def branch_words(max_len, horizon):
    realized = set()
    for n in range(max_len + 1):
        for w in product(range(3), repeat=n):
            if bad(w):
                continue
            hist, word = [], w
            for _ in range(horizon):
                s = step(word, BLOCK_F, PREFIX_F)
                if s is None:
                    break
                hist.append(s[0])
                word = s[1]
            if len(hist) == horizon:
                realized.add(tuple(hist))
    return len(realized), 2 ** horizon


def lex_closure():
    graphs = [build_graph(a, b, BLOCK_F, PREFIX_F) for a in range(2) for b in range(2)]
    initial = [len(g["states"]) for g in graphs]
    chosen, report, final = greedy(graphs)
    return {
        "graph_initial_states": initial,
        "lex_order": report,
        "final_equality_states": [len(g["states"]) for g in final],
        "final_consumed_trigrams": sorted("".join(map(str, f)) for f in consumed_trigrams(final)),
    }, graphs


def additive_rank_lp(graphs):
    """Trigram weights r with r . (count(D(u)) - count(u)) <= -1 on every two-accepted path.

    Potentials pi per graph state: pi(initial) = r[prefix trigram], pi(target) >= pi(source) +
    r . delta(edge), pi(terminal) <= -1.  Weights bounded in [-100, 100].
    """
    from scipy.optimize import linprog
    tri_index = {t: i for i, t in enumerate(TRIGRAMS)}
    nvar = len(TRIGRAMS)
    offsets = []
    for g in graphs:
        states = sorted(g["states"])
        offsets.append({s: nvar + i for i, s in enumerate(states)})
        nvar += len(states)
    A, b = [], []
    for g, off in zip(graphs, offsets):
        row = [0.0] * nvar
        row[off[g["initial"]]] = 1.0
        row[tri_index[g["prefix_trigram"]]] -= 1.0
        A.append(row); b.append(0.0)
        A.append([-v for v in row]); b.append(0.0)
        for s, outgoing in g["edges"].items():
            for t, it, ot in outgoing:
                row = [0.0] * nvar
                row[off[s]] += 1.0
                row[off[t]] -= 1.0
                if ot in tri_index:
                    row[tri_index[ot]] += 1.0
                if it in tri_index:
                    row[tri_index[it]] -= 1.0
                A.append(row); b.append(0.0)
        for s in g["terminals"]:
            row = [0.0] * nvar
            row[off[s]] = 1.0
            A.append(row); b.append(-1.0)
    bounds = [(0, 100)] * len(TRIGRAMS) + [(None, None)] * (nvar - len(TRIGRAMS))
    res = linprog([0.0] * nvar, A_ub=A, b_ub=b, bounds=bounds, method="highs")
    return {"feasible": bool(res.status == 0), "status": int(res.status), "message": res.message,
            "constraints": len(A), "variables": nvar,
            "weights": ({"".join(map(str, t)): round(res.x[i], 6) for i, t in enumerate(TRIGRAMS)}
                        if res.status == 0 else None)}


def main():
    xlen = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    clen = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    cert = {"date": "2026-10-07", "blocks": list(BLOCK_F), "prefixes": ["222", "212"]}
    cert["prefix_language_states"] = [language_state(p) for p in PREFIX_F]
    t0 = time.time()
    cert["lifetime_crosscheck"] = crosscheck(xlen)
    print("crosscheck", cert["lifetime_crosscheck"]["rows"][-1], f"{time.time() - t0:.0f}s", flush=True)
    lex, graphs = lex_closure()
    cert["lex_closure"] = lex
    print("lex", json.dumps(lex)[:600], flush=True)
    cert["additive_trigram_rank_lp"] = additive_rank_lp(graphs)
    print("lp", {k: v for k, v in cert["additive_trigram_rank_lp"].items() if k != "weights"}, flush=True)
    cert["branch_words"] = {str(h): branch_words(12, h) for h in range(1, 7)}
    print("branch words", cert["branch_words"], flush=True)
    cert["residual_census"] = residual_census(clen)
    (HERE / "dual-forced-certificate.json").write_text(json.dumps(cert, indent=1) + "\n")


if __name__ == "__main__":
    main()
