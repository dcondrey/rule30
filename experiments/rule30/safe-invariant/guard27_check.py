"""Independent check of the external window-27 guard certificate for the 0111-driven half-line.

Plain cell lists, no shift arithmetic. Prefix integer: bit j-1 = x_j at a time 4k. One block is
four updates x_j <- x_(j-1) XOR (x_j OR x_(j+1)) with x_0 = drive (0,1,1,1)[t mod 4]; the first L
cells after a block depend on cells 1..L+4, so each L-prefix has 16 exterior words.
Checks: T27 = pi_27(T28) is closed and zero at x_1; the two-core guard formula is exactly T27;
the 22-cell core is exterior- and guard-independent at every phase with least period 8; seed
2354 enters T27 at t = 12 and never enters S20; every 26-cell projection of T27 reaches x_1 = 1
under some exterior sequence (forward closure, breadth first). Writes guard27_check.json.
"""
import json
from collections import deque
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
DRIVE = (0, 1, 1, 1)


def cells(u, n):
    return [(u >> i) & 1 for i in range(n)]


def num(xs):
    return sum(b << i for i, b in enumerate(xs))


def step(xs, c):
    """xs = [x_1..x_n]; returns [x_1..x_(n-1)] one step later (the last cell lacks a right neighbour)."""
    ext = [c] + xs
    return [ext[j - 1] ^ (ext[j] | ext[j + 1]) for j in range(1, len(xs))]


def block(u, z, L, keep=None):
    xs = cells(u, L) + cells(z, 4)
    rows = []
    for c in DRIVE:
        rows.append(xs)
        xs = step(xs, c)
    return num(xs[: keep or L]), rows


def closed(states, L):
    S = set(states)
    bad = [(u, z) for u in S for z in range(16) if block(u, z, L)[0] not in S]
    return not bad and all(u & 1 == 0 for u in S), len(S) * 16


def reaches_unsafe(start, L, cap=2_000_000):
    seen, q = {start}, deque([start])
    while q:
        u = q.popleft()
        if u & 1:
            return True, len(seen)
        for z in range(16):
            v = block(u, z, L)[0]
            if v not in seen:
                if len(seen) >= cap:
                    return None, len(seen)
                seen.add(v)
                q.append(v)
    return False, len(seen)


def main():
    T28 = json.loads((HERE / "combined_W16.json").read_text())["T28"]
    out = {}
    ok28, n28 = closed(T28, 28)
    T27 = sorted({u & ((1 << 27) - 1) for u in T28})
    ok27, n27 = closed(T27, 27)
    out["T28"] = dict(states=len(T28), transitions=n28, closed_and_safe=ok28)
    out["T27"] = dict(states=len(T27), transitions=n27, closed_and_safe=ok27)

    A, B = 1743154, 2693426
    def guard_ok(mode, g):
        a, b, c, d, e = cells(g, 5)
        if mode == "A":
            return a == 0 and (b == 1 or (c == 0 and d == 0))
        return (a == 0 or (b and c and e)) and not (c and d and not b)
    formula = sorted(core | (g << 22) for core, m in ((A, "A"), (B, "B")) for g in range(32) if guard_ok(m, g))
    out["guard_formula_equals_T27"] = formula == T27
    out["mode_sizes"] = {m: sum(1 for g in range(32) if guard_ok(m, g)) for m in "AB"}

    # core rows at each phase, independent of guard and exterior; least period 8
    phase_rows = {}
    for u in T27:
        core = u & ((1 << 22) - 1)
        for z in range(16):
            v, rows = block(u, z, 27)
            got = tuple(num(r[:22]) for r in rows) + (v & ((1 << 22) - 1),)
            assert phase_rows.setdefault(core, got) == got, (u, z)
    seq = list(phase_rows[A][:4]) + list(phase_rows[B][:4])
    assert phase_rows[A][4] == B and phase_rows[B][4] == A
    out["core_rows_exterior_independent"] = True
    out["core_least_period"] = min(p for p in range(1, 9) if all(seq[i] == seq[(i + p) % 8] for i in range(8)))
    out["core_column1"] = [r & 1 for r in seq]

    # seed 2354 with zero tail, exact finite simulation
    S20 = np.load(HERE / "safe_L20.npy")
    xs = cells(2354, 12) + [0] * 4000
    pref, col1, enter, s20_hits = [], [], None, []
    T27s = set(T27)
    for t in range(3000):
        if t % 4 == 0:
            p27 = num(xs[:27])
            pref.append(num(xs[:28]))
            if enter is None and p27 in T27s:
                enter = t
            if S20[num(xs[:20])]:
                s20_hits.append(t)
        col1.append(xs[0])
        xs = step(xs + [0], DRIVE[t % 4])
    out["seed2354"] = dict(prefixes_t0_12=[p & ((1 << 28) - 1) for p in pref[:4]], first_T27=enter,
                           S20_hits_to_3000=s20_hits,
                           col1_alternates_from_0=all(col1[t] == t % 2 for t in range(3000)))
    proj20 = sorted({u & ((1 << 20) - 1) for u in T27})
    out["T27_proj20"] = proj20
    out["T27_proj20_in_S20"] = [bool(S20[p]) for p in proj20]

    P26 = sorted({u & ((1 << 26) - 1) for u in T27})
    res = [reaches_unsafe(p, 26) for p in P26]
    out["width26"] = dict(prefixes=len(P26), all_reach_unsafe=all(r[0] is True for r in res),
                          explored=[r[1] for r in res])
    print(json.dumps(out, indent=1))
    (HERE / "guard27_check.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
