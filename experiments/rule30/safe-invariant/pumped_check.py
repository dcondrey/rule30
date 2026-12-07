"""Independent check of the external pumped-guard family C_m for the 0111-driven half-line.

C_m = prefixes P^m Q_A H_A or P^m Q_B H_B at a time 4k, window 13 + 7m, with P = 0100110,
Q_A = 01010110, Q_B = 00100101 (leftmost = x_1) and H_A, H_B the five-cell guards of T27.
Checks, with the plain-list stepper of guard27_check.py:
  1. C_2 equals T27, and C_m is closed with x_1 = 0 for m = 0..12 (direct, all 16 exteriors);
  2. the block lemma behind the all-m induction: P under drive 0111 with any right-neighbour
     sequence zero at the block's first step returns to P after four steps, and its last cell
     runs 0,1,1,1, so P.y is a trajectory whenever y is one with x_1 = 0 at times 4k;
  3. seeds a_0 = 18, a_(r+1) = 128 a_r + 50 enter C_(r+1) at t = 12, column 1 alternating;
  4. C_m for m >= 3 has 20-prefix outside S20 and 27-prefix outside T27;
  5. every seed of width <= 22 missing lift(S20) and T28 (census lists) enters some C_m.
Writes pumped_check.json.
"""
import json
from itertools import product
from pathlib import Path
import numpy as np
from guard27_check import DRIVE, block, cells, num, step

HERE = Path(__file__).resolve().parent
P, QA, QB = "0100110", "01010110", "00100101"
A, B = 1743154, 2693426


def word(s):
    return [int(ch) for ch in s]


def guards(mode):
    out = []
    for g in range(32):
        a, b, c, d, e = cells(g, 5)
        ok = (a == 0 and (b or (not c and not d))) if mode == "A" else \
             ((a == 0 or (b and c and e)) and not (c and d and not b))
        if ok:
            out.append(cells(g, 5))
    return out


def C(m):
    return sorted(num(word(P * m + q) + h) for q, mode in ((QA, "A"), (QB, "B")) for h in guards(mode))


def closed(S, L):
    Sset = set(S)
    return all(u & 1 == 0 for u in S) and all(block(u, z, L)[0] in Sset for u in S for z in range(16))


def main():
    out = {}
    T27 = sorted({u & ((1 << 27) - 1) for u in json.loads((HERE / "combined_W16.json").read_text())["T28"]})
    out["C2_equals_T27"] = C(2) == T27
    out["C_closed"] = {m: (len(C(m)), closed(C(m), 13 + 7 * m)) for m in range(13)}

    lemma = True
    for r in product((0, 1), repeat=3):
        xs = word(P)
        right = (0,) + r
        trace = []
        for t, c in enumerate(DRIVE):
            trace.append(xs[6])
            xs = step(xs + [right[t]], c)
        lemma &= xs == word(P) and trace == list(DRIVE)
    out["block_lemma"] = lemma

    def run(seed, T=3000):
        xs = cells(seed, seed.bit_length()) + [0] * (T + 8)
        snaps, col1 = {}, []
        for t in range(T):
            if t % 4 == 0:
                snaps[t] = xs
            col1.append(xs[0])
            xs = step(xs + [0], DRIVE[t % 4])
        return snaps, all(col1[t] == t % 2 for t in range(T))

    sets = {m: set(C(m)) for m in range(16)}

    def first_entry(snaps):
        for t in sorted(snaps):
            for m in range(16):
                if num(snaps[t][: 13 + 7 * m]) in sets[m]:
                    return t, m
        return None

    a, fam = 18, []
    for r in range(7):
        snaps, alt = run(a, 600)
        fam.append(dict(r=r, seed=a, width=a.bit_length(), entry=first_entry(snaps), col1_alternates=alt))
        a = 128 * a + 50
    out["seed_family"] = fam

    S20 = np.load(HERE / "safe_L20.npy")
    out["Cm_ge3_proj20"] = sorted({u & ((1 << 20) - 1) for m in range(3, 13) for u in C(m)})
    out["Cm_ge3_proj20_in_S20"] = [bool(S20[p]) for p in out["Cm_ge3_proj20"]]
    T27s = set(T27)
    out["Cm_ge3_meets_T27"] = any((u & ((1 << 27) - 1)) in T27s for m in range(3, 13) for u in C(m))

    misses = set(json.loads((HERE / "entry28_W20.json").read_text())["never_list"])
    misses |= set(json.loads((HERE / "entry28_W22.json").read_text())["never_list"])
    misses |= set(json.loads((HERE / "block_w22_rest.json").read_text()))
    res = {}
    for s in sorted(misses):
        snaps, alt = run(s)
        res[s] = dict(entry=first_entry(snaps), col1_alternates_from_0=alt)
    out["census_misses"] = res
    out["census_misses_all_enter_some_Cm"] = all(v["entry"] for v in res.values())
    print(json.dumps(out, indent=1, default=str))
    (HERE / "pumped_check.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
