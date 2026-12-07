"""Independent check of E9 for small n by layered enumeration of column pairs (no SAT solver).

Usage: uv run --offline --no-project python -B check_e9.py [NMAX=5] [MMAX=30]
Layer 1 holds the pairs (drive, w) with w a column-1 word with a one at some t = 0 mod 4 that has a
successor; layer j+1 holds the pairs (b, c), c a successor of a pair (a, b) in layer j, checked cell by
cell against c_j(t+1) = c_(j-1)(t) XOR (c_j(t) OR c_(j+1)(t)). STRIP(n, M) is satisfiable iff layer M
contains a pair with a successor. Prints the least M with an empty layer-M successor set and writes
check_e9.json for comparison with e9_strip_sat.json.
"""
import itertools
import json
import sys

NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 5
MMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 30


def succ(a, b, q):
    opts = []
    for t in range(q):
        need = b[(t + 1) % q] ^ a[t]
        if b[t]:
            if need != 1:
                return []
            opts.append((0, 1))
        else:
            opts.append((need,))
    return list(itertools.product(*opts))


out = {}
for n in range(1, NMAX + 1):
    q = 4 * n
    d = tuple((0, 1, 1, 1)[t % 4] for t in range(q))
    layer = {(d, w) for w in itertools.product((0, 1), repeat=q) if any(w[t] for t in range(0, q, 4))}
    M_n = None
    for M in range(1, MMAX + 1):
        nxt = set()
        for a, b in layer:
            for c in succ(a, b, q):
                nxt.add((b, c))
        if not nxt:
            M_n = M
            break
        layer = nxt
    out[str(n)] = {"M_n": M_n}
    print(n, M_n, flush=True)
json.dump(out, open("check_e9.json", "w"), indent=1)
