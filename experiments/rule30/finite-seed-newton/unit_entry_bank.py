"""Check the past-defined unit-funded zero-entry bank on concrete histories."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from g_root_width import measure
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
FIXTURES = (18, 138, 2210, 19874, 140834, 4454, 3814, 14730, 33674,
            130954, 163362, 1942037642, 262118, 943137930, 242589748362)


def audit() -> dict:
    cases = []
    for seed in FIXTURES:
        assert seed & 3 == 2 and normalize(seed) == (0, seed)
        orbit = debt_orbit(seed, 100)
        stop = next(k for k, (d, core) in enumerate(orbit)
                    if d < 0 or core & 16383 in cap_states())
        observed = orbit[:stop + 1]
        independent = []
        for time, row in enumerate(numbered_rows(assemble(2, seed), 4 * stop, DRIVE)):
            if time % 4 == 0:
                layers, core = normalize(sum(bit << j for j, bit in enumerate(row)))
                independent.append((layers - 2, core))
        assert independent == list(observed)
        first = first_index = None
        units = entries = 0
        bank = []
        initial_age = measure(seed)["age"]
        first_uncredited_failure = None
        for n, (debt, core) in enumerate(observed[:-1]):
            change = debt - observed[n - 1][0] if n else 0
            grant = False
            if n:
                if change > 0 and first is None:
                    first, first_index = change, n - 1
                    grant = change == 2
                    if grant:
                        assert first_index + initial_age <= 3
                units += change == 1
                entries += observed[n - 1][0] == 1 and debt == 0
            flag = int(first == 2)
            credit = units + flag - entries
            assert credit >= 0
            if bank:
                expected = 1 if change == 1 or grant else -1 if entries > bank[-1]["entries"] else 0
                assert credit - bank[-1]["credit"] == expected
            if units < entries and first_uncredited_failure is None:
                first_uncredited_failure = n
            b = seed.bit_length() // 4
            if entries > b and units <= b:
                assert (entries, units, flag) == (b + 1, b, 1)
            bank.append({"index": n, "debt": debt, "core": core, "units": units,
                         "entries": entries, "initial_double": flag, "credit": credit})
        cases.append({"seed": seed, "initial_age": initial_age,
                      "first_positive": first, "first_positive_index": first_index,
                      "first_uncredited_failure": first_uncredited_failure,
                      "first_game_exit": stop, "bank": bank})
    return {"substance": "certified finite computation; universal proof is separate", "cases": cases}


if __name__ == "__main__":
    report = audit()
    (HERE / "unit-entry-bank-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps([{"seed": case["seed"], "first_positive": case["first_positive"],
                       "first_positive_index": case["first_positive_index"],
                       "first_uncredited_failure": case["first_uncredited_failure"]}
                      for case in report["cases"]]))
