"""Independent check of the fixed-slice pairing (external note, 2026-10-04) on the disjoint path systems of
the leading Hankel minors. Strand 0 is the point at (ROOT, 0); every other strand r has monomials A_r at
time -1 and C_r at time +1. For a middle state B != ROOT the signature Gamma(B)_r = w(A_r, B) w(B, C_r)
with w = 0 off an edge, u for a one-cell -> multi-cell edge and 1 otherwise. States with equal signatures
are sorted by (size, positions) and paired consecutively; the first pair with an occupied member is swapped
at time 0 in every strand. Reports, per order: systems, systems moved, fixed systems, the fixed systems'
departure histogram, and checks that the map is an involution preserving legality, disjointness and the
departure count. Also runs Rule 190, one order lower (its order-4 census is beyond this enumerator).
Usage: slice_pairing_check.py NMAX; writes slice_pairing_check.json."""
import json, sys
from itertools import permutations, product
import lift_check
from lift_check import make_K, ROOT, det2

NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 3
# Rule 190, (a XOR b) OR c = a + b + c + ac + bc
lift_check.LOCAL[190] = lambda j: [frozenset({j - 1}), frozenset({j}), frozenset({j + 1}), frozenset({j - 1, j + 1}), frozenset({j, j + 1})]
F = {30: lambda a, b, c: a ^ (b | c), 190: lambda a, b, c: (a ^ b) | c}


def centre(rule, T):
    x = {0: 1}; out = []
    for _ in range(T + 1):
        out.append(x.get(0, 0)); lo, hi = min(x) - 1, max(x) + 1
        x = {j: 1 for j in range(lo, hi + 1) if F[rule](x.get(j - 1, 0), x.get(j, 0), x.get(j + 1, 0))}
    return out


def paths(K, length):
    ps = [[ROOT]]
    for _ in range(length): ps = [p + [u] for p in ps for u in K(p[-1])]
    return [p for p in ps if p[-1] == ROOT]


def weight(K, A, B):
    if B not in K(A): return 0
    return 2 if len(A) == 1 and len(B) > 1 else 1


def departures(K, strands):
    return sum(1 for s in strands for t in s if t + 1 in s and len(s[t]) == 1 and len(s[t + 1]) > 1)


def is_legal(K, strands):
    seen = set()
    for s in strands:
        for t in s:
            if t + 1 in s and s[t + 1] not in K(s[t]): return False
            if (t, s[t]) in seen: return False
            seen.add((t, s[t]))
    return True


def partner(K, strands):
    ends = [(s[-1], s[1]) for s in strands[1:]]
    cands = {B for A, _ in ends for B in K(A) if B != ROOT}
    groups = {}
    for B in cands:
        sig = tuple(weight(K, A, B) * weight(K, B, C) for A, C in ends)
        if any(sig): groups.setdefault(sig, []).append(B)
    pairs = []
    for sig in sorted(groups):
        states = sorted(groups[sig], key=lambda m: (len(m), tuple(sorted(m))))
        pairs += [(states[i], states[i + 1]) for i in range(0, len(states) - 1, 2)]
    occupied = {s[0] for s in strands[1:]}
    for B, B2 in pairs:
        if B in occupied or B2 in occupied:
            swap = {B: B2, B2: B}
            return [{**s, 0: swap[s[0]]} if 0 in s and s[0] in swap else s for s in strands]
    return None


out = {}
for rule in (30, 190):
    K = make_K(rule); c = centre(rule, 2 * NMAX)
    out[rule] = {}
    for N in range(2, NMAX + 1 - (rule != 30)):
        total = moved = 0; hist = {}
        for perm in permutations(range(N)):
            if perm[0] != 0: continue
            fams = [paths(K, j + perm[j]) for j in range(N)]
            for combo in product(*fams):
                strands = [dict(zip(range(-j, perm[j] + 1), combo[j])) for j in range(N)]
                seen = set(); ok = True
                for s in strands:
                    vs = set(s.items())
                    if seen & vs: ok = False; break
                    seen |= vs
                if not ok: continue
                total += 1
                p = partner(K, strands)
                if p is None:
                    d = departures(K, strands); hist[d] = hist.get(d, 0) + 1
                else:
                    moved += 1
                    assert p != strands and is_legal(K, p) and departures(K, p) == departures(K, strands)
                    assert partner(K, p) == strands
        det = det2([[c[i + j] for j in range(N)] for i in range(N)])
        parity = sorted(d for d, k in hist.items() if k & 1)
        out[rule][N] = dict(total=total, moved=moved, fixed=total - moved, fixed_by_departures=dict(sorted(hist.items())),
                            fixed_parity_exponents=parity, det=det)
        print(rule, N, out[rule][N], flush=True)
        json.dump(out, open("slice_pairing_check.json", "w"), indent=1)
