"""Decide the registered chronological-degree violation at source21."""

from __future__ import annotations

from functools import cache
import hashlib
import json

from pysat.card import CardEnc
from pysat.solvers import Cadical153

from defect_rank import normalize
from normalized_plateau import certify_static
from plateau_unit_row import (BASE, ENDPOINT, HERE, LAST_COLUMN, SOURCE,
                              PlateauEncoding, check_base, neighbors)
from raw_parent_reduction import raw_orbit
from support_stop_cylinders import audit_witness
from unit_deletion_signature import analyze, independent
from verify_one_buffer_plateau import check_default_formula
from zero_suffix import cap_states, stopping_witness


PREFIX = "chronological-degree"
INPUT_WIDTH = 431


def build() -> PlateauEncoding:
    encoding = PlateauEncoding(INPUT_WIDTH, 2, (0,), enforce_head_unit=False,
                               record_original_units=True)
    encoding.clause(encoding.neg(encoding.relay(encoding.initial, 0)))
    assert len(encoding.original_units) == ENDPOINT
    return encoding


def truth(literal: int | bool, values: set[int]) -> bool:
    return literal if type(literal) is bool else literal in values


def check_fixture(encoding: PlateauEncoding) -> dict:
    fixture = check_base(encoding)
    fixed = [literal if BASE >> j & 1 else -literal for j, literal in enumerate(encoding.initial)]
    actual = raw_orbit(BASE, ENDPOINT)
    expected = [actual[k + 1][0] - actual[k][0] == 1 for k in range(ENDPOINT)]
    with Cadical153(bootstrap_with=encoding.clauses) as solver:
        assert solver.solve(assumptions=fixed)
        observed = [truth(literal, set(solver.get_model())) for literal in encoding.original_units]
    assert observed == expected and sum(expected) == 4
    assert neighbors(BASE) == [3, 7, 8, 9, 15]
    fixture.update(unit_sources=[k for k, value in enumerate(expected) if value],
                   unit_count=sum(expected), deletion_degree=5,
                   preserved_default_formula_sha256=check_default_formula())
    return fixture


def add_bound(encoding: PlateauEncoding, edges: list[int]) -> None:
    literals = edges + [encoding.neg(unit) for unit in encoding.original_units]
    assert all(type(literal) is int for literal in literals)
    counter = CardEnc.atmost(lits=literals, bound=ENDPOINT - 1, top_id=encoding.variables)
    encoding.variables = max(encoding.variables, counter.nv)
    for clause in counter.clauses:
        encoding.clause(*clause)


@cache
def predicate(seed: int) -> bool:
    if seed & 3 != 2 or normalize(seed)[0]:
        return False
    row = neighbors(seed)
    if row is None:
        return False
    states = raw_orbit(seed, ENDPOINT)
    units = sum(states[k + 1][0] - states[k][0] == 1 for k in range(ENDPOINT))
    return len(row) < units


def checked_witness(seed: int, producer: int) -> dict:
    assert predicate(seed)
    original = independent(seed, ENDPOINT)
    sources = [k for k in range(ENDPOINT) if original[k + 1][0] - original[k][0] == 1]
    row = neighbors(seed)
    assert row is not None and len(row) < len(sources)
    probes = []
    guard = max(seed.bit_length(), 7,
                *[14 + 7 * d + 4 * k for k, (d, _) in enumerate(original)],
                *[18 + 7 * d + 4 * k for k, (d, _) in enumerate(original[:-1])])
    for bit in range(seed.bit_length()):
        if not (seed >> bit & 1):
            continue
        modified = seed ^ (1 << bit)
        altered = independent(modified, ENDPOINT)
        sigma = normalize(modified)[0]
        assert sigma <= 5
        beta = int(altered[-1][0] - altered[-2][0] == 1)
        assert bool(bit in row) == (beta == 0)
        guard = max(guard, 7 * sigma + 7,
                    *[18 + 7 * d + 4 * k for k, (d, _) in enumerate(altered[:-1])])
        probes.append({"removed_bit": bit, "initial_sigma": sigma,
                       "debts": [d for d, _ in altered], "source21_unit": beta})
        if bit != 1:
            assert not predicate(modified)
    history = analyze(seed, 100)
    first_exit = history["first_game_exit"]
    independent(seed, 100 if first_exit is None else first_exit)
    stop = None
    if first_exit is not None:
        stop = audit_witness(stopping_witness(seed, 100))
        guard = max(guard, stop["initial_guard"])
    first = next((k for t, (k, mask) in enumerate(zip(history["unit_source_indices"],
                                                    history["signatures"]), 1)
                  if mask.bit_count() < t), None)
    assert first is not None and first <= SOURCE
    return {"substance": "certified finite counterexample to chronological degree; not to Hall or (60)",
            "producer_seed": str(producer), "minimized_seed": str(seed),
            "initial_ones": seed.bit_count(), "initial_sigma": 0,
            "source": SOURCE, "original_unit_sources": sources, "unit_count": len(sources),
            "neighbor_columns": row, "degree": len(row),
            "first_violated_source": first,
            "original_states": [[d, str(c)] for d, c in original],
            "deletion_worlds": probes, "first_game_exit": first_exit,
            "physical_stop": stop, "historical_guard": guard,
            "minimality": "no normalized head01 one deletion retains the source21 degree violation",
            "history": history}


def main() -> None:
    encoding = build()
    fixture = check_fixture(encoding)
    (HERE / f"{PREFIX}-fixture-verification.json").write_text(json.dumps(fixture, indent=2) + "\n")
    print(json.dumps({"fixture": fixture}), flush=True)
    edges = [encoding.conjunction([encoding.initial[1], encoding.neg(encoding.world_units[1])])]
    add_bound(encoding, edges)
    iteration = 0
    while True:
        iteration += 1
        with Cadical153(bootstrap_with=encoding.clauses) as solver:
            sat = solver.solve()
            values = set(solver.get_model()) if sat else set()
        if not sat:
            formula, proof = HERE / f"{PREFIX}-formula.cnf", HERE / f"{PREFIX}-proof.drat"
            encoding.write_cnf(formula)
            proof.write_text("\n".join(certify_static(encoding)) + "\n")
            result = {"substance": "producer finite UNSAT; independent verification pending",
                      "satisfiable": False, "input_width": INPUT_WIDTH, "source": SOURCE,
                      "world_order": encoding.world_order, "iterations": iteration,
                      "variables": encoding.variables, "clauses": len(encoding.clauses),
                      "formula_sha256": hashlib.sha256(formula.read_bytes()).hexdigest(),
                      "proof_sha256": hashlib.sha256(proof.read_bytes()).hexdigest()}
            (HERE / f"{PREFIX}-decision.json").write_text(json.dumps(result, indent=2) + "\n")
            print(json.dumps(result), flush=True)
            return
        seed = sum(1 << j for j, literal in enumerate(encoding.initial) if literal in values)
        original = raw_orbit(seed, ENDPOINT)
        assert normalize(seed)[0] == 0 and seed & 3 == 2
        assert all(d >= 0 and c & 16383 not in cap_states() for d, c in original)
        beta = [original[k + 1][0] - original[k][0] == 1 for k in range(ENDPOINT)]
        assert beta == [truth(literal, values) for literal in encoding.original_units]
        assert beta[SOURCE]
        for removed in encoding.world_order[1:]:
            altered = raw_orbit(seed ^ (1 << removed) if seed >> removed & 1 else seed, ENDPOINT)
            assert truth(encoding.world_units[removed], values) == (altered[-1][0] - altered[-2][0] == 1)
        row = neighbors(seed)
        assert row is not None
        units = sum(beta)
        print(json.dumps({"iteration": iteration, "candidate_ones": seed.bit_count(),
                          "unit_count": units, "degree": len(row),
                          "worlds": encoding.world_order}), flush=True)
        if len(row) < units:
            producer = seed
            (HERE / f"{PREFIX}-candidate.json").write_text(json.dumps({
                "producer_seed": str(seed), "source": SOURCE,
                "substance": "packed degree violation; minimization pending"}, indent=2) + "\n")
            while True:
                for bit in range(seed.bit_length() - 1, 1, -1):
                    if seed >> bit & 1 and predicate(seed ^ (1 << bit)):
                        seed ^= 1 << bit
                        break
                else:
                    break
            result = checked_witness(seed, producer)
            (HERE / f"{PREFIX}-verification.json").write_text(json.dumps(result, indent=2) + "\n")
            print(json.dumps({key: result[key] for key in ("minimized_seed", "unit_count", "degree",
                                                         "first_violated_source", "first_game_exit")}), flush=True)
            return
        column = min(bit for bit in row if bit not in encoding.world_order)
        assert column <= LAST_COLUMN
        encoding.add_world(column, enforce_unit=False)
        edges.append(encoding.conjunction([encoding.initial[column], encoding.neg(encoding.world_units[column])]))
        add_bound(encoding, edges)


if __name__ == "__main__":
    main()
