"""Closure test for the family F_k: alternating orbit on columns 1..7k+1, defect D on the next 7.

Rows at t = 0 and t = 4 mod 8 (the defect has time period 8, the orbit period 4). D is read from
seed 2354 (width-18 S20 miss, a = 15) and checked against seed 301362 (width-20 miss, a = 22).
For each k and window L >= b = 7k+8: starts = both phases of columns 1..b, all 2^(L-b) completions
of cells b+1..L; closure under all 16 exteriors (cycle_closure.closure). Records status, size and
the smallest SAFE L, c_k = L_min - b. Output block_family.json.
"""
import json, sys, time
from cycle_closure import closure
from block_shape import rows, orbit_row
def phase_rows(R, a, b):
    rs = rows(R, 2416)
    t0 = 2400  # 2400 = 0 mod 8
    return [(rs[t] & ((1 << b) - 1)) for t in (t0, t0 + 4)], rs, t0
_, rs1, _ = phase_rows(2354, 15, 22)
D = [(rs1[2400 + p] >> 15) & 0x7F for p in (0, 4)]
_, rs2, _ = phase_rows(301362, 22, 29)
assert D == [(rs2[2400 + p] >> 22) & 0x7F for p in (0, 4)], "defect differs between seeds"
assert all((rs1[2400 + p] & ((1 << 15) - 1)) == orbit_row(p, 15) for p in (0, 4))
def family_states(k):
    a = 7 * k + 1
    return [orbit_row(p, a) | (D[i] << a) for i, p in enumerate((0, 4))], a + 7
if __name__ == "__main__":
    ks = [int(x) for x in sys.argv[1].split(",")]
    span = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    res = {}
    for k in ks:
        base, b = family_states(k)
        res[k] = dict(b=b, runs=[])
        for L in range(b, b + span + 1):
            t0 = time.time()
            starts = {s | (f << b) for s in base for f in range(1 << (L - b))}
            st, n = closure(starts, L)
            res[k]["runs"].append([L, st, n, round(time.time() - t0, 1)])
            print("k", k, "b", b, "L", L, st, n, round(time.time() - t0, 1), flush=True)
        safe = [r[0] for r in res[k]["runs"] if r[1] == "SAFE"]
        res[k]["L_min"] = min(safe) if safe else None
        res[k]["c"] = (min(safe) - b) if safe else None
    print("D bits (t%8=0, t%8=4):", ["".join(str((d >> j) & 1) for j in range(7)) for d in D])
    json.dump(dict(D=D, results=res), open(f"block_family_{sys.argv[1].replace(',', '_')}.json", "w"), indent=1)
