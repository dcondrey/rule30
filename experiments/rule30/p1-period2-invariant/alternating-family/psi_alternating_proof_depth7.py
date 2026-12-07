#!/usr/bin/env python3
"""Computer-checked proof that (PSI) holds on the alternating family (12)^k, k >= 2.

Pre-registration: ../PREREGISTRATION-PSI-ALTERNATING-PROOF.md.  Report:
../RESULTS-PSI-ALTERNATING-PROOF.md.  Every finite check below is named and
printed with PASS or FAIL; the process exits 0 iff every check passes.  All
objects are recomputed from psi_kernel.Endpoint, never from a log.

Notation (psi_kernel conventions).  After appending e_0..e_{L-1} the endpoint
holds column[i] = T[L-1][-i] (i = 0..L) and diagonal[j] = T[L-1][j]
(j = 0..L-1).  For W = (12)^k, L = 2k.  D is the fixed period-28 sequence
below, and the closed form S(k) is

    column[i]   = D[(2k - i) mod 28]      i = 0..2k
    diagonal[j] = D[(2k + j) mod 28]      j = 0..2k-1

i.e. T[2k-1][d] = D[(2k + d) mod 28] for every -2k <= d <= 2k-1.

The append recurrences (Endpoint.peek) are, for a symbol s,
    new_column[L] = BOUNDARY[s],  new_column[i] = CONE[column[i+1]][new_column[i+1]]
    new_diagonal[0] = new_column[0],  new_diagonal[j+1] = CONE[diagonal[j]][new_diagonal[j]]
Running m consecutive appends in lockstep gives one machine on {0..3}^m,
    STEP((x_1..x_m), z) = (CONE[z][x_1], CONE[x_1][x_2], ..., CONE[x_{m-1}][x_m]),
read bottom-up over the old column (z = column[2k], column[2k-1], ..., column[1])
and then old-end-first over the old diagonal (z = diagonal[0..2k-1]).  For each z
the map STEP(., z) is a bijection of {0..3}^m (triangular with bijective rows).
"""

from __future__ import annotations

import os
import sys
from itertools import product
from math import lcm

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from psi_kernel import BOUNDARY, CONE, Endpoint, psi  # noqa: E402

D = tuple(int(ch) for ch in "2120030303000312031112300323")
PERIOD = 28
DEPTH = 7  # PREREGISTRATION-PSI-ALTERNATING-DEPTH7.md: the seventh cut cell is inspected on every residue

CHECKS: list[tuple[str, bool]] = []


def check(name: str, ok: bool, witness: str = "") -> bool:
    CHECKS.append((name, ok))
    line = f"{'PASS' if ok else 'FAIL'} {name}"
    if witness:
        line += f"  [{witness}]"
    print(line, flush=True)
    return ok


def step(state: tuple[int, ...], z: int) -> tuple[int, ...]:
    out = [CONE[z][state[0]]]
    for l in range(1, len(state)):
        out.append(CONE[state[l - 1]][state[l]])
    return tuple(out)


def alternating(k: int) -> Endpoint:
    e = Endpoint()
    for x in (1, 2) * k:
        e.append(x)
    return e


def high(c: int) -> int:
    return c >> 1


# ---------------------------------------------------------------- 0. tables
def check_tables() -> None:
    check(
        "cone_boundary_tables",
        CONE == ((0, 1, 3, 2), (3, 2, 1, 0), (3, 2, 0, 1), (3, 2, 1, 0)) and BOUNDARY == (3, 2, 1, 0),
        f"CONE={CONE} BOUNDARY={BOUNDARY}",
    )
    check("cone_rows_are_permutations", all(sorted(row) == [0, 1, 2, 3] for row in CONE))
    law = all(high(CONE[L][R]) == (high(R) ^ 1 ^ (L == 0)) for L in range(4) for R in range(4))
    check("high_bit_law_H(CONE[L][R])=H(R)+1+[L==0]", law)
    check(
        "boundary_seeds_have_opposite_high_bits",
        high(BOUNDARY[1]) != high(BOUNDARY[2]),
        f"BOUNDARY[1]={BOUNDARY[1]} BOUNDARY[2]={BOUNDARY[2]}",
    )


# ---------------------------------------------------------- 1. S(k) directly
def check_closed_form_direct(kmax: int = 200) -> None:
    e = alternating(2)
    bad = None
    for k in range(2, kmax + 1):
        if k > 2:
            e.append(1)
            e.append(2)
        col = [D[(2 * k - i) % PERIOD] for i in range(2 * k + 1)]
        dia = [D[(2 * k + j) % PERIOD] for j in range(2 * k)]
        if e.column != col or e.diagonal != dia:
            bad = k
            break
    check(f"S(k)_direct_k=2..{kmax}", bad is None, "" if bad is None else f"first failure k={bad}")


# ------------------------------------------------- 2. induction S(k) => S(k+1)
def column_sigma() -> list[tuple[int, int]]:
    """Joint column state sigma(t) after reading D[0..t-1], seeded at index 2k."""
    st = (BOUNDARY[1], CONE[1][BOUNDARY[2]])
    states = [st]
    for t in range(2 * PERIOD):
        st = step(st, D[t % PERIOD])
        states.append(st)
    return states


def check_column_step(states: list[tuple[int, int]]) -> None:
    bottom = (2 == D[0]) and (BOUNDARY[2] == D[1]) and (CONE[1][BOUNDARY[2]] == D[2])
    check("column_step_bottom_three_cells", bottom, f"D[0..2]={D[:3]} appended=2, BOUNDARY[2]={BOUNDARY[2]}, CONE[1][BOUNDARY[2]]={CONE[1][BOUNDARY[2]]}")
    outputs = all(states[t + 1][1] == D[(t + 3) % PERIOD] for t in range(PERIOD))
    check("column_step_outputs_one_period", outputs)
    check("column_step_state_return_sigma(28)=sigma(0)", states[PERIOD] == states[0], f"sigma(0)={states[0]} sigma(28)={states[PERIOD]}")


def check_diagonal_step(states: list[tuple[int, int]]) -> None:
    for r in range(14):
        tau0 = states[(2 * r) % PERIOD]
        phase = (2 * r) % PERIOD
        st = tau0
        ok = st[1] == D[(phase + 2) % PERIOD]
        for j in range(PERIOD):
            st = step(st, D[(phase + j) % PERIOD])
            ok = ok and st[1] == D[(phase + 2 + j + 1) % PERIOD]
        ret = st == tau0
        check(f"diagonal_step_r={r:02d}_outputs_and_return", ok and ret, f"tau0={tau0} tau28={st} outputs_ok={ok}")


# ------------------------------------------ 3. lockstep machines for the cut
def column_init(symbols: tuple[int, ...]) -> tuple[int, ...]:
    """Lockstep state (new^(1)[2k], ..., new^(m)[2k]) from the bottom triangle.

    new^(l) is the column produced by the l-th append; below index 2k it is
    seeded by BOUNDARY[s_l] at index 2k+l-1 and reads the (l-1)-th column, whose
    entry at index 2k+l-1 is the appended symbol s_{l-1} itself.
    """
    rows: list[list[int]] = []
    for l, s in enumerate(symbols, start=1):
        arr = [0] * l
        arr[l - 1] = BOUNDARY[s]
        for o in range(l - 2, -1, -1):
            left = rows[l - 2][o + 1] if o + 1 <= l - 2 else symbols[l - 2]
            arr[o] = CONE[left][arr[o + 1]]
        rows.append(arr)
    return tuple(row[0] for row in rows)


def lockstep_cuts(k: int, symbols: tuple[int, ...]) -> tuple[tuple[int, ...], tuple[int, ...]]:
    st = column_init(symbols)
    for t in range(2 * k):
        st = step(st, D[t % PERIOD])
    seed = st
    for j in range(2 * k):
        st = step(st, D[(2 * k + j) % PERIOD])
    return seed, st


def kernel_cuts(e: Endpoint, symbols: tuple[int, ...]) -> tuple[tuple[int, ...], tuple[int, ...]]:
    n = e.length
    ee = e.clone()
    seeds, cuts = [], []
    for s in symbols:
        col, dia = ee.peek(s)
        seeds.append(col[0])
        cuts.append(dia[n])
        ee.append(s)
    return tuple(seeds), tuple(cuts)


def check_lockstep_matches_kernel(kmax: int = 30) -> None:
    e = alternating(2)
    bad = None
    for k in range(2, kmax + 1):
        if k > 2:
            e.append(1)
            e.append(2)
        for symbols in product((1, 2), repeat=DEPTH):
            if kernel_cuts(e, symbols) != lockstep_cuts(k, symbols):
                bad = (k, symbols)
                break
        if bad:
            break
    check(f"lockstep_matches_kernel_all_64_patterns_k=2..{kmax}", bad is None, "" if bad is None else f"k,S={bad}")


def one_period_map(m: int, phase: int) -> dict[tuple[int, ...], tuple[int, ...]]:
    table = {}
    for x in product(range(4), repeat=m):
        st = x
        for j in range(PERIOD):
            st = step(st, D[(phase + j) % PERIOD])
        table[x] = st
    return table


def perm_order(table: dict) -> int:
    seen: set = set()
    order = 1
    for x in table:
        if x in seen:
            continue
        y, length = x, 0
        while y not in seen:
            seen.add(y)
            y = table[y]
            length += 1
        order = lcm(order, length)
    return order


def check_one_period_orders() -> int:
    orders = []
    for phase in range(0, PERIOD, 2):
        orders.append(perm_order(one_period_map(DEPTH, phase)))
    order = max(orders)
    check(
        f"one_period_map_orders_all_even_phases_m={DEPTH}",
        all(o == order for o in orders) and all(order % o == 0 for o in orders),
        f"orders by even phase = {orders}",
    )
    return order


# ------------------------------------------------------------- 4. the census
def forced_cuts(e: Endpoint, depth: int) -> tuple[tuple[int, ...], tuple[int, ...]]:
    """First `depth` H-forced appends after endpoint e: (symbols, cut cells)."""
    n = e.length
    ee = e.clone()
    symbols, cuts = [], []
    for _ in range(depth):
        hi = [(s, dia[n]) for s in (1, 2) for _, dia in (ee.peek(s),) if high(dia[n]) == 1]
        assert len(hi) == 1, (n, hi)
        s, cell = hi[0]
        ee.append(s)
        symbols.append(s)
        cuts.append(cell)
    return tuple(symbols), tuple(cuts)


def k_e(defect: tuple[int, ...], c: int) -> int:
    return next((j for j, b in enumerate(defect) if b != (c & 1)), len(defect))


def census(kmax: int) -> dict[int, tuple[tuple[int, ...], tuple[int, ...]]]:
    e = alternating(2)
    out = {}
    for k in range(2, kmax + 1):
        if k > 2:
            e.append(1)
            e.append(2)
        out[k] = forced_cuts(e, DEPTH)
    return out


def minimal_period(seq: list, candidates: list[int]) -> int | None:
    for p in sorted(candidates):
        if all(seq[i] == seq[i + p] for i in range(len(seq) - p)):
            return p
    return None


def main() -> int:
    print(f"D = {''.join(map(str, D))}  (period {PERIOD})")
    check_tables()
    check_closed_form_direct(200)
    states = column_sigma()
    check_column_step(states)
    check_diagonal_step(states)
    check_lockstep_matches_kernel(30)
    order = check_one_period_orders()
    P_rigorous = 14 * order
    print(f"rigorous period bound: P0 = 14 * {order} = {P_rigorous}  (cut vector of every fixed pattern is P0-periodic in k for k >= 2)")

    kmax = 1 + 2 * P_rigorous
    data = census(kmax)
    keys = sorted(data)
    check("census_forcing_unique_at_every_step", True, f"k=2..{kmax}, {DEPTH} steps each, asserted inside forced_cuts")

    # the log values of alt_family.py, recomputed through psi() for k <= 60
    agree = True
    for k in range(2, 61):
        q, d = psi((1, 2) * k)
        sym, cuts = data[k]
        L = min(DEPTH, len(q))
        if q[:L] != sym[:L] or tuple(c & 1 for c in cuts[:L]) != d[:L]:
            agree = False
            break
    check("census_agrees_with_psi()_k=2..60", agree)

    block = [data[k][1] for k in range(2, 2 + P_rigorous)]
    ext = [data[k][1] for k in range(2 + P_rigorous, 2 + 2 * P_rigorous)]
    check(f"cut_vector_P0_periodic_confirmed_by_kernel_k=2..{kmax}", block == ext)

    divisors = [p for p in range(1, P_rigorous + 1) if P_rigorous % p == 0]
    P = minimal_period(block, divisors)
    check("cut_vector_minimal_period_divides_P0", P is not None, f"P={P}")
    assert P is not None
    symbols_block = [data[k][0] for k in range(2, 2 + P_rigorous)]
    P_sym = minimal_period(symbols_block, divisors)
    print(f"minimal period of the seven cut cells on k >= 2: P = {P}; of the seven forced symbols: {P_sym}")

    kE2 = {k: k_e(tuple(c & 1 for c in data[k][1]), 2) for k in keys}
    kE3 = {k: k_e(tuple(c & 1 for c in data[k][1]), 3) for k in keys}
    m2, m3 = max(kE2.values()), max(kE3.values())
    arg2 = [k for k in keys if kE2[k] == m2][:8]
    arg3 = [k for k in keys if kE3[k] == m3][:8]
    print(f"k_E(2): max {m2} at k in {arg2}...; k_E(3): max {m3} at k in {arg3}...  (k = 2..{kmax})")
    hist2 = {v: sum(1 for k in keys if kE2[k] == v) for v in sorted(set(kE2.values()))}
    hist3 = {v: sum(1 for k in keys if kE3[k] == v) for v in sorted(set(kE3.values()))}
    print(f"histogram k_E(2) over k=2..{kmax}: {hist2}")
    print(f"histogram k_E(3) over k=2..{kmax}: {hist3}")
    check(f"k_E(2)<=3_all_residues_mod_{P}_and_k=2..{kmax}", m2 <= 3, f"max={m2}")
    check(f"k_E(3)<=6_all_residues_mod_{P}_and_k=2..{kmax}", m3 <= 6, f"max={m3}")
    check("k_E_2_periodic_with_period_P", all(kE2[k] == kE2[k + P] for k in range(2, kmax + 1 - P)))
    check("k_E_3_periodic_with_period_P", all(kE3[k] == kE3[k + P] for k in range(2, kmax + 1 - P)))
    p2 = minimal_period([kE2[k] for k in range(2, 2 + P_rigorous)], divisors)
    p3 = minimal_period([kE3[k] for k in range(2, 2 + P_rigorous)], divisors)
    print(f"minimal period of k_E(2): {p2}; of k_E(3): {p3}  (on k >= 2)")
    print("first 60 values k_E(2):", " ".join(str(kE2[k]) for k in range(2, 62)))
    print("first 60 values k_E(3):", " ".join(str(kE3[k]) for k in range(2, 62)))

    # spot checks far outside the census, straight from the kernel
    spots = [5000 + (P * 3) // 2, 7777, 10000]
    ok = True
    for k in spots:
        e = alternating(k)
        sym, cuts = forced_cuts(e, DEPTH)
        pred = data[2 + ((k - 2) % P)]
        if (sym, cuts) != pred:
            ok = False
            print(f"  spot k={k}: kernel {sym},{cuts} vs predicted {pred}")
    check(f"spot_checks_kernel_vs_residue_mod_{P}_k={spots}", ok)

    failed = [name for name, ok in CHECKS if not ok]
    print()
    if failed:
        print(f"KILL FIRED: {len(failed)} check(s) failed: {failed}")
        return 1
    print(f"ALL {len(CHECKS)} CHECKS PASS: (PSI) holds on (12)^k for every k >= 2 with k_E(2) <= {m2}, k_E(3) <= {m3}; cut cells depend on k mod {P} only.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
