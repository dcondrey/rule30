"""Sampled strip pairs of period P (or aperiodic random strips) driving the 0001 cone, bit-sliced over S samples.

Run:  uv run --no-project python strip_cone_sample.py P S BLOCKS   (P = 0 means aperiodic: fresh random A(t), B(t) every step)
"""
import sys
import numpy as np

P = int(sys.argv[1]); S = int(sys.argv[2]); BLOCKS = int(sys.argv[3])
drive = [0, 0, 0, 1]
rng = np.random.default_rng(41)
full = (1 << S) - 1


def rand_mask():
    bits = rng.integers(0, 2, size=S, dtype=np.uint8)
    return int.from_bytes(np.packbits(bits, bitorder="little").tobytes(), "little")


def to_bool(x):
    b = x.to_bytes((S + 7) // 8, "little")
    return np.unpackbits(np.frombuffer(b, dtype=np.uint8), bitorder="little")[:S].astype(bool)


if P > 0:
    A = [rand_mask() for _ in range(P)]
    B = [rand_mask() for _ in range(P)]
    strip = lambda t: (A[t % P], B[t % P])
else:
    strip = lambda t: (rand_mask(), rand_mask())

a0, b0 = strip(0)
cells = [a0, b0]
last_event = np.full(S, -1, dtype=np.int64)
n_events = np.zeros(S, dtype=np.int64)
T = 4 * BLOCKS
for t in range(1, T + 1):
    b = full if drive[(t - 1) % 4] else 0
    new = [(b if i == 0 else cells[i - 1]) ^ (cells[i] | cells[i + 1]) for i in range(len(cells) - 1)]
    at, bt = strip(t)
    new.append(at); new.append(bt)
    cells = new
    if t % 4 == 0 and t >= 4:
        ev = (full ^ cells[0]) & cells[1] & cells[2] & cells[3]
        if ev:
            e = to_bool(ev)
            last_event[e] = t // 4
            n_events[e] += 1
k = T // 4
late = last_event >= k - 40
tag = f"period {P}" if P else "aperiodic random"
print(f"{tag}: S={S} strips, {BLOCKS} blocks; strips with an event in the last 40 blocks: {int(late.sum())} ({late.mean():.4f}); "
      f"max events {int(n_events.max())}; last-event quantiles over settled: {np.quantile(last_event[~late], [0.5, 0.9, 0.99, 1.0]).tolist() if (~late).any() else 'none'}", flush=True)
