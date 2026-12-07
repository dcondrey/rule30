"""Exact test of rigid response words by the window automaton with cycle detection.

For drive c and K0 zero times (last zero time T0, so the word reads cells
1..T0+1 =: W), enumerate all 2^W prefixes exactly, group them by response
word, and for each word start the free-exterior window automaton (width W)
from the set of prefixes realising it.  Propagate to DEPTH; at every zero
time check whether x_1 is single-valued on the reachable set (sound).  Hash
the reachable set at times that are multiples of the period; a repeat with
no two-valued zero time in between proves the word rigid for all time (the
automaton is a finite-state over-approximation, so a cycle of single-valued
sets is an all-time certificate).

Run:  uv run --no-project python rigid_exact.py DRIVE K0 [DEPTH] [MAXWORDS]
"""
import hashlib
import sys
import numpy as np

drive = [int(ch) for ch in sys.argv[1]]
K0 = int(sys.argv[2])
DEPTH = int(sys.argv[3]) if len(sys.argv) > 3 else 3000
MAXWORDS = int(sys.argv[4]) if len(sys.argv) > 4 else 400
p = len(drive)
zt = [t for t in range(50 * K0) if drive[t % p] == 0][:K0]
W = zt[-1] + 1
n = 1 << W
s = np.arange(n, dtype=np.int64)
mask = (1 << W) - 1

tab = {}
for b in (0, 1):
    for e in (0, 1):
        tab[(b, e)] = ((((s << 1) | b) ^ (s | ((s >> 1) | (e << (W - 1))))) & mask)

# response words through K0 zero times, exact (cells beyond W never reach cell 1 by T0)
rows = s.copy()
wordv = np.zeros(n, dtype=np.int64)
j = 0
for t in range(W):
    b = drive[t % p]
    if b == 0:
        wordv |= (rows & 1) << j
        j += 1
    rows = tab[(b, 0)][rows]   # exterior bit irrelevant within the horizon for cell 1; cell W is garbage but unused
uniq, inv, counts = np.unique(wordv, return_inverse=True, return_counts=True)
print(f"drive {sys.argv[1]}: K0={K0}, W={W}, p(K0)={len(uniq)} words")

results = []
for wi, wv in enumerate(uniq[:MAXWORDS]):
    reach = (wordv == wv)
    seen = {}
    bad = None
    verdict = "open"
    for t in range(DEPTH):
        b = drive[t % p]
        if t % p == 0 and t > 0:
            h = hashlib.sha256(np.packbits(reach).tobytes()).hexdigest()
            if h in seen:
                verdict = f"RIGID (cycle {seen[h]}..{t})" if bad is None else f"not rigid (two-valued at {bad})"
                break
            seen[h] = t
        if b == 0 and bad is None:
            idx = np.flatnonzero(reach)
            v = idx & 1
            if v.min() != v.max():
                bad = t
        idx = np.flatnonzero(reach)
        new = np.zeros_like(reach)
        new[tab[(b, 0)][idx]] = True
        new[tab[(b, 1)][idx]] = True
        reach = new
    if verdict == "open":
        verdict = f"not rigid (two-valued at {bad})" if bad is not None else f"single-valued to {DEPTH}, no cycle found"
    results.append((format(int(wv), f"0{K0}b")[::-1], int(counts[wi]), verdict))
rig = [r for r in results if r[2].startswith("RIGID")]
print(f"words examined {len(results)}; rigid proved {len(rig)}; "
      f"earliest two-valued zero time distribution: {sorted(set(r[2] for r in results if r[2].startswith('not')))[:6]}")
for r in rig[:20]:
    print("  ", r)
for r in results:
    if r[2].startswith("single") or "--all" in sys.argv:
        print("  ", r)
