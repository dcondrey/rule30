from __future__ import annotations

import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from constraint_relaxations_strengthening import DRIVE, PROFILES, left_step


HERE = Path(__file__).resolve().parent
OFFSETS = (16, 63)
SWITCH_DEFECTS = (
    (15, 13, 1, 9, 11, 7, 1, 9, 11, 3, 3, 5, 1, 3,
     3, 1, 13, 5, 7, 11, 13, 13, 15, 7, 7, 1, 5, 7),
    (15, 7, 11, 5, 1, 3, 7, 9, 13, 9, 11, 7, 9, 5,
     11, 3, 15, 1, 5, 15, 11, 13, 9, 13, 15, 3, 5, 9),
)


def macro(row):
    for center in DRIVE:
        row = left_step(row, center)
    return row


def profile_bit(e, distance, time):
    return int(PROFILES[("zero", "one")[e]][1][distance % 7][time % 4])


def front_step(e, front, time, defect):
    result = defect & 1
    for q in range(1, 4):
        p = profile_bit(e, front + q - 1, time)
        r = profile_bit(e, front + q - 2, time)
        x = (defect >> (q - 1)) & 1
        y = (defect >> (q - 2)) & 1 if q > 1 else 0
        result |= (((defect >> q) & 1) ^ ((p ^ x) | (r ^ y)) ^ (p | r)) << q
    return result


def front_transport(e, front, steps, defect):
    for time in range(steps):
        defect = front_step(e, front - time, time, defect)
    return defect


def template_prefix(e, width):
    modulus = 1 << width
    return (-OFFSETS[e] * pow(127, -1, modulus)) % modulus


def switch_prefix(e, blocks):
    return template_prefix(e, 4 * blocks + 4) ^ (
        SWITCH_DEFECTS[e][blocks % 28] << (4 * blocks)
    )


def finite_inverse(symbols):
    response = [bit for e in symbols for bit in (e, 1, 0, 0)]
    previous = [DRIVE[t % 4] for t in range(len(response) + 1)]
    column = [previous[t + 1] ^ previous[t] ^ bit
              for t, bit in enumerate(response)]
    row, distance = 0, 0
    while column:
        row |= column[0] << distance
        distance += 1
        previous, column = column, [
            column[t + 1] ^ (column[t] | previous[t])
            for t in range(len(column) - 1)
        ]
    return row


def verify_zero_exterior():
    diagonal_cases, exterior_cases = 0, 0
    for initial in (0, 1, 2, 3, 15, 16, 1216):
        rows = [initial]
        for t in range(24):
            rows.append(left_step(rows[-1], DRIVE[t % 4]))

        def bit(distance, time):
            assert distance >= 0
            if distance == 0:
                return DRIVE[time % 4]
            return (rows[time] >> (distance - 1)) & 1

        width = initial.bit_length()
        for t in range(25):
            diagonal = 0
            for j in range(1, t + 1):
                diagonal ^= bit(j, t - j) | bit(j - 1, t - j)
            assert bit(1, t) ^ diagonal == bit(t + 1, 0)
            if t >= width:
                assert bit(1, t) == diagonal
            diagonal_cases += 1

            if initial == 0:
                continue
            assert rows[t].bit_length() == width + t
            assert bit(width + t, t) == 1
            if t >= 1:
                assert bit(width + t - 1, t) == 1
            if t >= 2:
                assert bit(width + t - 2, t) == 0
            if 3 <= t < 24:
                assert bit(width + t - 2, t + 1) == 1 ^ bit(width + t - 3, t)
            if t < 24:
                for q in range(min(4, width + t)):
                    assert bit(width + t + 1 - q, t + 1) == (
                        bit(width + t - q + 2, t)
                        ^ (bit(width + t - q + 1, t) | bit(width + t - q, t))
                    )
            exterior_cases += 1
    return {"unrolled_diagonal_identities": diagonal_cases,
            "nonzero_exterior_time_slices": exterior_cases}


def verify():
    permutation_cases = 0
    for e in (0, 1):
        for front in range(7):
            for time in range(4):
                assert sorted(front_step(e, front, time, d)
                              for d in range(1, 16, 2)) == list(range(1, 16, 2))
            for defect in range(1, 16, 2):
                assert front_transport(e, front, 112, defect) == defect
                permutation_cases += 1
        for blocks in range(28):
            preimages = [d for d in range(1, 16, 2)
                         if front_transport(e, 4 * blocks + 1, 4 * blocks, d) == 15]
            assert preimages == [SWITCH_DEFECTS[e][blocks]]

    cylinder_cases = 0
    for e in (0, 1):
        for blocks in (1, 2, 6, 7, 8, 27, 28, 29):
            width = 4 * blocks + 4
            background = template_prefix(e, width)
            for defect in range(1, 16, 2):
                for exterior in (0, 1, 15):
                    row = (background ^ (defect << (4 * blocks))) | (exterior << width)
                    for _ in range(blocks):
                        assert row & 15 == 15 * e
                        row = macro(row)
                    assert ((row & 15) == 15 * (1 - e)) == (
                        defect == SWITCH_DEFECTS[e][blocks % 28]
                    )
                    cylinder_cases += 1

    examples = []
    for symbols in ((0, 1, 0), (0, 1, 0, 1), (1, 0, 1, 0),
                    (0,) * 7 + (1, 0, 0, 1, 1)):
        row = finite_inverse(symbols)
        initial, states = row, []
        for e in symbols:
            assert row & 15 == 15 * e
            charge = 127 * row + OFFSETS[e]
            valuation = (charge & -charge).bit_length() - 1
            states.append({"row": row, "symbol": e, "width": row.bit_length(),
                           "valuation": valuation, "odd_charge": charge >> valuation})
            row = macro(row)
        examples.append({"symbols": symbols, "initial": initial, "states": states})

    assert [state["row"] for state in examples[0]["states"]] == [1216, 26319, 409952]
    assert [state["odd_charge"] for state in examples[1]["states"]] == [
        204725, 3260975, 52252373, 836072873,
    ]
    return {
        "scope": "0011 autonomous guard only; local permutation certificate and targeted checks, not a survival census",
        "switch_defects_by_B_mod_28": SWITCH_DEFECTS,
        "checks": {"112_step_identity_cases": permutation_cases,
                   "switch_table_entries": 56, "cylinder_cases": cylinder_cases,
                   "finite_inverse_examples": len(examples),
                   **verify_zero_exterior()},
        "finite_examples": examples,
        "status": "Finite-word realization archived; direct zero-exterior attack stopped without a reduced mortality lemma or finite survivor",
    }


if __name__ == "__main__":
    result = verify()
    (HERE / "autonomous_0011_events.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result["checks"], sort_keys=True))
