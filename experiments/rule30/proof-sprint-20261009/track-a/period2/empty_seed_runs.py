"""Longest zero runs of the empty seed's left completion L_0 under the alternating centre column, to depth D.
A zero run of length Z starting at position W + 1 is a row supported in [-W, W] with empty right half whose
centre column alternates through W + Z and fails at W + Z + 1, so K(W) >= Z. Reports the ten longest runs and
their positions for both phases. This is a statement about one fixed sequence to depth D and nothing more.
Usage: empty_seed_runs.py D"""
import sys, time
from left_reconstruct import left_row
D = int(sys.argv[1])
for phase, drive in ((0, '01'), (1, '10')):
    t0 = time.time()
    L = left_row(0, drive, D)
    ones = sum(L)
    runs = []
    k = 0
    while k < D:
        if L[k] == 0:
            j = k
            while j < D and L[j] == 0: j += 1
            if j < D: runs.append((j - k, k))   # (length, W): zeros at positions k+1..j
            k = j
        else:
            k += 1
    runs.sort(reverse=True)
    rec, M = [], 0
    for Z, W in sorted(runs, key=lambda r: r[1]):
        if Z > M: M = Z; rec.append((W, Z))
    print(f"phase {phase} (x_0(0) = {drive[0]}), empty seed, depth {D}: density {ones / D:.5f}, {time.time() - t0:.0f}s")
    print(f"  ten longest zero runs (Z, starting after position W): {runs[:10]}")
    print(f"  records of the running maximum zero run in W: {rec}", flush=True)
