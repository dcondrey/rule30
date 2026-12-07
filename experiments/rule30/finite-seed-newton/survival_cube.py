"""Check the registered full deletion-survival cube obstruction."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import normalize
from support_stop_cylinders import audit_witness
from unit_deletion_signature import independent
from zero_suffix import cap_states, stopping_witness


HERE = Path(__file__).resolve().parent


def polynomial(table: list[int]) -> dict:
    coefficients = table[:]
    for bit in range(len(table).bit_length() - 1):
        for mask in range(len(table)):
            if mask >> bit & 1:
                coefficients[mask] ^= coefficients[mask ^ (1 << bit)]
    monomials = [mask for mask, coefficient in enumerate(coefficients) if coefficient]
    return {"monomials": monomials,
            "degree": max((mask.bit_count() for mask in monomials), default=0)}


def control_cube(seed: int, endpoint: int) -> dict:
    ones = [bit for bit in range(seed.bit_length()) if seed >> bit & 1]
    debt_tables = [[] for _ in range(endpoint + 1)]
    admissible_tables = [[] for _ in range(endpoint + 1)]
    caps = cap_states()
    controls = []
    guard = 0
    for mask in range(1 << len(ones)):
        row = sum(1 << bit for column, bit in enumerate(ones) if mask >> column & 1)
        states = independent(row, endpoint)
        debt_survives = admissible = True
        sigma = normalize(row)[0]
        guard = max(guard, 7 * sigma + 7,
                    *[14 + 7 * debt + 4 * k for k, (debt, _) in enumerate(states)],
                    *[18 + 7 * debt + 4 * k for k, (debt, _) in enumerate(states[:-1])])
        for k, (debt, core) in enumerate(states):
            debt_survives = debt_survives and debt >= 0
            admissible = admissible and debt >= 0 and core & 16383 not in caps
            debt_tables[k].append(int(debt_survives))
            admissible_tables[k].append(int(admissible))
        controls.append({"mask": mask, "seed": row, "initial_sigma": sigma,
                         "states": [[debt, str(core)] for debt, core in states]})
    return {"seed": seed, "one_positions": ones,
            "truth_A": debt_tables, "truth_B": admissible_tables,
            "ANF_A": [polynomial(table) for table in debt_tables],
            "ANF_B": [polynomial(table) for table in admissible_tables],
            "A_plateau": debt_tables[1] == debt_tables[2],
            "B_plateau": admissible_tables[1] == admissible_tables[2],
            "controls": controls, "control_observation_guard": guard}


def audit() -> dict:
    decision = json.loads((HERE / "survival-cube-decision.json").read_text())
    seed, endpoint = decision["seed"], 2
    cube = control_cube(seed, endpoint)
    for key, value in decision.items():
        if key not in ("substance",):
            assert cube[key] == value
    original = independent(seed, endpoint)
    caps = cap_states()
    assert seed & 3 == 2 and normalize(seed)[0] == 0
    assert all(debt >= 0 and core & 16383 not in caps for debt, core in original)
    units = [0]
    for before, after in zip(original, original[1:]):
        units.append(units[-1] + int(after[0] - before[0] == 1))
    degrees = [item["degree"] for item in cube["ANF_A"]]
    first = next(k for k in range(endpoint + 1) if units[k] > degrees[k])
    irreducible = []
    for bit in cube["one_positions"]:
        if bit == 1:
            continue
        row = seed ^ (1 << bit)
        states = independent(row, endpoint)
        reduced = control_cube(row, endpoint)
        valid = row & 3 == 2 and normalize(row)[0] == 0 and all(
            debt >= 0 and core & 16383 not in caps for debt, core in states)
        count = sum(after[0] - before[0] == 1 for before, after in zip(states, states[1:]))
        degree = reduced["ANF_A"][-1]["degree"]
        assert not (valid and count > degree)
        irreducible.append({"removed_bit": bit, "seed": row,
                            "initial_sigma": normalize(row)[0],
                            "admissible_normalized_original": valid,
                            "units": count, "degree_A2": degree,
                            "control_observation_guard": reduced["control_observation_guard"]})
    full = independent(seed, 24)
    assert all(debt >= 0 and core & 16383 not in caps for debt, core in full[:-1])
    assert full[-1][1] & 16383 in caps
    stop = audit_witness(stopping_witness(seed, 100))
    assert cube["control_observation_guard"] <= stop["initial_guard"] == 117
    return {"substance": "certified finite counterexample to185 and strict debt-survival-cube descent",
            **cube, "unit_counts": units, "degrees": degrees,
            "first_violated_endpoint": first, "first_violated_source": first - 1,
            "first_violated_inequality": [units[first], degrees[first]],
            "original_states": [[debt, str(core)] for debt, core in original],
            "irreducible_deletions": irreducible,
            "minimality": "no single nonhead deletion retains the fixed-endpoint normalized violation",
            "physical_stop": stop, "first_X": 24, "shared_tail_guard": 117,
            "scope": "degree185 and all strictly unit-decreasing potentials depending only on q and A_n"}


if __name__ == "__main__":
    result = audit()
    (HERE / "survival-cube-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in (
        "seed", "one_positions", "unit_counts", "degrees", "first_violated_endpoint",
        "ANF_A", "ANF_B", "A_plateau", "B_plateau", "control_observation_guard",
        "shared_tail_guard", "irreducible_deletions")}), flush=True)
