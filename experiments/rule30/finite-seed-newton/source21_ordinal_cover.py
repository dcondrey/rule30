"""Decide the remaining source21 case of the two-ordinal cover."""

from __future__ import annotations

import hashlib
import json

from pysat.solvers import Cadical153

from defect_rank import normalize
from normalized_plateau import certify_static
from plateau_unit_row import (BASE, ENDPOINT, HERE, SOURCE, PlateauEncoding,
                              check_base)
from two_ordinal_cover import checked_witness, failure_source, require_failure
from unit_deletion_signature import independent
from zero_suffix import cap_states


PREFIX = "source21-ordinal-cover"
INPUT_WIDTH = 431


def build() -> tuple:
    encoding = PlateauEncoding(input_width=INPUT_WIDTH, base_mask=2,
                               zero_positions=(0,), enforce_head_unit=False)
    encoding.clause(encoding.neg(encoding.relay(encoding.initial, 0)))
    for bit in range(2, 7):
        encoding.add_world(bit, enforce_unit=False)
    least = {bit: encoding.conjunction([encoding.initial[bit]] +
                                      [encoding.neg(encoding.initial[j]) for j in range(2, bit)])
             for bit in range(2, 7)}
    return encoding, least


def fixture(encoding: PlateauEncoding, least: dict) -> dict:
    result = check_base(encoding)
    fixed = [literal if BASE >> j & 1 else -literal for j, literal in enumerate(encoding.initial)]
    with Cadical153(bootstrap_with=encoding.clauses) as solver:
        assert solver.solve(assumptions=fixed)
        model = set(solver.get_model())
    selected = [bit for bit, literal in least.items() if literal in model]
    assert selected == [3]
    values = {}
    sigmas = {}
    for removed in encoding.world_order:
        seed = BASE if removed is None else BASE & ~(1 << removed)
        actual = independent(seed, ENDPOINT)
        unit = int(actual[-1][0] - actual[-2][0] == 1)
        assert unit == int(encoding.world_units[removed] in model)
        values[str(removed)] = unit
        sigmas[str(removed)] = normalize(seed)[0]
    assert [values["None"], values["1"], values["3"]] == [1, 1, 0]
    switches = []
    caps = cap_states()
    for seed, cap_at in ((4454, None), (3814, 17), (138, 3)):
        actual = independent(seed, ENDPOINT)
        unit = int(actual[-1][0] - actual[-2][0] == 1)
        if cap_at is None:
            assert unit == 0
        else:
            assert all(core & 16383 not in caps for _, core in actual[:cap_at])
            assert actual[cap_at][1] & 16383 in caps
        switches.append({"seed": seed, "unit21": unit, "first_X": cap_at})
    assert normalize(1154)[0] == 1 and all(seed & 3 != 2 for seed in (1, 9))
    return {**result, "least_nonhead_bit": 3, "unit_values": values,
            "initial_sigmas": sigmas, "excluded_switches": switches}


def main() -> None:
    encoding, least = build()
    checked = fixture(encoding, least)
    require_failure(encoding, least)
    fixed = [literal if BASE >> j & 1 else -literal for j, literal in enumerate(encoding.initial)]
    with Cadical153(bootstrap_with=encoding.clauses) as solver:
        assert not solver.solve(assumptions=fixed)
    checked["base_excluded_by_failure_clauses"] = True
    (HERE / f"{PREFIX}-fixture-verification.json").write_text(json.dumps(checked, indent=2) + "\n")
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
        result = {"substance": "producer finite UNSAT; independent verification pending",
                  "satisfiable": False, "input_width": INPUT_WIDTH, "source": SOURCE,
                  "horizon": ENDPOINT, "world_order": encoding.world_order,
                  "variables": encoding.variables, "clauses": len(encoding.clauses),
                  "formula_sha256": hashlib.sha256(formula.read_bytes()).hexdigest(),
                  "proof_sha256": hashlib.sha256(proof.read_bytes()).hexdigest()}
        (HERE / f"{PREFIX}-decision.json").write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result), flush=True)
        return
    seed = sum(1 << j for j, literal in enumerate(encoding.initial) if literal in model)
    assert failure_source(seed, SOURCE) == SOURCE
    producer = seed
    (HERE / f"{PREFIX}-candidate.json").write_text(json.dumps({
        "producer_seed": str(seed), "source": SOURCE,
        "substance": "packed177 counter; independent minimization pending"}, indent=2) + "\n")
    while True:
        for bit in range(seed.bit_length() - 1, 1, -1):
            if seed >> bit & 1 and failure_source(seed ^ (1 << bit), SOURCE) is not None:
                seed ^= 1 << bit
                break
        else:
            break
    result = checked_witness(seed, SOURCE, producer)
    assert result["first_violated_source"] == SOURCE
    (HERE / f"{PREFIX}-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in (
        "minimized_seed", "first_violated_source", "selected_positions", "unit_indicators",
        "full_neighbor_graph", "hall_failure", "first_game_exit", "game_exit_kind", "historical_guard")}), flush=True)


if __name__ == "__main__":
    main()
