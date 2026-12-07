"""Time-periodic orbits of the driven right half-line, as infinite paths in a finite graph.

A space-time pattern on columns x >= 0, P-periodic in time, with column 0 = the drive c,
obeys Rule 30 at column i >= 1 iff for every t (indices mod P)
    x_i(t+1) = x_(i-1)(t) XOR (x_i(t) OR x_(i+1)(t)).
Where x_i(t) = 1 this needs x_i(t+1) = NOT x_(i-1)(t) and leaves x_(i+1)(t) free; where
x_i(t) = 0 it fixes x_(i+1)(t) = x_i(t+1) XOR x_(i-1)(t). So the patterns are exactly the
infinite paths in the graph on consistent pairs (x_(i-1), x_i) of P-bit cyclic columns.
Such a pattern is the forward evolution of its time-0 row, an infinite right row R*, so
RHP(R*, c) has column 1 equal to the chosen x_1 at every time.

Search: for each phase of the word and each P (a multiple of the word's period), the pairs
(c, x_1) with x_1 = 1 at some zero time of c, kept if an infinite path starts there (the
greatest set of reachable pairs that each have a successor in the set). Writes orbits.json
with one witness per hit: the columns along a path to and around a cycle.
"""
import json, sys
from collections import deque


def consistent(a, b, P):
    for t in range(P):
        if (b >> t) & 1 and ((b >> ((t + 1) % P)) & 1) != 1 ^ ((a >> t) & 1):
            return False
    return True


def successors(a, b, P):
    base, free = 0, []
    for t in range(P):
        if (b >> t) & 1:
            free.append(t)
        else:
            base |= ((((b >> ((t + 1) % P)) & 1) ^ ((a >> t) & 1)) << t)
    out = []
    for m in range(1 << len(free)):
        d = base
        for k, t in enumerate(free):
            if (m >> k) & 1:
                d |= 1 << t
        if consistent(b, d, P):
            out.append(d)
    return out


def search(word, phase, P, max_nodes=5_000_000):
    p = len(word)
    c = sum(int(word[(t + phase) % p]) << t for t in range(P))
    zeros = [t for t in range(P) if not (c >> t) & 1]
    starts = [x for x in range(1 << P) if consistent(c, x, P) and any((x >> t) & 1 for t in zeros)]
    succ, seen, q = {}, set(), deque()
    for x in starts:
        seen.add((c, x)); q.append((c, x))
    while q:
        a, b = q.popleft()
        s = successors(a, b, P)
        succ[(a, b)] = [(b, d) for d in s]
        for n in succ[(a, b)]:
            if n not in seen:
                seen.add(n); q.append(n)
                if len(seen) > max_nodes:
                    return dict(word=word, phase=phase, P=P, status="node_limit", nodes=len(seen))
    alive = set(seen)
    changed = True
    while changed:
        changed = False
        for n in list(alive):
            if not any(m in alive for m in succ[n]):
                alive.discard(n); changed = True
    hits = [x for x in starts if (c, x) in alive]
    res = dict(word=word, phase=phase, P=P, status="done", nodes=len(seen), starts=len(starts),
               alive_starts=len(hits))
    if hits:
        x = min(hits, key=lambda v: bin(v).count("1"))
        path, node, pos = [c, x], (c, x), {}
        while node not in pos:
            pos[node] = len(path) - 2
            node = next(m for m in succ[node] if m in alive)
            path.append(node[1])
        res.update(x1=x, columns=path, cycle_start=pos[node], cycle_len=len(path) - 2 - pos[node])
    return res


if __name__ == "__main__":
    word = sys.argv[1]
    Ps = [int(v) for v in sys.argv[2].split(",")]
    out = []
    for P in Ps:
        for f in range(len(word)):
            r = search(word, f, P)
            out.append(r)
            print({k: r[k] for k in r if k not in ("columns",)}, flush=True)
    json.dump(out, open(f"orbits_{word}.json", "w"), indent=1)
