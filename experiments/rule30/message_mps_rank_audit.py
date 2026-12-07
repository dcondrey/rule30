"""Exact MPS object and cut-rank audit for bounded guarded transfer messages.

Physical order: A0 (dimension two), then temporal pairs (dimension four).
The rank audit concerns h_b=T_n**b g_alpha, not its entrywise square root,
an unconditioned Rule 30 row distribution, or the scalar original count.

Integer row operations prove rational ranks; nonzero minors modulo a prime
independently certify lower bounds. No floating SVD or asymptotic rank claim
is used. The largest full temporal graph here has depth seven.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from cumulative_history_transfer import graph, origin, signature

OUT = HERE / "message-mps-rank-audit.json"
PRIME, DEPTH, MAX_STEPS, WALL_SECONDS = 65521, 7, 8, 15


def rational_rank(matrix):
    """Exact row elimination, using only integers and nonzero row scalings."""
    a = np.asarray(matrix)
    a = a[np.any(a, axis=1)]
    a = a[:, np.any(a, axis=0)]
    if a.shape[0] > a.shape[1]:
        a = a.T
    rows = [[int(x) for x in row] for row in a]
    if not rows:
        return 0
    rank = 0
    for column in range(len(rows[0])):
        pivot = next((i for i in range(rank, len(rows)) if rows[i][column]), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        value = rows[rank][column]
        for i in range(rank+1, len(rows)):
            coefficient = rows[i][column]
            if not coefficient:
                continue
            gcd = math.gcd(value, coefficient)
            left, right = value//gcd, coefficient//gcd
            rows[i][column:] = [left*x-right*y
                                for x, y in zip(rows[i][column:], rows[rank][column:])]
            divisor = 0
            for x in rows[i][column+1:]:
                divisor = math.gcd(divisor, x)
            if divisor > 1:
                rows[i][column+1:] = [x//divisor for x in rows[i][column+1:]]
        rank += 1
        if rank == len(rows):
            break
    return rank


def determinant_mod(matrix, prime):
    a = np.array(matrix, dtype=np.int64) % prime
    result = 1
    for column in range(len(a)):
        choices = np.flatnonzero(a[column:, column])
        if not len(choices):
            return 0
        pivot = column+int(choices[0])
        if pivot != column:
            a[[column, pivot]] = a[[pivot, column]]
            result = -result
        value = int(a[column, column])
        result = result*value % prime
        a[column, column:] = a[column, column:]*pow(value, prime-2, prime) % prime
        a[column+1:, column:] = (
            a[column+1:, column:]-a[column+1:, column, None]*a[column, column:]) % prime
    return result % prime


def modular_minor(matrix, prime=PRIME):
    original = np.asarray(matrix)
    reduced = original % prime
    row_ids = np.flatnonzero(np.any(reduced, axis=1))
    column_ids = np.flatnonzero(np.any(reduced, axis=0))
    a = np.array(reduced[np.ix_(row_ids, column_ids)], dtype=np.int64)
    rank, rows, columns = 0, [], []
    for column in range(a.shape[1]):
        choices = np.flatnonzero(a[rank:, column])
        if not len(choices):
            continue
        pivot = rank+int(choices[0])
        a[[rank, pivot]] = a[[pivot, rank]]
        row_ids[[rank, pivot]] = row_ids[[pivot, rank]]
        rows.append(int(row_ids[rank]))
        columns.append(int(column_ids[column]))
        inverse = pow(int(a[rank, column]), prime-2, prime)
        a[rank, column:] = a[rank, column:]*inverse % prime
        a[rank+1:, column:] = (
            a[rank+1:, column:]-a[rank+1:, column, None]*a[rank, column:]) % prime
        rank += 1
        if rank == len(a):
            break
    minor = original[np.ix_(rows, columns)]
    determinant = determinant_mod(minor, prime)
    assert determinant != 0
    return {"rank_lower_bound": rank, "prime": prime, "minor_rows": rows,
            "minor_columns": columns, "minor_determinant_mod_prime": determinant}


def ranks(message, n, deadline):
    result = []
    for j in range(n):
        assert time.monotonic() < deadline, "Incomplete: MPS rank audit wall cap"
        left = 2*4**j
        matrix = message.reshape((-1, left)).T
        exact = rational_rank(matrix)
        minor = modular_minor(matrix)
        assert minor["rank_lower_bound"] == exact
        result.append({"cut_after_temporal_pair": j, "left_dimension": left,
                       "right_dimension": len(message)//left, "exact_rational_rank": exact,
                       "modular_nonzero_minor": minor})
    return result


def generic_bound(n, b, j):
    if b == 0:
        return 1
    if n >= b+1:
        return min(2*4**j, 2*4**(b-j)) if j <= b else 1
    return min(2*4**j, 4**(n-j))


def window_majorant(full, projections):
    result = np.full(len(full), int(max(full)), dtype=np.int64)
    for projected in projections:
        table = np.zeros(128, dtype=np.int64)
        np.maximum.at(table, projected, full)
        np.minimum(result, table[projected], out=result)
    return result


def parity_control(deadline):
    n, width = 5, 3
    columns = np.arange(2*4**n, dtype=np.int64)
    parity = np.zeros(len(columns), dtype=np.int64)
    for j in range(1, n+1):
        parity ^= (columns >> (2*j-1)) & 1
    tensor = (parity == 0).astype(np.int64)
    projections = [(columns & 1) | (((columns >> (2*j-1)) & 63) << 1)
                   for j in range(1, n-width+2)]
    assert np.all(window_majorant(tensor, projections) == 1)
    cut_ranks = ranks(tensor, n, deadline)
    assert [row["exact_rational_rank"] for row in cut_ranks] == [1, 2, 2, 2, 2]
    # A nonnegative bond-two realization carries the cumulative low-bit parity.
    identity = np.eye(2, dtype=np.int64)
    flip = np.array([[0, 1], [1, 0]], dtype=np.int64)
    for q in range(len(columns)):
        vector = np.array([1, 0], dtype=np.int64)
        for j in range(1, n+1):
            vector = vector @ (flip if (q >> (2*j-1)) & 1 else identity)
        assert vector[0] == tensor[q]
    return {"finite_control_depth": n, "finite_control_bag_width": width,
            "cut_ranks": cut_ranks, "nonnegative_MPS_bond": 2,
            "all_length_formula": "f(q)=1[SUM_(j=1..n) B_j is even]",
            "all_length_MPS": "At each pair use I if its low bit is zero, X=[[0,1],[1,0]] otherwise; boundaries both select even parity. A0 and high bits do not affect the value.",
            "all_length_projection_fact": "Every bag missing at least one low bit has fiber maximum one, since that missing low bit can complete either parity. Thus every proper contiguous-window maximum/minimum envelope is the constant one.",
            "is_asserted_to_be_a_Rule30_message": False}


def main():
    started = time.monotonic()
    deadline = started+WALL_SECONDS
    # Independently certify the modular arithmetic field and safe products.
    assert all(PRIME % d for d in range(2, math.isqrt(PRIME)+1))
    assert PRIME**2 < 2**63 and 4**MAX_STEPS < 2**63
    delta, _ = graph(DEPTH)
    columns = np.arange(len(delta), dtype=np.int64)
    projections = [(columns & 1) | (((columns >> (2*j-1)) & 63) << 1)
                   for j in range(1, DEPTH-1)]
    origins = [origin(DEPTH, beta) for beta in (0, 1)]
    records = []
    for tape in ("0000000", "0010011"):
        target = signature(tuple(map(int, tape)))
        exact = np.zeros(len(delta), dtype=np.int64)
        exact[target:target+2] = 1
        upper = exact.copy()
        for b in range(MAX_STEPS+1):
            assert int(exact.sum()) == 2*4**b
            cut_ranks = ranks(exact, DEPTH, deadline)
            assert all(row["exact_rational_rank"] <= generic_bound(DEPTH, b, j)
                       for j, row in enumerate(cut_ranks))
            approximate = ranks(upper, DEPTH, deadline) if b in (6, 8) else None
            records.append({"tape": tape, "depth": DEPTH, "spatial_steps": b,
                            "original_length_if_evaluated_at_origin": b+1,
                            "exact_message_cut_ranks": cut_ranks,
                            "ordinary_exact_MPS_minimum_max_bond": max(row["exact_rational_rank"] for row in cut_ranks),
                            "window_three_message_cut_ranks": approximate,
                            "exact_original_count_at_origin": int(exact[origins].sum()),
                            "window_three_upper_count_at_origin": int(upper[origins].sum()),
                            "exact_message_sha256": hashlib.sha256(exact.astype("<i8").tobytes()).hexdigest()})
            exact = exact[delta].sum(axis=1)
            upper = window_majorant(upper[delta].sum(axis=1), projections)
    mixed6 = next(row for row in records if row["tape"] == "0010011" and row["spatial_steps"] == 6)
    assert mixed6["ordinary_exact_MPS_minimum_max_bond"] == 11
    assert max(row["exact_rational_rank"] for row in mixed6["window_three_message_cut_ranks"]) == 15
    parity = parity_control(deadline)
    a = np.array([[1, 2, 3], [2, 3, 4], [3, 4, 5]], dtype=np.int64)
    assert rational_rank(a) == 2 and rational_rank(a*a) == 3
    sources = (Path(__file__), HERE / "cumulative_history_transfer.py",
               HERE.parents[1] / "docs/rule30/RESULTS-inverse-message-front.md")
    result = {
        "schema": "rule30.message-MPS-rank-audit.v1", "complete": True,
        "scope": {"bounded_rational_cut_ranks_certified": True,
                  "generic_inverse_front_MPS_upper_bound_proved": True,
                  "MPS_exponential_lower_bound_proved": False,
                  "uniform_MPS_rank_bound_in_original_length_proved": False,
                  "uniform_repeat_rate_proved": False, "period_two_excluded": False},
        "object": {"tensor": "h_b(q)=T_n^b g_alpha(q)",
                   "physical_order": "A0, (A1,B1), ..., (An,Bn)",
                   "physical_dimensions": "2,4,...,4",
                   "raw_mass": "SUM_q h_b(q)=2*4^b",
                   "normalized_backward_message": "P_n^b g_alpha=4^-b h_b; its total mass is two, not one.",
                   "inverse_path_probability_distribution": "h_b/(2*4^b)",
                   "prescribed_original_tape_probability": "SUM_beta h_(r-1)(origin_beta)/(2*4^(r-1))",
                   "square_root_amplitude_is_different_object": True},
        "generic_all_length_upper_bound": {
            "assumption": "n>=b+1; b=r-1",
            "support_fact": "A_(b+1) and every pair above b+1 are pinned by the inverse-front theorem.",
            "cut_after_pair_j_for_0_le_j_le_b": "min(2*4^j,2*4^(b-j))",
            "maximum_bond": "2*4^floor(b/2), with b=0 sharpened to one",
            "higher_tail_bonds": 1,
            "fixed_A0_sector_maximum_bond": "2^b, with b=0 equal to one",
            "nonnegative_construction": "Use identity routing tensors to store complete assignments on either side of a central tensor. Put the original nonnegative coefficient array at the center. The left bonds carry full prefix assignments, the right bonds full suffix assignments, giving the displayed dimension bounds without negative entries.",
            "limitation": "These are generic upper bounds independent of larger temporal depth at fixed original length. They do not prove that the required bond grows exponentially in either parameter.",
        },
        "rank_certificate_method": "Integer row operations give the rational rank. A same-size minor with determinant nonzero modulo a verified prime supplies an independent lower certificate. Finite cut ranks characterize the minimal ordinary exact open-boundary MPS ranks, not necessarily minimal nonnegative ranks.",
        "selected_message_records": records,
        "parity_representation_control": parity,
        "square_root_control": {"matrix_A": a.tolist(), "matrix_H": (a*a).tolist(),
                                "rank_H": 3, "rank_entrywise_sqrt_H": 2,
                                "global_scalar_rescaling_preserves_rank": True},
        "caps": {"temporal_depth": DEPTH, "largest_spatial_steps": MAX_STEPS,
                 "selected_tapes": 2, "wall_seconds": WALL_SECONDS,
                 "original_frontier_census_performed": False},
        "source_sha256": {str(p.relative_to(HERE)) if p.is_relative_to(HERE) else str(p):
                          hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
    }
    assert time.monotonic() < deadline
    OUT.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"output": str(OUT), "message_records": len(records),
                      "modular_and_rational_cut_ranks": sum(len(row["exact_message_cut_ranks"])+(len(row["window_three_message_cut_ranks"]) if row["window_three_message_cut_ranks"] else 0) for row in records),
                      "mixed_b6_exact_bond": 11, "mixed_b6_window3_bond": 15,
                      "asymptotic_rank_lower_bound_proved": False,
                      "seconds": round(time.monotonic()-started, 3)}))


if __name__ == "__main__":
    main()
