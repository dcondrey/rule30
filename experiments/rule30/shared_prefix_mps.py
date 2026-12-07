"""Exact branching MPS by weighted prefix determinization and suffix quotient.

Every sweep retains the entire guarded temporal-column function.  Prefix
states are shared nonnegative coefficient vectors, so one state can accept
many suffixes.  This is a deterministic weighted decision diagram in the
temporal variables, not a claim about all nonnegative MPS representations.
No original census or dense large temporal graph is constructed.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
from functools import reduce
import hashlib
from itertools import product
import json
from math import gcd
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from deterministic_mps_quotient_probe import (
    Message, expand, guard_message, suffix_quotient, sparse_inverse_step,
)
from cumulative_history_transfer import origin, signature


class CapReached(RuntimeError):
    pass


def check_time(deadline):
    if time.monotonic() > deadline:
        raise CapReached("Declared wall-work cap reached")


def normalize(values):
    values = {i: value for i, value in values.items() if value}
    assert all(value > 0 for value in values.values())
    if not values:
        return (), 0
    scale = reduce(gcd, values.values())
    return tuple(sorted((i, value//scale) for i, value in values.items())), scale


def row_product(vector, site, symbol):
    out = {}
    for i, value in vector:
        edge = site[i][symbol]
        if edge is not None:
            child, weight = edge
            out[child] = out.get(child, 0)+value*weight
    return {i: value for i, value in out.items() if value}


def forward_certificate(exact, deterministic, vectors):
    """Check F_j(x)V_(j+1)=V_j E_j(x), with both boundary equalities.

    V has NEW rows and OLD columns; this is the forward orientation.
    This checker recomputes sparse products from the supplied certificate.
    """
    checks = 0
    for j, (old_site, new_site) in enumerate(zip(exact.rows, deterministic.rows)):
        for state, row in enumerate(new_site):
            for x, edge in enumerate(row):
                right = {}
                for old_state, coefficient in vectors[j][state]:
                    old_edge = old_site[old_state][x]
                    if old_edge is not None:
                        child, weight = old_edge
                        right[child] = right.get(child, 0)+coefficient*weight
                right = {i: value for i, value in right.items() if value}
                left = {} if edge is None else {
                    i: edge[1]*value for i, value in vectors[j+1][edge[0]]}
                assert left == right
                checks += 1
    for a in range(2):
        combined = [0]*len(exact.left[a])
        for state, coefficient in enumerate(deterministic.left[a]):
            for i, value in vectors[0][state]:
                combined[i] += coefficient*value
        assert combined == exact.left[a]
        checks += 1
    for state, vector in enumerate(vectors[-1]):
        assert deterministic.right[state] == sum(value*exact.right[i] for i, value in vector)
        checks += 1
    return checks


def prefix_determinize(exact, state_cap, deadline):
    first, known, roots = [], {}, []
    for row in exact.left:
        vector, scale = normalize(dict(enumerate(row)))
        if not scale:
            roots.append(None)
        else:
            if vector not in known:
                known[vector] = len(first)
                first.append(vector)
            roots.append((known[vector], scale))
    left = [[0]*len(first) for _ in range(2)]
    for a, edge in enumerate(roots):
        if edge is not None:
            left[a][edge[0]] = edge[1]
    vectors, rows = [first], []
    largest_support = max((len(v) for v in first), default=0)
    for j, site in enumerate(exact.rows):
        check_time(deadline)
        following, known, new_site = [], {}, []
        for state, vector in enumerate(vectors[-1]):
            if state % 128 == 0:
                check_time(deadline)
            row = []
            for x in range(4):
                value, scale = normalize(row_product(vector, site, x))
                if not scale:
                    row.append(None)
                    continue
                if value not in known:
                    if len(following) >= state_cap:
                        raise CapReached(f"Prefix state cap {state_cap} exceeded at cut {j+1}")
                    known[value] = len(following)
                    following.append(value)
                    largest_support = max(largest_support, len(value))
                row.append((known[value], scale))
            new_site.append(tuple(row))
        rows.append(new_site)
        vectors.append(following)
    right = [sum(value*exact.right[i] for i, value in vector) for vector in vectors[-1]]
    deterministic = Message(left, rows, right)
    checks = forward_certificate(exact, deterministic, vectors)
    return deterministic, {"forward_equalities": checks,
                            "largest_prefix_bond": max(deterministic.dimensions),
                            "largest_coefficient_vector_support": largest_support}


def exact_compress(expanded, state_cap, deadline):
    # Remove dead/proportional suffix states before constructing prefix vectors.
    right_first, checks1 = suffix_quotient(expanded)
    forward, stats = prefix_determinize(right_first, state_cap, deadline)
    result, checks2 = suffix_quotient(forward)
    stats["backward_equalities"] = checks1+checks2
    stats["final_bond"] = max(result.dimensions)
    return result, stats


def extrema(message):
    """Exact global maximum and sum for one initial state per A0."""
    maxima = list(message.right)
    masses = list(message.right)
    for site in reversed(message.rows):
        maxima = [max((edge[1]*maxima[edge[0]] for edge in row if edge is not None), default=0)
                  for row in site]
        masses = [sum(edge[1]*masses[edge[0]] for edge in row if edge is not None)
                  for row in site]
    assert all(sum(value != 0 for value in row) <= 1 for row in message.left)
    return (max(sum(value*maxima[i] for i, value in enumerate(row)) for row in message.left),
            sum(value*masses[i] for row in message.left for i, value in enumerate(row)))


def controls(deadline):
    comparisons = forward_checks = backward_checks = 0
    for text in ("0", "11", "101", "0010"):
        tape = tuple(map(int, text))
        n, target = len(tape), signature(tape)
        message, values = guard_message(tape), {target: 1, target+1: 1}
        for b in range(4):
            for q in range(2*4**n):
                assert message.evaluate(q) == values.get(q, 0)
                comparisons += 1
            assert extrema(message) == (max(values.values()), sum(values.values()))
            if b < 3:
                message, stats = exact_compress(expand(message), 4096, deadline)
                values = sparse_inverse_step(values, n)
                forward_checks += stats["forward_equalities"]
                backward_checks += stats["backward_equalities"]

    # Binary even parity inside the four-symbol alphabet. Each new state must
    # accept many suffixes; symbols two and three are deliberately forbidden.
    n = 6
    words = [word for word in product(range(2), repeat=n) if sum(word) % 2 == 0]
    d = len(words)
    rows = [[tuple((i, 1) if x == word[j] else None for x in range(4))
             for i, word in enumerate(words)] for j in range(n)]
    points = Message([[1]*d, [1]*d], rows, [1]*d)
    compressed, stats = exact_compress(points, 4096, deadline)
    assert max(compressed.dimensions) == 2
    for q in range(2*4**n):
        symbols = [(q >> (2*j+1)) & 3 for j in range(n)]
        expected = int(max(symbols) <= 1 and sum(symbols) % 2 == 0)
        assert compressed.evaluate(q) == expected
        comparisons += 1
    return {"exact_column_comparisons": comparisons,
            "forward_equalities": forward_checks+stats["forward_equalities"],
            "backward_equalities": backward_checks+stats["backward_equalities"],
            "parity_control": {"depth": n, "point_mixture_bond": d,
                               "shared_branch_bond": 2,
                               "asserted_to_be_rule30_message": False}}


def run(tape, r, cap, deadline):
    n = len(tape)
    d = sum(a == b for a, b in zip(tape, tape[1:]))
    message = guard_message(tape)
    layers, certificates = [], []
    status, reason = "incomplete", None
    for b in range(r):
        maximum, mass = extrema(message)
        assert mass == 2*4**b
        count = sum(message.evaluate(origin(n, beta)) for beta in (0, 1))
        layers.append({"spatial_steps": b, "original_length": b+1,
                       "bond_dimensions": message.dimensions,
                       "max_bond": max(message.dimensions),
                       "raw_global_maximum": str(maximum),
                       "normalized_global_maximum": str(Fraction(maximum, 4**b)),
                       "exact_original_ancestor_count": str(count),
                       "normalized_original_probability": str(Fraction(count, 2*4**b)),
                       "original_count_satisfies_one_bit_bound": count*2**d <= 2*4**b})
        if b == r-1:
            status, reason = "complete", "Requested exact original count computed"
            break
        try:
            check_time(deadline)
            if 4*max(message.dimensions) > cap:
                raise CapReached(f"Next expanded bond {4*max(message.dimensions)} exceeds cap {cap}")
            message, stats = exact_compress(expand(message), cap, deadline)
            certificates.append(stats)
        except CapReached as exc:
            reason = str(exc)
            break
    return {"tape": "".join(map(str, tape)), "requested_original_length": r,
            "repeats": d, "expanded_and_prefix_state_cap": cap,
            "status": status, "stop_reason": reason,
            "completed_spatial_steps": layers[-1]["spatial_steps"],
            "layers": layers, "sweep_certificates": certificates,
            "final_bound_gap_factor": str(Fraction(int(layers[-1]["raw_global_maximum"])*2**d,
                                                   4**layers[-1]["spatial_steps"])),
            "requested_count": layers[-1]["exact_original_ancestor_count"] if status == "complete" else None,
            "scope": "Exact selected full guarded messages; no uniform repeat bound or general MPS impossibility claim"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE/"shared-prefix-mps.json")
    parser.add_argument("--seconds", type=float, default=20)
    args = parser.parse_args()
    started = time.monotonic()
    deadline = started+args.seconds
    result = {"schema": "rule30.shared-prefix-MPS.v1", "controls": controls(deadline),
              "work_budget_seconds": args.seconds}
    result["probe"] = run((0,)*22, 41, 4096, deadline)
    result["elapsed_seconds"] = round(time.monotonic()-started, 6)
    result["source_sha256"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (Path(__file__), HERE/"deterministic_mps_quotient_probe.py",
                  HERE/"guarded_history_mpo.py", HERE/"cumulative_history_transfer.py",
                  HERE/"constant_high_history_certificate.py")}
    args.output.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"output": str(args.output), "seconds": result["elapsed_seconds"],
                      "status": result["probe"]["status"],
                      "completed_spatial_steps": result["probe"]["completed_spatial_steps"],
                      "requested_count": result["probe"]["requested_count"],
                      "stop_reason": result["probe"]["stop_reason"]}))


if __name__ == "__main__":
    main()
