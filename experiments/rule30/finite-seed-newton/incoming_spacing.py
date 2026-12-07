"""Independently replay and minimize the registered spacing witness."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states, stopping_witness


HERE = Path(__file__).resolve().parent
SEED = 14730
DEBTS = (0, 1, 0, 0, 1, 0)


def numbered_orbit(seed: int, blocks: int) -> list[tuple[int, int]]:
    result = []
    for time, row in enumerate(numbered_rows(assemble(2, seed), 4 * blocks, DRIVE)):
        if time % 4:
            continue
        packed = sum(bit << j for j, bit in enumerate(row))
        layers, core = normalize(packed)
        result.append((layers - 2, core))
    return result


def verify() -> dict:
    assert SEED & 3 == 2 and SEED & 127 != 2
    orbit = debt_orbit(SEED, 100)
    exit_block = next((k for k, (d, v) in enumerate(orbit)
                       if d < 0 or v & 16383 in cap_states()), None)
    horizon = 100 if exit_block is None else exit_block
    complete = list(orbit[:horizon + 1])
    assert numbered_orbit(SEED, horizon) == complete
    assert tuple(d for d, _ in complete[:6]) == DEBTS
    assert all(v & 16383 not in cap_states() for _, v in complete[:6])
    checked = 0
    for candidate in range(2, SEED, 4):
        if candidate & 127 == 2:
            continue
        earlier = numbered_orbit(candidate, 5)
        assert not (tuple(d for d, _ in earlier) == DEBTS
                    and all(v & 16383 not in cap_states() for _, v in earlier)), candidate
        checked += 1
    entries = [k for k in range(1, len(complete))
               if complete[k - 1][0] == 1 and complete[k][0] == 0]
    raw = stopping_witness(SEED, 101)
    cone = max(18 + 7 * d + 4 * k for k, (d, _) in enumerate(complete))
    secondary = debt_orbit(285066, 100)
    second_exit = next((k for k, (d, v) in enumerate(secondary)
                        if d < 0 or v & 16383 in cap_states()), None)
    second_horizon = 100 if second_exit is None else second_exit
    second_complete = list(secondary[:second_horizon + 1])
    assert numbered_orbit(285066, second_horizon) == second_complete
    assert tuple(d for d, _ in second_complete[:7]) == (0, 1, 0, 0, 1, 1, 0)
    assert all(v & 16383 not in cap_states() for _, v in second_complete[:7])
    second_raw = stopping_witness(285066, 101)
    return {"substance": "certified finite computation", "seed": SEED,
            "initial_width": SEED.bit_length(), "sigma": 0,
            "orbit": [list(state) for state in complete], "zero_entries": entries,
            "first_exit": exit_block,
            "exit_kind": None if exit_block is None else
                "negative" if complete[-1][0] < 0 else "X",
            "raw_checker": {"kind": raw.kind, "block": raw.block},
            "minimum_predicate": "normalized initially-01, X-free debts 0,1,0,0,1,0",
            "independently_checked_smaller_seeds": checked,
            "historical_cone_bits": cone,
            "other_registered_sat": {"seed": 285066, "sigma": 0,
                "orbit": [list(state) for state in second_complete], "first_exit": second_exit,
                "exit_kind": None if second_exit is None else
                    "negative" if second_complete[-1][0] < 0 else "X",
                "raw_checker": {"kind": second_raw.kind, "block": second_raw.block},
                "minimum_status": "producer minimum for its separate debt word",
                "historical_cone_bits": max(18 + 7 * d + 4 * k
                                             for k, (d, _) in enumerate(second_complete))}}


if __name__ == "__main__":
    report = verify()
    (HERE / "incoming-spacing-counterexample.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))
