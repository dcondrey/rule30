#!/usr/bin/env python3
"""Lifetime census of the Rule 30 zero-tail duals on the residual language.

Mode ``exhaustive N``: every word of L with an admissible prefix, length <= N,
for both schedules; histogram of lifetimes, longest word per length, and the
minimal length m_k reaching lifetime k.  Mode ``search``: hill-climbing on
long random words of L_P for long lifetimes.  Writes ``census-<mode>.json``.
"""

from __future__ import annotations

import json
import sys
import time
from collections import Counter
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from tp3_dual import RULE30, Dual, in_L  # noqa: E402

L_TABLE = {1: (1, None, 2), 2: (1, 1, 3), 3: (None, 1, 3)}
PREFIXES = {(0, 1, 1): ((2, 0, 0), (2, 0, 2)), (0, 0, 1): ((2, 2, 2), (2, 1, 2), (2, 2, 1))}


def l_state(word):
    st = None
    for a in word:
        st = (1 if a in (0, 1) else 2) if st is None else L_TABLE[st][a]
        if st is None:
            return None
    return st


def residual_words(prefix, length):
    """All words prefix+v of total length ``length`` in L (DFS)."""
    st = l_state(prefix)
    word = list(prefix)
    out = []

    def rec(state, remaining):
        if remaining == 0:
            out.append(tuple(word))
            return
        for a, nxt in enumerate(L_TABLE[state]):
            if nxt is not None:
                word.append(a)
                rec(nxt, remaining - 1)
                word.pop()

    rec(st, length - len(prefix))
    return out


def exhaustive(max_len: int):
    result = {}
    for period, prefixes in PREFIXES.items():
        dual = Dual.build(RULE30, period)
        rows = []
        m_k = {}
        for n in range(3, max_len + 1):
            hist = Counter()
            longest = (-1, None)
            t0 = time.time()
            for p in prefixes:
                for w in residual_words(p, n):
                    life = dual.lifetime(w, 100_000)
                    hist[life] += 1
                    if life > longest[0]:
                        longest = (life, "".join(map(str, w)))
                    if life not in m_k:
                        m_k[life] = (n, "".join(map(str, w)))
            rows.append({"length": n, "words": sum(hist.values()),
                         "histogram": {str(k): v for k, v in sorted(hist.items())},
                         "longest": longest, "seconds": round(time.time() - t0, 1)})
            print("".join(map(str, period)), n, rows[-1]["words"], "max", longest, rows[-1]["seconds"], "s", flush=True)
        result["".join(map(str, period))] = {"rows": rows,
                                           "m_k": {str(k): v for k, v in sorted(m_k.items())}}
    return result


def random_word(rng: Random, prefix, length):
    st = l_state(prefix)
    w = list(prefix)
    while len(w) < length:
        opts = [a for a, nxt in enumerate(L_TABLE[st]) if nxt is not None]
        a = rng.choice(opts)
        w.append(a)
        st = L_TABLE[st][a]
    return tuple(w)


def mutate(rng: Random, w, prefix):
    for _ in range(50):
        v = list(w)
        i = rng.randrange(len(prefix), len(v))
        v[i] = rng.randrange(3)
        if rng.random() < 0.3:
            j = rng.randrange(len(prefix), len(v))
            v[j] = rng.randrange(3)
        v = tuple(v)
        if in_L(v):
            return v
    return w


def search(lengths, restarts: int, iters: int, seed: int = 7):
    rng = Random(seed)
    result = {}
    for period, prefixes in PREFIXES.items():
        dual = Dual.build(RULE30, period)
        rows = []
        for n in lengths:
            best = (-1, None)
            t0 = time.time()
            for _ in range(restarts):
                p = rng.choice(prefixes)
                w = random_word(rng, p, n)
                life = dual.lifetime(w, 100_000)
                for _ in range(iters):
                    v = mutate(rng, w, p)
                    lv = dual.lifetime(v, 100_000)
                    if lv >= life:
                        w, life = v, lv
                if life > best[0]:
                    best = (life, "".join(map(str, w)))
            rows.append({"length": n, "best": best, "seconds": round(time.time() - t0, 1)})
            print("".join(map(str, period)), "search", n, best, rows[-1]["seconds"], "s", flush=True)
        result["".join(map(str, period))] = rows
    return result


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "exhaustive":
        n = int(sys.argv[2])
        out = exhaustive(n)
    else:
        out = search([24, 30, 40, 60, 90, 120, 180], restarts=int(sys.argv[2]) if len(sys.argv) > 2 else 6,
                     iters=int(sys.argv[3]) if len(sys.argv) > 3 else 400)
    (HERE / f"census-{mode}.json").write_text(json.dumps(out, indent=1) + "\n")
