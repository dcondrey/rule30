"""Decide the first-two-original-ones cover in the registered early window."""

from __future__ import annotations

import hashlib
import json

from pysat.solvers import Cadical153

from defect_rank import normalize
from early_chronological_degree import (ENDPOINT, HERE, INPUT_WIDTH, LAST_ENDPOINT,
                                        EarlyDegreeEncoding, check_fixture, truth)
from normalized_plateau import certify_static
from one_buffer_head import first_hall_failure
from raw_parent_reduction import raw_orbit
from support_stop_cylinders import audit_witness
from unit_deletion_signature import analyze, independent
from zero_suffix import cap_states, stopping_witness


PREFIX = "two-ordinal-cover"


def build() -> tuple:
    encoding = EarlyDegreeEncoding()
    for bit in range(2, 7):
        encoding.add_world(bit)
    least = {bit: encoding.conjunction([encoding.initial[bit]] +
                                      [encoding.neg(encoding.initial[j]) for j in range(2, bit)])
             for bit in range(2, 7)}
    return encoding, least


def require_failure(encoding: EarlyDegreeEncoding, least: dict) -> None:
    encoding.clause(encoding.world_units[1])
    for bit, selected in least.items():
        encoding.clause(encoding.neg(selected), encoding.world_units[bit])


def fixtures(encoding: EarlyDegreeEncoding, least: dict) -> list[dict]:
    reports = check_fixture(encoding)
    with Cadical153(bootstrap_with=encoding.clauses) as solver:
        for report in reports:
            seed, endpoint = report["seed"], report["selected_endpoint"]
            assumptions = [literal if seed >> bit & 1 else -literal
                           for bit, literal in enumerate(encoding.initial)]
            assumptions.extend(literal if k <= endpoint else -literal
                               for k, literal in enumerate(encoding.active) if type(literal) is int)
            assert solver.solve(assumptions=assumptions)
            model = set(solver.get_model())
            r = min(bit for bit in range(2, 7) if seed >> bit & 1)
            assert [bit for bit, literal in least.items() if truth(literal, model)] == [r]
            values = {}
            for removed in encoding.world_order:
                actual = independent(seed if removed is None else seed & ~(1 << removed), ENDPOINT)
                beta = [actual[k + 1][0] - actual[k][0] == 1 for k in range(LAST_ENDPOINT)]
                assert beta == [truth(literal, model) for literal in encoding.world_all_units[removed]]
                assert truth(encoding.world_units[removed], model) == beta[endpoint - 1]
                values[str(removed)] = int(beta[endpoint - 1])
            report["least_nonhead_bit"] = r
            report["selected_world_unit_values"] = values
    return reports


def failure_source(seed: int, last_source: int) -> int | None:
    if seed & 3 != 2 or normalize(seed)[0]:
        return None
    r = min(bit for bit in range(2, 7) if seed >> bit & 1)
    original, head, second = [raw_orbit(row, last_source + 1)
                              for row in (seed, seed ^ 2, seed ^ (1 << r))]
    caps = cap_states()
    if original[0][0] < 0 or original[0][1] & 16383 in caps:
        return None
    for k in range(last_source + 1):
        debt, core = original[k + 1]
        if debt < 0 or core & 16383 in caps:
            return None
        if all(states[k + 1][0] - states[k][0] == 1 for states in (original, head, second)):
            return k
    return None


def checked_witness(seed: int, last_source: int, producer: int) -> dict:
    source = failure_source(seed, last_source)
    assert source is not None
    original = independent(seed, source + 1)
    units = [k for k in range(source + 1) if original[k + 1][0] - original[k][0] == 1]
    graph = {k: [] for k in units}
    probes = []
    guard = max(seed.bit_length(), 7,
                *[14 + 7 * d + 4 * k for k, (d, _) in enumerate(original)],
                *[18 + 7 * d + 4 * k for k, (d, _) in enumerate(original[:-1])])
    r = min(bit for bit in range(2, 7) if seed >> bit & 1)
    for bit in range(seed.bit_length()):
        if not seed >> bit & 1:
            continue
        altered_seed = seed ^ (1 << bit)
        actual = independent(altered_seed, source + 1)
        sigma = normalize(altered_seed)[0]
        assert sigma <= 5
        guard = max(guard, 7 * sigma + 7,
                    *[18 + 7 * d + 4 * k for k, (d, _) in enumerate(actual[:-1])])
        values = [int(actual[k + 1][0] - actual[k][0] == 1) for k in units]
        for k, value in zip(units, values):
            if not value:
                graph[k].append(bit)
        if bit in (1, r):
            assert values[-1] == 1
        if bit != 1:
            assert failure_source(altered_seed, last_source) is None
        probes.append({"removed_bit": bit, "initial_sigma": sigma,
                       "unit_values": values, "states": [[d, str(core)] for d, core in actual]})
    full = analyze(seed, 100)
    exit_at = full["first_game_exit"]
    replay = independent(seed, 100 if exit_at is None else exit_at)
    stop = None if exit_at is None else audit_witness(stopping_witness(seed, 100))
    if stop is not None:
        guard = max(guard, stop["initial_guard"])
    return {"substance": "certified finite counterexample to177 and196; not an infinite escape",
            "producer_seed": str(producer), "minimized_seed": str(seed),
            "minimization_last_source": last_source, "first_violated_source": source,
            "selected_positions": [1, r], "unit_indicators": [1, 1, 1],
            "first_violated_neighbor_inequality": [1, 0],
            "original_states": [[d, str(core)] for d, core in original],
            "deletion_worlds": probes, "full_neighbor_graph": graph,
            "hall_failure": first_hall_failure(graph), "first_game_exit": exit_at,
            "game_exit_kind": None if exit_at is None else "negative" if replay[-1][0] < 0 else "X",
            "physical_stop": stop, "historical_guard": guard,
            "states_through_exit_or100": [[d, str(core)] for d, core in replay],
            "minimality": "no normalized head01 nonhead one deletion retains a177 failure up to the producer source"}


def main() -> None:
    encoding, least = build()
    checked = fixtures(encoding, least)
    (HERE / f"{PREFIX}-fixture-verification.json").write_text(json.dumps(checked, indent=2) + "\n")
    require_failure(encoding, least)
    print(json.dumps({"status": "solving", "worlds": encoding.world_order,
                      "variables": encoding.variables, "clauses": len(encoding.clauses)}), flush=True)
    with Cadical153(bootstrap_with=encoding.clauses) as solver:
        sat = solver.solve()
        model = set(solver.get_model()) if sat else set()
    if not sat:
        formula, proof = HERE / f"{PREFIX}-formula.cnf", HERE / f"{PREFIX}-proof.drat"
        encoding.write_cnf(formula)
        print(json.dumps({"status": "certifying-static"}), flush=True)
        proof.write_text("\n".join(certify_static(encoding)) + "\n")
        decision = {"substance": "producer finite UNSAT; independent verification pending",
                    "satisfiable": False, "input_width": INPUT_WIDTH, "horizon": ENDPOINT,
                    "last_selected_endpoint": LAST_ENDPOINT, "world_order": encoding.world_order,
                    "variables": encoding.variables, "clauses": len(encoding.clauses),
                    "formula_sha256": hashlib.sha256(formula.read_bytes()).hexdigest(),
                    "proof_sha256": hashlib.sha256(proof.read_bytes()).hexdigest()}
        (HERE / f"{PREFIX}-decision.json").write_text(json.dumps(decision, indent=2) + "\n")
        print(json.dumps(decision), flush=True)
        return
    seed = sum(1 << bit for bit, literal in enumerate(encoding.initial) if literal in model)
    selected = [k for k, literal in enumerate(encoding.selected) if truth(literal, model)]
    assert len(selected) == 1 and failure_source(seed, selected[0]) is not None
    producer, last_source = seed, selected[0]
    (HERE / f"{PREFIX}-candidate.json").write_text(json.dumps({
        "producer_seed": str(seed), "source": last_source,
        "substance": "packed177 failure; independent minimization pending"}, indent=2) + "\n")
    while True:
        for bit in range(seed.bit_length() - 1, 1, -1):
            if seed >> bit & 1 and failure_source(seed ^ (1 << bit), last_source) is not None:
                seed ^= 1 << bit
                break
        else:
            break
    result = checked_witness(seed, last_source, producer)
    (HERE / f"{PREFIX}-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in (
        "minimized_seed", "first_violated_source", "selected_positions", "unit_indicators",
        "full_neighbor_graph", "hall_failure", "first_game_exit", "game_exit_kind", "historical_guard")}), flush=True)


if __name__ == "__main__":
    main()
