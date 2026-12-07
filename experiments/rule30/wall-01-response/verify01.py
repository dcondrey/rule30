"""Independent re-check of the drive-01 window-graph claims, written without safe01.successors.

Successors are recomputed cell by cell from Rule 30's eight-entry table (no integer shifts), on the
windows that the claims are about:
  1. the pattern-safe set S_(01) at D = 20 (from safe01_D20_union.npy) is closed: every state's four
     successors are in it at the next phase, and cell 1 matches the pattern at every phase;
  2. the component A20 (largest SCC in scc01_D20_labels.npy) is closed under all four exteriors,
     contains no safe window, and contains two cycles of equal length with different cell-1 words
     (so the window graph alone cannot force a periodic response inside it);
  2b. on real orbits (the eight long seeds, every seed below 2^12) the window never leaves A20 once
     inside, and the samples after entry contain neither 101 nor 10001;
  3. corrupted-input controls: a safe set with one state flipped to the wrong sample, and A20 with
     one window removed, must both be rejected.

usage: uv run --offline --no-project --with numpy python verify01.py NPYDIR   (writes verify01.json)
"""
import json
import sys
from itertools import product

import numpy as np

RULE30 = {(a, b, c): a ^ (b | c) for a, b, c in product((0, 1), repeat=3)}
D = 20


def block_cells(cells, ext):
    """cells: list of D bits (cell 1 first); ext: (cell D+1, cell D+2). Returns the new D cells."""
    row = list(cells) + list(ext) + [0]
    for b in (0, 1):
        row = [RULE30[(b if j == 0 else row[j - 1], row[j], row[j + 1] if j + 1 < len(row) else 0)]
               for j in range(len(row))]
    return row[:D]


def succ_set(w):
    cells = [(w >> j) & 1 for j in range(D)]
    out = []
    for e1, e2 in product((0, 1), repeat=2):
        nc = block_cells(cells, (e1, e2))
        out.append(sum(v << j for j, v in enumerate(nc)))
    return out


def safe_closed(phase_sets, pattern):
    q = len(pattern)
    for i in range(q):
        for w in phase_sets[i]:
            if (w & 1) != int(pattern[i]):
                return False
            if any(v not in phase_sets[(i + 1) % q] for v in succ_set(w)):
                return False
    return True


def rebuild_phases(union_windows):
    """Recover the phase split of S_(01): phase 0 holds cell1=0 windows, phase 1 cell1=1 windows."""
    return [{w for w in union_windows if w & 1 == 0}, {w for w in union_windows if w & 1 == 1}]


def main():
    npydir = sys.argv[1]
    res = {}
    union = np.load(f"{npydir}/safe01_D{D}_union.npy")
    safe = set(int(w) for w in np.flatnonzero(union))
    ph = rebuild_phases(safe)
    res["safe_01_D20_size"] = len(safe)
    res["safe_01_D20_closed"] = safe_closed(ph, "01")
    bad = [set(ph[0]), set(ph[1])]
    w = next(iter(bad[0]))
    bad[0].discard(w)
    bad[1].add(w)
    res["control_flipped_state_rejected"] = not safe_closed(bad, "01")

    lab = np.load(f"{npydir}/scc01_D{D}_labels.npy")
    sz = np.bincount(lab)
    A = set(int(v) for v in np.flatnonzero(lab == int(np.argmax(sz))))
    res["A20_size"] = len(A)
    succ = {w: succ_set(w) for w in A}
    res["A20_closed_under_all_exteriors"] = all(v in A for w in A for v in succ[w])
    res["A20_safe_windows_inside"] = len(A & safe)
    Am = set(A)
    Am.discard(next(iter(Am)))
    res["control_A20_minus_one_window_not_closed"] = not all(v in Am for w in Am for v in succ_set(w))
    # two closed walks of equal length through one window with different cell-1 words: BFS tree from
    # a window, cycles closed by edges back into it, powered to a common length
    from collections import deque
    words = {}
    for start in sorted(A)[:50]:
        par = {start: None}
        q = deque([start])
        while q:
            u = q.popleft()
            for v in succ[u]:
                if v not in par:
                    par[v] = u
                    q.append(v)
        cyc = []
        for u in A:
            if start in succ[u]:
                path = [u]
                while par[path[-1]] is not None:
                    path.append(par[path[-1]])
                path.reverse()  # start .. u
                cyc.append("".join(str(x & 1) for x in path))
        for a in cyc:
            for b in cyc:
                if a * len(b) != b * len(a):
                    words = {"window": start, "cycle_a": a, "cycle_b": b, "common_length": len(a) * len(b)}
                    break
            if words:
                break
        if words:
            break
    res["A20_two_cycles_same_length_different_samples"] = words
    # real orbits: once the 20-window is in A20 it stays there and the samples avoid 101 and 10001
    def orbit(y, K):
        entry, samples = None, []
        for k in range(K):
            samples.append(y & 1)
            inA = (y & ((1 << D) - 1)) in A
            if entry is None and inA:
                entry = k
            if entry is not None and not inA:
                return entry, False
            y = ((y << 1) ^ (y | (y >> 1)))
            y = ((y << 1) | 1) ^ (y | (y >> 1))
        tail = "".join(map(str, samples[entry:])) if entry is not None else ""
        return entry, "101" not in tail and "10001" not in tail
    long_seeds = [0, 1, 2, 3, 5, 7, 0x1d3e775, 0x7fff4c48f48b74fa]
    res["long_seed_A20_entry_blocks"] = {}
    real_ok = True
    for y in long_seeds:
        e, good = orbit(y, 3000)
        res["long_seed_A20_entry_blocks"][hex(y)] = e
        real_ok &= good and e is not None
    small = [orbit(y, 1500) for y in range(1 << 12)]
    entered = [e for e, g in small if e is not None]
    real_ok &= all(g for e, g in small if e is not None)
    res["seeds_below_2^12_entering_A20_within_1500_blocks"] = len(entered)
    res["real_orbits_stay_in_A20_and_avoid_101_10001"] = real_ok
    ok = real_ok and (res["safe_01_D20_closed"] and res["control_flipped_state_rejected"] and res["A20_closed_under_all_exteriors"]
          and res["A20_safe_windows_inside"] == 0 and res["control_A20_minus_one_window_not_closed"] and bool(words))
    res["all_pass"] = ok
    json.dump(res, open(__file__.replace("verify01.py", "verify01.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
