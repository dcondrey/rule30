#!/usr/bin/env python3
"""Exact dictionary between the forward form and the endpoint form.

Forward form: Rule 30 on the left half-plane i <= -1 with the centre pinned,
x(t, 0) = t mod 2, and column -1 given: x(t, -1) = l_t.  Left-permutivity
x(t, i-1) = x(t+1, i) XOR (x(t, i) OR x(t, i+1)) determines every cell of the
backward cone t - i <= t_max + 1 from l_(-1..t_max).  A rho word gives
l_(2k) = 1 - rho_k and l_(odd) = 1 (the pin, extended to t = -1).

Endpoint form: psi_kernel's triangle T[u][d], u = 0..L-1, d in [-u-1, u],
T[u][-u-1] = e_u, T[u][-u] = BOUNDARY[e_u], T[u][d] = CONE[T[u-1][d-1]][T[u][d-1]].

Pre-registration: PREREGISTRATION-FORWARD-ENDPOINT-DICTIONARY.md.  Every check
prints one line 'CHECK <name>: PASS|FAIL ...'; the exit code is 0 iff all pass.
"""
from __future__ import annotations

import itertools
import sys
import time
from pathlib import Path

import numpy as np

P1 = Path("experiments/rule30/p1-period2-invariant")
sys.path.insert(0, str(P1))
sys.dont_write_bytecode = True

from psi_kernel import CONE, BOUNDARY, Endpoint, psi  # noqa: E402
from seam_history_inheritance import run as sh_run  # noqa: E402

FAILURES: list[str] = []
T0 = time.time()


def check(name: str, ok: bool, detail: str = "") -> None:
    tag = "PASS" if ok else "FAIL"
    print(f"CHECK {name}: {tag} {detail}".rstrip(), flush=True)
    if not ok:
        FAILURES.append(name)


# ---------------------------------------------------------------- forward form

class HalfPlane:
    """Pinned left half-plane determined by column -1.

    col maps t -> l_t on a contiguous range [-1, t_max].  x(t, 0) = t mod 2.
    Cells outside the backward cone raise KeyError.
    """

    def __init__(self, col: dict[int, int]) -> None:
        self.col = col
        self.t_max = max(col)
        self.memo: dict[tuple[int, int], int] = {}

    def x(self, t: int, i: int) -> int:
        if t < -1 or i > 0:
            raise KeyError((t, i))
        if i == 0:
            return t & 1
        if i == -1:
            return self.col[t]
        key = (t, i)
        value = self.memo.get(key)
        if value is None:
            value = self.x(t + 1, i + 1) ^ (self.x(t, i + 1) | self.x(t, i + 2))
            self.memo[key] = value
        return value

    def pair(self, t: int, i: int) -> int:
        """2 x(t, i) + x(t, i-1): the aligned symbol of RESULTS-CARRY.md."""
        return 2 * self.x(t, i) + self.x(t, i - 1)


def column_from_endpoint(e: tuple[int, ...]) -> dict[int, int]:
    """e_k = (x(2k,-1), x(2k,-2)) = (l_2k, l_2k XOR l_2k+1), so l_2k = H, l_2k+1 = H XOR Lo."""
    col = {-1: 1}
    for k, s in enumerate(e):
        h, lo = s >> 1, s & 1
        col[2 * k] = h
        col[2 * k + 1] = h ^ lo
    return col


def column_from_rho(bits: str) -> dict[int, int]:
    col = {-1: 1}
    for k, b in enumerate(bits):
        col[2 * k] = 1 - int(b)
        col[2 * k + 1] = 1
    return col


def endpoint_bits(e: tuple[int, ...]) -> str:
    """constant_tail_actual_frontier.endpoint_bits: state 1 -> rho 1, state 2 -> rho 0."""
    return "".join("1" if s == 1 else "0" for s in e)


# --------------------------------------------------------------- endpoint form

def triangle(e: tuple[int, ...]) -> dict[tuple[int, int], int]:
    """T[u][d] for u < len(e), -u-1 <= d <= u, read off psi_kernel.Endpoint."""
    tri: dict[tuple[int, int], int] = {}
    state = Endpoint()
    for u, s in enumerate(e):
        state.append(s)
        assert len(state.column) == u + 2 and len(state.diagonal) == u + 1
        for k in range(u + 2):
            tri[(u, -k)] = state.column[k]
        assert state.diagonal[0] == state.column[0]
        for k in range(u + 1):
            tri[(u, k)] = state.diagonal[k]
    return tri


def triangle_from_recurrence(e: tuple[int, ...]) -> dict[tuple[int, int], int]:
    """The recurrence as written in RESULTS-PSI-ANCESTRY-LAW.md section 1."""
    tri: dict[tuple[int, int], int] = {}
    for u, s in enumerate(e):
        tri[(u, -u - 1)] = s
        tri[(u, -u)] = BOUNDARY[s]
        for d in range(-u + 1, u + 1):
            tri[(u, d)] = CONE[tri[(u - 1, d - 1)]][tri[(u, d - 1)]]
    return tri


# ------------------------------------------------------------------- readings

def read_h_right(hp: HalfPlane, t: int, i: int) -> int:
    return 2 * hp.x(t, i) + hp.x(t, i - 1)


def read_h_left(hp: HalfPlane, t: int, i: int) -> int:
    return 2 * hp.x(t, i - 1) + hp.x(t, i)


def read_v_down(hp: HalfPlane, t: int, i: int) -> int:
    return 2 * hp.x(t, i) + hp.x(t + 1, i)


def read_v_up(hp: HalfPlane, t: int, i: int) -> int:
    return 2 * hp.x(t + 1, i) + hp.x(t, i)


READINGS = {
    "(x(t,i), x(t,i-1))": read_h_right,
    "(x(t,i-1), x(t,i))": read_h_left,
    "(x(t,i), x(t+1,i))": read_v_down,
    "(x(t+1,i), x(t,i))": read_v_up,
}


def binary_endpoints(max_len: int):
    for length in range(1, max_len + 1):
        for e in itertools.product((1, 2), repeat=length):
            yield e


def four_state_endpoints(max_len: int):
    for length in range(1, max_len + 1):
        for e in itertools.product(range(4), repeat=length):
            yield e


def matches(cand, data, restrict_t_nonneg: bool) -> tuple[bool, tuple | None]:
    a, b, g, a2, b2, g2, reading = cand
    read = READINGS[reading]
    for e, hp, tri in data:
        for (u, d), value in tri.items():
            t = a * u + b * d + g
            i = a2 * u + b2 * d + g2
            if restrict_t_nonneg and (u - d - 1) < 0:
                continue
            try:
                got = read(hp, t, i)
            except KeyError:
                return False, (e, u, d, "outside cone", (t, i))
            if got != value:
                return False, (e, u, d, value, got, (t, i))
    return True, None


# ------------------------------------------------------------ search (part 2)

def part2_search() -> tuple | None:
    print("== part 2: affine search over the pre-registered box ==")
    data = []
    for e in binary_endpoints(8):
        hp = HalfPlane(column_from_endpoint(e))
        data.append((e, hp, triangle(e)))
    cells = sum(len(tri) for _, _, tri in data)
    print(f"binary endpoints of length <= 8: {len(data)}, triangle cells: {cells}")

    # the recurrence as written in the psi doc agrees with the kernel
    ok = all(triangle_from_recurrence(e) == tri for e, _, tri in data)
    check("E0_triangle_recurrence_equals_kernel", ok, f"{len(data)} endpoints")

    box = itertools.product(
        range(-2, 3), range(-2, 3), range(-4, 5), range(-2, 3), range(-2, 3), range(-4, 5),
        READINGS.keys(),
    )
    survivors = []
    survivors_t_nonneg = []
    count = 0
    for cand in box:
        count += 1
        ok, _ = matches(cand, data, restrict_t_nonneg=False)
        if ok:
            survivors.append(cand)
        ok2, _ = matches(cand, data, restrict_t_nonneg=True)
        if ok2:
            survivors_t_nonneg.append(cand)
    print(f"candidates tested: {count}")
    print(f"survivors on the full triangle (d in [-u-1, u]): {survivors}")
    print(f"survivors on the cells with t = u-d-1 >= 0 only:  {survivors_t_nonneg}")
    expected = (1, -1, -1, -1, -1, -2, "(x(t,i), x(t,i-1))")
    check("D1_unique_affine_match", len(survivors) == 1 and survivors[0] == expected,
          f"survivors={survivors}")
    check("D1b_unique_match_without_row_minus_one",
          len(survivors_t_nonneg) == 1 and survivors_t_nonneg[0] == expected,
          f"survivors={survivors_t_nonneg}")
    if len(survivors) != 1:
        # kill: report the first mismatch of the predicted map
        ok, why = matches(expected, data, restrict_t_nonneg=False)
        print(f"KILL: predicted map first mismatch: {why}")
        return None
    return survivors[0]


def pin_window_intact(e: tuple[int, ...], u: int, d: int) -> bool:
    """T[u][d] reads l_t for t in [u-d-1, 2u+1]; the endpoint form feeds the boundary
    symbol 3 at every odd time 2k+1 <= 2u-1 in that range, i.e. assumes e_k in {1,2}
    for those k.  e_u itself is unconstrained (its low bit is l_2u XOR l_2u+1)."""
    lo = max(0, (u - d - 2 + 1) // 2)  # smallest k with 2k+1 >= u-d-1
    return all(e[k] in (1, 2) for k in range(lo, u))


def part2_extend(cand) -> None:
    """Scope on four-state endpoints of length <= 7 (psi_kernel's gate domain): the
    identity holds at every cell whose pin window is intact and fails somewhere else."""
    a, b, g, a2, b2, g2, reading = cand
    read = READINGS[reading]
    n_end = n_ok_cells = n_bad_cells = n_broken_cells = n_broken_mismatch = 0
    first_bad = None
    first_broken_mismatch = None
    for e in four_state_endpoints(7):
        hp = HalfPlane(column_from_endpoint(e))
        tri = triangle(e)
        n_end += 1
        for (u, d), value in tri.items():
            t, i = a * u + b * d + g, a2 * u + b2 * d + g2
            got = read(hp, t, i)
            if pin_window_intact(e, u, d):
                if got == value:
                    n_ok_cells += 1
                else:
                    n_bad_cells += 1
                    first_bad = first_bad or (e, u, d, value, got)
            else:
                n_broken_cells += 1
                if got != value:
                    n_broken_mismatch += 1
                    first_broken_mismatch = first_broken_mismatch or (e, u, d, value, got)
    check("D2_identity_on_four_state_endpoints_len_le_7_where_pin_window_intact",
          n_bad_cells == 0,
          f"{n_end} endpoints; intact cells {n_ok_cells} agree, {n_bad_cells} disagree "
          f"(first {first_bad}); broken-pin cells {n_broken_cells}, of which "
          f"{n_broken_mismatch} disagree (first {first_broken_mismatch})")
    check("D3_symbols_0_and_3_are_not_configurations", n_broken_mismatch > 0,
          f"first broken-pin mismatch {first_broken_mismatch}")


def part2_binary_len10(cand) -> None:
    """The hypothesis as pre-registered names length <= 10; the kill named 8."""
    n_end = n_cells = 0
    first_bad = None
    for length in (9, 10):
        for e in itertools.product((1, 2), repeat=length):
            hp = HalfPlane(column_from_endpoint(e))
            tri = triangle(e)
            ok, why = matches(cand, [(e, hp, tri)], restrict_t_nonneg=False)
            n_end += 1
            n_cells += len(tri)
            if not ok and first_bad is None:
                first_bad = why
    check("D1c_identity_on_binary_endpoints_len_9_10", first_bad is None,
          f"{n_end} endpoints, {n_cells} cells, first mismatch={first_bad}")


def width_of(n: int, c: int) -> int:
    return 2 * n + 3 if c == 2 else 2 * n + 4


def part3_constant_cut_implies_finite() -> None:
    """F1: if T[n+j][n] = c for j = 1..L-1-n then rows t = 0..L-2-n are finite with the
    leading edge of a width-w_c seed; if also T[n][n] = c then row -1 is finite too."""
    n_inst = n_inst0 = n_inst1 = 0
    bad = None
    bad1 = None
    for e in binary_endpoints(9):
        L = len(e)
        tri = triangle(e)
        hp = HalfPlane(column_from_endpoint(e))
        for n in range(0, L - 1):
            for c in (2, 3):
                if not all(tri[(n + j, n)] == c for j in range(1, L - n)):
                    continue
                n_inst += 1
                w = width_of(n, c)
                rows = list(range(0, L - 1 - n))
                if tri[(n, n)] == c:
                    n_inst0 += 1
                    rows.append(-1)
                for t in rows:
                    edge = -(w + t)  # leftmost 1 of a width-w seed at time t
                    ok = hp.x(t, edge) == 1 and (c == 2 or hp.x(t, edge + 1) == 1)
                    i = edge - 1
                    while ok and t - i <= 2 * L:
                        ok = hp.x(t, i) == 0
                        i -= 1
                    if not ok:
                        bad = bad or (e, n, c, t)
                # side case from CONE[1][3] = 0: c = 3 with cut_0 = 1 gives row -1 finite
                # with leading 10 at -(2n+3), -(2n+2)
                if c == 3 and tri[(n, n)] == 1:
                    n_inst1 += 1
                    ok = hp.x(-1, -(2 * n + 3)) == 1 and hp.x(-1, -(2 * n + 2)) == 0
                    i = -(2 * n + 4)
                    while ok and -1 - i <= 2 * L:
                        ok = hp.x(-1, i) == 0
                        i -= 1
                    if not ok:
                        bad1 = bad1 or (e, n)
    check("F1_constant_cut_at_depth_n_implies_finite_rows_of_width_2n3_or_2n4", bad is None,
          f"{n_inst} (e, n, c) instances with cut c at j >= 1, {n_inst0} also at j = 0, "
          f"first bad={bad}")
    check("F1_nonvacuous", n_inst > 0 and n_inst0 > 0)
    check("F1b_c3_with_cut0_eq_1_gives_finite_row_minus_one_with_leading_10", bad1 is None,
          f"{n_inst1} instances, first bad={bad1}")


def part2_rho_interface() -> None:
    """column_from_rho and column_from_endpoint agree on binary endpoints."""
    ok = all(column_from_rho(endpoint_bits(e)) == column_from_endpoint(e)
             for e in binary_endpoints(8))
    check("D0_rho_bits_equal_endpoint_column", ok, "510 endpoints")


# ------------------------------------------------------- consequences (part 3)

def coords(u: int, d: int) -> tuple[int, int]:
    return u - d - 1, -(u + d + 2)


def part3_h_forcing() -> None:
    """Q_n(W)_j and Psi_n(W)_j in forward coordinates, all binary W with n <= 8."""
    n_words = 0
    n_steps = 0
    bad = None
    for n in range(1, 9):
        for W in itertools.product((1, 2), repeat=n):
            Q, Psi = psi(W)
            col = column_from_endpoint(W)
            for j in range(n + 2):
                t, i = coords(n + j, n)  # = (j-1, -(2n+j+2))
                hits = []
                for b0 in (0, 1):
                    col2 = dict(col)
                    col2[2 * (n + j)] = b0
                    col2[2 * (n + j) + 1] = 1
                    hp = HalfPlane(col2)
                    if hp.x(t, i) == 1:
                        hits.append((b0, hp.x(t, i - 1)))
                if len(hits) != 1:
                    bad = bad or (W, j, "hits", hits)
                    break
                b0, low = hits[0]
                symbol = 1 if b0 == 0 else 2
                if symbol != Q[j] or low != Psi[j]:
                    bad = bad or (W, j, symbol, Q[j], low, Psi[j])
                    break
                col[2 * (n + j)] = b0
                col[2 * (n + j) + 1] = 1
                n_steps += 1
            n_words += 1
    check("H1_forcing_is_cell_on_antidiagonal_t_plus_i_eq_minus_2n_minus_3", bad is None,
          f"{n_words} sources, {n_steps} forced steps, first bad={bad}")


def part3_cut_cell() -> None:
    """cut_j(W Q) = T[n+j][n] equals the pair at (j-1, -(2n+j+2)) for every prefix split."""
    n_checks = 0
    bad = None
    for e in binary_endpoints(8):
        hp = HalfPlane(column_from_endpoint(e))
        L = len(e)
        for n in range(0, L):
            j = L - 1 - n
            state = Endpoint()
            for s in e[:-1]:
                state.append(s)
            _, diag = state.peek(e[-1])
            cut = diag[n]
            t, i = coords(n + j, n)
            got = hp.pair(t, i)
            n_checks += 1
            if got != cut:
                bad = bad or (e, n, j, cut, got)
    check("C1_cut_cell_is_pair_at_j_minus_1_and_minus_2n_minus_j_minus_2", bad is None,
          f"{n_checks} (endpoint, n) pairs, first bad={bad}")


def hard_core_words(n: int):
    for W in itertools.product((1, 2), repeat=n):
        if all(not (a == b == 1) for a, b in zip(W, W[1:])):
            yield W


def binary_words(n: int):
    yield from itertools.product((1, 2), repeat=n)


def forward_forced_run(W: tuple[int, ...], c: int, cap: int) -> tuple[int, tuple[int, ...], list]:
    """run_c(W) from the forward object alone: at step j choose (l_2k, l_2k+1), k = n+j,
    so that the pair at (j-1, -(2n+j+2)) equals c; continue while l_2k+1 = 1 (pin) and
    the hard-core junction holds (not l_2k-2 = l_2k = 0).  W may be any binary word
    (the wide grammar); its interior 11 pairs are not checked, as in
    seam_history_inheritance.run."""
    n = len(W)
    col = column_from_endpoint(W)
    forced = []
    symbols4 = []
    for j in range(cap):
        k = n + j
        t, i = coords(k, n)
        hits = []
        for b0, b1 in itertools.product((0, 1), repeat=2):
            col2 = dict(col)
            col2[2 * k] = b0
            col2[2 * k + 1] = b1
            if HalfPlane(col2).pair(t, i) == c:
                hits.append((b0, b1))
        assert len(hits) == 1, (W, c, j, hits)
        b0, b1 = hits[0]
        symbols4.append(2 * b0 + (b0 ^ b1))
        if b1 == 0:
            break
        if b0 == 0 and col[2 * k - 2] == 0:
            break
        forced.append(1 if b0 == 0 else 2)
        col[2 * k] = b0
        col[2 * k + 1] = b1
    return len(forced), tuple(forced), symbols4


def step_row(row: list[int], t: int) -> list[int]:
    """One Rule 30 step of a finite left row; row[q] is position -(len)+q; x(t,0) = t mod 2."""
    L = len(row)
    ext = [0] + row + [t & 1]  # positions -(L+1) .. 0
    new = []
    for q in range(L + 1):  # new position -(L+1)+q, ext index q+1... use ext directly
        left = ext[q - 1] if q >= 1 else 0
        new.append(left ^ (ext[q] | ext[q + 1]))
    return new


def evolve_column(row0: list[int], t_max: int) -> list[int]:
    """l_t = x(t, -1) for t = 0..t_max from a finite time-0 row."""
    col = []
    row = list(row0)
    for t in range(t_max + 1):
        col.append(row[-1])
        row = step_row(row, t)
    return col


def backward_row(row0: list[int], depth: int) -> dict[int, int]:
    """x(-1, i) for i = 0, -1, ..., -depth from the time-0 row and the pin (1,1) at t = -1."""
    w = len(row0)

    def x0(i: int) -> int:
        return row0[w + i] if -w <= i <= -1 else 0

    xm = {0: 1, -1: 1}
    for i in range(-2, -depth - 1, -1):
        xm[i] = x0(i + 1) ^ (xm[i + 1] | xm[i + 2])
    return xm


def seed_of(W: tuple[int, ...], c: int) -> list[int]:
    """The finite time-0 row of width 2n+3 (c=2) or 2n+4 with leading 11 (c=3) whose
    first 2n column values encode W and whose cut_0 equals c."""
    n = len(W)
    col = column_from_endpoint(W)
    t, i = coords(n, n)  # (-1, -(2n+2))
    hits = []
    for b0, b1 in itertools.product((0, 1), repeat=2):
        col2 = dict(col)
        col2[2 * n] = b0
        col2[2 * n + 1] = b1
        if HalfPlane(col2).pair(t, i) == c:
            hits.append((b0, b1))
    assert len(hits) == 1
    col[2 * n], col[2 * n + 1] = hits[0]
    hp = HalfPlane(col)
    inner = [hp.x(0, i) for i in range(-(2 * n + 2), 0)]  # positions -(2n+2)..-1
    lead = [1] if c == 2 else [1, 1]
    return lead + inner


def survival_from(e: list[int], start: int) -> int:
    """S_start(e): consecutive k >= start with e_k in {1,2} and, for k >= 1, not
    (e_{k-1} = e_k = 1).  The junction at k = start is checked against e_{start-1}."""
    count = 0
    for k in range(start, len(e)):
        if e[k] not in (1, 2):
            break
        if k > 0 and e[k - 1] == 1 and e[k] == 1:
            break
        count += 1
    return count


def part3_run() -> dict[tuple[str, int, int], int]:
    """run_c(W) three ways: all hard-core W (n <= 10) and all binary W (n <= 10), both c."""
    n_words = 0
    bad = None
    bad_f2 = None
    n_f2 = 0
    max_run = 0
    D: dict[tuple[str, int, int], int] = {}
    for n in range(1, 11):
        for c in (2, 3):
            best_hc = 0
            best_wide = 0
            for W in binary_words(n):
                hc = all(not (a == b == 1) for a, b in zip(W, W[1:]))
                cap = 3 * n + 8
                state = Endpoint()
                for s in W:
                    state.append(s)
                r_ref, f_ref = sh_run(state, W, n, c, "wide", cap)
                r_fwd, f_fwd, _ = forward_forced_run(W, c, cap)
                row0 = seed_of(W, c)
                colw = evolve_column(row0, 2 * (n + cap) + 1)
                e = [2 * colw[2 * k] + (colw[2 * k] ^ colw[2 * k + 1]) for k in range(n + cap)]
                prefix_ok = tuple(e[:n]) == W
                # cut_0 of the seed, forward: pair at (-1, -(2n+2)) from the backward row
                xm = backward_row(row0, 2 * n + 3)
                cut0 = 2 * xm[-(2 * n + 2)] + xm[-(2 * n + 3)]
                r_seed = survival_from(e, n)
                f_seed = tuple(e[n:n + r_seed])
                if not (r_ref == r_fwd == r_seed and f_ref == f_fwd == f_seed and prefix_ok
                        and cut0 == c and r_ref < cap):
                    bad = bad or (W, c, r_ref, r_fwd, r_seed, f_ref, f_fwd, f_seed, prefix_ok, cut0)
                # F2: the finite seed has cut_j = c at every j whose pin window is intact
                m = 0
                while e[n + m] in (1, 2):
                    m += 1
                for j in range(m + 1):
                    if triangle(tuple(e[:n + j + 1]))[(n + j, n)] != c:
                        f2_bad = (W, c, j)
                        break
                else:
                    f2_bad = None
                if f2_bad is not None:
                    bad_f2 = bad_f2 or f2_bad
                n_f2 += m + 1
                max_run = max(max_run, r_ref)
                best_wide = max(best_wide, r_ref)
                if hc:
                    best_hc = max(best_hc, r_ref)
                n_words += 1
            D[("hc", n, c)] = best_hc
            D[("wide", n, c)] = best_wide
    check("R1_run_equals_forward_forced_pair_run_and_seed_survival_all_binary_W_n_le_10",
          bad is None, f"{n_words} (W, c) pairs, max run {max_run}, first bad={bad}")
    check("F2_finite_seed_has_constant_cut_c_while_pins_intact", bad_f2 is None,
          f"{n_f2} cut cells over {n_words} seeds, first bad={bad_f2}")
    print("D_n(c) = max_W run_c(W) from seam_history_inheritance.run, hard-core W and all binary W:")
    for n in range(1, 11):
        print(f"  n={n:2d}  D^hc_n(2)={D[('hc', n, 2)]:2d}  D^hc_n(3)={D[('hc', n, 3)]:2d}   "
              f"D^wide_n(2)={D[('wide', n, 2)]:2d}  D^wide_n(3)={D[('wide', n, 3)]:2d}")
    # RESULTS-EVENTUAL-CONSTANT-TAIL.md section 8, table after (9): max s_c(W), |W| = 1..10
    ect = {2: [0, 1, 1, 2, 1, 2, 4, 3, 2, 4], 3: [1, 1, 4, 2, 2, 2, 4, 3, 8, 6]}
    ok = all(D[("hc", n, c)] == ect[c][n - 1] for n in range(1, 11) for c in (2, 3))
    check("R0a_hard_core_deepest_runs_match_EVENTUAL_CONSTANT_TAIL_section8_n1_10", ok)
    # seam_history_inheritance.controls(), table from RESULTS-RW-LINEAR-SLACK.md section 3
    ctrl = {7: (4, 4), 8: (3, 6), 9: (4, 8), 10: (5, 7)}
    ok = all((D[("wide", n, 2)], D[("wide", n, 3)]) == v for n, v in ctrl.items())
    check("R0b_wide_deepest_runs_match_seam_history_inheritance_control_table_n7_10", ok,
          f"{[(n, D[('wide', n, 2)], D[('wide', n, 3)]) for n in ctrl]}")
    # hard-core sources only, n = 11..19, for the width-40 cross-check of part 5
    for n in range(11, 20):
        for c in (2, 3):
            best = 0
            for W in hard_core_words(n):
                state = Endpoint()
                for s in W:
                    state.append(s)
                r, _ = sh_run(state, W, n, c, "wide", 3 * n + 8)
                assert r < 3 * n + 8
                best = max(best, r)
            D[("hc", n, c)] = best
    print("D^hc_n(c), n = 11..19:", [(n, D[("hc", n, 2)], D[("hc", n, 3)]) for n in range(11, 20)])
    ect_ext = {2: [4, 5, 5, 7, 7, 10, 10, 9, 7], 3: [4, 5, 5, 5, 6, 6, 5, 9, 8]}
    ok = all(D[("hc", n, c)] == ect_ext[c][n - 11] for n in range(11, 20) for c in (2, 3))
    check("R0c_hard_core_deepest_runs_match_EVENTUAL_CONSTANT_TAIL_section8_n11_19", ok)
    return D


def parse_log_M(path: Path, key: str) -> dict[int, int]:
    """Read 'w=NN ... key= MM' lines of a sibling census log."""
    import re
    out: dict[int, int] = {}
    pattern = re.compile(r"^w=\s*(\d+)\b.*?" + re.escape(key) + r"=\s*(\d+)")
    for line in path.read_text().splitlines():
        m = pattern.match(line)
        if m:
            out[int(m.group(1))] = int(m.group(2))
    return out


# ------------------------------------------------------ reconciliation (part 4)

def np_step(row: np.ndarray, t: int) -> np.ndarray:
    N, L = row.shape
    ext = np.zeros((N, L + 2), dtype=np.uint8)
    ext[:, 1:L + 1] = row
    ext[:, L + 1] = t & 1
    prev_left = np.zeros((N, L + 1), dtype=np.uint8)
    prev_left[:, 1:] = ext[:, 0:L]
    return prev_left ^ (ext[:, 0:L + 1] | ext[:, 1:L + 2])


def leading_true_count(ok: np.ndarray) -> np.ndarray:
    """ok has shape (K, N); return per column the number of leading True rows."""
    return np.cumprod(ok.astype(np.int64), axis=0).sum(axis=0)


def part4_reconciliation(D: dict[tuple[str, int, int], int], w_max: int = 18,
                         tsv_max: int = 14) -> None:
    print(f"== part 4: reconciliation census, all seeds of width 5..{w_max} ==")
    print("S_m(s) = consecutive k >= m with (L1)_k and, for k >= 1, not (e_k-1 = e_k = 1); "
          "S^L1_0(s) = consecutive k >= 0 with (L1)_k only (the census's survived count)")
    run_cache: dict[tuple[tuple[int, ...], int], tuple[int, tuple[int, ...]]] = {}

    def run_c(W: tuple[int, ...], c: int):
        key = (W, c)
        if key not in run_cache:
            state = Endpoint()
            for s in W:
                state.append(s)
            run_cache[key] = sh_run(state, W, len(W), c, "wide", 3 * len(W) + 8)
        return run_cache[key]

    tri_cache: dict[tuple[int, ...], int] = {}

    def cut0_endpoint(e_prefix: tuple[int, ...]) -> int:
        if e_prefix not in tri_cache:
            n = len(e_prefix) - 1
            tri_cache[e_prefix] = triangle(e_prefix)[(n, n)]
        return tri_cache[e_prefix]

    # M(w) of forward_boundary_census.py (log forward_boundary_census_w2-18.log), parsed
    logged_M = parse_log_M(P1 / "forward-boundary" / "forward_boundary_census_w2-18.log", "M(w)")
    print(f"forward_boundary_census_w2-18.log: M(w) parsed for w = {min(logged_M)}..{max(logged_M)}")
    flags = {"c0": True, "bij": True, "runs": True, "sandwich": True, "census": True,
             "c0_broken_seen": False}
    rows_out = []
    tsv_path = Path(__file__).resolve().parent / f"seeds_w5-{tsv_max}.tsv"
    tsv = open(tsv_path, "w")
    tsv.write("w\tn\tc\tseed\trho\te\tsurvived_L1\tS0\tcut0\tdirect_W\tdirect_run\t"
              "S_n\tshifted_W\tshifted_run\tS_n+2\n")
    for w in range(5, w_max + 1):
        n = (w - 3) // 2
        c = 2 if w % 2 == 1 else 3
        N = 1 << (w - 1)
        idx = np.arange(N, dtype=np.int64)
        row = np.zeros((N, w), dtype=np.uint8)
        row[:, 0] = 1
        for b in range(w - 1):
            row[:, w - 1 - b] = (idx >> b) & 1
        row0 = row.copy()
        kmax = w + 12
        L = []
        for t in range(2 * kmax + 2):
            L.append(row[:, -1].copy())
            row = np_step(row, t)
        Lm = np.array(L, dtype=np.int64)  # (2kmax+2, N)
        E = 2 * Lm[0::2] + (Lm[0::2] ^ Lm[1::2])  # e_k, k = 0..kmax
        okL1 = Lm[1::2] == 1
        pair11 = np.zeros_like(okL1)
        pair11[1:] = (E[:-1] == 1) & (E[1:] == 1)
        okJ = okL1 & ~pair11
        surv_L1 = leading_true_count(okL1)
        S0 = leading_true_count(okJ)
        Sn = leading_true_count(okJ[n:])
        Sn2 = leading_true_count(okJ[n + 2:])
        assert surv_L1.max() < kmax - 2
        profile = [int((surv_L1 > k).sum()) for k in range(int(surv_L1.max()) + 1)]
        M = int(surv_L1.max())
        M_HC = int(S0.max())
        halving = all(profile[k] == 2 ** (w - 2 - k) for k in range(n + 1))

        # cut_0 at scale n, forward: pair (x(-1,-(2n+2)), x(-1,-(2n+3))) of the backward row
        def x0(i: int) -> np.ndarray:
            return row0[:, w + i].astype(np.int64) if -w <= i <= -1 else np.zeros(N, np.int64)
        xm = {0: np.ones(N, np.int64), -1: np.ones(N, np.int64)}
        for i in range(-2, -(2 * n + 4), -1):
            xm[i] = x0(i + 1) ^ (xm[i + 1] | xm[i + 2])
        cut0_fwd = 2 * xm[-(2 * n + 2)] + xm[-(2 * n + 3)]
        cut0_end = np.array([cut0_endpoint(tuple(int(v) for v in E[:n + 1, s])) for s in range(N)])
        pins_intact = okL1[:n].all(axis=0)  # e_0..e_n-1 in {1,2}
        c0_ok = bool((cut0_fwd[pins_intact] == cut0_end[pins_intact]).all())
        c0_broken_mismatch = int((cut0_fwd[~pins_intact] != cut0_end[~pins_intact]).sum())
        lead11 = (row0[:, 1] == 1) if w % 2 == 0 else np.ones(N, dtype=bool)

        direct_wide = pins_intact & (cut0_fwd == c) & lead11
        direct_hc = direct_wide & ~pair11[1:n].any(axis=0)
        shifted_wide = okL1[:n + 2].all(axis=0)
        shifted_hc = shifted_wide & ~pair11[2:n + 2].any(axis=0)

        bad = {"dw": 0, "dh": 0, "sw": 0, "sh": 0}
        direct_run = {}
        shifted_run = {}
        for s in np.nonzero(direct_wide)[0]:
            W = tuple(int(v) for v in E[:n, s])
            r, f = run_c(W, c)
            direct_run[int(s)] = (W, r)
            good = r == int(Sn[s]) and f == tuple(int(v) for v in E[n:n + r, s])
            if not good:
                bad["dw"] += 1
            if direct_hc[s] and not (good and int(S0[s]) == n + r):
                bad["dh"] += 1
        for s in np.nonzero(shifted_wide)[0]:
            W2 = tuple(int(v) for v in E[1:n + 2, s])
            r, f = run_c(W2, c)
            shifted_run[int(s)] = (W2, r)
            good = r == int(Sn2[s]) and f == tuple(int(v) for v in E[n + 2:n + 2 + r, s])
            if not good:
                bad["sw"] += 1
                if shifted_hc[s]:
                    bad["sh"] += 1
        for s in (range(N) if w <= tsv_max else ()):
            m = int(surv_L1[s])
            e_txt = "".join(str(int(v)) for v in E[:m + 1, s])
            rho_txt = "".join("1" if int(v) == 1 else ("0" if int(v) == 2 else "x")
                              for v in E[:m + 1, s])
            dW, dr = direct_run.get(s, ((), ""))
            sW, sr = shifted_run.get(s, ((), ""))
            tsv.write(f"{w}\t{n}\t{c}\t{''.join(str(int(v)) for v in row0[s])}\t{rho_txt}\t{e_txt}\t"
                      f"{m}\t{int(S0[s])}\t{int(cut0_fwd[s])}\t{''.join(map(str, dW))}\t{dr}\t"
                      f"{int(Sn[s]) if pins_intact[s] else ''}\t{''.join(map(str, sW))}\t{sr}\t"
                      f"{int(Sn2[s]) if shifted_wide[s] else ''}\n")
        n_hc = sum(1 for _ in hard_core_words(n))
        direct_W = {tuple(int(v) for v in E[:n, s]) for s in np.nonzero(direct_wide)[0]}
        bijection = (int(direct_wide.sum()) == 2 ** n == len(direct_W)
                     and int(direct_hc.sum()) == n_hc)

        M_HC_lead = int(S0[lead11].max())
        Dn, Dn1 = D[("hc", n, c)], D[("hc", n + 1, c)]
        Wn, Wn1 = D[("wide", n, c)], D[("wide", n + 1, c)]
        M_J = int((n + Sn[pins_intact]).max())
        sandwich_hc = (n + Dn <= M_HC_lead <= M_HC <= n + 2 + Dn1)
        sandwich_wide = (n + Wn <= M_J <= n + 2 + Wn1)
        attained = (n + Dn == int(S0[direct_hc].max())) and (n + Wn == int((n + Sn[direct_wide]).max()))
        free = M - (n + 1)
        free_HC = M_HC - (n + 1)
        arg = int(np.argmax(surv_L1))
        arg_word = "".join(str(int(v)) for v in row0[arg])
        arg_e = "".join(str(int(v)) for v in E[:M + 1, arg])
        arg_hc = "hard-core" if int(S0[arg]) == M else f"contains 11 at k={int(S0[arg])}"

        flags["c0"] &= c0_ok
        flags["c0_broken_seen"] |= c0_broken_mismatch > 0
        flags["bij"] &= bijection
        flags["runs"] &= all(v == 0 for v in bad.values())
        flags["sandwich"] &= (sandwich_hc and sandwich_wide and attained)
        flags["census"] &= (halving and M == logged_M[w])
        rows_out.append((w, n, c, M, M_HC, M_J, free, free_HC, Dn, Dn1, Wn, Wn1))
        print(f"w={w:2d} n={n} c={c} seeds={N:5d} M={M:2d} M_HC={M_HC:2d} M_HC(lead11)={M_HC_lead:2d} "
              f"M_J={M_J:2d} free={free:2d} free_HC={free_HC:2d} "
              f"D^hc_n={Dn} D^hc_n+1={Dn1} D^wide_n={Wn} D^wide_n+1={Wn1} | "
              f"direct wide {int(direct_wide.sum()):4d} hc {int(direct_hc.sum()):3d} "
              f"shifted wide {int(shifted_wide.sum()):5d} hc {int(shifted_hc.sum()):4d} bad {bad} | "
              f"cut0 fwd==endpoint on {int(pins_intact.sum())} pin-intact seeds {c0_ok}, "
              f"{c0_broken_mismatch} mismatches among {int((~pins_intact).sum())} broken | "
              f"bijection {bijection} halving {halving} logM {logged_M[w]} "
              f"sandwich hc {sandwich_hc} wide {sandwich_wide} attained {attained} | "
              f"argmax {arg_word} e={arg_e} ({arg_hc}) profile {profile}")
    tsv.close()
    print(f"per-seed table written: {tsv_path.name}")
    check("Q1_cut0_forward_equals_endpoint_on_pin_intact_seeds_w5_14", flags["c0"])
    check("Q1b_cut0_mismatch_exists_when_a_pin_before_n_is_broken", flags["c0_broken_seen"])
    check("Q2_direct_seeds_biject_with_binary_W_and_hard_core_W", flags["bij"])
    check("Q3_run_equals_S_n_direct_and_S_n_plus_2_shifted_both_grammars", flags["runs"])
    check("Q4_sandwiches_n_plus_D_le_M_le_n_plus_2_plus_D_next", flags["sandwich"])
    check(f"Q5_census_halving_and_M_match_forward_boundary_census_log_w5_{w_max}", flags["census"])
    print("summary (w n c | M M_HC M_J | free free_HC | D^hc_n D^hc_n+1 | D^wide_n D^wide_n+1):")
    for w, n, c, M, M_HC, M_J, free, free_HC, Dn, Dn1, Wn, Wn1 in rows_out:
        print(f"  {w:2d} {n} {c} | {M:2d} {M_HC:2d} {M_J:2d} | {free:2d} {free_HC:2d} | {Dn} {Dn1} | {Wn} {Wn1}")
    return {row[0]: row[4] for row in rows_out}


def part5_w40_crosscheck(D: dict[tuple[str, int, int], int], own_M_HC: dict[int, int]) -> None:
    """The hard-core sandwich against the sibling census to width 40
    (forward_survivor_plateau_w2-40.log, Table 2, M_hc in the survivor convention, which
    counts one condition fewer than this script's M_HC)."""
    print("== part 5: sandwich n + D^hc_n(c) <= M_HC(w) <= n + 2 + D^hc_n+1(c) against the "
          "width-40 hard-core census (inherited M_hc, not rerun here) ==")
    path = P1 / "forward-boundary" / "forward_survivor_plateau_w2-40.log"
    M_hc = parse_log_M(path, "M_hc(w)")
    ok_all = True
    n_rows = 0
    for w in range(12, 41):
        if w not in M_hc:
            continue
        n = (w - 3) // 2
        c = 2 if w % 2 == 1 else 3
        M_HC = M_hc[w] + 1
        lo = n + D[("hc", n, c)]
        hi = n + 2 + D[("hc", n + 1, c)]
        ok = lo <= M_HC <= hi
        ok_all &= ok
        n_rows += 1
        print(f"w={w:2d} n={n:2d} c={c} M_hc(log)={M_hc[w]:2d} M_HC={M_HC:2d} "
              f"n+D^hc_n={lo:2d} n+2+D^hc_n+1={hi:2d} {'ok' if ok else 'VIOLATED'}")
    check("Q6_sandwich_holds_against_width_40_hard_core_census_w12_40", ok_all and n_rows == 29,
          f"{n_rows} widths")
    overlap = sorted(w for w in own_M_HC if w in M_hc)
    same = all(M_hc[w] + 1 == own_M_HC[w] for w in overlap)
    check("Q7_inherited_M_hc_plus_1_equals_own_M_HC_on_overlap", same and len(overlap) >= 7,
          f"w = {overlap}: inherited+1 {[M_hc[w] + 1 for w in overlap]}, own {[own_M_HC[w] for w in overlap]}")


def main() -> None:
    part2_rho_interface()
    cand = part2_search()
    if cand is None:
        print("KILL FIRED: no affine relabeling; parts 3 and 4 run on the predicted map anyway")
        cand = (1, -1, -1, -1, -1, -2, "(x(t,i), x(t,i-1))")
    part2_extend(cand)
    part2_binary_len10(cand)
    part3_h_forcing()
    part3_cut_cell()
    part3_constant_cut_implies_finite()
    D = part3_run()
    own_M_HC = part4_reconciliation(D)
    part5_w40_crosscheck(D, own_M_HC)
    print(f"elapsed {time.time() - T0:.1f}s")
    if FAILURES:
        print("FAILED CHECKS:", FAILURES)
        sys.exit(1)
    print("ALL CHECKS PASS")


if __name__ == "__main__":
    main()
