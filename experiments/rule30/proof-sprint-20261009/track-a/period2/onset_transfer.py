"""Is the refutation depth at onset T+1 a function of the depth at T and a bounded window of the row?

An inductive proof over onsets would need a transfer lemma: the refutation of the alternating tail from T, of
depth d(T), yields the refutation from T+1 within a depth bounded by f(d(T)) and local data. Test: for the actual
onsets T <= N, group T by key = (x_0(T), d(T), x_{-m..m}(T)) and report, per window half-width m, how many keys
have more than one value of d(T+1) and the largest spread. If the spread stays large as m grows, d(T+1) is not a
bounded-information function of the state at T and no bounded transfer lemma exists.
Usage: onset_transfer.py N [cap]"""
import sys, time, json, os
from collections import defaultdict
from left_reconstruct import left_row
N = int(sys.argv[1]); cap = int(sys.argv[2]) if len(sys.argv) > 2 else 120
HERE = os.path.dirname(os.path.abspath(__file__))
t0 = time.time()
R = 1 << N; rows = []
for t in range(N + 1):
    rows.append(R); R = (R << 1) ^ (R | (R >> 1))
d = {}
for T in range(1, N + 1):
    row = rows[T]; c = (row >> N) & 1
    y = (row >> (N + 1)) & ((1 << T) - 1)
    L = left_row(y, '01' if c == 0 else '10', T + cap)
    k = next((k for k in range(T + 1, T + cap + 1) if L[k - 1] == 1), None)
    d[T] = None if k is None else k - T
json.dump({str(T): v for T, v in d.items()}, open(os.path.join(HERE, 'logs', f'actual_onset_depths_{N}.json'), 'w'))
print(f"depths for onsets 1..{N} computed in {time.time() - t0:.0f}s; unrefuted within cap: {[T for T in d if d[T] is None]}")
for m in (0, 1, 2, 4, 8, 16, 32):
    groups = defaultdict(list)
    for T in range(1, N):
        if d[T] is None or d[T + 1] is None: continue
        row = rows[T]
        win = tuple((row >> (N + i)) & 1 for i in range(-m, m + 1))
        groups[(d[T], win)].append(d[T + 1])
    multi = [(k, sorted(set(v))) for k, v in groups.items() if len(set(v)) > 1]
    spread = max((max(v) - min(v) for _, v in multi), default=0)
    print(f"window m={m:2d}: {len(groups):5d} keys, {len(multi):5d} keys with several next depths, largest spread {spread}; "
          f"example: {multi[0][0][0]} -> {multi[0][1]}" if multi else f"window m={m:2d}: {len(groups)} keys, next depth determined", flush=True)
