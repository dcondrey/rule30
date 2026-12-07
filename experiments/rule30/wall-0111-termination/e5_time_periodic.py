"""E5: infinite right rows with G^n(x) = x that visit H, found by extending time-periodic columns.

Usage: uv run --offline --no-project python -B e5_time_periodic.py [NMAX=10] [BUDGET=2000000] [NMIN=1]
Columns are q-bit words on Z_q (q = 4n), bit t = x_j(t). For consecutive columns a, b, c the rule is
b | c = s(b) ^ a with s(b)(t) = b(t+1); (a, b) is admissible iff b is a subset of r = s(b) ^ a, and
then c = (r & ~b) | F with F a subset of b. Column 0 is the drive 0111. For each n and each admissible
column 1 with x_1(t) = 1 at some t = 0 mod 4 (a bad sample, so the orbit visits H), a depth-first
search over column pairs looks for a repeated pair, which closes an infinite admissible sequence
(prefix columns, then a cycle). Writes e5_time_periodic.json with, per n, the first row found
(as the preperiod cells and the spatial period cells of x_j(0)) or the search status.
"""
import json
import sys

NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 10
BUDGET = int(sys.argv[2]) if len(sys.argv) > 2 else 2_000_000
sys.setrecursionlimit(100000)


def children(a, b, q):
    """All c with b | c = s(b) ^ a and (b, c) admissible (c subset of s(c) ^ b)."""
    full = (1 << q) - 1
    sb = ((b >> 1) | ((b & 1) << (q - 1))) & full
    r = sb ^ a
    if b & ~r & full:
        return []
    forced = r & ~b & full
    out = []

    def rec(t, c):
        if t == q:
            # wrap constraint between t = q-1 and t = 0
            if (c >> (q - 1)) & 1 and (c & 1) != 1 - ((b >> (q - 1)) & 1):
                return
            out.append(c)
            return
        opts = [(forced >> t) & 1] if not (b >> t) & 1 else [0, 1]
        for v in opts:
            if t > 0 and (c >> (t - 1)) & 1 and v != 1 - ((b >> (t - 1)) & 1):
                continue
            rec(t + 1, c | (v << t))

    rec(0, 0)
    out.sort(key=lambda c: bin(c).count("1"))
    return out


def drive(q):
    return sum(((0, 1, 1, 1)[t % 4]) << t for t in range(q))


def search(q, budget):
    a0 = drive(q)
    dead = set()
    stats = {"col1_candidates": 0, "col1_with_bad": 0, "nodes": 0}
    # column 1 candidates: all b with (a0, b) admissible, i.e. b subset of s(b) ^ a0
    cands = []

    def rec(t, b):
        if t == q:
            if (b >> (q - 1)) & 1 and (b & 1) != 1 - ((a0 >> (q - 1)) & 1):
                return
            cands.append(b)
            return
        for v in (0, 1):
            if t > 0 and (b >> (t - 1)) & 1 and v != 1 - ((a0 >> (t - 1)) & 1):
                continue
            rec(t + 1, b | (v << t))

    rec(0, 0)
    stats["col1_candidates"] = len(cands)
    bad = [b for b in cands if any((b >> t) & 1 for t in range(0, q, 4))]
    stats["col1_with_bad"] = len(bad)
    for b1 in bad:
        path, index = [(a0, b1)], {(a0, b1): 0}
        iters = [iter(children(a0, b1, q))]
        while iters:
            if stats["nodes"] >= budget:
                return None, stats, "budget"
            nxt = next(iters[-1], None)
            if nxt is None:
                done = path.pop()
                dead.add(done)
                del index[done]
                iters.pop()
                continue
            st = (path[-1][1], nxt)
            if st in index:
                cols = [p[0] for p in path] + [path[-1][1], nxt]
                return {"q": q, "cols": cols, "cycle_start": index[st] + 1}, stats, "found"
            if st in dead:
                continue
            stats["nodes"] += 1
            index[st] = len(path)
            path.append(st)
            iters.append(iter(children(st[0], st[1], q)))
    return None, stats, "exhausted"


out = {}
NMIN = int(sys.argv[3]) if len(sys.argv) > 3 else 1
OUT = "e5_time_periodic.json" if NMIN == 1 else "e5_time_periodic_from%d.json" % NMIN
for n in range(NMIN, NMAX + 1):
    q = 4 * n
    res, stats, status = search(q, BUDGET)
    rec = {"q": q, "status": status, **stats}
    if res:
        cols = res["cols"]
        cells = [(c & 1) for c in cols[1:]]  # x_j(0) for j = 1..
        cs = res["cycle_start"]
        rec["row_preperiod"] = "".join(map(str, cells[:cs - 1]))
        rec["row_period"] = "".join(map(str, cells[cs - 1:len(cells) - 1]))
        rec["columns"] = [format(c, "0%db" % q)[::-1] for c in cols]
    out[n] = rec
    print(n, status, stats, rec.get("row_preperiod"), rec.get("row_period"), flush=True)
    json.dump(out, open(OUT, "w"), indent=1)
