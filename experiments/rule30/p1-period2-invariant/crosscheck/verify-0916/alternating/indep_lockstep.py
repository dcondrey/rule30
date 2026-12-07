#!/usr/bin/env python3
"""Referee check 2: V(k+448) = V(k) on k = 2..1000 with my own lockstep code.

Three independent computations of the six forced symbols and six cut cells:
  A. kernel: psi_kernel.Endpoint built by appending (12)^k, six H-forced peeks.
  B. lockstep: my own m-walker machine (in-place, reverse walker order) seeded
     from the closed form D, greedy H-forcing with BOTH candidates evaluated
     (uniqueness asserted, not assumed from the H-law).
  C. closed-form-seeded Endpoint: an Endpoint whose column/diagonal are SET
     from D (never built by appending), then six H-forced peeks.
A == B == C for every k, then periodicity 448 (and minimality: 224 fails
somewhere), forced symbols 224, k_E(2) 28, k_E(3) 224, k_E(2) <= 3,
k_E(3) <= 5 off residue 144 mod 224, and the seventh cell at residue 144.
Exit 0 iff every check passes.
"""
from __future__ import annotations

import os
import sys

P1 = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, P1)
from psi_kernel import BOUNDARY, CONE, Endpoint  # noqa: E402

D = tuple(int(c) for c in "2120030303000312031112300323")
KMAX = 1000
DEPTH = 6
FAILS: list[str] = []


def ok(name: str, cond: bool, detail: str = "") -> None:
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail else ""), flush=True)
    if not cond:
        FAILS.append(name)


# ---------------------------------------------------------------- B. my lockstep
def walkers_seed(symbols: tuple[int, ...]) -> list[int]:
    """Value of walker l at index 2k, from the bottom triangle of the appends.

    Computed by literally running the m appends on an empty 'suffix' column: the
    part of every new column at indices >= 2k reads only appended symbols.
    """
    m = len(symbols)
    prev_col: list[int] = []          # suffix of column^(l-1) at indices 2k.. (length l-1+1 incl. symbol)
    vals = []
    for l, s in enumerate(symbols, start=1):
        new = [0] * l                 # indices 2k .. 2k+l-1
        new[l - 1] = BOUNDARY[s]
        for o in range(l - 2, -1, -1):
            new[o] = CONE[prev_col[o + 1]][new[o + 1]]
        vals.append(new[0])
        prev_col = new + [s]
    return vals


def lockstep_run(k: int, symbols: tuple[int, ...]) -> list[int]:
    """Cut cells (component l = new_diagonal^(l)[2k]) of appending `symbols` after (12)^k."""
    m = len(symbols)
    x = walkers_seed(symbols)
    n = 2 * k
    # column pass: read column[n], column[n-1], ..., column[1]  (= D[0], D[1], ..., D[n-1])
    for t in range(n):
        z = D[t % 28]
        # in-place, reverse order so walker l sees walker l-1's OLD value
        for l in range(m - 1, 0, -1):
            x[l] = CONE[x[l - 1]][x[l]]
        x[0] = CONE[z][x[0]]
    # anti-diagonal pass: read diagonal[0..n-1] = D[n], D[n+1], ...
    for j in range(n):
        z = D[(n + j) % 28]
        for l in range(m - 1, 0, -1):
            x[l] = CONE[x[l - 1]][x[l]]
        x[0] = CONE[z][x[0]]
    return x


def forced_lockstep(k: int) -> tuple[tuple[int, ...], tuple[int, ...]]:
    chosen: list[int] = []
    cuts: list[int] = []
    for m in range(1, DEPTH + 1):
        cands = []
        for s in (1, 2):
            pat = tuple(chosen) + (s,) + (1,) * (DEPTH - m)
            v = lockstep_run(k, pat)
            if v[m - 1] >> 1 == 1:
                cands.append((s, v[m - 1]))
        assert len(cands) == 1, (k, m, cands)
        chosen.append(cands[0][0])
        cuts.append(cands[0][1])
    return tuple(chosen), tuple(cuts)


# ---------------------------------------------------------------- A / C. kernel
def forced_kernel(e: Endpoint) -> tuple[tuple[int, ...], tuple[int, ...]]:
    n = e.length
    ee = e.clone()
    syms, cuts = [], []
    for _ in range(DEPTH):
        cands = []
        for s in (1, 2):
            _, dia = ee.peek(s)
            if dia[n] >> 1 == 1:
                cands.append((s, dia[n]))
        assert len(cands) == 1, (n, cands)
        s, c = cands[0]
        ee.append(s)
        syms.append(s)
        cuts.append(c)
    return tuple(syms), tuple(cuts)


def closed_form_endpoint(k: int) -> Endpoint:
    e = Endpoint()
    n = 2 * k
    e.column = [D[(n - i) % 28] for i in range(n + 1)]
    e.diagonal = [D[(n + j) % 28] for j in range(n)]
    e.length = n
    return e


def k_e(cuts: tuple[int, ...], c: int) -> int:
    return next((j for j, cell in enumerate(cuts) if (cell & 1) != (c & 1)), len(cuts))


# ---------------------------------------------------------------- run
A: dict[int, tuple] = {}
B: dict[int, tuple] = {}
C: dict[int, tuple] = {}
e = Endpoint()
e.append(1)
e.append(2)
for k in range(2, KMAX + 1):
    e.append(1)
    e.append(2)
    A[k] = forced_kernel(e)
    B[k] = forced_lockstep(k)
    C[k] = forced_kernel(closed_form_endpoint(k))

ok(f"A_kernel==B_my_lockstep_k=2..{KMAX}", all(A[k] == B[k] for k in A), str([k for k in A if A[k] != B[k]][:5]))
ok(f"A_kernel==C_closed_form_seeded_k=2..{KMAX}", all(A[k] == C[k] for k in A), str([k for k in A if A[k] != C[k]][:5]))

V = {k: A[k][1] for k in A}
S = {k: A[k][0] for k in A}
ok(f"V(k+448)=V(k)_k=2..{KMAX-448}", all(V[k] == V[k + 448] for k in range(2, KMAX - 448 + 1)))
ok(f"S(k+224)=S(k)_k=2..{KMAX-224}", all(S[k] == S[k + 224] for k in range(2, KMAX - 224 + 1)))
viol224 = [k for k in range(2, KMAX - 224 + 1) if V[k] != V[k + 224]]
ok("V_not_224_periodic_(448_is_minimal_among_divisors_of_896)", bool(viol224), f"first k with V(k)!=V(k+224): {viol224[:3]}")
for p in (1, 2, 4, 7, 8, 14, 16, 28, 32, 56, 64, 112, 128, 224):
    if all(V[k] == V[k + p] for k in range(2, KMAX - p + 1)):
        ok(f"V_period_{p}_unexpectedly_holds", False)
kE2 = {k: k_e(V[k], 2) for k in V}
kE3 = {k: k_e(V[k], 3) for k in V}
ok("k_E(2)_period_28", all(kE2[k] == kE2[k + 28] for k in range(2, KMAX - 28 + 1)))
ok("k_E(3)_period_224", all(kE3[k] == kE3[k + 224] for k in range(2, KMAX - 224 + 1)))
ok("k_E(3)_not_period_112", any(kE3[k] != kE3[k + 112] for k in range(2, KMAX - 112 + 1)))
ok("k_E(2)_not_period_14", any(kE2[k] != kE2[k + 14] for k in range(2, KMAX - 14 + 1)))
ok("k_E(2)<=3_all_k", max(kE2.values()) == 3, f"max={max(kE2.values())} at {[k for k in kE2 if kE2[k]==3][:4]}")
six = sorted(k for k in kE3 if kE3[k] >= 6)
ok("k_E(3)>=6_exactly_at_k=144_mod_224", six == [k for k in range(2, KMAX + 1) if k % 224 == 144], str(six))
ok("k_E(3)<=5_off_residue_144", all(kE3[k] <= 5 for k in kE3 if k % 224 != 144))
hist3 = {v: sum(1 for k in range(2, 450) if kE3[k] == v) for v in range(7)}
hist2 = {v: sum(1 for k in range(2, 450) if kE2[k] == v) for v in range(4)}
print(f"histogram k_E(3) over one 448-block k=2..449: {hist3}  (x4 = document's {{0:768,1:384,2:224,3:208,4:128,5:72,6:8}})")
print(f"histogram k_E(2) over one 448-block k=2..449: {hist2}")
ok("histograms_scale_to_document", {v: 4 * c for v, c in hist3.items()} == {0: 768, 1: 384, 2: 224, 3: 208, 4: 128, 5: 72, 6: 8}
   and {v: 4 * c for v, c in hist2.items()} == {0: 1024, 1: 256, 2: 384, 3: 128})

# seventh and eighth cells on residue 144 via my lockstep at depth 8 (the document did not inspect these in the proof script)
for k in (144, 368, 592, 816):
    chosen: list[int] = []
    cuts: list[int] = []
    for m in range(1, 9):
        cands = []
        for s in (1, 2):
            pat = tuple(chosen) + (s,) + (1,) * (8 - m)
            v = lockstep_run(k, pat)
            if v[m - 1] >> 1 == 1:
                cands.append((s, v[m - 1]))
        assert len(cands) == 1
        chosen.append(cands[0][0])
        cuts.append(cands[0][1])
    print(f"k={k}: forced[:8]={''.join(map(str, chosen))} cuts[:8]={cuts} k_E(3)={k_e(tuple(cuts), 3)}")
    ok(f"k={k}_k_E(3)=6_exactly_by_lockstep_depth_8", k_e(tuple(cuts), 3) == 6)

print()
if FAILS:
    print(f"REFEREE CHECK 2 FAILED: {FAILS}")
    sys.exit(1)
print("REFEREE CHECK 2: all pass")
sys.exit(0)
