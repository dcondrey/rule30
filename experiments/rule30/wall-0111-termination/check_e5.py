"""Independent check of E5 for small n: greatest-fixed-point computation instead of depth-first search.

Usage: uv run --offline --no-project python -B check_e5.py [NMAX=5] [MODE=bad|all]
Columns are lists of q bits. From the drive column, every column-1 word admissible by the rule
x_1(t+1) = x_0(t) ^ (x_1(t) | x_2(t)) (checked cell by cell) is expanded breadth-first to the full set of
reachable column pairs; then pairs with no successor inside the set are removed until nothing changes.
An infinite row with G^n(x) = x and column 1 equal to w exists iff the pair (drive, w) survives.
MODE=bad keeps the column-1 words with a one at some t = 0 mod 4 (an H-visit); MODE=all keeps every
admissible word (sanity: the relay row P^infinity must appear). Writes check_e5_<MODE>.json.
"""
import itertools
import json
import sys

NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 5
MODE = sys.argv[2] if len(sys.argv) > 2 else "bad"


def nexts(a, b, q):
    """All columns c with b[(t+1)%q] == a[t] ^ (b[t] | c[t]) for all t (cyclic time)."""
    opts = []
    for t in range(q):
        need = b[(t + 1) % q] ^ a[t]
        if b[t]:
            if need != 1:
                return []
            opts.append((0, 1))
        else:
            opts.append((need,))
    return [c for c in itertools.product(*opts)]


def admissible(a, b, q):
    """(a, b) has at least one successor."""
    return all(not b[t] or (b[(t + 1) % q] ^ a[t]) == 1 for t in range(q))


out = {}
for n in range(1, NMAX + 1):
    q = 4 * n
    d = tuple((0, 1, 1, 1)[t % 4] for t in range(q))
    starts = [w for w in itertools.product((0, 1), repeat=q) if admissible(d, w, q)]
    if MODE == "bad":
        starts = [w for w in starts if any(w[t] for t in range(0, q, 4))]
    # successors of a pair (a, b) are pairs (b, c) that are themselves admissible
    seen, frontier, succ = set(), [(d, w) for w in starts], {}
    while frontier:
        nf = []
        for p in frontier:
            if p in seen:
                continue
            seen.add(p)
            s = [(p[1], c) for c in nexts(p[0], p[1], q) if admissible(p[1], c, q)]
            succ[p] = s
            nf.extend(s)
        frontier = nf
    alive = set(seen)
    changed = True
    while changed:
        changed = False
        for p in list(alive):
            if not any(s in alive for s in succ[p]):
                alive.discard(p); changed = True
    surv = [w for w in starts if (d, w) in alive]
    out[n] = {"q": q, "reachable_pairs": len(seen), "surviving_column1": ["".join(map(str, w)) for w in surv][:20],
              "n_surviving": len(surv)}
    print(n, len(seen), len(surv), out[n]["surviving_column1"][:4], flush=True)
json.dump(out, open("check_e5_%s.json" % MODE, "w"), indent=1)
