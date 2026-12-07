"""Which phase-1 sample words e_k = x_2(3k) (k = k0..k0+m-1) do right rows realise under 001?

Usage: PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with python-sat python -B rightwords.py [k0] [m]

The left pin at phase 1 reads x_(-1)(3k+1) = 1 XOR x_1(3k+1) = 1 XOR e_k.  If every binary word
of length m occurs as (e_k0, ..., e_(k0+m-1)) for some right row, the right half adds no
constraint on the phase-1 parities beyond what the left-only analysis already allows,
at that window.  Each word is one SAT query over cells 1..3(k0+m-1)+3 (all free).
Writes rightwords.json.
"""
from __future__ import annotations

import json
import sys
from itertools import product
from pathlib import Path

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cascade import CNF  # noqa: E402


def main():
    k0 = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    m = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    word = (0, 0, 1)
    T = 3 * (k0 + m - 1)
    f = CNF()
    cur = {i: f.new() for i in range(1, T + 3)}
    samples = {}
    for t in range(T + 1):
        if t % 3 == 0 and t // 3 >= k0:
            samples[t // 3] = cur[2]
        if t == T:
            break
        cur[0] = f.const(word[t % 3])
        nxt = {}
        for i in range(1, T + 2 - t):
            nxt[i] = f.XOR(cur[i - 1], f.OR(cur[i], cur[i + 1]))
        cur = nxt
    keys = [samples[k] for k in range(k0, k0 + m)]
    missing = []
    with Solver(name="cd19", bootstrap_with=f.clauses) as s:
        for bits in product((0, 1), repeat=m):
            assumptions = [v if b else -v for v, b in zip(keys, bits)]
            if not s.solve(assumptions=assumptions):
                missing.append("".join(map(str, bits)))
    out = {"date": "2026-10-07", "k0": k0, "m": m, "words": 2 ** m, "unrealised": missing}
    (HERE / "rightwords.json").write_text(json.dumps(out, indent=1) + "\n")
    print(k0, m, "unrealised", len(missing), missing[:20])


if __name__ == "__main__":
    main()
