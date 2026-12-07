"""Transfer chronological degree on the existing sparse stop certificate."""

from __future__ import annotations

from functools import cache
import hashlib
import json
from pathlib import Path

from defect_rank import normalize
from support_stop_cylinders import audit_witness
from unit_deletion_signature import independent
from zero_suffix import Stop, cap_states


HERE = Path(__file__).resolve().parent
CERTIFICATE = HERE / "initial-bit-certificate.json"
BASE_GUARDS = {2: 22, 3: 22, 4: 9, 5: 18, 6: 13}


def checked_case(witness: dict) -> dict:
    seed = int(witness["seed"])
    assert seed & 3 == 2 and normalize(seed)[0] == 0
    ones = [bit for bit in range(seed.bit_length()) if seed >> bit & 1]
    states = independent(seed, witness["block"] + 1)
    caps = cap_states()
    endpoint = next(k for k, (debt, core) in enumerate(states)
                    if debt < 0 or core & 16383 in caps)
    assert endpoint == witness["block"] + int(witness["kind"] == "rise")
    sources = [k for k in range(endpoint - 1)
               if states[k + 1][0] - states[k][0] == 1]
    end = sources[-1] + 1 if sources else 0
    probes = [(bit, independent(seed ^ (1 << bit), end)) for bit in ones]
    rows = [{"source": k, "U": count + 1,
             "neighbors": [bit for bit, probe in probes
                           if probe[k + 1][0] - probe[k][0] != 1]}
            for count, k in enumerate(sources)]
    guard = 0
    if sources:
        guard = max(7, *[18 + 7 * states[k][0] + 4 * k for k in sources])
        for bit, probe in probes:
            guard = max(guard, 7 * normalize(seed ^ (1 << bit))[0] + 7,
                        *[18 + 7 * probe[k][0] + 4 * k for k in sources])
    return {"seed": seed, "one_positions": ones, "certificate_stop": witness,
            "stop_cone": witness["prefix_width"] + 4 * witness["block"],
            "first_game_exit": endpoint,
            "exit_kind": "negative" if states[endpoint][0] < 0 else "X",
            "original_states": [[debt, str(core)] for debt, core in states[:endpoint + 1]],
            "unit_rows": rows, "unit_observation_guard": guard,
            "violations": [row for row in rows if len(row["neighbors"]) < row["U"]],
            "deletions": [{"removed_bit": bit,
                           "initial_sigma": normalize(seed ^ (1 << bit))[0],
                           "states": [[debt, str(core)] for debt, core in probe]}
                          for bit, probe in probes]}


@cache
def audit() -> dict:
    certificate = json.loads(CERTIFICATE.read_text())
    levels = [{int(w["seed"]): w for w in layer} for layer in certificate["levels"]]
    two = []
    three = []
    four = []
    base_cylinders = []
    for second, guard in BASE_GUARDS.items():
        witness = levels[1][2 + (1 << second)]
        record = audit_witness(Stop(int(witness["seed"]), witness["kind"],
                                    witness["block"], witness["prefix_width"]))
        assert record["initial_guard"] == guard
        base_cylinders.append(record)
        case = checked_case(witness)
        assert not case["unit_rows"]
        two.append(case)
        for third in range(second + 1, guard):
            seed = 2 + (1 << second) + (1 << third)
            case = checked_case(levels[2][seed])
            assert len(case["unit_rows"]) <= 1 and not case["violations"]
            if case["unit_rows"]:
                assert case["unit_rows"][0]["neighbors"] == case["one_positions"]
                assert case["unit_observation_guard"] <= case["stop_cone"]
            three.append(case)
            for fourth in range(third + 1, case["stop_cone"]):
                child = checked_case(levels[3][seed + (1 << fourth)])
                assert not child["violations"]
                four.append(child)
    assert [len(two), len(three), len(four)] == [5, 59, 895]
    assert {case["seed"] for case in three if case["unit_rows"]} == {138, 518, 546}
    assert {case["seed"] for case in four if len(case["unit_rows"]) > 1} == {4386}
    assert max(case["first_game_exit"] for case in two + three + four) == 22
    assert max(len(case["unit_rows"]) for case in four) == 2
    return {"substance": "certified finite computation; all-gap coverage proved in138--139",
            "certificate_sha256": hashlib.sha256(CERTIFICATE.read_bytes()).hexdigest(),
            "base_cylinders": base_cylinders,
            "two_one_cases": two, "three_one_cases": three, "four_one_cases": four,
            "three_one_unit_guards": [{"seed": case["seed"],
                                       "unit_observation_guard": case["unit_observation_guard"],
                                       "stop_cone": case["stop_cone"]}
                                      for case in three if case["unit_rows"]],
            "remaining_helper_minimum_support": 5,
            "normalized_support_at_most4_exit_bound": 22}


if __name__ == "__main__":
    result = audit()
    (HERE / "sparse-degree-transfer-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in (
        "substance", "certificate_sha256", "three_one_unit_guards",
        "remaining_helper_minimum_support", "normalized_support_at_most4_exit_bound")}), flush=True)
