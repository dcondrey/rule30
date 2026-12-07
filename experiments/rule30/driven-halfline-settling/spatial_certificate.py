"""A settling certificate with the exterior constrained by spatial consistency.

The free-exterior automaton of settling_certificate.py lets the cell beyond the
window take either value at every step, with no regard for whether any row of the
half-line realises that choice.  It is therefore far too loose: it admits label-1
behaviour that the measured dynamics never shows.

The constraint it discards is that the exterior cell is the last cell of the
window one position to the right, and that window is itself a window of the same
row.  Writing a window as the cells at positions pos..pos+j-1, two overlap
conditions hold for every row, finite or infinite:

  right:  the window at pos+1 has its low j-1 cells equal to this window's high
          j-1 cells, and its top cell is this window's exterior;
  left:   the window at pos-1 has its high j-1 cells equal to this window's low
          j-1 cells, and its low cell is this window's left input.

So the admissible (left, exterior) pairs for a window are those realised by
admissible neighbouring windows.  Boundary windows at pos = 1 take their left
input from the drive instead, and their right neighbour is interior.

Iterating the pair of sets (boundary windows, interior windows) forward from
"everything" gives a decreasing sequence, since an image can only shrink; it is
eventually periodic in the drive phase.  If every window of the periodic part
carries one Z-label, the Z-trace of every right row is eventually that label word
repeated, which is a settling certificate uniform in the row.
"""
from __future__ import annotations
import argparse, json, time

TABLE = {30: lambda p, q, r: p ^ (q | r),
         90: lambda p, q, r: p ^ r,
         210: lambda p, q, r: p ^ ((1 - q) & r)}


def step_window(b, j, left, ext, f):
    """One update of a window, given its left input and its exterior cell."""
    out = 0
    for i in range(j):
        l = left if i == 0 else (b >> (i - 1)) & 1
        m = (b >> i) & 1
        r = ext if i == j - 1 else (b >> (i + 1)) & 1
        if f(l, m, r):
            out |= 1 << i
    return out


def overlaps(S, j):
    """right[v] = top cells of windows whose low j-1 cells are v;
       left[v]  = low cells of windows whose high j-1 cells are v."""
    M = (1 << (j - 1)) - 1
    right, left = {}, {}
    for b in S:
        right.setdefault(b & M, set()).add(b >> (j - 1))
        left.setdefault(b >> 1, set()).add(b & 1)
    return right, left


def advance(B, I, c, j, f):
    """One step of the drive: new boundary and interior sets."""
    rightI, _ = overlaps(I, j)
    _, leftBI = overlaps(B | I, j)
    M = (1 << (j - 1)) - 1
    nB = set()
    for b in B:
        for e in rightI.get(b >> 1, ()):
            nB.add(step_window(b, j, c, e, f))
    nI = set()
    for u in I:
        exts = rightI.get(u >> 1, ())
        lefts = leftBI.get(u & M, ())
        for l in lefts:
            for e in exts:
                nI.add(step_window(u, j, l, e, f))
    return nB, nI


def label(b, j, ww, ph, f, B, I):
    """Z-label of one drive period from boundary window b, over admissible paths."""
    p = len(ww)
    frontier = {(b, ())}
    curB, curI = B, I
    labels = set()
    for k in range(p):
        c = ww[(ph + k) % p]
        rightI, _ = overlaps(curI, j)
        nxt = set()
        for cur, lab in frontier:
            l2 = lab + ((cur & 1,) if c == 0 else ())
            for e in rightI.get(cur >> 1, ()):
                nxt.add((step_window(cur, j, c, e, f), l2))
        frontier = nxt
        curB, curI = advance(curB, curI, c, j, f)
    for _, lab in frontier:
        labels.add(lab)
    return labels


def run(ww, rule, j, maxsteps=4000):
    f = TABLE[rule]
    p = len(ww)
    B = set(range(1 << j))
    I = set(range(1 << j))
    seen, hist = {}, []
    for t in range(maxsteps):
        key = (frozenset(B), frozenset(I), t % p)
        if key in seen:
            start = seen[key]
            return hist[start:], t - start, start
        seen[key] = t
        hist.append((frozenset(B), frozenset(I), t % p))
        B, I = advance(B, I, ww[t % p], j, f)
        if not B or not I:
            return None, None, t
    return None, None, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--words", default="0111,0011,0001")
    ap.add_argument("--js", default="6,8,10")
    ap.add_argument("--rules", default="30,210,90")
    ap.add_argument("--json", default="spatial-certificate.json")
    a = ap.parse_args()
    rows = []
    t0 = time.time()
    for rule in [int(x) for x in a.rules.split(",")]:
        f = TABLE[rule]
        for w in a.words.split(","):
            ww = tuple(int(c) for c in w)
            for j in [int(x) for x in a.js.split(",")]:
                cyc, clen, onset = run(ww, rule, j)
                if cyc is None:
                    print(f"rule {rule} w={w} j={j}: no cycle / empty")
                    continue
                B0, I0, ph = cyc[0]
                labs = set()
                for b in B0:
                    labs |= label(b, j, ww, ph, f, set(B0), set(I0))
                rec = {"rule": rule, "w": w, "j": j, "onset": onset,
                       "cycle_len": clen, "boundary_windows": len(B0),
                       "interior_windows": len(I0),
                       "labels": sorted("".join(map(str, l)) for l in labs),
                       "certified": len(labs) == 1}
                rows.append(rec)
                print(f"rule {rule:3d} w={w} j={j:2d}: onset {onset:4d} cycle "
                      f"{clen}  boundary {len(B0):6d} interior {len(I0):6d}  "
                      f"labels {rec['labels']}  CERTIFIED {rec['certified']}"
                      f"  [{time.time()-t0:.0f}s]", flush=True)
    json.dump({"rows": rows}, open(a.json, "w"), indent=1)
    print("wrote", a.json)


if __name__ == "__main__":
    main()
