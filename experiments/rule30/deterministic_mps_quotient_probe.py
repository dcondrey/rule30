"""Bounded exact suffix quotient of deterministic guarded-history MPS messages.

The quotient merges proportional nonnegative suffix functions and checks an
exact nonnegative simulation certificate.  For the guard-message initialization
used here, however, each state accepts just one physical suffix: this is a
point-mass mixture, not a test of general MPS approximation or compression.
No dense temporal-column graph or original-frontier census is constructed.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from fractions import Fraction
from functools import reduce
import hashlib
import json
from math import gcd
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from constant_high_history_certificate import column_step
from cumulative_history_transfer import origin, signature
from guarded_history_mpo import left_counts, local4


@dataclass
class Message:
    # rows[j][i][x] is None or (next_state, nonnegative integer weight).
    left: list[list[int]]
    rows: list[list[tuple]]
    right: list[int]

    @property
    def dimensions(self):
        return [len(self.left[0])] + [len(site) for site in self.rows[1:]] + [len(self.right)]

    def evaluate(self, q):
        total = 0
        for initial, coefficient in enumerate(self.left[q & 1]):
            state, value = initial, coefficient
            for j, site in enumerate(self.rows):
                edge = site[state][(q >> (2*j+1)) & 3]
                if edge is None:
                    value = 0
                    break
                state, weight = edge
                value *= weight
            if value:
                total += value * self.right[state]
        return total


def guard_message(tape):
    target = signature(tuple(tape))
    rows = []
    for j in range(len(tape)):
        x = (target >> (2*j+1)) & 3
        rows.append([tuple((0, 1) if y == x else None for y in range(4))])
    return Message([[1], [1]], rows, [1])


def expand(message):
    """Exact T=4P application using the maintained four-bond MPO."""
    dim = len(message.left[0])
    left = [[0] * (4*dim) for _ in range(2)]
    for a in range(2):
        for c in range(2):
            for bond, multiplicity in enumerate(left_counts(a, c)):
                for i, value in enumerate(message.left[c]):
                    left[a][bond*dim+i] += multiplicity*value
    rows = []
    for j, site in enumerate(message.rows):
        following_dim = message.dimensions[j+1]
        expanded = []
        for bond in range(4):
            for row in site:
                new_row = []
                for x in range(4):
                    y, following = local4(bond, x)
                    edge = row[y]
                    new_row.append(None if edge is None else
                                   (following*following_dim+edge[0], edge[1]))
                expanded.append(tuple(new_row))
        rows.append(expanded)
    return Message(left, rows, message.right*4)


def suffix_quotient(exact):
    """Merge proportional suffix functions; return sparse exact simulations.

    S_j[i, classes_j[i]] = scales_j[i], with a zero row if class is -1.
    The normalized terminal residual is one.  Integer gcd normalization is
    complete for proportional integer-valued deterministic suffix functions.
    """
    n = len(exact.rows)
    classes = [[] for _ in range(n+1)]
    scales = [[] for _ in range(n+1)]
    classes[n] = [0 if value else -1 for value in exact.right]
    scales[n] = list(exact.right)
    compressed_rows = [[] for _ in range(n)]
    for j in range(n-1, -1, -1):
        unique = {}
        for row in exact.rows[j]:
            effective = []
            for edge in row:
                if edge is None or not scales[j+1][edge[0]]:
                    effective.append(None)
                else:
                    child, weight = edge
                    effective.append((classes[j+1][child], weight*scales[j+1][child]))
            scale = reduce(gcd, (edge[1] for edge in effective if edge is not None), 0)
            scales[j].append(scale)
            if not scale:
                classes[j].append(-1)
                continue
            key = tuple(None if edge is None else (edge[0], edge[1]//scale)
                        for edge in effective)
            if key not in unique:
                unique[key] = len(unique)
                compressed_rows[j].append(key)
            classes[j].append(unique[key])
    dim = len(compressed_rows[0])
    left = [[0]*dim for _ in range(2)]
    for a in range(2):
        for i, value in enumerate(exact.left[a]):
            if scales[0][i]:
                left[a][classes[0][i]] += value*scales[0][i]
    compressed = Message(left, compressed_rows, [1])
    checks = check_simulation(exact, compressed, classes, scales)
    return compressed, checks


def check_simulation(exact, compressed, classes, scales):
    """Check E_j(x) S_(j+1) = S_j B_j(x), and both boundaries."""
    checks = 0
    assert all(value >= 0 for row in scales for value in row)
    for i, value in enumerate(exact.right):
        assert value == scales[-1][i]*(compressed.right[classes[-1][i]] if value else 0)
        checks += 1
    for j, site in enumerate(exact.rows):
        for i, row in enumerate(site):
            for x, edge in enumerate(row):
                lhs = None
                if edge is not None and scales[j+1][edge[0]]:
                    lhs = (classes[j+1][edge[0]], edge[1]*scales[j+1][edge[0]])
                rhs = None
                if scales[j][i]:
                    chosen = compressed.rows[j][classes[j][i]][x]
                    if chosen is not None:
                        rhs = (chosen[0], scales[j][i]*chosen[1])
                assert lhs == rhs
                checks += 1
    for a in range(2):
        lhs = [0]*len(compressed.left[a])
        for i, weight in enumerate(exact.left[a]):
            if scales[0][i]:
                lhs[classes[0][i]] += weight*scales[0][i]
        assert lhs == compressed.left[a]
        checks += 1
    return checks


def point_masses(message):
    """Extract an exact sparse function, requiring distinct unit suffix rows."""
    for site in message.rows:
        for row in site:
            assert sum(edge is not None for edge in row) == 1
            assert all(edge is None or edge[1] == 1 for edge in row)
    assert message.right == [1]
    suffixes, result = set(), {}
    for initial in range(len(message.left[0])):
        q, state = 0, initial
        for j, site in enumerate(message.rows):
            x, edge = next((x, edge) for x, edge in enumerate(site[state]) if edge is not None)
            state = edge[0]
            q |= x << (2*j+1)
        assert q not in suffixes
        suffixes.add(q)
        for a in range(2):
            if message.left[a][initial]:
                result[q+a] = message.left[a][initial]
    return result


def inverse_direct(q, n, old_a, new_b):
    """Independent scalar inversion; one incoming edge for each boundary label."""
    source = old_a
    new_a = q & 1
    for j in range(n):
        pair = (q >> (2*j+1)) & 3
        u, v = pair >> 1, pair & 1
        a = u ^ (v | new_a)
        b = v ^ (old_a | new_b)
        source |= (2*a+b) << (2*j+1)
        old_a, new_a, new_b = a, u, v
    return source


def sparse_inverse_step(values, n):
    out = {}
    for q, value in values.items():
        for old_a in range(2):
            for new_b in range(2):
                source = inverse_direct(q, n, old_a, new_b)
                assert column_step(source, n, 2*(q & 1)+new_b) == q
                out[source] = out.get(source, 0)+value
    return out


def controls(deadline):
    comparisons = certificates = 0
    for text in ("0", "11", "101", "0010"):
        tape = tuple(map(int, text))
        n = len(tape)
        message = guard_message(tape)
        target = signature(tape)
        values = {target: 1, target+1: 1}
        for b in range(4):
            assert time.monotonic() <= deadline
            assert point_masses(message) == values
            for q in range(2*4**n):
                assert message.evaluate(q) == values.get(q, 0)
                comparisons += 1
            if b < 3:
                message, checked = suffix_quotient(expand(message))
                certificates += checked
                values = sparse_inverse_step(values, n)
    # General proportional-row normalization, including a zero residual.
    weighted = Message([[1, 2, 3], [3, 2, 1]], [
        [(None, (0, 6), None, None), (None, (1, 2), None, None), (None, None, None, None)]
    ], [2, 6])
    compressed, checked = suffix_quotient(weighted)
    assert compressed.dimensions == [1, 1]
    assert compressed.left == [[36], [60]]
    for q in range(8):
        assert weighted.evaluate(q) == compressed.evaluate(q)
        comparisons += 1
    certificates += checked
    return {"exact_column_comparisons": comparisons,
            "local_and_boundary_simulation_equalities": certificates,
            "weighted_proportional_and_zero_residual_control": True}


def run(tape, r, state_cap, deadline):
    n = len(tape)
    repeats = sum(a == b for a, b in zip(tape, tape[1:]))
    message = guard_message(tape)
    target = signature(tape)
    values = {target: 1, target+1: 1}
    layers = []
    total_certificates = 0
    status = "incomplete"
    while True:
        b = len(layers)
        observed = point_masses(message)
        assert observed == values
        maximum = max(observed.values(), default=0)
        normalized_max = Fraction(maximum, 4**b)
        root = sum(message.evaluate(origin(n, beta)) for beta in (0, 1))
        layers.append({"spatial_steps": b, "original_length_for_root": b+1,
                       "bond_dimensions": message.dimensions,
                       "largest_bond": max(message.dimensions),
                       "nonzero_column_support": len(observed),
                       "sum_of_column_counts": str(sum(observed.values())),
                       "exact_global_maximum": str(maximum),
                       "normalized_global_maximum": str(normalized_max),
                       "constant_majorant_upper_bound_at_requested_length":
                           str(2*4**(r-1)*normalized_max),
                       "constant_majorant_over_target_factor":
                           str(normalized_max*2**repeats),
                       "exact_origin_count_at_this_length": str(root),
                       "constant_majorant_certifies_requested_length":
                           maximum*2**repeats <= 4**b})
        assert sum(observed.values()) == 2*4**b
        if maximum*2**repeats <= 4**b:
            status = "certified_by_constant_majorant"
            reason = "Exact normalized maximum reaches 2^(-D); stochastic P preserves this ceiling."
            break
        if b == r-1:
            status = "completed_exact_requested_count"
            reason = "All requested spatial transfers completed."
            break
        if time.monotonic() >= deadline:
            reason = "20-second process work budget reached before next exact expansion."
            break
        requested = 4*max(message.dimensions)
        if requested > state_cap:
            reason = f"Next exact MPO expansion requires bond {requested}, exceeding cap {state_cap}."
            break
        expanded = expand(message)
        assert max(expanded.dimensions) <= state_cap
        message, checked = suffix_quotient(expanded)
        total_certificates += checked
        values = sparse_inverse_step(values, n)
    return {"tape": "".join(map(str, tape)), "tape_length": n,
            "requested_original_length": r, "requested_spatial_steps": r-1,
            "repeats": repeats, "original_legal_count": str(2*4**(r-1)),
            "target_ancestor_upper_bound": str(Fraction(2*4**(r-1), 2**repeats)),
            "expanded_bond_cap": state_cap, "status": status, "stop_reason": reason,
            "completed_spatial_steps": len(layers)-1, "layers": layers,
            "local_and_boundary_simulation_equalities": total_certificates,
            "independent_sparse_inverse_check_each_completed_layer": True,
            "scope": "Point-mass suffix quotient only; an incomplete run does not assess general MPS compression or prove the requested count bound."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE/"deterministic-mps-quotient-probe.json")
    args = parser.parse_args()
    start = time.monotonic()
    deadline = start+20
    result = {"schema": "rule30.deterministic-mps-quotient-probe.v1",
              "method": "Exact integer deterministic MPS, proportional suffix quotient, nonnegative equality simulations",
              "work_budget_seconds": 20,
              "controls": controls(deadline)}
    result["probe"] = run((0,)*22, 41, 4096, deadline)
    result["elapsed_seconds"] = round(time.monotonic()-start, 6)
    result["script_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result["source_sha256"] = {
        path.name: hashlib.sha256(path.read_bytes()).hexdigest()
        for path in (Path(__file__), HERE/"guarded_history_mpo.py",
                     HERE/"cumulative_history_transfer.py",
                     HERE/"constant_high_history_certificate.py")}
    args.output.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"output": str(args.output), "status": result["probe"]["status"],
                      "completed_spatial_steps": result["probe"]["completed_spatial_steps"],
                      "stop_reason": result["probe"]["stop_reason"],
                      "elapsed_seconds": result["elapsed_seconds"]}))


if __name__ == "__main__":
    main()
