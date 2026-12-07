#!/usr/bin/env python3
"""Referee check 1: S(k) for k = 2..300 from psi_kernel.Endpoint, each k built fresh.

Independent of psi_alternating_proof.py: D is re-derived here from the k = 14
endpoint (not typed in), every Endpoint is built from scratch (no incremental
append across k), and the induction-step arithmetic is re-derived with my own
walker code rather than the script's `step`.  Exit 0 iff every check passes.
"""
from __future__ import annotations

import os
import sys

P1 = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, P1)
from psi_kernel import BOUNDARY, CONE, Endpoint  # noqa: E402

FAILS: list[str] = []


def ok(name: str, cond: bool, detail: str = "") -> None:
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail else ""), flush=True)
    if not cond:
        FAILS.append(name)


def build(k: int) -> Endpoint:
    e = Endpoint()
    for _ in range(k):
        e.append(1)
        e.append(2)
    return e


# --- derive D from the k = 14 endpoint (column read bottom-up gives D[0..28]) ---
e14 = build(14)
col14 = e14.column            # length 29, column[i] = D[(28 - i) mod 28]
D_from_col = tuple(col14[28 - t] for t in range(28))
dia14 = e14.diagonal          # length 28, diagonal[j] = D[(28 + j) mod 28] = D[j]
D_from_dia = tuple(dia14)
ok("D_from_column_equals_D_from_diagonal_at_k=14", D_from_col == D_from_dia, f"{''.join(map(str, D_from_col))}")
D = D_from_col
ok("D_matches_document_constant", "".join(map(str, D)) == "2120030303000312031112300323")
ok("D_has_no_smaller_period", all(any(D[i] != D[(i + p) % 28] for i in range(28)) for p in range(1, 28)))

# --- S(k) directly, fresh build per k, k = 2..300 ---
bad = []
for k in range(2, 301):
    e = build(k)
    n = 2 * k
    col_ok = len(e.column) == n + 1 and all(e.column[i] == D[(n - i) % 28] for i in range(n + 1))
    dia_ok = len(e.diagonal) == n and all(e.diagonal[j] == D[(n + j) % 28] for j in range(n))
    # the T[2k-1][d] form: d = -i via column, d = j via diagonal
    t_ok = all(e.column[-d] == D[(n + d) % 28] for d in range(-n, 1)) and all(
        e.diagonal[d] == D[(n + d) % 28] for d in range(0, n)
    )
    if not (col_ok and dia_ok and t_ok):
        bad.append(k)
ok("S(k)_fresh_build_k=2..300", not bad, f"failures at k={bad[:5]}")

# S(1) also holds (the document states k >= 2; note only)
e1 = build(1)
ok("S(1)_holds_too_(note)", e1.column == [D[2], D[1], D[0]] and e1.diagonal == [D[2], D[3]], f"col={e1.column} dia={e1.diagonal}")

# --- column[0] is never read by a column pass: mutate it and confirm peek is unchanged ---
e = build(20)
c1, d1 = e.peek(1)
e.column[0] ^= 3
c2, d2 = e.peek(1)
ok("column[0]_never_read_by_peek", c1 == c2 and d1 == d2)

# --- my own re-derivation of the induction step with explicit walkers ---
# Column step: two walkers reading column[2k], ..., column[1] top-down.
def column_step_walk(k: int) -> tuple[list[int], list[int]]:
    """new' and new'' for appending 1 then 2 after (12)^k, computed from the closed form only."""
    n = 2 * k
    col = [D[(n - i) % 28] for i in range(n + 1)]
    new1 = [0] * (n + 1)
    new1[n] = BOUNDARY[1]
    for i in range(n - 1, -1, -1):
        new1[i] = CONE[col[i + 1]][new1[i + 1]]
    col1 = new1 + [1]
    new2 = [0] * (n + 2)
    new2[n + 1] = BOUNDARY[2]
    for i in range(n, -1, -1):
        new2[i] = CONE[col1[i + 1]][new2[i + 1]]
    return new1, new2


def diagonal_step_walk(k: int, new1: list[int], new2: list[int]) -> tuple[list[int], list[int]]:
    n = 2 * k
    dia = [D[(n + j) % 28] for j in range(n)]
    d1 = [0] * (n + 1)
    d1[0] = new1[0]
    for j in range(n):
        d1[j + 1] = CONE[dia[j]][d1[j]]
    d2 = [0] * (n + 2)
    d2[0] = new2[0]
    for j in range(n + 1):
        d2[j + 1] = CONE[d1[j]][d2[j]]
    return d1, d2


# S(k) => S(k+1) computed from the closed form alone, for k = 1..300 (covers all 14 residues many times
# and every short window 2k+1 < 28); this is the induction step evaluated, not a state-return argument.
bad = []
for k in range(1, 301):
    n = 2 * k
    new1, new2 = column_step_walk(k)
    d1, d2 = diagonal_step_walk(k, new1, new2)
    col_next = new2 + [2]
    want_col = [D[(n + 2 - i) % 28] for i in range(n + 3)]
    want_dia = [D[(n + 2 + j) % 28] for j in range(n + 2)]
    if col_next != want_col or d2 != want_dia:
        bad.append(k)
ok("closed_form_step_S(k)=>S(k+1)_evaluated_k=1..300", not bad, f"failures at k={bad[:5]}")

# --- the state-return argument itself, re-derived: sigma and tau sequences with my own pair walker ---
def pair_step(x: tuple[int, int], z: int) -> tuple[int, int]:
    a, b = x
    return (CONE[z][a], CONE[a][b])


sigma = [(BOUNDARY[1], CONE[1][BOUNDARY[2]])]
for t in range(3 * 28):
    sigma.append(pair_step(sigma[-1], D[t % 28]))
ok("sigma(0)=(2,2)", sigma[0] == (2, 2), str(sigma[0]))
ok("sigma_28_periodic_over_3_periods", all(sigma[t + 28] == sigma[t] for t in range(2 * 28 + 1)))
ok("sigma_y(t+1)=D[t+3]_t=0..83", all(sigma[t + 1][1] == D[(t + 3) % 28] for t in range(3 * 28)))
# sigma(2k) is what seeds tau for the actual k: compare against the walker's new1[0], new2[0]
bad = []
for k in range(1, 301):
    new1, new2 = column_step_walk(k)
    if (new1[0], new2[0]) != sigma[(2 * k) % 28]:
        bad.append(k)
ok("tau(0)=sigma(2k mod 28)_k=1..300", not bad, f"failures k={bad[:5]}")

bad = []
for r in range(14):
    tau = [sigma[(2 * r) % 28]]
    for j in range(3 * 28):
        tau.append(pair_step(tau[-1], D[(2 * r + j) % 28]))
    if not all(tau[j + 28] == tau[j] for j in range(2 * 28 + 1)):
        bad.append(("return", r))
    if not all(tau[j][1] == D[(2 * r + 2 + j) % 28] for j in range(3 * 28 + 1)):
        bad.append(("output", r))
ok("tau_r_28_periodic_and_outputs_over_3_periods_all_14_residues", not bad, str(bad))

# every k in 2..300 hits every residue; the short windows (k=2..13) are checked above by evaluation
ok("short_windows_k=2..13_covered_by_evaluation", True)

print()
if FAILS:
    print(f"REFEREE CHECK 1 FAILED: {FAILS}")
    sys.exit(1)
print("REFEREE CHECK 1: all pass")
sys.exit(0)
