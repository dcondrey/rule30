"""Compare the bit-packed instrument (A) against the independent checker (B).

A: forward-boundary/right_seed_margin.json
   per_seed.Z512[s]           Z at M=512
   per_seed.Z/A/P/TAIL[s]     Z, a, p, Z_tail at M=4096
   top[{seed hex, a, z, p}]   200 deepest distinct runs at M=4096
B: crosscheck/right-seed-margin/rcheck.json
   M512[str(s)]  = [Z, a, p]
   M4096[hex]    = [Z, a, p, Z_tail]

Exit 0 iff both comparisons have zero disagreements.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
P1 = os.path.abspath(os.path.join(HERE, "..", ".."))
A_PATH = os.path.join(P1, "forward-boundary", "right_seed_margin.json")
B_PATH = os.path.join(HERE, "rcheck.json")
N_SEEDS = 1 << 16
SHOW = 10


def load():
    with open(A_PATH) as f:
        A = json.load(f)
    with open(B_PATH) as f:
        B = json.load(f)
    return A, B


def compare_m512(A, B):
    z512 = A["per_seed"]["Z512"]
    m512 = B["M512"]
    if len(z512) != N_SEEDS:
        print(f"A.per_seed.Z512 has {len(z512)} entries, expected {N_SEEDS}")
    if len(m512) != N_SEEDS:
        print(f"B.M512 has {len(m512)} entries, expected {N_SEEDS}")
    agree = 0
    disagree = []
    missing = []
    for s in range(N_SEEDS):
        rec = m512.get(str(s))
        if rec is None:
            missing.append(s)
            continue
        za = z512[s]
        zb = rec[0]
        if za == zb:
            agree += 1
        else:
            disagree.append((s, za, zb, rec[1], rec[2]))
    print("== Comparison 1: Z at M=512, all 65536 seeds ==")
    print(f"agree     {agree}")
    print(f"disagree  {len(disagree)}")
    if missing:
        print(f"missing in B.M512: {len(missing)} seeds, first {missing[:SHOW]}")
    for s, za, zb, a, p in disagree[:SHOW]:
        print(f"  seed {s} ({s:04x}): A.Z512={za}  B.Z={zb} (B a={a} p={p})")
    return agree, len(disagree) + len(missing)


def compare_m4096(A, B):
    ps = A["per_seed"]
    top = {e["seed"]: e for e in A["top"]}
    m4096 = B["M4096"]
    fields = ("Z", "a", "p", "Z_tail")
    agree = 0
    disagree = []
    field_dis = {k: 0 for k in fields}
    top_field_dis = {k: 0 for k in ("z", "a", "p")}
    not_in_top = []
    a_internal = []
    for hx, rec in m4096.items():
        s = int(hx, 16)
        zb, ab, pb, tb = rec
        a_vals = (ps["Z"][s], ps["A"][s], ps["P"][s], ps["TAIL"][s])
        b_vals = (zb, ab, pb, tb)
        diffs = [(k, av, bv) for k, av, bv in zip(fields, a_vals, b_vals) if av != bv]
        for k, _, _ in diffs:
            field_dis[k] += 1
        t = top.get(hx)
        if t is None:
            not_in_top.append(hx)
            tdiffs = []
        else:
            tdiffs = [
                (k, t[k], bv)
                for k, bv in zip(("z", "a", "p"), (zb, ab, pb))
                if t[k] != bv
            ]
            for k, _, _ in tdiffs:
                top_field_dis[k] += 1
            if (t["z"], t["a"], t["p"]) != a_vals[:3]:
                a_internal.append((hx, (t["z"], t["a"], t["p"]), a_vals[:3]))
        if not diffs and not tdiffs and t is not None:
            agree += 1
        else:
            disagree.append((hx, s, a_vals, b_vals, diffs, tdiffs, t is None))
    print("== Comparison 2: Z, a, p, Z_tail at M=4096, B.M4096 seeds vs A.per_seed and A.top ==")
    print(f"seeds in B.M4096  {len(m4096)}")
    print(f"agree     {agree}")
    print(f"disagree  {len(disagree)}")
    print(f"per-field disagreements vs A.per_seed: {field_dis}")
    print(f"per-field disagreements vs A.top:      {top_field_dis}")
    print(f"B.M4096 seeds absent from A.top: {len(not_in_top)} {not_in_top[:SHOW]}")
    top_only = sorted(set(top) - set(m4096))
    print(f"A.top seeds absent from B.M4096: {len(top_only)} {top_only[:SHOW]}")
    if a_internal:
        print(f"A-internal: A.top disagrees with A.per_seed on {len(a_internal)} seeds")
        for hx, tv, pv in a_internal[:SHOW]:
            print(f"  seed {hx}: A.top (z,a,p)={tv}  A.per_seed (Z,a,p)={pv}")
    for hx, s, av, bv, diffs, tdiffs, no_top in disagree[:SHOW]:
        print(f"  seed {hx} ({s}): A.per_seed (Z,a,p,Z_tail)={av}  B={bv}")
        for k, x, y in diffs:
            print(f"    {k}: A={x} B={y}")
        for k, x, y in tdiffs:
            print(f"    top.{k}: A.top={x} B={y}")
        if no_top:
            print("    not in A.top")
    return agree, len(disagree) + len(top_only)


def main():
    A, B = load()
    print(f"A: {A_PATH}")
    print(f"B: {B_PATH}")
    print(f"A.M={A.get('M')} A.WIDTH={A.get('WIDTH')}  B.gate pass={B['gate']['pass']} n={B['gate']['n']}")
    ag1, dis1 = compare_m512(A, B)
    print()
    ag2, dis2 = compare_m4096(A, B)
    print()
    print(f"SUMMARY agree_512={ag1} disagree_512={dis1} agree_4096={ag2} disagree_4096={dis2}")
    verdict = "AGREE" if dis1 == 0 and dis2 == 0 else "DISAGREE"
    print(f"VERDICT {verdict}")
    return 0 if verdict == "AGREE" else 1


if __name__ == "__main__":
    sys.exit(main())
