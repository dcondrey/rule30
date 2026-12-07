#!/usr/bin/env python3
"""One-step absorption into the residual language and residual lifetimes.

Residual language R: words over {0,1,2} avoiding 01, 11 and 220.
(a) Exact regular check: every defined 001 dual successor D(u) lies in R.
(b) Exhaustive lifetime census of the 001 and 011 duals on R-words.

Writes ``residual-certificate.json`` in this directory.
"""

from __future__ import annotations

import json
import sys
from collections import Counter, deque
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

from period3_011_zero_tail_dual import BRANCH_BLOCK, BRANCH_SECTION, word_action  # noqa: E402
from tp3_001_dual import BLOCK, PREFIX, zero_transition  # noqa: E402

FORBIDDEN = ((0, 1), (1, 1), (2, 2, 0))


def bad(word) -> bool:
    for f in FORBIDDEN:
        n = len(f)
        if any(tuple(word[i:i + n]) == f for i in range(len(word) - n + 1)):
            return True
    return False


def _gen(symbol: int, value: int):
    out, sec = word_action((symbol,), value)
    return out, sec[0]


def absorption(block, prefix, require_zero: bool = True):
    """Search (q, last two outputs) for a forbidden output factor.

    Returns None if every defined successor avoids the forbidden factors,
    otherwise a shortest input word u with D(u) defined (if require_zero)
    whose successor contains one.
    """
    witnesses = []
    for branch, value in enumerate(block):
        pre = prefix[branch]
        if bad(pre):
            return {"branch": branch, "word": "", "reason": "prefix"}
        start = (value, pre[-2], pre[-1], False)
        parent = {start: None}
        queue = deque([start])
        while queue:
            node = queue.popleft()
            q, a, b, hit = node
            if hit and (q == 0 or not require_zero):
                word = []
                cur = node
                while parent[cur] is not None:
                    cur, sym = parent[cur]
                    word.append(sym)
                witnesses.append({"branch": branch, "word": "".join(map(str, reversed(word)))})
                break
            for sym in range(3):
                nq, e = _gen(sym, q)
                nhit = hit or (b, e) in FORBIDDEN[:2] or (a, b, e) == FORBIDDEN[2]
                nxt = (nq, b, e, nhit)
                if nxt not in parent:
                    parent[nxt] = (node, sym)
                    queue.append(nxt)
    return witnesses or None


def dual_lifetime(word, block, prefix, cap: int = 200):
    steps = 0
    while steps < cap:
        choices = [(d, prefix[d] + word_action(word, v)[1]) for d, v in enumerate(block)
                   if word_action(word, v)[0] == 0]
        if not choices:
            return steps
        assert len(choices) == 1
        word = choices[0][1]
        steps += 1
    return None


def residual_words(length: int):
    for w in product(range(3), repeat=length):
        if not bad(w):
            yield w


def census(block, prefix, max_length: int):
    rows = []
    for length in range(max_length + 1):
        hist = Counter()
        longest = (-1, None)
        for w in residual_words(length):
            life = dual_lifetime(w, block, prefix)
            hist[life] += 1
            if life is None or life > longest[0]:
                longest = (life if life is not None else 10**9, "".join(map(str, w)))
        rows.append({"length": length, "words": sum(hist.values()),
                     "histogram": {str(k): v for k, v in sorted(hist.items(), key=lambda x: (x[0] is None, x[0]))},
                     "longest": longest})
    return rows


SIGMA = (1, 1, 1, 1, 3, 2, 2, 2)


def language_state(word):
    """State of the L automaton after a nonempty legal word (1, 2 or 3)."""
    state = None
    for letter in word:
        if state is None:
            state = 1 if letter in (0, 1) else 2
            continue
        table = {1: (1, None, 2), 2: (1, 1, 3), 3: (None, 1, 3)}
        state = table[state][letter]
        if state is None:
            return None
    return state


def sigma_certificate(block, prefix):
    """The 011 absorption invariant: every prefix leaves state sigma(block)."""
    return [{"block": v, "prefix": "".join(map(str, p)), "prefix_state": language_state(p),
             "sigma": SIGMA[v], "match": language_state(p) == SIGMA[v]}
            for v, p in zip(block, prefix)]


def branch_histories(block, prefix, max_length: int, horizon: int):
    """Branch words of the first ``horizon`` accepted transitions realized from R."""
    realized = set()
    for length in range(max_length + 1):
        for w in residual_words(length):
            hist = []
            word = w
            for _ in range(horizon):
                step = [(d, prefix[d] + word_action(word, v)[1]) for d, v in enumerate(block)
                        if word_action(word, v)[0] == 0]
                if not step:
                    break
                hist.append(step[0][0])
                word = step[0][1]
            if len(hist) == horizon:
                realized.add(tuple(hist))
    return realized


def main() -> None:
    max_length = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    cert = {
        "forbidden": ["01", "11", "220"],
        "absorption_001_defined_successors": absorption(BLOCK, PREFIX, True),
        "absorption_001_without_zero_guard": absorption(BLOCK, PREFIX, False),
        "absorption_011_defined_successors": absorption(BRANCH_BLOCK, BRANCH_SECTION, True),
        "sigma_001": sigma_certificate(BLOCK, PREFIX),
        "sigma_011": sigma_certificate(BRANCH_BLOCK, BRANCH_SECTION),
        "branch_histories_001": {
            str(h): len(branch_histories(BLOCK, PREFIX, min(max_length, 12), h)) for h in (1, 2, 3, 4)
        },
        "census_001": census(BLOCK, PREFIX, max_length),
        "census_011": census(BRANCH_BLOCK, BRANCH_SECTION, max_length),
    }
    (HERE / "residual-certificate.json").write_text(json.dumps(cert, indent=1) + "\n")
    print("sigma_001", cert["sigma_001"])
    print("branch_histories_001", cert["branch_histories_001"])
    for key in ("absorption_001_defined_successors", "absorption_001_without_zero_guard",
                "absorption_011_defined_successors"):
        print(key, cert[key])
    for name in ("census_001", "census_011"):
        print(name)
        for row in cert[name]:
            print(" ", row["length"], row["words"], row["histogram"], row["longest"])


if __name__ == "__main__":
    main()
