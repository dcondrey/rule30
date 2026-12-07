"""Time-periodic infinite rows with a bad sample (exact search over column words).

A row whose whole trajectory has time period n = 4p is a sequence of cyclic column words
c_0 = drive^p, c_1, c_2, ... with c_(j-1)(t) = c_j(t+1) XOR (c_j(t) OR c_(j+1)(t)) for all t mod n.
Given (c_(j-1), c_j), c_(j+1) is forced where c_j(t) = 0 and free where c_j(t) = 1, which needs
c_(j-1)(t) XOR c_j(t+1) = 1 there. An infinite rightward chain exists from (c_0, c_1) iff a cycle
of pair-states is reachable; then every row on the orbit (column j at time t) is a genuine Rule 30
trajectory of the driven half-line (rule holds at every cell j >= 1), time-periodic, and it has
infinitely many bad samples iff c_1(4k) = 1 for some k.

Usage: periodic_rows.py PMAX. Writes periodic_rows.json: for each p, the number of bad c_1 words
admitting an infinite chain, and one explicit witness (columns up to the cycle, cycle length).
"""
import json
import sys
from pathlib import Path


def rot(w, n):  # w(t+1) as a word: bit t of result = bit t+1 of w
    return ((w >> 1) | ((w & 1) << (n - 1)))


def children(a, b, n):
    r = a ^ rot(b, n)
    if b & ~r & ((1 << n) - 1):
        return
    forced = r & ~b
    free = [t for t in range(n) if (b >> t) & 1]
    for m in range(1 << len(free)):
        c = forced
        for i, t in enumerate(free):
            if (m >> i) & 1:
                c |= 1 << t
        yield c


def find_cycle(a, b, n, limit):
    """Exact: BFS the pair-states reachable from (a, b), then peel sinks (Kahn); a cycle is
    reachable iff something survives. Returns (columns c_0..c_k ending in a repeated pair, #states)
    or (None, #states)."""
    parent = {(a, b): None}
    succ = {}
    queue = [(a, b)]
    while queue:
        nxt = []
        for s in queue:
            kids = [(s[1], c) for c in children(s[0], s[1], n)]
            succ[s] = kids
            for k in kids:
                if k not in parent:
                    parent[k] = s
                    nxt.append(k)
                    if len(parent) > limit:
                        return None, len(parent)
        queue = nxt
    outdeg = {s: len(k) for s, k in succ.items()}
    pred = {}
    for s, ks in succ.items():
        for k in ks:
            pred.setdefault(k, []).append(s)
    dead = [s for s, d in outdeg.items() if d == 0]
    alive = set(succ)
    while dead:
        s = dead.pop()
        alive.discard(s)
        for q in pred.get(s, []):
            outdeg[q] -= 1
            if outdeg[q] == 0:
                dead.append(q)
    if not alive:
        return None, len(parent)
    # walk inside the surviving set (every alive state has an alive successor) until a repeat
    s = next(iter(alive))
    # path from the root to s
    chain = []
    q = s
    while q is not None:
        chain.append(q); q = parent[q]
    chain.reverse()
    cols = [chain[0][0]] + [x[1] for x in chain]
    seen = {s}
    while True:
        s = next(k for k in succ[s] if k in alive)
        cols.append(s[1])
        if s in seen:
            return cols, len(parent)
        seen.add(s)


def verify(cols, n):
    for j in range(1, len(cols) - 1):
        a, b, c = cols[j - 1], cols[j], cols[j + 1]
        for t in range(n):
            bt = (b >> t) & 1; bt1 = (b >> ((t + 1) % n)) & 1
            assert ((a >> t) & 1) == bt1 ^ (bt | ((c >> t) & 1))
    return True


def main():
    PMAX = int(sys.argv[1]); out = {}
    for p in range(1, PMAX + 1):
        n = 4 * p
        drive = sum(1 << t for t in range(n) if t % 4)
        found = 0; tried = 0; wit = None; exhausted = 0
        for c1 in range(1 << n):
            if not any((c1 >> (4 * k)) & 1 for k in range(p)):
                continue
            # c1 must be compatible with the drive as its left neighbour: handled by children(drive, c1)
            ok = True
            r = drive ^ rot(c1, n)
            if c1 & ~r:
                continue
            tried += 1
            cols, nv = find_cycle(drive, c1, n, 200000)
            if cols:
                found += 1
                if wit is None:
                    assert verify(cols, n)
                    wit = dict(columns=cols, n=n)
            elif nv > 200000:
                exhausted += 1
        out[p] = dict(n=n, bad_c1_compatible=tried, with_infinite_chain=found, search_limit_hit=exhausted, witness=wit)
        print(p, out[p]["bad_c1_compatible"], found, exhausted, wit and wit["columns"][:12], flush=True)
    Path(__file__).with_suffix(".json").write_text(json.dumps(out) + "\n")


if __name__ == "__main__":
    main()
