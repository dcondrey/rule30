"""Fast version of forced_even.py (drive 01, Rule 30, pin target). Rows as ints: bit (j-1) = x_-j.
For every odd prefix o of length P (zero after), force the even cells to depth D. Report: uniqueness,
merge depth of tails under a flip of o's first bit, number of distinct tails at depths 40..60, and
eventually periodic tails (period <= 8 over the last 32 cells). Writes forced_even_fast.json."""
import json, sys
from itertools import product

def step(row, drive):
    # x_-j for j>=1 at bit j-1; neighbour of x_-1 on the right is the drive
    left = row >> 1                              # x_-(j+1), held at bit j, moved to bit j-1
    right = (row << 1) | (drive & 1)             # x_-(j-1), held at bit j-2, moved to bit j-1; bit 0 is the drive
    return left ^ (row | right)

def forced_e(o_bits, D, v=1):
    row = 0
    for i, b in enumerate(o_bits, 1):
        if b: row |= 1 << (2 * i - 2)            # x_-(2i-1) at bit 2i-2
    e = []
    for m in range(D):
        hits = []
        for cand in (0, 1):
            r = row | (cand << (2 * m + 1))      # x_-(2m+2) at bit 2m+1
            ok = True; cur = r
            for t in range(2 * m + 2):
                if t % 2 == 0 and ((cur >> 1) & 1) ^ (cur & 1) != v: ok = False; break
                cur = step(cur, t % 2)
            if ok: hits.append(cand)
        if len(hits) != 1: return e, len(hits)
        e.append(hits[0]); row |= hits[0] << (2 * m + 1)
    return e, 1

def main():
    P, D = int(sys.argv[1]), int(sys.argv[2])
    res = {}; nonuniq = 0
    for o in product((0, 1), repeat=P):
        e, u = forced_e(o, D)
        if u != 1: nonuniq += 1
        res["".join(map(str, o))] = "".join(map(str, e))
    print("non-unique determinations:", nonuniq)
    # merge depth under first-bit flip
    merges = []
    for k, e in res.items():
        k2 = ("1" if k[0] == "0" else "0") + k[1:]; e2 = res[k2]
        m = next((i for i in range(len(e)) if e[i:] == e2[i:]), None)
        merges.append(m)
    nm = sum(1 for m in merges if m is None)
    print(f"first-bit flip: tails merge for {len(merges)-nm} of {len(merges)}; merge depth max {max(m for m in merges if m is not None) if nm < len(merges) else None}, never merge within depth {D}: {nm}")
    for d0 in (20, 30, 40, 50):
        print(f"distinct tails from depth {d0}: {len({e[d0:] for e in res.values()})} of {len(res)}")
    per = {}
    for k, e in res.items():
        tail = e[-32:]
        if len(tail) < 32: continue
        for p in range(1, 9):
            if all(tail[i] == tail[i + p] for i in range(32 - p)): per[k] = (p, tail[:p]); break
    print("eventually periodic tails (period<=8 over last 32):", len(per), "patterns:", sorted({v for v in per.values()}))
    json.dump(dict(res=res, periodic=per), open("forced_even_fast.json", "w"))

if __name__ == "__main__":
    main()
