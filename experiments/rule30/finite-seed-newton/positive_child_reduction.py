"""Check the width descent and debt barrier for early-restoration counters."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
FIXTURES = (138, 4454, 33674, 130954, 3814, 2210, 19874,
            140834, 163362, 9626, 26010, 1942037642, 262118)


def eligible(width: int, index: int, change: int) -> bool:
    return ((change == 1 and index == 0 and width % 4 != 3)
            or (change == 2 and index <= 2))


def arithmetic_cases() -> list[dict]:
    cases = []
    for residue in range(4):
        width = 16 + residue
        allowance = width // 4
        for change, index in ((1, 0), (2, 0), (2, 1), (2, 2), (2, 3)):
            shifted_width = width + 4 * (index + 1) - 7 * change
            shifted_allowance = shifted_width // 4
            spent = int(change == 1)
            if eligible(width, index, change):
                assert shifted_width < width
                assert shifted_allowance + spent <= allowance
                assert allowance + 1 - spent > shifted_allowance
            cases.append({"width_residue": residue, "first_positive": change,
                          "first_positive_index": index, "width_change": shifted_width - width,
                          "allowance_change": shifted_allowance - allowance,
                          "spent_units": spent, "eligible": eligible(width, index, change)})
    return cases


def audit() -> dict:
    cases = []
    for seed in FIXTURES:
        assert seed & 3 == 2 and normalize(seed) == (0, seed)
        observed = debt_orbit(seed, 100)
        stop = next(k for k, (debt, core) in enumerate(observed)
                    if debt < 0 or core & 16383 in cap_states())
        observed = observed[:stop + 1]
        independent = []
        for time, row in enumerate(numbered_rows(assemble(2, seed), 4 * stop, DRIVE)):
            if time % 4 == 0:
                layers, core = normalize(sum(bit << j for j, bit in enumerate(row)))
                independent.append((layers - 2, core))
        assert independent == list(observed)
        changes = [observed[k + 1][0] - observed[k][0] for k in range(stop)]
        first = next((k for k in range(stop - 1) if changes[k] > 0), None)
        case = {"seed": seed, "width": seed.bit_length(), "first_game_exit": stop,
                "first_positive_index": first}
        if first is None:
            case["application"] = "no positive at an admissible endpoint"
            cases.append(case)
            continue
        change = changes[first]
        assert changes[:first] == [0] * first
        if change == 2:
            assert first <= 3
        shift = first + 1
        child = observed[shift][1]
        width = seed.bit_length()
        assert child.bit_length() == width + 4 * shift - 7 * change
        barrier_break = next((k for k in range(shift + 1, stop) if observed[k][0] < change), None)
        is_eligible = eligible(width, first, change)
        case.update(first_positive=change, child=child, child_width=child.bit_length(),
                    child_initial_01=child & 3 == 2,
                    first_admissible_barrier_break=barrier_break,
                    algebraically_eligible=is_eligible)
        checked = []
        for end in range(shift + 1, stop):
            if any(debt < change for debt, _ in observed[shift:end + 1]):
                break
            assert child & 3 == 2 and normalize(child) == (0, child)
            shifted = debt_orbit(child, end - shift)
            assert shifted == tuple((debt - change, core) for debt, core in observed[shift:end + 1])
            old_units = sum(delta == 1 for delta in changes[:end])
            new_units = sum(shifted[k + 1][0] - shifted[k][0] == 1
                            for k in range(len(shifted) - 1))
            assert new_units == old_units - (change == 1)
            if is_eligible:
                assert child.bit_length() < width
                assert child.bit_length() // 4 + (change == 1) <= width // 4
            checked.append({"endpoint": end, "shifted_endpoint": end - shift,
                            "old_units": old_units, "new_units": new_units})
        case["checked_shifted_prefixes"] = checked
        cases.append(case)
    return {"substance": "certified finite computation; counter reduction has a separate proof",
            "arithmetic_cases": arithmetic_cases(), "cases": cases}


if __name__ == "__main__":
    report = audit()
    (HERE / "positive-child-reduction-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps([{key: case.get(key) for key in
                       ("seed", "first_positive_index", "first_positive", "child_width",
                        "algebraically_eligible", "first_admissible_barrier_break")}
                      for case in report["cases"]]))
