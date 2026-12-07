"""Lemma-S strips of period exponent at most E, over every seed width, with strips encoded as integers.

Same automaton as bfs_exponent.py: the state (d_k, d_(k-1)) of the diagonal cascade
d_k(t+1) = d_k(t) XOR (d_(k-1)(t) OR d_(k-2)(t)), d_0 = 1, d_(-1) = 0, and a seed bit b = d_(k+1)(0) give
(d_(k+1), d_k).  Here each diagonal is stored as its W = 2^E-bit expansion (every period divides W), so a state is
one integer A | B << W | e_A << 2W | e_B << (2W + 4) with e the period exponents, and the successor is a handful of
big-integer operations: s = A OR B, its prefix XOR by shift doubling, d = b XOR (prefix XOR shifted by one).  The
minimal period of d is 2L (L = max parent period) when s has odd weight over L, else the period of s, found by
halving.  A successor whose period would exceed W is not generated; the BFS from (1, 0) therefore enumerates R_E
exactly as bfs_exponent.py does, and it counts the transitions on which the period decreases (none are expected:
periods are non-decreasing along the cascade).  Each strip's 0001 cone is then driven until family entry under the
window condition of Lemma E, exactly as in bfs_exponent.py, and the per-strip results are aggregated as a histogram
over (exponent, last event, entry block), with the largest last event per least width, instead of a per-strip list.
Usage: uv run --no-project python bfs_exponent_int.py E [workers] [BLOCKS] [out.json]
       -> prints, writes bfs_exponent_E{E}.json beside this file unless out.json is given
"""
import json, os, sys, time
from collections import Counter
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from exact_fw import Zs, LZ, D, step, drive

W = MW = T = None


def _init(E, blocks):
    global W, MW, T
    W = 1 << E; MW = (1 << W) - 1; T = 4 * blocks


def unpack(key):
    return key & MW, (key >> W) & MW, (key >> (2 * W)) & 15, (key >> (2 * W + 4)) & 15


def successor(key, bit):
    """(d_k, d_(k-1)) -> (d_(k+1), d_k) with d_(k+1)(0) = bit, or None if the period would exceed W"""
    A, B, ea, eb = unpack(key)
    L = 1 << (ea if ea > eb else eb)
    s = A | B
    sigma = (s & ((1 << L) - 1)).bit_count() & 1
    if sigma and L == W:
        return None
    px = s; sh = 1
    while sh < W:
        px ^= (px << sh) & MW; sh <<= 1
    d = ((px << 1) & MW) ^ (MW if bit else 0)
    p = L << 1 if sigma else L
    while p > 1:
        h = p >> 1
        if (d & ((1 << h) - 1)) != ((d >> h) & ((1 << h) - 1)):
            break
        p = h
    return d | (A << W) | ((p.bit_length() - 1) << (2 * W)) | (ea << (2 * W + 4))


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


def cone(key):
    """strip-fed cone: (last_event, entry_block, events) for the strip (A, B) of the state"""
    A = key & MW; B = (key >> W) & MW
    row = (A & 1) | ((B & 1) << 1); last = -1; nev = 0
    wm = W - 1
    for t in range(1, T + 1):
        tm = t & wm
        row = (step(row, drive[(t - 1) % 4]) & ((1 << t) - 1)) | (((A >> tm) & 1) << t) | (((B >> tm) & 1) << (t + 1))
        if t % 4 == 0:
            if (row & 15) == 0b1110: last, nev = t // 4, nev + 1
            if member(row, t + 2) is not None: return last, t // 4, nev
    return last, -1, nev


def work(chunk):
    hist = Counter(); best = {}; per_w = {}
    for key, w in chunk:
        last, entry, nev = cone(key)
        e = (key >> (2 * W)) & 15
        hist[(e, last, entry)] += 1
        if last >= per_w.get(w, -2): per_w[w] = last
        b = best.get(e)
        if b is None or last > b[0]:
            best[e] = (last, entry, nev, key, w)
    return hist, best, per_w


def bits(x, n):
    return "".join(str((x >> i) & 1) for i in range(n))


def main():
    E = int(sys.argv[1]); workers = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    BLOCKS = int(sys.argv[3]) if len(sys.argv) > 3 else 2000
    out = sys.argv[4] if len(sys.argv) > 4 else f"{HERE}/bfs_exponent_E{E}.json"
    _init(E, BLOCKS)
    start = MW                                  # d_0 = 1 (all ones, period 1), d_(-1) = 0
    seen = {start: 1}                           # key -> (1 << depth) | path bits; depth k = strip of a width-(k+1) seed
    frontier = [start]; depth = 0; drops = 0; levels = []
    t0 = time.time()
    while frontier:
        nxt = []
        for st in frontier:
            v = seen[st]; path = v ^ (1 << depth)
            ea = (st >> (2 * W)) & 15
            for bit in (0, 1):
                s2 = successor(st, bit)
                if s2 is None:
                    continue
                if ((s2 >> (2 * W)) & 15) < ea:
                    drops += 1
                if s2 not in seen:
                    seen[s2] = (1 << (depth + 1)) | path | (bit << depth); nxt.append(s2)
        levels.append(len(frontier)); frontier = nxt; depth += 1
        if depth % 20 == 0:
            print(f"  depth {depth}: {len(nxt)} new, {len(seen)} total, {time.time() - t0:.0f} s", flush=True)
    n = len(seen)
    print(f"E={E}: {n} reachable strips (periods <= {W}), BFS {time.time() - t0:.1f} s; max depth {len(levels) - 1}; "
          f"transitions with a period decrease: {drops}", flush=True)
    t0 = time.time()

    def chunks(size=4096):
        buf = []
        for k, v in seen.items():
            buf.append((k, v.bit_length()))     # width = depth + 1
            if len(buf) == size:
                yield buf; buf = []
        if buf: yield buf
    hist = Counter(); best = {}; per_w = {}; done = 0
    with Pool(workers, initializer=_init, initargs=(E, BLOCKS)) as pool:
        for h, b, pw in pool.imap_unordered(work, chunks(), chunksize=1):
            hist.update(h)
            for w, last in pw.items():
                if last >= per_w.get(w, -2): per_w[w] = last
            for e, x in b.items():
                if e not in best or x[0] > best[e][0]: best[e] = x
            done += sum(h.values())
            if done % (4096 * 256) == 0:
                print(f"  cones {done}/{n}, {time.time() - t0:.0f} s", flush=True)
    print(f"  cones in {time.time() - t0:.0f} s", flush=True)
    by_e = {}
    for (e, last, entry), c in hist.items():
        d = by_e.setdefault(e, dict(strips=0, never=0, max_last=-1, max_entry=-1, arg=None))
        d["strips"] += c
        if entry < 0: d["never"] += c
        d["max_last"] = max(d["max_last"], last); d["max_entry"] = max(d["max_entry"], entry)
    for e, (last, entry, nev, key, w) in best.items():
        A, B, ea, eb = unpack(key); v = seen[key]; k = v.bit_length() - 1
        by_e[e]["arg"] = dict(A=bits(A, 1 << ea), B=bits(B, 1 << eb), width=w, path=bits(v ^ (1 << k), k), entry=entry, events=nev)
    for e in sorted(by_e):
        d = by_e[e]; a = d["arg"]
        print(f"  exponent {e}: {d['strips']} strips, never entered {d['never']}, E({e}) = max last event {d['max_last']} "
              f"(entry {a['entry']}, width {a['width']}, A={a['A']} B={a['B']}), max entry over exponent {d['max_entry']}", flush=True)
    F, best_last = {}, -1
    for w in sorted(per_w):
        best_last = max(best_last, per_w[w]); F[w] = best_last
    print("  F_E(w) = max last event over strips of least width <= w: " + " ".join(f"{w}:{F[w]}" for w in sorted(F) if w <= 20 or F[w] != F.get(w - 1)), flush=True)
    print("  strips by least width: " + " ".join(f"{k + 1}:{c}" for k, c in enumerate(levels)), flush=True)
    json.dump(dict(E=E, states=n, blocks=BLOCKS, period_drops=drops, by_exponent={str(e): v for e, v in sorted(by_e.items())},
                   F={str(w): v for w, v in F.items()}, strips_by_width={str(k + 1): c for k, c in enumerate(levels)},
                   hist=sorted([e, last, entry, c] for (e, last, entry), c in hist.items())), open(out, "w"))


if __name__ == "__main__":
    main()
