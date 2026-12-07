"""Independent replay of census.c per-seed rows with plain Python integers.

Usage: uv run --offline --no-project python check_census.py WORD PERSEED.csv [MAXROWS] [EXTRA_BLOCKS]
For each row (all rows, or MAXROWS sampled with a fixed seed) with status P or O, re-simulates the unbounded row
for preperiod + 40 periods + EXTRA_BLOCKS blocks (default 2000) and checks: samples are q-periodic from the reported
preperiod on, the sample just before it breaks q-periodicity, the trigger count before it, and that q is the least
period of the tail. A P row is an all-time statement (closure of D_L); the replay is only a consistency check.
"""
import sys, csv, random


def U(y, b):
    return ((y << 1) | b) ^ (y | (y >> 1))


def samples(y, w, nsamp):
    out = []; t = 0; p = len(w)
    while len(out) < nsamp:
        b = w[t % p]
        if b == 0:
            out.append(y & 1)
        y = U(y, b); t += 1
    return out


word = sys.argv[1]; w = [int(c) for c in word]
rows = [r for r in csv.DictReader(open(sys.argv[2])) if r["status"] in "PO"]
if len(sys.argv) > 3 and int(sys.argv[3]) < len(rows):
    rows = random.Random(1).sample(rows, int(sys.argv[3]))
extra = int(sys.argv[4]) if len(sys.argv) > 4 else 2000
nz = w.count(0)
bad = 0
for r in rows:
    y, q, n0, trig = int(r["seed"]), int(r["period"]), int(r["preperiod"]), int(r["triggers_in_preperiod"])
    n = n0 + 40 * q + extra * nz
    s = samples(y, w, n)
    ok = all(s[i] == s[i + q] for i in range(n0, n - q))
    ok &= n0 == 0 or s[n0 - 1] != s[n0 - 1 + q]
    ok &= sum(s[:n0]) == trig
    tail = s[n0:n0 + 20 * q]
    ok &= all(any(tail[i] != tail[i + d] for i in range(len(tail) - d)) for d in range(1, q))
    if not ok:
        bad += 1; print("MISMATCH", r)
print(f"{word}: checked {len(rows)} rows, mismatches {bad}")
sys.exit(1 if bad else 0)
