"""All Lemma-S strips of period exponent at most E, over every seed width at once, and their exact last event.

The diagonal cascade d_k(t+1) = d_k(t) XOR (d_(k-1)(t) OR d_(k-2)(t)), d_0 = 1, d_(-1) = 0, with d_k(0) the seed bit
x_(w-k)(0), is a two-register automaton on pairs of periodic sequences: the state (d_k, d_(k-1)) and a bit b give
(d_(k+1), d_k) with d_(k+1)(0) = b and period L or 2L, L = max of the parents' periods (powers of two).  A state at
depth k is the strip (A, B) = (d_(w-1), d_(w-2)) of a seed of width w = k + 1 (the bits chosen along the path).
Periods are non-decreasing in k, so the strips of exponent at most E are exactly the states reachable while every
period stays at most 2^E: a finite set R_E, enumerated here by breadth-first search.  For each strip the 0001 cone
is driven until family entry under the window condition of Lemma E (valid for any strip), giving its exact last
event.  E(e) = largest last event over strips of exact exponent e, over all widths.
Usage: uv run --no-project python bfs_exponent.py E [workers] [BLOCKS]   -> prints, writes bfs_exponent_E{E}.json
"""
import json, os, sys, time
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from exact_fw import Zs, LZ, D, step, drive


def minimal(seq):
    """minimal period representation of a periodic 0/1 tuple whose period is a power of two"""
    n = len(seq)
    while n > 1 and seq[:n // 2] == seq[n // 2:n]:
        seq = seq[:n // 2]; n //= 2
    return seq


def successor(a, b, bit, cap):
    """(d_k, d_(k-1)) = (a, b) -> (d_(k+1), d_k) with d_(k+1)(0) = bit, or None if the period would exceed cap"""
    L = max(len(a), len(b))
    s = [(a[t % len(a)] | b[t % len(b)]) for t in range(L)]
    sigma = sum(s) & 1
    P = 2 * L if sigma else L
    if P > cap: return None
    d = [bit]
    for t in range(P - 1):
        d.append(d[-1] ^ s[t % L])
    return (minimal(tuple(d)), a)


def member(row, avail):
    for pre0 in (0, 1):
        r = row
        if pre0:
            if r & 1: continue
            r >>= 1
        m = 0
        while LZ + 7 * m + pre0 + 4 <= avail:
            if (r & ((1 << LZ) - 1)) in Zs: return m
            if (r & 127) != D: break
            r >>= 7; m += 1
    return None


def cone(args):
    """strip-fed cone: returns (last_event, entry_block, events) for the strip (A, B) given as minimal-period tuples"""
    A, B, T = args
    pa, pb = len(A), len(B)
    row = A[0] | (B[0] << 1); last = -1; nev = 0
    for t in range(1, T + 1):
        row = (step(row, drive[(t - 1) % 4]) & ((1 << t) - 1)) | (A[t % pa] << t) | (B[t % pb] << (t + 1))
        if t % 4 == 0:
            if (row & 15) == 0b1110: last, nev = t // 4, nev + 1
            if member(row, t + 2) is not None: return last, t // 4, nev
    return last, -1, nev


def main():
    E = int(sys.argv[1]); workers = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    BLOCKS = int(sys.argv[3]) if len(sys.argv) > 3 else 1500
    cap = 1 << E
    start = ((1,), (0,))
    seen = {start: (0, ())}             # state -> (depth k, path bits); depth k means strip of a width-(k+1) seed
    frontier = [start]
    t0 = time.time()
    while frontier:
        nxt = []
        for st in frontier:
            k, path = seen[st]
            for bit in (0, 1):
                s2 = successor(st[0], st[1], bit, cap)
                if s2 is not None and s2 not in seen:
                    seen[s2] = (k + 1, path + (bit,)); nxt.append(s2)
        frontier = nxt
    states = [st for st in seen if st != start]          # exclude depth 0 (no seed: width 1 has strip (1,0) itself)
    states.append(start)
    print(f"E={E}: {len(states)} reachable strips (periods <= {cap}), BFS {time.time() - t0:.1f} s; max depth {max(v[0] for v in seen.values())}", flush=True)
    t0 = time.time()
    with Pool(workers) as pool:
        res = pool.map(cone, [(A, B, 4 * BLOCKS) for A, B in states], chunksize=64)
    print(f"  cones in {time.time() - t0:.0f} s", flush=True)
    out = {}
    by_e = {}
    for (A, B), (last, entry, nev) in zip(states, res):
        e = len(A).bit_length() - 1
        d = by_e.setdefault(e, dict(strips=0, never=0, max_last=-1, max_entry=-1, arg=None, min_width=None))
        d["strips"] += 1
        if entry < 0: d["never"] += 1
        if last > d["max_last"]:
            d["max_last"], d["arg"] = last, dict(A="".join(map(str, A)), B="".join(map(str, B)), width=seen[(A, B)][0] + 1, path="".join(map(str, seen[(A, B)][1])), entry=entry, events=nev)
        d["max_entry"] = max(d["max_entry"], entry)
    for e in sorted(by_e):
        d = by_e[e]
        a = d['arg'] or dict(entry=None, width=None, A='', B='')
        print(f"  exponent {e}: {d['strips']} strips, never entered {d['never']}, E({e}) = max last event {d['max_last']} (entry {a['entry']}, width {a['width']}, "
              f"A={a['A']} B={a['B']}), max entry over exponent {d['max_entry']}", flush=True)
    # F_E(w): largest last event over strips of exponent <= E whose least realising width is <= w (a lower bound on f(w),
    # equal to f(w) wherever the width maximum is attained at exponent <= E)
    per = sorted((seen[(A, B)][0] + 1, len(A).bit_length() - 1, last, entry) for (A, B), (last, entry, nev) in zip(states, res))
    F, best, wcur = {}, -1, 0
    for wd, e, last, entry in per:
        if wd != wcur:
            if wcur: F[wcur] = best
            wcur = wd
        best = max(best, last)
    F[wcur] = best
    print("  F_E(w) = max last event over strips of least width <= w: " + " ".join(f"{w}:{F[w]}" for w in sorted(F) if w <= 20 or F[w] != F.get(w - 1)), flush=True)
    import collections
    print("  strips by least width: " + " ".join(f"{w}:{c}" for w, c in sorted(collections.Counter(x[0] for x in per).items())), flush=True)
    json.dump(dict(E=E, states=len(states), blocks=BLOCKS, by_exponent={str(e): v for e, v in by_e.items()}, F={str(w): v for w, v in F.items()},
                   strips=[dict(w=wd, e=e, last=last, entry=entry) for wd, e, last, entry in per]), open(f"{HERE}/bfs_exponent_E{E}.json", "w"))


if __name__ == "__main__":
    main()
