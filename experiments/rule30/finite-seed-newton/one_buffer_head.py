"""Decide the registered source21 head coincidence with one critical buffer."""

from __future__ import annotations

from functools import cache
import hashlib
import json

from pysat.solvers import Cadical153

from defect_rank import assemble, normalize
from entry_budget_cnf import extract_proof
from plateau_unit_row import ENDPOINT, HERE, SHIELD, SOURCE, PlateauEncoding
from raw_parent_reduction import raw_orbit
from support_stop_cylinders import audit_witness
from unit_deletion_signature import analyze, independent
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states, stopping_witness


INPUT_WIDTH = 410
PREFIX = "one-buffer-head"
TABLE = HERE / "zero-block-capture-verification.json"


def build() -> tuple[PlateauEncoding, list, set[int]]:
    captured = set(json.loads(TABLE.read_text())["captured_prefixes"])
    assert len(captured) == 45 and {2, 130} <= captured
    encoding = PlateauEncoding(INPUT_WIDTH, 2, (0, 2, 3, 4, 5, 6), enforce_head_unit=False)
    for prefix in sorted(captured):
        mismatch = [encoding.neg(encoding.initial[7 + j]) if prefix >> j & 1
                    else encoding.initial[7 + j] for j in range(8)]
        encoding.clause(*mismatch)
    zero_flags = [encoding.neg(encoding.relay(encoding.fixture_rows[None][4 * block], 7 * SHIELD))
                  for block in range(ENDPOINT + 1)]
    encoding.clause(*zero_flags)
    return encoding, zero_flags, captured


def truth(literal: int | bool, values: set[int]) -> bool:
    return literal if type(literal) is bool else literal in values


def check_fixture(encoding: PlateauEncoding, zero_flags: list) -> dict:
    seed = 1154
    original = independent(seed, ENDPOINT)
    deleted = independent(seed ^ 2, ENDPOINT)
    assert normalize(seed)[0] == 1 and normalize(seed ^ 2)[0] == 0
    fixed = [literal if seed >> j & 1 else -literal for j, literal in enumerate(encoding.initial)]
    counts = {}
    with Cadical153(bootstrap_with=encoding.clauses) as solver:
        assert solver.solve(assumptions=fixed), "known one-buffer fixture is missing"
        values = set(solver.get_model())
        actual_zero = [k for k, flag in enumerate(zero_flags) if truth(flag, values)]
        expected_zero = [k for k, (debt, _) in enumerate(original) if debt == 0]
        assert actual_zero == expected_zero and actual_zero
        for removed, states in ((None, original), (1, deleted)):
            changed_seed = seed if removed is None else seed ^ 2
            sigma, core = normalize(changed_seed)
            physical = assemble(SHIELD + sigma, core)
            rows = encoding.fixture_rows[removed]
            count = 0
            for time, cells in enumerate(numbered_rows(physical, 4 * ENDPOINT, DRIVE)):
                encoded = sum(int(truth(literal, values)) << j for j, literal in enumerate(rows[time]))
                expected = sum(bit << j for j, bit in enumerate(cells))
                assert encoded == expected, (removed, time)
                if time % 4 == 0:
                    layers, current = normalize(encoded)
                    assert (layers - SHIELD, current) == states[time // 4]
                count += len(rows[time])
            observed_unit = truth(encoding.world_units[removed], values)
            expected_unit = states[-1][0] - states[-2][0] == 1
            assert observed_unit == expected_unit
            counts[str(removed)] = count
        assert truth(encoding.world_units[None], values)
        assert not truth(encoding.world_units[1], values)
    return {"seed": seed, "head_probe": seed ^ 2,
            "initial_sigmas": [1, 0], "zero_counter_blocks": expected_zero,
            "unit_indicators": [True, False], "numbered_cells_compared": counts}


@cache
def predicate(seed: int) -> bool:
    if seed & 3 != 2:
        return False
    sigma, core = normalize(seed)
    captured = set(json.loads(TABLE.read_text())["captured_prefixes"])
    if sigma != 1 or core & 255 in captured:
        return False
    original = raw_orbit(seed, ENDPOINT)
    if not all(d >= 0 and c & 16383 not in cap_states() for d, c in original):
        return False
    if min(d for d, c in original) != 0 or original[-1][0] - original[-2][0] != 1:
        return False
    probe = raw_orbit(seed ^ 2, ENDPOINT)
    return probe[-1][0] - probe[-2][0] == 1


def first_hall_failure(graph: dict[int, list[int]]) -> dict | None:
    matching = {}

    def augment(source: int, visited: set[int]) -> bool:
        for bit in graph[source]:
            if bit not in visited:
                visited.add(bit)
                if bit not in matching or augment(matching[bit], visited):
                    matching[bit] = source
                    return True
        return False

    for source in sorted(graph):
        if augment(source, set()):
            continue
        sources, columns, pending = {source}, set(), [source]
        while pending:
            current = pending.pop()
            for bit in graph[current]:
                columns.add(bit)
                assert bit in matching
                previous = matching[bit]
                if previous not in sources:
                    sources.add(previous)
                    pending.append(previous)
        assert len(columns) == len(sources) - 1
        assert columns == {bit for current in sources for bit in graph[current]}
        return {"first_failed_endpoint": source + 1,
                "deficient_sources": sorted(sources), "neighbor_columns": sorted(columns)}
    return None


def checked_witness(seed: int, producer: int) -> dict:
    assert predicate(seed)
    original = independent(seed, ENDPOINT)
    head = independent(seed ^ 2, ENDPOINT)
    coincidences = [k for k in range(3, ENDPOINT)
                    if original[k + 1][0] - original[k][0] == 1
                    and head[k + 1][0] - head[k][0] == 1
                    and min(d for d, c in original[:k + 2]) == 0]
    assert coincidences
    units = [k for k in range(ENDPOINT) if original[k + 1][0] - original[k][0] == 1]
    graph = {k: [] for k in units}
    probes = []
    guard = max(seed.bit_length(), 14,
                *[18 + 7 * d + 4 * k for k, (d, c) in enumerate(original[:-1])],
                *[14 + 7 * d + 4 * k for k, (d, c) in enumerate(original)])
    irreducible = []
    for bit in range(seed.bit_length()):
        if not (seed >> bit & 1):
            continue
        modified = seed ^ (1 << bit)
        states = independent(modified, ENDPOINT)
        sigma = normalize(modified)[0]
        guard = max(guard, 7 * sigma + 7,
                    *[18 + 7 * d + 4 * k for k, (d, c) in enumerate(states[:-1])])
        for k in units:
            if states[k + 1][0] - states[k][0] != 1:
                graph[k].append(bit)
        probes.append({"removed_bit": bit, "initial_sigma": sigma,
                       "states": [[d, str(c)] for d, c in states]})
        if bit != 1:
            assert not predicate(modified)
            independent(modified ^ 2, ENDPOINT)
            irreducible.append({"removed_bit": bit, "candidate": str(modified)})
    history = analyze(seed, 100)
    exit_endpoint = history["first_game_exit"]
    independent(seed, 100 if exit_endpoint is None else exit_endpoint)
    stop = None
    if exit_endpoint is not None:
        stop = audit_witness(stopping_witness(seed, 100))
        guard = max(guard, stop["initial_guard"])
    return {"substance": "certified finite counterexample to the one-buffer head rule",
            "producer_seed": str(producer), "minimized_seed": str(seed),
            "minimality": "no head01 one deletion retains sigma1, F, critical admissibility and both source21 units",
            "irreducible_deletions": irreducible,
            "initial_sigma": 1, "first_critical_coincidence": coincidences[0],
            "coincidences_at_sources_ge3": coincidences,
            "original_states": [[d, str(c)] for d, c in original],
            "head_deleted_states": [[d, str(c)] for d, c in head],
            "unit_neighbor_rows": graph, "deletion_worlds": probes,
            "hall_failure": first_hall_failure(graph),
            "first_game_exit": exit_endpoint, "physical_stop": stop,
            "historical_guard": guard, "history": history}


def main() -> None:
    encoding, zero_flags, _ = build()
    fixture = check_fixture(encoding, zero_flags)
    (HERE / f"{PREFIX}-fixture-verification.json").write_text(json.dumps(fixture, indent=2) + "\n")
    print(json.dumps({"fixture": fixture}), flush=True)
    encoding.clause(encoding.world_units[1])
    print(json.dumps({"status": "deciding", "variables": encoding.variables,
                      "clauses": len(encoding.clauses)}), flush=True)
    with Cadical153(bootstrap_with=encoding.clauses, with_proof=True) as solver:
        sat = solver.solve()
        print(json.dumps({"satisfiable": sat}), flush=True)
        if not sat:
            formula, proof = HERE / f"{PREFIX}-formula.cnf", HERE / f"{PREFIX}-proof.drat"
            encoding.write_cnf(formula)
            proof.write_text("\n".join(extract_proof(solver)) + "\n")
            result = {"substance": "producer finite UNSAT; independent verification pending",
                      "satisfiable": False, "source": SOURCE, "input_width": INPUT_WIDTH,
                      "variables": encoding.variables, "clauses": len(encoding.clauses),
                      "table_sha256": hashlib.sha256(TABLE.read_bytes()).hexdigest(),
                      "formula_sha256": hashlib.sha256(formula.read_bytes()).hexdigest(),
                      "proof_sha256": hashlib.sha256(proof.read_bytes()).hexdigest()}
            (HERE / f"{PREFIX}-decision.json").write_text(json.dumps(result, indent=2) + "\n")
            return
        values = set(solver.get_model())
        seed = sum(1 << j for j, literal in enumerate(encoding.initial) if literal in values)
    assert predicate(seed)
    producer = seed
    (HERE / f"{PREFIX}-candidate.json").write_text(json.dumps({"seed": str(seed), "source": SOURCE}, indent=2) + "\n")
    while True:
        for bit in range(seed.bit_length() - 1, 1, -1):
            if seed >> bit & 1 and predicate(seed ^ (1 << bit)):
                seed ^= 1 << bit
                break
        else:
            break
    result = checked_witness(seed, producer)
    (HERE / f"{PREFIX}-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("producer_seed", "minimized_seed",
                      "first_critical_coincidence", "coincidences_at_sources_ge3", "hall_failure",
                      "first_game_exit", "historical_guard")}), flush=True)


if __name__ == "__main__":
    main()
