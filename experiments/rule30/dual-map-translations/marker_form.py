"""Rule 30 as a boundary-marker map: exactness check and counting identity.

Claim (marker form).  Call a maximal block of ones a run, and a maximal set of
ones in which consecutive ones are at distance at most 2 a cluster (runs
separated by single zeros belong to one cluster).  Then

    x_i(t+1) = 1  iff  i is a run start (x_i = 1, x_{i-1} = 0)
                   or  i+1 is a cluster start (x_{i-1} = x_i = 0, x_{i+1} = 1)
                   or  i-1 is a cluster end  (x_{i-1} = 1, x_i = x_{i+1} = 0).

Hence the ones of x(t+1) are exactly: for each cluster [A, B] of x(t), the
cells A-1 and B+1 and the start of every run inside the cluster.  So

    |x(t+1)| = runs(t) + 2 clusters(t)          (counting identity)

for every finite row.  The script checks the local claim on all eight
neighbourhoods, the global marker description and the counting identity on
random finite rows, and then tabulates runs/clusters/ones along the singleton
orbit and along the driven right half-line from the empty seed under the open
drives 01, 001, 011, 0001, 0011, 0111.

Run:  uv run --no-project python marker_form.py
"""
import random
import sys


def rule30(row):
    """Bi-infinite row given as a set of occupied positions."""
    cand = set()
    for i in row:
        cand.update((i - 1, i, i + 1))
    return {i for i in cand if ((i - 1) in row) ^ ((i in row) or ((i + 1) in row))}


def runs_and_clusters(row):
    pos = sorted(row)
    runs, clusters = [], []
    for i in pos:
        if runs and runs[-1][1] == i - 1:
            runs[-1][1] = i
        else:
            runs.append([i, i])
        if clusters and clusters[-1][1] >= i - 2:
            clusters[-1][1] = i
        else:
            clusters.append([i, i])
    return runs, clusters


def marker_step(row):
    runs, clusters = runs_and_clusters(row)
    out = set()
    for a, _ in runs:
        out.add(a)
    for A, B in clusters:
        out.add(A - 1)
        out.add(B + 1)
    return out


def check_local():
    for l in (0, 1):
        for m in (0, 1):
            for r in (0, 1):
                want = l ^ (m | r)
                got = int((m == 1 and l == 0) or (l == 0 and m == 0 and r == 1) or (l == 1 and m == 0 and r == 0))
                if want != got:
                    return False
    return True


def check_random(n=2000, width=40, steps=12, seed=1):
    rng = random.Random(seed)
    for _ in range(n):
        row = {i for i in range(width) if rng.random() < rng.choice((0.2, 0.5, 0.8))}
        for _ in range(steps):
            nxt = rule30(row)
            if marker_step(row) != nxt:
                return False
            runs, clusters = runs_and_clusters(row)
            if len(nxt) != len(runs) + 2 * len(clusters):
                return False
            row = nxt
    return True


def driven_halfline(drive, T, width):
    """Rows of the driven right half-line from the empty seed; cell i>=1; width cells kept exactly."""
    row = [0] * (width + T + 2)
    rows = []
    for t in range(T):
        rows.append(row[:width])
        b = drive[t % len(drive)]
        row = [(b if i == 0 else row[i - 1]) ^ (row[i] | row[i + 1]) for i in range(len(row) - 1)]
    return rows


if __name__ == "__main__":
    ok1, ok2 = check_local(), check_random()
    print("local marker claim on all 8 neighbourhoods:", ok1)
    print("global marker step == Rule 30 and counting identity on 2000 random rows x 12 steps:", ok2)
    if not (ok1 and ok2):
        sys.exit(1)
    print("\nsingleton orbit: t, ones, runs, clusters  (ones(t+1) = runs(t) + 2 clusters(t))")
    row = {0}
    for t in range(0, 41):
        runs, clusters = runs_and_clusters(row)
        if t % 4 == 0:
            print(f"  {t:3d} {len(row):4d} {len(runs):4d} {len(clusters):4d}")
        row = rule30(row)
    print("\ndriven half-line from the empty seed (window of 60 cells, times 0..2000, every 250): ones, runs, clusters in window")
    for drive in ("01", "001", "011", "0001", "0011", "0111"):
        d = [int(ch) for ch in drive]
        rows = driven_halfline(d, 2001, 60)
        stats = []
        for t in range(0, 2001, 250):
            r = {i + 1 for i, v in enumerate(rows[t]) if v}
            runs, clusters = runs_and_clusters(r)
            stats.append((len(r), len(runs), len(clusters)))
        print(f"  {drive:5s}", stats)
