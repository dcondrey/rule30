"""Exact sparse nonnegative MPS reductions by disjoint row cones.

The bounded experiment tests one conic sweep on an exactly reconstructed
shared-prefix branching message. It does not complete the length-41 count.
Each accepted reduction has an exact nonnegative tensor factor certificate.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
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
from cumulative_history_transfer import load_oracle, origin
from deterministic_mps_quotient_probe import expand, guard_message
from guarded_history_mpo import left_counts, local4
from shared_prefix_mps import exact_compress


@dataclass
class SparseMPS:
    left: list[list[int]]
    # A row maps (physical symbol, next state) to a positive integer weight.
    sites: list[list[dict[tuple[int, int], int]]]
    right: list[int]

    @property
    def dimensions(self):
        return [len(self.left[0])] + [len(site) for site in self.sites[1:]] + [len(self.right)]

    def evaluate(self, q):
        row = {i: value for i, value in enumerate(self.left[q & 1]) if value}
        for j, site in enumerate(self.sites):
            physical = (q >> (2*j+1)) & 3
            following = {}
            for i, value in row.items():
                for (x, child), weight in site[i].items():
                    if x == physical:
                        following[child] = following.get(child, 0)+value*weight
            row = following
        return sum(value*self.right[i] for i, value in row.items())


@dataclass
class Budget:
    deadline: float
    state_cap: int = 4096
    subset_cap: int = 200000
    subsets: int = 0

    def check(self):
        if time.monotonic() > self.deadline:
            raise RuntimeError("Declared 20-second work cap reached")


def from_deterministic(message):
    return SparseMPS([list(row) for row in message.left], [
        [{(x, edge[0]): edge[1] for x, edge in enumerate(row) if edge is not None}
         for row in site] for site in message.rows], list(message.right))


def expand_sparse(message):
    d0 = message.dimensions[0]
    left = [[0]*(4*d0) for _ in range(2)]
    for a in range(2):
        for c in range(2):
            for bond, multiplicity in enumerate(left_counts(a, c)):
                for i, value in enumerate(message.left[c]):
                    left[a][bond*d0+i] += multiplicity*value
    sites = []
    for j, site in enumerate(message.sites):
        following_dim = message.dimensions[j+1]
        expanded = []
        for bond in range(4):
            for row in site:
                new = {}
                for x in range(4):
                    y, following = local4(bond, x)
                    for (old_x, child), value in row.items():
                        if y == old_x:
                            new[(x, following*following_dim+child)] = value
                expanded.append(new)
        sites.append(expanded)
    return SparseMPS(left, sites, message.right*4)


def normalized(row):
    if not row:
        return (), 0
    assert all(value > 0 for value in row.values())
    scale = reduce(gcd, row.values())
    return tuple(sorted((x, child, value//scale) for (x, child), value in row.items())), scale


def dictionary(key):
    return {(x, child): value for x, child, value in key}


def factor_rows(rows, budget):
    """Return C,B with flattened rows E=C B, checked exactly.

    Components must be normalized rows already in E with strictly smaller
    supports. Recursive decomposition therefore terminates. A search-budget
    limit keeps all remaining rows rather than making an approximation.
    """
    originals = [normalized(row) for row in rows]
    unique = set(key for key, _ in originals if key)
    basis, expressions, witnesses = [], {}, []
    split_count = tested = skipped = 0
    for index, key in enumerate(sorted(unique, key=lambda key: (len(key), key))):
        if index % 128 == 0:
            budget.check()
        decomposition = None
        support = len(key)
        if 2 <= support <= 8:
            # Include the first coordinate on the left to avoid symmetric tests.
            for mask in range((1 << (support-1))-1):
                if budget.subsets >= budget.subset_cap:
                    skipped += 1
                    break
                budget.subsets += 1
                tested += 1
                left, right = {}, {}
                for pos, (x, child, value) in enumerate(key):
                    target = left if pos == 0 or (mask >> (pos-1)) & 1 else right
                    target[(x, child)] = value
                first, c1 = normalized(left)
                second, c2 = normalized(right)
                if first in unique and second in unique:
                    assert first in expressions and second in expressions
                    decomposition = {}
                    for part, scale in ((first, c1), (second, c2)):
                        for i, value in expressions[part].items():
                            decomposition[i] = decomposition.get(i, 0)+scale*value
                    split_count += 1
                    if len(witnesses) < 3:
                        witnesses.append({"normalized_row": key,
                                          "first_scale": c1, "first_row": first,
                                          "second_scale": c2, "second_row": second})
                    break
        elif support > 8:
            skipped += 1
        if decomposition is None:
            decomposition = {len(basis): 1}
            basis.append(dictionary(key))
        expressions[key] = decomposition
    factors = []
    for row, (key, scale) in zip(rows, originals):
        coefficients = {} if not scale else {
            i: scale*value for i, value in expressions[key].items()}
        reconstruction = {}
        for i, value in coefficients.items():
            assert value > 0
            for coordinate, weight in basis[i].items():
                reconstruction[coordinate] = reconstruction.get(coordinate, 0)+value*weight
        assert reconstruction == row
        factors.append(coefficients)
    return factors, basis, {"old_rows": len(rows), "nonzero_rows": sum(bool(row) for row in rows),
                            "distinct_normalized_rows": len(unique), "irreducible_rows": len(basis),
                            "genuine_disjoint_splits": split_count,
                            "subset_tests": tested, "rows_with_search_skipped_or_capped": skipped,
                            "exact_flattened_row_equalities": len(rows), "split_witnesses": witnesses}


def push_right(site, factors):
    result = []
    for row in site:
        new = {}
        for (x, child), value in row.items():
            for following, coefficient in factors[child].items():
                coordinate = (x, following)
                new[coordinate] = new.get(coordinate, 0)+value*coefficient
        result.append(new)
    return result


def conic_sweep(message, budget):
    assert max(message.dimensions) <= budget.state_cap
    sites = [[dict(row) for row in site] for site in message.sites]
    terminal = [{0: value} if value else {} for value in message.right]
    assert all(row.get(0, 0) == value for row, value in zip(terminal, message.right))
    sites[-1] = push_right(sites[-1], terminal)
    records = []
    for j in range(len(sites)-1, -1, -1):
        budget.check()
        factors, sites[j], record = factor_rows(sites[j], budget)
        record["temporal_site"] = j+1
        records.append(record)
        if j:
            sites[j-1] = push_right(sites[j-1], factors)
        else:
            left = [[0]*len(sites[0]) for _ in range(2)]
            for a in range(2):
                for i, value in enumerate(message.left[a]):
                    for following, coefficient in factors[i].items():
                        left[a][following] += value*coefficient
    result = SparseMPS(left, sites, [1])
    assert max(result.dimensions) <= budget.state_cap
    return result, {"sites": records,
                    "exact_flattened_row_equalities": sum(r["exact_flattened_row_equalities"] for r in records),
                    "terminal_boundary_equalities": len(message.right),
                    "genuine_disjoint_splits": sum(r["genuine_disjoint_splits"] for r in records)}


def branching_stats(message):
    physical_branches = shared_next = 0
    for site in message.sites:
        for row in site:
            physical_branches += len({x for x, _ in row}) > 1
            shared_next += any(sum(y == x for y, _ in row) > 1 for x in range(4))
    return {"rows_accepting_multiple_physical_symbols": physical_branches,
            "rows_with_multiple_children_for_one_physical_symbol": shared_next,
            "nonzero_tensor_entries": sum(len(row) for site in message.sites for row in site)}


def controls(budget):
    # Recursive weighted split; restriction weights need not equal one.
    rows = [{(0, 0): 1}, {(1, 0): 2}, {(2, 0): 1},
            {(0, 0): 2, (1, 0): 3},
            {(0, 0): 2, (1, 0): 3, (2, 0): 5}]
    _, basis, factor_stats = factor_rows(rows, budget)
    assert len(basis) == 3
    assert factor_stats["genuine_disjoint_splits"] == 2

    # A nonnegative MPS with multiple children for the same physical symbol.
    generic = SparseMPS([[1], [2]], [
        [{(0, 0): 1, (0, 1): 2, (1, 2): 1, (2, 3): 1, (3, 4): 1}], rows
    ], [1])
    compressed, generic_stats = conic_sweep(generic, budget)
    generic_comparisons = 0
    for q in range(2*4**2):
        assert generic.evaluate(q) == compressed.evaluate(q)
        generic_comparisons += 1

    # Independent frozen Z engine checks complete chronological membership.
    oracle = load_oracle()
    origin_comparisons = starts = 0
    for text in ("0", "11", "101"):
        tape = tuple(map(int, text))
        message = from_deterministic(guard_message(tape))
        for r in range(1, 4):
            expected = 0
            for first in (2, 3):
                for tail in product(range(4), repeat=r-1):
                    word = (first,)+tail
                    a, b = [x >> 1 for x in word], [x & 1 for x in word]
                    accepted = True
                    for scalar in tape:
                        a, b, alive, emitted = oracle(a, b, 1)
                        if not alive or scalar != emitted:
                            accepted = False
                            break
                    expected += accepted
                    starts += 1
            actual = sum(message.evaluate(origin(len(tape), beta)) for beta in (0, 1))
            assert actual == expected
            origin_comparisons += 1
            if r < 3:
                message, _ = conic_sweep(expand_sparse(message), budget)
    return {"recursive_split_control": factor_stats,
            "generic_nondeterministic_column_comparisons": generic_comparisons,
            "generic_control_sweep_splits": generic_stats["genuine_disjoint_splits"],
            "frozen_oracle_origin_comparisons": origin_comparisons,
            "frozen_oracle_start_tape_checks": starts}


def probe(budget):
    tape = (0,)*22
    seed = guard_message(tape)
    for _ in range(13):
        budget.check()
        assert 4*max(seed.dimensions) <= budget.state_cap
        seed, _ = exact_compress(expand(seed), budget.state_cap, budget.deadline)
    before = from_deterministic(seed)
    after, stats = conic_sweep(before, budget)
    columns = {origin(22, b) for b in (0, 1)}
    # Exact tensor certificates cover every column; these are evaluation controls.
    columns.update(range(64))
    columns.update((2*4**22-1-i for i in range(64)))
    for q in columns:
        assert before.evaluate(q) == after.evaluate(q)
    return {"tape": "0"*22, "seed_spatial_steps": 13,
            "target_original_length": 41, "requested_count_computed": False,
            "experiment": "One exact conic sweep on a shared-prefix branching seed",
            "before_dimensions": before.dimensions, "after_dimensions": after.dimensions,
            "before_max_bond": max(before.dimensions), "after_max_bond": max(after.dimensions),
            "before_branching": branching_stats(before), "after_branching": branching_stats(after),
            "exact_origin_count_at_seed_length_14": str(sum(after.evaluate(origin(22, b)) for b in (0, 1))),
            "selected_column_equality_controls": len(columns), "sweep": stats,
            "outcome": "genuine_conic_reductions" if stats["genuine_disjoint_splits"] else "no_disjoint_split_found",
            "scope": "Exact representation reduction at one bounded message; no count bound at r=41, positive repeat rate, or general MPS limitation follows."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE/"disjoint-cone-mps.json")
    args = parser.parse_args()
    start = time.monotonic()
    budget = Budget(start+20)
    result = {"schema": "rule30.disjoint-cone-mps.v1", "work_budget_seconds": 20,
              "state_cap": budget.state_cap, "maximum_split_row_support": 8,
              "subset_test_cap": budget.subset_cap, "controls": controls(budget)}
    result["probe"] = probe(budget)
    result["subset_tests_used"] = budget.subsets
    result["elapsed_seconds"] = round(time.monotonic()-start, 6)
    result["source_sha256"] = {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
        for path in (Path(__file__), HERE/"shared_prefix_mps.py", HERE/"deterministic_mps_quotient_probe.py",
                     HERE/"guarded_history_mpo.py", HERE/"panel/cert33.py")}
    args.output.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"output": str(args.output), "outcome": result["probe"]["outcome"],
                      "before_bond": result["probe"]["before_max_bond"],
                      "after_bond": result["probe"]["after_max_bond"],
                      "elapsed_seconds": result["elapsed_seconds"]}))


if __name__ == "__main__":
    main()
